"""Komut satırı:

    python -m vgsales download     ham verileri indir ve sağlama toplamını doğrula
    python -m vgsales run          tüm analizi çalıştır (grafikler + reports/)
    python -m vgsales summary      ana bulguları terminalde özetle
    python -m vgsales predict "Oyun adı"   test yıllarındaki bir oyunun hit olasılığı
"""
from __future__ import annotations

import argparse
import json
import sys

from .config import REPORTS


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vgsales", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("download", help="Ham verileri indir")
    d.add_argument("--force", action="store_true")
    r = sub.add_parser("run", help="Analizi çalıştır")
    r.add_argument("--no-figures", action="store_true")
    sub.add_parser("summary", help="Bulguları özetle")
    p = sub.add_parser("predict", help="Hit olasılığı (2011–2015 test oyunları)")
    p.add_argument("name")
    args = ap.parse_args(argv)

    if args.cmd == "download":
        from .data import download
        for path in download(force=args.force):
            print(f"✓ {path.name}")
        return 0
    if args.cmd == "run":
        from .pipeline import run_all
        res = run_all(make_figures=not args.no_figures)
        print(f"✓ {res['data_quality']['rows']} oyun analiz edildi → reports/results.json, reports/rapor.md")
        return 0
    if args.cmd == "summary":
        path = REPORTS / "results.json"
        if not path.exists():
            print("Önce 'python -m vgsales run' çalıştırın.", file=sys.stderr)
            return 1
        res = json.loads(path.read_text(encoding="utf-8"))
        for h in res["hypotheses"]:
            mark = "✓" if h["p_holm"] < 0.05 else "✗"
            print(f"{mark} {h['id']} {h['hypothesis']}\n    {h['interpretation']}")
        bm = res["hit_model"]["best_metrics"]
        print(f"\nHit modeli ({res['hit_model']['best']}): ROC-AUC {bm['roc_auc']:.3f}, PR-AUC {bm['pr_auc']:.3f}")
        return 0
    if args.cmd == "predict":
        import pandas as pd
        path = REPORTS / "hit_tahminleri_2011_2015.csv"
        if not path.exists():
            print("Önce 'python -m vgsales run' çalıştırın.", file=sys.stderr)
            return 1
        df = pd.read_csv(path)
        hits = df[df["Name"].str.contains(args.name, case=False, regex=False)]
        if hits.empty:
            print("Test yıllarında (2011–2015) bu isimde oyun bulunamadı.", file=sys.stderr)
            return 1
        from .fmt import tr_num
        for row in hits.head(10).itertuples():
            print(f"{row.Name} ({row.Platform}, {row.Year}): hit olasılığı %{tr_num(row.p_hit * 100)} · "
                  f"gerçek satış {tr_num(row.Global, 2)} M{' ✓ hit' if row.hit else ''}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
