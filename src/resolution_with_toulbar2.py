"""lance toulbar2 sur tout les fichier wcsp genere et affiche les resultat trouver
"""


import subprocess
import os
# Nom du fichier WCSP
fichiers= os.listdir("file_wcsp")
fichier_wcsp= ["file_wcsp"+"/"+f for f in fichiers if os.path.isfile(os.path.join("file_wcsp", f))]


for file in fichier_wcsp:
    print(file)
    wcsp_file = fichier_wcsp

    # Commande toulbar2 + options
    cmd = ["toulbar2", wcsp_file, "-timer=600"]

    # Exécute la commande et affiche la sortie
    result = subprocess.run(cmd, text=True, capture_output=True)

    print("=== STDOUT ===")
    print(result.stdout)

    print("=== STDERR ===")
    print(result.stderr)