"""Uçtan uca çalıştırma: veri → analiz → testler → model → grafikler → results.json + rapor."""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np

from . import analysis as A
from . import model as M
from . import stats as S
from . import viz as V
from .config import FIGURES, REPORTS
from .data import build_dataset, quality_report, save_processed


def _clean(o):
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if np.isnan(o) else float(o)
    return o


def compute(df=None) -> dict:
    warnings.filterwarnings("ignore", category=FutureWarning)
    df = build_dataset() if df is None else df
    market = A.market_by_year(df)
    share, lq = A.genre_region_matrix(df)
    hhi = A.publisher_hhi(df)
    lc = A.platform_lifecycle(df)
    tests = S.run_all(df, hhi)
    ols, ols_data = S.sales_regression(df)
    table = S.regression_table(ols)
    model = M.run(df)
    conc = A.concentration(df)
    return {"df": df, "market": market, "share": share, "lq": lq, "hhi": hhi, "lifecycle": lc,
            "tests": tests, "ols": ols, "ols_table": table, "ols_n": int(ols.nobs), "model": model,
            "concentration": conc, "quality": quality_report(df),
            "top_publishers": A.top_publishers(df), "lifecycle_summary": A.lifecycle_summary(lc),
            "region_totals": A.region_totals(df)}


def results_json(r: dict) -> dict:
    t = r["ols_table"]
    best = next(x for x in r["model"]["reports"] if x.name == r["model"]["best"])
    m = r["market"]
    return _clean({
        "data_quality": r["quality"],
        "market": {
            "peak_year": int(m["Global"].idxmax()), "peak_sales_m": round(float(m["Global"].max()), 1),
            "peak_games_year": int(m["games"].idxmax()), "peak_games": int(m["games"].max()),
            "mean_per_game_1985_1994": round(float(m.loc[1985:1994, "mean_per_game"].mean()), 3),
            "mean_per_game_2006_2015": round(float(m.loc[2006:2015, "mean_per_game"].mean()), 3),
            "jp_share_1990s": round(float(m.loc[1990:1999, "JP"].sum() / m.loc[1990:1999, "Global"].sum()), 3),
            "jp_share_2010s": round(float(m.loc[2010:2015, "JP"].sum() / m.loc[2010:2015, "Global"].sum()), 3),
            "region_share": {k: round(float(v), 3) for k, v in r["region_totals"].items()},
        },
        "concentration": r["concentration"],
        "location_quotient": {g: {k: round(float(v), 2) for k, v in row.items()} for g, row in r["lq"].iterrows()},
        "publisher_hhi": {"mean": round(float(r["hhi"]["HHI"].mean())), "max": round(float(r["hhi"]["HHI"].max())),
                          "max_year": int(r["hhi"]["HHI"].idxmax())},
        "top_publishers": [{"publisher": p, "share": round(float(x["share"]), 3), "games": int(x["games"]),
                            "hit_rate": round(float(x["hit_rate"]), 3)} for p, x in r["top_publishers"].iterrows()],
        "lifecycle": r["lifecycle_summary"],
        "hypotheses": [x.to_dict() for x in r["tests"]],
        "regression": {"n": r["ols_n"], "r2": round(float(r["ols"].rsquared), 3),
                       "adj_r2": round(float(r["ols"].rsquared_adj), 3),
                       "effects_pct": {k: {"pct": round(float(v["pct"]), 1), "lo": round(float(v["pct_lo"]), 1),
                                           "hi": round(float(v["pct_hi"]), 1), "p": float(v["p"])} for k, v in t.iterrows()}},
        "hit_model": {"train": r["model"]["train"], "test": r["model"]["test"], "best": r["model"]["best"],
                      "metrics": {x.name: x.metrics() for x in r["model"]["reports"]},
                      "subgroup": r["model"]["subgroup"],
                      "importance": [{"feature": x.label, "mean": round(float(x.mean), 4), "std": round(float(x.std), 4)}
                                     for x in r["model"]["importance"].itertuples()],
                      "best_metrics": best.metrics()},
    })


def figures(r: dict, out: Path = FIGURES) -> list[Path]:
    V.setup_style()
    df, res = r["df"], results_json(r)
    tests = {t.id: t for t in r["tests"]}
    best = next(x for x in r["model"]["reports"] if x.name == r["model"]["best"])
    facts = {**r["quality"], "games": r["quality"]["rows"], **r["concentration"],
             "critic_effect": res["regression"]["effects_pct"]["critic10"]["pct"],
             "jp_rpg_lq": float(r["lq"].loc["Rol yapma", "JP"]), "roc_auc": best.roc_auc}
    world = r["share"].mul(r["region_totals"], axis=1).sum(axis=1)
    sub = df.dropna(subset=["Critic", "UserScore"])
    paths = [
        V.save(V.summary_card(r["market"], facts), "00_ozet", out),
        V.save(V.market_evolution(r["market"], A.GENERATIONS), "01_pazar_evrimi", out),
        V.save(V.region_genre_heatmap(r["share"], r["lq"], world), "02_bolge_tur_uzmanlasmasi", out),
        V.save(V.platform_lifecycle(r["lifecycle"]), "03_platform_yasam_dongusu", out),
        V.save(V.publishers(r["top_publishers"], r["hhi"], A.hhi_spike_labels(df, r["hhi"])), "04_yayinci_yogunlasmasi", out),
        V.save(V.sales_concentration(df["Global"].to_numpy(float), A.lorenz(df["Global"].to_numpy(float)),
                                     r["concentration"]), "05_satis_yogunlasmasi", out),
        V.save(V.score_vs_sales(df, S.spearman(sub["Critic"].to_numpy(float), sub["Global"].to_numpy(float)),
                                S.spearman(sub["UserScore"].to_numpy(float), sub["Global"].to_numpy(float)),
                                facts["critic_effect"]), "06_puan_ve_satis", out),
        V.save(V.regression_forest(r["ols_table"], float(r["ols"].rsquared), r["ols_n"]), "07_regresyon_etkileri", out),
        V.save(V.first_party(df), "08_birinci_taraf", out),
        V.save(V.model_performance(r["model"]["reports"], r["model"]["test"]["hit_rate"], r["model"]["test"]["years"]),
               "09_hit_modeli", out),
        V.save(V.feature_importance(r["model"]["importance"]), "10_ozellik_onemi", out),
        V.save(V.best_sellers(df), "11_en_cok_satanlar", out),
    ]
    _ = tests
    return paths


def run_all(out_figures: Path = FIGURES, out_reports: Path = REPORTS, make_figures: bool = True) -> dict:
    r = compute()
    save_processed(r["df"])
    res = results_json(r)
    out_reports.mkdir(parents=True, exist_ok=True)
    (out_reports / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    r["model"]["test_predictions"].sort_values("p_hit", ascending=False).round(4).to_csv(
        out_reports / "hit_tahminleri_2011_2015.csv", index=False)
    if make_figures:
        figures(r, out_figures)
    from .report import write_report
    write_report(res, out_reports / "rapor.md")
    return res
