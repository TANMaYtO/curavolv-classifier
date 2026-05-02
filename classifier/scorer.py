from config.weights import SCORING_WEIGHTS, DEGREE_PRIMARY
from classifier.feature_extractor import extract, ALL_TRACKS


def safe_normalize(scores: dict) -> dict:
    max_val = max(scores.values(), default=0)
    if max_val == 0:
        return {k: 0.0 for k in scores}
    return {k: v / max_val for k, v in scores.items()}


def cluster_to_track_scores(cluster_hits: dict) -> dict:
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

    track_scores = {t: 0 for t in ALL_TRACKS}
    for cluster, count in cluster_hits.items():
        if cluster in CLUSTER_TRACK_MAP:
            for track in CLUSTER_TRACK_MAP[cluster]:
                track_scores[track] += count
    return track_scores


def compute_scores(candidate: dict) -> list:
    signals = extract(candidate)

    raw_cluster   = cluster_to_track_scores(signals["clusters"])
    raw_sop       = signals["sop"]
    raw_exp       = signals["experience"]
    raw_strength  = signals["strengths"]

    norm_cluster  = safe_normalize(raw_cluster)
    norm_sop      = safe_normalize(raw_sop)
    norm_exp      = safe_normalize(raw_exp)
    norm_strength = safe_normalize(raw_strength)

    final_scores = {}
    for track_id in ALL_TRACKS:
        final_scores[track_id] = (
            SCORING_WEIGHTS["sop"]        * norm_sop.get(track_id, 0.0) +
            SCORING_WEIGHTS["cluster"]    * norm_cluster.get(track_id, 0.0) +
            SCORING_WEIGHTS["experience"] * norm_exp.get(track_id, 0.0) +
            SCORING_WEIGHTS["strength"]   * norm_strength.get(track_id, 0.0)
        )

    ranked = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)

    return [
        {
            "track_id": track_id,
            "score":    round(score, 4),
            "degree":   DEGREE_PRIMARY[track_id],
        }
        for track_id, score in ranked
    ]