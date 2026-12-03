import json

import pytest

from edge_bench.datasets import DatasetNotAllowed
from edge_bench.manifest import ManifestError, load_manifest

HEADER = {"benchmark_kind": "edge", "schema": 1}


def row(i, **kw):
    r = {"clip_id": f"c{i}", "path": f"c{i}.mp4", "label": "genuine", "split": "test",
         "participant_id": f"P{i}", "dataset_id": "SYNTHETIC-HARNESS-TEST"}
    r.update(kw)
    return r


def write(tmp_path, header, rows):
    p = tmp_path / "m.jsonl"
    p.write_text("\n".join(json.dumps(x) for x in [header, *rows]) + "\n")
    return p


def test_valid_manifest_loads(tmp_path):
    _, clips, sha = load_manifest(write(tmp_path, HEADER, [row(1), row(2, label="synthetic")]))
    assert len(clips) == 2 and len(sha) == 64


def test_wrong_benchmark_kind_is_refused(tmp_path):
    with pytest.raises(ManifestError, match="separate"):
        load_manifest(write(tmp_path, {"benchmark_kind": "server"}, [row(1)]))


@pytest.mark.parametrize("ds", ["DS-04", "DS-07", "DS-08", "DS-01", "DS-03", "NOT-LISTED"])
def test_licence_guard_blocks_datasets(tmp_path, ds):
    with pytest.raises(DatasetNotAllowed):
        load_manifest(write(tmp_path, HEADER, [row(1, dataset_id=ds)]))


def test_own_collection_is_allowed(tmp_path):
    load_manifest(write(tmp_path, HEADER, [row(1, dataset_id="DS-OWN-01")]))


def test_person_cannot_be_in_both_splits(tmp_path):
    rows = [row(1, participant_id="P9", split="val"), row(2, participant_id="P9", split="test")]
    with pytest.raises(ManifestError, match="both val and test"):
        load_manifest(write(tmp_path, HEADER, rows))


def test_duplicate_clip_and_bad_label(tmp_path):
    with pytest.raises(ManifestError, match="duplicate"):
        load_manifest(write(tmp_path, HEADER, [row(1), row(1, participant_id="P2")]))
    with pytest.raises(ManifestError, match="label"):
        load_manifest(write(tmp_path, HEADER, [row(1, label="fake")]))


def test_missing_field(tmp_path):
    r = row(1)
    del r["participant_id"]
    with pytest.raises(ManifestError, match="missing"):
        load_manifest(write(tmp_path, HEADER, [r]))
