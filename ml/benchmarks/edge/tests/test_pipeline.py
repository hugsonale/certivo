import json
import random

import pytest

from edge_bench.build import build
from edge_bench.cli import main
from edge_bench.degrade import ffmpeg_available, probe
from edge_bench.report import ScoreError, score, to_markdown
from edge_bench.selftest import make_patterns

pytestmark = pytest.mark.skipif(not ffmpeg_available(), reason="ffmpeg and ffprobe are not installed")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    t = tmp_path_factory.mktemp("bench")
    manifest = make_patterns(t, n_people=4, seconds=2)
    doc = build(manifest, t / "out")
    return t, doc


def preds(doc, fn, path):
    path.write_text("\n".join(json.dumps({"clip_id": e["clip_id"], "condition_id": e["condition_id"],
                                         "score": fn(e)}) for e in doc["entries"]) + "\n")
    return path


def test_every_clip_and_condition_is_built_with_hashes(built):
    t, doc = built
    assert len(doc["entries"]) == 8 * len(doc["conditions"])
    assert all(len(e["sha256"]) == 64 and (t / "out" / e["path"]).exists() for e in doc["entries"])
    assert doc["benchmark_version"].startswith("edge-bench-0.1.0+")
    assert (t / "out" / "test_hashes.txt").read_text().count("\n") == 4 * len(doc["conditions"])


def test_packet_loss_is_applied_and_frame_count_is_kept(built):
    t, doc = built
    by = {(e["clip_id"], e["condition_id"]): e for e in doc["entries"]}
    assert by[("p0_genuine", "loss_10")]["dropped_packets"] > by[("p0_genuine", "loss_1")]["dropped_packets"] >= 0
    assert by[("p0_genuine", "codec_h264")]["dropped_packets"] == 0
    frames = {c: probe(t / "out" / by[("p0_genuine", c)]["path"])["packets"] for c in ("clean", "loss_10", "br_drop")}
    assert len(set(frames.values())) == 1  # losses show as freezes, the timeline length is unchanged


def test_degraded_clips_really_differ_from_clean(built):
    _, doc = built
    h = {(e["clip_id"], e["condition_id"]): e["sha256"] for e in doc["entries"]}
    assert h[("p0_genuine", "clean")] != h[("p0_genuine", "codec_h264")] != h[("p0_genuine", "light_dim")]


def test_rebuild_is_identical(built, tmp_path):
    t, doc = built
    again = build(t / "manifest.jsonl", tmp_path / "again", limit_clips=1)
    first = [e for e in doc["entries"] if e["clip_id"] == again["entries"][0]["clip_id"]]
    assert [e["sha256"] for e in again["entries"]] == [e["sha256"] for e in first]


def test_perfect_predictor_scores_perfectly(built, tmp_path):
    t, doc = built
    p = preds(doc, lambda e: 0.99 if doc["clips"][e["clip_id"]]["label"] == "genuine" else 0.01, tmp_path / "p.jsonl")
    rep = score(t / "out", p, "oracle", "1", resamples=50)
    b = rep["pooled_all_conditions"]
    assert b["auc"] == 1.0 and b["far"] == 0.0 and b["frr"] == 0.0 and b["accuracy"] == 1.0
    assert "No accuracy" in rep["notice"] and rep["warnings"]  # small-sample warning present
    assert "INTERNAL" in to_markdown(rep)


def test_threshold_ignores_test_scores(built, tmp_path):
    t, doc = built
    rng = random.Random(1)
    base = {(e["clip_id"], e["condition_id"]): rng.random() for e in doc["entries"]}
    a = preds(doc, lambda e: base[(e["clip_id"], e["condition_id"])], tmp_path / "a.jsonl")
    b = preds(doc, lambda e: base[(e["clip_id"], e["condition_id"])] if doc["clips"][e["clip_id"]]["split"] == "val"
              else 1 - base[(e["clip_id"], e["condition_id"])], tmp_path / "b.jsonl")
    assert score(t / "out", a, "m", "1", resamples=20)["threshold"] == score(t / "out", b, "m", "1", resamples=20)["threshold"]


def test_missing_or_extra_predictions_are_refused(built, tmp_path):
    t, doc = built
    p = preds(doc, lambda e: 0.5, tmp_path / "p.jsonl")
    lines = p.read_text().splitlines()
    (tmp_path / "short.jsonl").write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ScoreError, match="missing"):
        score(t / "out", tmp_path / "short.jsonl", "m", "1", resamples=5)
    (tmp_path / "extra.jsonl").write_text("\n".join(lines + [json.dumps({"clip_id": "zz", "condition_id": "clean", "score": 0.5})]) + "\n")
    with pytest.raises(ScoreError, match="not in the benchmark"):
        score(t / "out", tmp_path / "extra.jsonl", "m", "1", resamples=5)


def test_cli_validate_reports_blocked_dataset(tmp_path, capsys):
    p = tmp_path / "m.jsonl"
    p.write_text(json.dumps({"benchmark_kind": "edge"}) + "\n" + json.dumps(
        {"clip_id": "a", "path": "a.mp4", "label": "genuine", "split": "test", "participant_id": "P", "dataset_id": "DS-04"}) + "\n")
    assert main(["validate", str(p)]) == 1
    assert "FaceForensics" in capsys.readouterr().err
