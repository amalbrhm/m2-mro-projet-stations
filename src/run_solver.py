# run_solver.py
def main():
    import argparse
    from problem_io import load_problem_from_file
    from csp_model import build_xcsp_instance  # (et debug_solve_with_pycsp3 si tu veux)

    parser = argparse.ArgumentParser()
    parser.add_argument("data_path")
    parser.add_argument("--objective", "-o", type=int, choices=[1, 2, 3], default=3)
    parser.add_argument("--solver", default="choco")  # juste pour tagger le dossier de sortie
    parser.add_argument("--time_limit", type=int, default=60)
    parser.add_argument("--out", default="run")

    args = parser.parse_args()

    data = load_problem_from_file(args.data_path)

    solver_name = (args.solver or "choco").lower()
    file_name_for_xml = f"{args.out}_{solver_name}"

    xml_path = build_xcsp_instance(
        data=data,
        i=args.objective,
        file_name=file_name_for_xml,
    )
    print(f"[INFO] Instance générée pour {solver_name} : {xml_path}")

    # Si tu veux éventuellement déboguer avec PyCSP3:
    # if solver_name == "choco":
    #     from csp_model import debug_solve_with_pycsp3
    #     debug_solve_with_pycsp3(data, args.objective, solver_name, args.time_limit)

if __name__ == "__main__":
    main()
