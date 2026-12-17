"""
run_xml_solvers.py

Script pour lancer les solveurs Java (Choco et ACE) sur les fichiers XML XCSP3
générés précédemment, puis agréger les résultats dans :

- generated_files_cop/resolutions_files/logs/  : logs détaillés par solveur,
- generated_files_cop/resolutions_files/results/summary.txt : résumé lisible de toute les sorties,
- generated_files_cop/resolutions_files/results/summary.csv : tableau pour stats.

C'est ce script qui est utilisé pour faire la comparaison Choco / ACE dans le rapport.
"""

import os
import csv
import time
import subprocess
import re
from pathlib import Path

# pour enlever les codes couleurs ANSI (quand ils apparaissent dans les logs)
ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(s: str) -> str:
    """Supprime les séquences ANSI d'une chaîne (utile pour parser les logs)."""
    return ANSI_ESCAPE.sub("", s)


# On part du dossier du script : <racine du projet>/src/
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Résoudre chemins de dossiers
XML_ROOT = os.path.join(BASE_DIR, "generated_files_cop", "XML_files")
LOG_ROOT = os.path.join(BASE_DIR, "generated_files_cop", "resolutions_files", "logs")
RESULT_ROOT = os.path.join(BASE_DIR, "generated_files_cop", "resolutions_files", "results")

os.makedirs(LOG_ROOT, exist_ok=True)
os.makedirs(RESULT_ROOT, exist_ok=True)



def _default_jar(solver: str, pattern: str) -> str:
    """Retourne le .jar fourni avec PyCSP3 pour ce solveur (s'il existe)."""
    try:
        import pycsp3
        solver_dir = Path(pycsp3.__file__).parent / "solvers" / solver
        jars = sorted(solver_dir.glob(pattern))
        if jars:
            return str(jars[-1])
    except ImportError:
        pass
    return ""


# Solveurs : chemins vers les .jar.
# Par défaut on utilise ceux fournis avec PyCSP3 ; on peut les remplacer
# avec les variables d'environnement CHOCO_JAR et ACE_JAR.
CHOCO_JAR = os.environ.get("CHOCO_JAR") or _default_jar("choco", "choco*.jar")
ACE_JAR = os.environ.get("ACE_JAR") or _default_jar("ace", "ACE*.jar")

# Temps limite pour chaque résolution (en secondes / puis en millisecondes)
TIME_LIMIT_SEC = int(os.environ.get("TIME_LIMIT_SEC", 600))  # 600 s = 10 minutes
TIME_LIMIT_MS = TIME_LIMIT_SEC * 1000

# -----------------------------------------------------------------


def parse_num_solutions(out: str):
    """
    Extrait le nombre de solutions depuis une ligne de type 'd FOUND SOLUTIONS  <n>'.
    Fonctionne pour ACE et Choco 
    """
    clean = strip_ansi(out)

    # Exemple ACE : "d FOUND SOLUTIONS  1"
    # Exemple Choco : "d FOUND SOLUTIONS 1"
    m = re.search(r"d\s+FOUND\s+SOLUTIONS\s+(\d+)", clean)
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None

    return None


def is_optimal_solution(out: str):
    """
    Détecte si le solveur annonce explicitement qu'il a trouvé un optimum.
    """
    clean = strip_ansi(out)
    return "OPTIMUM FOUND" in clean or "s OPTIMUM FOUND" in clean


def parse_objective(out: str):
    """
    Extrait la meilleure valeur d'objectif rencontrée dans le flux de sortie.

    On regarde d'abord les lignes qui commencent par 'o <valeur>',
    puis on a un fallback qui cherche des motifs 'Objective = ...'.
    """
    best = None
    for line in out.splitlines():
        clean = strip_ansi(line).strip()
        if clean.startswith("o "):
            parts = clean.split()
            if len(parts) >= 2:
                try:
                    val = int(parts[1])
                    if best is None or val < best:
                        best = val
                except ValueError:
                    pass

    if best is not None:
        return best

    # (Objective = ...)
    clean_out = strip_ansi(out)
    patterns = [
        r"objectiveValue\s*[:=]\s*(-?\d+)",
        r"Objective\s*[:=]\s*(-?\d+)",
    ]
    for pat in patterns:
        m = re.search(pat, clean_out)
        if m:
            try:
                return int(m.group(1))
            except ValueError:
                pass

    return None


def extract_solution_lines(out: str):
    """
    Extrait uniquement les lignes de solution pertinentes (v / o / s)
    après suppression des codes ANSI. C'est ce qui est écrit dans summary.txt.
    """
    sol = []
    for line in out.splitlines():
        clean = strip_ansi(line).strip()
        if clean.startswith(("v ", "o ", "s ")):
            sol.append(clean)
    return sol


def run_solver(solver: str, xml_path: str) -> dict:
    """
    Lance un solveur (choco ou ace) sur un fichier XML donné,
    renvoie un dictionnaire récapitulatif des résultats.
    """
    xml_path = os.path.abspath(xml_path)
    xml = Path(xml_path)

    inst_name = xml.parent.name  #  celar_xxx
    m = re.search(r"FO(\d+)", xml.name)
    fo = m.group(1) if m else "?"

    # Dossier pour les logs du solveur
    solver_log_dir = os.path.join(LOG_ROOT, solver)
    os.makedirs(solver_log_dir, exist_ok=True)
    log_path = os.path.join(solver_log_dir, f"{inst_name}_FO{fo}.log")

    # Commande selon solveur
    if solver == "choco":
        cmd = [
            "java", "-jar", CHOCO_JAR,
            xml_path,
            f"-limit={TIME_LIMIT_MS}"
        ]
    elif solver == "ace":
        cmd = [
            "java", "-jar", ACE_JAR,
            xml_path,
            f"-t={TIME_LIMIT_MS}",
        ]
    else:
        raise ValueError("Solveur inconnu : " + solver)

    print(f"\n>>> [RUN] {solver.upper()} : {inst_name} FO{fo}")
    print("CMD :", " ".join(cmd))

    t0 = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.time() - t0

    # On combine stdout + stderr pour le parsing
    combined = (result.stdout or "") + "\n" + (result.stderr or "")

    # LOG DÉTAILLÉ (pour vérifier après coup)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("=== CMD ===\n")
        f.write(" ".join(cmd) + "\n\n")
        f.write("=== STDOUT ===\n")
        f.write(result.stdout)
        f.write("\n\n=== STDERR ===\n")
        f.write(result.stderr)

    status = "OK" if result.returncode == 0 else "ERROR"

    # OBJECTIF + SOLUTIONS à partir du flux combiné
    obj = parse_objective(combined)
    sol_lines = extract_solution_lines(combined)
    num_solutions = parse_num_solutions(combined)

    return {
        "instance": inst_name,
        "fo": f"FO{fo}",
        "solver": solver,
        "status": status,
        "time_sec": round(elapsed, 3),
        "objective": obj,
        "num_solutions": num_solutions,
        "log_path": log_path,
        "solution_lines": sol_lines,
        "is_optimal": is_optimal_solution(combined),
    }


def collect_xml_files():
    """
    Balaye XML_ROOT et retourne la liste de tous les fichiers .xml
    correspondant aux différentes fonctions objectives.
    """
    xml_files = []
    for root, dirs, files in os.walk(XML_ROOT):
        for name in files:
            if name.endswith(".xml") and "FO" in name:
                xml_files.append(os.path.join(root, name))
    return xml_files


def main():
    """
    Point d'entrée du script :
    - collecte tous les fichiers XML,
    - lance Choco et ACE dessus,
    - génère summary.txt et summary.csv.
    """
    xml_files = collect_xml_files()
    print(f"\n Trouvé {len(xml_files)} fichiers XML à traiter.")

    summary_txt_path = os.path.join(RESULT_ROOT, "summary.txt")
    summary_csv_path = os.path.join(RESULT_ROOT, "summary.csv")

    all_rows = []

    with open(summary_txt_path, "w", encoding="utf-8") as txt:
        txt.write("===== Résumé détaillé : CHOCO + ACE =====\n\n")

        for xml_path in xml_files:
            for solver in ("choco", "ace"):
                row = run_solver(solver, xml_path)
                all_rows.append(row)

                # Écriture dans summary.txt version lisible detaillée
                txt.write(f"Instance : {row['instance']}\n")
                txt.write(f"Objectif : {row['fo']}\n")
                txt.write(f"Solveur  : {row['solver']}\n")
                txt.write(f"Status   : {row['status']}\n")
                txt.write(f"Temps(s) : {row['time_sec']}\n")
                txt.write(f"Objectif : {row['objective']}\n")
                txt.write(f"Log      : {row['log_path']}\n")

                if row["solution_lines"]:
                    txt.write("Solution :\n")
                    for line in row["solution_lines"]:
                        txt.write("    " + line + "\n")
                else:
                    txt.write("Solution : (aucune ligne v/o/s trouvée)\n")

                txt.write("\n" + "-" * 60 + "\n\n")

    # summary.csv : version "tableau csv" pour les scripts de stats
    with open(summary_csv_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["instance", "fo", "solver", "status", "time_sec",
                      "objective", "num_solutions", "log_path", "is_optimal"]

        writer = csv.DictWriter(csvfile, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        for row in all_rows:
            writer.writerow({
                "instance": row["instance"],
                "fo": row["fo"],
                "solver": row["solver"],
                "status": row["status"],
                "time_sec": row["time_sec"],
                "objective": row["objective"],
                "num_solutions": row["num_solutions"],
                # chemin du log relatif au dossier results
                "log_path": os.path.relpath(row["log_path"], start=RESULT_ROOT),
                "is_optimal": row["is_optimal"],
            })

    print(f"\n[OK] summary.txt généré dans : {summary_txt_path}")
    print(f"[OK] summary.csv généré dans : {summary_csv_path}")


if __name__ == "__main__":
    main()
