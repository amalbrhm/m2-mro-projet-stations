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


def build_xcsp_instance(data: ProblemData, i: int, file_name: str) -> str:
    """
    Construit le modèle PyCSP3 pour l'objectif i, et écrit l'instance XCSP3 sur disque.
    Ne lance PAS de résolution.
    Retourne le chemin du fichier XML généré.
    """
    clear()
    emeteur, recepteur = define_vars(data)
    satisfy(define_constraints(emeteur, recepteur, data))
    functions_objs(emeteur, recepteur, i)

    out_dir = file_name
    os.makedirs(out_dir, exist_ok=True)
    xml_path = os.path.join(out_dir, f"instance_FO{i}.xml")
    compile(xml_path)
    print(f"Instance XCSP3 écrite : {xml_path}")
    return xml_path


# fonction de DEBUG pour tester PyCSP3 en interne
def debug_solve_with_pycsp3(data: ProblemData, i: int, solver_name: str = "choco", time_limit: int = 60):
    clear()
    emeteur, recepteur = define_vars(data)
    satisfy(define_constraints(emeteur, recepteur, data))
    functions_objs(emeteur, recepteur, i)

    solver_choice = (solver_name or "choco").lower()
    options = f"-tl={time_limit * 1000} -limitSolutions=1 -stat -seed=0"

    from pycsp3 import values
    ok = solve(solver=solver_choice, options=options)
    if ok:
        e_vals = values(emeteur)
        r_vals = values(recepteur)
        if i == 1:
            obj_val = len(set(e_vals + r_vals))
        elif i == 2:
            obj_val = max(e_vals + r_vals)
        else:
            all_vals = e_vals + r_vals
            obj_val = max(all_vals) - min(all_vals)
        print("DEBUG – solution PyCSP3 :")
        print("FO =", obj_val)
        print("E =", e_vals)
        print("R =", r_vals)
    else:
        print("DEBUG – aucune solution trouvée par PyCSP3.")

# exemple d'utilisation de la fonction de debug
