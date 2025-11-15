import csv
from collections import defaultdict

stats = {
    "FO1": {"choco": 0, "ace": 0, "both": 0},
    "FO2": {"choco": 0, "ace": 0, "both": 0},
    "FO3": {"choco": 0, "ace": 0, "both": 0},
}

# pour mémoriser (instance, fo) -> is_optimal par solveur
opt = defaultdict(lambda: {"choco": False, "ace": False})

with open("../resolutions/cop/results/summary.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f, delimiter=";")
    for row in reader:
        inst = row["instance"]
        fo   = row["fo"]   # "FO1", "FO2", "FO3"
        solv = row["solver"]  # "choco" ou "ace"
        iso  = (row["is_optimal"].strip().lower() == "true")

        if iso:
            stats[fo][solv] += 1
            opt[(inst, fo)][solv] = True

# compter "both"
for (inst, fo), d in opt.items():
    if d["choco"] and d["ace"]:
        stats[fo]["both"] += 1

print(stats)
