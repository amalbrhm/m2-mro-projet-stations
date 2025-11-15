'''# batch_run.py usage : 
# python batch_run.py --data_dir ../donnees/donnees_cop --solver ace/choco/abscon --time 300 # arret au bout de 5 minutes par instance
# python batch_run.py --data_dir ../donnees/donnees_cop --solver ace/choco/abscon --time 600 # arret au bout de 10 minutes par instance
'''
import argparse
import os
import re
import subprocess
import time
from pathlib import Path
import os, re, glob, csv, time
from pathlib import Path


OBJ_RE  = re.compile(r"^Valeur de la fonction objectif\s*:\s*(.+)$", re.M)
EMET_RE = re.compile(r"^Émetteurs\s*:\s*(\[.*\])$", re.M)
RECEP_RE= re.compile(r"^Récepteurs\s*:\s*(\[.*\])$", re.M)



def norm_solver(name: str) -> str:
    n = (name or "").strip().lower()
    if n in {"choco", "abscon","ace"}:
        return n
    return "choco"
def extract_found_solutions_from_solver_logs(work_dir: str) -> int | None:
    # cherche "FOUND SOLUTIONS <N>" dans les logs générés par PyCSP3
    patt = re.compile(r"\bFOUND SOLUTIONS\s+(\d+)\b")
    # quelques variantes utiles (AbsCon et autres)
    patt2 = re.compile(r"\bsolutions?\s*:\s*(\d+)\b", re.I)
    patt3 = re.compile(r"\bNUMBER OF SOLUTIONS\s*[:=]\s*(\d+)\b", re.I)

    candidates = sorted(
        glob.glob(os.path.join(work_dir, "solver_*.log")),
        key=os.path.getmtime, reverse=True
    )
    for path in candidates[:20]:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
            for rgx in (patt, patt2, patt3):
                m = rgx.search(txt)
                if m:
                    return int(m.group(1))
        except Exception:
            pass
    return None

SOLVER_PATTERNS = {
    # lignes possibles chez Choco / AbsCon (on couvre plusieurs variantes)
    "found_solutions": [
        re.compile(r"\bFOUND SOLUTIONS\s+(\d+)\b", re.I),
        re.compile(r"\bNUMBER OF SOLUTIONS\s*[:=]\s*(\d+)\b", re.I),
        re.compile(r"\bsolutions?\s*[:=]\s*(\d+)\b", re.I),
    ],
    "objective_value": [
        re.compile(r"\bOBJECTIVE VALUE\s+(-?\d+(?:\.\d+)?)\b", re.I),
        re.compile(r"\bBEST(?:\s+BOUND)?\s*[:=]\s*(-?\d+(?:\.\d+)?)\b", re.I),
    ],
    "optimum_found": [
        re.compile(r"\bOPTIMUM FOUND\b", re.I),
        re.compile(r"\bOPTIMAL\b", re.I),
    ],
    "status": [
        re.compile(r"^\s*s\s+(\w+)", re.M),  # ex: "s SATISFIABLE", "s UNSATISFIABLE"
    ],
    "time_sec": [
        re.compile(r"\bTime\s*[:=]\s*([0-9]+(?:\.[0-9]+)?)\s*s\b", re.I),
    ],
    "nodes": [
        re.compile(r"\bNodes\s*[:=]\s*([0-9]+)\b", re.I),
    ],
    "backtracks": [
        re.compile(r"\bBacktracks\s*[:=]\s*([0-9]+)\b", re.I),
    ],
    "memory_mb": [
        re.compile(r"\bMemory (?:used|usage)\s*[:=]\s*([0-9]+)\s*MB\b", re.I),
    ],
    "version": [
        re.compile(r"\bChoco Solver version\s+([0-9.]+)", re.I),
        re.compile(r"\bAbsCon\b.*?version\s*([0-9.]+)", re.I),
    ],
}

def _first_match(text: str, patterns: list[re.Pattern]):
    for rgx in patterns:
        m = rgx.search(text)
        if m:
            return m.group(1) if m.groups() else True
    return None

def parse_solver_text(text: str) -> dict:
    """Parse le texte d'un solver_*.log et renvoie un dict de stats."""
    stats = {}
    stats["found_solutions"] = _first_match(text, SOLVER_PATTERNS["found_solutions"])
    stats["objective_value_solver"] = _first_match(text, SOLVER_PATTERNS["objective_value"])
    stats["optimum_found"] = bool(_first_match(text, SOLVER_PATTERNS["optimum_found"]))
    stats["status_solver"] = _first_match(text, SOLVER_PATTERNS["status"])
    stats["time_solver_sec"] = _first_match(text, SOLVER_PATTERNS["time_sec"])
    stats["nodes"] = _first_match(text, SOLVER_PATTERNS["nodes"])
    stats["backtracks"] = _first_match(text, SOLVER_PATTERNS["backtracks"])
    stats["memory_mb"] = _first_match(text, SOLVER_PATTERNS["memory_mb"])
    stats["solver_version"] = _first_match(text, SOLVER_PATTERNS["version"])
    # cast types
    for k in ("found_solutions", "nodes", "backtracks"):
        if stats[k] is not None:
            try: stats[k] = int(stats[k])
            except: pass
    for k in ("objective_value_solver", "time_solver_sec", "memory_mb"):
        if stats[k] is not None:
            try: stats[k] = float(stats[k])
            except: pass
    return stats

def extract_stats_from_solver_logs(since_ts: float, work_dir: str, scan=30) -> dict:
    """Regarde les solver_*.log modifiés après since_ts-1s et renvoie la 1re occurrence avec stats valides."""
    candidates = sorted(
        glob.glob(os.path.join(work_dir, "solver_*.log")),
        key=os.path.getmtime, reverse=True
    )
    for path in candidates[:scan]:
        try:
            mtime = os.path.getmtime(path)
            if mtime + 1.0 < since_ts:
                continue  # ancien log
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
            stats = parse_solver_text(txt)
            # heuristique: s'il y a au moins une info clé, on prend
            if any(stats.get(k) is not None for k in ("found_solutions", "objective_value_solver", "status_solver")):
                stats["solver_log_path"] = path
                return stats
        except Exception:
            continue
    return {}


def run_one(instance_path: str, objective: int, solver: str, time_limit: int, base_out_dir: Path):
    """Lance run_solver.py pour (instance, obj, solver) et écrit les logs sous:
       solutions_XCSP/<instance_sans_ext>/<SOLVER>/FO<obj>/solve.log, solve.err.log, summary.txt
    """
    inst_name = Path(instance_path).stem        # ex: a
    solver_tag = solver.upper()                 # ex: CHOCO, ABSCON
    fo_tag = f"FO{objective}"

    # Dossiers de sortie
    out_dir = base_out_dir / inst_name / solver_tag / fo_tag
    out_dir.mkdir(parents=True, exist_ok=True)

    # On veut aussi un identifiant "out" lisible par run_solver pour nommer les XML
    out_label = f"{inst_name}_{fo_tag}"

    cmd = [
        "python", "run_solver.py",
        instance_path,
        "--objective", str(objective),
        "--solver", solver,
        "--time_limit", str(time_limit),
        "--out", out_label
    ]

    t0 = time.time()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(Path(__file__).parent),  # exécuter depuis src si batch_run.py est là
            timeout=time_limit + 30          # petite marge
        )
    except Exception as e:
        # Echec “gros” (timeout subprocess, etc.)
        with open(out_dir / "solve.err.log", "w", encoding="utf-8", errors="replace") as f:
            f.write(f"[ERROR] Subprocess failure: {e}\n")
        with open(out_dir / "summary.txt", "w", encoding="utf-8", errors="replace") as f:
            f.write(f"instance      : {inst_name}\n")
            f.write(f"objective     : {fo_tag}\n")
            f.write(f"solver        : {solver}\n")
            f.write(f"status        : RET=?\n")
            f.write(f"elapsed_sec   : {time.time()-t0:.3f}\n")
            f.write(f"objective_val : \n")
        return

    elapsed = time.time() - t0

    # Sauvegarde des logs bruts
    (out_dir / "solve.log").write_text(proc.stdout or "", encoding="utf-8", errors="replace")
    (out_dir / "solve.err.log").write_text(proc.stderr or "", encoding="utf-8", errors="replace")

    # Parsing simple
    
    stdout = proc.stdout or ""
    m_obj = OBJ_RE.search(stdout)
    obj_val = m_obj.group(1).strip() if m_obj else ""
    # Stats solveur depuis solver_*.log (ceux que PyCSP3 génère)
    stats = extract_stats_from_solver_logs(
        since_ts=t0,
        work_dir=str(Path(__file__).parent)  # là où sont créés les solver_*.log
    )

    # Récup côté batch
    found_solutions = stats.get("found_solutions")
    objective_value_solver = stats.get("objective_value_solver")
    optimum_found = stats.get("optimum_found")
    status_solver = stats.get("status_solver")
    time_solver_sec = stats.get("time_solver_sec")
    nodes = stats.get("nodes")
    backtracks = stats.get("backtracks")
    memory_mb = stats.get("memory_mb")
    solver_version = stats.get("solver_version")
    solver_log_path = stats.get("solver_log_path")

    
    # Summary
    with open(out_dir / "summary.txt", "w", encoding="utf-8", errors="replace") as f:
        f.write(f"instance      : {inst_name}\n")
        f.write(f"objective     : {fo_tag}\n")
        f.write(f"solver        : {solver}\n")
        f.write(f"status        : RET={proc.returncode}\n")
        f.write(f"elapsed_sec   : {elapsed:.3f}\n")
        f.write(f"objective_val : {obj_val}\n")
        if found_solutions is not None:
            f.write(f"solutions_found : {found_solutions}\n")
        if objective_value_solver is not None:
            f.write(f"objective_val_solver : {objective_value_solver}\n")
        if optimum_found is not None:
            f.write(f"optimum_found : {optimum_found}\n")
        if status_solver:
            f.write(f"status_solver : {status_solver}\n")
        if time_solver_sec is not None:
            f.write(f"time_solver_sec : {time_solver_sec}\n")
        if nodes is not None:
            f.write(f"nodes : {nodes}\n")
        if backtracks is not None:
            f.write(f"backtracks : {backtracks}\n")
        if memory_mb is not None:
            f.write(f"memory_mb : {memory_mb}\n")
        if solver_version:
            f.write(f"solver_version : {solver_version}\n")
        if solver_log_path:
            f.write(f"solver_log : {solver_log_path}\n")
            
    # CSV global (une ligne par (instance, solver, FO))
    csv_path = base_out_dir / "results.csv"
    row = {
        "instance": inst_name,
        "solver": solver,
        "objective": fo_tag,
        "retcode": proc.returncode,
        "elapsed_batch_sec": round(elapsed, 3),
        "objective_val": obj_val or "",
        "solutions_found": found_solutions if found_solutions is not None else "",
        "objective_val_solver": objective_value_solver if objective_value_solver is not None else "",
        "optimum_found": optimum_found if optimum_found is not None else "",
        "status_solver": status_solver or "",
        "time_solver_sec": time_solver_sec if time_solver_sec is not None else "",
        "nodes": nodes if nodes is not None else "",
        "backtracks": backtracks if backtracks is not None else "",
        "memory_mb": memory_mb if memory_mb is not None else "",
        "solver_version": solver_version or "",
        "solver_log": solver_log_path or "",
    }
    write_header = not csv_path.exists()
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if write_header:
            w.writeheader()
        w.writerow(row)



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="../donnees", help="Dossier contenant les JSON")
    parser.add_argument("--solvers", default="choco", help="Liste de solveurs, ex: choco,abscon,ace")
    parser.add_argument("--objectives", default="1,2,3", help="Liste d'objectifs FO, ex: 1,3")
    parser.add_argument("--time_limit", type=int, default=60)
    parser.add_argument("--out_root", default="solutions_XCSP")
    args = parser.parse_args()

    base_out_dir = Path(args.out_root)
    base_out_dir.mkdir(parents=True, exist_ok=True)

    solvers = [norm_solver(s) for s in args.solvers.split(",") if s.strip()]
    objectives = [int(x) for x in args.objectives.split(",") if x.strip()]

    data_dir = Path(args.data_dir)
    jsons = sorted([str(p) for p in data_dir.glob("*.json")])

    if not jsons:
        print("[WARN] Aucun .json trouvé dans", data_dir)
        return

    for inst in jsons:
        for solver in solvers:
            for obj in objectives:
                print(f"[RUN] {Path(inst).name} | {solver.upper()} | FO{obj}")
                run_one(inst, obj, solver, args.time_limit, base_out_dir)

if __name__ == "__main__":
    main()
