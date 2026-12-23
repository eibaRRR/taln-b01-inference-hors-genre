# Rapport de contrôle qualité · deck minimaliste

Contrôle hors ligne du HTML autonome, du PDF, du PPTX, des notes orateur et de la traçabilité des chiffres.

## Synthèse

- Statut : **PASS** (0 anomalie(s)).
- Diapositives : 8 ; 1920 x 1080 ; palette crème `#F6F1E7`, encre `#17251F`, accent `#2D6B4F`, secondaire `#4C5D54`.
- Repères affichés : diapositive 1 identité complète ; diapositive 4 `0,5856`, `0,6175`, `+0,032`, `+0,040` ; diapositive 5 dix genres et `5 genres sur 10` ; diapositive 6 `0,445`, `80,6 %`, `33,3 %` ; diapositive 7 `142643c`, `58,3 %`, `73,9 %` ; diapositive 8 capture réelle et trois chiffres de clôture.
- Tirets cadratins : 0. Mots bannis : 0. Accents : présents et contrôlés.
- Contraste encre / fond : 14.1:1 ; texte secondaire / fond : 6.2:1 ; accent / fond : 5.6:1.

## HTML autonome

- Taille : 351865 octets ; polices embarquées : loaded ; 2 polices WOFF2 intégrées.
- Capture réelle embarquée : `presentation\assets\interface_cas.png`, PNG [1800, 1313], data URI, SHA-256 `cfd8ee7756385216…` identique au fichier source. 1 image dans le HTML.
- Graphiques vectoriels générés depuis les JSON : forest plot (12 points : 10 genres + 2 légende) et courbe risque-couverture (3 tracés).
- Mise à l'échelle : 0.6667 en 1280 x 720 ; 0.5208 en 1000 x 800 ; scène centrée sans défilement.
- Requêtes réseau : 1 (toutes locales) ; erreurs console : 0.
- Navigation testée : flèches, Espace, Page suivante/précédente, Début/Fin ; `N` ouvre et ferme les notes ; `F` passe en plein écran ; `Échap` ferme le plein écran.
- Captures de contrôle relues : `qa/slide-01.png` à `qa/slide-08.png` (1920 x 1080), `qa/html-1280x720.png`, `qa/html-1000x800.png` et `qa/contact-html.png`.

## Traçabilité des chiffres

- Diapositive 1 : identité `MAAROUFI Rabie · Module TALN · Tuteur EMSI : Soumaya LOUKILI` présente.
- Diapositive 2 : paire `522e` (`travel`, implication) reprise de `evaluation/results.json` (`examples`).
- Diapositive 3 : `65 000`, `429`, `1 486 723` recalculés depuis `results.json` (`models`) ; `48`, `68/32` vérifiés dans `evaluate_nli.py` (`width=48`, `max_lengths = (68, 32)`).
- Diapositive 4 : 0,5856, 0,6175, +0,032, +0,040 recalculés depuis `results.json` (`splits.*.models.macroF1`).
- Diapositive 5 : 5 intervalles excluent zéro, 5 le traversent, niveau Bonferroni 0.995 ; dix noms de genres présents.
- Diapositive 6 : seuil 0,445, couverture 80,6 %, risque B 33,3 %, risque A 37,0 %, 7924 paires gardées sur 9832 lus dans `results.json`.
- Diapositive 7 : cas `142643c`, vérité `contradiction`, probabilités A 58,3 % et B 73,9 % lues dans `results.json` ; recouvrement lexical 0,75 lu dans `audit/engineering.json`.
- Diapositive 8 : capture réelle `142643c` et chiffres de clôture `+0,032`, `5 genres sur 10`, `33,3 %` recalculés depuis les JSON.

## PDF

- Pages : 8 ; format : [960.0, 540.0] pt (960 x 540, 16:9).
- Polices vectorielles nommées : AAAAAA+IBMPlexMono-Medium, BAAAAA+Georgia-Bold, MAAAAA+Georgia, NAAAAA+Georgia-Italic.
- Source Sans 3 (police variable) intégrée sous forme de glyphes Type3 sur 7 page(s).
- Capture d'interface incorporée en image sur la page 8 (1 image). Graphiques en vectoriel.
- Texte extrait page par page : chiffres autorisés, accents et phrases clés contrôlés ; rendus de contrôle `qa/pdf_render/slide-01.png` à `slide-08.png` et `qa/contact-pdf.png`.

## PPTX

- Diapositives : 8 ; format : [13.333, 7.5] in ; 16:9.
- Débordement mesuré sur les cadres de texte : 0.0 px ; mots hors page au rendu LibreOffice : 0 ; chevauchements de mots : 0.
- Notes orateur intégrées : 8 / 8 diapositives.
- Composition par diapositive :
  - diapositive 1 : 1 illustration plein cadre, 6 cadres de texte natifs.
  - diapositive 2 : 1 illustration plein cadre, 7 cadres de texte natifs.
  - diapositive 3 : 1 illustration plein cadre, 23 cadres de texte natifs.
  - diapositive 4 : 1 illustration plein cadre, 10 cadres de texte natifs.
  - diapositive 5 : 1 illustration plein cadre, 26 cadres de texte natifs.
  - diapositive 6 : 1 illustration plein cadre, 20 cadres de texte natifs.
  - diapositive 7 : 1 illustration plein cadre, 20 cadres de texte natifs.
  - diapositive 8 : 1 illustration plein cadre, 14 cadres de texte natifs.
- Rendu de contrôle : `qa/pptx_render/slide-01.png` à `qa/pptx_render/slide-08.png` et `qa/contact-pptx.png`, relus visuellement.

## Notes orateur

- 2325 mots au total, dont 959 mots de script oral ; huit sections minutées de 0:00 à 9:20 ; repères chiffrés issus de `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json` et `preprocess_stats.json`.
- Relances publiques à chaque diapositive, avec pauses et réponses attendues.
- Analyse `human-writer-fr` : score 14/100 (LOW_RISK), 0 tiret cadratin, accents complets.

## Assets réels intégrés

- `presentation/assets/interface_cas.png` : capture réelle du tableau de bord, embarquée dans le HTML (data URI) et le PPTX (calque plein cadre + PDF).
- `evaluation/results.json` et `evaluation/report_diagnostics.json` : forest plot par genre et courbe risque-couverture régénérés en SVG vectoriel dans la palette du deck (PDF et PPTX compris).
- `contenu/chapitre2.tex` et `evaluate_nli.py` : architecture simplifiée A / B (canaux TF-IDF, alignement, quatre comparaisons, pooling, dimension 48, troncature 68/32).

## Anomalies

- Aucune.
