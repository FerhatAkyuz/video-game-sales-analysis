"""Hit tahmini: bir oyun çıkmadan (ya da çıkış günü) 1 milyon kopyayı geçeceği öngörülebilir mi?

Tasarım kararları:
  * Yalnızca çıkış anında bilinen özellikler: tür, platform (üretici, nesil, taşınabilir,
    platformun yaşı), yayıncının GEÇMİŞ başarısı (önceki yıllar), birinci taraf olması, ESRB,
    eleştirmen puanı (çıkış haftasında yayımlanır). Bölgesel satışlar elbette kullanılmaz.
  * Zamana göre bölme: 2000–2010 eğitim, 2011–2015 test. Rastgele bölme geleceği eğitim
    verisine sızdırırdı; gerçek kullanımda model hep geçmişten geleceğe tahmin yapar.
  * Sınıf dengesizliği (~%12 hit) nedeniyle ROC-AUC'nin yanında PR-AUC (ortalama kesinlik)
    raporlanır; tahmin olasılıklarının güvenilirliği Brier skoru ve kalibrasyon eğrisiyle ölçülür.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, precision_recall_curve, roc_auc_score, roc_curve
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import HIT_THRESHOLD, RANDOM_STATE

CATEGORICAL = ["Genre", "Maker", "ESRB"]
NUMERIC = ["Generation", "Handheld", "platform_age", "pub_log_games", "pub_prior_hit_rate",
           "pub_prior_avg_sales", "FirstParty", "Critic", "has_critic"]
FEATURE_LABELS = {
    "Genre": "Tür", "Maker": "Platform üreticisi", "ESRB": "ESRB sınıfı", "Generation": "Konsol nesli",
    "Handheld": "Taşınabilir konsol", "platform_age": "Platformun yaşı", "pub_log_games": "Yayıncı deneyimi (oyun sayısı)",
    "pub_prior_hit_rate": "Yayıncının geçmiş hit oranı", "pub_prior_avg_sales": "Yayıncının geçmiş ort. satışı",
    "FirstParty": "Birinci taraf", "Critic": "Eleştirmen puanı", "has_critic": "Eleştirmen puanı var mı",
}
TRAIN_YEARS = (2000, 2010)
TEST_YEARS = (2011, 2015)


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    d = df.dropna(subset=["Year", "pub_prior_hit_rate"]).copy()
    d = d[d["Year"].between(TRAIN_YEARS[0], TEST_YEARS[1])]
    launch = d.groupby("Platform")["Year"].transform(lambda s: s.quantile(0.01))
    d["platform_age"] = (d["Year"] - launch).clip(lower=0).astype(float)
    d["pub_log_games"] = np.log1p(d["pub_prior_games"].astype(float))
    d["has_critic"] = d["Critic"].notna().astype(int)
    d["Critic"] = d["Critic"].astype(float)
    d["Generation"] = d["Generation"].astype(float)
    d["Handheld"] = d["Handheld"].astype(int)
    d["FirstParty"] = d["FirstParty"].astype(int)
    d["ESRB"] = d["ESRB"].fillna("Yok").astype(str)
    d["Maker"] = d["Maker"].astype(str)
    d["Genre"] = d["Genre"].astype(str)
    d["hit"] = (d["Global"] >= HIT_THRESHOLD).astype(int)
    return d


def split(d: pd.DataFrame):
    tr = d[d["Year"].between(*TRAIN_YEARS)]
    te = d[d["Year"].between(*TEST_YEARS)]
    return tr, te


def logistic() -> Pipeline:
    num = Pipeline([("scale", StandardScaler())])
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), CATEGORICAL),
        # Eksik eleştirmen puanı: medyanla doldurulur, has_critic bayrağı eksikliğin kendisini taşır
        ("num", num, NUMERIC),
    ])
    return Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=2000, C=1.0, class_weight=None))])


def boosting() -> Pipeline:
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False), CATEGORICAL),
        ("num", "passthrough", NUMERIC),
    ])
    clf = HistGradientBoostingClassifier(learning_rate=0.05, max_iter=400, max_leaf_nodes=15, min_samples_leaf=40,
                                         l2_regularization=1.0, early_stopping=True, validation_fraction=0.15,
                                         random_state=RANDOM_STATE)
    return Pipeline([("pre", pre), ("clf", clf)])


def _fill(X: pd.DataFrame, critic_fill: float) -> pd.DataFrame:
    X = X.copy()
    X["Critic"] = X["Critic"].fillna(critic_fill)
    return X


@dataclass
class ModelReport:
    name: str
    roc_auc: float
    pr_auc: float
    brier: float
    precision_at_10: float
    lift_at_10: float
    roc: tuple = field(repr=False, default=())
    pr: tuple = field(repr=False, default=())
    calibration: tuple = field(repr=False, default=())

    def metrics(self) -> dict:
        return {k: round(getattr(self, k), 4) for k in ("roc_auc", "pr_auc", "brier", "precision_at_10", "lift_at_10")}


def evaluate(name: str, y: np.ndarray, p: np.ndarray) -> ModelReport:
    k = max(1, int(len(y) * 0.10))
    top = np.argsort(-p)[:k]
    prec10 = float(y[top].mean())
    fpr, tpr, _ = roc_curve(y, p)
    pr, rc, _ = precision_recall_curve(y, p)
    frac, mean_pred = calibration_curve(y, p, n_bins=10, strategy="quantile")
    return ModelReport(name, float(roc_auc_score(y, p)), float(average_precision_score(y, p)),
                       float(brier_score_loss(y, p)), prec10, prec10 / y.mean(),
                       (fpr, tpr), (rc, pr), (mean_pred, frac))


def run(df: pd.DataFrame) -> dict:
    d = prepare(df)
    tr, te = split(d)
    critic_fill = float(tr["Critic"].median())
    Xtr, Xte = _fill(tr[CATEGORICAL + NUMERIC], critic_fill), _fill(te[CATEGORICAL + NUMERIC], critic_fill)
    ytr, yte = tr["hit"].to_numpy(), te["hit"].to_numpy()

    reports = [evaluate("Referans: yayıncının geçmiş hit oranı", yte, te["pub_prior_hit_rate"].to_numpy())]
    models = {"Lojistik regresyon": logistic(), "Gradyan artırma (HistGB)": boosting()}
    fitted = {}
    for name, m in models.items():
        m.fit(Xtr, ytr)
        fitted[name] = m
        reports.append(evaluate(name, yte, m.predict_proba(Xte)[:, 1]))

    best_name = max(reports[1:], key=lambda r: r.pr_auc).name
    best = fitted[best_name]
    imp = permutation_importance(best, Xte, yte, scoring="average_precision", n_repeats=10,
                                 random_state=RANDOM_STATE, n_jobs=1)
    importance = (pd.DataFrame({"feature": Xte.columns, "mean": imp.importances_mean, "std": imp.importances_std})
                  .assign(label=lambda x: x["feature"].map(FEATURE_LABELS))
                  .sort_values("mean", ascending=False))

    # Puanı olmayan oyunlar için ayrı performans: model eleştirmen puanına ne kadar dayanıyor?
    p_best = best.predict_proba(Xte)[:, 1]
    mask = te["has_critic"].to_numpy() == 1
    subgroup = {
        "with_critic": evaluate("puanlı", yte[mask], p_best[mask]).metrics(),
        "without_critic": evaluate("puansız", yte[~mask], p_best[~mask]).metrics(),
    }
    test_preds = te[["Name", "Platform", "Year", "Publisher", "Global", "hit"]].assign(p_hit=p_best)
    return {
        "train": {"years": TRAIN_YEARS, "n": int(len(tr)), "hit_rate": round(float(ytr.mean()), 4)},
        "test": {"years": TEST_YEARS, "n": int(len(te)), "hit_rate": round(float(yte.mean()), 4)},
        "reports": reports, "best": best_name, "importance": importance, "subgroup": subgroup,
        "test_predictions": test_preds,
    }
