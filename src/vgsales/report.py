"""results.json'dan Markdown rapor üretir (README'deki sayıların tek kaynağı)."""
from __future__ import annotations

from pathlib import Path

from .fmt import tr_num, tr_pct


def p_text(p: float) -> str:
    return "< 0,001" if p < 0.001 else tr_num(p, 3)


def write_report(res: dict, path: Path) -> Path:
    q, m, c, reg, hm = res["data_quality"], res["market"], res["concentration"], res["regression"], res["hit_model"]
    e = reg["effects_pct"]
    lines = [
        "# Video Oyunu Satışları — Analiz Raporu",
        "",
        "> Bu dosya `python -m vgsales run` ile otomatik üretilir; elle düzenlemeyin.",
        "",
        "## 1. Veri",
        "",
        f"- {tr_num(q['rows'])} oyun, {q['platforms']} platform, {tr_num(q['publishers'])} yayıncı, {q['genres']} tür; "
        f"toplam {tr_num(q['total_sales_m'])} milyon kopya.",
        f"- Yılı eksik {q['missing_year']} kayıt zaman analizlerinden çıkarıldı; 2016 yarım kazındığı ve 2017+ yalnızca "
        f"birkaç kayıt içerdiği için ({q['rows_after_2015']} kayıt) zaman serileri 2015'te biter.",
        f"- Eleştirmen puanı {tr_num(q['with_critic'])}, kullanıcı puanı {tr_num(q['with_user_score'])}, ESRB "
        f"{tr_num(q['with_esrb'])} oyunda mevcut.",
        "",
        "## 2. Pazar",
        "",
        f"- Satış zirvesi {m['peak_year']} ({tr_num(m['peak_sales_m'])} M kopya); en çok oyun {m['peak_games_year']}'da çıktı ({tr_num(m['peak_games'])}).",
        f"- Oyun başına ortalama satış 1985–1994'te {tr_num(m['mean_per_game_1985_1994'], 2)} M, 2006–2015'te "
        f"{tr_num(m['mean_per_game_2006_2015'], 2)} M.",
        f"- Japonya'nın payı 1990'larda {tr_pct(m['jp_share_1990s'])}, 2010–2015'te {tr_pct(m['jp_share_2010s'])}.",
        f"- Gini = {tr_num(c['gini'], 3)}; en çok satan %1 → satışın {tr_pct(c['top1_share'])}'i, %10 → {tr_pct(c['top10_share'])}'i. "
        f"Hit (1 M+) oyunlar: oyunların {tr_pct(c['hit_share_games'], 1)}'i, satışın {tr_pct(c['hit_share_sales'])}'i.",
        "",
        "## 3. Hipotez testleri (Holm düzeltmeli)",
        "",
        "| # | Hipotez | Test | Etki | p (Holm) | Sonuç |",
        "|---|---|---|---|---|---|",
    ]
    for h in res["hypotheses"]:
        ci = f" [{tr_num(h['effect_ci'][0], 2)}; {tr_num(h['effect_ci'][1], 2)}]" if h["effect_ci"] else ""
        verdict = "Desteklendi" if h["p_holm"] < 0.05 else "Desteklenmedi"
        lines.append(f"| {h['id']} | {h['hypothesis']} | {h['test']} | {h['effect_name']} = {tr_num(h['effect'], 2)}{ci} | "
                     f"{p_text(h['p_holm'])} | **{verdict}** |")
    lines += ["", *[f"- **{h['id']}:** {h['interpretation']}" for h in res["hypotheses"]], "",
              "## 4. Kontrollü regresyon: log(satış)", "",
              f"n = {tr_num(reg['n'])}, R² = {tr_num(reg['r2'], 3)} (düzeltilmiş {tr_num(reg['adj_r2'], 3)}), HC3 standart hatalar.", "",
              "| Değişken | Etki (%) | %95 GA | p |", "|---|---|---|---|"]
    names = {"critic10": "Eleştirmen puanı (+10)", "UserScore": "Kullanıcı puanı (+1)", "pub_hit_pct": "Yayıncının geçmiş hit oranı (+1 puan)",
             "year_c": "Çıkış yılı (+1)", "Handheld[T.True]": "Taşınabilir konsol", "C(Maker)[T.Nintendo]": "Nintendo platformu (Sony'ye göre)",
             "C(Maker)[T.Microsoft]": "Microsoft platformu (Sony'ye göre)", "C(Maker)[T.PC]": "PC (Sony'ye göre)"}
    for k, v in sorted(e.items(), key=lambda kv: -abs(kv[1]["pct"])):
        label = names.get(k, k.replace("C(Genre_TR)[T.", "Tür: ").rstrip("]") + (" (Aksiyon'a göre)" if "Genre" in k else ""))
        lines.append(f"| {label} | {'+' if v['pct'] > 0 else ''}{tr_num(v['pct'], 1)} | {tr_num(v['lo'], 1)} … {tr_num(v['hi'], 1)} | {p_text(v['p'])} |")
    lines += ["", "## 5. Hit modeli", "",
              f"Eğitim {hm['train']['years'][0]}–{hm['train']['years'][1]} (n = {tr_num(hm['train']['n'])}, hit oranı {tr_pct(hm['train']['hit_rate'], 1)}), "
              f"test {hm['test']['years'][0]}–{hm['test']['years'][1]} (n = {tr_num(hm['test']['n'])}, hit oranı {tr_pct(hm['test']['hit_rate'], 1)}).", "",
              "| Model | ROC-AUC | PR-AUC | Brier | İlk %10 kesinlik | Kaldıraç |", "|---|---|---|---|---|---|"]
    for name, mt in hm["metrics"].items():
        lines.append(f"| {name} | {tr_num(mt['roc_auc'], 3)} | {tr_num(mt['pr_auc'], 3)} | {tr_num(mt['brier'], 3)} | "
                     f"{tr_pct(mt['precision_at_10'], 1)} | {tr_num(mt['lift_at_10'], 1)}× |")
    lines += ["", "Permütasyon önemi (PR-AUC düşüşü):", ""]
    lines += [f"- {i['feature']}: {tr_num(i['mean'], 3)} ± {tr_num(i['std'], 3)}" for i in hm["importance"][:6]]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
