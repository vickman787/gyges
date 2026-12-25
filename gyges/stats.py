import random
from statistics import mean


def bootstrap_ci(diffs, n=10000, seed=1):
    rng = random.Random(seed)
    means = sorted(mean(rng.choices(diffs, k=len(diffs))) for _ in range(n))
    return means[int(n * 0.025)], means[int(n * 0.975) - 1]


def compare(a, b):
    """a and b: {pair: skipped}. Returns b minus a on the pairs both groups finished."""
    pairs = sorted(set(a) & set(b))
    diffs = [b[p] - a[p] for p in pairs]
    lo, hi = bootstrap_ci(diffs)
    d = mean(diffs)
    verdict = "no_clear_difference"
    if lo > 0 and d >= 0.5:
        verdict = "skipped_more"
    elif hi < 0 and d <= -0.5:
        verdict = "skipped_less"
    return {"pairs": len(pairs), "mean_difference": round(d, 2), "ci95": [round(lo, 2), round(hi, 2)], "verdict": verdict}
