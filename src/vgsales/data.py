"""Veri edinme, doğrulama, temizleme ve iki kaynağın birleştirilmesi.

İki kaynak:
  1. vgsales.csv — VGChartz kazıması; yayıncı ve bölgesel satışlar (milyon kopya).
  2. games_ratings_2016.csv — Aralık 2016 kazıması; Metacritic eleştirmen puanı (0–100),
     kullanıcı puanı (0–10) ve ESRB sınıfı.

Birleştirme anahtarı (Name, Platform); kaynak 2'nin satış sütunları kullanılmaz, yalnızca
puanlar ve ESRB alınır. Böylece satış rakamları tek bir tutarlı kaynaktan gelir.
"""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DATA_PROCESSED, DATA_RAW, GENRE_TR, PLATFORMS, SOURCES

SALES_COLS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def download(force: bool = False, raw_dir: Path = DATA_RAW) -> list[Path]:
    """Ham dosyaları indirir ve MD5 ile doğrular."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for name, meta in SOURCES.items():
        path = raw_dir / name
        if force or not path.exists():
            urllib.request.urlretrieve(meta["url"], path)
        if md5(path) != meta["md5"]:
            raise ValueError(f"{name} sağlama toplamı uyuşmuyor; dosya değişmiş olabilir")
        out.append(path)
    return out


def load_sales(path: Path | None = None) -> pd.DataFrame:
    df = pd.read_csv(path or DATA_RAW / "vgsales.csv")
    df = df.rename(columns={"Year": "Year"})
    return df


def load_ratings(path: Path | None = None) -> pd.DataFrame:
    df = pd.read_csv(path or DATA_RAW / "games_ratings_2016.csv", na_values={"User_Score": ["tbd"]})
    return df


def clean_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Temizlik kuralları (her biri raporda sayılarıyla belirtilir):

    - Yılı olmayan kayıtlar zaman analizlerinden dışlanır ama satış toplamlarında kalır.
    - Yayıncısı boş/"Unknown" olanlar "Bilinmiyor" olarak işaretlenir.
    - Global satış, bölgesel toplamdan en fazla 0,02 M sapar (yuvarlama); bölgesel toplam esas alınır.
    """
    out = df.copy()
    out["Publisher"] = out["Publisher"].fillna("Unknown").replace({"Unknown": "Bilinmiyor"})
    out["Year"] = out["Year"].astype("Float64").round().astype("Int64")
    out["Global"] = out[SALES_COLS].sum(axis=1).round(2)
    out["Genre_TR"] = out["Genre"].map(GENRE_TR)
    meta = out["Platform"].map(PLATFORMS)
    out["Maker"] = meta.map(lambda m: m[0] if isinstance(m, tuple) else "Diğer")
    out["Generation"] = meta.map(lambda m: m[1] if isinstance(m, tuple) else np.nan).astype("Int64")
    out["Handheld"] = meta.map(lambda m: m[2] if isinstance(m, tuple) else False).astype(bool)
    # Birinci taraf: yayıncı platform üreticisiyle aynı (Nintendo oyunu Nintendo konsolunda vb.)
    first_party = {"Nintendo": "Nintendo", "Sony": "Sony Computer Entertainment", "Microsoft": "Microsoft Game Studios"}
    out["FirstParty"] = [first_party.get(m) == p for m, p in zip(out["Maker"], out["Publisher"])]
    for r in ["NA", "EU", "JP", "Other"]:
        out[f"{r}_Share"] = np.where(out["Global"] > 0, out[f"{r}_Sales"] / out["Global"], np.nan)
    return out


def merge_ratings(sales: pd.DataFrame, ratings: pd.DataFrame) -> pd.DataFrame:
    """(Name, Platform) üzerinden puanları ekler; kaynak 2'deki yinelenen anahtarların ilki alınır."""
    r = (ratings.dropna(subset=["Name"])
         .drop_duplicates(["Name", "Platform"])
         [["Name", "Platform", "Critic_Score", "User_Score", "Rating"]]
         .rename(columns={"Critic_Score": "Critic", "User_Score": "UserScore", "Rating": "ESRB"}))
    r["UserScore"] = pd.to_numeric(r["UserScore"], errors="coerce")
    # ESRB: K-A eski adıyla E'dir; AO/EC/RP çok seyrek → "Diğer"
    r["ESRB"] = r["ESRB"].replace({"K-A": "E"}).where(r["ESRB"].isin(["E", "E10+", "T", "M", "K-A"]) | r["ESRB"].isna(), "Diğer")
    merged = sales.merge(r, on=["Name", "Platform"], how="left", validate="many_to_one")
    return merged


def add_publisher_history(df: pd.DataFrame, threshold: float = 1.0) -> pd.DataFrame:
    """Yayıncının o yıldan ÖNCEKİ performansı (sızıntısız özellik).

    Her oyun için yayıncının yalnızca önceki yıllardaki oyun sayısı, hit oranı ve medyan
    satışı hesaplanır. Aynı yıl ve sonrası kullanılmaz; böylece hit modeli çıkış anında
    bilinemeyecek bilgiyi görmez.
    """
    d = df.dropna(subset=["Year"]).copy()
    d["is_hit"] = (d["Global"] >= threshold).astype(int)
    yearly = (d.groupby(["Publisher", "Year"])
              .agg(n=("Global", "size"), hits=("is_hit", "sum"), sales=("Global", "sum"))
              .reset_index().sort_values(["Publisher", "Year"]))
    g = yearly.groupby("Publisher")
    yearly["prior_games"] = g["n"].cumsum() - yearly["n"]
    yearly["prior_hits"] = g["hits"].cumsum() - yearly["hits"]
    yearly["prior_sales"] = g["sales"].cumsum() - yearly["sales"]
    yearly["pub_prior_games"] = yearly["prior_games"]
    # Laplace düzeltmeli hit oranı: az oyunu olan yayıncıda aşırı uç değerleri yumuşatır
    yearly["pub_prior_hit_rate"] = (yearly["prior_hits"] + 1) / (yearly["prior_games"] + 10)
    yearly["pub_prior_avg_sales"] = np.where(yearly["prior_games"] > 0,
                                             yearly["prior_sales"] / yearly["prior_games"].clip(lower=1), 0.0)
    cols = ["Publisher", "Year", "pub_prior_games", "pub_prior_hit_rate", "pub_prior_avg_sales"]
    return df.merge(yearly[cols], on=["Publisher", "Year"], how="left")


def build_dataset(raw_dir: Path = DATA_RAW) -> pd.DataFrame:
    sales = clean_sales(load_sales(raw_dir / "vgsales.csv"))
    merged = merge_ratings(sales, load_ratings(raw_dir / "games_ratings_2016.csv"))
    return add_publisher_history(merged)


def quality_report(df: pd.DataFrame) -> dict:
    """Veri kalitesi özeti: README ve rapordaki sayıların kaynağı."""
    return {
        "rows": int(len(df)),
        "missing_year": int(df["Year"].isna().sum()),
        "unknown_publisher": int((df["Publisher"] == "Bilinmiyor").sum()),
        "with_critic": int(df["Critic"].notna().sum()),
        "with_user_score": int(df["UserScore"].notna().sum()),
        "with_esrb": int(df["ESRB"].notna().sum()),
        "platforms": int(df["Platform"].nunique()),
        "publishers": int(df["Publisher"].nunique()),
        "genres": int(df["Genre"].nunique()),
        "year_min": int(df["Year"].min()),
        "year_max": int(df["Year"].max()),
        "rows_after_2015": int((df["Year"] > 2015).sum()),
        "total_sales_m": round(float(df["Global"].sum()), 1),
    }


def save_processed(df: pd.DataFrame, path: Path | None = None) -> Path:
    path = path or DATA_PROCESSED / "games.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path
