"""Turn each saved source in sources/raw/ into a plain-text file in sources/text/.

Run from the project root:

    python scripts/extract_text.py

Output: sources/text/<path inside sources/raw>.txt, e.g.
    sources/raw/manual/x.html  ->  sources/text/manual/x.html.txt

Each text file starts with a header (source_url, raw_file, raw_sha256, ...) and a
line "---". The text follows, one paragraph, heading or table row per line.

- eCFR pages: each rule paragraph starts with its full label from the page,
  e.g. "[214.2(f)(10)(ii)(A)] (A) General. ..." (from data-title, or from the
  paragraph's id "p-214.1(a)" on pages that have no data-title)
- Federal Register XML: paragraph labels stay as printed, e.g. "(a)". Printed
  page numbers are kept as lines like "[FR page 44976]". A page break inside a
  paragraph is noted on the line after that paragraph, so the paragraph is not split.
  Footnote numbers appear as "[footnote 12]".
- Annual CFR XML (govinfo): like FR XML, but page markers read "[CFR page N]".
- Effective-date notes (eCFR "Effective Date Note" boxes; EFFDNOTP/EFFDNOT in CFR XML)
  are kept, but every line inside them starts with "[Effective date note] ". That text
  was not (or no longer) the rule on the snapshot date; validate_items.py rejects quotes
  from these lines unless the item is about the note.
- USCIS and Study in the States pages: main content only (no menus or footer).
- PDFs (pypdf, added 2026-10-27): each page starts with a line "[PDF page N]" (the
  page's position in the file; court filings also keep their own "Page N of M" stamp).
  Lines are as pypdf reads them, so a sentence can run over several lines.
  A PDF is skipped when the XML version of the same document (same file name in the
  URL) is saved too: quote from the XML, where effective-date notes are tagged.
- JSON files are skipped (API metadata, not rule text), with the reason printed.

sources/raw/ is only read, never changed. Each raw file's sha256 is checked
against sources/manifest.csv first; on a mismatch the script stops.
"""

import csv
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, Comment, NavigableString, Tag
from pypdf import PdfReader
from pypdf.errors import PdfReadError

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "sources" / "raw"
TEXT_DIR = ROOT / "sources" / "text"
MANIFEST = ROOT / "sources" / "manifest.csv"

SKIP_REASONS = {
    ".json": "JSON: API metadata or version list, not rule text",
}


NOTE_TAG = "[Effective date note] "


def clean(text):
    return " ".join(text.split())


class Lines:
    """Collects inline text into a buffer and turns it into lines at block boundaries."""

    def __init__(self, page_label="FR"):
        self.lines = []
        self.buf = []
        self.prefix = ""
        self.after = []  # notes to emit after the current line (page breaks)
        self.note = 0    # > 0 while inside an effective-date note
        self.page_label = page_label

    def _tag(self, line):
        return NOTE_TAG + line if self.note else line

    def add(self, text):
        if text:
            self.buf.append(text)

    def has_text(self):
        return bool(clean("".join(self.buf)))

    def flush(self):
        line = clean("".join(self.buf))
        if re.search(r"\w", line):  # drops leftovers like "|" from skipped buttons
            self.lines.append(self._tag(self.prefix + line))
        self.buf, self.prefix = [], ""
        self.lines.extend(self._tag(a) for a in self.after)
        self.after = []

    def line(self, text):
        self.flush()
        self.lines.append(self._tag(text))


# ---------- HTML ----------

HTML_BLOCK = {
    "p", "div", "section", "article", "aside", "main", "h1", "h2", "h3", "h4", "h5", "h6",
    "li", "ul", "ol", "dl", "dt", "dd", "table", "thead", "tbody", "tfoot", "tr", "caption",
    "blockquote", "pre", "figure", "figcaption", "details", "summary", "address", "hr",
}
HTML_SKIP = {
    "script", "style", "noscript", "nav", "button", "svg", "form", "iframe",
    "template", "select", "input", "header", "footer",
}
HTML_SKIP_CLASSES = {"visually-hidden", "sr-only", "element-invisible", "expand-table-link"}
ECFR_LABEL = re.compile(r"^\d+[a-z]?\.\d+\(")  # 214.2(...), 274a.12(...)


def html_root(soup, host):
    if host.endswith("ecfr.gov"):
        return soup.select_one("div.section")
    if host.endswith("uscis.gov"):
        return soup.select_one("article")
    if host.endswith("studyinthestates.dhs.gov"):
        return soup.select_one(".region-content")
    return soup.select_one("main")


def walk_html(node, out):
    for child in node.children:
        if isinstance(child, Comment):
            continue
        if isinstance(child, NavigableString):
            out.add(str(child))
            continue
        if not isinstance(child, Tag):
            continue
        name = child.name
        if name in HTML_SKIP or HTML_SKIP_CLASSES & set(child.get("class") or []):
            continue
        if name == "br":
            out.add(" ")
        elif name in ("td", "th"):
            if out.has_text():
                out.add(" | ")
            walk_html(child, out)
        elif name in HTML_BLOCK:
            out.flush()
            note = "effective-date-note" in (child.get("class") or [])
            out.note += note
            # eCFR labels can contain markup, e.g. "214.2(f)(10)(ii)(A)(<em>1</em>)"
            label = re.sub(r"<[^>]+>", "", child.get("data-title", ""))
            if not label and name == "p" and child.get("id", "").startswith("p-"):
                label = child["id"][2:]  # older eCFR markup (e.g. 214.1): <p id="p-214.1(a)">, no data-title
            if ECFR_LABEL.match(label):
                out.prefix = f"[{label}] "
            walk_html(child, out)
            out.flush()
            out.note -= note
        else:
            walk_html(child, out)


def extract_html(data, host):
    soup = BeautifulSoup(data, "html.parser")
    root = html_root(soup, host)
    if root is None:
        raise ValueError(f"main content container not found for {host}")
    out = Lines()
    walk_html(root, out)
    out.flush()
    return out.lines


# ---------- Federal Register XML ----------

XML_BLOCK = {
    "P", "FP", "HD", "AMDPAR", "SECTNO", "SUBJECT", "AGENCY", "SUBAGY", "CFR", "DEPDOC",
    "RIN", "AGY", "ACT", "SUM", "DATES", "EFFDATE", "ADD", "FURINF", "AUTH", "LSTSUB",
    "SIG", "NAME", "TITLE", "FRDOC", "LI", "TTITLE", "TDESC", "TNOTE", "ROW", "BOXHD",
    "FTNT", "EXTRACT", "PART", "SECTION", "REGTEXT", "PREAMB", "SUPLINF", "NOTE", "GPOTABLE",
}
XML_SKIP = {"BILCOD"}
NOTE_TAGS = {"EFFDNOTP", "EFFDNOT"}  # effective-date notes in the annual CFR (govinfo) XML


def walk_xml(el, out, prev_tag=None, footnote_start=False, in_ftnt=False):
    """footnote_start: el is the number at the start of a footnote,
    <FTNT><P><SU>12</SU> text</P></FTNT>. in_ftnt: el is a P directly inside FTNT."""
    tag = el.tag
    if tag in XML_SKIP:
        pass
    elif tag == "PRTPAGE":
        page = el.get("P", "?")
        if out.has_text():
            out.after.append(f"[{out.page_label} page {page} starts inside the paragraph above]")
        else:
            out.line(f"[{out.page_label} page {page}]")
    elif tag in NOTE_TAGS:
        out.flush()
        out.note += 1
        walk_xml_children(el, out)
        out.flush()
        out.note -= 1
    elif tag == "STARS":
        out.line("* * * * *")
    elif tag == "GPH":
        gid = el.findtext("GID", default="").strip()
        out.line(f"[graphic omitted: {gid}]")
    elif tag == "SU" and (prev_tag == "FTREF" or footnote_start):
        out.add(f"[footnote {clean(el.text or '')}]")
    elif tag in ("ENT", "CHED"):
        if out.has_text():
            out.add(" | ")
        walk_xml_children(el, out)
    elif tag in XML_BLOCK:
        out.flush()
        walk_xml_children(el, out, in_ftnt)
        out.flush()
    else:
        walk_xml_children(el, out)
    out.add(el.tail)


def walk_xml_children(el, out, in_ftnt=False):
    out.add(el.text)
    prev = None
    for i, child in enumerate(el):
        footnote_start = in_ftnt and i == 0 and child.tag == "SU" and not clean(el.text or "")
        walk_xml(child, out, prev, footnote_start, in_ftnt=(el.tag == "FTNT" and child.tag == "P"))
        prev = child.tag


def extract_xml(data):
    root = ET.fromstring(data)
    out = Lines(page_label="CFR" if root.tag == "CFRGRANULE" else "FR")
    walk_xml(root, out)
    out.flush()
    return out.lines


# ---------- PDF ----------

def extract_pdf(path):
    pages = PdfReader(path).pages
    lines = []
    for number, page in enumerate(pages, start=1):
        lines.append(f"[PDF page {number}]")
        for line in (page.extract_text() or "").splitlines():
            line = clean(line)
            if re.search(r"\w", line):  # drops caption leftovers like ")"
                lines.append(line)
    if len(lines) == len(pages):
        raise ValueError("PDF has no extractable text (scanned image?)")
    return lines


def url_stem(url):
    return Path(urlsplit(url).path).stem


# ---------- main ----------

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    xml_by_stem = {url_stem(r["url"]): r["local_path"] for r in rows if r["local_path"].lower().endswith(".xml")}

    written, skipped, failed = [], [], []
    for row in rows:
        raw_path = ROOT / row["local_path"]
        rel = raw_path.relative_to(RAW_DIR)
        ext = raw_path.suffix.lower()
        if ext in SKIP_REASONS:
            skipped.append((row["local_path"], SKIP_REASONS[ext]))
            continue
        if ext == ".pdf" and url_stem(row["url"]) in xml_by_stem:
            skipped.append((row["local_path"], f"PDF: XML version saved ({xml_by_stem[url_stem(row['url'])]}); quote from that"))
            continue

        data = raw_path.read_bytes()
        if sha256(data) != row["sha256"]:
            sys.exit(f"STOP: sha256 of {row['local_path']} does not match the manifest. Nothing more written.")

        host = urlsplit(row["url"]).hostname or ""
        try:
            if ext in (".html", ".htm"):
                lines = extract_html(data, host)
            elif ext == ".xml":
                lines = extract_xml(data)
            elif ext == ".pdf":
                lines = extract_pdf(raw_path)
            else:
                skipped.append((row["local_path"], f"{ext}: no extractor for this file type"))
                continue
        except (ValueError, ET.ParseError, PdfReadError) as exc:
            failed.append((row["local_path"], str(exc)))
            continue
        if not lines:
            failed.append((row["local_path"], "no text extracted"))
            continue

        header = [
            f"source_url: {row['url']}",
            f"final_url: {row.get('final_url', '')}",
            f"raw_file: {row['local_path']}",
            f"raw_sha256: {row['sha256']}",
            f"retrieved_at_utc: {row['retrieved_at_utc']}",
            f"page_last_updated: {row['page_last_updated']}",
            f"requested_as_of: {row.get('requested_as_of', '')}",
            f"actual_as_of: {row.get('actual_as_of', '')}",
            "extracted_by: scripts/extract_text.py",
            "---",
        ]
        out_path = TEXT_DIR / (rel.as_posix() + ".txt")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(header + lines) + "\n")
        written.append((out_path.relative_to(ROOT).as_posix(), len(lines)))

    for path, n in written:
        print(f"wrote   {path}  ({n} lines)")
    for path, reason in skipped:
        print(f"skipped {path}  [{reason}]")
    for path, reason in failed:
        print(f"FAILED  {path}  [{reason}]")
    print(f"\nWritten: {len(written)}   Skipped: {len(skipped)}   Failed: {len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
