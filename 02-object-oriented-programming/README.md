# 02-object-oriented-programming — Suites de Tests Python

Ce module regroupe les suites de validation et de tests unitaires pour la filière **Programmation Orientée Objet (Python)** du Common Core de 42.

---

## 📋 Modules Supportés

Chaque projet de la filière dispose d'une suite de validation de conformité de style (Flake8) et d'un harnais de tests unitaires :

| Module | Description & Objectifs | Statut | Runner associé |
| :--- | :--- | :---: | :--- |
| **`00-growing-code`** | Fondations Python : types, fonctions, boucles, formatting (`ex0` à `ex7`) - Flake8 + Mypy | ✅ **Validé** | `test-00-growing-code.sh [--strict]` |
| **`01-code-cultivation`** | Modularité, classes de base, exceptions (`ex0` à `ex6`) - Flake8 + Mypy | ✅ **Validé** | `test-01-code-cultivation.sh [--strict]` |
| **`02-garden-guardian`** | Classes, encapsulation, héritage, gestion d'erreurs - Flake8 + Mypy | ✅ **Validé** | `test-02-garden-guardian.sh [--strict]` |
| **`03-00-data-quest`** | Collections, slicing, générateurs & comprehensions (`ex0` à `ex6`) | ✅ **Validé** | `test-03-00-data-quest.sh [--strict]` |
| **`03-01-data-archivist`** | Persistance, flux standards & `with` (`ex0` à `ex3`) - validé sur archive réelle | ✅ **Validé** | `test-03-01-data-archivist.sh [--with-main] [--strict]` |
| **`03-02-nexus`** | ABC, polymorphisme, `Protocol` & plugins (`ex0` à `ex2`) | ✅ **Validé** | `test-03-02-nexus.sh [--strict]` |
| **`03-03-the-codex`** | Packages Python, imports relatifs & dépendances circulaires | ✅ **Validé** | `test-03-03-the-codex.sh [--strict]` |
| **`04-00-datadeck`** | Structures de données avancées | ⏳ *En cours* | `test-04-00-datadeck.sh` |
| **`04-01-the-matrix`** | Calcul matriciel et modélisation orientée objet | ⏳ *En cours* | `test-04-01-the-matrix.sh` |
| **`04-02-cosmic-data`** | Traitement & pipelines de données complexes | ⏳ *En cours* | `test-04-02-cosmic-data.sh` |
| **`04-03-funcmage`** | Programmation fonctionnelle en Python (closures, générateurs, décorateurs) | ⏳ *En cours* | `test-04-03-funcmage.sh` |

> [!NOTE]
> ### 🛡️ Validation de `03-01-data-archivist`
> La suite de tests pour **`03-01-data-archivist`** est **100% validée** en conditions réelles contre une archive livrable (rendu étudiant conforme) :
> - **Harnais autonome et non-intrusif** : Tous les fichiers de test (`ancient_fragment.txt`, `empty_fragment.txt`) résident exclusivement dans le dossier de test (`02-object-oriented-programming/03-01-data-archivist/`). Aucune modification ni création de fichier (y compris bytecode `__pycache__`) n'est opérée dans le dossier de l'étudiant testé.
> - **Contrôle statique AST des contraintes du sujet** :
>   - Interdiction formelle du mot-clé `with` dans `ex0`, `ex1` et `ex2`.
>   - Obligation d'utiliser le context manager `with` dans `ex3`.
>   - Interdiction de l'appel à la fonction intégrée `input()` dans `ex2` (usage exclusif des flux `sys.stdin`).
>   - Restriction stricte aux types et collections standards autorisés (`str`, `int`, `float`, `list`, `dict`, `set`, `tuple`).
> - **23 Tests unitaires exhaustifs** couvrant la lecture, l'écriture, les flux d'erreurs `[STDERR]`, les valeurs limites et les exceptions.
> - **Double modalité d'exécution** : suite unitaire batch (`test-03-01-data-archivist.sh`) et test helper visuel interactif/automatique (`main.py`).

---

## 🚀 Outils de Validation

1. **Validation Flake8** :
   - Vérifie la conformité PEP 8 et l'absence d'erreurs de syntaxe ou variables non utilisées sur tous les fichiers du module (spécifiés dans `dist.files`).
2. **Validation Mypy (Standard par défaut, `--strict` en option)** :
   - Vérifie le typage statique (`mypy`) sur tout le module.
   - **Mode standard** (par défaut) : les sujets n'imposent pas `--strict`.
   - **Mode `--strict`** : activable via l'option `--strict` sur chaque runner (`./test-*.sh --strict`). En **WDR (Wet Dress Rehearsal)**, le mode `--strict` est systématiquement utilisé.
3. **Suites `unittest` (`test_suite.py`)** *(à partir de `03-00-data-quest`)* :
   - Tests automatisés des classes, fonctions, valeurs limites et cas d'erreur (`00` à `02` exécutent uniquement Flake8 + Mypy).
3. **Contrôle statique des contraintes du sujet (AST)** :
   - Analyse syntaxique de l'arbre syntaxique abstrait (AST) pour faire respecter les règles strictes des sujets 42 :
     - **`03-01-data-archivist`** :
       - **Interdiction de `with` avant l'exercice 3** : vérifie par AST (`ast.With`, `ast.AsyncWith`) que ni `ex0`, `ex1`, ni `ex2` n'emploient de context managers prématurément.
       - **Obligation de `with` dans l'exercice 3** : vérifie la présence du context manager obligatoire pour la gestion des fichiers dans `ex3`.
       - **Interdiction de `input()` dans l'exercice 2** : contrôle par AST l'absence d'appels à la fonction intégrée `input()` au profit de la lecture sur `sys.stdin`.
       - **Types & collections standards autorisés** : vérifie l'absence d'imports de structures de collections non permises (`collections`, `heapq`, `array`, `queue`, `pandas`, `numpy`...) afin de restreindre l'usage aux seuls types autorisés (`str`, `int`, `float`, `list`, `dict`, `set`, `tuple`).
4. **Programmes Helpers Interactifs & Automatisés (`main.py`)** :
   - Pour `00-growing-code` et `03-01-data-archivist`, des helpers dédiés permettent d'exécuter et tester visuellement chaque exercice (`ex0` à `ex3` / `ex7`) ou de dérouler un scénario de test automatisé complet.

---

## 🛠️ Utilisation des Tests

### 1. Via les scripts de test

Les scripts détectent automatiquement le dossier cible (selon le dossier courant `$PWD` ou le chemin passé en argument).

#### Validation standard d'un module
```bash
# Tester 00-growing-code (Flake8 + unittest) :
./02-object-oriented-programming/test-00-growing-code.sh [/chemin/vers/00-growing-code]

# Tester n'importe quel autre module :
./02-object-oriented-programming/test-01-code-cultivation.sh [/chemin/vers/01-code-cultivation]
./02-object-oriented-programming/test-02-garden-guardian.sh [/chemin/vers/02-garden-guardian]
./02-object-oriented-programming/test-03-01-data-archivist.sh [/chemin/vers/03-01-data-archivist]
```

#### Options avancées pour `00-growing-code` et `03-01-data-archivist`
```bash
# Lancer les tests unitaires ET exécuter le runner main.py :
./02-object-oriented-programming/test-00-growing-code.sh --with-main
./02-object-oriented-programming/test-03-01-data-archivist.sh --with-main

# Lancer directement le test helper main.py en mode automatique :
./02-object-oriented-programming/test-00-growing-code-main.sh [/chemin/vers/00-growing-code]
./02-object-oriented-programming/test-03-01-data-archivist-main.sh [/chemin/vers/03-01-data-archivist]

# Lancer main.py en mode interactif avec menu de sélection :
./02-object-oriented-programming/test-00-growing-code-main.sh --interactive
./02-object-oriented-programming/test-03-01-data-archivist-main.sh --interactive

# Lancer un exercice spécifique (ex: ex0 ou ex3) :
./02-object-oriented-programming/test-03-01-data-archivist-main.sh 3
```

---

### 2. Via `make`

Depuis la racine du dépôt `common-core-tests` :
```bash
# Tester un module Python spécifique :
make 00-growing-code
make 01-code-cultivation
make 02-garden-guardian

# Lancer le helper interactif de 00-growing-code ou 03-01-data-archivist :
make 00-growing-code-main
make 03-01-data-archivist-main

# Exécuter l'ensemble des suites de tests Python :
make python-tests
```
