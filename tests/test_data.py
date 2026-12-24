import numpy as np
import pandas as pd

from vgsales.config import DATA_RAW, SOURCES
from vgsales.data import SALES_COLS, add_publisher_history, clean_sales, md5, quality_report


def test_raw_files_match_checksums():
    for name, meta in SOURCES.items():
        assert md5(DATA_RAW / name) == meta["md5"], name


def test_shape_and_coverage(df):
    q = quality_report(df)
    assert q["rows"] == 16598
    assert q["genres"] == 12 and q["platforms"] == 31
    # Puan kaynağıyla eşleşme oranı: satırların neredeyse tamamı ikinci kaynakta bulunur
    assert q["with_critic"] > 8000


def test_global_equals_sum_of_regions(df):
    assert np.allclose(df["Global"], df[SALES_COLS].sum(axis=1).round(2))


def test_region_shares_sum_to_one(df):
    d = df[df["Global"] > 0]
    total = d[["NA_Share", "EU_Share", "JP_Share", "Other_Share"]].sum(axis=1)
    assert np.allclose(total, 1, atol=1e-9)


def test_merge_does_not_duplicate_rows(df):
    assert df["Rank"].is_unique


def test_every_platform_has_metadata(df):
    assert (df["Maker"] != "Diğer").all()


def test_first_party_definition(df):
    fp = df[df["FirstParty"]]
    assert set(fp["Maker"]) <= {"Nintendo", "Sony", "Microsoft"}
    assert (df[(df["Publisher"] == "Nintendo") & (df["Maker"] == "Sony")]["FirstParty"] == False).all()  # noqa: E712


def test_publisher_history_uses_only_past_years():
    raw = pd.DataFrame({
        "Rank": range(5), "Name": list("abcde"), "Platform": ["PS2"] * 5,
        "Year": [2000, 2000, 2001, 2002, 2002], "Genre": ["Action"] * 5, "Publisher": ["X"] * 5,
        "NA_Sales": [2.0, 0.1, 0.5, 0.1, 3.0], "EU_Sales": 0.0, "JP_Sales": 0.0, "Other_Sales": 0.0,
        "Global_Sales": [2.0, 0.1, 0.5, 0.1, 3.0],
    })
    out = add_publisher_history(clean_sales(raw)).set_index("Name")
    assert out.loc["a", "pub_prior_games"] == 0          # aynı yıl görülmez
    assert out.loc["b", "pub_prior_games"] == 0
    assert out.loc["c", "pub_prior_games"] == 2
    assert out.loc["d", "pub_prior_games"] == 3
    # 2002'deki 3 M'lik hit, 2002 oyunlarının geçmişine sızmaz
    assert out.loc["d", "pub_prior_hit_rate"] == out.loc["e", "pub_prior_hit_rate"] == (1 + 1) / (3 + 10)


def test_tbd_user_scores_become_missing(df):
    assert df["UserScore"].dropna().between(0, 10).all()
    assert df["Critic"].dropna().between(0, 100).all()
