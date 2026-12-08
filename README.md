# B01 — Groupe 2 : Analyse d'inférence hors genre (MultiNLI)

Travail de la **séance 1** : cadrage, exploration, prétraitement. Aucun entraînement de modèle,
aucune méthode avancée : le livrable est un diagnostic reproductible, pas un système.

## Lire en premier
- **`RAPPORT.pdf`** (25 pages) — le livrable : besoin reformulé, 5 exemples examinés (dont 2
  difficiles), pipeline, prétraitement avant/après, comparaison des deux variantes (binôme),
  risques, prochain obstacle, annexes de reproductibilité.
- **`interface.html`** — tableau de bord du projet : corpus, cinq exemples, pipeline,
  prétraitement, métriques, galerie des figures et des captures, audit. Ouvrir le fichier
  directement ; il ne dépend d'aucun serveur.
- `RAPPORT.tex` — la source LaTeX ; tous les chiffres viennent de `tables/*.tex`.
- `RAPPORT.md` — résumé Markdown du même contenu (lecture rapide).
- `pipeline.html` — schéma du pipeline + tableaux de résultats.

## Reproduire

```bash
python run_all.py          # 8 étapes journalisées + compilation du PDF + manifeste d'audit
```

Chaque exécution crée `logs/<run_id>/` (un journal par étape, `steps.jsonl`, `run.json`),
ajoute une ligne à `audit/HISTORY.jsonl` et régénère `audit/MANIFEST.json` (SHA-256 de chaque
artefact) ainsi que `audit/ENVIRONMENT.txt` (versions, OS, commit Git).

Reprise partielle : `python run_all.py --skip 04_figures.py`.

## Chaîne d'exécution

| Étape | Rôle | Sorties |
|---|---|---|
| `01_exploration.py` | structure du corpus, genres × labels, longueurs, contrôles qualité, sélection des 5 exemples | `exploration_stats.json`, `examples_5.json`, `exemples_quantite.json` |
| `02_preprocess.py` | prétraitement V1 (minimal) et V2 (agressif), statistiques avant/après | `cleaned/v1_minimal/*.jsonl`, `cleaned/v2_agressif/*.jsonl`, `preprocess_stats.json` |
| `03_compare_variants.py` | sonde sans entraînement, macro-F1 par genre, bootstrap, risque-couverture | `metrics.json`, `diagnostics_jaccard_*.csv` |
| `04_figures.py` | figures du rapport | `figures/fig1..fig8_{.pdf,.png}` |
| `05_captures.py` | captures terminal des journaux | `figures/capture_01..07_*.png` |
| `06_audit.py` | manifeste, environnement, empreinte des métriques | `audit/*` |
| `07_tables.py` | tableaux LaTeX générés depuis les JSON | `tables/*.tex` |
| `08_compile_report.py` | compilation `latexmk`, contrôle des débordements et de la limite de 25 pages | `RAPPORT.pdf` |
| `09_interface.py` | tableau de bord HTML autonome, alimenté par les JSON produits | `interface.html` |
| `run_all.py` | orchestrateur journalisé, historique | `logs/<run_id>/`, `audit/HISTORY.jsonl` |

## Données
- Corpus : `nyu-mll/multi_nli` (Hugging Face), licence indiquée **cc-by-3.0** — attribution à conserver, conditions à revérifier sur la page source.
- Chargé avec `datasets` 5.2.0, Python 3.11.9, depuis le cache local Hugging Face.
- Splits : 392 702 train / 9 815 validation_matched / 9 832 validation_mismatched.

## Fichiers de données produits
- `examples_5.json` — les 5 entrées examinées (3 typiques + 2 difficiles).
- `exemples_quantite.json` — 3 paires de réserve pour l'extension « transformations contrôlées de quantités ».
- `exemples_style.json` — 4 paires écrites à la main (style variable, relation constante) : début de la contribution personnelle.
- `cleaned/` — splits de validation prétraités, une version par variante (non versionné : régénéré par `02_preprocess.py`).

## Résultats clés
- Genres matched : fiction, government, slate, telephone, travel — mismatched : facetoface, letters, nineeleven, oup, verbatim. Classes équilibrées dans chaque genre.
- **V1 (minimal) est retenue** : 0 mot créé ou détruit, 0 quantité déformée, 0 négation perdue.
- V2 (agressive) déforme 1 242 / 1 362 lignes de quantités, casse 821 lignes de `mismatched` (`8:53` → `8 53`, `U.S.` → `u s`) et supprime les dysfluences qui signalent le genre oral.
- L'écart entre genres (macro-F1 0,487 vs 0,369) dépasse l'écart matched/mismatched (+0,034) → l'analyse par genre est indispensable.
- La sonde lexicale se trompe sur le piège lexical **avec une confiance de 1.00** et son risque ne baisse pas quand on rejette → prochain obstacle : un score de confiance calibré.

## Anciens fichiers (séance précédente, conservés)
`explore.py`, `analysis.py`, `preprocess.py` et `cleaned/validation_*.jsonl` (à plat) sont la première passe. Ils sont **remplacés** par les scripts numérotés et par `cleaned/v1_minimal/`, `cleaned/v2_agressif/`. Ils ne sont plus utilisés.
