import csv
from collections import defaultdict

# Initialiser les statistiques pour chaque fonction objectif
stats = {
    "FO1": {"choco": 0, "ace": 0, "both": 0},
    "FO2": {"choco": 0, "ace": 0, "both": 0},
    "FO3": {"choco": 0, "ace": 0, "both": 0},
}

# Mémoriser si chaque (instance, fo) est optimale pour chaque solveur
opt = defaultdict(lambda: {"choco": False, "ace": False})

# Lire le fichier de résultats et extraire les données
with open("generated_files_cop/resolutions_files/results/summary.csv", newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f, delimiter=";")
    for row in reader:
        inst = row["instance"]
        fo = row["fo"]
        solv = row["solver"]
        iso = (row["is_optimal"].strip().lower() == "true")

        # Incrémenter le compteur si la solution est optimale
        if iso:
            stats[fo][solv] += 1
            opt[(inst, fo)][solv] = True

# Compter les instances résolues de manière optimale par les deux solveurs
for (inst, fo), d in opt.items():
    if d["choco"] and d["ace"]:
        stats[fo]["both"] += 1

print(stats)
