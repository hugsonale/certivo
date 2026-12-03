import numpy as np
import pytest

from edge_bench import metrics as m


def test_auc_perfect_reversed_and_ties():
    assert m.auc([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0]) == 1.0
    assert m.auc([0.1, 0.2, 0.8, 0.9], [1, 1, 0, 0]) == 0.0
    assert m.auc([0.5, 0.5, 0.5, 0.5], [1, 1, 0, 0]) == 0.5


def test_auc_known_mixed_value():
    # genuine 0.9, 0.4 ; synthetic 0.6, 0.2 -> pairs above: (0.9>0.6)(0.9>0.2)(0.4>0.2)=3 of 4
    assert m.auc([0.9, 0.4, 0.6, 0.2], [1, 1, 0, 0]) == pytest.approx(0.75)


def test_auc_one_class_is_undefined():
    assert m.auc([0.1, 0.2], [1, 1]) is None


def test_rates_known_values():
    s, y = [0.9, 0.3, 0.8, 0.4], [1, 1, 0, 0]  # at 0.5: genuine 0.9 accepted, 0.3 rejected; synthetic 0.8 accepted, 0.4 rejected
    r = m.rates(s, y, 0.5)
    assert r["far"] == 0.5 and r["frr"] == 0.5 and r["accuracy"] == 0.5 and r["balanced_accuracy"] == 0.5


def test_threshold_is_inclusive():
    assert m.rates([0.5], [1], 0.5)["frr"] == 0.0


def test_ece_perfectly_confident_and_correct_is_zero():
    assert m.ece([1.0, 1.0, 0.0, 0.0], [1, 1, 0, 0]) == 0.0


def test_ece_overconfident_is_large():
    assert m.ece([0.95] * 10, [1] * 5 + [0] * 5) == pytest.approx(0.45)


def test_eer_threshold_separates_clean_data():
    t = m.eer_threshold([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0])
    r = m.rates([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0], t)
    assert r["far"] == 0 and r["frr"] == 0


def test_eer_needs_both_classes():
    with pytest.raises(ValueError):
        m.eer_threshold([0.1, 0.2], [1, 1])


@pytest.mark.parametrize("bad", [[1.2], [-0.1], [float("nan")]])
def test_scores_must_be_valid(bad):
    with pytest.raises(ValueError):
        m.summarise(bad, [1], 0.5)


def test_bootstrap_is_repeatable_and_brackets_the_estimate():
    rng = np.random.default_rng(1)
    y = np.array([1, 0] * 40)
    s = np.clip(0.5 + (y - 0.5) * 0.4 + rng.normal(0, 0.2, 80), 0, 1)
    groups = np.repeat(np.arange(20), 4)
    a = m.cluster_bootstrap(s, y, groups, 0.5, resamples=200, seed=3)
    b = m.cluster_bootstrap(s, y, groups, 0.5, resamples=200, seed=3)
    assert a == b
    point = m.summarise(s, y, 0.5)["auc"]
    assert a["auc"][0] <= point <= a["auc"][1]
