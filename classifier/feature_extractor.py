import re
from nltk.stem import PorterStemmer
from config.cluster_map import CLUSTER_MAP
from config.track_keywords import TRACK_KEYWORDS

stemmer = PorterStemmer()

ALL_TRACKS = ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11"]

EXPERIENCE_TAGS = {
    "ngo":            ["T05", "T04"],
    "outreach":       ["T05", "T04"],
    "audit":          ["T03"],
    "finance":        ["T03"],
    "deloitte":       ["T03", "T02"],
    "consulting":     ["T02"],
    "ehr":            ["T09"],
    "health-tech":    ["T09", "T11"],
    "healthtech":     ["T09", "T11"],
    "software":       ["T09", "T11"],
    "developer":      ["T09", "T11"],
    "clinical":       ["T01", "T04"],
    "nursing":        ["T01", "T04"],
    "geriatric":      ["T01", "T04"],
    "hospital":       ["T01"],
    "ward":           ["T01"],
    "policy":         ["T07"],
    "think tank":     ["T07"],
    "thinktank":      ["T07"],
    "research":       ["T06", "T10"],
    "community":      ["T05", "T04"],
    "public health":  ["T05", "T06"],
    "pharma":         ["T10"],
    "biotech":        ["T10"],
    "regulatory":     ["T10", "T07"],
    "startup":        ["T11"],
    "innovation":     ["T11"],
}

STRENGTH_AFFINITY = {
    "Leadership":        ["T01", "T05", "T11"],
    "Judgment":          ["T02", "T03", "T07"],
    "Perspective":       ["T01", "T07", "T05"],
    "Honesty":           ["T03", "T02"],
    "Social Intelligence": ["T04", "T05"],
    "Kindness":          ["T04", "T05"],
    "Teamwork":          ["T01", "T05"],
    "Fairness":          ["T07", "T05"],
    "Curiosity":         ["T09", "T06", "T11"],
    "Love of Learning":  ["T09", "T06"],
    "Creativity":        ["T11", "T09"],
    "Perseverance":      ["T03", "T09"],
    "Prudence":          ["T03", "T02"],
    "Self-Regulation":   ["T03"],
    "Gratitude":         ["T04", "T05"],
}


def normalize(text: str) -> str:
    return text.lower().strip()


def stem_token(word: str) -> str:
    return stemmer.stem(word.lower())


def tokenize_and_stem(text: str) -> list:
    tokens = re.findall(r'\b\w+\b', text.lower())
    return [stem_token(t) for t in tokens]


def keyword_hit(keyword: str, stemmed_tokens: list) -> bool:
    keyword_stems = [stem_token(w) for w in re.findall(r'\b\w+\b', keyword)]
    for i in range(len(stemmed_tokens) - len(keyword_stems) + 1):
        if stemmed_tokens[i:i + len(keyword_stems)] == keyword_stems:
            return True
    return False


def extract_clusters(subjects: list) -> dict:
    cluster_hits = {}
    for subject in subjects:
        normalized = normalize(subject)
        if normalized in CLUSTER_MAP:
            for cluster in CLUSTER_MAP[normalized]:
                cluster_hits[cluster] = cluster_hits.get(cluster, 0) + 1
    return cluster_hits


def extract_sop_signals(sop: str) -> dict:
    stemmed_sop = tokenize_and_stem(sop)
    scores = {}
    for track_id in ALL_TRACKS:
        hits = sum(1 for kw in TRACK_KEYWORDS[track_id] if keyword_hit(kw, stemmed_sop))
        scores[track_id] = hits
    return scores


def extract_experience(experience: list) -> dict:
    scores = {}
    combined = normalize(" ".join(experience))
    stemmed_exp = tokenize_and_stem(combined)

    for tag, tracks in EXPERIENCE_TAGS.items():
        if keyword_hit(tag, stemmed_exp):
            for track in tracks:
                scores[track] = scores.get(track, 0) + 1

    for track_id in ALL_TRACKS:
        if track_id not in scores:
            scores[track_id] = 0

    return scores


def extract_strengths(strengths: list) -> dict:
    scores = {}
    for strength in strengths:
        if strength in STRENGTH_AFFINITY:
            for track in STRENGTH_AFFINITY[strength]:
                scores[track] = scores.get(track, 0) + 1

    for track_id in ALL_TRACKS:
        if track_id not in scores:
            scores[track_id] = 0

    return scores


def extract(candidate: dict) -> dict:
    return {
        "clusters":   extract_clusters(candidate["subjects"]),
        "sop":        extract_sop_signals(candidate["sop"]),
        "experience": extract_experience(candidate["experience"]),
        "strengths":  extract_strengths(candidate["strengths"]),
    }