"""Yayın kalitesinde grafikler.

Ortak tasarım dili:
  * Başlık bulguyu söyler ("Japonya rol yapma oyunlarında 2,6 kat uzman"), alt başlık ne
    gösterildiğini açıklar, altta kaynak ve yöntem notu yer alır.
  * Bölgeler her grafikte aynı renkte; vurgulanmayan öğeler gri.
  * Sayılar Türkçe biçimde (ondalık virgül, binlik nokta).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter

from .config import FIGURES, REGION_LABELS, REGIONS
from .fmt import tr_num, tr_pct

INK = "#16191D"
MUTED = "#6B7280"
FAINT = "#9CA3AF"
GRID = "#E7E9EE"
BG = "#FFFFFF"
REGION_COLORS = {"NA": "#2563EB", "EU": "#0D9488", "JP": "#E11D48", "Other": "#F59E0B"}
ACCENT = "#7C3AED"
HIGHLIGHT = ["#2563EB", "#E11D48", "#0D9488", "#F59E0B", "#7C3AED"]
SOURCE = "Kaynak: VGChartz (Kaggle 'Video Game Sales'), Metacritic (Aralık 2016 kazıması) · Fiziksel perakende satışları"
DPI = 200


def setup_style() -> None:
    families = {f.name for f in font_manager.fontManager.ttflist}
    family = next((f for f in ("Inter", "Fira Sans", "DM Sans", "DejaVu Sans") if f in families), "DejaVu Sans")
    mpl.rcParams.update({
        "font.family": family, "font.size": 10.5, "axes.titlesize": 12, "axes.titleweight": "semibold",
        "axes.titlelocation": "left", "axes.titlepad": 10, "axes.labelsize": 10, "axes.labelcolor": MUTED,
        "axes.edgecolor": GRID, "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.7, "axes.axisbelow": True,
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
        "xtick.major.size": 0, "ytick.major.size": 0, "legend.frameon": False, "legend.fontsize": 9.5,
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": INK,
        "axes.formatter.use_locale": False,
    })


# ----------------------------------------------------------------------------- yardımcılar
def frame(fig, title: str, subtitle: str, source: str = SOURCE, top: float = 0.84) -> None:
    fig.text(0.045, 0.965, title, fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.045, 0.905, subtitle, fontsize=11, color=MUTED, va="top")
    fig.text(0.045, 0.025, source, fontsize=8.5, color=FAINT, va="bottom")
    fig.subplots_adjust(top=top)


def save(fig, name: str, out: Path = FIGURES) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{name}.png"
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def million(x, _=None) -> str:
    return f"{tr_num(x)} M"


# ----------------------------------------------------------------------------- 00 özet
def summary_card(market: pd.DataFrame, facts: dict) -> plt.Figure:
    fig = plt.figure(figsize=(12, 4.6))
    fig.text(0.045, 0.9, "Video Oyunu Satışları, 1980–2016", fontsize=24, fontweight="bold", va="top")
    fig.text(0.045, 0.74, f"{tr_num(facts['games'])} oyun · {facts['platforms']} platform · {tr_num(facts['publishers'])} yayıncı · "
             f"{tr_num(facts['total_sales_m'] / 1000, 1)} milyar kopya", fontsize=12.5, color=MUTED, va="top")
    tiles = [
        (tr_pct(facts["top1_share"]), "Satışların, en çok satan\n%1'lik oyunlardan gelen payı"),
        ("+" + tr_pct(facts["critic_effect"] / 100), "+10 Metacritic puanının satışa\netkisi (diğer her şey sabitken)"),
        (f"{tr_num(facts['jp_rpg_lq'], 1)}×", "Japonya'nın rol yapma\noyunlarındaki uzmanlaşması"),
        (tr_num(facts["roc_auc"], 2), "Hit modelinin, görmediği\n2011–2015 oyunlarında AUC'si"),
    ]
    w, gap, x0 = 0.215, 0.0133, 0.045
    for i, (big, small) in enumerate(tiles):
        x = x0 + i * (w + gap)
        fig.patches.append(mpl.patches.FancyBboxPatch((x, 0.1), w, 0.46, boxstyle="round,pad=0,rounding_size=0.015",
                                                      transform=fig.transFigure, facecolor="#F5F6F8", edgecolor="none"))
        fig.patches.append(mpl.patches.Rectangle((x, 0.1), 0.004, 0.46, transform=fig.transFigure,
                                                 facecolor=HIGHLIGHT[i], edgecolor="none"))
        fig.text(x + 0.022, 0.5, big, fontsize=30, fontweight="bold", color=HIGHLIGHT[i], va="top")
        fig.text(x + 0.022, 0.27, small, fontsize=10, color=MUTED, va="top", linespacing=1.45)
    return fig


# ----------------------------------------------------------------------------- 01 pazar
def market_evolution(market: pd.DataFrame, generations: dict[int, tuple[int, int]]) -> plt.Figure:
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(12, 7.6), sharex=True, gridspec_kw={"height_ratios": [2.4, 1], "hspace": 0.12})
    m = market.loc[1980:2015]
    ax.stackplot(m.index, *[m[r] for r in REGIONS], colors=[REGION_COLORS[r] for r in REGIONS],
                 labels=[REGION_LABELS[r] for r in REGIONS], alpha=0.92, linewidth=0)
    for g, (a, b) in generations.items():
        if g % 2 == 0:
            for axx in (ax, ax2):
                axx.axvspan(a - 0.5, b + 0.5, color="#F3F4F6", zorder=0, linewidth=0)
        ax.text((a + b) / 2, m["Global"].max() * 1.1, f"{g}. nesil", ha="center", fontsize=8.5, color=FAINT)
    peak = m["Global"].idxmax()
    ax.annotate(f"Zirve: {peak}\n{tr_num(m.loc[peak, 'Global'])} M kopya", xy=(peak, m.loc[peak, "Global"]),
                xytext=(peak - 7.5, m.loc[peak, "Global"] * 0.93), fontsize=9.5, color=INK,
                arrowprops={"arrowstyle": "-", "color": FAINT, "lw": 0.8})
    ax.annotate("Dijital satışlar veride yok:\n2010 sonrası düşüşün bir\nkısmı ölçümden kaynaklı",
                xy=(2014, m.loc[2014, "Global"] + 10), xytext=(2015.4, m.loc[2012:2015, "Global"].max() + 335), fontsize=9,
                color=MUTED, ha="right", va="top", arrowprops={"arrowstyle": "-", "color": FAINT, "lw": 0.8})
    ax.set_ylim(0, m["Global"].max() * 1.15)
    ax.set_ylabel("Satış (milyon kopya)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: tr_num(v)))
    ax.legend(loc="lower left", ncols=4, bbox_to_anchor=(0, 1.06), handlelength=1.2)
    ax.grid(axis="x", visible=False)
    ax2.bar(m.index, m["games"], color="#CBD5E1", width=0.75)
    ax2.bar(m.index, m["hits"], color=ACCENT, width=0.75, label="1 M+ satan (hit)")
    ax2.set_ylabel("Çıkan oyun")
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: tr_num(v)))
    ax2.legend(loc="upper left", handles=[mpl.patches.Patch(color="#CBD5E1", label="Tüm oyunlar"),
                                          mpl.patches.Patch(color=ACCENT, label="1 M+ satan (hit)")], ncols=2)
    ax2.grid(axis="x", visible=False)
    ax2.set_xlim(1979.5, 2015.5)
    frame(fig, f"Pazar {peak}'de zirve yaptı; oyun başına satış 30 yılda {tr_num(m.loc[1985:1994, 'mean_per_game'].mean() / m.loc[2006:2015, 'mean_per_game'].mean(), 0)} kat düştü",
          "Bölgelere göre yıllık fiziksel satış ve çıkan oyun sayısı · 2016 eksik kazındığı için dışarıda", top=0.8)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.09)
    return fig


# ----------------------------------------------------------------------------- 02 bölge × tür
def region_genre_heatmap(share: pd.DataFrame, lq: pd.DataFrame, world_share: pd.Series) -> plt.Figure:
    order = lq["JP"].sort_values(ascending=False).index
    lq, share, world_share = lq.loc[order], share.loc[order], world_share.loc[order]
    fig = plt.figure(figsize=(12, 7.4))
    ax = fig.add_axes([0.16, 0.11, 0.5, 0.7])
    axb = fig.add_axes([0.72, 0.11, 0.24, 0.7], sharey=ax)
    z = np.log2(lq.to_numpy(float))
    cmap = LinearSegmentedColormap.from_list("lq", ["#1D4ED8", "#93C5FD", "#F8FAFC", "#FDA4AF", "#BE123C"])
    norm = TwoSlopeNorm(vmin=-1.6, vcenter=0, vmax=1.6)
    ax.imshow(z, cmap=cmap, norm=norm, aspect="auto")
    for i in range(z.shape[0]):
        for j in range(z.shape[1]):
            v = lq.iat[i, j]
            ax.text(j, i - 0.12, f"{tr_num(v, 2)}×", ha="center", va="center", fontsize=10.5, fontweight="semibold",
                    color="white" if abs(z[i, j]) > 0.95 else INK)
            ax.text(j, i + 0.25, f"pay {tr_pct(share.iat[i, j])}", ha="center", va="center", fontsize=7.5,
                    color="white" if abs(z[i, j]) > 0.95 else MUTED)
    ax.set_xticks(range(len(REGIONS)), [REGION_LABELS[r] for r in REGIONS], fontsize=10.5, color=INK)
    ax.set_yticks(range(len(order)), order, fontsize=10.5, color=INK)
    ax.xaxis.tick_top()
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    axb.barh(range(len(order)), world_share.to_numpy(), color="#CBD5E1", height=0.62)
    for i, v in enumerate(world_share):
        axb.text(v + 0.003, i, tr_pct(v, 1), va="center", fontsize=9, color=MUTED)
    axb.set_title("Dünya satışındaki payı", fontsize=10, color=MUTED, fontweight="normal", loc="left")
    axb.tick_params(labelleft=False)
    axb.set_xlim(0, world_share.max() * 1.3)
    axb.xaxis.set_visible(False)
    axb.grid(False)
    for s in axb.spines.values():
        s.set_visible(False)
    frame(fig, f"Japonya rol yapma oyunlarında {tr_num(lq.loc['Rol yapma', 'JP'], 1)} kat uzman, nişancı oyunlarında neredeyse yok",
          "Konum katsayısı = türün bölgedeki payı ÷ türün dünyadaki payı · 1× dünya ortalaması · kırmızı: bölge o türe ilgili, mavi: ilgisiz",
          top=0.84)
    return fig


# ----------------------------------------------------------------------------- 03 yaşam döngüsü
def platform_lifecycle(lc: pd.DataFrame, highlight=("PS2", "Wii", "DS", "X360")) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(12, 6.6))
    piv = lc.pivot_table(index="t", columns="Platform", values="share").fillna(0).loc[0:12]
    for p in piv.columns:
        if p not in highlight:
            ax.plot(piv.index, piv[p] * 100, color="#D1D5DB", lw=1.1, zorder=1)
    for p, c in zip(highlight, HIGHLIGHT):
        if p in piv:
            ax.plot(piv.index, piv[p] * 100, color=c, lw=2.2, zorder=3)
            t_pk = int(piv[p].idxmax())
            ax.text(t_pk, piv[p].max() * 100 + 0.9, p, color=c, fontsize=10.5, fontweight="bold", ha="center", va="bottom",
                    bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none", "alpha": 0.85})
    med = piv.median(axis=1) * 100
    ax.plot(med.index, med, color=INK, lw=3, zorder=4, label="Medyan platform")
    ax.fill_between(med.index, piv.quantile(0.25, axis=1) * 100, piv.quantile(0.75, axis=1) * 100,
                    color=INK, alpha=0.07, zorder=0, label="Çeyrekler arası aralık")
    peak_t = int(med.idxmax())
    ax.annotate(f"Medyan zirve: çıkıştan {peak_t} yıl sonra\n(ömür boyu satışın %{tr_num(med.max())}'i o yıl)",
                xy=(peak_t, med.max()), xytext=(peak_t + 3.6, med.max() + 13), fontsize=9.5,
                arrowprops={"arrowstyle": "-", "color": FAINT, "lw": 0.8})
    ax.set_xlabel("Platformun çıkışından bu yana geçen yıl")
    ax.set_ylabel("Ömür boyu yazılım satışındaki pay (%)")
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, None)
    ax.set_xticks(range(0, 13))
    ax.legend(loc="upper right")
    ax.grid(axis="x", visible=False)
    frame(fig, "Bir konsolun yazılım satışlarının yarısı ilk 3–4 yılda gerçekleşiyor",
          f"Toplamı 150 M kopyayı aşan {piv.shape[1]} konsol; her çizgi platformun yıllık satışının kendi ömür boyu toplamına oranı",
          top=0.83)
    fig.subplots_adjust(left=0.08, right=0.95, bottom=0.12)
    return fig


# ----------------------------------------------------------------------------- 04 yayıncılar
def publishers(top: pd.DataFrame, hhi: pd.DataFrame, spikes: dict[int, str] | None = None) -> plt.Figure:
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 6.4), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.32})
    t = top.iloc[::-1]
    colors = [ACCENT if p == "Nintendo" else "#94A3B8" for p in t.index]
    ax.barh(range(len(t)), t["share"] * 100, color=colors, height=0.66)
    for i, (_p, r) in enumerate(t.iterrows()):
        ax.text(r["share"] * 100 + 0.3, i, f"%{tr_num(r['share'] * 100, 1)}  ·  {tr_num(r['games'])} oyun, hit oranı %{tr_num(r['hit_rate'] * 100)}",
                va="center", fontsize=8.8, color=MUTED)
    ax.set_yticks(range(len(t)), [p.replace(" Entertainment", "").replace(" Computer", "").replace(" Interactive", "") for p in t.index],
                  color=INK)
    ax.set_xlim(0, t["share"].max() * 100 * 1.75)
    ax.set_xlabel("Tüm satışlardaki pay (%)")
    ax.set_title("En büyük 10 yayıncı (1980–2016)")
    ax.grid(axis="y", visible=False)
    ax2.axhspan(0, 1500, color="#ECFDF5", zorder=0)
    ax2.text(hhi.index.min() + 0.3, 60, "Yoğun olmayan pazar (HHI < 1.500)", fontsize=8.8, color="#047857", va="bottom")
    ax2.plot(hhi.index, hhi["HHI"], color=INK, lw=2.2, marker="o", ms=3.5)
    ax2.set_ylim(0, max(1800, hhi["HHI"].max() * 1.18))
    for y, label in (spikes or {}).items():
        if y in hhi.index:
            ax2.annotate(label, xy=(y, hhi.loc[y, "HHI"]), xytext=(y + 0.8, hhi.loc[y, "HHI"] + 70),
                         fontsize=8.8, color=INK, ha="left", va="bottom",
                         arrowprops={"arrowstyle": "-", "color": FAINT, "lw": 0.8})
    ax2.xaxis.set_major_locator(mpl.ticker.MultipleLocator(5))
    ax2.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v)}"))
    ax2.set_ylabel("Herfindahl–Hirschman Endeksi")
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: tr_num(v)))
    axr = ax2.twinx()
    axr.plot(hhi.index, hhi["CR5"] * 100, color=ACCENT, lw=1.6, ls="--")
    axr.set_ylim(0, 100)
    axr.set_ylabel("İlk 5 yayıncının payı, CR5 (%)", color=ACCENT)
    axr.tick_params(colors=ACCENT)
    axr.spines["right"].set_visible(True)
    axr.spines["right"].set_color(GRID)
    axr.grid(False)
    ax2.set_title("Yoğunlaşma yıllara göre")
    ax2.grid(axis="x", visible=False)
    frame(fig, "Nintendo tek başına satışların beşte birini yapıyor; pazar ise çoğu yıl yoğun değil",
          "Solda yayıncı payları; sağda yıllık HHI (siyah) ve ilk beş yayıncının payı (mor, kesikli) · sıçramalar tek bir dev çıkışın etkisi",
          top=0.8)
    fig.subplots_adjust(left=0.13, right=0.93, bottom=0.12)
    return fig


# ----------------------------------------------------------------------------- 05 yoğunlaşma
def sales_concentration(sales: np.ndarray, lorenz_xy: tuple, conc: dict) -> plt.Figure:
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 6.2), gridspec_kw={"wspace": 0.25})
    x, y = lorenz_xy
    ax.plot([0, 1], [0, 1], color=FAINT, lw=1, ls="--")
    ax.fill_between(x, y, x, color=ACCENT, alpha=0.12)
    ax.plot(x, y, color=ACCENT, lw=2.4)
    for q, label in ((0.99, "en çok satan %1"), (0.90, "en çok satan %10")):
        yy = np.interp(q, x, y)
        ax.plot([q, q], [yy, 1], color=INK, lw=1)
        ax.annotate(f"{label}\nsatışın %{tr_num((1 - yy) * 100)}'i", xy=(q, (yy + 1) / 2), xytext=(q - 0.42, (yy + 1) / 2 + (0.06 if q > 0.95 else -0.12)),
                    fontsize=9.5, arrowprops={"arrowstyle": "-", "color": FAINT, "lw": 0.8})
    ax.text(0.04, 0.9, f"Gini = {tr_num(conc['gini'], 2)}", fontsize=13, fontweight="semibold", color=ACCENT)
    ax.set_xlabel("Oyunların birikimli payı (azdan çoğa)")
    ax.set_ylabel("Satışların birikimli payı")
    ax.set_title("Lorenz eğrisi")
    pct = FuncFormatter(lambda v, _: f"%{tr_num(v * 100)}")
    ax.xaxis.set_major_formatter(pct)
    ax.yaxis.set_major_formatter(pct)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    logs = np.log10(sales[sales > 0])
    # Satışlar 0,01 M adımlarla kaydedildiği için alt uçta boş bin oluşmaması adına 0,25 log genişlik
    bins = np.arange(-2.0, 2.01, 0.25)
    n, edges, patches = ax2.hist(logs, bins=bins, color="#CBD5E1", edgecolor="white", linewidth=0.5)
    for p, e in zip(patches, edges[:-1]):
        if e >= -0.001:
            p.set_facecolor(ACCENT)
    med = np.median(sales)
    ax2.axvline(np.log10(med), color=INK, lw=1.2)
    ax2.text(np.log10(med) + 0.04, n.max() * 0.95, f"Medyan oyun\n{tr_num(med * 1000)} bin kopya", fontsize=9.5)
    ax2.text(0.05, n.max() * 0.45, f"1 M+ satan\noyunlar: %{tr_num(conc['hit_share_games'] * 100)}\n(satışın %{tr_num(conc['hit_share_sales'] * 100)}'i)",
             fontsize=9.5, color=ACCENT, fontweight="semibold")
    ax2.set_xticks([-2, -1, 0, 1, 2], ["10 bin", "100 bin", "1 M", "10 M", "100 M"])
    ax2.set_xlabel("Küresel satış (log ölçek)")
    ax2.set_ylabel("Oyun sayısı")
    ax2.set_title("Satış dağılımı")
    ax2.grid(axis="x", visible=False)
    frame(fig, f"Oyunların %{tr_num(conc['hit_share_games'] * 100)}'si satışların %{tr_num(conc['hit_share_sales'] * 100)}'ini yapıyor: tipik bir 'kazanan çoğunu alır' pazarı",
          "Satışlar log-normale yakın, sağa aşırı çarpık bir dağılım izliyor; bu yüzden analizlerde ortalama yerine medyan ve sıra temelli testler kullanıldı",
          top=0.8)
    fig.subplots_adjust(left=0.07, right=0.97, bottom=0.13)
    return fig


# ----------------------------------------------------------------------------- 06 puan × satış
def _binned(ax, x, y, bins, color):
    idx = np.digitize(x, bins)
    centers, med, lo, hi = [], [], [], []
    for i in range(1, len(bins)):
        v = y[idx == i]
        if len(v) >= 25:
            centers.append((bins[i - 1] + bins[i]) / 2)
            med.append(np.median(v))
            lo.append(np.quantile(v, 0.25))
            hi.append(np.quantile(v, 0.75))
    ax.fill_between(centers, lo, hi, color=color, alpha=0.18, lw=0)
    ax.plot(centers, med, color=color, lw=2.6, marker="o", ms=4)
    return np.array(centers), np.array(med)


def score_vs_sales(df: pd.DataFrame, rho_critic: float, rho_user: float, critic_effect: float) -> plt.Figure:
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 6.3), sharey=True, gridspec_kw={"wspace": 0.08})
    d = df.dropna(subset=["Critic"])
    d = d[d["Global"] > 0]
    y = np.log10(d["Global"].to_numpy(float))
    ax.scatter(d["Critic"], y, s=5, color="#94A3B8", alpha=0.18, lw=0, rasterized=True)
    cx, cm = _binned(ax, d["Critic"].to_numpy(float), y, np.arange(20, 101, 5), "#2563EB")
    ax.set_xlabel("Metacritic eleştirmen puanı (0–100)")
    ax.set_title(f"Eleştirmen puanı  ·  Spearman ρ = {tr_num(rho_critic, 2)}", color="#2563EB")
    ax.text(cx[-1] - 1, cm[-1] + 0.25, f"{tr_num(10 ** cm[-1], 1)} M", ha="right", fontsize=9.5, color="#2563EB", fontweight="semibold")
    ax.text(cx[3], cm[3] - 0.35, f"{tr_num(10 ** cm[3] * 1000)} bin", ha="center", fontsize=9.5, color="#2563EB", fontweight="semibold")
    u = df.dropna(subset=["UserScore"])
    u = u[u["Global"] > 0]
    yu = np.log10(u["Global"].to_numpy(float))
    ax2.scatter(u["UserScore"], yu, s=5, color="#94A3B8", alpha=0.18, lw=0, rasterized=True)
    _binned(ax2, u["UserScore"].to_numpy(float), yu, np.arange(2, 10.01, 0.5), "#E11D48")
    ax2.set_xlabel("Metacritic kullanıcı puanı (0–10)")
    ax2.set_title(f"Kullanıcı puanı  ·  Spearman ρ = {tr_num(rho_user, 2)}", color="#E11D48")
    ax.set_yticks([-2, -1, 0, 1], ["10 bin", "100 bin", "1 M", "10 M"])
    ax.set_ylabel("Küresel satış (log ölçek)")
    ax.set_ylim(-2.1, 1.5)
    for a in (ax, ax2):
        a.grid(axis="x", visible=False)
    frame(fig, "Eleştirmen puanı satışı güçlü biçimde öngörüyor; kullanıcı puanı çok daha zayıf",
          f"Noktalar oyunlar; çizgi puan aralığındaki medyan satış, bant çeyrekler arası aralık · Kontrollü regresyonda +10 eleştirmen puanı ≈ +%{tr_num(critic_effect)} satış",
          top=0.8)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.13)
    return fig


# ----------------------------------------------------------------------------- 07 regresyon
def regression_forest(table: pd.DataFrame, r2: float, n: int) -> plt.Figure:
    names = {"critic10": "Eleştirmen puanı (+10)", "UserScore": "Kullanıcı puanı (+1)", "pub_hit_pct": "Yayıncının geçmiş hit oranı (+1 puan)",
             "year_c": "Çıkış yılı (+1)", "Handheld[T.True]": "Taşınabilir konsol", "C(Maker)[T.Nintendo]": "Nintendo platformu",
             "C(Maker)[T.Microsoft]": "Microsoft platformu", "C(Maker)[T.PC]": "PC"}
    t = table.copy()
    t["label"] = [names.get(i, i.replace("C(Genre_TR)[T.", "Tür: ").rstrip("]")) for i in t.index]
    t["group"] = ["Tür" if i.startswith("C(Genre") else "Platform" if ("Maker" in i or "Handheld" in i) else "Puan ve yayıncı" for i in t.index]
    group_order = ["Tür", "Platform", "Puan ve yayıncı"]   # alttan üste
    t = pd.concat([t[t["group"] == g].sort_values("pct") for g in group_order])
    fig, ax = plt.subplots(figsize=(12, 8.2))
    colors = {"Puan ve yayıncı": "#2563EB", "Platform": "#0D9488", "Tür": "#F59E0B"}
    clip = 120
    for i, (_, r) in enumerate(t.iterrows()):
        sig = r["p"] < 0.05
        c = colors[r["group"]] if sig else "#CBD5E1"
        ax.plot([max(r["pct_lo"], -100), min(r["pct_hi"], clip)], [i, i], color=c, lw=2.2, solid_capstyle="round")
        ax.plot(r["pct"], i, "o", color=c, ms=7, mec="white", mew=1.2)
        label = f"{'+' if r['pct'] > 0 else '−'}%{tr_num(abs(r['pct']))}"
        if r["pct"] < 0:
            ax.text(max(r["pct_lo"], -100) - 3, i, label, va="center", ha="right", fontsize=9, color=INK if sig else FAINT)
        else:
            ax.text(min(r["pct_hi"], clip) + 3, i, label, va="center", ha="left", fontsize=9, color=INK if sig else FAINT)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(len(t)), t["label"], color=INK)
    ax.set_xlim(-118, clip + 25)
    ax.set_xlabel("Satışa etki (%), diğer değişkenler sabitken · %95 güven aralığı")
    ax.xaxis.set_major_locator(mpl.ticker.FixedLocator([-100, -50, 0, 50, 100]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{'+' if v > 0 else '−' if v < 0 else ''}%{tr_num(abs(v))}"))
    ax.grid(axis="y", visible=False)
    handles = [mpl.lines.Line2D([], [], color=c, lw=3, label=g) for g, c in colors.items()]
    handles.append(mpl.lines.Line2D([], [], color="#CBD5E1", lw=3, label="Anlamlı değil (p ≥ 0,05)"))
    ax.legend(handles=handles, loc="lower right")
    frame(fig, "Kontrollü modelde en güçlü kaldıraçlar: eleştirmen puanı ve yayıncı geçmişi",
          f"log(satış) üzerine OLS, HC3 dayanıklı standart hatalar · n = {tr_num(n)} oyun, R² = {tr_num(r2, 2)} · referans: Aksiyon türü, Sony platformu",
          top=0.86)
    fig.subplots_adjust(left=0.27, right=0.96, bottom=0.1)
    return fig


# ----------------------------------------------------------------------------- 08 birinci taraf
def first_party(df: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(12, 6.2))
    makers = ["Nintendo", "Sony", "Microsoft"]
    rng = np.random.default_rng(0)
    pos = 0
    ticks, labels = [], []
    for m in makers:
        d = df[(df["Maker"] == m) & (df["Global"] > 0)]
        for fp, color in ((True, ACCENT), (False, "#94A3B8")):
            v = np.log10(d.loc[d["FirstParty"] == fp, "Global"].to_numpy(float))
            if len(v) == 0:
                continue
            jitter = rng.normal(0, 0.07, len(v))
            ax.scatter(pos + jitter, v, s=4, color=color, alpha=0.25 if not fp else 0.45, lw=0, rasterized=True)
            q1, med, q3 = np.quantile(v, [0.25, 0.5, 0.75])
            ax.add_patch(mpl.patches.FancyBboxPatch((pos - 0.22, q1), 0.44, q3 - q1, boxstyle="round,pad=0,rounding_size=0.03",
                                                    facecolor="none", edgecolor=INK, lw=1.3, zorder=3))
            ax.plot([pos - 0.22, pos + 0.22], [med, med], color=INK, lw=2.4, zorder=4)
            ax.text(pos + 0.27, med, f"{tr_num(10 ** med * 1000)} bin" if 10 ** med < 1 else f"{tr_num(10 ** med, 2)} M",
                    va="center", fontsize=9.5, fontweight="semibold")
            ticks.append(pos)
            labels.append(f"{'Platform sahibi' if fp else 'Üçüncü taraf'}\n(n = {tr_num(len(v))})")
            pos += 1
        ax.text(pos - 1.5, 1.75, f"{m} platformları", ha="center", fontsize=11, fontweight="semibold")
        pos += 0.7
    ax.set_xticks(ticks, labels, fontsize=9.5)
    ax.set_yticks([-2, -1, 0, 1], ["10 bin", "100 bin", "1 M", "10 M"])
    ax.set_ylim(-2.2, 2)
    ax.set_ylabel("Küresel satış (log ölçek)")
    ax.grid(axis="x", visible=False)
    nd = df[(df["Maker"] == "Nintendo") & (df["Global"] > 0)]
    ratio = nd.loc[nd["FirstParty"], "Global"].median() / nd.loc[~nd["FirstParty"], "Global"].median()
    frame(fig, f"Nintendo konsollarında Nintendo oyunları üçüncü taraflardan {tr_num(ratio, 1)} kat fazla satıyor (medyan)",
          "Her nokta bir oyun · kutu çeyrekler arası aralık, kalın çizgi medyan · Platform sahibi: Nintendo, Sony Computer Entertainment, Microsoft Game Studios",
          top=0.84)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.15)
    return fig


# ----------------------------------------------------------------------------- 09 model
def model_performance(reports, prevalence: float, test_years: tuple) -> plt.Figure:
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.6), gridspec_kw={"wspace": 0.28})
    colors = ["#94A3B8", "#0D9488", ACCENT]
    for rep, c in zip(reports, colors):
        fpr, tpr = rep.roc
        axes[0].plot(fpr, tpr, color=c, lw=2.2, label=f"{rep.name.split(':')[0]} · {tr_num(rep.roc_auc, 2)}")
        rc, pr = rep.pr
        axes[1].plot(rc, pr, color=c, lw=2.2, label=f"PR-AUC {tr_num(rep.pr_auc, 2)}")
        mp, fr = rep.calibration
        if not rep.name.startswith("Referans"):
            axes[2].plot(mp, fr, color=c, lw=2, marker="o", ms=4, label=f"Brier {tr_num(rep.brier, 3)}")
    axes[0].plot([0, 1], [0, 1], color=FAINT, ls="--", lw=1)
    axes[0].set(xlabel="Yanlış pozitif oranı", ylabel="Doğru pozitif oranı (duyarlılık)")
    axes[0].set_title("ROC eğrisi (AUC)")
    axes[0].legend(loc="lower right", fontsize=8.5)
    axes[1].axhline(prevalence, color=FAINT, ls="--", lw=1)
    axes[1].text(0.98, prevalence + 0.02, f"rastgele: {tr_num(prevalence, 2)}", ha="right", fontsize=8.5, color=MUTED)
    axes[1].set(xlabel="Duyarlılık (yakalanan hit oranı)", ylabel="Kesinlik (tahmin edilen hitlerin isabeti)")
    axes[1].set_title("Kesinlik–duyarlılık (PR-AUC)")
    axes[1].legend(loc="upper right", fontsize=8.5)
    axes[2].plot([0, 1], [0, 1], color=FAINT, ls="--", lw=1)
    axes[2].set(xlabel="Tahmin edilen hit olasılığı", ylabel="Gerçekleşen hit oranı")
    axes[2].set_title("Kalibrasyon")
    axes[2].legend(loc="upper left", fontsize=8.5)
    dec = FuncFormatter(lambda v, _: tr_num(v, 1))
    for a in axes:
        a.set_xlim(0, 1)
        a.set_ylim(0, 1.02)
        a.xaxis.set_major_formatter(dec)
        a.yaxis.set_major_formatter(dec)
    best = max(reports[1:], key=lambda r: r.pr_auc)
    frame(fig, f"Model, hiç görmediği {test_years[0]}–{test_years[1]} oyunlarının hit olup olmayacağını {tr_num(best.roc_auc, 2)} AUC ile ayırt ediyor",
          f"Hit = 1 M+ kopya · 2000–2010 ile eğitildi · En yüksek puanlı %10'luk dilimde isabet %{tr_num(best.precision_at_10 * 100)} (rastgeleye göre {tr_num(best.lift_at_10, 1)} kat)",
          top=0.76)
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.15)
    return fig


def feature_importance(imp: pd.DataFrame) -> plt.Figure:
    d = imp[imp["mean"] > 0.001].iloc[::-1]
    fig, ax = plt.subplots(figsize=(12, 5.6))
    colors = [ACCENT if i >= len(d) - 2 else "#94A3B8" for i in range(len(d))]
    ax.barh(d["label"], d["mean"], xerr=d["std"], color=colors, height=0.62, error_kw={"ecolor": INK, "lw": 1, "capsize": 3})
    for i, v in enumerate(d["mean"]):
        ax.text(v + d["std"].iloc[i] + 0.004, i, tr_num(v, 3), va="center", fontsize=9, color=MUTED)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: tr_num(v, 2)))
    ax.set_xlabel("PR-AUC'deki düşüş (özellik karıştırıldığında) · 10 tekrar ortalaması ± std")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", colors=INK)
    frame(fig, "Hit tahmininde iki sinyal öne çıkıyor: eleştirmen puanı ve yayıncının geçmiş satışları",
          "Permütasyon önemi, test yılları (2011–2015) üzerinde · Tür ve platform bilgisi tek başına sınırlı katkı sağlıyor",
          top=0.82)
    fig.subplots_adjust(left=0.25, right=0.96, bottom=0.14)
    return fig


# ----------------------------------------------------------------------------- 11 en çok satanlar
def best_sellers(df: pd.DataFrame, n: int = 20) -> plt.Figure:
    d = df.nlargest(n, "Global").iloc[::-1]
    fig, ax = plt.subplots(figsize=(12, 8.4))
    left = np.zeros(len(d))
    for r in REGIONS:
        v = d[f"{r}_Sales"].to_numpy(float)
        ax.barh(range(len(d)), v, left=left, color=REGION_COLORS[r], height=0.7, label=REGION_LABELS[r])
        left += v
    for i, (_, row) in enumerate(d.iterrows()):
        ax.text(row["Global"] + 0.6, i, f"{tr_num(row['Global'], 1)} M", va="center", fontsize=9.5, fontweight="semibold")
    ax.set_yticks(range(len(d)), [f"{r.Name}  ({r.Platform}, {r.Year})" for r in d.itertuples()], color=INK, fontsize=9.8)
    ax.set_xlabel("Küresel satış (milyon kopya)")
    ax.set_xlim(0, d["Global"].max() * 1.12)
    ax.legend(loc="center right", ncols=1, bbox_to_anchor=(1.0, 0.45))
    ax.grid(axis="y", visible=False)
    nin = int((d["Publisher"] == "Nintendo").sum())
    frame(fig, f"En çok satan {n} oyunun {nin}'i Nintendo'nun",
          "Bölgesel kırılımla tüm zamanların en çok satanları · Wii Sports, Super Mario Bros. ve Duck Hunt konsolla birlikte verildi",
          top=0.87)
    fig.subplots_adjust(left=0.34, right=0.97, bottom=0.1)
    return fig
