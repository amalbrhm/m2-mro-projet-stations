# example_generate_xml.py

import os
from problem_io import load_problem_from_file
from csp_model import build_xcsp_instance


def generate_one_instance(json_path: str, objective: int):
    base = os.path.basename(json_path)           
    inst_name = os.path.splitext(base)[0]        

    # chemin de sortie pour cette instance
    output_dir = os.path.join("generated_files_cop","XML_files", inst_name)

    print(f"\n=== Génération XML pour instance {inst_name}, FO{objective} ===")

    # charger données
    data = load_problem_from_file(json_path)

    # générer XML
    xml_path = build_xcsp_instance(
        data=data,
        i=objective,
        file_name=output_dir
    )

    print(f"[OK] XML généré : {xml_path}")
    return xml_path


def generate_all_from_directory(directory: str):
    """
    Génère XML pour toutes les instances JSON du dossier `directory`
    et pour FO1, FO2, FO3.
    """
    directory = os.path.abspath(directory)

    print(f"\n Parcours du dossier : {directory}")

    for filename in os.listdir(directory):
        if not filename.endswith(".json"):
            continue  # ignorer autres fichiers

        json_path = os.path.join(directory, filename)

        # Génération pour FO1, FO2, FO3
        for objective in [1, 2, 3]:
            generate_one_instance(json_path, objective)


if __name__ == "__main__":
    # génére toutes les instances du dossier donnees_cop
    # il faut le lancer depuis /projetCSP avec la commande : python src/generate_xmls.py 
    generate_all_from_directory("../projetCSP/donnees/donnees_cop")
