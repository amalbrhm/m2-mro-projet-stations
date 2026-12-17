<img src="docs/logo.svg" alt="Logo" width="72" align="right">

# Attribution de fréquences radio par programmation par contraintes

Par [Amy](https://amalbrhm.github.io/) · projet du module **Modélisation & Programmation par Contraintes** du Master IAAA (Aix-Marseille Université).

On attribue des fréquences d'émission et de réception à un réseau de stations radio (instances de type **CELAR**) en respectant des contraintes d'écart, d'interférence, de liaison et de capacité régionale. Le problème est traité de deux façons :

- **COP** (problème d'optimisation sous contraintes) : modèle **PyCSP3**, export **XCSP3**, résolution et comparaison des solveurs **Choco** et **ACE** sur trois fonctions objectives.
- **WCSP** (CSP valué) : génération de fichiers `.wcsp` avec des coûts sur les contraintes, résolution avec **toulbar2**.

### Gains et résultats en bref

Moyennes sur 20 instances de 50 à 500 stations, solutions optimales prouvées par ACE :

| | Spectre disponible | Solution optimale | Gain |
|---|---|---|---|
| **FO1** : fréquences distinctes | 52 fréquences | **6,9** fréquences | **−87 %** |
| **FO2** : fréquence maximale | jusqu'à 728 | **353** | **−52 %**, le haut du spectre est libéré |
| **FO3** : largeur de bande | 714 | **339** | **−53 %** |

- **ACE prouve l'optimum sur 60 résolutions sur 60**, contre 37 sur 60 pour Choco (limite de 10 min).
- ACE est **5× plus rapide** que Choco pour FO1, **34×** pour FO3 et **114×** pour FO2 (1,5 s contre 167 s en moyenne).
- Toutes les contraintes sont respectées : les solutions sont vérifiées une à une (`demo.py` et interface web).

---

## Démo rapide

```bash
pip install -r requirements.txt   # Java 11+ doit aussi être installé
python demo.py
```

La démo charge une instance de 50 stations, la résout avec ACE (fourni avec PyCSP3) pour les trois objectifs, puis **vérifie la solution contrainte par contrainte** :

```
Instance : celar_50_7_10_5_0.800000_0.json
  50 stations, 58 interférences, 5 liaisons, 7 régions

Objectif                               Statut   Valeur  Solution valide  Temps (s)
-------------------------------------  -------  ------  ---------------  ---------
FO1 : nombre de fréquences distinctes  OPTIMUM  6       oui              2.0
FO2 : fréquence maximale               OPTIMUM  350     oui              0.7
FO3 : largeur de bande (max - min)     OPTIMUM  336     oui              0.8
```

Autre instance ou autre temps limite : `python demo.py donnees/donnees_cop/<instance>.json --time 60`.

---

## Interface web

Le dossier [`docs/`](docs/) contient une page interactive, sans dépendance, qui explique le problème et permet de tester les solutions :

- la problématique et les objectifs, illustrés (bac à sable avec deux stations voisines),
- un **laboratoire** sur 10 instances réelles (50 et 150 stations) : réseau des stations coloré par région, spectre utilisé, contraintes vérifiées en direct,
- la solution optimale calculée par ACE pour chaque objectif,
- un petit solveur par recherche locale qui tourne dans le navigateur, pour comparer avec ACE,
- la modification manuelle des fréquences d'une station, avec le détail des contraintes respectées ou violées.

Pour l'ouvrir en local :

```bash
python -m http.server -d docs 8000   # puis http://localhost:8000
```

Les données de la page (`docs/data/`) sont produites par `python src/export_web_data.py`, qui résout chaque instance avec ACE.

---

## Modèle (`src/csp_model.py`)

Variables, pour chaque station *i* :
- `e[i]` : fréquence de l'émetteur, dans le domaine propre à la station,
- `r[i]` : fréquence du récepteur, dans le domaine propre à la station.

Contraintes :
1. écart interne : `|e[i] - r[i]| = delta_i`,
2. interférences entre stations voisines *i*, *j* : les 4 combinaisons (e/r × e/r) doivent être écartées d'au moins `delta_ij`,
3. liaisons bidirectionnelles : `e[i] = r[j]` et `e[j] = r[i]`,
4. capacité régionale : nombre de fréquences distinctes de la région ≤ sa capacité.

Objectifs :
- **FO1** : minimiser le nombre total de fréquences distinctes,
- **FO2** : minimiser la fréquence maximale,
- **FO3** : minimiser la largeur de bande `max - min`.

---

## Résultats (COP, 20 instances, 600 s par résolution)

Instances de 50 à 500 stations. Moyennes issues de `generated_files_cop/resolutions_files/results/stats_means.csv` :

| Objectif | Solveur | Optimum prouvé | Temps moyen (s) |
|---|---|---|---|
| FO1 | Choco | 4 / 20 | 524,5 |
| FO1 | ACE | **20 / 20** | **101,3** |
| FO2 | Choco | 18 / 20 | 167,0 |
| FO2 | ACE | **20 / 20** | **1,5** |
| FO3 | Choco | 15 / 20 | 294,2 |
| FO3 | ACE | **20 / 20** | **8,6** |

ACE prouve l'optimalité sur toutes les instances et reste nettement plus rapide que Choco, surtout pour FO2 et FO3.

![Temps moyens par solveur](generated_files_cop/resolutions_files/results/mean_times_all.png)

> **Note :** ces résultats ont été obtenus avec une version précédente du modèle, où les domaines de toutes les stations étaient fusionnés en un domaine commun (c'est ainsi que PyCSP3 interprète une liste de listes). Le modèle actuel utilise le domaine propre à chaque station. Sur l'instance de la démo, les valeurs optimales sont identiques ; pour les autres, relancer le pipeline ci-dessous pour mettre les résultats à jour.

---

## Organisation

```
.
├── demo.py                         # démo : résolution + vérification d'une instance
├── docs/                           # interface web (index.html, app.js, style.css, data/)
├── requirements.txt
├── donnees/
│   ├── donnees_cop/                # 20 instances JSON (partie COP)
│   ├── donnees_wcsp/               # 20 instances JSON (partie WCSP)
│   ├── exemple.json                # exemple de format
│   └── reference/CELAR6-SUB0.wcsp  # instance de référence CELAR
├── src/
│   ├── problem_io.py               # lecture JSON → ProblemData
│   ├── csp_model.py                # modèle COP (PyCSP3)
│   ├── generate_xmls.py            # génération des fichiers XCSP3
│   ├── run_xml_solvers.py          # exécution de Choco et ACE
│   ├── stats.py                    # analyse statistique et graphiques
│   ├── export_web_data.py          # données de l'interface web (solutions ACE)
│   ├── generate_wcsp.py            # génération des fichiers .wcsp
│   └── resolution_with_toulbar2.py # exécution de toulbar2
└── generated_files_cop/
    └── resolutions_files/
        ├── logs/                   # sorties brutes de Choco et ACE
        └── results/                # summary.csv/.txt, stats_means.csv, graphiques
```

Les fichiers XCSP3 (`generated_files_cop/XML_files/`) et WCSP (`generated_files_wcsp/`) ne sont pas versionnés : ils se régénèrent avec les scripts ci-dessous.

---

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
java -version                    # Java 11+ requis pour Choco et ACE
```

Les jars de **Choco** et **ACE** sont fournis avec PyCSP3 et utilisés par défaut. Pour utiliser d'autres versions :

```bash
export CHOCO_JAR=/chemin/vers/choco-parsers.jar
export ACE_JAR=/chemin/vers/ACE.jar
```

Pour la partie WCSP, installer [toulbar2](https://github.com/toulbar2/toulbar2) (par exemple `sudo apt install toulbar2`) et vérifier que la commande `toulbar2` est dans le PATH.

---

## Pipeline COP (Choco / ACE)

Toutes les commandes se lancent depuis la racine du projet.

```bash
python src/generate_xmls.py     # 1. JSON → XCSP3 (FO1, FO2, FO3 pour chaque instance)
python src/run_xml_solvers.py   # 2. résolution par Choco et ACE → logs/ et results/summary.*
python src/stats.py             # 3. statistiques et graphiques → results/
```

Le temps limite par résolution est de 600 s ; il se change avec `TIME_LIMIT_SEC` (par exemple `TIME_LIMIT_SEC=60 python src/run_xml_solvers.py`).

## Pipeline WCSP (toulbar2)

```bash
python src/generate_wcsp.py 1 10 100        # coûts : liaison, écart interne, interférence
python src/resolution_with_toulbar2.py 600  # temps limite en secondes
```

Le premier script écrit `generated_files_wcsp/cellar0.wcsp` à `cellar19.wcsp` ; le second lance toulbar2 sur chacun et affiche les résultats.
