# Curavolv CARA Classifier — Phase 1 Assessment

A rule-based candidate profile classifier that maps academic backgrounds, work experience, behavioral strengths, and stated goals to best-fit healthcare career tracks and graduate degree pathways.

---

## Approach

The classifier runs a four-layer pipeline:

**Layer 1 — Feature Extraction**
Each candidate profile is parsed into four signal types: subject-to-cluster mappings (C1–C10), SOP keyword hits per career track (T01–T11), experience domain tags, and behavioral strength affinities. Fuzzy matching is handled via lowercase normalization, Porter stemming, and sliding-window multi-word keyword matching.

**Layer 2 — Weighted Scoring**
Each of the 11 career tracks receives a weighted score computed from the four signal types. Weights are: SOP intent (0.40), academic cluster alignment (0.35), experience tags (0.15), and behavioral strengths (0.10). Each component is independently normalized before combining to prevent division-by-zero on sparse profiles such as fresh graduates with no work history.

**Layer 3 — Degree Resolution**
The recommended degree is resolved by a rank-weighted voting system across the top 3 tracks. Rank 1 carries 60% of the vote weight, rank 2 carries 30%, and rank 3 carries 10%. Ties are broken by computing cluster affinity scores against each degree's aligned subject clusters.

**Layer 4 — Rationale Generation**
Rationales are generated programmatically using extracted signals — active clusters, SOP hit strength, experience context, and relevant strengths — composed into candidate-specific two-sentence justifications. No external LLM dependency.

---

## Project Structure
curavolv_classifier/
├── data/
│   └── candidates.json
├── classifier/
│   ├── init.py
│   ├── feature_extractor.py
│   ├── scorer.py
│   ├── degree_resolver.py
│   └── rationale_generator.py
├── config/
│   ├── init.py
│   ├── cluster_map.py
│   ├── track_keywords.py
│   └── weights.py
├── output/
│   └── results.json
└── main.py

---

## Setup

**Requirements**
- Python 3.9+
- Git

**Installation**

```bash
git clone https://github.com/TANMaYtO/curavolv-classifier
cd curavolv_classifier
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
```

**Run**

```bash
python main.py
```

Output is written to `output/results.json`.

---

## Output Format

```json
{
  "candidate_id": "Sample_MBA_Finance_01",
  "recommended_degree": "MBA-HC",
  "top_tracks": [
    {
      "track_id": "T03",
      "track_name": "Healthcare Finance, Payer Strategy & Value-Based Care",
      "rationale": "Academic grounding in financial accounting and corporate finance, combined with experience in Senior Associate Healthcare Audit at Deloitte India, positions this candidate with a strong and explicit SOP signal toward Healthcare Finance, Payer Strategy & Value-Based Care. Strengths in judgment and prudence further reinforce fit.",
      "score": 1.0,
      "degree": "MBA-HC"
    }
  ]
}
```

---

## AI Disclosure

This submission was completed independently. AI tools were used in the following limited capacities:

- **Claude (Anthropic)** was used as a thinking partner during the design phase to pressure-test the initial approach, identify failure modes such as division-by-zero on sparse profiles and flat voting overriding dominant track scores, and refine the architecture before implementation.
- All classification logic, scoring weights, keyword dictionaries, cluster mappings, and rationale generation are original work designed and implemented by the author.
- No AI tool wrote or generated any portion of the submitted code on the author's behalf.

---

## Author

Tanmay Tomar
tomartanmay1109@gmail.com
github.com/TANMaYtO