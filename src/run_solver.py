import argparse
from problem_io import load_problem_from_file
from csp_model import solve_problem

def parse_args():
    parser = argparse.ArgumentParser(description="Lancer le solveur XCSP3 pour le projet CSP")
    parser.add_argument("input_json", help="Fichier JSON du problème (format attendu par load_problem_from_file)")
    parser.add_argument("--objective", "-o", type=int, choices=[1,2,3], default=3, help="Choix de la fonction objectif (1/2/3)")
    parser.add_argument("--solver", "-s", type=str, default="choco", help="Nom du solveur (passé à pycsp3.solve)")
    parser.add_argument("--time_limit", "-t", type=int, default=60, help="Limite temporelle en secondes")
    parser.add_argument("--out", "-f", type=str, default="test", help="Nom du dossier de sortie dans solutions_XCSP")
    return parser.parse_args()

def main():
    args = parse_args()
    data = load_problem_from_file(args.input_json)
    solve_problem(data, i=args.objective, solver_name=args.solver, time_limit=args.time_limit, file_name=args.out)

if __name__ == "__main__":
    main()
