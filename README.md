# B01 — Groupe 2 : Analyse d'inférence hors genre (MultiNLI)

Travail de la **séance 1** : cadrage, exploration, prétraitement. Aucun entraînement de modèle.

## Lire en premier
- **`RAPPORT.md`** — le livrable : besoin reformulé, 5 exemples examinés (dont 2 difficiles), pipeline, prétraitement avant/après, comparaison des deux variantes (binôme), prochain obstacle.
- **`pipeline.html`** — schéma du pipeline + tableaux de résultats.

## Scripts (à exécuter dans cet ordre)
| Script | Rôle | Sorties |
|---|---|---|
| `01_exploration.py` | structure du corpus, genres × labels, longueurs, contrôles qualité, sélection des 5 exemples | `examples_5.json`, `exemples_quantite.json` |
| `02_preprocess.py` | prétraitement V1 (minimal) et V2 (agressif), statistiques avant/après | `cleaned/v1_minimal/*.jsonl`, `cleaned/v2_agressif/*.jsonl`, `preprocess_stats.json` |
| `03_compare_variants.py` | comparaison des deux variantes sur les mêmes exemples (sonde sans entraînement, macro-F1 par genre, risque-couverture) | `compare_variants.json` |

```bash
python 01_exploration.py
python 02_preprocess.py
python 03_compare_variants.py
```

## Données
- Corpus : `nyu-mll/multi_nli` (Hugging Face), licence indiquée **cc-by-3.0** — attribution à conserver, conditions à revérifier sur la page source.
- Chargé avec `datasets` 5.2.0, Python 3.11.9, depuis le cache local Hugging Face.
- Splits : 392 702 train / 9 815 validation_matched / 9 832 validation_mismatched.

## Fichiers de données produits
- `examples_5.json` — les 5 entrées examinées (3 typiques + 2 difficiles).
- `exemples_quantite.json` — 3 paires de réserve pour l'extension « transformations contrôlées de quantités ».
- `exemples_style.json` — 4 paires écrites à la main (style variable, relation constante) : début de la contribution personnelle.
- `cleaned/` — splits de validation prétraités, une version par variante.

## Anciens fichiers (séance précédente, conservés)
`explore.py`, `analysis.py`, `preprocess.py` et `cleaned/validation_*.jsonl` (à plat) sont la première passe. Ils sont **remplacés** par les scripts numérotés et par `cleaned/v1_minimal/`, `cleaned/v2_agressif/`. Ils ne sont plus utilisés.

## Résultats clés
- Genres matched : fiction, government, slate, telephone, travel — mismatched : facetoface, letters, nineeleven, oup, verbatim. Classes équilibrées dans chaque genre.
- **V1 (minimal) est retenue** : 0 mot créé ou détruit, 0 quantité déformée, 0 négation perdue.
- V2 (agressive) déforme 1 242 / 1 362 lignes de quantités, casse 821 lignes de `mismatched` (`8:53` → `8 53`, `U.S.` → `u s`) et supprime les dysfluences qui signalent le genre oral.
- L'écart entre genres (macro-F1 0,487 vs 0,369) dépasse l'écart matched/mismatched (+0,034) → l'analyse par genre est indispensable.
- La sonde lexicale se trompe sur le piège lexical **avec une confiance de 1.00** et son risque ne baisse pas quand on rejette → prochain obstacle : un score de confiance calibré.
