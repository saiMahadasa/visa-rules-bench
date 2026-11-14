"""Tests for the paragraph-level tags (sources/paragraph_tags.csv, scripts/build_index.py).
Run: python evals/test_paragraph_tags.py (needs the built index in index/)."""

import csv
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_index  # noqa: E402

USCIS_CH5 = "www.uscis.gov/20261026T200945Z_policy-manual_volume-2-part-f-chapter-5.html.txt"
EXPECTED = {f"{USCIS_CH5}#L167", f"{USCIS_CH5}#L169", f"{USCIS_CH5}#L172"}
TESTS = []


def test(f):
    TESTS.append(f)
    return f


def stops(f):
    try:
        f()
    except SystemExit:
        return True
    return False


@test
def only_the_three_chunks_get_stale_from_paragraph_tags():
    """In the built index, the stale chunks outside files tagged stale as a whole are exactly
    the three USCIS Policy Manual ch. 5 paragraphs."""
    with open(ROOT / "sources" / "corpus_tags.csv", newline="", encoding="utf-8") as f:
        file_stale = {r["text_file"] for r in csv.DictReader(f) if "stale" in r["file_tags"].split()}
    chunks = [json.loads(line) for line in open(ROOT / "index" / "chunks.jsonl", encoding="utf-8")]
    para_stale = {c["id"] for c in chunks if "stale" in c["tags"] and c["text_file"] not in file_stale}
    assert para_stale == EXPECTED, sorted(para_stale ^ EXPECTED)
    rows = build_index.read_paragraph_tags()
    assert len(rows) == 3 and all(r["tag"] == "stale" and r["text_file"] == USCIS_CH5 for r in rows), rows
    info = json.loads((ROOT / "index" / "build_info.json").read_text(encoding="utf-8"))
    assert info["paragraph_tags_sha256"] == build_index.hashlib.sha256(build_index.PARAGRAPH_TAGS.read_bytes()).hexdigest()


@test
def matching_rules():
    """tag_paragraphs on a small made-up file: one chunk tagged; bad rows stop the build."""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "a.txt").write_text("source_url: x\n---\nFirst paragraph here.\nSecond paragraph, October 1.\n",
                                       encoding="utf-8")
        chunks = [{"id": "a.txt#L1", "text_file": "a.txt", "text": "First paragraph here.", "tags": []},
                  {"id": "a.txt#L2", "text_file": "a.txt", "text": "Second paragraph, October 1.", "tags": []}]
        row = {"text_file": "a.txt", "paragraph": "Second paragraph, October 1.", "tag": "stale", "reason": "r"}
        tagged = build_index.tag_paragraphs(chunks, [row], text_dir=d)
        assert [c["id"] for _, c in tagged] == ["a.txt#L2"]
        assert chunks[0]["tags"] == [] and chunks[1]["tags"] == ["stale"]
        assert stops(lambda: build_index.tag_paragraphs(chunks, [dict(row, tag="blocked_text")], text_dir=d))
        assert stops(lambda: build_index.tag_paragraphs(chunks, [dict(row, paragraph="Second paragraph")], text_dir=d))
        assert stops(lambda: build_index.tag_paragraphs(chunks, [dict(row, paragraph="Not in the file.")], text_dir=d))
        two = chunks + [{"id": "a.txt#L9", "text_file": "a.txt", "text": "x / Second paragraph, October 1.", "tags": []}]
        assert stops(lambda: build_index.tag_paragraphs(two, [row], text_dir=d))


if __name__ == "__main__":
    for t in TESTS:
        t()
    print(f"all {len(TESTS)} tests passed")
