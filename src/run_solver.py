


def main():
    import argparse, os, time
    from problem_io import load_problem_from_file
    from csp_model import solve_problem

    parser = argparse.ArgumentParser()
    parser.add_argument("data_path")
    parser.add_argument("--objective", "-o", type=int, choices=[1, 2, 3], default=3)
    parser.add_argument("--solver", default="choco")
    parser.add_argument("--time_limit", type=int, default=60)
    parser.add_argument("--out", default="run")

    args = parser.parse_args()

    data = load_problem_from_file(args.data_path)

    # nom “propre” du solveur
    solver_name = (args.solver or "choco").lower()

    # on passe un nom de fichier incluant le solveur pour les XML
    file_name_for_xml = f"{args.out}_{solver_name}"

    solve_problem(
        data=data,
        i=args.objective,
        solver_name=solver_name,
        time_limit=args.time_limit,
        file_name=file_name_for_xml,   # <-- important : suffixe solveur
    )

if __name__ == "__main__":
    main()