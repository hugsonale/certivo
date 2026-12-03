"""Metrics. Convention: score = confidence the face is GENUINE, in [0, 1]. Genuine is the positive class.
A clip is accepted as genuine when score >= threshold.
FAR = share of synthetic clips accepted as genuine.  FRR = share of genuine clips rejected."""
import numpy as np

METRIC_NAMES = ("accuracy", "balanced_accuracy", "far", "frr", "auc", "ece")


def _prep(scores, y):
    s = np.asarray(scores, dtype=float)
    y = np.asarray(y, dtype=int)
    if s.shape != y.shape or s.ndim != 1:
        raise ValueError("scores and labels must be 1-D and the same length")
    if not np.all(np.isfinite(s)) or s.min(initial=0) < 0 or s.max(initial=1) > 1:
        raise ValueError("scores must be finite and within [0, 1]")
    if not set(np.unique(y)) <= {0, 1}:
        raise ValueError("labels must be 0 (synthetic) or 1 (genuine)")
    return s, y


def auc(scores, y):
    """Probability a random genuine clip scores above a random synthetic one (ties count half)."""
    s, y = _prep(scores, y)
    n_pos, n_neg = int((y == 1).sum()), int((y == 0).sum())
    if n_pos == 0 or n_neg == 0:
        return None
    _, inv, counts = np.unique(s, return_inverse=True, return_counts=True)
    cum = np.cumsum(counts)
    avg_rank = cum - (counts - 1) / 2.0  # average 1-based rank per distinct score
    ranks = avg_rank[inv]
    return float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def ece(scores, y, bins=15):
    """Expected calibration error for P(genuine): weighted gap between mean score and genuine rate per bin."""
    s, y = _prep(scores, y)
    if len(s) == 0:
        return None
    idx = np.minimum((s * bins).astype(int), bins - 1)
    total = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            total += m.sum() / len(s) * abs(s[m].mean() - y[m].mean())
    return float(total)


def rates(scores, y, threshold):
    s, y = _prep(scores, y)
    accept = s >= threshold
    n_pos, n_neg = int((y == 1).sum()), int((y == 0).sum())
    far = float((accept & (y == 0)).sum() / n_neg) if n_neg else None
    frr = float((~accept & (y == 1)).sum() / n_pos) if n_pos else None
    acc = float(((accept & (y == 1)) | (~accept & (y == 0))).sum() / len(s)) if len(s) else None
    bal = (1 - (far + frr) / 2) if (far is not None and frr is not None) else None
    return {"accuracy": acc, "balanced_accuracy": bal, "far": far, "frr": frr}


def summarise(scores, y, threshold):
    s, y = _prep(scores, y)
    out = {"n": int(len(s)), "n_genuine": int((y == 1).sum()), "n_synthetic": int((y == 0).sum())}
    out.update(rates(s, y, threshold))
    out["auc"] = auc(s, y)
    out["ece"] = ece(s, y)
    return out


def eer_threshold(scores, y):
    """Threshold where FAR and FRR are closest. Needs both classes. Use validation data only."""
    s, y = _prep(scores, y)
    if (y == 1).sum() == 0 or (y == 0).sum() == 0:
        raise ValueError("Need both genuine and synthetic clips to choose a threshold")
    best, best_gap = None, 9.0
    for t in np.unique(s):
        r = rates(s, y, float(t))
        gap = abs(r["far"] - r["frr"])
        if gap < best_gap:
            best, best_gap = float(t), gap
    return best


def cluster_bootstrap(scores, y, groups, threshold, resamples=1000, seed=0, alpha=0.05):
    """95% intervals by resampling whole participants (clips from one person are not independent)."""
    s, y = _prep(scores, y)
    g = np.asarray(groups)
    members = {k: np.flatnonzero(g == k) for k in np.unique(g)}
    keys = list(members)
    rng = np.random.default_rng(seed)
    draws = {m: [] for m in METRIC_NAMES}
    for _ in range(resamples):
        pick = rng.integers(0, len(keys), len(keys))
        idx = np.concatenate([members[keys[i]] for i in pick])
        r = summarise(s[idx], y[idx], threshold)
        for m in METRIC_NAMES:
            if r[m] is not None:
                draws[m].append(r[m])
    out = {}
    for m, v in draws.items():
        out[m] = [float(np.quantile(v, alpha / 2)), float(np.quantile(v, 1 - alpha / 2))] if len(v) >= resamples * 0.9 else None
    return out
