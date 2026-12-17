"""
generate_xmls.py

Script pour générer les fichiers XCSP3 (XML) à partir des fichiers JSON de données.


- on lit un fichier JSON avec `load_problem_from_file`,
- on construit le modèle COP avec `build_xcsp_instance` (`csp_model.py`),
- on écrit le XML dans generated_files_cop/XML_files/<instance>/instance_FOi.xml

Ce script sert à préparer les données pour `run_xml_solvers.py`.
"""

import os
from problem_io import load_problem_from_file
from csp_model import build_xcsp_instance

# Racine du projet (dossier parent de src/), pour lancer le script depuis n'importe où
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def generate_one_instance(json_path: str, objective: int):
    """
    Génère un fichier XML XCSP3 pour une instance donnée et une FO donnée.

    json_path : chemin du fichier JSON
    objective : 1, 2 ou 3 (FO1, FO2 ou FO3)
    """
    base = os.path.basename(json_path)
    inst_name = os.path.splitext(base)[0]

    # chemin de sortie pour cette instance
    output_dir = os.path.join(BASE_DIR, "generated_files_cop", "XML_files", inst_name)

    print(f"\n=== Génération XML pour instance {inst_name}, FO{objective} ===")

    # charger données
    data = load_problem_from_file(json_path)

    # générer XML via csp_model.build_xcsp_instance
    xml_path = build_xcsp_instance(
        data=data,
        i=objective,
        file_name=output_dir
    )

    print(f"[OK] XML généré : {xml_path}")
    return xml_path


def generate_all_from_directory(directory: str):
    """
    Génère les fichiers XML pour toutes les instances JSON du dossier `directory`
    et pour les trois fonctions objectives FO1, FO2, FO3.
    """
    directory = os.path.abspath(directory)

    print(f"\n Parcours du dossier : {directory}")

    for filename in os.listdir(directory):
        if not filename.endswith(".json"):
            continue  # ignorer les autres fichiers

        json_path = os.path.join(directory, filename)

        # Génération pour FO1, FO2, FO3
        for objective in [1, 2, 3]:
            generate_one_instance(json_path, objective)


if __name__ == "__main__":
    # à lancer depuis la racine du projet : python src/generate_xmls.py
    # Ici, on génère tous les XML pour les instances COP.
    generate_all_from_directory(os.path.join(BASE_DIR, "donnees", "donnees_cop"))
