
# Projet partie COP – Attribution de fréquences radio

Ce projet est réalisé dans le cadre du module **Modélisation & Programmation par Contraintes** du Master IAAA (Aix-Marseille Université).  
L’objectif est de modéliser et résoudre un problème d’attribution de fréquences radio en utilisant :

- **PyCSP3** pour la modélisation et la génération d’instances XCSP3 (XML),
- les solveurs **Choco** et **ACE** (Java),
- des scripts Python pour automatiser les expériences et l’analyse statistique.

---

#  1. Organisation du projet

```
projetCSP/
│
├── donnees/
|   ├──donnees_wcsp/         # JSON du problème CSPV
│   └── donnees_cop/         # JSON du problème COP
│
├── src/
│   ├── problem_io.py        # Lecture JSON → ProblemData
│   ├── csp_model.py         # Modélisation COP (PyCSP3)
│   ├── generate_xmls.py     # Génération des fichiers XCSP3
│   ├── run_xml_solvers.py   # Exécution Choco & ACE
│   ├── stats.py             # Analyse statistique
|   ├── generate_wcsp.py        # genere les fichier .wcsp
|   ├── resolution_with_toulbar2.py # Execution toulbar2 sur tout les fichier wcsp generer
│
│
│
├── generated_files_wcsp      # contient les fichiers wcsp générés depuis les JSON
│
│
│
│
└── generated_files_cop/
    ├── XML_files/           # XML générés depuis les JSON
    └── resolutions_files/
        ├── logs/            # logs/sorties solveurs
        └── results/
            ├── summary.txt             # Résumé des résultats détaillé
            ├── summary.csv             # Résumé des résultats (CSV)
            ├── stats_means.csv         # Analyse statistique des temps
            ├── mean_times_all.png      # Graphique temps moyens
            └── mean_times_optimal.png  # Graphique temps optimaux
```

---

#  2. Installation

## 2.1. Python

Créer un environnement :

```bash
python -m venv venv
source venv/bin/activate      # Linux / Mac
venv\Scripts\activate         # Windows
```

Installer les dépendances :

```bash
pip install pycsp3 matplotlib
```

## 2.2. Java

Les solveurs Choco et ACE nécessitent Java :

```bash
java -version
```

→ Java 11+ recommandé.

## 2.3. Solveurs Choco & ACE

### Choco (XCSP3)

Téléchargement :  
https://github.com/xcsp3team/pycsp3/tree/master/pycsp3/solvers/choco

Chemin utilisé dans le projet :

```
C:/solveurs/choco/choco-parsers-4.10.15-beta.jar
```

À modifier dans `src/run_xml_solvers.py` :

```python
CHOCO_JAR = r"C:\solveurs\choco\choco-parsers-4.10.15-beta.jar"
```

### ACE

Dépôt :  
https://github.com/xcsp3team/pycsp3/tree/master/pycsp3/solvers/ace

Chemin utilisé :

```
C:/solveurs/ace/ACE-2.5.jar
```

À modifier dans `src/run_xml_solvers.py` :

```python
ACE_JAR = r"C:\solveurs\ace\ACE-2.5.jar"
```

---

### Toulbar2 
Dépôt :  
https://github.com/toulbar2/toulbar2

Installer les dépendances :
 ```bash
 pip install toulbar2 
```
---

# 3. Données (JSON)

Les données du problème COP sont dans :

```
donnees/donnees_cop/
```

Structure JSON :
- stations (domaines, delta, région)
- interférences
- liaisons bidirectionnelles
- capacités régionales

Lecture assurée par :

```
problem_io.load_problem_from_file()
```

---

#  4. Modélisation (csp_model.py)

Variables :
- `e[i]` : fréquence émetteur station *i*
- `r[i]` : fréquence récepteur station *i*

Contraintes :
1. `|e[i] - r[i]| = delta_i`  
2. Interférences (4 combinaisons)
3. Liaisons bidirectionnelles
4. Fréquences distinctes ≤ capacité régionale

Objectifs :
- **FO1** : minimiser le nombre total de fréquences distinctes  
- **FO2** : minimiser la fréquence maximale  
- **FO3** : minimiser `max(freq) - min(freq)`

Génération XCSP3 :

```python
build_xcsp_instance(data, objective, out_dir)
```

---

#  5. Pipeline d’exécution (scripts principaux) pour COP

##  Étape 1 — Générer les XML

Depuis `src/` :

```bash
python generate_xmls.py
```

Cela génère pour chaque instance :

```
generated_files_cop/XML_files/<instance>/instance_FO1.xml
generated_files_cop/XML_files/<instance>/instance_FO2.xml
generated_files_cop/XML_files/<instance>/instance_FO3.xml
```

---

## Étape 2 — Lancer Choco & ACE

```bash
python run_xml_solvers.py
```

Sorties principales :

```
generated_files_cop/resolutions_files/results/summary.txt
generated_files_cop/resolutions_files/results/summary.csv
```

Les logs complets des solveurs sont dans :

```
generated_files_cop/resolutions_files/logs/
```

---

##  Étape 3 — Analyse statistique

```bash
python stats.py
```

Cela génère :
- `stats_means.csv`
- `mean_times_all.png`
- `mean_times_optimal.png`

Ces résultats correspondent à l’analyse du rapport (comparaison ACE vs Choco).

---


#   5. Pipeline d’exécution (scripts principaux) pour CSPV

##  Étape 1 — Générer les WCSP

Depuis `src/` :

```bash
python3 ../generate_wcsp.py c1 c2 c3 
```
avec 
    c1=cout contrainte liaison ,
    c2= cout contrainte interne ,
    c3= cout contraint interference
Cela génère pour chaque instance :

```
files_wcsp/cellar[0-19].wcsp
```
---
## Étape 2 — Lancer toulbar2

```bash
python resolution_with_toulbar2.py
```

Sorties principales :

```
affiche les resultats dans le terminal 
```

---
#   7. Notes

- Les chemins des solveurs sont modifiables dans `run_xml_solvers.py`.  
- Le pipeline final officiel utilise uniquement :
  1. `generate_xmls.py`
  2. `run_xml_solvers.py`
  3. `stats.py`  

