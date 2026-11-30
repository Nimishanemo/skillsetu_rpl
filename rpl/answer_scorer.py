"""
Automatic short-answer scoring against a rubric.

For each (question, answer) pair we compute question-agnostic features, so
the model generalises to new questions as long as they come with a reference
answer and rubric key points:

  Semantic similarity to the reference answer
    - word TF-IDF cosine (stemmed unigrams + bigrams)
    - character n-gram TF-IDF cosine (robust to typos / Hinglish spelling)
    - LSA cosine (TruncatedSVD on word TF-IDF; captures co-occurrence semantics)
  Rubric key-point coverage
    - keyword / synonym hits per key point (fuzzy matched)
    - best sentence-level similarity per key point
    - weighted coverage, fraction of points covered, weakest point
  Relevance
    - margin between similarity to own reference and best other-trade reference
      (detects copy-pasted answers from a different job role)
  (No length features: RPL candidates - often low-literacy or writing in
   Hinglish - give terse answers, so the score must depend on content only.)

A Gradient Boosting regressor maps features -> 0..10 score. Per-key-point
results are returned as explainable feedback for the candidate and assessor.
"""

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .matching import keyword_hits
from .preprocess import analyzer, normalize, sentences, tokens

FEATURE_NAMES = [
    "cos_word", "cos_char", "cos_lsa",
    "kp_keyword_cov", "kp_sim_cov", "kp_point_cov", "kp_frac_covered", "kp_min_point",
    "offtopic_margin_char", "offtopic_margin_word",
]

COVERED_THRESHOLD = 0.6


class AnswerFeaturizer:
    def __init__(self, questions):
        self.questions = questions  # id -> question dict (with qp_id)

    def fit(self, extra_texts=()):
        corpus = []
        for qu in self.questions.values():
            corpus.append(qu["reference"])
            corpus += [p["text"] for p in qu["key_points"]]
        corpus += list(extra_texts)
        self.word = TfidfVectorizer(analyzer=analyzer, sublinear_tf=True).fit(corpus)
        self.char = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True,
                                    preprocessor=normalize).fit(corpus)
        n_comp = min(120, self.word.transform(corpus).shape[1] - 1)
        self.lsa = TruncatedSVD(n_components=n_comp, random_state=0).fit(self.word.transform(corpus))

        self.qids = list(self.questions)
        refs = [self.questions[q]["reference"] for q in self.qids]
        self.ref_word = self.word.transform(refs)
        self.ref_char = self.char.transform(refs)
        self.ref_lsa = self.lsa.transform(self.ref_word)
        self.qindex = {q: i for i, q in enumerate(self.qids)}
        self.ref_len = {q: max(1, len(tokens(self.questions[q]["reference"]))) for q in self.qids}
        self.kp_char = {q: self.char.transform([p["text"] for p in self.questions[q]["key_points"]])
                        for q in self.qids}
        return self

    def key_points(self, qid, answer):
        """Per-key-point coverage details (also used for feedback)."""
        qu = self.questions[qid]
        sents = sentences(answer) or [answer or ""]
        S = cosine_similarity(self.char.transform(sents), self.kp_char[qid])  # sentences x points
        # a sentence only supports the key point it is most similar to (no double counting)
        S = np.where(S == S.max(axis=1, keepdims=True), S, 0.0)
        sims = S.max(axis=0)
        out = []
        for p, sim in zip(qu["key_points"], sims):
            hits = keyword_hits(p["keywords"], answer)
            kw = min(1.0, 0.5 * len(hits))  # two concept keywords = full keyword credit
            sim_score = float(np.clip((sim - 0.15) / 0.25, 0.0, 1.0))
            point = max(sim_score, min(1.0, kw + 0.4 * sim_score))
            out.append({"text": p["text"], "weight": p["weight"], "keywords_hit": hits,
                        "keyword_score": kw, "similarity": float(sim), "point_score": float(point),
                        "covered": point >= COVERED_THRESHOLD})
        return out

    def transform_one(self, qid, answer):
        answer = answer or ""
        i = self.qindex[qid]
        qp = self.questions[qid]["qp_id"]
        a_word = self.word.transform([answer])
        a_char = self.char.transform([answer])
        cw_all = cosine_similarity(a_word, self.ref_word)[0]
        cc_all = cosine_similarity(a_char, self.ref_char)[0]
        a_lsa = self.lsa.transform(a_word)
        cl = float(cosine_similarity(a_lsa, self.ref_lsa[i:i + 1])[0, 0]) if a_word.nnz else 0.0

        other = [j for j, q in enumerate(self.qids) if self.questions[q]["qp_id"] != qp]
        m_char = cc_all[i] - cc_all[other].max()
        m_word = cw_all[i] - cw_all[other].max()

        kps = self.key_points(qid, answer)
        w = np.array([k["weight"] for k in kps], dtype=float)
        kw = np.array([k["keyword_score"] for k in kps])
        sm = np.array([k["similarity"] for k in kps])
        pt = np.array([k["point_score"] for k in kps])
        return [
            cw_all[i], cc_all[i], cl,
            float(w @ kw / w.sum()), float(w @ sm / w.sum()), float(w @ pt / w.sum()),
            float((pt >= COVERED_THRESHOLD).mean()), float(pt.min()),
            m_char, m_word,
        ]

    def transform(self, qids, answers):
        return np.array([self.transform_one(q, a) for q, a in zip(qids, answers)], dtype=float)


class AnswerScorer:
    def __init__(self, questions):
        self.questions = questions
        self.featurizer = AnswerFeaturizer(questions)
        self.model = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05,
                                               subsample=0.9, random_state=0)

    def fit(self, qids, answers, scores):
        self.featurizer.fit(extra_texts=answers)
        X = self.featurizer.transform(qids, answers)
        self.model.fit(X, scores)
        return self

    def predict(self, qids, answers):
        X = self.featurizer.transform(qids, answers)
        return np.clip(self.model.predict(X), 0, 10)

    def score(self, qid, answer):
        """Score one answer and return explainable feedback."""
        pred = float(self.predict([qid], [answer])[0])
        kps = self.featurizer.key_points(qid, answer or "")
        return {"question_id": qid, "score": round(pred, 1), "key_points": kps,
                "missing": [k["text"] for k in kps if not k["covered"]]}
