"""Tests for paper/cluster_stats.py. Run: python paper/test_cluster_stats.py"""
import sys

import cluster_stats as cs

TESTS = []


def test(f):
    TESTS.append(f)
    return f


@test
def groups_and_share():
    rows = [{"id": "a", "ok": True}, {"id": "a", "ok": False}, {"id": "b", "ok": True}, {"id": "b", "ok": None}]
    g = cs.groups_by(rows, lambda r: r["id"], lambda r: r["ok"])
    assert g == {"a": [1, 0], "b": [1]}
    assert cs.share(g) == 2 / 3
    assert cs.share({}) is None


@test
def majority_ties_do_not_count():
    g = {"a": [1, 1, 0], "b": [1, 0], "c": [0, 0, 1], "d": [1]}
    assert cs.majority_count(g) == (2, 4)  # a and d; b is a tie, c is a minority


@test
def identical_clusters_give_a_zero_width_interval():
    g = {i: [1, 0, 1] for i in "abcdefgh"}
    lo, hi = cs.cluster_bootstrap(g, b=500)
    assert lo == hi == 2 / 3


@test
def bootstrap_is_reproducible_and_inside_0_1():
    g = {"a": [1, 1, 1], "b": [0, 0, 0], "c": [1, 0, 1], "d": [0, 1, 0], "e": [1, 1, 0]}
    first = cs.cluster_bootstrap(g, b=2000)
    assert first == cs.cluster_bootstrap(g, b=2000)  # fixed seed
    lo, hi = first
    assert 0 <= lo <= cs.share(g) <= hi <= 1
    assert cs.cluster_bootstrap({}) is None


@test
def clustered_interval_is_wider_than_treating_replies_as_independent():
    # 8 items, 15 replies each, items either all right or all wrong: the clustered interval
    # must be much wider than one for 120 independent replies (about +/- 9 points at 50%)
    g = {i: [1] * 15 if i % 2 else [0] * 15 for i in range(8)}
    lo, hi = cs.cluster_bootstrap(g, b=4000)
    assert hi - lo > 0.4


@test
def paired_difference():
    a = {"x": [1, 1, 1], "y": [1, 1, 0], "z": [0, 0, 0]}
    b = {"x": [0, 0, 0], "y": [1, 0, 0], "z": [0, 0, 0], "only_b": [1]}
    d, lo, hi = cs.paired_cluster_bootstrap(a, b, b=2000)
    assert abs(d - (1 / 9 - 5 / 9)) < 1e-12  # only the shared clusters count
    assert lo <= d <= hi <= 0
    assert cs.paired_cluster_bootstrap({"x": [1]}, {"y": [1]}) is None


if __name__ == "__main__":
    failed = 0
    for t in TESTS:
        try:
            t()
        except AssertionError:
            failed += 1
            print(f"FAILED: {t.__name__}")
            raise
    print(f"all {len(TESTS)} tests passed" if not failed else f"{failed} failed")
    sys.exit(1 if failed else 0)
