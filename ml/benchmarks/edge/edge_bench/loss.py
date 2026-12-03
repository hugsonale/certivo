"""Burst packet-loss schedule (Gilbert-Elliott) and the ffmpeg expression that applies it."""
import hashlib
import random


def drop_indices(n_packets, loss_rate, mean_burst, seed_key):
    """Deterministic list of packet indexes to drop. Packet 0 (the first key frame) is always kept."""
    if loss_rate <= 0 or n_packets < 2:
        return []
    if not 0 < loss_rate < 0.5:
        raise ValueError("loss_rate must be between 0 and 0.5")
    if mean_burst < 1:
        raise ValueError("mean_burst must be at least 1")
    rng = random.Random(int.from_bytes(hashlib.sha256(seed_key.encode()).digest()[:8], "big"))
    p_bad_to_good = 1.0 / mean_burst
    p_good_to_bad = loss_rate * p_bad_to_good / (1.0 - loss_rate)  # stationary loss == loss_rate
    bad, dropped = False, []
    for i in range(1, n_packets):
        bad = (rng.random() >= p_bad_to_good) if bad else (rng.random() < p_good_to_bad)
        if bad:
            dropped.append(i)
    return dropped


def to_ffmpeg_expr(indices):
    """Compact 'between(n,a,b)+...' expression for the ffmpeg noise bitstream filter."""
    if not indices:
        return ""
    runs, start, prev = [], indices[0], indices[0]
    for i in indices[1:]:
        if i == prev + 1:
            prev = i
            continue
        runs.append((start, prev))
        start = prev = i
    runs.append((start, prev))
    return "+".join(f"between(n,{a},{b})" for a, b in runs)
