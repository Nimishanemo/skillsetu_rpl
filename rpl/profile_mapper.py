"""
Maps a candidate's free-text work-experience narrative to the most relevant
Qualification Pack (job role).

Two models:
  * Zero-shot baseline: cosine similarity between the narrative and a QP
    profile document (description + skills + tools), no training data needed.
    Useful for new QPs that have no labelled narratives yet.
  * Supervised model: word (stemmed uni+bigram) + character n-gram TF-IDF
    features -> multinomial Logistic Regression. Character n-grams make it
    robust to typos and Hinglish spelling variation.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import FeatureUnion, Pipeline

from .preprocess import analyzer, normalize


def qp_profile_doc(qp):
    words = [qp["title"], qp["description"], qp["sector"]]
    for sk in qp["skills"]:
        words += sk["aliases"]
    words += qp.get("tools", [])
    for nos in qp["nos"]:
        words.append(nos["title"])
    return " ".join(words)


def build_features():
    return FeatureUnion([
        ("word", TfidfVectorizer(analyzer=analyzer, sublinear_tf=True, min_df=2)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True,
                                 min_df=2, preprocessor=normalize, max_features=40000)),
    ])


def build_classifier():
    return Pipeline([
        ("features", build_features()),
        ("clf", LogisticRegression(C=8.0, max_iter=3000)),
    ])


class ZeroShotMapper:
    """Cosine similarity to QP profile documents (no labelled data)."""

    def __init__(self, qps):
        self.qp_ids = [qp["qp_id"] for qp in qps]
        docs = [qp_profile_doc(qp) for qp in qps]
        self.vec = TfidfVectorizer(analyzer=analyzer, sublinear_tf=True)
        self.doc_mat = self.vec.fit_transform(docs)

    def scores(self, texts):
        return cosine_similarity(self.vec.transform(texts), self.doc_mat)

    def predict(self, texts):
        return [self.qp_ids[i] for i in np.argmax(self.scores(texts), axis=1)]
