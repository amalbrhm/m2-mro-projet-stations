# TODO : Rajoutez vos noms

Groupe 20 :
 
-Amal BOURAHMA

Migration Notebook -> Script
- dcgans_mnist_start.py : script autonome pour entraîner un DCGAN fully-connected sur MNIST.
Usage :
1. Installer dépendances : pip install torch torchvision matplotlib pycsp3
2. Lancer : python dcgans_mnist_start.py --epochs 10 --batch-size 64 --out_dir ./outputs
Les modèles et images d'exemple seront sauvegardés dans --out_dir.

Ouvrir le projet dans VS Code
- Ouvrez VS Code et faites "File > Open Folder" sur le dossier `c:\Users\AMAL\Desktop\M2 IA\Modélisation\projetCSP`.
- Installez les extensions recommandées : "Python" (Microsoft), "Jupyter" (Microsoft).
- Créez un environnement virtuel :
  - Windows (PowerShell) : python -m venv .venv ; .\.venv\Scripts\Activate.ps1
  - Windows (cmd) : python -m venv .venv ; .\.venv\Scripts\activate
- Installez les dépendances : pip install -r requirements.txt
  (si vous n'avez pas de requirements.txt : pip install torch torchvision matplotlib pycsp3)
- Pour lancer le notebook : ouvrez `projetCSP (1).ipynb` dans l'éditeur Jupyter de VS Code et utilisez les boutons "Run" pour exécuter les cellules.
- Pour exécuter le script : ouvrez un terminal intégré (Ctrl+`) et lancez :
  python dcgans_mnist_start.py --epochs 10 --batch-size 64 --out_dir ./outputs

Données dans le projet
- Emplacements possibles des données (à la racine du projet) :
  - donnees.tar.gz         (archive contenant les dossiers ci-dessous)
  - donnees_cop/           (données COP extraites)
  - donnees_wcsp/          (données WCSP extraites)
- Le notebook `projetCSP (1).ipynb` contient une cellule (au début) qui détecte automatiquement la racine du projet et :
  - extrait `donnees.tar.gz` si présent,
  - ou liste les dossiers `donnees_cop` / `donnees_wcsp` s'ils existent.
- Exemple : placez `donnees.tar.gz` ou les dossiers `donnees_cop`/`donnees_wcsp` dans :
  `c:\Users\AMAL\Desktop\M2 IA\Modélisation\projetCSP`
  puis ouvrez le notebook dans VS Code et exécutez la première cellule.

Conseils pour config VS Code (optionnel)
- Vous pouvez ajouter un dossier `.vscode` localement et y créer `launch.json` / `tasks.json` pour automatiser exécution/debug.
- Activez l'interpréteur Python de l'extension (coin inférieur droit) sur `.venv`.