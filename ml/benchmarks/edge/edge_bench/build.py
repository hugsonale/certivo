"""Build a versioned benchmark: degrade every clip under every condition, record hashes."""
import hashlib
import json
from pathlib import Path

from . import GENERATOR_VERSION
from .conditions import load_conditions
from .degrade import DegradeError, degrade, ffmpeg_available, ffmpeg_version
from .manifest import load_manifest


def benchmark_version(manifest_sha, conditions_sha):
    h = hashlib.sha256(f"{GENERATOR_VERSION}|{manifest_sha}|{conditions_sha}".encode()).hexdigest()[:8]
    return f"edge-bench-{GENERATOR_VERSION}+{h}"


def build(manifest_path, out_dir, conditions_path=None, limit_clips=None, allowlist=None):
    if not ffmpeg_available():
        raise DegradeError("ffmpeg and ffprobe were not found on this computer. Install ffmpeg and try again.")
    header, clips, manifest_sha = load_manifest(manifest_path, allowlist)
    cset = load_conditions(conditions_path)
    if limit_clips:
        clips = clips[:limit_clips]
    base = Path(manifest_path).resolve().parent
    out = Path(out_dir)
    entries = []
    for clip in clips:
        src = Path(clip.path)
        src = src if src.is_absolute() else base / src
        if not src.exists():
            raise DegradeError(f"Source clip not found: {src}")
        for cond in cset.conditions:
            dst = out / "clips" / cond.id / f"{clip.clip_id}.mkv"
            rec = degrade(src, dst, cond, clip.clip_id, cset.fps, cset.keyframe_interval, out / "_work")
            rec["path"] = dst.relative_to(out).as_posix()
            entries.append(rec)
    version = benchmark_version(manifest_sha, cset.sha256)
    doc = {
        "benchmark_kind": "edge", "benchmark_version": version, "generator_version": GENERATOR_VERSION,
        "ffmpeg": ffmpeg_version(), "manifest_sha256": manifest_sha, "conditions_sha256": cset.sha256,
        "conditions_version": cset.version, "fps": cset.fps,
        "conditions": [c.id for c in cset.conditions],
        "clips": {c.clip_id: {"label": c.label, "split": c.split, "participant_id": c.participant_id,
                               "camera": c.camera, "device_tier": c.device_tier, "dataset_id": c.dataset_id}
                  for c in clips},
        "entries": entries,
    }
    (out / "benchmark.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    test_ids = {c.clip_id for c in clips if c.split == "test"}
    lines = sorted(f"{e['sha256']}  {e['path']}" for e in entries if e["clip_id"] in test_ids)
    (out / "test_hashes.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")  # never train on these
    return doc
