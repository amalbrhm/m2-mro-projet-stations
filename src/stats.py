"""
stats.py

Script pour analyser le fichier `summary.csv` généré par `run_xml_solvers.py`
et calculer différentes statistiques :

- nombre d'instances résolues optimalement par FO et par solveur,
- nombre d'instances optimales pour les deux solveurs,
- temps moyens (toutes instances),
- temps moyens et objectifs moyens pour les instances où le solveur est optimal.

Les résultats suivants sont stockées dans le dossier `generated_files_cop/resolutions_files/results/` :
- affichés dans la console,
- écrits dans `stats_means.csv`,
- et deux petits graphiques (temps moyens) sont sauvegardés en .png.
"""

import csv
from collections import defaultdict
import math
import os

import matplotlib.pyplot as plt

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SUMMARY_PATH = os.path.join(BASE_DIR, "generated_files_cop", "resolutions_files", "results", "summary.csv")

FO_LIST = ["FO1", "FO2", "FO3"]
SOLVERS = ["choco", "ace"]


def parse_bool(x: str) -> bool:
    """Convertit une chaîne 'true'/'false' en booléen."""
    return str(x).strip().lower() == "true"


def safe_float(x: str):
    """
    Convertit une chaîne en float
    Retourne math.nan si la conversion échoue.
    """
    x = str(x).strip()
    if x == "" or x.lower() == "nan":
        return math.nan
    try:
        return float(x)
    except ValueError:
        return math.nan


def main():
    #  1) Lecture du CSV 
    rows = []
    with open(SUMMARY_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            fo = row["fo"]
            solver = row["solver"]
            if fo not in FO_LIST or solver not in SOLVERS:
                continue

            row_parsed = {
                "instance": row["instance"],
                "fo": fo,
                "solver": solver,
                "status": row["status"],
                "time_sec": safe_float(row["time_sec"]),
                "objective": safe_float(row["objective"]),
                "is_optimal": parse_bool(row["is_optimal"]),
            }
            rows.append(row_parsed)

    #  2) Stats d'optimalité 
    stats_opt = {
        fo: {"choco": 0, "ace": 0, "both": 0}
        for fo in FO_LIST
    }
    # [(instance, fo)] = { "choco": bool, "ace": bool }
    opt_flags = defaultdict(lambda: {"choco": False, "ace": False})

    for r in rows:
        key = (r["instance"], r["fo"])
        if r["is_optimal"]:
            stats_opt[r["fo"]][r["solver"]] += 1
            opt_flags[key][r["solver"]] = True

    for (inst, fo), d in opt_flags.items():
        if d["choco"] and d["ace"]:
            stats_opt[fo]["both"] += 1

    print("=== Statistiques d'optimalité  ===")
    print(stats_opt)
    print()

    # 3) Temps moyens et objectifs moyens 
    # par (fo, solver)
    agg = {
        fo: {
            solv: {
                "count": 0,              # nb total de lignes
                "count_ok": 0,           # nb status OK
                "count_opt": 0,          # nb is_optimal=True
                "sum_time_all": 0.0,     # somme des temps sur toutes les lignes
                "sum_time_opt": 0.0,     # somme des temps sur les optima
                "sum_obj_opt": 0.0,      # somme des objectifs sur les optima
                "count_obj_opt": 0,      # nb d'objectifs définis sur optima
            }
            for solv in SOLVERS
        }
        for fo in FO_LIST
    }

    for r in rows:
        fo = r["fo"]
        solv = r["solver"]
        d = agg[fo][solv]

        d["count"] += 1
        if r["status"].strip().upper() == "OK":
            d["count_ok"] += 1

        if not math.isnan(r["time_sec"]):
            d["sum_time_all"] += r["time_sec"]

        if r["is_optimal"]:
            d["count_opt"] += 1
            if not math.isnan(r["time_sec"]):
                d["sum_time_opt"] += r["time_sec"]
            if not math.isnan(r["objective"]):
                d["sum_obj_opt"] += r["objective"]
                d["count_obj_opt"] += 1

    # On calcule les moyennes
    means = {
        fo: {
            solv: {
                "mean_time_all": (
                    agg[fo][solv]["sum_time_all"] / agg[fo][solv]["count"]
                    if agg[fo][solv]["count"] > 0 else math.nan
                ),
                "mean_time_opt": (
                    agg[fo][solv]["sum_time_opt"] / agg[fo][solv]["count_opt"]
                    if agg[fo][solv]["count_opt"] > 0 else math.nan
                ),
                "mean_obj_opt": (
                    agg[fo][solv]["sum_obj_opt"] / agg[fo][solv]["count_obj_opt"]
                    if agg[fo][solv]["count_obj_opt"] > 0 else math.nan
                ),
                "count": agg[fo][solv]["count"],
                "count_opt": agg[fo][solv]["count_opt"],
            }
            for solv in SOLVERS
        }
        for fo in FO_LIST
    }

    print("=== Moyennes par FO et solveur ===")
    for fo in FO_LIST:
        print(f"\n{fo}:")
        for solv in SOLVERS:
            m = means[fo][solv]
            print(
                f"  {solv}: "
                f"count={m['count']}, "
                f"opt={m['count_opt']}, "
                f"mean_time_all={m['mean_time_all']:.3f}, "
                f"mean_time_opt={m['mean_time_opt']:.3f}, "
                f"mean_obj_opt={m['mean_obj_opt']:.3f}"
            )

    # 4) Export d'une petite table CSV pour les moyennes 
    out_means_path = os.path.join(
        BASE_DIR, "generated_files_cop", "resolutions_files", "results", "stats_means.csv"
    )
    with open(out_means_path, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "fo", "solver", "count", "count_opt",
            "mean_time_all", "mean_time_opt", "mean_obj_opt"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        for fo in FO_LIST:
            for solv in SOLVERS:
                m = means[fo][solv]
                writer.writerow({
                    "fo": fo,
                    "solver": solv,
                    "count": m["count"],
                    "count_opt": m["count_opt"],
                    "mean_time_all": f"{m['mean_time_all']:.3f}",
                    "mean_time_opt": f"{m['mean_time_opt']:.3f}",
                    "mean_obj_opt": f"{m['mean_obj_opt']:.3f}",
                })

    print(f"\n[OK] Fichier de moyennes écrit dans : {out_means_path}")

    # 5) Graphiques temps moyens par FO 

    # Graphique 1 : temps moyen (toutes instances) par FO et solveur
    try:
        fos = FO_LIST
        x = list(range(len(fos)))
        width = 0.35

        choco_times = [means[fo]["choco"]["mean_time_all"] for fo in fos]
        ace_times = [means[fo]["ace"]["mean_time_all"] for fo in fos]

        plt.figure()
        # barres choco à gauche
        plt.bar([i - width / 2 for i in x], choco_times, width, label="choco")
        # barres ace à droite
        plt.bar([i + width / 2 for i in x], ace_times, width, label="ace")

        plt.xticks(x, fos)
        plt.ylabel("Temps moyen (s)")
        plt.xlabel("Fonction objective")
        plt.title("Temps moyen (toutes instances) par FO et solveur")
        plt.legend()

        out_plot1 = os.path.join(
            BASE_DIR, "generated_files_cop", "resolutions_files", "results", "mean_times_all.png"
        )
        plt.savefig(out_plot1, bbox_inches="tight")
        plt.close()
        print(f"[OK] Graphique des temps moyens (toutes instances) sauvegardé dans : {out_plot1}")

        # Graphique 2 : temps moyen sur les instances optimales uniquement
        choco_times_opt = [means[fo]["choco"]["mean_time_opt"] for fo in fos]
        ace_times_opt = [means[fo]["ace"]["mean_time_opt"] for fo in fos]

        plt.figure()
        plt.bar([i - width / 2 for i in x], choco_times_opt, width, label="choco")
        plt.bar([i + width / 2 for i in x], ace_times_opt, width, label="ace")

        plt.xticks(x, fos)
        plt.ylabel("Temps moyen (s)")
        plt.xlabel("Fonction objective")
        plt.title("Temps moyen (instances optimales) par FO et solveur")
        plt.legend()

        out_plot2 = os.path.join(
            BASE_DIR, "generated_files_cop", "resolutions_files", "results", "mean_times_optimal.png"
        )
        plt.savefig(out_plot2, bbox_inches="tight")
        plt.close()
        print(f"[OK] Graphique des temps moyens (optima) sauvegardé dans : {out_plot2}")

    except Exception as e:
        # Si matplotlib n'est pas dispo on ne bloque pas tout
        print("[WARN] Impossible de générer les graphiques :", e)


if __name__ == "__main__":
    main()
