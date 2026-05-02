import json
import os
from dotenv import load_dotenv
from classifier.scorer import compute_scores
from classifier.degree_resolver import resolve_degree
from classifier.rationale_generator import generate_all_rationales
from classifier.feature_extractor import extract

load_dotenv()

CANDIDATES_PATH = "data/candidates.json"
OUTPUT_PATH = "output/results.json"


def run_pipeline(candidate: dict) -> dict:
    ranked_tracks = compute_scores(candidate)
    signals = extract(candidate)

    top_3 = ranked_tracks[:3]
    recommended_degree = resolve_degree(ranked_tracks, signals["clusters"])

    for entry in top_3:
        entry["degree"] = recommended_degree

    rationales = generate_all_rationales(candidate, top_3, signals)

    return {
        "candidate_id": candidate["id"],
        "recommended_degree": recommended_degree,
        "top_tracks": rationales,
    }


def main():
    with open(CANDIDATES_PATH, "r") as f:
        candidates = json.load(f)

    results = []
    for candidate in candidates:
        print(f"Processing: {candidate['id']}")
        output = run_pipeline(candidate)
        results.append(output)
        print(f"Done: {candidate['id']} → {output['recommended_degree']}")

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nAll done. Results written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()