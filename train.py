"""
Generate the dataset, train both NLP models, evaluate them and save artefacts.

    python train.py

Outputs
  data/      qualification_packs.json, candidate_profiles.csv, assessment_responses.csv
  models/    profile_mapper.joblib, answer_scorer.joblib
  reports/   metrics.json, confusion_matrix.png, scorer_scatter.png, feature_importance.png
"""

import json
import time
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             cohen_kappa_score, f1_score, mean_absolute_error)
from sklearn.model_selection import GroupKFold, StratifiedKFold, cross_val_predict, train_test_split

from rpl.answer_scorer import FEATURE_NAMES, AnswerScorer
from rpl.dataset import make_profiles, make_responses
from rpl.knowledge_base import QUALIFICATION_PACKS, all_questions, export_json
from rpl.profile_mapper import ZeroShotMapper, build_classifier
from rpl.preprocess import extract_years

ROOT = Path(__file__).resolve().parent
DATA, MODELS, REPORTS = ROOT / "data", ROOT / "models", ROOT / "reports"
for d in (DATA, MODELS, REPORTS):
    d.mkdir(exist_ok=True)


def section(t):
    print(f"\n{'=' * 70}\n{t}\n{'=' * 70}")


def main():
    t0 = time.time()
    metrics = {}

    # ------------------------------------------------------------- dataset
    section("1. Dataset")
    export_json(DATA / "qualification_packs.json")
    profiles = make_profiles()
    responses = make_responses()
    profiles.to_csv(DATA / "candidate_profiles.csv", index=False)
    responses.to_csv(DATA / "assessment_responses.csv", index=False)
    questions = all_questions()
    print(f"QPs: {len(QUALIFICATION_PACKS)}  NOS: {sum(len(q['nos']) for q in QUALIFICATION_PACKS)}  "
          f"questions: {len(questions)}")
    print(f"candidate profiles: {len(profiles)}  graded responses: {len(responses)}")
    print("sample profile:", profiles.text.iloc[0][:200])
    metrics["dataset"] = {"qualification_packs": len(QUALIFICATION_PACKS), "questions": len(questions),
                          "profiles": len(profiles), "responses": len(responses)}

    # --------------------------------------------------------- QP mapping
    section("2. Candidate profile -> Qualification Pack mapping")
    X, y = profiles.text.tolist(), np.asarray(profiles.qp_id, dtype=object)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)

    zs = ZeroShotMapper(QUALIFICATION_PACKS)
    zs_pred = zs.predict(Xte)
    zs_acc, zs_f1 = accuracy_score(yte, zs_pred), f1_score(yte, zs_pred, average="macro")
    print(f"zero-shot cosine baseline  acc={zs_acc:.3f}  macro-F1={zs_f1:.3f}")

    clf = build_classifier()
    cv_pred = cross_val_predict(clf, Xtr, ytr, cv=StratifiedKFold(5, shuffle=True, random_state=0))
    cv_acc = accuracy_score(ytr, cv_pred)
    clf.fit(Xtr, ytr)
    pred = clf.predict(Xte)
    acc, f1 = accuracy_score(yte, pred), f1_score(yte, pred, average="macro")
    print(f"TF-IDF + LogReg            5-fold CV acc={cv_acc:.3f}  test acc={acc:.3f}  macro-F1={f1:.3f}")
    print(classification_report(yte, pred, digits=3))

    yrs_true = profiles.years.values
    yrs_pred = np.array([extract_years(t) for t in profiles.text])
    yrs_mae = mean_absolute_error(yrs_true, yrs_pred)
    print(f"experience extraction MAE = {yrs_mae:.2f} years")

    metrics["profile_mapping"] = {
        "zero_shot_baseline": {"accuracy": zs_acc, "macro_f1": zs_f1},
        "tfidf_logreg": {"cv5_accuracy": cv_acc, "test_accuracy": acc, "test_macro_f1": f1},
        "years_extraction_mae": yrs_mae,
    }
    fig, ax = plt.subplots(figsize=(7, 6))
    ConfusionMatrixDisplay.from_predictions(yte, pred, ax=ax, cmap="Blues", colorbar=False,
                                            xticks_rotation=45)
    ax.set_title("QP mapping - test confusion matrix")
    fig.tight_layout()
    fig.savefig(REPORTS / "confusion_matrix.png", dpi=130)
    plt.close(fig)

    final_clf = build_classifier().fit(X, y)
    joblib.dump(final_clf, MODELS / "profile_mapper.joblib")

    # hand-written, out-of-distribution narratives (not produced by the generator)
    ch = pd.read_csv(DATA / "handwritten_challenge.csv")
    ch_y = np.asarray(ch.qp_id, dtype=object)
    ch_pred = final_clf.predict(ch.text.tolist())
    ch_zs = zs.predict(ch.text.tolist())
    ch_acc, ch_zs_acc = accuracy_score(ch_y, ch_pred), accuracy_score(ch_y, ch_zs)
    print(f"hand-written challenge set (n={len(ch)}): LogReg acc={ch_acc:.3f}  zero-shot acc={ch_zs_acc:.3f}")
    for t, yt, yp in zip(ch.text, ch_y, ch_pred):
        if yt != yp:
            print(f"   miss: true={yt} pred={yp} :: {t[:80]}")
    metrics["profile_mapping"]["handwritten_challenge"] = {
        "n": len(ch), "tfidf_logreg_accuracy": ch_acc, "zero_shot_accuracy": ch_zs_acc}

    # ------------------------------------------------------ answer scoring
    section("3. Automatic answer scoring (GroupKFold by question = unseen questions)")
    qids = np.asarray(responses.question_id, dtype=object)
    ans = np.asarray(responses.answer.fillna(""), dtype=object)
    sc = responses.score.values.astype(float)
    oof = np.zeros(len(sc))
    oof_base = np.zeros(len(sc))
    for k, (tr, te) in enumerate(GroupKFold(n_splits=5).split(ans, sc, groups=qids)):
        m = AnswerScorer(questions).fit(qids[tr], ans[tr], sc[tr])
        Xte_f = m.featurizer.transform(qids[te], ans[te])
        oof[te] = np.clip(m.model.predict(Xte_f), 0, 10)
        Xtr_f = m.featurizer.transform(qids[tr], ans[tr])
        base = LinearRegression().fit(Xtr_f[:, [0]], sc[tr])  # cosine-similarity-only baseline
        oof_base[te] = np.clip(base.predict(Xte_f[:, [0]]), 0, 10)
        print(f"  fold {k + 1} done")

    def evaluate(p, name):
        mae = mean_absolute_error(sc, p)
        r = pearsonr(sc, p)[0]
        qwk = cohen_kappa_score(sc.astype(int), np.rint(p).astype(int), weights="quadratic")
        dec = accuracy_score(sc >= 6, p >= 6)
        print(f"{name:28s} MAE={mae:.2f}  Pearson={r:.3f}  QWK={qwk:.3f}  pass/fail acc={dec:.3f}")
        return {"mae": mae, "pearson": r, "qwk": qwk, "pass_fail_accuracy": dec}

    metrics["answer_scoring"] = {
        "cosine_baseline": evaluate(oof_base, "cosine-only baseline"),
        "gradient_boosting": evaluate(oof, "feature-based GBR (ours)"),
    }

    fig, ax = plt.subplots(figsize=(6, 5))
    jitter = np.random.default_rng(0).normal(0, 0.12, len(sc))
    ax.scatter(sc + jitter, oof, s=6, alpha=0.35)
    ax.plot([0, 10], [0, 10], "k--", lw=1)
    ax.set_xlabel("assessor score")
    ax.set_ylabel("predicted score (unseen questions)")
    ax.set_title("Answer scoring - out-of-fold predictions")
    fig.tight_layout()
    fig.savefig(REPORTS / "scorer_scatter.png", dpi=130)
    plt.close(fig)

    final_scorer = AnswerScorer(questions).fit(qids, ans, sc)
    joblib.dump(final_scorer, MODELS / "answer_scorer.joblib")
    imp = final_scorer.model.feature_importances_
    order = np.argsort(imp)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.barh(np.array(FEATURE_NAMES)[order], imp[order])
    ax.set_title("Answer scorer - feature importance")
    fig.tight_layout()
    fig.savefig(REPORTS / "feature_importance.png", dpi=130)
    plt.close(fig)
    metrics["answer_scoring"]["feature_importance"] = dict(zip(FEATURE_NAMES, map(float, imp)))

    (REPORTS / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))
    section(f"Done in {time.time() - t0:.0f}s - models in {MODELS}, reports in {REPORTS}")


if __name__ == "__main__":
    main()
