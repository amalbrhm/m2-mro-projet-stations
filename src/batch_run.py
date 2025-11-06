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

OBJ_RE  = re.compile(r"^Valeur de la fonction objectif\s*:\s*(.+)$", re.M)
EMET_RE = re.compile(r"^Émetteurs\s*:\s*(\[.*\])$", re.M)
RECEP_RE= re.compile(r"^Récepteurs\s*:\s*(\[.*\])$", re.M)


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


def norm_solver(name: str) -> str:
    n = (name or "").strip().lower()
    if n in {"choco", "abscon","ace"}:
        return n
    return "choco"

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
    solutions_found = extract_found_solutions_from_solver_logs(
    work_dir=str(Path(__file__).parent))
    
    # Summary
    with open(out_dir / "summary.txt", "w", encoding="utf-8", errors="replace") as f:
        f.write(f"instance      : {inst_name}\n")
        f.write(f"objective     : {fo_tag}\n")
        f.write(f"solver        : {solver}\n")
        f.write(f"status        : RET={proc.returncode}\n")
        f.write(f"elapsed_sec   : {elapsed:.3f}\n")
        f.write(f"objective_val : {obj_val}\n")
        if solutions_found is not None:
            f.write(f"solutions_found : {solutions_found}\n")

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
