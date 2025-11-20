import json
from dataclasses import dataclass,field
from typing import List, Tuple, Optional, Set

# ============================
# Structures de données
# ============================
@dataclass
class Station:
    id: int                 # "num"
    region: int             # index de région
    delta: int              # "delta"
    e_dom: List[int]        # liste "emetteur"
    r_dom: List[int]        # liste "recepteur"

@dataclass
class Interference:
    i: int                  # x
    j: int                  # y
    delta: int              # Delta

@dataclass
class RegionCap:
    region: int             # index de la région
    limit: int              # quota n_region
    listStations : List[Station]=field(default_factory=list)
@dataclass
class ProblemData:
    stations: List[Station]
    interferences: List[Interference]
    links: List[Tuple[int, int]]
    region_caps: List[RegionCap]
    E: List[int]            # union de tous les domaines émetteurs
    R: List[int]            # union de tous les domaines récepteurs


# ============================
# Lecture
# ============================
def load_problem_from_file(path: str) -> ProblemData:
    """
    Lit un fichier JSON au format donné .
    - 'stations': liste d'objets {num, region, delta, emetteur:[], recepteur:[]}
    - 'regions':  tableau de quotas par index de région, ex: [13, 13, 12, ...]
    - 'interferences': liste d'objets {x, y, Delta}
    - 'liaisons':      liste d'objets {x, y}
    Retourne un ProblemData typé.
    """
    
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    region_caps_list: List[RegionCap] = []
    regions_raw = raw.get("regions")
    if isinstance(regions_raw, list):
        for idx, cap in enumerate(regions_raw):
            liststation=[]
            region_caps_list.append(RegionCap(region=int(idx), limit=int(cap),listStations=liststation))
    # ---- Stations
    stations_raw = raw.get("stations")
    if not stations_raw:
        raise ValueError("Clé 'stations' absente ou vide dans le JSON.")

    stations: List[Station] = []
    all_E: Set[int] = set()
    all_R: Set[int] = set()

    for s in stations_raw:
        sid = s.get("num")
        reg = s.get("region")
        delt = s.get("delta")
        e_dom = s.get("emetteur") or []
        r_dom = s.get("recepteur") or []

        if sid is None or reg is None or delt is None:
            raise ValueError(f"Station mal formée (num/region/delta manquants): {s}")

        # Cast/validation vers entier
        e_dom = [int(x) for x in e_dom]
        r_dom = [int(x) for x in r_dom]
        sta = Station(
            id=int(sid),
            region=int(reg),
            delta=int(delt),
            e_dom=e_dom,
            r_dom=r_dom
        )
        stations.append(sta)
        # if sta.region ==
        region_caps_list[sta.region].listStations.append(sta)
        all_E.update(e_dom)
        all_R.update(r_dom)

    # ---- Regions
    # JSON: "regions": [13, 13, 12, 15, 14, 14, 14]


    # ---- Interferences
    interfs: List[Interference] = []
    for e in raw.get("interferences", []):

        i = e.get("x")
        j = e.get("y")
        d = e.get("Delta", e.get("delta"))
        if i is None or j is None or d is None:
            raise ValueError(f"Interférence mal formée: {e}")
        interfs.append(Interference(i=int(i), j=int(j), delta=int(d)))

    # ---- Liaisons
    links: List[Tuple[int, int]] = []
    for l in raw.get("liaisons", []):
        xi = l.get("x")
        yj = l.get("y")
        if xi is None or yj is None:
            raise ValueError(f"Liaison mal formée: {l}")
        links.append((int(xi), int(yj)))

    # ---- Domaines globaux
    # == union des domaines par station.
    E = sorted(all_E)
    R = sorted(all_R)
    if not E or not R:
        raise ValueError("Domaines E/R vides: vérifie les listes 'emetteur'/'recepteur'.")

    return ProblemData(
        stations=stations,
        interferences=interfs,
        links=links,
        region_caps=region_caps_list,
        E=E,
        R=R
    )
