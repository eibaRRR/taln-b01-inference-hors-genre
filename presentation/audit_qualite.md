# Audit qualité · Inférence hors genre

**Projet :** B01 · Groupe 2 · TALN · décembre 2026  
**Périmètre :** `presentation/` : diaporama HTML/PDF/PPTX (8 diapositives), notes orateur, fiche participant, README, dossier de workflow.  
**Dernière passe :** 23 décembre 2026, correction Bonferroni et ajout des résultats complémentaires.

---

## 1. Résumé

Le support tient les contraintes fixées : **8 diapositives exactement**, en français, thème blanc, durée cible **10 min 45** (645 s), cohérence chiffrée avec `RAPPORT.pdf` et les fichiers d'évaluation du projet. La dernière passe remplace les intervalles par genre à 95 % par les intervalles à **99,5 % corrigés pour dix comparaisons (Bonferroni)**, actualise le décompte à **4/10**, ajoute les contrôles mesurés (graines, 500 paires stratifiées, latence unitaire, sensibilité au coût) et retire des notes orateur les promesses de travail futur déjà réalisé.

## 2. Grille de revue du workflow

| Dimension | Note /10 | Constat |
|---|:---:|---|
| Storytelling et arc narratif | 8,8 | Fil rouge clair de la question éditoriale au risque résiduel ; protocole + architectures et démo + conclusion tiennent en 8 slides sans perdre la preuve. |
| Solidité et exactitude des données | 9,5 | Chiffres tracés dans les JSON d'évaluation ; cas 142643c replacé dans *matched / administration* ; IC par genre corrigés par Bonferroni. |
| Design et hiérarchie visuelle | 8,8 | Thème blanc cohérent ; hiérarchie par filets, encadrés doux et accents bleu / terracotta ; slide 03 et slide 07 denses mais ordonnées. |
| Lisibilité et accessibilité | 8,5 | Corps de texte lisible en projection ; quelques micro-textes restent petits (6,7 à 7,4 pt en PPTX sur les slides 02 et 08) ; la couleur est toujours doublée par un libellé. |
| Rythme et minutage | 9,0 | 10:45 (645 s) ; démo intégrée aux 75 s de la diapositive 8 ; script à 113 mots/min en moyenne. |
| Démonstration et robustesse | 8,7 | Démo courte en 3 gestes, secours par capture sur la slide 08 ; environnement local à préparer. |
| Fiche participant | 8,6 | Dense mais utile ; lecture du risque, des IC corrigés et des contrôles complémentaires clarifiée. |
| Traçabilité et reproductibilité | 9,2 | Builds scriptés, source unique `content.py`, contrôle de débordement PPTX automatisé, nombre de slides vérifié. |

## 3. Audit de prose française (`human-writer-fr`)

Analyse `analyze.py --lang fr --type technical` (plus le score est bas, moins le texte présente de marqueurs d'écriture artificielle ; seuil LOW_RISK ≤ 24) :

| Document | Avant nettoyage | Après dernière passe | Verdict |
|---|---:|---:|---|
| `notes_orateur.md` | 43 / 100 | **14 / 100** | LOW_RISK |
| `fiche_participant.md` | 25 / 100 | **10 / 100** | LOW_RISK |
| `README.md` | 12 / 100 | **1 / 100** | LOW_RISK |
| `dossier_workflow.md` | 20 / 100 | **8 / 100** | LOW_RISK |

Contrôles associés :

- **Tirets cadratins :** 16 (notes), 11 (fiche), 2 (README), 22 (dossier) avant nettoyage ; **0** dans les livrables rédigés et les sources après correction. Le générateur `build_docs.py` n'en émet plus.
- **Accents :** ratio d'accents au-dessus du plancher sur les quatre documents ; aucun texte désaccentué.
- **Longueur des phrases :** écart-type supérieur au seuil sur les quatre documents ; les phrases orales trop longues ont été scindées.
- **Vocabulaire :** les seuls termes encore signalés par le lexique de règles sont « Transformer » (nom d'architecture) et « voyage » (genre MultiNLI « Guide de voyage ») ; ce sont des termes de domaine, pas des tics de langage.
- **Notes orateur :** les contrôles réalisés sont racontés à la première personne et au passé ; les promesses de travaux déjà réalisés (graines multiples, extension des cas contrôlés) ont été retirées et remplacées par les résultats mesurés (3 graines, 500 paires stratifiées, 4 cas de quantité restant manuels).
- **Faits et chiffres :** les valeurs verrouillées n'ont pas bougé (macro-F1 A 0,5849/0,5956, B 0,6180/0,6175 ; écarts +0,033 [0,023 ; 0,043] et +0,022 [0,013 ; 0,032] ; comptes appariés 4 702 / 1 156 / 1 381 / 2 593 ; couverture 80,6 % sur 7 924 paires ; risque 33,3 % ; ECE et AURC ; cas 142643c à 54,8 % et 73,9 % ; 1 486 723 paramètres ; 77 s et 576 s).

## 4. Corrections de la dernière passe

| Point | Correction appliquée |
|---|---|
| Bonferroni | IC par genre passés à 99,5 % (10 comparaisons) dans `charts.py`, les slides 5 et 8 (HTML et PPTX), les textes alternatifs et le graphique `genres.png`. Décompte « 4/10 » ; *Lettres* passe dans les intervalles qui traversent zéro ; deltas affichés alignés sur `GenreTable` (+0,043 Téléphone, +0,021 Presse Slate). |
| Sensibilité au coût | Bloc ajouté sur la diapositive 6 : modèle B, *mismatched*, seuil 0,334 et couverture 100,0 % à coûts égaux ; seuil 0,742 et couverture 25,0 % si une contradiction manquée coûte 10 fois plus cher ; limite rappelée (MultiNLI ne fixe pas le coût éditorial). |
| Robustesse | Diapositive 7 complétée : 500 paires stratifiées (100 par genre), ponctuation retirée, exactitude A 59,8 %, B 58,6 %, stabilité B 92,2 % ; 3 graines, écart-type macro-F1 de B 0,0049 *matched* et 0,0004 *mismatched*, A déterministe ; latence unitaire CPU médiane A 1,3 ms, B 0,9 ms, p95 2,1 / 1,4 ms. |
| Conclusion | Diapositive 8 : 4/10 genres avec IC 99,5 % excluant zéro, six incertains ; prochaines étapes sans répétition des travaux déjà faits. |
| Notes et Q&R | `content.py` mis à jour : slide 5 (Bonferroni), slide 6 (coût), slide 7 (500 paires, graines, latence), slide 8 (4/10 et suite) ; Q&R Q1, Q6, Q8 et Q9 alignées. |
| Documentation | `README.md`, `fiche_participant.md` et `dossier_workflow.md` actualisés (4/10, IC 99,5 %, nouveaux résultats, prochaines étapes). |

## 5. Contrôles de sortie

Reconstruction exécutée dans l'ordre imposé :

```text
python -X utf8 presentation/build_deck.py
python -X utf8 presentation/build_pptx.py
python -X utf8 presentation/build_docs.py
python -X utf8 presentation/check_pptx.py
```

Résultats :

- **HTML :** `index.html` contient 8 sections de slide, total 10 min 45. Navigation Playwright vérifiée (8 slides, flèches, tiroir de notes `N`, fermeture `Échap`, note de la slide 5 avec Bonferroni), aucune erreur JavaScript.
- **PDF :** 8 pages, 960 × 540 pt (16:9), sans élément d'interface.
- **PPTX :** 8 diapositives, format 13,333 × 7,5 in, fonds non blancs : aucun, hors cadre : aucun, **0 alerte de débordement**. Rendu LibreOffice converti en PDF puis contrôlé page par page (8 pages), dont les slides 5 à 8 après modification.
- **Texte extrait du PPTX :** contient `4/10` (1 occurrence), `99,5 %` (4), `500` (3), `0,0049` (2), `1,3 ms` (2), `92,2 %` (2). Les anciens décomptes à cinq genres, la mention d'une graine unique et les promesses de répétition sur des graines multiples ou d'extension des cas contrôlés sont absents du PPTX, de l'HTML et des notes.
- **Rédaction :** 0 tiret cadratin dans les 19 fichiers texte de `presentation/` après ajout du présent audit.
- **Débit oral :** 1 218 mots pour 645 s, soit 113 mots/min en moyenne ; pics à 125 mots/min sur les slides 3 et 6, à surveiller à la répétition mais compatibles avec le minutage.

## 6. Points résiduels assumés

1. **Micro-textes PPTX :** quelques mentions secondaires restent entre 6,7 et 7,4 pt sur les slides 02 et 08. Elles sont lisibles à l'écran mais restent le point de lisibilité le plus faible du rendu PowerPoint.
2. **Densité :** la slide 03 cumule protocole et architectures, la slide 07 cumule cas réel et quatre blocs de robustesse. Le découpage en 8 slides l'impose ; les notes portent le développement oral.
3. **Portée scientifique :** les 8 cas artisanaux ne donnent pas un taux d'erreur (complétés par les 500 paires stratifiées) ; les 4 cas de quantité restent manuels ; le coût éditorial réel n'est pas fixé par MultiNLI ; le test officiel n'est pas utilisé.
4. **Polices :** le PPTX emploie des polices système (Trebuchet MS, Arial, Consolas) et le HTML les polices embarquées du projet ; la mise en page reste identique, la graisse peut varier légèrement.
