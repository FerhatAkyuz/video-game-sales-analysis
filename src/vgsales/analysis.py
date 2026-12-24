"""Betimsel analizler: pazar evrimi, bölge×tür uzmanlaşması, yoğunlaşma, platform yaşam döngüsü."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import FULL_YEARS, REGIONS

GENERATIONS = {  # yaygın kabul gören yaklaşık nesil dönemleri (grafikte bant olarak)
    3: (1983, 1989), 4: (1990, 1995), 5: (1996, 2000), 6: (2001, 2005), 7: (2006, 2012), 8: (2013, 2016),
}


def full_years(df: pd.DataFrame) -> pd.DataFrame:
    lo, hi = FULL_YEARS
    return df[df["Year"].between(lo, hi)]


def market_by_year(df: pd.DataFrame) -> pd.DataFrame:
    d = full_years(df)
    g = d.groupby("Year")
    out = g[[f"{r}_Sales" for r in REGIONS]].sum()
    out.columns = REGIONS
    out["Global"] = out.sum(axis=1)
    out["games"] = g.size()
    out["hits"] = g["Global"].apply(lambda s: int((s >= 1).sum()))
    out["mean_per_game"] = out["Global"] / out["games"]
    out["median_per_game"] = g["Global"].median()
    for r in REGIONS:
        out[f"{r}_share"] = out[r] / out["Global"]
    return out


def region_totals(df: pd.DataFrame) -> pd.Series:
    s = pd.Series({r: df[f"{r}_Sales"].sum() for r in REGIONS})
    return s / s.sum()


def genre_region_matrix(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bölge içi tür payları ve konum katsayısı (location quotient).

    LQ = (türün bölgedeki payı) / (türün dünyadaki payı). LQ > 1: bölge o türde uzmanlaşmış,
    LQ = 1,5 → tür o bölgede dünya ortalamasından %50 daha büyük pay alıyor.
    """
    sales = df.groupby("Genre_TR")[[f"{r}_Sales" for r in REGIONS]].sum()
    sales.columns = REGIONS
    share = sales / sales.sum()
    world = sales.sum(axis=1) / sales.values.sum()
    lq = share.div(world, axis=0)
    return share, lq


def lorenz(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    v = np.sort(np.asarray(values, dtype=float))
    cum = np.cumsum(v)
    x = np.linspace(0, 1, len(v) + 1)
    y = np.concatenate([[0], cum / cum[-1]])
    return x, y


def gini(values: np.ndarray) -> float:
    v = np.sort(np.asarray(values, dtype=float))
    n = len(v)
    return float((2 * np.arange(1, n + 1) - n - 1).dot(v) / (n * v.sum()))


def concentration(df: pd.DataFrame) -> dict:
    s = df["Global"].sort_values(ascending=False).to_numpy()
    total = s.sum()
    n = len(s)
    return {
        "gini": round(gini(s), 3),
        "top1_share": round(s[: max(1, n // 100)].sum() / total, 3),
        "top10_share": round(s[: n // 10].sum() / total, 3),
        "bottom50_share": round(s[n // 2:].sum() / total, 3),
        "median_sales_m": float(np.median(s)),
        "mean_sales_m": round(float(s.mean()), 3),
        "share_of_games_under_100k": round(float((s < 0.1).mean()), 3),
        "hit_share_games": round(float((s >= 1).mean()), 3),
        "hit_share_sales": round(float(s[s >= 1].sum() / total), 3),
    }


def publisher_hhi(df: pd.DataFrame, start: int = 1995) -> pd.DataFrame:
    """Yıllık Herfindahl–Hirschman Endeksi (0–10.000) ve ilk 5 yayıncı payı (CR5)."""
    d = full_years(df)
    d = d[d["Year"] >= start]
    rows = []
    for y, g in d.groupby("Year"):
        sh = g.groupby("Publisher")["Global"].sum()
        sh = sh / sh.sum()
        rows.append({"Year": int(y), "HHI": float((sh ** 2).sum() * 10_000),
                     "CR5": float(sh.nlargest(5).sum()), "publishers": int((sh > 0).sum())})
    return pd.DataFrame(rows).set_index("Year")


def hhi_spike_labels(df: pd.DataFrame, hhi: pd.DataFrame, threshold: float = 1500) -> dict[int, str]:
    """HHI'nin eşiği aştığı yıllar için 'yayıncı %pay · en çok satan oyun' etiketi."""
    d = full_years(df)
    out = {}
    for y in hhi.index[hhi["HHI"] > threshold]:
        g = d[d["Year"] == y]
        sh = g.groupby("Publisher")["Global"].sum()
        top = sh.idxmax()
        game = str(g.loc[g["Global"].idxmax(), "Name"]).split("/")[0]
        out[int(y)] = f"{y}: {top} %{sh.max() / sh.sum() * 100:.0f}\n({game})"
    return out


def top_publishers(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    g = df.groupby("Publisher").agg(sales=("Global", "sum"), games=("Global", "size"),
                                    hits=("Global", lambda s: int((s >= 1).sum())),
                                    median=("Global", "median"))
    g["hit_rate"] = g["hits"] / g["games"]
    g["share"] = g["sales"] / df["Global"].sum()
    return g.sort_values("sales", ascending=False).head(n)


def platform_lifecycle(df: pd.DataFrame, min_total: float = 150.0) -> pd.DataFrame:
    """Platform başına yıllık satışın, platformun kendi toplamına oranı; t = çıkıştan beri yıl.

    Çıkış yılı, platformda oyunların en az %1'inin çıktığı ilk yıl olarak alınır (kazımadaki
    yanlış yıllı tekil kayıtlara karşı dayanıklı).
    """
    d = full_years(df)
    rows = []
    for p, g in d.groupby("Platform"):
        if p == "PC" or g["Global"].sum() < min_total:
            continue
        yearly = g.groupby("Year")["Global"].sum()
        counts = g.groupby("Year").size()
        launch = int(counts[counts >= 0.01 * counts.sum()].index.min())
        yearly = yearly[yearly.index >= launch]
        for y, v in yearly.items():
            rows.append({"Platform": p, "t": int(y) - launch, "share": v / yearly.sum(), "sales": v,
                         "launch": launch})
    return pd.DataFrame(rows)


def lifecycle_summary(lc: pd.DataFrame) -> dict:
    peaks = lc.loc[lc.groupby("Platform")["share"].idxmax()]
    cum = lc.sort_values("t").groupby("Platform").apply(
        lambda g: g.assign(cum=g["share"].cumsum()), include_groups=False).reset_index(level=0)
    half = cum[cum["cum"] >= 0.5].groupby("Platform")["t"].min()
    return {
        "platforms": int(lc["Platform"].nunique()),
        "median_peak_year": float(peaks["t"].median()),
        "median_years_to_half_sales": float(half.median()),
        "share_first_5_years_median": float(lc[lc["t"] < 5].groupby("Platform")["share"].sum().median()),
    }


def region_top_genres(df: pd.DataFrame, k: int = 3) -> dict[str, list[str]]:
    share, _ = genre_region_matrix(df)
    return {r: share[r].nlargest(k).index.tolist() for r in REGIONS}


def best_sellers(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return df.nlargest(n, "Global")[["Name", "Platform", "Year", "Publisher", "Global"]]
