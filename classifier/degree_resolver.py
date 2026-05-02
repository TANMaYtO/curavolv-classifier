from config.weights import DEGREE_PRIMARY, DEGREE_CLUSTER_AFFINITY


def resolve_degree(ranked_tracks: list, cluster_hits: dict) -> str:
    top_3 = ranked_tracks[:3]

    RANK_WEIGHTS = [0.6, 0.3, 0.1]

    vote_count = {}
    for i, entry in enumerate(top_3):
        degree = entry["degree"]
        vote_count[degree] = vote_count.get(degree, 0) + RANK_WEIGHTS[i]

    max_votes = max(vote_count.values())
    winners = [d for d, v in vote_count.items() if abs(v - max_votes) < 1e-9]

    if len(winners) == 1:
        return winners[0]

    return _break_tie(winners, cluster_hits)


def _break_tie(candidates: list, cluster_hits: dict) -> str:
    affinity_scores = {}
    for degree in candidates:
        aligned_clusters = DEGREE_CLUSTER_AFFINITY[degree]
        score = sum(cluster_hits.get(c, 0) for c in aligned_clusters)
        affinity_scores[degree] = score
    return max(affinity_scores, key=lambda d: affinity_scores[d])