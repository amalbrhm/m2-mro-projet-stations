from typing import Tuple
from problem_io import ProblemData
import os

from pycsp3 import VarArray, abs, NValues, satisfy, minimize, Maximum, Minimum, compile, solve, clear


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


def solve_problem(data: ProblemData, i: int, solver_name: str = "choco", time_limit: int = 20, file_name: str = "test"):
    """
    Crée le modèle pycsp3, compile l'instance XCSP3 et lance le solveur.
    """
    clear()
    emeteur, recepteur = define_vars(data)
    constraints = define_constraints(emeteur, recepteur, data)
    satisfy(constraints)
    functions_objs(emeteur, recepteur, i)

    out_dir = os.path.join("../solutions_XCSP/", file_name)
    os.makedirs(out_dir, exist_ok=True)
    compile(f"{out_dir}/instance_FO{i}.xml")
    print(f"Instance XCSP3 écrite : {out_dir}/instance_FO{i}.xml")

    options = f"-tl={time_limit * 1000} -limitSolutions=1 -showSolutions=1"
    ok = solve(solver=solver_name, options=options)
    if ok:
        print("\n✅ Solution trouvée !\n")
        try:
            from pycsp3 import objective, values
            print("Valeur de la fonction objectif :", objective())
            print("Émetteurs :", values(emeteur))
            print("Récepteurs :", values(recepteur))
        except Exception:
            pass
    else:
        print("❌ Aucune solution trouvée.")
