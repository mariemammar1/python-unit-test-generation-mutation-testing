# AI Test Generator — Génération Automatique de Tests Python & Mutation Testing

Application complète de **génération automatique de tests unitaires Python par IA** et d'**évaluation de leur qualité par Mutation Testing**, pilotée par un agent **ReAct**, une passerelle HTTP Python, une base SQLite pour l'historique et une interface web **React + Vite**.

---

## Table des matières

1. [Présentation du projet](#présentation-du-projet)
2. [Fonctionnalités principales](#fonctionnalités-principales)
3. [Architecture du projet](#architecture-du-projet)
4. [Fonctionnement du pipeline](#fonctionnement-du-pipeline)
5. [Prérequis](#prérequis)
6. [Installation](#installation)
7. [Lancer l'application (Interface Web + Backend)](#lancer-lapplication-interface-web--backend)
8. [Exécution en ligne de commande (sans interface)](#exécution-en-ligne-de-commande-sans-interface)
9. [API HTTP & Persistance SQLite](#api-http--persistance-sqlite)
10. [Tests automatisés](#tests-automatisés)

---

## Présentation du projet

Une suite de tests peut atteindre 100 % de couverture de code tout en laissant passer des régressions si ses assertions sont trop faibles. Ce projet combine :

- **Un LLM local** via **Ollama** (`llama3.1:8b` par défaut) pour générer des tests `pytest` initiaux puis ciblés.
- **Une validation stricte** (`ast` + `ruff`) et une exécution réelle avec **`pytest`**.
- **La mesure de couverture** via **`coverage`**.
- **L'analyse par mutation** via **`mutmut`** afin de détecter les mutants survivants (cas limites ou assertions manquantes).
- **Un agent ReAct** (`ReactAgent`, `MutantAnalyzer`, `TestImprovementAgent`) qui analyse chaque mutant survivant, formule des stratégies de test ciblées et améliore itérativement la suite de tests (jusqu'à `max_iterations=3` par défaut).
- **Un tableau de bord web** permettant de téléverser un fichier `.py` ou une archive ZIP de projet Python, suivre l'avancement, consulter les résultats et retrouver l'historique des analyses.

---

## Fonctionnalités principales

### Backend & Pipeline IA
- Génération de tests unitaires `pytest` via Ollama (`http://localhost:11434`, modèle `llama3.1:8b`).
- Nettoyage, vérification syntaxique (`ast.parse`) et détection de variables non définies (`ruff --select F821`).
- Exécution automatisée de `pytest` et mesure du pourcentage de couverture.
- Exécution de `mutmut run`, `mutmut results` et `mutmut show` pour extraire les diffs exacts des mutants survivants.
- Boucle d'amélioration ReAct contrôlée par `PipelineController` (`max_iterations = 3`).
- Génération d'un rapport JSON structuré dans `reports/final_report.json` comparant l'exécution initiale et l'exécution finale.

### Interface Web & Suivi
- **Import à deux modes** : un fichier `.py` pour le pipeline mono-fichier existant, ou une archive `.zip` pour traiter chaque module Python détecté indépendamment.
- **Validation et extraction ZIP bornées** : archive compressée de 50 MiB maximum, 250 MiB décompressés et 5 000 entrées au maximum. Les chemins dangereux, fichiers spéciaux et archives corrompues sont rejetés.
- **Suivi visuel de progression en temps réel** des étapes de l'import puis du workflow (`Pending`, `Running`, `Success`, `Failed`, `Skipped`), avec affichage ciblé des erreurs.
- **Rapport projet** avec résultats par module et couverture globale pondérée par le nombre d'instructions. Les scores globaux incomplets ne sont pas présentés comme des succès.
- **Comparaison visuelle des résultats** : couverture initiale vs finale, score de mutation, mutants tués/survivants, itérations ReAct et diffs des éventuels mutants restants.
- **Historique persistant (`Analysis History`)** sauvegardé en SQLite dans `data/analysis_history.db`, rechargé automatiquement à l'ouverture et consultable après redémarrage.
- **Thème Light / Dark** avec bascule instantanée et persistance dans `localStorage`.

---

## Architecture du projet

```text
projet_test/
├── api_server.py                  # Passerelle HTTP (stdlib Python) reliant le frontend à PipelineRunner
├── history_store.py               # Persistance SQLite de l'historique des analyses
├── project/
│   ├── zip_import.py              # Validation et extraction limitée des archives ZIP
│   ├── project_analyzer.py        # Détection des modules Python
│   └── project_pipeline_runner.py # Exécution isolée du pipeline par module
├── pyproject.toml                 # Configuration pytest et mutmut
├── data/
│   └── analysis_history.db        # Base SQLite locale (créée automatiquement au premier enregistrement)
├── orchestrator/
│   ├── workflow.py                # WorkflowOrchestrator : enchaînement déterministe des étapes
│   ├── pipeline_controller.py     # PipelineController : limite et contrôle des itérations ReAct
│   └── pipeline_runner.py         # PipelineRunner : point d'entrée complet du workflow
├── agent/
│   ├── state.py                   # AgentState : état courant des tests et mutants survivants
│   ├── react_agent.py             # ReactAgent : décision et orchestration de l'analyse des mutants
│   └── test_improvement_agent.py  # Génération d'instructions d'amélioration ciblées
├── tools/
│   ├── test_generator.py          # Prompts et génération de tests initiaux / améliorés
│   ├── test_validator.py          # Nettoyage Markdown, validation AST et Ruff
│   ├── pytest_tool.py             # Exécution pytest et parsing des résultats
│   ├── coverage_tool.py           # Mesure de couverture via coverage.py
│   ├── mutation_tool.py           # Exécution mutmut et extraction des mutants survivants
│   └── mutant_analyzer.py         # Stratégies d'analyse des mutants (boundary, arithmetic, etc.)
├── llm/
│   └── llm_client.py              # Client HTTP vers Ollama (/api/generate)
├── src/subject/
│   └── calculator.py              # Module Python sujet par défaut
├── tests/
│   ├── subject/                   # Tests du sujet et tests générés par l'IA (test_calculator_ai.py)
│   ├── test_history_store.py      # Tests de persistance SQLite et endpoints /api/history
│   ├── test_pipeline_progress.py  # Tests du suivi temps réel /api/pipeline/progress
│   └── test_*.py                  # Tests unitaires et d'intégration du backend
├── reports/
│   └── final_report.json          # Dernier rapport généré par le pipeline
├── scripts/
│   ├── check_llm.py               # Vérification rapide de la connexion Ollama
│   └── check_test_generation.py   # Vérification rapide de la génération de tests
└── frontend/                      # Interface React + Vite
    ├── index.html
    ├── package.json
    ├── vite.config.js             # Proxy /api vers http://127.0.0.1:8000 en dev
    └── src/
        ├── App.jsx
        ├── services/pipelineApi.js
        ├── hooks/useTheme.js
        ├── styles/                # variables.css (Light/Dark) & global.css
        └── components/            # Upload, progression, résultats mono-fichier/projet et historique
```

---

## Fonctionnement du pipeline

Lors d'une exécution via `PipelineRunner`, `WorkflowOrchestrator` exécute de façon déterministe les étapes suivantes, suivies en direct dans l'interface :

1. **Code Analysis** (`code_analysis`) : vérification et lecture du code source Python.
2. **Initial Test Generation** (`initial_test_generation`) : appel à Ollama pour générer les premiers tests `pytest` et validation.
3. **Test Validation** (`test_validation`) : validation syntaxique (`ast`) et statique (`ruff`).
4. **Pytest Execution** (`pytest_execution`) : exécution des tests générés.
5. **Coverage Measurement** (`coverage_measurement`) : calcul de la couverture initiale.
6. **Mutation Testing** (`mutation_testing`) : exécution initiale de `mutmut` pour identifier les mutants survivants.
7. **ReAct Test Improvement** *(exécutée si des mutants survivent, marquée `Skipped` si tous les mutants sont déjà tués)* : `ReactAgent` analyse les mutants survivants, génère de nouveaux tests ciblés, re-valide, re-exécute `pytest`, mesure la couverture et relance `mutmut` (jusqu'à 3 itérations).
8. **Final Report** (`final_report`) : consolidation des métriques avant/après dans `reports/final_report.json` et sauvegarde automatique dans `data/analysis_history.db`.

---

## Prérequis

- **Python 3.13+** (environnement virtuel `.venv` déjà configuré avec `pytest`, `coverage`, `mutmut`, `ruff`, `requests`, etc.)
- **Node.js 22+** et **npm** (pour le frontend React + Vite)
- **Ollama** installé localement avec le modèle **`llama3.1:8b`**

---

## Installation

### 1. Vérifier Ollama et le modèle LLM

Si le modèle `llama3.1:8b` n'est pas encore téléchargé :

```powershell
ollama pull llama3.1:8b
```

Vérifiez que le modèle est disponible :

```powershell
ollama list
```

> **Note :** Sur Windows, Ollama tourne généralement déjà en arrière-plan sur le port `11434`. S'il n'est pas actif, lancez `ollama serve` dans un terminal dédié.

### 2. Environnement Python (si vous partez d'un clone vierge)

```powershell
cd d:\projet_test
python -m venv .venv
.venv\Scripts\activate
pip install pytest coverage mutmut ruff requests
```

*(Si le dossier `.venv` existe déjà dans votre workspace, aucune réinstallation n'est nécessaire.)*

### 3. Dépendances Frontend

```powershell
cd d:\projet_test\frontend
npm install
```

---

## Lancer l'application (Interface Web + Backend)

Ouvrez **deux terminaux** (en plus d'Ollama actif sur `11434`) :

### Terminal 1 — Démarrer la passerelle HTTP Backend

```powershell
cd d:\projet_test
.venv\Scripts\python.exe api_server.py
```

Le serveur écoute par défaut sur `http://127.0.0.1:8000`.

### Terminal 2 — Démarrer l'interface Frontend

```powershell
cd d:\projet_test\frontend
npm run dev
```

Ouvrez l'URL affichée par Vite (par défaut **`http://localhost:5173/`**) dans votre navigateur.

### Utilisation dans le navigateur
1. Choisissez **Single Python File** pour un `.py`, ou **Complete Python Project (ZIP)** pour une archive, puis glissez-déposez le fichier ou cliquez sur **Browse Files**.
2. Cliquez sur **Generate Tests**.
3. Suivez la progression étape par étape dans le panneau de statut.
4. Consultez les métriques finales dans **Results**. Le mode projet affiche un résumé global et les détails de chaque module.
5. Retrouvez et inspectez toutes les analyses précédentes dans **Analysis History** (y compris après redémarrage).

**Sécurité :** l'import ZIP n'exécute pas `setup.py`, les scripts shell ou les commandes de l'archive, et n'installe pas son `requirements.txt`. En revanche, les modules Python sélectionnés sont exécutés localement par `pytest`, Coverage et Mutmut. N'importez que des projets auxquels vous faites confiance.

### Variables d'environnement optionnelles

| Variable | Rôle | Valeur par défaut |
| :--- | :--- | :--- |
| `API_HOST` | Hôte d'écoute de `api_server.py` | `127.0.0.1` |
| `API_PORT` | Port d'écoute de `api_server.py` | `8000` |
| `ANALYSIS_HISTORY_DB` | Chemin du fichier SQLite d'historique | `data/analysis_history.db` |
| `VITE_PROXY_TARGET` | Cible du proxy `/api` en mode dev Vite | `http://127.0.0.1:8000` |
| `VITE_API_BASE_URL` | URL de base API (utile en build prod séparé) | `""` (relatif `/api`) |

---

## Exécution en ligne de commande (sans interface)

Vous pouvez exécuter le pipeline Python directement sans lancer le frontend :

```powershell
cd d:\projet_test
.venv\Scripts\python.exe -m orchestrator.pipeline_runner
```

Pour tester uniquement la connexion avec Ollama :

```powershell
.venv\Scripts\python.exe scripts\check_llm.py
```

---

## API HTTP & Persistance SQLite

La passerelle [api_server.py](file:///d:/projet_test/api_server.py) expose les endpoints suivants :

- `GET /api/health` : état du serveur (`{"status": "ok", "busy": false}`).
- `POST /api/pipeline/run` (`multipart/form-data`, champ `file`) : exécute `PipelineRunner`, sauvegarde le résultat en base SQLite et renvoie le rapport JSON (`final_report`). Accepte optionnellement `X-Run-Id` ou `?run_id=...`.
- `POST /api/project/run` (`multipart/form-data`, champ `file`, `.zip`) : valide puis extrait le projet dans un espace dédié sous `data/runs`, réutilise `ProjectAnalyzer` et `ProjectPipelineRunner`, et stocke un rapport global ainsi que les rapports individuels. Le résultat conserve les échecs par module et ne calcule la couverture globale qu'à partir des comptes d'instructions.
- `GET /api/pipeline/progress?run_id=...` : retourne l'état temps réel des 8 phases (`pending`, `running`, `success`, `failed`, `skipped`).
- `GET /api/history?limit=50` : liste les analyses enregistrées (les plus récentes en premier).
- `GET /api/history/<id>` : retourne le détail complet d'une analyse enregistrée avec son rapport JSON stocké.

---

## Tests automatisés

### Backend (Python / pytest)

Exécuter toute la suite de tests depuis la racine du projet :

```powershell
cd d:\projet_test
.venv\Scripts\pytest.exe -q
```

*(Sous Windows dans un environnement restreint où l'accès à `My Documents` est bloqué pour `tmp_path`, utilisez un répertoire temporaire local : `.venv\Scripts\pytest.exe -q --basetemp=.pytest_tmp`.)*

Exécuter uniquement les tests d'historique ou de progression :

```powershell
.venv\Scripts\pytest.exe tests/test_history_store.py tests/test_pipeline_progress.py -v
```

Les tests de ZIP et de pipeline projet sont également disponibles dans `tests/test_project_zip_import.py`, `tests/test_project_pipeline_runner.py` et `tests/test_project_api.py`.

### Frontend (build de production)

```powershell
cd d:\projet_test\frontend
npm run build
```
