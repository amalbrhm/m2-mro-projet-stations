import json
from dataclasses import dataclass, field
from typing import List, Tuple, Set

@dataclass
class Station:
    id: int
    region: int
    delta: int
    e_dom: List[int]
    r_dom: List[int]

@dataclass
class Interference:
    i: int
    j: int
    delta: int

@dataclass
class RegionCap:
    region: int
    limit: int
    listStations: List[Station] = field(default_factory=list)

@dataclass
class ProblemData:
    stations: List[Station]
    interferences: List[Interference]
    links: List[Tuple[int, int]]
    region_caps: List[RegionCap]
    E: List[int]
    R: List[int]

def load_problem_from_file(path: str) -> ProblemData:
    """Lit un fichier JSON et retourne un ProblemData (mêmes champs que le notebook)."""
    with open("../donnees/" + path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    region_caps_list: List[RegionCap] = []
    regions_raw = raw.get("regions", [])
    if isinstance(regions_raw, list):
        for idx, cap in enumerate(regions_raw):
            region_caps_list.append(RegionCap(region=int(idx), limit=int(cap), listStations=[]))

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

        e_dom = [int(x) for x in e_dom]
        r_dom = [int(x) for x in r_dom]
        sta = Station(id=int(sid), region=int(reg), delta=int(delt), e_dom=e_dom, r_dom=r_dom)
        stations.append(sta)
        region_caps_list[sta.region].listStations.append(sta)
        all_E.update(e_dom)
        all_R.update(r_dom)

    interfs = []
    for e in raw.get("interferences", []):
        i = e.get("x")
        j = e.get("y")
        d = e.get("Delta", e.get("delta"))
        if i is None or j is None or d is None:
            raise ValueError(f"Interférence mal formée: {e}")
        interfs.append(Interference(i=int(i), j=int(j), delta=int(d)))

    links = []
    for l in raw.get("liaisons", []):
        xi = l.get("x")
        yj = l.get("y")
        if xi is None or yj is None:
            raise ValueError(f"Liaison mal formée: {l}")
        links.append((int(xi), int(yj)))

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
