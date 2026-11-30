"""
Synthetic dataset generator for the RPL tool.

No public labelled dataset exists for RPL candidate narratives or graded
free-text answers, so we simulate one from the knowledge base:

1. candidate_profiles.csv  - free-text work-experience narratives (English,
   Hinglish, Devanagari fragments, typos) labelled with the true Qualification
   Pack and years of experience. Used to train/evaluate the QP mapper.

2. assessment_responses.csv - candidate answers to every assessment question,
   with an assessor-style score (0-10). Answers are built from paraphrases of
   rubric key points (not the reference wording), partial answers, off-topic
   answers from other trades, filler and typos. Used to train/evaluate the
   answer scorer.

Everything is seeded so the dataset is reproducible.
"""

import random

import numpy as np
import pandas as pd

from .knowledge_base import QUALIFICATION_PACKS, all_questions

NAMES = ["Ramesh", "Suresh", "Anita", "Rahul", "Sunita", "Mohammed", "Priya", "Arjun", "Kavita",
         "Imran", "Deepak", "Lakshmi", "Vijay", "Pooja", "Raju", "Fatima", "Gurpreet", "Sanjay",
         "Meena", "Abdul", "Ravi", "Geeta", "Manoj", "Asha"]
PLACES = ["Pune", "Nagpur", "Patna", "Lucknow", "Indore", "Surat", "Coimbatore", "Jaipur",
          "Bhopal", "Ranchi", "Nashik", "Ludhiana", "Kanpur", "Guwahati", "Vijayawada"]
EMPLOYERS = ["a local contractor", "a small workshop", "my uncle's shop", "a construction company",
             "a service centre", "a factory", "a private firm", "self employed", "a dealer",
             "an export house", "a housing society", "different customers"]

OPENERS = [
    "My name is {name} and I am from {place}.",
    "I am {name}, working in {place}.",
    "Mera naam {name} hai, {place} se hu.",
    "I live in {place}.",
    "",
]
EXPERIENCE = [
    "I have {y} years experience as {role}.",
    "I worked {y} years with {emp} doing {role} work.",
    "{y} saal se {role} ka kaam kar raha hu.",
    "Since {y} yrs I am working with {emp}.",
    "I have been doing this work for {y} years at {emp}.",
    "Experience: {y} years ({emp}).",
]
TASK_LINES = [
    "I do {a} and {b}.",
    "My work includes {a}, {b} and {c}.",
    "Mostly I handle {a}.",
    "I know {a} and also {b}.",
    "{a} aur {b} ka kaam aata hai.",
    "Daily work: {a}, {b}.",
    "I am good at {a}.",
]
TOOL_LINES = ["I can use {t1} and {t2}.", "Tools I use: {t1}, {t2}.", "{t1} aur {t2} chalana aata hai.", ""]
GENERIC = [
    "I learnt this work on the job, I don't have any certificate.",
    "I want to get a certificate so I can get a better job.",
    "I did not go to ITI but I learnt from my seniors.",
    "I studied till 10th standard.",
    "I can work in a team and finish work on time.",
    "Customers are happy with my work.",
    "I want to go abroad for work so I need certification.",
]
ROLE_WORDS = {
    "QP-ELE-01": ["electrician", "bijli mistri", "wireman"],
    "QP-PLB-01": ["plumber", "pipe fitter", "plumbing"],
    "QP-ITH-01": ["computer technician", "hardware engineer", "laptop repair"],
    "QP-AUT-01": ["car mechanic", "motor mechanic", "automobile technician"],
    "QP-WLD-01": ["welder", "fabricator", "welding"],
    "QP-SEW-01": ["tailor", "sewing machine operator", "silai"],
    "QP-SOL-01": ["solar technician", "solar installer", "suryamitra helper"],
}
FILLER = [
    "I have done this many times.",
    "This is very important in our work.",
    "My senior taught me this.",
    "We always do it carefully.",
    "It depends on the site.",
    "Yeh kaam mai roz karta hu.",
]
EMPTY_ANSWERS = [
    "I know this work very well.",
    "I will do it properly as I have experience.",
    "Don't know.",
    "I will ask my senior.",
    "Mujhe pata hai, kar lunga.",
    "",
]


def _typos(text, rng, rate=0.04):
    """Randomly drop/duplicate/swap characters in some words."""
    words = text.split()
    for i, w in enumerate(words):
        if len(w) > 4 and rng.random() < rate * 3:
            j = rng.randrange(1, len(w) - 1)
            op = rng.random()
            if op < 0.4:
                w = w[:j] + w[j + 1:]
            elif op < 0.7:
                w = w[:j] + w[j] + w[j:]
            else:
                w = w[:j - 1] + w[j] + w[j - 1] + w[j + 1:]
            words[i] = w
    return " ".join(words)


def _skill_phrase(qp, rng):
    sk = rng.choice(qp["skills"])
    return rng.choice(sk["aliases"])


def make_profiles(n_per_qp=220, seed=7):
    rng = random.Random(seed)
    rows = []
    qps = QUALIFICATION_PACKS
    for qp in qps:
        others = [o for o in qps if o["qp_id"] != qp["qp_id"]]
        for _ in range(n_per_qp):
            years = rng.choice([0.5, 1, 1, 2, 2, 3, 3, 4, 5, 6, 7, 8, 10, 12, 15])
            y_txt = str(int(years)) if years >= 1 else "6 months"
            role = rng.choice(ROLE_WORDS[qp["qp_id"]])
            # sometimes hide the role word so the model must rely on skills
            if rng.random() < 0.35:
                role = rng.choice(["helper", "technician", "worker", "karigar", "operator"])
            parts = [rng.choice(OPENERS).format(name=rng.choice(NAMES), place=rng.choice(PLACES))]
            exp = rng.choice(EXPERIENCE).format(y=y_txt, role=role, emp=rng.choice(EMPLOYERS))
            if years < 1:
                exp = exp.replace("6 months years", "6 months").replace("6 months saal", "6 mahine") \
                         .replace("6 months yrs", "6 months")
            parts.append(exp)
            for _ in range(rng.choice([1, 1, 2, 2, 3])):
                parts.append(rng.choice(TASK_LINES).format(
                    a=_skill_phrase(qp, rng), b=_skill_phrase(qp, rng), c=_skill_phrase(qp, rng)))
            parts.append(rng.choice(TOOL_LINES).format(t1=rng.choice(qp["tools"]), t2=rng.choice(qp["tools"])))
            # cross-trade noise: earlier/side job in another trade
            if rng.random() < 0.3:
                o = rng.choice(others)
                parts.append(rng.choice([
                    "Earlier I also did some {x} work.", "Sometimes I help in {x}.",
                    "Before this I did {x} for 1 year."]).format(x=_skill_phrase(o, rng)))
            parts += rng.sample(GENERIC, k=rng.choice([0, 1, 2]))
            body = [p for p in parts if p]
            tail = body[2:]
            rng.shuffle(tail)  # keep opener/experience first
            text = " ".join(body[:2] + tail)
            if rng.random() < 0.3:
                text = _typos(text, rng)
            rows.append({"text": text, "qp_id": qp["qp_id"], "years": years})
    df = pd.DataFrame(rows).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df.insert(0, "candidate_id", [f"C{i:05d}" for i in range(len(df))])
    return df


def make_responses(n_per_question=48, seed=11):
    rng = random.Random(seed)
    nprng = np.random.default_rng(seed)
    questions = all_questions()
    qlist = list(questions.values())
    rows = []
    for qu in qlist:
        others = [o for o in qlist if o["qp_id"] != qu["qp_id"]]
        for _ in range(n_per_question):
            r = rng.random()
            if r < 0.07:  # off-topic answer from another trade
                o = rng.choice(others)
                pts = rng.sample(o["key_points"], k=rng.choice([1, 2]))
                text = " ".join(rng.choice(p["alts"] or [p["text"]]) for p in pts)
                score = rng.choice([0, 0, 1])
                kind = "off_topic"
            elif r < 0.13:  # empty / vague
                text = rng.choice(EMPTY_ANSWERS)
                if rng.random() < 0.5:
                    text += " " + rng.choice(FILLER)
                score = 0
                kind = "vague"
            else:
                ability = nprng.beta(2.2, 1.6)
                total_w = sum(p["weight"] for p in qu["key_points"])
                got, sents = 0.0, []
                for p in qu["key_points"]:
                    if rng.random() < ability:
                        pool = p["alts"] if (p["alts"] and rng.random() < 0.8) else [p["text"]]
                        s = rng.choice(pool)
                        credit = 1.0
                        if rng.random() < 0.22:  # partial / incomplete statement
                            w = s.split()
                            s = " ".join(w[: max(2, len(w) // 2)])
                            credit = 0.4
                        got += p["weight"] * credit
                        sents.append(s)
                if rng.random() < 0.4:
                    sents.insert(rng.randrange(len(sents) + 1), rng.choice(FILLER))
                rng.shuffle(sents)
                text = " ".join(sents) if sents else rng.choice(EMPTY_ANSWERS)
                score = 10 * got / total_w + nprng.normal(0, 0.7)
                score = int(np.clip(round(score), 0, 10))
                kind = "normal"
            if rng.random() < 0.3:
                text = _typos(text, rng)
            if rng.random() < 0.25:
                text = text.lower()
            rows.append({"question_id": qu["id"], "qp_id": qu["qp_id"], "nos_id": qu["nos_id"],
                         "answer": text, "score": score, "answer_type": kind})
    df = pd.DataFrame(rows)
    df.insert(0, "response_id", [f"R{i:05d}" for i in range(len(df))])
    return df
