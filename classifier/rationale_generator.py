from config.track_keywords import TRACK_KEYWORDS
from classifier.feature_extractor import (
    extract, EXPERIENCE_TAGS, STRENGTH_AFFINITY, ALL_TRACKS
)

TRACK_NAMES = {
    "T01": "Healthcare Administration, Operations, Quality & Risk",
    "T02": "Healthcare Consulting & Advisory",
    "T03": "Healthcare Finance, Payer Strategy & Value-Based Care",
    "T04": "Behavioral Health & Human Services Management",
    "T05": "Public, Community & Global Health Programs",
    "T06": "Population Health Analytics, Epidemiology & Outcomes Research",
    "T07": "Health Policy, Economics & Advocacy",
    "T08": "Environmental, Occupational & Climate Health",
    "T09": "Digital Health, Informatics & Data Governance",
    "T10": "Life Sciences, Clinical Research & Regulatory Management",
    "T11": "Healthcare Entrepreneurship, Product & Innovation",
}

CLUSTER_LABELS = {
    "C1": "life sciences",
    "C2": "physical sciences",
    "C3": "quantitative and analytical methods",
    "C4": "social and behavioral sciences",
    "C5": "business and management",
    "C6": "health and clinical sciences",
    "C7": "information technology",
    "C8": "policy, law, and ethics",
    "C9": "communications and humanities",
    "C10": "engineering and systems",
}

CLUSTER_TRACK_MAP = {
    "C1": ["T05", "T06", "T08"],
    "C2": ["T05", "T08"],
    "C3": ["T06", "T03", "T09"],
    "C4": ["T04", "T05"],
    "C5": ["T03", "T01", "T02"],
    "C6": ["T01", "T05", "T09"],
    "C7": ["T09", "T11"],
    "C8": ["T07", "T01"],
    "C9": ["T01", "T05"],
    "C10": ["T09", "T01"],
}


def _get_top_clusters_for_track(cluster_hits: dict, track_id: str) -> list:
    relevant = [
        c for c, tracks in CLUSTER_TRACK_MAP.items()
        if track_id in tracks and c in cluster_hits
    ]
    return sorted(relevant, key=lambda c: cluster_hits.get(c, 0), reverse=True)[:2]


def _get_sop_hits(sop_scores: dict, track_id: str) -> int:
    return sop_scores.get(track_id, 0)


def _get_experience_context(experience: list) -> str:
    if not experience:
        return None
    return experience[0]


def _get_relevant_strengths(strengths: list, track_id: str) -> list:
    return [s for s in strengths if track_id in STRENGTH_AFFINITY.get(s, [])]


def _build_rationale(candidate: dict, track_id: str, degree: str, signals: dict) -> str:
    track_name = TRACK_NAMES[track_id]
    subjects = candidate["subjects"]
    experience = candidate["experience"]
    strengths = candidate["strengths"]

    top_clusters = _get_top_clusters_for_track(signals["clusters"], track_id)
    sop_hit_count = _get_sop_hits(signals["sop"], track_id)
    exp_context = _get_experience_context(experience)
    relevant_strengths = _get_relevant_strengths(strengths, track_id)

    subject_phrase = f"{subjects[0]} and {subjects[1]}" if len(subjects) >= 2 else subjects[0]

    cluster_phrase = (
        " and ".join(CLUSTER_LABELS[c] for c in top_clusters)
        if top_clusters else "their academic background"
    )

    if sop_hit_count >= 3:
        sop_phrase = f"with a strong and explicit SOP signal toward {track_name}"
    elif sop_hit_count >= 1:
        sop_phrase = f"with a clear SOP intent aligned to {track_name}"
    else:
        sop_phrase = f"with stated goals pointing toward {track_name}"

    strength_phrase = (
        f"Strengths in {relevant_strengths[0].lower()} and {relevant_strengths[1].lower()} further reinforce fit."
        if len(relevant_strengths) >= 2
        else f"Strength in {relevant_strengths[0].lower()} further reinforces fit."
        if len(relevant_strengths) == 1
        else "The overall profile reinforces fit for this track."
    )

    if exp_context:
        sentence_one = (
            f"Academic grounding in {subject_phrase}, combined with experience in "
            f"{exp_context}, positions this candidate {sop_phrase}."
        )
    else:
        sentence_one = (
            f"Academic grounding in {subject_phrase} across {cluster_phrase} "
            f"positions this candidate {sop_phrase}."
        )

    sentence_two = strength_phrase

    return f"{sentence_one} {sentence_two}"


def generate_rationale(candidate: dict, track_id: str, degree: str, signals: dict) -> dict:
    rationale = _build_rationale(candidate, track_id, degree, signals)
    return {
        "track_id": track_id,
        "track_name": TRACK_NAMES[track_id],
        "rationale": rationale,
    }


def generate_all_rationales(candidate: dict, top_3: list, signals: dict) -> list:
    results = []
    for entry in top_3:
        rationale = generate_rationale(candidate, entry["track_id"], entry["degree"], signals)
        rationale["score"] = entry["score"]
        rationale["degree"] = entry["degree"]
        results.append(rationale)
    return results