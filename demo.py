"""
demo.py — démonstration rapide du projet d'attribution de fréquences radio.

Charge une petite instance (50 stations par défaut), construit le modèle COP
avec PyCSP3, le résout avec le solveur ACE (fourni avec PyCSP3) pour les trois
fonctions objectives, puis vérifie la solution trouvée contrainte par contrainte.

usage :
    python demo.py                                   # instance par défaut
    python demo.py donnees/donnees_cop/<instance>.json --time 30

Prérequis : pip install -r requirements.txt, et Java 11+ dans le PATH.
"""

import argparse
import os
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from pycsp3 import ACE, OPTIMUM, SAT, solve, values  # noqa: E402

from csp_model import build_model  # noqa: E402
from problem_io import ProblemData, load_problem_from_file  # noqa: E402

DEFAULT_INSTANCE = os.path.join(BASE_DIR, "donnees", "donnees_cop", "celar_50_7_10_5_0.800000_0.json")

OBJECTIVES = {
    1: "FO1 : nombre de fréquences distinctes",
    2: "FO2 : fréquence maximale",
    3: "FO3 : largeur de bande (max - min)",
}


def check_solution(data: ProblemData, e, r):
    """Vérifie une solution à la main et retourne la liste des violations."""
    errors = []
    for st in data.stations:
        i = st.id
        if e[i] not in st.e_dom or r[i] not in st.r_dom:
            errors.append(f"station {i} : valeur hors domaine")
        if abs(e[i] - r[i]) != st.delta:
            errors.append(f"station {i} : |e-r| = {abs(e[i] - r[i])} au lieu de {st.delta}")
    for it in data.interferences:
        for a, b in ((e[it.i], e[it.j]), (e[it.i], r[it.j]), (r[it.i], e[it.j]), (r[it.i], r[it.j])):
            if abs(a - b) < it.delta:
                errors.append(f"interférence {it.i}-{it.j} : écart {abs(a - b)} < {it.delta}")
    for i, j in data.links:
        if e[i] != r[j] or e[j] != r[i]:
            errors.append(f"liaison {i}-{j} non respectée")
    for rc in data.region_caps:
        used = {e[s.id] for s in rc.listStations} | {r[s.id] for s in rc.listStations}
        if len(used) > rc.limit:
            errors.append(f"région {rc.region} : {len(used)} fréquences > {rc.limit}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("instance", nargs="?", default=DEFAULT_INSTANCE, help="fichier JSON de l'instance")
    parser.add_argument("--time", type=int, default=30, help="temps limite par objectif, en secondes")
    args = parser.parse_args()

    data = load_problem_from_file(args.instance)
    print(f"Instance : {os.path.basename(args.instance)}")
    print(f"  {len(data.stations)} stations, {len(data.interferences)} interférences, "
          f"{len(data.links)} liaisons, {len(data.region_caps)} régions\n")

    rows = []
    for fo, label in OBJECTIVES.items():
        e, r = build_model(data, fo)
        t0 = time.time()
        status = solve(solver=ACE, options=f"-t={args.time}s")
        elapsed = time.time() - t0

        if status not in (SAT, OPTIMUM):
            rows.append((label, str(status), "-", "-", f"{elapsed:.1f}"))
            continue

        ev, rv = values(e), values(r)
        freqs = ev + rv
        objective = {1: len(set(freqs)), 2: max(freqs), 3: max(freqs) - min(freqs)}[fo]
        errors = check_solution(data, ev, rv)
        rows.append((label, str(status), str(objective), "oui" if not errors else f"NON ({len(errors)})",
                     f"{elapsed:.1f}"))

    print()
    header = ("Objectif", "Statut", "Valeur", "Solution valide", "Temps (s)")
    widths = [max(len(str(x)) for x in col) for col in zip(header, *rows)]
    for row in (header, tuple("-" * w for w in widths), *rows):
        print("  ".join(str(x).ljust(w) for x, w in zip(row, widths)))


if __name__ == "__main__":
    main()
