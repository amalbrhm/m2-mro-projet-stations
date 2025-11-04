from typing import Tuple
from problem_io import ProblemData
import os

from pycsp3 import VarArray, abs, NValues, satisfy, minimize, Maximum, Minimum, compile, solve, clear
import os

def define_vars(data: ProblemData):
    n = len(data.stations)
    emeteur = VarArray(size=n, dom=[data.stations[i].e_dom for i in range(n)], id="e")
    recepteur = VarArray(size=n, dom=[data.stations[i].r_dom for i in range(n)], id="r")
    return emeteur, recepteur


def define_constraints(emeteur, recepteur, data):
    contraintes = []
    n = len(data.stations)

    # 1) delta intra-station
    contraintes += [abs(emeteur[j] - recepteur[j]) == data.stations[j].delta for j in range(n)]

    # 2) interférences (4 paires) avec dé-doublonnage
    seen_pairs = set()
    for interfer in data.interferences:
        i, j, dij = interfer.i, interfer.j, interfer.delta
        a, b = (i, j) if i <= j else (j, i)
        if (a, b) in seen_pairs:
            continue
        seen_pairs.add((a, b))
        contraintes += [
            abs(emeteur[i] - emeteur[j]) >= dij,
            abs(emeteur[i] - recepteur[j]) >= dij,
            abs(recepteur[i] - emeteur[j]) >= dij,
            abs(recepteur[i] - recepteur[j]) >= dij,
        ]

    # 3) liaisons bidirectionnelles (2 contraintes), dé-doublonnées
    seen_links = set()
    for (i, j) in data.links:
        a, b = (i, j) if i <= j else (j, i)
        if (a, b) in seen_links:
            continue
        seen_links.add((a, b))
        contraintes += [
            emeteur[i] == recepteur[j],
            emeteur[j] == recepteur[i],
        ]

    # 4) quota régional
    for rc in data.region_caps:
        idxs = [st.id for st in rc.listStations]
        vars_region = [emeteur[k] for k in idxs] + [recepteur[k] for k in idxs]
        contraintes += [NValues(vars_region) <= rc.limit]

    return contraintes


def functions_objs(emeteur, recepteur, i: int):
    if i == 1:
        print("fonction objectif 1 : minimiser le nombre total de fréquences distinctes utilisées")
        minimize(NValues(emeteur + recepteur))
    elif i == 2:
        print("fonction objectif 2 : minimiser la fréquence maximale utilisée")
        minimize(Maximum(emeteur + recepteur))
    else:
        print("fonction objectif 3 : minimiser l'écart bande (max - min)")
        minimize(Maximum(emeteur + recepteur) - Minimum(emeteur + recepteur))


def solve_problem(data, i: int, solver_name: str = "choco", time_limit: int = 60, file_name: str = "test"):
    clear()
    emeteur, recepteur = define_vars(data)
    satisfy(define_constraints(emeteur, recepteur, data))
    functions_objs(emeteur, recepteur, i)

    import os
    out_dir = os.path.join("run_solver_XMLs", file_name)
    os.makedirs(out_dir, exist_ok=True)
    compile(f"{out_dir}/instance_FO{i}.xml")
    print(f"Instance XCSP3 écrite : {out_dir}/instance_FO{i}.xml")

    solver_choice = (solver_name or "choco").lower()
    if solver_choice not in ("choco", "abscon"):
        print(f"[WARN] solver inconnu '{solver_choice}', bascule sur 'choco'")
        solver_choice = "choco"


    print(f"[DEBUG] solver={solver_choice}")

    # Try chosen solver; if pycsp3 rejects it, fall back to choco
    try:
        ok = solve(solver=solver_choice)
    except AssertionError:
        if solver_choice != "choco":
            print("[WARN] solveur non reconnu par pycsp3; bascule sur 'choco'")
            # recompute options for choco
            options = "-limitSolutions=1 -stat -seed=0" if not time_limit else f"-tl={time_limit * 1000} -limitSolutions=1 -stat -seed=0"
            print(f"[DEBUG] fallback solver=choco options='{options}'")
            ok = solve(solver="choco", options=options)
        else:
            raise

    ok = solve(solver="choco")  # sans options, OK
    if ok:
        from pycsp3 import values
        e_vals = values(emeteur)
        r_vals = values(recepteur)

        if i == 1:  # FO1 : nb de fréquences distinctes
            obj_val = len(set(e_vals + r_vals))
        elif i == 2:  # FO2 : fréquence max utilisée
            obj_val = max(e_vals + r_vals)
        else:  # FO3 : bande (max - min)
            all_vals = e_vals + r_vals
            obj_val = max(all_vals) - min(all_vals)

        print("\nSolution trouvée !\n")
        print("Valeur de la fonction objectif :", obj_val)
        print("Émetteurs :", e_vals)
        print("Récepteurs :", r_vals)
    else:
        print("Aucune solution trouvée.")

