"""Proje genelindeki sabitler ve yollar."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
REPORTS = ROOT / "reports"

SOURCES = {
    "vgsales.csv": {
        "url": "https://raw.githubusercontent.com/ansegura7/DataViz_VideoGameSales/master/data/vgsales.csv",
        "md5": "67fa6f5efdc100db4586aa80556e8620",
        "description": "VGChartz kazıması (Gregory Smith, Kaggle 'Video Game Sales'): 16.598 oyun, bölgesel satış",
    },
    "games_ratings_2016.csv": {
        "url": "https://raw.githubusercontent.com/5hraddha/ice-video-games-sales-analysis/main/datasets/games.csv",
        "md5": "7b2ca70345c75db9b634fe54ed0d42e2",
        "description": "Aralık 2016 sürümü + Metacritic eleştirmen/kullanıcı puanı ve ESRB sınıfı",
    },
}

REGIONS = ["NA", "EU", "JP", "Other"]
REGION_LABELS = {"NA": "Kuzey Amerika", "EU": "Avrupa", "JP": "Japonya", "Other": "Diğer"}

GENRE_TR = {
    "Action": "Aksiyon", "Sports": "Spor", "Shooter": "Nişancı", "Role-Playing": "Rol yapma",
    "Platform": "Platform", "Misc": "Karışık", "Racing": "Yarış", "Fighting": "Dövüş",
    "Simulation": "Simülasyon", "Puzzle": "Bulmaca", "Adventure": "Macera", "Strategy": "Strateji",
}

# Platform → (üretici, nesil, taşınabilir mi). Nesil sınıflandırması yaygın konsol nesilleri tanımına göre.
PLATFORMS: dict[str, tuple[str, int, bool]] = {
    "2600": ("Atari", 2, False), "NES": ("Nintendo", 3, False), "GB": ("Nintendo", 4, True),
    "SNES": ("Nintendo", 4, False), "GEN": ("Sega", 4, False), "NG": ("SNK", 4, False),
    "TG16": ("NEC", 4, False), "SCD": ("Sega", 4, False), "GG": ("Sega", 4, True),
    "PS": ("Sony", 5, False), "N64": ("Nintendo", 5, False), "SAT": ("Sega", 5, False),
    "3DO": ("Panasonic", 5, False), "PCFX": ("NEC", 5, False), "GBA": ("Nintendo", 6, True),
    "PS2": ("Sony", 6, False), "XB": ("Microsoft", 6, False), "GC": ("Nintendo", 6, False),
    "DC": ("Sega", 6, False), "WS": ("Bandai", 5, True), "DS": ("Nintendo", 7, True),
    "PSP": ("Sony", 7, True), "Wii": ("Nintendo", 7, False), "X360": ("Microsoft", 7, False),
    "PS3": ("Sony", 7, False), "3DS": ("Nintendo", 8, True), "PSV": ("Sony", 8, True),
    "WiiU": ("Nintendo", 8, False), "PS4": ("Sony", 8, False), "XOne": ("Microsoft", 8, False),
    "PC": ("PC", 0, False),
}

HIT_THRESHOLD = 1.0          # milyon kopya: "hit" tanımı
FULL_YEARS = (1980, 2015)    # 2016 veri kazındığında yarımdı; 2017+ yalnızca birkaç kayıt
RANDOM_STATE = 42
