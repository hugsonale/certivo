"""Benchmark manifest: a JSON Lines file. Line 1 is a header, every other line is one clip."""
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from . import BENCHMARK_KIND
from .datasets import check_dataset, load_allowlist

LABELS = ("genuine", "synthetic")
SPLITS = ("val", "test")
REQUIRED = ("clip_id", "path", "label", "split", "participant_id", "dataset_id")


class ManifestError(ValueError):
    pass


@dataclass(frozen=True)
class Clip:
    clip_id: str
    path: str
    label: str
    split: str
    participant_id: str
    dataset_id: str
    camera: str = "unknown"
    device_tier: str = "unknown"


def load_manifest(path, allowlist=None):
    """Read and validate. Returns (header, clips, sha256_of_file)."""
    raw = Path(path).read_bytes()
    lines = [ln for ln in raw.decode("utf-8").splitlines() if ln.strip()]
    if not lines:
        raise ManifestError("Manifest is empty.")
    header = json.loads(lines[0])
    if header.get("benchmark_kind") != BENCHMARK_KIND:
        raise ManifestError(
            f"Header must say benchmark_kind '{BENCHMARK_KIND}' (the edge benchmark is kept separate "
            f"from any server benchmark). Got: {header.get('benchmark_kind')!r}"
        )
    allowlist = allowlist if allowlist is not None else load_allowlist()
    clips, seen, split_of = [], set(), {}
    for i, ln in enumerate(lines[1:], start=2):
        row = json.loads(ln)
        missing = [k for k in REQUIRED if not row.get(k)]
        if missing:
            raise ManifestError(f"Line {i}: missing {missing}")
        if row["label"] not in LABELS:
            raise ManifestError(f"Line {i}: label must be one of {LABELS}")
        if row["split"] not in SPLITS:
            raise ManifestError(f"Line {i}: split must be one of {SPLITS}")
        if row["clip_id"] in seen:
            raise ManifestError(f"Line {i}: duplicate clip_id {row['clip_id']}")
        seen.add(row["clip_id"])
        check_dataset(row["dataset_id"], allowlist)
        pid, sp = row["participant_id"], row["split"]
        if split_of.setdefault(pid, sp) != sp:
            raise ManifestError(
                f"Line {i}: participant {pid} appears in both val and test. Split by person, never by clip."
            )
        clips.append(Clip(**{k: row[k] for k in REQUIRED}, camera=row.get("camera", "unknown"),
                          device_tier=row.get("device_tier", "unknown")))
    if not clips:
        raise ManifestError("Manifest has a header but no clips.")
    return header, clips, hashlib.sha256(raw).hexdigest()
