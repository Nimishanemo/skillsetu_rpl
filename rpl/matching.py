"""
Phrase / keyword matching that tolerates spelling mistakes and Hinglish.

Used for (a) extracting skills from a candidate's experience narrative and
(b) checking which rubric keywords an answer covers.
"""

from difflib import SequenceMatcher

from .preprocess import tokens


def _tok_eq(a: str, b: str) -> bool:
    if a == b:
        return True
    if len(a) >= 4 and len(b) >= 4 and a[0] == b[0]:
        return SequenceMatcher(None, a, b).ratio() >= 0.84  # typo tolerance
    return False


def phrase_in(phrase_toks, text_toks) -> bool:
    """True if the phrase tokens appear contiguously (fuzzily) in text tokens."""
    n = len(phrase_toks)
    if n == 0:
        return False
    for i in range(len(text_toks) - n + 1):
        if all(_tok_eq(p, t) for p, t in zip(phrase_toks, text_toks[i:i + n])):
            return True
    return False


def keyword_hits(keywords, text):
    """Return the list of keywords found in text."""
    ttoks = tokens(text, keep_stopwords=True)
    hits = []
    for kw in keywords:
        ktoks = tokens(kw, keep_stopwords=True)
        if phrase_in(ktoks, ttoks):
            hits.append(kw)
    return hits


def extract_skills(text, qps):
    """
    Dictionary-based skill extraction over every QP's skill taxonomy.
    Returns {qp_id: [ {skill, nos, matched_alias} ... ]}.
    """
    ttoks = tokens(text, keep_stopwords=True)
    found = {}
    for qp in qps:
        hits = []
        for sk in qp["skills"]:
            for alias in sk["aliases"]:
                if phrase_in(tokens(alias, keep_stopwords=True), ttoks):
                    hits.append({"skill": sk["name"], "nos": sk["nos"], "matched": alias})
                    break
        for tool in qp.get("tools", []):
            if phrase_in(tokens(tool, keep_stopwords=True), ttoks):
                hits.append({"skill": f"tool: {tool}", "nos": None, "matched": tool})
        if hits:
            found[qp["qp_id"]] = hits
    return found
