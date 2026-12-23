# B01 — Groupe 2 : Analyse d'inférence hors genre (MultiNLI)

## Comparaison finale

- **`RAPPORT.pdf`** : rapport final dans la maquette LaTeX EMSI. Source principale : `RAPPORT.tex`.
- **`web/`** : comparatif React, lecture des probabilités par cas, retrait de mots, analyse par genre et exploration du seuil de rejet.
- **`evaluation/results.json`** : résultats mesurés pour TF-IDF + régression logistique et pour le réseau d’alignement.
- **`evaluation/predictions.csv.gz`** : probabilités par modèle et ligne, avec genre et annotation.

Les deux modèles apprennent sur les mêmes lignes. Les partitions d’apprentissage, de sélection et de calibration proviennent du train MultiNLI et sont groupées par prémisse. Les scores matched et mismatched sont mesurés après gel des modèles et des seuils. Le test officiel ne fait pas partie de cette évaluation.

```powershell
python -m pip install -r requirements-nli.txt
python -X utf8 02_preprocess.py         # seulement si les exports d’audit sont absents
python -X utf8 evaluate_nli.py          # entraînement local et export des probabilités
python -X utf8 verify_nli.py            # contrôle indépendant de l’archive
python -X utf8 report_metrics.py        # diagnostics complets et figures vectorielles
python -X utf8 08_compile_report.py    # rapport EMSI, contrôle automatique de 25 pages
npm --prefix web ci
npm --prefix web run dev
```

Pour vérifier l’interface de production, exécuter `npm --prefix web run build` puis
`npm --prefix web test`. Les données de séance restent utiles pour l’exploration.
Les tableaux finaux sont régénérés depuis `evaluation/results.json` à chaque compilation du rapport EMSI.
Les métriques complémentaires viennent de `evaluation/report_diagnostics.json`.
Les captures du rapport se régénèrent depuis `web/` avec `node scripts/capture-report.mjs`,
Vite étant lancé sur le port 4174.

---

La **séance 1** couvrait le cadrage, l’exploration et le prétraitement. Les artefacts
ci-dessous reprennent ce diagnostic, à côté de la comparaison finale.

## Lire en premier
- **`AUDIT_TECHNIQUE.md`** — résultats de l’audit d’ingénierie, limites et reproduction.
- **`web/`** — tableau de bord React du projet (voir section ci-dessous).
- `RAPPORT.tex` — la source LaTeX ; tous les chiffres viennent de `tables/*.tex`.
- `RAPPORT.md` — résumé historique de la séance initiale.
- L'ancien tableau de bord autonome (`interface.html`, `pipeline.html`) et les
  scripts des séances initiales sont archivés dans `legacy/` et ne participent
  plus à la chaîne de production.

## Lancer l’interface React

Avec Node.js 22.12 ou plus récent, depuis la racine du projet :

```powershell
npm --prefix web ci
npm --prefix web run dev
```

Ouvrir l’adresse locale affichée par Vite. Le tableau de bord utilise les résultats vérifiés
dans `audit/engineering.json` et les données de séance versionnées. Il fonctionne sans serveur
Python. Pour le build de production, lancer `npm --prefix web run build`, puis
`npm --prefix web run preview`. Avec Chrome installé, `npm --prefix web test` vérifie le build.

## Reproduire le rapport

```bash
python run_all.py          # chaîne actuelle journalisée : prétraitement, audit, entraînement, vérification, diagnostics, compilation
```

Chaque exécution crée `logs/<run_id>/` (un journal par étape, `steps.jsonl`, `run.json`),
ajoute une ligne à `audit/HISTORY.jsonl` et régénère `audit/MANIFEST.json` (SHA-256 des
artefacts contrôlés) ainsi que `audit/ENVIRONMENT.txt` (versions, OS, commit Git). Les fichiers
de journal en cours d’écriture et les fichiers produits par le manifeste ne sont pas hachés
par lui.

Reprise partielle : `python run_all.py --skip evaluate_nli.py`.

## Chaîne d'exécution

| Étape | Rôle | Sorties |
|---|---|---|
| `02_preprocess.py` | prétraitement V1 (minimal) et V2 (agressif), statistiques avant/après | `cleaned/v1_minimal/*.jsonl`, `cleaned/v2_agressif/*.jsonl`, `preprocess_stats.json` |
| `06_audit.py` | manifeste, environnement, empreinte des métriques | `audit/*` |
| `evaluate_nli.py` | entraînement canonique A/B (graine 37411), calibration et seuil figés | `evaluation/results.json`, `evaluation/predictions.csv.gz` |
| `verify_nli.py` | contrôle indépendant des prédictions figées | — (contrôle) |
| `report_metrics.py` | diagnostics, intervalles Bonferroni, figures du rapport | `evaluation/report_diagnostics.json`, `figures/nli/*.pdf` |
| `08_compile_report.py` | régénération des tables puis compilation `latexmk`, contrôle des débordements et de la limite de 25 pages | `RAPPORT.pdf`, `tables/nli_final.tex` |
| `run_all.py` | orchestrateur journalisé, historique | `logs/<run_id>/`, `audit/HISTORY.jsonl` |

Les scripts historiques (`01_exploration.py`, `03_compare_variants.py`,
`04_figures.py`, `05_captures.py`, `07_tables.py`, `09_interface.py`) et leurs
artefacts (figures `fig1-8`, anciennes tables, HTML autonomes) sont archivés
dans `legacy/` ; ils ne participent plus à la chaîne par défaut. La génération
de `tables/tab_splits.tex` est reprise par `generate_nli_tex.py`.

## Données
- Corpus : MultiNLI, Adina Williams, Nikita Nangia et Samuel R. Bowman (2018).
  La majorité des textes relève de l’OANC. La fiction suit plusieurs licences et statuts,
  dont CC BY 3.0 et CC BY-SA 3.0. Voir la [fiche des licences](https://huggingface.co/datasets/nyu-mll/multi_nli#licensing-information),
  la [page d’origine](https://courant.nyu.edu/~sbowman/multinli/#license)
  et l’[article](https://aclanthology.org/N18-1101/).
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
- La sonde lexicale se trompe sur le piège lexical **avec un score de 1,00**.
  Le seuil maximal conserve déjà 69,6 % de la validation mismatched en V1. Le prochain
  obstacle est de trouver un score mieux discriminant et de calibrer le rejet hors test.

## Anciens fichiers (séance précédente, conservés)
`legacy/scripts/explore.py`, `legacy/scripts/analysis.py`, `legacy/scripts/preprocess.py` et `cleaned/validation_*.jsonl` (à plat) sont la première passe. Ils sont **remplacés** par les scripts de la chaîne actuelle et par `cleaned/v1_minimal/`, `cleaned/v2_agressif/`. Ils ne sont plus utilisés et sont archivés sous `legacy/`.
