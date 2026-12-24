import numpy as np
import pandas as pd
import pytest

from vgsales import analysis as A


def test_gini_extremes():
    assert A.gini(np.ones(100)) == pytest.approx(0, abs=1e-12)
    v = np.zeros(1000)
    v[-1] = 1
    assert A.gini(v) == pytest.approx(0.999, abs=1e-3)


def test_lorenz_endpoints_and_convexity():
    x, y = A.lorenz(np.array([1, 2, 3, 10.0]))
    assert (x[0], y[0], x[-1], y[-1]) == (0, 0, 1, 1)
    assert np.all(y <= x + 1e-12)


def test_location_quotient_weighted_mean_is_one(df):
    share, lq = A.genre_region_matrix(df)
    world = share.mul(A.region_totals(df), axis=1).sum(axis=1)
    # Her bölge için: Σ_tür (dünya payı × LQ) = 1
    assert np.allclose((lq.mul(world, axis=0)).sum(axis=0), 1)
    assert np.allclose(share.sum(axis=0), 1)


def test_japan_is_specialised_in_rpg(df):
    _, lq = A.genre_region_matrix(df)
    assert lq.loc["Rol yapma", "JP"] > 2
    assert lq.loc["Nişancı", "JP"] < 0.5


def test_market_years_are_complete_only(df):
    m = A.market_by_year(df)
    assert m.index.min() == 1980 and m.index.max() == 2015
    assert np.allclose(m[[f"{r}_share" for r in ("NA", "EU", "JP", "Other")]].sum(axis=1), 1)
    assert m["Global"].idxmax() == 2008


def test_hhi_bounds(df):
    h = A.publisher_hhi(df)
    assert h["HHI"].between(0, 10_000).all()
    assert h["CR5"].between(0, 1).all()


def test_hhi_of_monopoly_is_10000():
    d = pd.DataFrame({"Year": [2000, 2000], "Publisher": ["A", "A"], "Global": [1.0, 2.0]})
    assert A.publisher_hhi(d, start=2000)["HHI"].iloc[0] == pytest.approx(10_000)


def test_lifecycle_shares_sum_to_one(df):
    lc = A.platform_lifecycle(df)
    assert np.allclose(lc.groupby("Platform")["share"].sum(), 1)
    assert (lc["t"] >= 0).all()


def test_concentration_numbers(df):
    c = A.concentration(df)
    assert 0.6 < c["gini"] < 0.8
    assert c["top10_share"] > c["top1_share"] > 0.15
