import json

import pytest

from edge_bench import loss
from edge_bench.conditions import load_conditions


def test_loss_is_repeatable_and_keeps_first_packet():
    a = loss.drop_indices(500, 0.05, 3, "clip|cond")
    assert a == loss.drop_indices(500, 0.05, 3, "clip|cond")
    assert a != loss.drop_indices(500, 0.05, 3, "other|cond")
    assert 0 not in a


def test_loss_rate_and_burst_length_are_about_right():
    d = loss.drop_indices(200000, 0.05, 3, "k")
    assert 0.04 < len(d) / 200000 < 0.06
    runs, prev = [], None
    for i in d:
        if prev is not None and i == prev + 1:
            runs[-1] += 1
        else:
            runs.append(1)
        prev = i
    assert 2.5 < sum(runs) / len(runs) < 3.5


def test_zero_loss_and_bad_inputs():
    assert loss.drop_indices(100, 0, 3, "k") == []
    with pytest.raises(ValueError):
        loss.drop_indices(100, 0.6, 3, "k")


def test_expression_groups_runs():
    assert loss.to_ffmpeg_expr([3, 4, 5, 9]) == "between(n,3,5)+between(n,9,9)"
    assert loss.to_ffmpeg_expr([]) == ""


def test_default_conditions_load_and_have_clean():
    c = load_conditions()
    assert any(x.id == "clean" for x in c.conditions) and len(c.sha256) == 64


def test_conditions_rules(tmp_path):
    def write(conds):
        p = tmp_path / "c.json"
        p.write_text(json.dumps({"version": "x", "fps": 30, "keyframe_interval_frames": 60, "conditions": conds}))
        return p
    with pytest.raises(ValueError, match="clean"):
        load_conditions(write([{"id": "a", "codec": "h264", "bitrate_kbps": [500]}]))
    with pytest.raises(ValueError, match="codec"):
        load_conditions(write([{"id": "clean"}, {"id": "a", "codec": "mpeg2", "bitrate_kbps": [500]}]))
    with pytest.raises(ValueError, match="loss"):
        load_conditions(write([{"id": "clean"}, {"id": "a", "codec": "h264", "bitrate_kbps": [500], "loss": 0.9}]))
    with pytest.raises(ValueError, match="no codec"):
        load_conditions(write([{"id": "clean", "loss": 0.1}]))
