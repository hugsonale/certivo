import argparse
import json
import sys
from pathlib import Path

from .build import build
from .manifest import ManifestError, load_manifest
from .report import ScoreError, score, to_markdown


def main(argv=None):
    p = argparse.ArgumentParser(prog="edge_bench", description="Certivo edge evaluation benchmark (P0-32)")
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check a manifest, including the licence guard")
    v.add_argument("manifest")
    b = sub.add_parser("build", help="degrade every clip under every condition")
    b.add_argument("manifest")
    b.add_argument("--out", required=True)
    b.add_argument("--conditions")
    b.add_argument("--limit-clips", type=int)
    s = sub.add_parser("score", help="score predictions against a built benchmark")
    s.add_argument("--benchmark", required=True)
    s.add_argument("--predictions", required=True)
    s.add_argument("--model-id", required=True)
    s.add_argument("--model-version", required=True)
    s.add_argument("--threshold", default="val-eer", help="a number from 0 to 1, or val-eer (default)")
    s.add_argument("--out", required=True, help="folder for report.json and report.md")
    s.add_argument("--resamples", type=int, default=1000)
    sub.add_parser("selftest", help="end-to-end check on generated test patterns (needs ffmpeg)")
    a = p.parse_args(argv)
    try:
        if a.cmd == "validate":
            _, clips, sha = load_manifest(a.manifest)
            print(f"OK: {len(clips)} clips, manifest sha256 {sha[:12]}")
        elif a.cmd == "build":
            doc = build(a.manifest, a.out, a.conditions, a.limit_clips)
            print(f"Built {len(doc['entries'])} clips as {doc['benchmark_version']}")
        elif a.cmd == "score":
            rep = score(a.benchmark, a.predictions, a.model_id, a.model_version, a.threshold, a.resamples)
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
            (out / "report.md").write_text(to_markdown(rep), encoding="utf-8")
            print(f"Wrote {out / 'report.md'}")
        elif a.cmd == "selftest":
            from .selftest import run
            run()
    except (ManifestError, ScoreError, ValueError, RuntimeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    return 0
