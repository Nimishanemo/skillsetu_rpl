"""
End-to-end RPL assessment engine.

    narrative ──► QP mapping + skill extraction + experience years   (prior evidence)
              ──► question selection (weakest-evidence NOS first)
    answers   ──► rubric-based automatic scoring + feedback          (assessment evidence)
              ──► NOS-wise competency, RPL decision, NSQF level, bridge-training plan

Decision rules (configurable):
  NOS score     = 0.8 * mean answer score (0-10) + 0.2 * 10 * prior-evidence coverage
  NOS competent = NOS score >= PASS_MARK (6.0)
  All NOS competent                -> "Competent - recommend RPL certification"
  >= half NOS competent            -> "Partially competent - bridge training on gaps"
  otherwise                        -> "Not yet competent - recommend full training"
"""

from datetime import date
from pathlib import Path

import joblib
import numpy as np

from .knowledge_base import QUALIFICATION_PACKS, all_questions, qp_by_id
from .matching import extract_skills
from .preprocess import extract_years

PASS_MARK = 6.0
W_ASSESS, W_PRIOR = 0.8, 0.2
MODEL_DIR = Path(__file__).resolve().parent.parent / "models"


class RPLAssessor:
    def __init__(self, model_dir=MODEL_DIR):
        self.qps = qp_by_id()
        self.questions = all_questions()
        self.mapper = joblib.load(Path(model_dir) / "profile_mapper.joblib")
        self.scorer = joblib.load(Path(model_dir) / "answer_scorer.joblib")

    # ---------------------------------------------------------------- profile
    def analyze_profile(self, text, top_k=3):
        proba = self.mapper.predict_proba([text])[0]
        classes = list(self.mapper.classes_)
        order = np.argsort(proba)[::-1][:top_k]
        top = [{"qp_id": classes[i], "title": self.qps[classes[i]]["title"],
                "probability": float(proba[i])} for i in order]
        best = top[0]["qp_id"]
        skills_all = extract_skills(text, QUALIFICATION_PACKS)
        skills = skills_all.get(best, [])
        qp = self.qps[best]
        evidence = []
        for idx, nos in enumerate(qp["nos"]):
            nos_skills = [s for s in qp["skills"] if s["nos"] == idx]
            found = {s["skill"] for s in skills if s["nos"] == idx}
            cov = len(found) / max(1, len(nos_skills))
            evidence.append({"nos_id": nos["id"], "title": nos["title"],
                             "skills_found": sorted(found), "coverage": round(min(1.0, cov * 1.5), 2)})
        return {
            "qp_id": best, "title": qp["title"], "nsqf_level": qp["nsqf_level"],
            "confidence": top[0]["probability"], "top_matches": top,
            "years_experience": extract_years(text),
            "skills": skills,
            "other_trade_skills": {k: v for k, v in skills_all.items() if k != best},
            "nos_evidence": evidence,
        }

    # -------------------------------------------------------------- questions
    def select_questions(self, qp_id, nos_evidence=None, per_nos=2):
        qp = self.qps[qp_id]
        cov = {e["nos_id"]: e["coverage"] for e in (nos_evidence or [])}
        nos_sorted = sorted(qp["nos"], key=lambda n: cov.get(n["id"], 0.0))
        out = []
        for nos in nos_sorted:
            for qu in nos["questions"][:per_nos]:
                out.append({"question_id": qu["id"], "nos_id": nos["id"], "nos_title": nos["title"],
                            "text": qu["text"]})
        return out

    def score_answer(self, qid, answer):
        return self.scorer.score(qid, answer)

    # ----------------------------------------------------------------- report
    def build_report(self, profile, answers, candidate_name="Candidate"):
        qp = self.qps[profile["qp_id"]]
        ev = {e["nos_id"]: e for e in profile["nos_evidence"]}
        results = {qid: self.score_answer(qid, a) for qid, a in answers.items()}
        nos_rows = []
        for nos in qp["nos"]:
            res = [results[q["id"]] for q in nos["questions"] if q["id"] in results]
            if not res:
                continue
            assess = float(np.mean([r["score"] for r in res]))
            prior = ev.get(nos["id"], {}).get("coverage", 0.0)
            final = W_ASSESS * assess + W_PRIOR * 10 * prior
            gaps = [m for r in res for m in r["missing"]]
            nos_rows.append({
                "nos_id": nos["id"], "title": nos["title"], "assessment_score": round(assess, 1),
                "prior_evidence": prior, "final_score": round(final, 1),
                "competent": final >= PASS_MARK, "gaps": gaps,
                "bridge_module": None if final >= PASS_MARK else nos["bridge_module"],
            })
        n_ok = sum(r["competent"] for r in nos_rows)
        n = len(nos_rows)
        overall = round(float(np.mean([r["final_score"] for r in nos_rows])), 1) if n else 0.0
        if n and n_ok == n:
            decision, level = "Competent - recommend RPL certification", qp["nsqf_level"]
        elif n and n_ok >= n / 2:
            decision, level = "Partially competent - bridge training on gaps", None
        else:
            decision, level = "Not yet competent - recommend full training", None
        return {
            "candidate": candidate_name, "date": date.today().isoformat(),
            "qp_id": qp["qp_id"], "qp_title": qp["title"], "sector": qp["sector"],
            "target_nsqf_level": qp["nsqf_level"], "certified_nsqf_level": level,
            "years_experience": profile["years_experience"],
            "mapping_confidence": round(profile["confidence"], 3),
            "overall_score": overall, "nos_competent": f"{n_ok}/{n}", "decision": decision,
            "nos_results": nos_rows, "answers": results,
            "bridge_plan": [r["bridge_module"] for r in nos_rows if r["bridge_module"]],
        }


def report_markdown(rep, questions=None):
    questions = questions or all_questions()
    L = [f"# RPL Skill Assessment Report",
         f"**Candidate:** {rep['candidate']}  |  **Date:** {rep['date']}",
         f"**Job role (QP):** {rep['qp_title']} ({rep['qp_id']}), {rep['sector']}, NSQF level {rep['target_nsqf_level']}",
         f"**Experience stated:** {rep['years_experience']} years  |  **Mapping confidence:** {rep['mapping_confidence']:.0%}",
         "", f"## Decision: {rep['decision']}",
         f"Overall score **{rep['overall_score']}/10**, competent in **{rep['nos_competent']}** NOS units.", "",
         "## NOS-wise results", "| NOS | Unit | Assessment | Prior evidence | Final | Result |",
         "|---|---|---|---|---|---|"]
    for r in rep["nos_results"]:
        L.append(f"| {r['nos_id']} | {r['title']} | {r['assessment_score']} | {r['prior_evidence']:.0%} | "
                 f"{r['final_score']} | {'Competent' if r['competent'] else 'Not yet'} |")
    L += ["", "## Answer feedback"]
    for qid, r in rep["answers"].items():
        L.append(f"**{qid}: {questions[qid]['text']}**  - score {r['score']}/10")
        for k in r["key_points"]:
            L.append(f"- {'[x]' if k['covered'] else '[ ]'} {k['text']}")
    if rep["bridge_plan"]:
        L += ["", "## Recommended bridge training"] + [f"- {b}" for b in rep["bridge_plan"]]
    return "\n".join(L)
