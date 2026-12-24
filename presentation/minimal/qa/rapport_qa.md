# Rapport de contrôle qualité · deck 6 diapositives

Contrôle hors ligne du HTML autonome, du PDF, du PPTX, des notes orateur et de la traçabilité des chiffres.

## Synthèse

- Statut : **PASS** (0 anomalie(s)).
- Diapositives : 6 ; 1920 x 1080 ; thème clair conservé (`#F6F1E7`, `#17251F`, `#2D6B4F`, `#4C5D54`), Georgia, Source Sans 3, IBM Plex Mono.
- Structure en 6 temps, sans diapositive-titre : Problématique (diapo 1), Données (2), Choix de méthode (3), Résultat (4), Interprétation (5), Décision finale (6).
- Chiffres affichés : diapositive 2 `392 702`, `9 815`, `9 832` ; diapositive 4 `+0,032`, `0,5856`, `0,6175` ; diapositive 6 `33,3 %`. Littéraux imposés par les légendes : `B01`, `macro-F1`, `142643c`.
- Tirets cadratins : 0. Mots bannis : 0. Accents : présents et contrôlés.
- Contraste encre / fond : 14.1:1 ; texte secondaire / fond : 6.2:1 ; accent / fond : 5.6:1.

## HTML autonome

- Taille : 86864 octets ; polices embarquées : loaded ; 2 polices WOFF2 intégrées ; 6 calques SVG inline.
- Aucune image raster dans cette version : les six visuels sont des SVG inline. Aucune requête externe.
- Mise à l'échelle : 0.6667 en 1280 x 720 ; 0.5208 en 1000 x 800 ; scène centrée sans défilement.
- Requêtes réseau : 1 (toutes locales) ; erreurs console : 0.
- Navigation testée : flèches, Début/Fin ; `N` ouvre et ferme les notes ; `F` passe en plein écran ; `Échap` ferme le plein écran.
- Captures de contrôle : `qa/slide-01.png` à `qa/slide-06.png` (1920 x 1080), `qa/html-1280x720.png`, `qa/html-1000x800.png` et `qa/contact-html.png`.

## Traçabilité des chiffres

- Diapositive 1 : identité `Projet B01 · MAAROUFI Rabie` présente en petit, aucun chiffre métrique.
- Diapositive 2 : corpus disponible et validations recalculés ci-dessous ; le texte précise qu'une partie seulement sert à ajuster le modèle.
- Diapositive 2 : {'available': 392702, 'fit': 124952, 'matched': 9815, 'mismatched': 9832} lus dans `audit/engineering.json` (`splits.train.rows`) et `evaluation/results.json` (`partitions.fit`, `splits.*.n`) ; V1 contrôlée sans quantité déformée dans `preprocess_stats.json`.
- Diapositive 3 : aucun chiffre.
- Diapositive 4 : 0,5856, 0,6175, +0,032 recalculés depuis `evaluation/results.json` (`splits.validation_mismatched.models.macroF1`) ; intervalle du gain `[0.0223, 0.0423]` qui exclut zéro ; écart matched `0.0404`.
- Diapositive 5 : cas `142643c` vérifié dans `evaluation/results.json` (vérité contradiction, B prédit implication) ; prémisse et hypothèse reprises du JSON.
- Diapositive 6 : risque `33,3 %` lu dans `evaluation/results.json` (`splits.validation_mismatched.models.alignment.rejection.risk`).

## PDF

- Pages : 6 ; format : [960.0, 540.0] pt (960 x 540, 16:9).
- Polices vectorielles nommées : AAAAAA+IBMPlexMono-Medium, BAAAAA+Georgia-Bold.
- Source Sans 3 (police variable) intégrée sous forme de glyphes Type3 sur 6 page(s).
- Aucune image raster sur la page 6 : visuels vectoriels uniquement.
- Texte extrait page par page : seuls les chiffres autorisés, accents et phrases clés contrôlés ; rendus `qa/pdf_render/slide-01.png` à `slide-06.png` et `qa/contact-pdf.png`.

## PPTX

- Diapositives : 6 ; format : [13.333, 7.5] in ; 16:9.
- Débordement mesuré sur les cadres de texte : 0.0 px ; mots hors page au rendu LibreOffice : 0 ; chevauchements de mots : 0.
- Notes orateur intégrées : 6 / 6 diapositives.
  - diapositive 1 : 1 illustration plein cadre, 9 cadres de texte natifs.
  - diapositive 2 : 1 illustration plein cadre, 13 cadres de texte natifs.
  - diapositive 3 : 1 illustration plein cadre, 11 cadres de texte natifs.
  - diapositive 4 : 1 illustration plein cadre, 10 cadres de texte natifs.
  - diapositive 5 : 1 illustration plein cadre, 9 cadres de texte natifs.
  - diapositive 6 : 1 illustration plein cadre, 8 cadres de texte natifs.
- Rendu de contrôle : `qa/pptx_render/slide-01.png` à `slide-06.png` et `qa/contact-pptx.png`.

## Notes orateur

- 1211 mots au total, dont 564 mots de script oral ; six sections minutées (40 s, 50 s, 50 s, 45 s, 50 s, 45 s), jusqu'à 4:40 de parole.
- Repères de secours pour le jury lus dans `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json` et `preprocess_stats.json`.
- Analyse `human-writer-fr` : score 16/100 (LOW_RISK), 0 tiret cadratin, accents complets.

## Assets réels intégrés

- SVG inline dessinés localement pour les six scènes (exemple lundi/matin, flux de données, loupe et correspondance, barres, cas réel, chaîne de décision) depuis la palette du deck.
- Sources de vérité : `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json`, `preprocess_stats.json`.

## Anomalies

- Aucune.
