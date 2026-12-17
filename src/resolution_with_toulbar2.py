"""
resolution_with_toulbar2.py

Lance toulbar2 sur tous les fichiers .wcsp générés par generate_wcsp.py
(dossier generated_files_wcsp/) et affiche les résultats trouvés.

usage : python src/resolution_with_toulbar2.py [temps_limite_en_secondes]
"""

import os
import shutil
import subprocess
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WCSP_DIR = os.path.join(BASE_DIR, "generated_files_wcsp")


def main():
    time_limit = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    if shutil.which("toulbar2") is None:
        sys.exit("toulbar2 introuvable dans le PATH (voir https://github.com/toulbar2/toulbar2).")

    fichiers = sorted(
        os.path.join(WCSP_DIR, f) for f in os.listdir(WCSP_DIR) if f.endswith(".wcsp")
    )
    for wcsp_file in fichiers:
        print(f"\n>>> {os.path.basename(wcsp_file)}")
        cmd = ["toulbar2", wcsp_file, f"-timer={time_limit}"]
        result = subprocess.run(cmd, text=True, capture_output=True)

        print("=== STDOUT ===")
        print(result.stdout)
        if result.stderr:
            print("=== STDERR ===")
            print(result.stderr)


if __name__ == "__main__":
    main()
