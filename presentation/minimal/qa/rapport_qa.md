# Rapport de contrôle qualité · deck 6 diapositives

Contrôle hors ligne du HTML autonome, du PDF, du PPTX, des notes orateur et de la traçabilité des chiffres.

## Synthèse

- Statut : **PASS** (0 anomalie(s)).
- Diapositives : 6 ; 1920 x 1080 ; thème clair conservé (`#F6F1E7`, `#17251F`, `#2D6B4F`, `#4C5D54`), Georgia, Source Sans 3, IBM Plex Mono.
- Structure en 5 temps explicitement étiquetés en micro-caption : Problématique (diapo 2), Data (3), Décision et interprétation (4), Résultat (5), Choix de décision (6).
- Chiffres affichés : diapositive 3 `392 702`, `9 815`, `9 832` ; diapositive 5 `+0,032`, `0,5856`, `0,6175` ; diapositive 6 `33,3 %`. Littéraux imposés par les légendes : `V1`, `8:53`, `142643c`.
- Tirets cadratins : 0. Mots bannis : 0. Accents : présents et contrôlés.
- Contraste encre / fond : 14.1:1 ; texte secondaire / fond : 6.2:1 ; accent / fond : 5.6:1.

## HTML autonome

- Taille : 330927 octets ; polices embarquées : loaded ; 2 polices WOFF2 intégrées ; 6 calques SVG inline.
- Capture réelle embarquée : `presentation\assets\interface_cas.png`, PNG [1800, 1313], data URI, SHA-256 `cfd8ee7756385216…` identique au fichier source. 1 image dans le HTML, sur la diapositive 6.
- Mise à l'échelle : 0.6667 en 1280 x 720 ; 0.5208 en 1000 x 800 ; scène centrée sans défilement.
- Requêtes réseau : 1 (toutes locales) ; erreurs console : 0.
- Navigation testée : flèches, Début/Fin ; `N` ouvre et ferme les notes ; `F` passe en plein écran ; `Échap` ferme le plein écran.
- Captures de contrôle : `qa/slide-01.png` à `qa/slide-06.png` (1920 x 1080), `qa/html-1280x720.png`, `qa/html-1000x800.png` et `qa/contact-html.png`.

## Traçabilité des chiffres

- Diapositive 1 : identité `MAAROUFI Rabie · Module TALN · Tuteur EMSI : Soumaya LOUKILI` présente, aucun chiffre.
- Diapositive 2 : aucun chiffre.
- Diapositive 3 : {'train': 392702, 'matched': 9815, 'mismatched': 9832} lus dans `audit/engineering.json` (`splits.train.rows`) et `evaluation/results.json` (`splits.*.n`) ; V1 contrôlée sans quantité déformée ni mot créé dans `preprocess_stats.json`.
- Diapositive 4 : aucun chiffre.
- Diapositive 5 : 0,5856, 0,6175, +0,032 recalculés depuis `evaluation/results.json` (`splits.validation_mismatched.models.macroF1`) ; intervalle du gain `[0.0223, 0.0423]` qui exclut zéro.
- Diapositive 6 : risque `33,3 %` lu dans `evaluation/results.json` (`splits.validation_mismatched.models.alignment.rejection.risk`) ; cas `142643c` vérifié comme contradiction ; capture réelle `presentation/assets/interface_cas.png`.

## PDF

- Pages : 6 ; format : [960.0, 540.0] pt (960 x 540, 16:9).
- Polices vectorielles nommées : AAAAAA+Georgia-Bold, BAAAAA+IBMPlexMono-Medium.
- Source Sans 3 (police variable) intégrée sous forme de glyphes Type3 sur 6 page(s).
- Capture d'interface incorporée en image sur la page 6 (1 image). Graphiques en vectoriel.
- Texte extrait page par page : seuls les chiffres autorisés, accents et phrases clés contrôlés ; rendus `qa/pdf_render/slide-01.png` à `slide-06.png` et `qa/contact-pdf.png`.

## PPTX

- Diapositives : 6 ; format : [13.333, 7.5] in ; 16:9.
- Débordement mesuré sur les cadres de texte : 0.0 px ; mots hors page au rendu LibreOffice : 0 ; chevauchements de mots : 0.
- Notes orateur intégrées : 6 / 6 diapositives.
  - diapositive 1 : 1 illustration plein cadre, 4 cadres de texte natifs.
  - diapositive 2 : 1 illustration plein cadre, 6 cadres de texte natifs.
  - diapositive 3 : 1 illustration plein cadre, 13 cadres de texte natifs.
  - diapositive 4 : 1 illustration plein cadre, 16 cadres de texte natifs.
  - diapositive 5 : 1 illustration plein cadre, 10 cadres de texte natifs.
  - diapositive 6 : 1 illustration plein cadre, 6 cadres de texte natifs.
- Rendu de contrôle : `qa/pptx_render/slide-01.png` à `slide-06.png` et `qa/contact-pptx.png`.

## Notes orateur

- 1075 mots au total, dont 489 mots de script oral pour 5 minutes ; six sections minutées de 0:00 à 5:00.
- Repères de secours pour le jury lus dans `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json` et `preprocess_stats.json`.
- Analyse `human-writer-fr` : score 14/100 (LOW_RISK), 0 tiret cadratin, accents complets.

## Assets réels intégrés

- `presentation/assets/interface_cas.png` : capture réelle du tableau de bord, onglet Cas annotés, cas `142643c`, embarquée dans le HTML (data URI), le PDF et le PPTX (calque plein cadre).
- SVG inline dessinés localement pour les six scènes (pont, pictogrammes, flux de données, loupe et va-et-vient, barres, signal) depuis la palette du deck.
- Sources de vérité : `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json`, `preprocess_stats.json`.

## Anomalies

- Aucune.
