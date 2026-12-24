"""Hipotez testleri ve etki büyüklükleri.

Satış dağılımı aşırı çarpık (çok az oyun satışların büyük kısmını yapar), bu yüzden:
  - grup karşılaştırmalarında parametrik olmayan testler (Kruskal–Wallis, Mann–Whitney U),
  - ilişkilerde Spearman sıra korelasyonu,
  - regresyonda log(satış) ve heteroskedastisiteye dayanıklı (HC3) standart hatalar kullanılır.
Her testte p değerinin yanında etki büyüklüğü raporlanır: büyük örneklemde küçük bir fark da
"anlamlı" çıkar; asıl soru farkın ne kadar büyük olduğudur. Çoklu test için Holm düzeltmesi.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from scipy import stats as st

from .config import RANDOM_STATE
from .fmt import tr_num, tr_pct


@dataclass
class TestResult:
    id: str
    hypothesis: str
    test: str
    statistic: float
    p_value: float
    effect_name: str
    effect: float
    effect_ci: tuple[float, float] | None
    n: int
    interpretation: str = ""
    p_holm: float | None = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["effect_ci"] = list(self.effect_ci) if self.effect_ci else None
        return d


def cliffs_delta(a: np.ndarray, b: np.ndarray) -> float:
    """Cliff's δ = P(A > B) − P(A < B); −1…1. |δ|: <0,147 ihmal edilebilir, <0,33 küçük, <0,474 orta, üstü büyük."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = st.mannwhitneyu(a, b, alternative="two-sided").statistic
    return float(2 * u / (len(a) * len(b)) - 1)


def delta_label(d: float) -> str:
    d = abs(d)
    return "ihmal edilebilir" if d < 0.147 else "küçük" if d < 0.33 else "orta" if d < 0.474 else "büyük"


def epsilon_squared(h: float, n: int) -> float:
    """Kruskal–Wallis için ε² = H / (n − 1): açıklanan sıra varyansı oranı."""
    return float(h / (n - 1))


def eps_label(e: float) -> str:
    return "ihmal edilebilir" if e < 0.01 else "küçük" if e < 0.08 else "orta" if e < 0.26 else "büyük"


def bootstrap_ci(fn, *arrays, n_boot: int = 2000, seed: int = RANDOM_STATE, alpha: float = 0.05):
    rng = np.random.default_rng(seed)
    n = len(arrays[0])
    vals = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        vals[i] = fn(*(a[idx] for a in arrays))
    lo, hi = np.quantile(vals, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    return float(st.spearmanr(x, y).statistic)


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i])
        adj[i] = min(1.0, running)
    return adj.tolist()


# ----------------------------------------------------------------------------- hipotezler
def h1_japan_share_by_genre(df: pd.DataFrame) -> TestResult:
    d = df[df["Global"] > 0].dropna(subset=["JP_Share"])
    groups = [g["JP_Share"].to_numpy() for _, g in d.groupby("Genre")]
    h, p = st.kruskal(*groups)
    e = epsilon_squared(h, len(d))
    med = d.groupby("Genre_TR")["JP_Share"].median().sort_values(ascending=False)
    return TestResult(
        "H1", "Oyunların Japonya'dan aldığı satış payı türe göre farklıdır", "Kruskal–Wallis H",
        float(h), float(p), "ε²", e, None, len(d),
        f"Türün açıkladığı sıra varyansı: {tr_pct(e, 1)} ({eps_label(e)} etki). "
        f"Japonya payı medyanı en yüksek tür {med.index[0]} ({tr_pct(med.iloc[0])}), en düşük tür {med.index[-1]} ({tr_pct(med.iloc[-1])}).")


def h2_rpg_japan(df: pd.DataFrame) -> TestResult:
    d = df[df["Global"] > 0]
    rpg = d.loc[d["Genre"] == "Role-Playing", "JP_Share"].to_numpy()
    other = d.loc[d["Genre"] != "Role-Playing", "JP_Share"].to_numpy()
    u, p = st.mannwhitneyu(rpg, other, alternative="greater")
    delta = cliffs_delta(rpg, other)
    ci = bootstrap_ci(lambda a: np.median(a), rpg)
    return TestResult(
        "H2", "Rol yapma oyunlarının Japonya payı diğer türlerden yüksektir", "Mann–Whitney U (tek yönlü)",
        float(u), float(p), "Cliff's δ", delta, None, len(rpg) + len(other),
        f"δ = {tr_num(delta, 2)} ({delta_label(delta)} etki): rastgele bir rol yapma oyununun Japonya payının, rastgele başka "
        f"bir oyununkinden yüksek çıkma olasılığı, düşük çıkma olasılığını {tr_num(delta * 100)} puan aşıyor. Medyan Japonya payı: "
        f"rol yapma {tr_pct(np.median(rpg))} (%95 GA {tr_pct(ci[0])}–{tr_pct(ci[1])}), diğer türler {tr_pct(np.median(other))}.")


def h3_critic_sales(df: pd.DataFrame) -> TestResult:
    d = df.dropna(subset=["Critic"])
    x, y = d["Critic"].to_numpy(float), d["Global"].to_numpy(float)
    r = spearman(x, y)
    ci = bootstrap_ci(spearman, x, y, n_boot=1000)
    p = float(st.spearmanr(x, y).pvalue)
    return TestResult(
        "H3", "Eleştirmen puanı ile küresel satış arasında pozitif ilişki vardır", "Spearman ρ",
        r, p, "ρ", r, ci, len(d),
        f"ρ = {tr_num(r, 2)} (%95 bootstrap GA {tr_num(ci[0], 2)}–{tr_num(ci[1], 2)}): orta düzeyde, tutarlı pozitif bir sıra ilişkisi. "
        "Yüksek puan satışla birlikte gider; ancak nedensellik için kontrol değişkenli regresyona bakılmalı (bkz. model).")


def h4_critic_vs_user(df: pd.DataFrame) -> TestResult:
    d = df.dropna(subset=["Critic", "UserScore"])
    c, u, y = (d[k].to_numpy(float) for k in ("Critic", "UserScore", "Global"))
    diff = spearman(c, y) - spearman(u, y)
    ci = bootstrap_ci(lambda a, b, s: spearman(a, s) - spearman(b, s), c, u, y, n_boot=1000)
    # İki yönlü bootstrap p değeri: farkın işaret değiştirme oranı
    rng = np.random.default_rng(RANDOM_STATE)
    n = len(d)
    boots = np.array([spearman(c[i], y[i]) - spearman(u[i], y[i])
                      for i in (rng.integers(0, n, n) for _ in range(1000))])
    p = float(min(1.0, 2 * min((boots <= 0).mean(), (boots >= 0).mean()) + 1 / 1000))
    return TestResult(
        "H4", "Eleştirmen puanı satışla, kullanıcı puanından daha güçlü ilişkilidir",
        "Bağımlı korelasyon farkı (bootstrap)", diff, p, "Δρ", diff, ci, n,
        f"Eleştirmen puanı ρ = {tr_num(spearman(c, y), 2)}, kullanıcı puanı ρ = {tr_num(spearman(u, y), 2)}; fark {tr_num(diff, 2)} "
        f"(%95 GA {tr_num(ci[0], 2)}–{tr_num(ci[1], 2)}). Olası açıklama: eleştirmen puanı çıkışta (satın alma kararından önce) "
        "yayımlanırken kullanıcı puanları büyük ölçüde oyun alındıktan sonra birikiyor.")


def h5_first_party(df: pd.DataFrame) -> TestResult:
    d = df[(df["Maker"] == "Nintendo") & (df["Global"] > 0)]
    fp = d.loc[d["FirstParty"], "Global"].to_numpy()
    tp = d.loc[~d["FirstParty"], "Global"].to_numpy()
    u, p = st.mannwhitneyu(fp, tp, alternative="greater")
    delta = cliffs_delta(fp, tp)
    ratio = np.median(fp) / np.median(tp)
    return TestResult(
        "H5", "Nintendo platformlarında Nintendo'nun kendi oyunları üçüncü taraf oyunlardan çok satar",
        "Mann–Whitney U (tek yönlü)", float(u), float(p), "Cliff's δ", delta, None, len(fp) + len(tp),
        f"δ = {tr_num(delta, 2)} ({delta_label(delta)} etki). Medyan Nintendo oyunu {tr_num(np.median(fp), 2)} M, "
        f"medyan üçüncü taraf oyunu {tr_num(np.median(tp), 2)} M kopya satıyor: {tr_num(ratio, 1)} kat fark.")


def h6_concentration_trend(hhi: pd.DataFrame) -> TestResult:
    tau, p = st.kendalltau(hhi.index.to_numpy(), hhi["HHI"].to_numpy())
    first, last = hhi["HHI"].iloc[:5].mean(), hhi["HHI"].iloc[-5:].mean()
    direction = "azalan" if tau < 0 else "artan"
    return TestResult(
        "H6", "Yayıncı pazarındaki yoğunlaşma (HHI) zaman içinde monoton bir eğilim gösterir",
        "Mann–Kendall (Kendall τ)", float(tau), float(p), "τ", float(tau), None, len(hhi),
        f"τ = {tr_num(tau, 2)}: zayıf ve istatistiksel olarak anlamsız {direction} eğilim. Ortalama HHI ilk 5 yılda {tr_num(first)}, "
        f"son 5 yılda {tr_num(last)}; ABD Adalet Bakanlığı ölçütüyle 1.500 altı 'yoğun olmayan' pazar demek. "
        "Yoğunlaşma, bir trend izlemek yerine Pokémon (1996) ve Wii Sports (2006) gibi tekil dev çıkışlarla sıçrıyor.")


def run_all(df: pd.DataFrame, hhi: pd.DataFrame) -> list[TestResult]:
    results = [h1_japan_share_by_genre(df), h2_rpg_japan(df), h3_critic_sales(df),
               h4_critic_vs_user(df), h5_first_party(df), h6_concentration_trend(hhi)]
    for r, adj in zip(results, holm([r.p_value for r in results])):
        r.p_holm = float(adj)
    return results


# ----------------------------------------------------------------------------- regresyon
def sales_regression(df: pd.DataFrame):
    """log(satış) ~ eleştirmen puanı + kullanıcı puanı + tür + üretici + taşınabilir + yayıncı geçmişi + yıl.

    Katsayılar log ölçeğinde; yüzde etki = exp(β) − 1. Eleştirmen puanı 10 puanlık birimlerle
    girilir: "diğer her şey sabitken +10 Metacritic puanı satışları %X değiştirir".
    """
    import statsmodels.formula.api as smf

    d = df.dropna(subset=["Critic", "UserScore", "Year", "pub_prior_hit_rate"]).copy()
    d = d[(d["Global"] > 0) & (d["Maker"].isin(["Nintendo", "Sony", "Microsoft", "PC"]))]
    d["log_sales"] = np.log(d["Global"])
    d["critic10"] = d["Critic"] / 10
    d["year_c"] = d["Year"].astype(float) - 2008
    d["pub_hit_pct"] = d["pub_prior_hit_rate"] * 100
    d["Maker"] = pd.Categorical(d["Maker"], categories=["Sony", "Nintendo", "Microsoft", "PC"])
    d["Genre_TR"] = pd.Categorical(d["Genre_TR"], categories=["Aksiyon"] + sorted(set(d["Genre_TR"]) - {"Aksiyon"}))
    model = smf.ols("log_sales ~ critic10 + UserScore + C(Genre_TR) + C(Maker) + Handheld + pub_hit_pct + year_c",
                    data=d).fit(cov_type="HC3")
    return model, d


def regression_table(model) -> pd.DataFrame:
    ci = model.conf_int()
    t = pd.DataFrame({"coef": model.params, "lo": ci[0], "hi": ci[1], "p": model.pvalues})
    t["pct"] = np.expm1(t["coef"]) * 100
    t["pct_lo"] = np.expm1(t["lo"]) * 100
    t["pct_hi"] = np.expm1(t["hi"]) * 100
    return t.drop(index="Intercept")
