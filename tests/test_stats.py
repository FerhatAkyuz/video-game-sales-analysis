import numpy as np
import pytest

from vgsales import analysis as A
from vgsales import stats as S


def test_cliffs_delta_known_values():
    assert S.cliffs_delta([3, 4, 5], [0, 1, 2]) == pytest.approx(1)
    assert S.cliffs_delta([0, 1, 2], [3, 4, 5]) == pytest.approx(-1)
    assert S.cliffs_delta([1, 2, 3], [1, 2, 3]) == pytest.approx(0)


def test_delta_labels():
    assert S.delta_label(0.1) == "ihmal edilebilir"
    assert S.delta_label(-0.4) == "orta"
    assert S.delta_label(0.6) == "büyük"


def test_holm_is_monotone_and_bounded():
    adj = S.holm([0.01, 0.04, 0.03, 0.5])
    assert adj == pytest.approx([0.04, 0.09, 0.09, 0.5])
    assert all(0 <= a <= 1 for a in adj)


def test_bootstrap_ci_covers_estimate():
    rng = np.random.default_rng(0)
    x = rng.normal(size=500)
    y = x + rng.normal(size=500)
    lo, hi = S.bootstrap_ci(S.spearman, x, y, n_boot=300)
    assert lo < S.spearman(x, y) < hi


@pytest.fixture(scope="module")
def results(df):
    return {r.id: r for r in S.run_all(df, A.publisher_hhi(df))}


def test_all_hypotheses_have_effect_sizes(results):
    assert set(results) == {"H1", "H2", "H3", "H4", "H5", "H6"}
    for r in results.values():
        assert r.p_holm >= r.p_value
        assert r.interpretation


def test_main_findings(results):
    assert results["H1"].p_holm < 0.001 and results["H1"].effect > 0.08
    assert results["H2"].effect > 0.33                 # en az orta etki
    assert 0.3 < results["H3"].effect < 0.5
    lo, hi = results["H4"].effect_ci
    assert lo > 0                                     # eleştirmen puanı güvenle daha güçlü
    assert results["H5"].effect > 0.474               # büyük etki
    assert results["H6"].p_holm > 0.05                # yoğunlaşma eğilimi yok


def test_regression_critic_effect(df):
    model, data = S.sales_regression(df)
    t = S.regression_table(model)
    assert t.loc["critic10", "pct_lo"] > 30
    assert t.loc["C(Maker)[T.PC]", "pct"] < -70
    assert 0.3 < model.rsquared < 0.5
    assert len(data) == int(model.nobs)
