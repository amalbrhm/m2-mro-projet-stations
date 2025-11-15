# Projet CSP - Génération d'images avec DCGAN

**Groupe 20:**
- Amal BOURAHMA

## 📋 Description du Rapport

Ce projet implémente un **Deep Convolutional Generative Adversarial Network (DCGAN)** pour la génération d'images sur le dataset MNIST. 

Le rapport couvre :
- Architecture et concepts des GANs/DCGANs
- Processus d'entraînement du discriminateur et générateur
- Résultats et images générées
- Analyse comparative avec différentes configurations (epochs, batch-size, etc.)

Les modèles entraînés et images d'exemple sont sauvegardés dans le dossier `./outputs`.

## 📦 Installation

### Prérequis
- Python 3.8+
- pip

### Dépendances Obligatoires

```bash
pip install torch torchvision matplotlib pycsp3
```

Ou installer depuis `requirements.txt` :
```bash
pip install -r requirements.txt
```

### Configuration VS Code (Optionnel mais Recommandé)

1. **Ouvrir le projet:**
   - File > Open Folder > `c:\Users\AMAL\Desktop\M2 IA\Modélisation\projetCSP`

2. **Installer les extensions:**
   - Python (Microsoft)
   - Jupyter (Microsoft)

3. **Créer un environnement virtuel:**
   
   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   
   **Windows (cmd):**
   ```cmd
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

4. **Installer les dépendances:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Sélectionner l'interpréteur Python:**
   - Coin inférieur droit de VS Code > sélectionner `.venv`

## 🚀 Usage

### Option 1 : Exécuter le Script Python

```bash
python dcgans_mnist_start.py --epochs 10 --batch-size 64 --out_dir ./outputs
```

**Paramètres:**
- `--epochs` : nombre d'epochs d'entraînement (défaut: 10)
- `--batch-size` : taille des batches (défaut: 64)
- `--out_dir` : dossier de sortie pour modèles et images (défaut: ./outputs)

### Option 2 : Exécuter le Notebook Jupyter

1. Ouvrir `projetCSP (1).ipynb` dans VS Code
2. Utiliser les boutons "Run" pour exécuter les cellules
3. Les résultats s'affichent directement dans l'interface Jupyter

### Terminal intégré VS Code
```bash
Ctrl + `  # Ouvre le terminal
python dcgans_mnist_start.py --epochs 10 --batch-size 64 --out_dir ./outputs
```

## 📂 Structure des Données

Les données MNIST peuvent être placées à la racine du projet :

- `donnees.tar.gz` - Archive compressée des données
- `donnees_cop/` - Dossier données COP extraites
- `donnees_wcsp/` - Dossier données WCSP extraites

**Le notebook détecte automatiquement :**
- Extrait `donnees.tar.gz` s'il est présent
- Ou utilise les dossiers `donnees_cop` / `donnees_wcsp` s'ils existent

Exemple : placez les données dans `c:\Users\AMAL\Desktop\M2 IA\Modélisation\projetCSP` et exécutez la première cellule du notebook.

## 📁 Fichiers du Projet

- `dcgans_mnist_start.py` - Script autonome pour entraîner le DCGAN
- `projetCSP (1).ipynb` - Notebook Jupyter complet
- `requirements.txt` - Dépendances Python
- `./outputs/` - Dossier de sortie (modèles et images générées)