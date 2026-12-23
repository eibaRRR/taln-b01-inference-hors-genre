# Audit technique · B01 / Groupe 2

Le corpus et les exports de validation sont cohérents avec la révision MultiNLI vérifiée. Les constats qui ont un effet sur l’évaluation portent sur l’identité des lignes, les prémisses partagées, le prétraitement agressif et le calcul du rejet. L’interface React présente les résultats corrigés et les cinq cas annotés.

## Périmètre et verdicts

| Contrôle | Statut | Mesure ou implication |
|---|---|---|
| Source Hugging Face | Vérifié | 392 702 paires d’entraînement, 9 815 paires matched, 9 832 mismatched. Aucun champ prémisse/hypothèse vide, aucune étiquette hors des trois classes. |
| Export V1/V2 | Vérifié | 39 294 lignes comparées dans l’ordre à leur source et à leur transformation. Aucun écart pour le texte, l’annotation ou le genre. Les deux CSV V1 correspondent aux prédictions reproduites. |
| Macro-F1 | Reproduit | Les quatre matrices de confusion et le macro-F1 global et par genre concordent avec les données historiques, à la précision d’affichage près. |
| Identifiants | Action requise pour une future jointure | `pairID` se répète dans l’entraînement et dans mismatched. L’identité sûre d’une ligne est la révision, la partition et l’index de ligne de base zéro. |
| Rejet | Corrigé dans l’audit et React | Les scores identiques sont acceptés ou rejetés ensemble. |
| Compilation du rapport | Corrigée | La vérification des pages intervient après LaTeX. Le scénario reproduit a abouti à 25 pages et 29 contrôles réussis. |
| Deux approches d’inférence | Phase finale | V1 et V2 appliquent deux prétraitements à une même sonde lexicale. La séance initiale documente cette comparaison et la future validation. |

## Identifiants, doublons et partitions

| Partition | Groupes de `pairID` répétés | Lignes au-delà de la première | Paires textuelles exactes répétées, lignes au-delà de la première | Groupes de paires textuelles avec étiquettes divergentes |
|---|---:|---:|---:|---:|
| Train | 6 988 | 8 416 | 125 | 83 |
| Matched | 0 | 0 | 0 | 0 |
| Mismatched | 27 | 27 | 2 | 0 |

En mismatched, les deux répétitions de texte existent déjà dans le brut. Le même identifiant peut par ailleurs désigner des contenus et des étiquettes différents. Par exemple, les deux occurrences de `16674e` reçoivent respectivement les étiquettes implication et contradiction. Les suffixes `e`, `n` et `c` ne sont pas utilisés comme vérité terrain.

| Partitions comparées | `pairID` communs | `promptID` communs | Prémisses communes | Paires textuelles communes |
|---|---:|---:|---:|---:|
| Train et matched | 298 | 106 | 105 | 0 |
| Train et mismatched | 0 | 0 | 4 | 0 |
| Matched et mismatched | 0 | 0 | 0 | 0 |

Les deux dernières colonnes utilisent le texte avec casse repliée et espaces compactés. Le chevauchement des prémisses peut favoriser un futur modèle. Pour l’entraînement et son développement interne, grouper les lignes par prémisse et contrôler les paires dont les annotations divergent. Conserver les partitions officielles pour le score principal et isoler, si utile, un diagnostic complémentaire sur les prémisses déjà vues. Le contrôle des paraphrases proches et de la provenance par document demanderait des données ou une méthode supplémentaires.

## Prétraitement

| Validation | Variante | Paires modifiées | Champs dont les marqueurs de quantité changent | Paires encore modifiées au second passage |
|---|---|---:|---:|---:|
| Matched | V1 | 2 093 | 0 | 0 |
| Matched | V2 | 9 794 | 1 537 | 35 |
| Mismatched | V1 | 2 345 | 0 | 0 |
| Mismatched | V2 | 9 832 | 1 649 | 290 |

L’audit compare les marqueurs par champ. Cette unité diffère du compteur historique par paire. Les marqueurs détectés ne couvrent ni tous les sens des quantités ni toutes les unités. Par exemple, la séparation de `8:53` en `8 53` conserve la suite des chiffres, tout en changeant la représentation de l’heure. Les contractions et la négation sont contrôlées par une expression régulière avec harmonisation de l’apostrophe typographique au départ. Aucun champ ne perd un marqueur sous ce contrôle. Cela ne constitue pas une preuve d’équivalence sémantique.

V1 est la base la plus prudente pour l’expérience suivante. V2 retire de la ponctuation et des indices du registre oral. Elle crée aussi un doublon de texte en matched et n’est pas idempotente, notamment lorsque le premier passage expose des suites de mots que le suivant peut supprimer. Les deux transformations restent comparables en appliquant chacune une fois à la source brute.

Le jeu de style de l’atelier garde l’hypothèse fixe et les deux prémisses en anglais. Il corrige notamment le cas où une traduction et une différence de borne de date brouillaient le changement de registre. Les cas de quantité existants restent des cas de lecture. Pour l’extension finale, il faudra définir des mutations contrôlées par type de valeur et réannoter la relation attendue quand la valeur change.

## Métriques et incertitude

| Validation | Macro-F1 V1 | Macro-F1 V2 | Delta V2 − V1 et IC à 95 % | Couverture minimale V1 | Risque à cette couverture |
|---|---:|---:|---|---:|---:|
| Matched | 0,4009 | 0,4109 | +0,0100 [0,0076 ; 0,0124] | 73,5 % | 53,5 % |
| Mismatched | 0,4348 | 0,4442 | +0,0093 [0,0070 ; 0,0114] | 69,6 % | 49,9 % |

L’intervalle utilise 1 000 tirages sur des groupes de prémisses normalisées. Les deux variantes partagent les tirages, ce qui préserve la comparaison paire à paire. L’intervalle décrit la variabilité au sein de ces jeux, conditionnellement à la sonde et aux genres observés.

Le calcul historique classe les lignes par score et tranche les égalités par l’ordre du fichier. Cela fait apparaître des couvertures comme 50 %, inatteignables avec un seuil pour V1. Le nouveau calcul regroupe les scores à 12 décimales, cumule les erreurs au seuil de chaque groupe et intègre le risque pondéré par l’incrément de couverture. L’aire ainsi calculée vaut 0,5408 et 0,5085 pour V1 matched et mismatched. La fiche Évaluation distingue le score heuristique de la qualité de la décision. Le piège lexical demeure une erreur au score maximal.

Le protocole final doit figer les prétraitements, les approches et le seuil sur des données de développement avant de mesurer les performances officielles. Le train et les deux validations ont servi ici à l’exploration, sans soumission au test officiel. Le score mismatched plus élevé décrit ces genres, ces exemples et cette sonde. Il ne permet pas de conclure à un effet général du changement de genre.

## Reproductibilité et limites

- La chaîne historique a été rejouée dans un checkout dédié. Les cinq premières étapes ont abouti avec la même empreinte de métriques. La sixième bloquait en l’absence de `RAPPORT.log`. Après correction, les cinq opérations de reprise, de l’audit préliminaire à l’interface HTML historique, sont passées. La compilation du rapport a confirmé 25 pages.
- Le manifeste initial contenait une empreinte antérieure de lui-même et de son fichier d’environnement. La nouvelle génération exclut ces sorties et les journaux qui peuvent s’allonger après l’audit. Le manifeste du rendu antérieur est conservé dans le projet. L’audit JSON indique les écarts à ce manifeste, y compris les scripts et la documentation mis à jour.
- Le contrôle historique de 29 valeurs vérifie la présence de chaînes dans les sources LaTeX et lit le nombre de pages du journal. Les contrôles de données et de métriques effectués pour cet audit sont indépendants de cette recherche de chaînes. La présentation visuelle des 25 pages relève du rapport existant.
- La révision Hugging Face de référence est `da70db2af9d09693783c3320c4249840212ee221`. MultiNLI est attribué à Adina Williams, Nikita Nangia et Samuel R. Bowman. La fiche précise les conditions OANC et les licences et statuts propres aux œuvres de fiction. [Fiche des licences](https://huggingface.co/datasets/nyu-mll/multi_nli#licensing-information) · [Page officielle](https://courant.nyu.edu/~sbowman/multinli/) · [Article de référence](https://aclanthology.org/N18-1101/)

Depuis la racine du projet, après installation des dépendances :

```powershell
python -m pip install -r requirements-audit.txt
python -X utf8 02_preprocess.py
python -X utf8 audit_project.py
npm --prefix web ci
npm --prefix web run build
npm --prefix web test
```

La première commande de reproduction des données régénère les exports si besoin. Le contrôle compare les sorties à la source épinglée et aux agrégats historiques. Les constats et les mesures par seuil se trouvent dans `audit/engineering.json`. Le tableau de bord peut être lancé avec `npm --prefix web run dev`. Les tests navigateur vérifient la navigation, les changements de partition et de variante, les cas d’atelier, la conservation des scores ex æquo par le curseur et l’accès aux collisions d’identifiants sur ordinateur et en mode mobile.
