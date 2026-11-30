"""
Text normalisation for candidate narratives and answers.

RPL candidates are often workers from the informal sector who write in
code-mixed Hindi-English (Hinglish), sometimes in Devanagari, with spelling
errors. This module:
  1. maps common Devanagari / Hinglish trade words to English concepts,
  2. lower-cases, strips punctuation and collapses whitespace,
  3. removes stop-words (English + Hinglish function words),
  4. applies a light suffix-stripping stemmer,
  5. splits text into sentences for key-point matching.
"""

import re
import unicodedata

# Devanagari and romanised Hindi -> English concept words.
LEXICON = {
    # Devanagari
    "बिजली": "electricity", "तार": "wire", "साल": "years", "वर्ष": "years", "पाइप": "pipe",
    "वेल्डिंग": "welding", "सिलाई": "stitching", "गाड़ी": "vehicle", "गाडी": "vehicle",
    "मशीन": "machine", "काम": "work", "मिस्त्री": "technician", "सुरक्षा": "safety",
    "पंखा": "fan", "नल": "tap", "पानी": "water", "कपड़ा": "fabric", "धागा": "thread",
    "सुई": "needle", "रिपेयर": "repair", "कंप्यूटर": "computer", "सोलर": "solar",
    "पैनल": "panel", "ब्रेक": "brake", "इंजन": "engine", "दस्ताने": "gloves",
    # romanised Hindi
    "bijli": "electricity", "taar": "wire", "tar": "wire", "saal": "years", "sal": "years",
    "varsh": "years", "mistri": "technician", "kaam": "work", "kam": "work",
    "suraksha": "safety", "pankha": "fan", "nal": "tap", "paani": "water", "pani": "water",
    "kapda": "fabric", "kapde": "fabric", "dhaga": "thread", "sui": "needle", "silai": "stitching",
    "gaadi": "vehicle", "gadi": "vehicle", "dastane": "gloves", "joote": "shoes",
    "nali": "drain", "seelan": "damp", "badbu": "smell", "jang": "rust", "chhaya": "shadow",
    "chhat": "roof", "lakdi": "wood", "sukhi": "dry", "kala": "black", "dhalan": "slope",
    "safai": "clean", "saaf": "clean", "chamde": "leather", "tedhi": "bent", "ulta": "reverse",
    "kataai": "cutting", "badalte": "replace", "badal": "replace", "kaste": "tighten",
    "ghis": "wear", "girne": "lightning", "deewar": "wall", "mahine": "month",
    "unit": "units", "kharab": "faulty", "band": "off", "bandh": "off",
    "chhuo": "touch", "ghar": "house", "dukaan": "shop", "chhoona": "touch", "turant": "immediately", "jodna": "joint", "lohe": "steel",
}

STOPWORDS = set("""
a an the and or but if then so of to in on at by for with from into onto up down out over
is are was were be been being am do does did done have has had having i me my we our you your
he she it its they them their this that these those there here what which who whom how when
where why all any each every some such no not only own same than too very can will just should
would could also as about after before again further once more most other both few nor off
while until during through above below between under because per etc like using use used
pehle phir fir aur ya hai hain hu hoon ho hota hoti hote karta karti karte karke kar ke ki ka ko
se me mein par pe bhi to toh nahi nahin jo ek kuch sab wala wali wale hi tha thi the raha rahe
deta dete leta lete lete dekhte dekhta jitna jaisi hisab hisaab baad liye lagta lagata lagate
""".split())

_SUFFIXES = ("ations", "ation", "ings", "ing", "ments", "ment", "ness", "edly", "ed", "es", "ly", "s")


def stem(word: str) -> str:
    """Very light stemmer: strip one common suffix while keeping >= 3 chars."""
    if len(word) <= 3 or word.isdigit():
        return word
    for suf in _SUFFIXES:
        if word.endswith(suf) and len(word) - len(suf) >= 3:
            word = word[: -len(suf)]
            break
    if len(word) > 4 and word[-1] == word[-2] and word[-1] not in "aeiouls":
        word = word[:-1]  # running -> runn -> run
    return word


_DEV_WORD = re.compile(r"[ऀ-ॿ]+")


def normalize(text: str) -> str:
    """Map Devanagari/Hinglish words, lower-case, clean punctuation."""
    if not text:
        return ""
    text = unicodedata.normalize("NFC", str(text))
    text = _DEV_WORD.sub(lambda m: f" {LEXICON.get(m.group(0), '')} ", text)
    text = text.lower()
    text = text.replace("&", " and ")
    text = re.sub(r"(\d)\s*(sq\.?\s*mm|sqmm)", r"\1 sq mm", text)
    text = re.sub(r"[^a-z0-9\s\.\-:]", " ", text)
    text = re.sub(r"(?<![0-9])[\.\-:]|[\.\-:](?![0-9])", " ", text)
    words = [LEXICON.get(w, w) for w in text.split()]
    return " ".join(words)


def tokens(text: str, keep_stopwords: bool = False):
    """Normalised, stemmed tokens."""
    out = []
    for w in normalize(text).split():
        if not keep_stopwords and w in STOPWORDS:
            continue
        out.append(stem(w))
    return out


def analyzer(text: str):
    """Word unigram + bigram analyzer for scikit-learn vectorizers."""
    toks = tokens(text)
    return toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]


def sentences(text: str):
    parts = re.split(r"(?<=[\.\!\?;।])\s+|\n+|,\s*(?:then\s+|and then\s+|fir\s+|phir\s+)?", str(text or ""))
    return [p.strip() for p in parts if p and len(p.strip()) > 2]


_YEARS = re.compile(
    r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?|saal|sal|varsh|वर्ष|साल)", re.IGNORECASE)
_WORD_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
             "eight": 8, "nine": 9, "ten": 10, "ek": 1, "do": 2, "teen": 3, "char": 4,
             "paanch": 5, "chhe": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10}
_YEARS_WORD = re.compile(r"\b(" + "|".join(_WORD_NUM) + r")\s+(?:years?|yrs?|saal|sal)\b", re.IGNORECASE)
_MONTHS = re.compile(r"(\d+)\s*(?:months?|mahine)", re.IGNORECASE)


def extract_years(text: str) -> float:
    """Total years of experience mentioned in free text (sum of mentions)."""
    text = str(text or "")
    yrs = [float(m) for m in _YEARS.findall(text)]
    yrs += [_WORD_NUM[m.lower()] for m in _YEARS_WORD.findall(text)]
    months = [int(m) for m in _MONTHS.findall(text)]
    total = sum(y for y in yrs if y <= 45) + sum(months) / 12.0
    return round(total, 1)
