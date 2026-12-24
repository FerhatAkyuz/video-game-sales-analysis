import numpy as np
import pytest

from vgsales import model as M


@pytest.fixture(scope="module")
def run(df):
    return M.run(df)


def test_time_split_has_no_overlap(df):
    tr, te = M.split(M.prepare(df))
    assert tr["Year"].max() < te["Year"].min()


def test_no_target_leakage_in_features():
    banned = {"Global", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Rank", "hit"}
    assert not banned & set(M.CATEGORICAL + M.NUMERIC)
    assert not any(f.endswith("_Share") for f in M.NUMERIC)


def test_models_beat_reference(run):
    ref = run["reports"][0]
    best = max(run["reports"][1:], key=lambda r: r.pr_auc)
    assert best.pr_auc > ref.pr_auc + 0.15
    assert best.roc_auc > 0.85
    assert best.lift_at_10 > 3


def test_probabilities_are_calibrated_enough(run):
    for rep in run["reports"][1:]:
        assert rep.brier < 0.09
        mean_pred, frac = rep.calibration
        assert np.max(np.abs(np.asarray(mean_pred) - np.asarray(frac))) < 0.15


def test_importance_ranks_critic_first(run):
    assert run["importance"].iloc[0]["feature"] == "Critic"
