"""
export_web_data.py

Résout des instances avec ACE (via PyCSP3) pour les trois fonctions objectives
et exporte, pour l'interface web (docs/), un fichier JSON par instance contenant
les données du problème et les solutions trouvées.

usage : python src/export_web_data.py [--time 30] [instance.json ...]
Par défaut : toutes les instances de 50 et 150 stations de donnees/donnees_cop/.
"""

import argparse
import glob
import json
import os
import time

from pycsp3 import ACE, OPTIMUM, SAT, solve, values

from csp_model import build_model
from problem_io import load_problem_from_file

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(BASE_DIR, "docs", "data")


def export_instance(path: str, time_limit: int) -> dict:
    data = load_problem_from_file(path)
    name = os.path.splitext(os.path.basename(path))[0]
    out = {
        "name": name,
        "stations": [
            {"id": s.id, "region": s.region, "delta": s.delta, "e_dom": s.e_dom, "r_dom": s.r_dom}
            for s in data.stations
        ],
        "interferences": [{"i": it.i, "j": it.j, "delta": it.delta} for it in data.interferences],
        "links": [list(l) for l in data.links],
        "regions": [rc.limit for rc in data.region_caps],
        "solutions": {},
    }
    for fo in (1, 2, 3):
        e, r = build_model(data, fo)
        t0 = time.time()
        status = solve(solver=ACE, options=f"-t={time_limit}s")
        elapsed = round(time.time() - t0, 2)
        if status in (SAT, OPTIMUM):
            out["solutions"][f"FO{fo}"] = {
                "status": str(status),
                "time_sec": elapsed,
                "e": values(e),
                "r": values(r),
            }
        print(f"{name} FO{fo} : {status} ({elapsed} s)")
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("instances", nargs="*")
    parser.add_argument("--time", type=int, default=30)
    args = parser.parse_args()

    instances = args.instances or sorted(
        glob.glob(os.path.join(BASE_DIR, "donnees", "donnees_cop", "celar_50_*.json"))
        + glob.glob(os.path.join(BASE_DIR, "donnees", "donnees_cop", "celar_150_*.json"))
    )
    os.makedirs(OUT_DIR, exist_ok=True)
    index = []
    for path in instances:
        out = export_instance(path, args.time)
        with open(os.path.join(OUT_DIR, out["name"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(out, f, separators=(",", ":"))
        index.append({"name": out["name"], "n": len(out["stations"])})
    index.sort(key=lambda x: (x["n"], x["name"]))
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, indent=1)


if __name__ == "__main__":
    main()
