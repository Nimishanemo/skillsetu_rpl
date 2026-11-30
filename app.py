"""
SkillSetu RPL - AI-Assisted Skill Assessment Tool for Recognition of Prior Learning.

    streamlit run app.py
"""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from rpl.assessor import PASS_MARK, RPLAssessor, report_markdown
from rpl.knowledge_base import all_questions, qp_by_id
from rpl.samples import SAMPLE_CANDIDATES

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="SkillSetu RPL", page_icon="🛠️", layout="wide")


@st.cache_resource
def load_assessor():
    return RPLAssessor()


A = load_assessor()
QUESTIONS = all_questions()
QPS = qp_by_id()
ss = st.session_state
ss.setdefault("profile", None)
ss.setdefault("answers", {})
ss.setdefault("report", None)
ss.setdefault("sample", None)

st.title("SkillSetu RPL")
st.caption("AI-assisted skill assessment for Recognition of Prior Learning (SIH problem statement). "
           "Describe your work experience, answer job-role questions, get an NOS-wise competency report.")

tab_profile, tab_assess, tab_report, tab_models, tab_about = st.tabs(
    ["1 · Experience profile", "2 · Assessment", "3 · Report", "Model performance", "About"])

# ------------------------------------------------------------------ profile
with tab_profile:
    left, right = st.columns([3, 2])
    with left:
        sample = st.selectbox("Load a demo candidate (optional)", ["—"] + list(SAMPLE_CANDIDATES))
        default = SAMPLE_CANDIDATES[sample]["profile"] if sample != "—" else ""
        name = st.text_input("Candidate name", value=sample.split(" - ")[0] if sample != "—" else "")
        text = st.text_area(
            "Describe your work experience in your own words (English / Hinglish / हिंदी)",
            value=default, height=180,
            placeholder="e.g. 6 saal se bijli ka kaam karta hu. House wiring, MCB lagana, fan repair ...")
        if st.button("Analyse experience", type="primary", disabled=not text.strip()):
            ss.profile = A.analyze_profile(text)
            ss.profile["name"] = name or "Candidate"
            ss.sample = sample if sample != "—" else None
            ss.answers, ss.report = {}, None
    with right:
        p = ss.profile
        if p:
            st.subheader(p["title"])
            st.write(f"`{p['qp_id']}` · NSQF level {p['nsqf_level']} · {QPS[p['qp_id']]['sector']}")
            c1, c2 = st.columns(2)
            c1.metric("Mapping confidence", f"{p['confidence']:.0%}")
            c2.metric("Experience detected", f"{p['years_experience']} yrs")
            st.markdown("**Other possible job roles**")
            st.dataframe(pd.DataFrame(p["top_matches"]).assign(
                probability=lambda d: (d.probability * 100).round(1).astype(str) + "%"),
                hide_index=True, use_container_width=True)
            st.markdown("**Skills recognised from your description**")
            st.write(", ".join(s["skill"] for s in p["skills"]) or "_none recognised_")
            if p["other_trade_skills"]:
                st.caption("Also mentioned: " + "; ".join(
                    f"{QPS[k]['title']}: {', '.join(s['skill'] for s in v)}" for k, v in p["other_trade_skills"].items()))
            st.markdown("**Prior-evidence coverage per NOS unit**")
            for e in p["nos_evidence"]:
                st.progress(e["coverage"], text=f"{e['nos_id']} · {e['title']} — {e['coverage']:.0%}")
            override = st.selectbox("Assess for a different job role?", list(QPS),
                                    index=list(QPS).index(p["qp_id"]),
                                    format_func=lambda k: f"{QPS[k]['title']} ({k})")
            if override != p["qp_id"]:
                newp = A.analyze_profile(text)
                newp.update(qp_id=override, title=QPS[override]["title"],
                            nsqf_level=QPS[override]["nsqf_level"], name=p["name"])
                newp["nos_evidence"] = [{"nos_id": n["id"], "title": n["title"], "skills_found": [],
                                         "coverage": 0.0} for n in QPS[override]["nos"]]
                ss.profile, ss.answers, ss.report = newp, {}, None
                st.rerun()
            st.success("Go to **2 · Assessment** to answer the questions.")
        else:
            st.info("Enter an experience description and click **Analyse experience**.")

# --------------------------------------------------------------- assessment
with tab_assess:
    p = ss.profile
    if not p:
        st.info("Complete step 1 first.")
    else:
        qs = A.select_questions(p["qp_id"], p["nos_evidence"])
        st.write(f"**{len(qs)} questions** for *{p['title']}*, ordered weakest prior evidence first. "
                 "Answer in your own words; Hinglish is fine.")
        demo = SAMPLE_CANDIDATES.get(ss.sample, {}).get("answers", {}) if ss.sample else {}
        if demo and st.button("Fill demo answers"):
            for q in qs:
                ss[f"ans_{q['question_id']}"] = demo.get(q["question_id"], "")
            st.rerun()
        current = None
        for q in qs:
            if q["nos_title"] != current:
                current = q["nos_title"]
                st.markdown(f"#### {q['nos_id']} · {current}")
            st.text_area(f"{q['question_id']}: {q['text']}", key=f"ans_{q['question_id']}", height=90)
        if st.button("Submit and score", type="primary"):
            answers = {q["question_id"]: ss.get(f"ans_{q['question_id']}", "") for q in qs}
            with st.spinner("Scoring answers..."):
                ss.report = A.build_report(p, answers, candidate_name=p.get("name", "Candidate"))
            st.success("Scored. Open **3 · Report**.")

# ------------------------------------------------------------------- report
with tab_report:
    rep = ss.report
    if not rep:
        st.info("Submit the assessment in step 2 to see the report.")
    else:
        ok = rep["decision"].startswith("Competent")
        (st.success if ok else st.warning if rep["decision"].startswith("Partially") else st.error)(
            f"**{rep['decision']}**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Overall score", f"{rep['overall_score']}/10")
        c2.metric("NOS competent", rep["nos_competent"])
        c3.metric("Target NSQF level", rep["target_nsqf_level"])
        c4.metric("Certified level", rep["certified_nsqf_level"] or "—")

        df = pd.DataFrame(rep["nos_results"])
        st.markdown("#### NOS-wise competency")
        st.bar_chart(df.set_index("nos_id")[["assessment_score", "final_score"]], height=260,
                     stack=False)
        st.caption(f"Final = 0.8 × assessment + 0.2 × prior evidence. Pass mark {PASS_MARK}/10 per NOS.")
        st.dataframe(df[["nos_id", "title", "assessment_score", "prior_evidence", "final_score", "competent"]],
                     hide_index=True, use_container_width=True)

        st.markdown("#### Answer-level feedback")
        for qid, r in rep["answers"].items():
            with st.expander(f"{qid} · {r['score']}/10 · {QUESTIONS[qid]['text']}"):
                for k in r["key_points"]:
                    icon = "✅" if k["covered"] else "❌"
                    hits = f" — matched: {', '.join(k['keywords_hit'])}" if k["keywords_hit"] else ""
                    st.markdown(f"{icon} {k['text']}<span style='opacity:.6'>{hits}</span>",
                                unsafe_allow_html=True)
        if rep["bridge_plan"]:
            st.markdown("#### Recommended bridge training")
            for b in rep["bridge_plan"]:
                st.markdown(f"- {b}")
        md = report_markdown(rep, QUESTIONS)
        c1, c2 = st.columns(2)
        c1.download_button("Download report (Markdown)", md, file_name=f"rpl_report_{rep['qp_id']}.md")
        c2.download_button("Download report (JSON)", json.dumps(rep, indent=2, default=str),
                           file_name=f"rpl_report_{rep['qp_id']}.json")

# ------------------------------------------------------------------- models
with tab_models:
    mpath = ROOT / "reports" / "metrics.json"
    if not mpath.exists():
        st.info("Run `python train.py` to produce metrics.")
    else:
        m = json.loads(mpath.read_text())
        st.markdown("#### Job-role (QP) mapping from experience narratives")
        pm = m["profile_mapping"]
        st.table(pd.DataFrame({
            "Model": ["Zero-shot cosine (no training)", "TF-IDF word+char + Logistic Regression"],
            "Synthetic test accuracy": [pm["zero_shot_baseline"]["accuracy"], pm["tfidf_logreg"]["test_accuracy"]],
            "Hand-written challenge accuracy": [pm["handwritten_challenge"]["zero_shot_accuracy"],
                                                pm["handwritten_challenge"]["tfidf_logreg_accuracy"]],
        }).round(3))
        st.caption(f"Experience-years extraction MAE: {pm['years_extraction_mae']:.2f} years")
        st.markdown("#### Automatic answer scoring (evaluated on unseen questions, GroupKFold)")
        sc = m["answer_scoring"]
        st.table(pd.DataFrame([
            {"Model": "Cosine similarity only", **sc["cosine_baseline"]},
            {"Model": "Rubric features + Gradient Boosting", **sc["gradient_boosting"]},
        ]).round(3))
        c1, c2, c3 = st.columns(3)
        for col, img in zip((c1, c2, c3), ("confusion_matrix.png", "scorer_scatter.png", "feature_importance.png")):
            if (ROOT / "reports" / img).exists():
                col.image(str(ROOT / "reports" / img))

# -------------------------------------------------------------------- about
with tab_about:
    st.markdown((ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else "")
