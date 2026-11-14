"""Tests for the items and index freeze checks in evals/run_main.py. Run: python evals/test_run_main.py.

Uses temporary copies only; never touches items/items.csv, items/items_freeze.json or index/.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_main import (INDEX, ITEMS, MAIN_SET, ROOT, check_index_frozen, check_items_frozen, freeze_record,  # noqa: E402
                      precheck_problems, prepare, sha256_of, to_resume)

TESTS = []


def test(f):
    TESTS.append(f)
    return f


def setup(tmp):
    items = Path(tmp) / "items.csv"
    shutil.copyfile(ITEMS, items)
    return items, Path(tmp) / "items_freeze.json"


def write_freeze(path, **fields):
    path.write_text(json.dumps(fields), encoding="utf-8")


@test
def missing_freeze_file_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        items, freeze = setup(tmp)
        ok, message, _ = check_items_frozen(items, freeze)
        assert not ok and "does not exist" in message


@test
def matching_checksum_passes():
    with tempfile.TemporaryDirectory() as tmp:
        items, freeze = setup(tmp)
        write_freeze(freeze, items_sha256=sha256_of(items), approved_on="2026-11-08", approved_by="sai")
        ok, message, record = check_items_frozen(items, freeze)
        assert ok and record["approved_by"] == "sai" and "2026-11-08" in message


@test
def one_changed_character_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        items, freeze = setup(tmp)
        write_freeze(freeze, items_sha256=sha256_of(items), approved_on="2026-11-08", approved_by="sai")
        data = items.read_bytes()
        i = data.index(b"?")
        items.write_bytes(data[:i] + b"." + data[i + 1:])
        ok, message, _ = check_items_frozen(items, freeze)
        assert not ok and "changed since it was frozen" in message


@test
def line_ending_change_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        items, freeze = setup(tmp)
        write_freeze(freeze, items_sha256=sha256_of(items), approved_on="2026-11-08", approved_by="sai")
        data = items.read_bytes()  # flip line endings: CRLF -> LF, or LF -> CRLF
        items.write_bytes(data.replace(b"\r\n", b"\n") if b"\r\n" in data else data.replace(b"\n", b"\r\n"))
        assert sha256_of(items) != json.loads(freeze.read_text())["items_sha256"]
        assert not check_items_frozen(items, freeze)[0]


@test
def incomplete_or_broken_freeze_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        items, freeze = setup(tmp)
        write_freeze(freeze, items_sha256=sha256_of(items), approved_on="2026-11-08")  # no approved_by
        ok, message, _ = check_items_frozen(items, freeze)
        assert not ok and "approved_by" in message
        freeze.write_text("{not json", encoding="utf-8")
        assert not check_items_frozen(items, freeze)[0]


def frozen_index(tmp):
    """A copy of index/ and a freeze record made from it."""
    index = Path(tmp) / "index"
    shutil.copytree(INDEX, index)
    items, _ = setup(tmp)
    return index, freeze_record("2026-11-01", "sai", items, index)


@test
def freeze_records_index_and_git_commit():
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        build_info = json.loads((index / "build_info.json").read_text(encoding="utf-8"))
        assert record["git_commit"] == head and len(head) == 40
        assert record["index_chunks_sha256"] == build_info["chunks_sha256"]  # the value the logs record
        assert "build_info.json" not in record["index_files_sha256"]
        assert {"chunks.jsonl", "bm25_ids.json", "bm25/params.index.json"} <= set(record["index_files_sha256"])
        ok, message = check_index_frozen(record, index)
        assert ok, message


@test
def index_one_byte_change_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        data = (index / "chunks.jsonl").read_bytes()
        i = data.index(b"F-1")
        (index / "chunks.jsonl").write_bytes(data[:i] + b"J-1" + data[i + 3:])
        ok, message = check_index_frozen(record, index)
        assert not ok and "chunks.jsonl (changed)" in message


@test
def index_missing_or_extra_file_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        (index / "bm25_ids.json").unlink()
        ok, message = check_index_frozen(record, index)
        assert not ok and "bm25_ids.json (missing)" in message
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        (index / "bm25" / "extra.npy").write_bytes(b"x")
        ok, message = check_index_frozen(record, index)
        assert not ok and "bm25/extra.npy (new)" in message
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        shutil.rmtree(index)
        assert not check_index_frozen(record, index)[0]


@test
def rebuild_time_alone_passes():
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        info = json.loads((index / "build_info.json").read_text(encoding="utf-8"))
        info["built_utc"] = "2026-11-01T00:00:00Z"
        (index / "build_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
        assert check_index_frozen(record, index)[0]


@test
def freeze_without_index_checksum_refuses():
    with tempfile.TemporaryDirectory() as tmp:
        index, record = frozen_index(tmp)
        del record["index_files_sha256"]
        ok, message = check_index_frozen(record, index)
        assert not ok and "no index checksum" in message


@test
def resume_picks_the_newest_unfinished_log_without_a_finished_one():
    entries = [("a", 1, "bm25", "success"),
               ("b", 2, "closed_book", "started"), ("c", 2, "closed_book", "success"),  # already resumed
               ("d", 2, "gold", "started"), ("e", 2, "gold", "cancelled"),             # two attempts: newest
               ("f", 3, "bm25", "error")]
    assert [e[0] for e in to_resume(entries)] == ["e", "f"]
    assert to_resume([("a", 1, "bm25", "success")]) == []


@test
def precheck_rules():
    good = "ANSWER: 60 days\nPREMISE: TRUE\nCITATION: 8 CFR 214.2(f)(5)(iv)"
    assert precheck_problems([("c1", good, False)]) == []
    assert precheck_problems([("c1", "Sure.\n" + good, False)]) == []  # a short preamble is fine
    assert "does not parse" in precheck_problems([("c1", "Okay, let me think step by step about the rule", False)])[0]
    assert "thinking" in precheck_problems([("c1", "<think>hmm</think>\n" + good, False)])[0]
    assert "thinking" in precheck_problems([("c1", "I reason here.\n</think>\n" + good, False)])[0]  # lone closing tag
    assert "thinking" in precheck_problems([("c1", "First, " + "the sources say this. " * 12 + "\n" + good, False)])[0]
    assert "thinking" in precheck_problems([("c1", good, True)])[0]  # thinking tokens or reasoning content reported


@test
def main_set_rules():
    args = lambda key, rehearsal: argparse.Namespace(model_key=key, rehearsal=rehearsal)
    assert prepare(args("qwen3-8b", False)) is None  # not in the main set, no --rehearsal: refused
    for key in MAIN_SET:
        assert prepare(args(key, True)) is None  # main-set model in rehearsal mode: refused
    assert prepare(args("no-such-model", True)) is None


if __name__ == "__main__":
    for t in TESTS:
        t()
    print(f"all {len(TESTS)} tests passed")
