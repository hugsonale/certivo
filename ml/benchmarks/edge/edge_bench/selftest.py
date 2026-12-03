"""Builds a tiny benchmark from generated test patterns (no people) and scores random predictions.
The numbers mean NOTHING. This only proves the pipeline runs end to end on this computer."""
import json
import random
import subprocess
import tempfile
from pathlib import Path

from .build import build
from .degrade import FFMPEG
from .report import score, to_markdown


def make_patterns(folder, n_people=4, seconds=3):
    folder = Path(folder)
    rows = [json.dumps({"benchmark_kind": "edge", "schema": 1, "name": "selftest"})]
    for i in range(n_people):
        for label in ("genuine", "synthetic"):
            cid = f"p{i}_{label}"
            subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                            f"testsrc2=size=320x240:rate=30:duration={seconds}", "-pix_fmt", "yuv420p",
                            "-c:v", "libx264", "-qp", "10", str(folder / f"{cid}.mp4")], check=True)
            rows.append(json.dumps({"clip_id": cid, "path": f"{cid}.mp4", "label": label,
                                    "split": "val" if i < 2 else "test", "participant_id": f"P{i}",
                                    "dataset_id": "SYNTHETIC-HARNESS-TEST", "camera": f"cam{i % 2}",
                                    "device_tier": "test"}))
    (folder / "manifest.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return folder / "manifest.jsonl"


def run():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        manifest = make_patterns(tmp)
        doc = build(manifest, tmp / "bench")
        rng = random.Random(0)
        (tmp / "pred.jsonl").write_text(
            "\n".join(json.dumps({"clip_id": e["clip_id"], "condition_id": e["condition_id"], "score": rng.random()})
                      for e in doc["entries"]) + "\n", encoding="utf-8")
        rep = score(tmp / "bench", tmp / "pred.jsonl", "selftest-random", "0", resamples=50)
        print(to_markdown(rep))
        print("SELFTEST PASSED: the pipeline ran end to end. The numbers above are random and mean nothing.")
