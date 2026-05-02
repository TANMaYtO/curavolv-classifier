SCORING_WEIGHTS = {
    "sop": 0.40,
    "cluster": 0.35,
    "experience": 0.15,
    "strength": 0.10,
}

DEGREE_PRIMARY = {
    "T01": "MHA",
    "T02": "MHA",
    "T03": "MBA-HC",
    "T04": "MPH",
    "T05": "MPH",
    "T06": "MPH",
    "T07": "MPH",
    "T08": "MPH",
    "T09": "MSHI",
    "T10": "MBA-HC",
    "T11": "MBA-HC",
}

DEGREE_CLUSTER_AFFINITY = {
    "MHA":    ["C1", "C4", "C5", "C6", "C8", "C9", "C10"],
    "MPH":    ["C1", "C2", "C3", "C4", "C6", "C8"],
    "MSHI":   ["C1", "C3", "C6", "C7", "C10"],
    "MBA-HC": ["C3", "C5", "C6", "C7"],
}