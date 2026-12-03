"""Score a model's predictions against a built benchmark and write an internal report."""
import json
import math
from pathlib import Path

import numpy as np

from . import metrics

MIN_PARTICIPANTS_WARNING = 30


class ScoreError(ValueError):
    pass


def load_predictions(path):
    preds = {}
    for i, ln in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not ln.strip():
            continue
        r = json.loads(ln)
        key = (r["clip_id"], r["condition_id"])
        if key in preds:
            raise ScoreError(f"Predictions line {i}: duplicate {key}")
        s = r["score"]
        if not isinstance(s, (int, float)) or not math.isfinite(s) or not 0 <= s <= 1:
            raise ScoreError(f"Predictions line {i}: score must be a number from 0 to 1")
        preds[key] = float(s)
    return preds


def _join(bench, preds):
    rows, missing = [], 0
    for e in bench["entries"]:
        key = (e["clip_id"], e["condition_id"])
        if key not in preds:
            missing += 1
            continue
        c = bench["clips"][e["clip_id"]]
        rows.append({**c, "clip_id": e["clip_id"], "condition_id": e["condition_id"],
                     "score": preds[key], "y": 1 if c["label"] == "genuine" else 0})
    if missing:
        raise ScoreError(f"Predictions are missing for {missing} of {len(bench['entries'])} clip/condition pairs. "
                         "Every pair must have a score; nothing is skipped silently.")
    extra = set(preds) - {(e["clip_id"], e["condition_id"]) for e in bench["entries"]}
    if extra:
        raise ScoreError(f"Predictions contain {len(extra)} pairs that are not in the benchmark.")
    return rows


def _block(rows, thr, resamples):
    s = [r["score"] for r in rows]
    y = [r["y"] for r in rows]
    out = metrics.summarise(s, y, thr)
    out["n_participants"] = len({r["participant_id"] for r in rows})
    out["ci95"] = metrics.cluster_bootstrap(s, y, [r["participant_id"] for r in rows], thr, resamples) if rows else {}
    return out


def score(benchmark_dir, predictions_path, model_id, model_version, threshold="val-eer", resamples=1000):
    bench = json.loads((Path(benchmark_dir) / "benchmark.json").read_text(encoding="utf-8"))
    rows = _join(bench, load_predictions(predictions_path))
    val_clean = [r for r in rows if r["split"] == "val" and r["condition_id"] == "clean"]
    if threshold == "val-eer":
        if not val_clean:
            raise ScoreError("No validation clips in the 'clean' condition, so no threshold can be chosen. "
                             "Pass a fixed --threshold instead.")
        thr = metrics.eer_threshold([r["score"] for r in val_clean], [r["y"] for r in val_clean])
        thr_source = "equal-error point on validation split, clean condition"
    else:
        thr, thr_source = float(threshold), "fixed value supplied by the user"
    test = [r for r in rows if r["split"] == "test"]
    if not test:
        raise ScoreError("The benchmark has no test-split clips.")
    per_cond = {c: _block([r for r in test if r["condition_id"] == c], thr, resamples)
                for c in bench["conditions"] if any(r["condition_id"] == c for r in test)}
    groups = {}
    for key in ("camera", "device_tier"):
        for val in sorted({r[key] for r in test}):
            groups[f"{key}={val}"] = _block([r for r in test if r[key] == val], thr, resamples)
    warnings = []
    n_part = len({r["participant_id"] for r in test})
    if n_part < MIN_PARTICIPANTS_WARNING:
        warnings.append(f"Only {n_part} test participants. Too few to conclude anything; treat every number as a "
                        "check that the pipeline works, not a result.")
    for c, b in per_cond.items():
        if b["auc"] is None:
            warnings.append(f"Condition {c} lacks one of the two classes, so AUC is undefined.")
    return {
        "benchmark_version": bench["benchmark_version"], "benchmark_kind": bench["benchmark_kind"],
        "model_id": model_id, "model_version": model_version,
        "threshold": thr, "threshold_source": thr_source,
        "split_scored": "test", "pooled_all_conditions": _block(test, thr, resamples),
        "per_condition": per_cond, "per_group_pooled": groups, "warnings": warnings,
        "notice": "INTERNAL. No accuracy, speed or privacy claim may be made from this report. "
                  "Claims need an entry in the claims register (Master Build Guide part 11.2).",
    }


def _f(v):
    return "n/a" if v is None else f"{v:.3f}"


def _ci(b, m):
    ci = b["ci95"].get(m) if b.get("ci95") else None
    return "" if not ci else f" [{ci[0]:.3f}, {ci[1]:.3f}]"


def to_markdown(rep):
    L = [f"# Edge benchmark report", "",
         f"- Benchmark: `{rep['benchmark_version']}`", f"- Model: `{rep['model_id']}` version `{rep['model_version']}`",
         f"- Threshold: {rep['threshold']:.4f} ({rep['threshold_source']})", f"- Scored split: {rep['split_scored']}", ""]
    if rep["warnings"]:
        L += ["## Warnings", ""] + [f"- {w}" for w in rep["warnings"]] + [""]

    def table(title, items):
        L.extend([f"## {title}", "", "| Name | Clips | People | Accuracy | FAR | FRR | AUC | Calibration error |",
                  "| :--- | ---: | ---: | :--- | :--- | :--- | :--- | :--- |"])
        for name, b in items:
            L.append(f"| {name} | {b['n']} | {b['n_participants']} | {_f(b['accuracy'])}{_ci(b, 'accuracy')} | "
                     f"{_f(b['far'])}{_ci(b, 'far')} | {_f(b['frr'])}{_ci(b, 'frr')} | {_f(b['auc'])}{_ci(b, 'auc')} | "
                     f"{_f(b['ece'])}{_ci(b, 'ece')} |")
        L.append("")

    table("All conditions pooled", [("pooled", rep["pooled_all_conditions"])])
    table("By condition", list(rep["per_condition"].items()))
    table("By camera and device tier (pooled over conditions)", list(rep["per_group_pooled"].items()))
    L += ["Intervals are 95% ranges from resampling whole participants.", "", f"**{rep['notice']}**", ""]
    return "\n".join(L)
