"""Item-level and clustered statistics (PLAN_JTR.md B1, after the AIDA2J review of 2026-12-05).

Replies to the same question are not independent: each item is asked by several models, three
times each (v1.0), or in several tools (v1.1). So the unit of uncertainty is the item:

- majority_count: how many items were answered correctly in more than half of their replies;
  an interval on that count has the honest n (the number of items).
- cluster_bootstrap: a percentile 95% interval for the pooled share of replies, resampling
  items with replacement and keeping all replies of an item together.
- paired_cluster_bootstrap: the same for the difference between two conditions on the same items.

With few items (8 blocked items), a bootstrap interval is itself unstable; the paper says so and
reports the item counts first. Plain Python, fixed seed, so the numbers are reproducible.
"""
import random

B = 10_000
SEED = 20261205


def groups_by(rows, cluster, value):
    """{cluster: [0/1, ...]} from rows; rows where value(r) is None are left out."""
    out = {}
    for r in rows:
        v = value(r)
        if v is not None:
            out.setdefault(cluster(r), []).append(1 if v else 0)
    return out


def share(groups):
    """Pooled share over all values of all clusters (None if there are none)."""
    n = sum(len(v) for v in groups.values())
    return sum(sum(v) for v in groups.values()) / n if n else None


def majority_count(groups):
    """(k, n): clusters whose share is above one half (a tie does not count), out of all clusters."""
    return sum(1 for v in groups.values() if 2 * sum(v) > len(v)), len(groups)


def _quantile(sorted_stats, p):
    i = round(p * (len(sorted_stats) - 1))
    return sorted_stats[min(len(sorted_stats) - 1, max(0, i))]


def cluster_bootstrap(groups, b=B, seed=SEED):
    """Percentile 95% interval (lo, hi) of the pooled share, resampling clusters; None if empty."""
    keys = sorted(groups)
    if not keys:
        return None
    sums = [(sum(groups[k]), len(groups[k])) for k in keys]
    rng = random.Random(seed)
    stats = []
    for _ in range(b):
        s = n = 0
        for _ in keys:
            a, m = sums[rng.randrange(len(keys))]
            s, n = s + a, n + m
        stats.append(s / n)
    stats.sort()
    return _quantile(stats, 0.025), _quantile(stats, 0.975)


def paired_cluster_bootstrap(groups_a, groups_b, b=B, seed=SEED):
    """Pooled share in B minus pooled share in A over the clusters both have, and its percentile 95%
    interval, resampling those clusters: (diff, lo, hi), or None if they share no cluster."""
    keys = sorted(set(groups_a) & set(groups_b))
    if not keys:
        return None
    sa = [(sum(groups_a[k]), len(groups_a[k])) for k in keys]
    sb = [(sum(groups_b[k]), len(groups_b[k])) for k in keys]
    diff = sum(s for s, _ in sb) / sum(n for _, n in sb) - sum(s for s, _ in sa) / sum(n for _, n in sa)
    rng = random.Random(seed)
    stats = []
    for _ in range(b):
        a1 = a2 = b1 = b2 = 0
        for _ in keys:
            i = rng.randrange(len(keys))
            a1, a2 = a1 + sa[i][0], a2 + sa[i][1]
            b1, b2 = b1 + sb[i][0], b2 + sb[i][1]
        stats.append(b1 / b2 - a1 / a2)
    stats.sort()
    return diff, _quantile(stats, 0.025), _quantile(stats, 0.975)
