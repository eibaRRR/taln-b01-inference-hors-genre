# B01 · Groupe 2 · Inférence hors genre

Diaporama de soutenance TALN : **8 diapositives en français, thème blanc**, durée cible **10 min 45** hors questions.

> **Question :** une conclusion tient-elle encore quand le texte change de genre ?  
> **Réponse :** un meilleur lecteur, pas encore un juge.

Le projet compare deux architectures sur MultiNLI, avec un protocole verrouillé (nettoyage V1, partitions par prémisse, calibration gelée) : un modèle TF-IDF + régression logistique (A) et un réseau d'alignement neuronal compact (B). Le gain hors genre est réel (+0,022 de macro-F1, IC 95 % [0,013 ; 0,032]) mais non uniforme : quatre genres sur dix seulement excluent zéro après correction de Bonferroni, et 33,3 % des paires conservées par le seuil de rejet restent mal classées.

---

## Ouvrir la présentation

| Besoin | Fichier | Remarques |
|---|---|---|
| **Présenter à l'écran (recommandé)** | [`index.html`](index.html) | Autonome, hors ligne. Flèches `←` / `→`, `PageUp` / `PageDown`, clic pour naviguer ; `N` pour les notes orateur ; `F` pour le plein écran ; `Échap` pour fermer les notes. |
| **Version imprimable / filet de secours** | [`B01_Groupe2_Inference_Hors_Genre.pdf`](B01_Groupe2_Inference_Hors_Genre.pdf) | 8 pages, 16:9, sans éléments d'interface, thème blanc. |
| **Version éditable** | [`B01_Groupe2_Inference_Hors_Genre.pptx`](B01_Groupe2_Inference_Hors_Genre.pptx) | 8 diapositives 16:9, thème blanc, formes et textes natifs, notes orateur incluses, graphiques en PNG 2×. |

> Le PPTX utilise des polices système sûres (Trebuchet MS, Arial, Consolas) pour rester éditable sur toute machine. La version HTML utilise les polices du projet (Space Grotesk, Source Sans 3, IBM Plex Mono), embarquées dans `assets/fonts/`, pour un rendu identique à l'interface.

---

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `index.html` | Diaporama interactif complet, autonome hors ligne. |
| `B01_Groupe2_Inference_Hors_Genre.pdf` | Export PDF 8 pages pour impression et secours. |
| `B01_Groupe2_Inference_Hors_Genre.pptx` | Édition PowerPoint native (thème blanc) avec notes orateur. |
| `notes_orateur.md` | Script complet mot à mot, minutage cumulé, transitions, déroulé de démo, 9 questions/réponses et checklist. |
| `fiche_participant.md` | Fiche participant imprimable : idées clés, chiffres, glossaire, 4R, plan d'action. |
| `dossier_workflow.md` | Traçabilité des étapes 01–06 et 08–11 du workflow, avec l'exclusion argumentée de l'étape 07. |
| `audit_qualite.md` | Audit qualité consolidé : grille de revue, analyse des tells français, corrections appliquées et contrôles. |
| `assets/interface_cas.png` | Capture réelle de l'interface (cas 142643c) utilisée sur la diapositive 8 et dans le PPTX. |
| `assets/charts/*.png` | Graphiques 2× transparents pour le PPTX : `global`, `genres`, `rejet`. |
| `assets/slides/slide-01.png` … `slide-08.png` | Captures de contrôle visuel des 8 diapositives. |
| `assets/fonts/` | Polices Web WOFF2 embarquées : Space Grotesk, Source Sans 3, IBM Plex Mono. |

### Fichiers sources (reconstruction)

| Fichier | Rôle |
|---|---|
| `content.py` | Source unique des notes orateur, transitions, Q&A, script de démo et durées. |
| `charts.py` | Générateurs SVG des trois graphiques : macro-F1 comparée, forêt par genre, courbes risque-couverture. |
| `style.css` | Système visuel complet du diaporama HTML (thème blanc, typographie, grille, impression). |
| `build_deck.py` | Construit `index.html`, le PDF, les captures de slides et les PNG des graphiques. |
| `pptx_helpers.py`, `pptx_slides_a.py`, `pptx_slides_b.py`, `build_pptx.py` | Construction de la version PowerPoint native (thème blanc). |
| `check_pptx.py` | Contrôle du PPTX : 8 slides, notes présentes, thème clair, cadres dans la page, débordements texte estimés. |
| `build_docs.py` | Régénère `notes_orateur.md` depuis `content.py`. |

---

## Structure en 8 diapositives

| # | Diapositive | Section | Durée | Fin cumulée |
|---:|---|---|---:|---:|
| 01 | Inférence hors genre | Ouverture | 0:45 | 0:45 |
| 02 | Plausible ne veut pas dire justifié | Le problème | 1:05 | 1:50 |
| 03 | Un protocole verrouillé, deux architectures | Protocole & architectures | 2:00 | 3:50 |
| 04 | Un gain réel, pas une révolution | Résultat principal | 1:15 | 5:05 |
| 05 | B gagne, mais pas partout | Transfert par genre | 1:30 | 6:35 |
| 06 | 80 % de couverture, 33 % d'erreurs résiduelles | Fiabilité & rejet | 1:25 | 8:00 |
| 07 | Quand la confiance se trompe | Limites & robustesse | 1:30 | 9:30 |
| 08 | Un meilleur lecteur. Pas encore un juge. | Démonstration & conclusion | 1:15 | 10:45 |

---

## Chiffres à connaître

| Indicateur | Valeur |
|---|---|
| Validation évaluée | 19 647 paires : 9 815 *matched*, 9 832 *mismatched* |
| Macro-F1 *matched* | A 0,585 · B 0,618 · Δ **+0,033** · IC [0,023 ; 0,043] |
| Macro-F1 *mismatched* | A 0,596 · B 0,618 · Δ **+0,022** · IC [0,013 ; 0,032] |
| Genres avec IC 99,5 % (Bonferroni) excluant zéro | **4 / 10**, meilleur gain : Face à face +0,064 |
| Seuil B *mismatched* | couverture **80,6 %** (7 924 paires), risque **33,3 %** |
| Seuil A *mismatched* | couverture 80,0 % (7 866 paires), risque 36,2 % |
| Sensibilité au coût (B, *mismatched*) | coûts égaux : seuil 0,334, couverture 100,0 % ; contradiction manquée 10× plus coûteuse : seuil 0,742, couverture 25,0 % |
| Graines (3 tirages, 37411 à 37413) | écart-type macro-F1 de B : 0,0049 *matched*, 0,0004 *mismatched* ; A déterministe (0,0000) |
| Contrôle systématique de style | 500 paires stratifiées (100 par genre), ponctuation retirée : exactitude A 59,8 %, B 58,6 % ; stabilité B 92,2 % |
| Latence unitaire (CPU, batch 1) | médiane A 1,3 ms · B 0,9 ms ; p95 2,1 ms / 1,4 ms |
| Cas 142643c | *matched*, Administration ; vérité Contradiction ; A et B prédisent Implication (54,8 % / 73,9 %) |
| Cas contrôlés artisanaux | style : A 3/8, B 5/8 ; quantité : A 5/8, B 2/8 |

Tous les chiffres sont issus de `evaluation/results.json`, `evaluation/report_diagnostics.json`, `evaluation/seed_variation.json`, `evaluation/systematic_controls.json` et `evaluation/latency.json`, et reflétés dans `contenu/chapitre3.tex` à `chapitre5.tex` et `tables/nli_final.tex`.

---

## Démonstration live

L'interface React locale se lance depuis la racine du projet :

```powershell
npm --prefix web run dev
```

Sinon, la capture `assets/interface_cas.png` sert de secours. La démo tient dans les 75 secondes de la diapositive 8 et suit trois gestes : **Comparer** (matched/mismatched, genres), **Relire** (cas 142643c, probabilités, clic sur « eliminate »), **Régler** (seuil de rejet, couverture/risque, retour au seuil de calibration). Le mémo de clics est détaillé dans `notes_orateur.md` ; il se suit pendant le script, sans paroles additionnelles.

---

## Reconstruire les livrables

Prérequis : Python 3.11+, `playwright` avec Chromium, `python-pptx`, `Pillow`, `PyMuPDF` (`fitz`). Pour le PPTX, `build_deck.py` doit avoir été lancé avant `build_pptx.py` afin de générer les PNG des graphiques.

```powershell
python -X utf8 presentation/build_deck.py    # index.html, PDF, captures, PNG graphiques
python -X utf8 presentation/build_pptx.py    # PPTX éditable (thème blanc)
python -X utf8 presentation/build_docs.py    # notes_orateur.md
python -X utf8 presentation/check_pptx.py    # contrôle PPTX (8 slides, notes, débordements)
```

### Contrôles rapides

```powershell
# PDF : nombre de pages et dimensions
python -X utf8 -c "import fitz; d=fitz.open(r'presentation/B01_Groupe2_Inference_Hors_Genre.pdf'); print(d.page_count, [(round(p.rect.width), round(p.rect.height)) for p in d][:1])"

# PPTX : nombre de slides, notes, cadres et débordements
python -X utf8 presentation/check_pptx.py
```

Attendu : **8 pages** PDF en 960 × 540 pt (16:9), **8 diapositives** PPTX avec notes, aucune alerte de débordement.

---

## Choix de conception

- **Thème blanc :** fond `#FFFFFF`, surfaces douces `#FAF8F2`, encre `#14201C`, bleu modèle A `#1F46B8`, terracotta modèle B `#B33B1F`, filets `#DED8CC`. Toutes les diapositives et tous les panneaux sont clairs ; la hiérarchie repose sur les filets, encadrés et accents colorés.
- **Typographie :** Space Grotesk pour les titres, Source Sans 3 pour le corps, IBM Plex Mono pour les étiquettes et chiffres de protocole.
- **Graphiques :** macro-F1 comparée avec IC appariés ; forêt par genre avec IC 99,5 % corrigés (Bonferroni, 10 comparaisons) ; courbes risque-couverture avec seuils gelés. Les architectures de la diapositive 3 sont présentées en cartes et flux natifs (HTML et PPTX).
- **Accessibilité :** jamais de couleur seule pour distinguer A et B (lettres + couleurs), textes alternatifs dans le PPTX, contrastes élevés sur fond clair, notes orateur complètes.
- **Honnêteté scientifique :** le gain compare deux chaînes complètes, les IC par genre sont corrigés par Bonferroni (99,5 %, 10 comparaisons), les 8 cas contrôlés sont artisanaux et complétés par 500 paires stratifiées, le coût éditorial réel n'est pas fixé par MultiNLI, le test officiel MultiNLI n'est pas utilisé.
- **Workflow :** étapes 01–06 et 08–11 suivies ; étape 07 (*Prompt Library Builder*) exclue car produit autonome sans lien avec le diaporama. Voir `dossier_workflow.md`.

---

*B01 · Groupe 2 · Décembre 2026*
