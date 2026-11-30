# SkillSetu RPL: AI-Assisted Skill Assessment Tool for Recognition of Prior Learning

An NLP project for Smart India Hackathon problem statement 24, **AI-Assisted Skill Assessment Tool for Recognition of Prior Learning (RPL)**.

## Problem

Millions of Indian workers (electricians, plumbers, tailors, mechanics, welders and others) learnt their trade on the job and have no certificate. Under the RPL scheme (PMKVY / NCVET / NSQF), these workers can be assessed and certified against a job role's **Qualification Pack (QP)** and its **National Occupational Standards (NOS)**. Doing this manually is slow and hard to scale, and it depends on the individual assessor. Candidates also tend to describe their work informally, often in Hinglish or Hindi.

## What the tool does

```
 Candidate's own words ──► [1] Job-role (QP) mapping      ──► best-fit QP + top-3 alternatives
 (English/Hinglish/हिंदी)   [2] Skill & tool extraction    ──► recognised skills per NOS (prior evidence)
                           [3] Experience extraction      ──► years of experience
                                         │
                                         ▼
                           [4] Question selection         ──► NOS units with the weakest evidence come first
 Candidate's answers  ──► [5] Rubric-based answer scoring ──► 0–10 score + which key points were covered
                                         │
                                         ▼
                           [6] Competency report          ──► NOS-wise result, RPL decision, NSQF level,
                                                              skill gaps, bridge-training plan
```

| Step | NLP technique |
|---|---|
| Text normalisation | Devanagari/Hinglish lexicon mapping, stop-words (English + Hinglish), light stemmer, sentence splitting |
| QP mapping | TF-IDF (stemmed word 1–2-grams + char 3–5-grams) → Logistic Regression; zero-shot cosine baseline against QP profile documents |
| Skill extraction | Taxonomy dictionary matching with fuzzy token matching (typo tolerant) |
| Experience extraction | Regex over numerals, number words and Hindi units (saal, mahine, साल) |
| Answer scoring | Question-agnostic features (word/char TF-IDF cosine, LSA cosine, per-key-point keyword coverage and sentence similarity, off-topic margin) → Gradient Boosting regressor |
| Explainability | Per-key-point ✅/❌ feedback with matched keywords; gaps mapped to bridge-training modules |

## Dataset

There is **no public labelled dataset** of RPL candidate narratives or graded free-text answers, so this project generates one from a knowledge base:

* `data/qualification_packs.json`: 7 job roles × 3 NOS × 2 questions = **42 questions**. Each question has a reference answer and 3 weighted rubric key points with keyword/synonym lists. The structure follows NSQF QPs. QP codes are illustrative (`QP-ELE-01` etc.), not official NQR codes.
* `data/candidate_profiles.csv`: **1,540** experience narratives with labels for job role and years. They mix English and Hinglish, include typos, hide the role word in 35% of cases, and add skills from another trade in 30%.
* `data/assessment_responses.csv`: **2,016** answers with assessor-style 0–10 scores. Answers are built from *paraphrases* of the key points, not the reference wording. The set includes partial answers, vague answers, off-topic answers copied from other trades, filler and typos.
* `data/handwritten_challenge.csv`: **21 hand-written narratives** that the generator did not produce, used as an out-of-distribution check.

To use real data, replace `rpl/knowledge_base.py` with QP/NOS content from the National Qualification Register, then retrain on real assessor-graded answers. The pipeline does not need any other changes.

## Results (`python train.py`)

**Job-role mapping**

| Model | Synthetic test acc. | Hand-written challenge acc. |
|---|---|---|
| Zero-shot cosine (no training) | 0.997 | 0.952 |
| TF-IDF word+char + LogReg | 0.994 | 0.952 (20/21) |

Experience-years extraction MAE: 0.22 years.

**Answer scoring.** Evaluated with GroupKFold by question, so every test question is *unseen* during training.

| Model | MAE | Pearson | QWK | Pass/fail acc. |
|---|---|---|---|---|
| Cosine similarity only | 2.15 | 0.649 | 0.623 | 0.704 |
| **Rubric features + Gradient Boosting** | **0.90** | **0.930** | **0.925** | **0.878** |

Length features (token count, length ratio) were tried and removed on purpose. They raised QWK slightly (0.944) but penalised short answers that were correct, which would be unfair to low-literacy candidates and to people answering in Hinglish.

**Limitations.** The synthetic data makes job-role mapping easy, so the hand-written set is the more realistic number. Its one miss is a generic "IT support" profile. All scoring metrics are measured against simulated assessor scores. Before real use, the scorer must be validated against human assessors on real candidate answers.

## Decision rules

* NOS score = 0.8 × mean answer score + 0.2 × 10 × prior-evidence coverage
* A NOS is competent when its score is ≥ 6.0
* All NOS competent → **Competent: recommend RPL certification** at the QP's NSQF level
* At least half competent → **Partially competent: bridge training on gaps**
* Otherwise → **Not yet competent: recommend full training**

## Run it

```powershell
pip install -r requirements.txt
```
```powershell
python train.py
```
```powershell
python demo.py
```
```powershell
streamlit run app.py
```

**On a new computer:** install Python 3.10 or newer (tick "Add Python to PATH" on Windows), unzip the project, open a terminal in its folder, then run the commands above in order. Always run `python train.py` before the demo or app on a new machine. The saved models in `models/` are tied to the library versions they were trained with, and retraining takes about 2 minutes.

`train.py` generates the data, trains and evaluates both models, and writes `models/` and `reports/` (metrics.json and plots). `demo.py` runs three sample candidates end to end in the terminal. `app.py` is the web app with three steps (profile, assessment, report) plus a model-performance tab.

## Project layout

```
rpl/knowledge_base.py   QP → NOS → questions → rubric key points; skills & tools taxonomy
rpl/preprocess.py       normalisation, Hinglish/Devanagari lexicon, stemming, years extraction
rpl/matching.py         fuzzy phrase matching, skill extraction, keyword hits
rpl/dataset.py          synthetic dataset generator (seeded, reproducible)
rpl/profile_mapper.py   QP classifier + zero-shot baseline
rpl/answer_scorer.py    feature extraction + gradient boosting scorer + feedback
rpl/assessor.py         end-to-end engine, decision rules, Markdown report
rpl/samples.py          demo candidates
train.py · demo.py · app.py
```

## Possible extensions

* Multilingual sentence embeddings (for example IndicBERT or LaBSE) as extra scorer features
* Speech-to-text so candidates can answer aloud in their own language
* Practical-task evidence: photo or video upload of completed work
* Item-response-theory adaptive testing and a larger question bank per NOS
* Integration with Skill India Digital / DigiLocker for issuing certificates
