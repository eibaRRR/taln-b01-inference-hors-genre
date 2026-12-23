# Dossier de fabrication · Inférence hors genre

**Projet :** B01 · Groupe 2 · TALN · décembre 2026  
**Support :** présentation orale de projet, 8 diapositives, français, thème blanc, durée cible **10 min 45** hors questions.  
**Méthode :** `presentation-workflow-builder`, adaptée à un rendu unique HTML interactif + PDF + PowerPoint éditable.

---

## 1. Ce qui a été suivi : vue d'ensemble

| Étape du workflow | Statut | Livrable ou trace dans ce dossier |
|---|---|---|
| **01 · Strategy Architect** | Fait | Cadrage, message central, cible, promesse, arc narratif (§2). |
| **02 · Presentation Architect** | Fait | Architecture 8 diapositives, minutage, rôle de chaque slide (§3). |
| **03 · Slide Designer** | Fait | Système visuel blanc, palette, typographie, grille, règles de lisibilité (§4). |
| **04 · Content Writer** | Fait | Titres-assertions, contenus et chiffres sourcés sur le projet (§5). |
| **05 · Demo Designer** | Fait | Démonstration en 3 gestes, déroulé minuté, plan de secours (§6). |
| **06 · Frameworks Builder** | Fait | Cadre **4R** : Résultat, Répartition, Réglage, Relecture (§7). |
| **07 · Prompt Library Builder** | **Hors périmètre** | Produit autonome sans rapport avec le diaporama ; exclu volontairement (§8). |
| **08 · Handout Designer** | Fait | `fiche_participant.md` : synthèse imprimable, glossaire, 4R, plan d'action (§9). |
| **09 · Executive Reviewer** | Fait | Revue critique notée, sans réécriture (§10). |
| **10 · Executive Rewriter** | Fait | Corrections ciblées issues de la revue, intégrées aux builds (§11). |
| **11 · Final Polish** | Fait | Contrôles finaux, économie de mots, cohérence des versions (§12). |

---

## 2. Étape 01 · Stratégie

### Message central

> **Un meilleur lecteur, pas encore un juge.** Le réseau d'alignement améliore réellement la macro-F1 hors genre, mais le risque résiduel reste trop élevé pour automatiser la décision éditoriale.

### Public et contexte

- **Public :** enseignant et camarades de la promotion TALN ; connaissent la classification de texte et les métriques, pas nécessairement le protocole MultiNLI ni la calibration.
- **Contexte :** soutenance orale de projet, **8 diapositives**, prise de parole unique d'environ 11 minutes, suivie de questions.
- **Ce que le public sait déjà :** notion de modèle supervisé, probabilités, jeu de validation.
- **Ce qu'il ignore :** la différence *matched* / *mismatched*, la contamination par prémisses, la calibration par température et le rejet à couverture cible.
- **Attente :** un résultat chiffré, lisible, honnête sur ses limites, et une démonstration concrète.
- **Résistance probable :** « encore un modèle qui surpromet sur un benchmark » ; « pourquoi un si petit réseau ? » ; « pourquoi 33 % d'erreurs alors que l'ECE est basse ? ».

### Objectif de transformation

Faire passer le public de « compare deux modèles sur MultiNLI » à « voici un protocole verrouillé, un gain réel mais non uniforme, et un risque résiduel qui impose la relecture humaine ». Concrètement, à la fin, l'auditoire doit pouvoir citer trois chiffres : **+0,022**, **80,6 %**, **33,3 %**.

### Promesse et fil rouge

- **Promesse d'ouverture :** une question d'éditeur : *une conclusion tient-elle encore quand le texte change de genre ?*
- **Fil rouge :** de la prédiction probabiliste à la décision de relecture.
- **Preuve de valeur :** chiffres exacts issus de `evaluation/results.json`, protocole gelé, interface réelle alimentée par les mêmes données.
- **Clôture :** les trois chiffres, les prochaines étapes, la méthode 4R et la formule « un meilleur lecteur, pas encore un juge ».

---

## 3. Étape 02 · Architecture des 8 diapositives

| # | Rôle dans l'argumentation | Titre affiché | Temps | Fin cumulée |
|--:|---|---|---:|---:|
| 01 | Accroche, promesse, trois chiffres d'entrée | Inférence hors genre. | 0:45 | 0:45 |
| 02 | Poser le problème éditorial et les trois relations | Plausible ne veut pas dire justifié. | 1:05 | 1:50 |
| 03 | Verrouiller le protocole et présenter les deux architectures (fusion) | Un protocole verrouillé, deux architectures. | 2:00 | 3:50 |
| 04 | Donner le résultat principal et sa lecture mesurée | Un gain réel, pas une révolution. | 1:15 | 5:05 |
| 05 | Décomposer par genre et contrôler le recouvrement | B gagne, mais pas partout. | 1:30 | 6:35 |
| 06 | Confronter calibration, couverture et risque résiduel | 80 % de couverture, 33 % d'erreurs résiduelles. | 1:25 | 8:00 |
| 07 | Illustrer par un cas réel et huit cas contrôlés | Quand la confiance se trompe. | 1:30 | 9:30 |
| 08 | Montrer l'outil, synthétiser, limiter et ouvrir (fusion) | Un meilleur lecteur. Pas encore un juge. | 1:15 | 10:45 |

**Arc narratif :** question (01) → problème (02) → méthode (03) → preuve principale (04) → granularité et robustesse (05–07) → usage, synthèse et limites (08).  
**Fusions assumées :** protocole + architectures sur la diapositive 03 ; démonstration + conclusion sur la diapositive 08, pour tenir en 8 diapositives sans perdre de preuve.  
**Diversité visuelle :** thème blanc uniforme, cartes blanches et panneaux doux, accents bleu (A) / terracotta (B), trois graphiques distincts, flux d'architecture en cartes, capture d'interface réelle.  
**Total minuté :** 45 + 65 + 120 + 75 + 90 + 85 + 90 + 75 = **645 secondes = 10:45**.

---

## 4. Étape 03 · Design et identité visuelle

Le langage visuel reprend celui de l'interface du projet, pour que le diaporama et la démo semblent un seul produit. La contrainte de thème **entièrement blanc** est appliquée au HTML, au PDF et au PPTX : aucun fond sombre ni panneau sombre.

### Palette

| Rôle | Couleur |
|---|---|
| Fond des diapositives | `#FFFFFF` (blanc) |
| Surfaces douces (panneaux, cartes secondaires) | `#FAF8F2` |
| Surfaces d'alerte douce | `#FCF3EF` (encadré éditorial), `#FBEEE9` |
| Encre principale | `#14201C` |
| Texte secondaire | `#58645E` et `#7C867F` |
| Bleu · modèle A | `#1F46B8` (doubles `#EEF3FF`, `#C9D7F8`) |
| Terracotta · modèle B et alertes | `#B33B1F` (doubles `#FBEEE9`, `#E9CEC3`) |
| Filets et séparateurs | `#DED8CC`, `#ECE7DD` |
| Accent ponctuel | `#D9552D` |

### Typographie

- **Titres :** Space Grotesk (HTML), remplacée par Trebuchet MS dans le PPTX pour rester lisible sans installation de police.
- **Texte courant :** Source Sans 3 (HTML), Arial dans le PPTX.
- **Étiquettes, kickers et chiffres de protocole :** IBM Plex Mono (HTML), Consolas dans le PPTX.
- **Échelle :** titres de slide 28–30 pt (HTML px équivalents), titres de cartes 13–18 pt, corps 9–11 pt, notes et légendes 7–8,5 pt ; hiérarchie tenue par les filets, les encadrés et les accents, sans aplat sombre.

### Grille et principes

- Format 16:9, marge extérieure 64 px sur une base 1280 × 720.
- Filet de tête à `y = 151`, pied de page à `y = 674`.
- Paires A/B toujours identifiées par **lettre + couleur** (bleu / terracotta), jamais par la couleur seule.
- Graphiques dessinés en SVG puis exportés en PNG 2× pour le PPTX ; la version HTML les garde vectoriels.
- Accessibilité : contrastes élevés sur fond blanc, textes alternatifs (`descr`) sur les images PPTX, information portée par des libellés explicites, notes orateur complètes.
- Version imprimable : `@page` 13,333 × 7,5 in, sans barre de progression ni contrôles d'interface.

---

## 5. Étape 04 · Contenu

### Principes de rédaction

- **Huit diapositives, une idée par slide :** chaque slide porte une assertion et une preuve ; les développements secondaires sont fusionnés ou déplacés dans les notes orateur.
- **Titres-assertions :** chaque titre énonce ce que la slide démontre (« Un gain réel, pas une révolution. », « B gagne, mais pas partout. ») et non le thème vague.
- **Un chiffre, une preuve :** chaque affirmation chiffrée renvoie à `evaluation/results.json` et aux chapitres 3 à 5 du rapport.
- **Arrondis cohérents :** les graphiques et cartes affichent 3 décimales pour les scores et 1 décimale pour les pourcentages ; les notes orateur donnent les mêmes valeurs.
- **Nuances conservées :** le gain compare deux chaînes complètes (pas une ablation de l'attention) ; *matched* et *mismatched* diffèrent aussi par le contenu ; les intervalles par genre sont corrigés par Bonferroni (99,5 %, 10 comparaisons) ; les 8 cas contrôlés sont artisanaux et complétés par 500 paires stratifiées ; le coût éditorial réel n'est pas fixé par MultiNLI.
- **Vérification factuelle :** le cas `142643c` appartient bien à *matched*, genre *administration*, avec une vérité *Contradiction*. Il n'est jamais présenté comme *mismatched*.
- **Pas de surpromesse :** le mot « juge » est réservé à la négation ; « relecture », « alerte », « décision humaine » structurent la conclusion.

### Chiffres verrouillés

| Donnée | Valeur |
|---|---|
| Paires de validation évaluées | 19 647 (9 815 matched, 9 832 mismatched) |
| Macro-F1 matched | A 0,585 · B 0,618 · Δ +0,033 · IC [0,023 ; 0,043] |
| Macro-F1 mismatched | A 0,596 · B 0,618 · Δ +0,022 · IC [0,013 ; 0,032] |
| Paires mismatched A et B justes / A seul / B seul / deux faux | 4 702 / 1 156 / 1 381 / 2 593 |
| Genres à IC 99,5 % (Bonferroni) excluant zéro | 4 / 10 (meilleur : Face à face +0,064) |
| ECE après calibration | A 0,007 / 0,017 · B 0,016 / 0,017 (matched / mismatched) |
| Seuil B mismatched | couverture 80,6 % · 7 924 paires · risque 33,3 % |
| Seuil A mismatched | couverture 80,0 % · 7 866 paires · risque 36,2 % |
| Cas 142643c | A Implication 54,8 % · B Implication 73,9 % · vérité Contradiction |
| Retrait de « eliminate » | +0,140 de probabilité pour Implication (modèle B) |
| Cas contrôlés | style A 3/8, B 5/8 (stable et juste : A 1/4, B 2/4) ; quantité A 5/8, B 2/8 |
| Contrôle systématique de style | 500 paires stratifiées (100 par genre), ponctuation retirée : exactitude A 59,8 %, B 58,6 % ; stabilité B 92,2 % |
| Graines (3 tirages, 37411 à 37413) | écart-type macro-F1 de B : 0,0049 matched, 0,0004 mismatched ; A déterministe (0,0000) |
| Latence unitaire (CPU, batch 1) | médiane A 1,3 ms, B 0,9 ms ; p95 2,1 ms / 1,4 ms |
| Sensibilité au coût (B, mismatched) | coûts égaux : seuil 0,334, couverture 100,0 % ; contradiction 10× plus coûteuse : seuil 0,742, couverture 25,0 % |

---

## 6. Étape 05 · Démonstration

- **Support :** application React locale (`web/`), onglets *Comparatif*, *Cas annotés*, *Seuil de rejet*, *Protocole*, *Audit des données*. Elle lit le JSON évalué et n'entraîne rien dans le navigateur.
- **Intégration :** la démonstration et la conclusion partagent la **diapositive 8** ; les clics s'intègrent aux 75 secondes du script (comparer ≈ 20 s, relire ≈ 25 s, régler ≈ 20 s, conclusion ≈ 10 s) et ne s'ajoutent pas au minutage. Le mémo de clics est détaillé dans `notes_orateur.md`.
- **Trois gestes :** comparer (matched/mismatched, genre), relire (142643c, probabilités, clic sur « eliminate »), régler (seuil, couverture/risque, retour au seuil de calibration).
- **Préparation :** lancer `npm --prefix web run dev` avant la séance, ou ouvrir le build local ; vérifier que le seuil est revenu à la calibration.
- **Plan de secours :** capture réelle `assets/interface_cas.png` intégrée à la diapositive 8 et au PPTX ; si la démo échoue, raconter les trois gestes sans cliquer. Le PDF et la fiche participant servent aussi de filet.

---

## 7. Étape 06 · Cadre 4R

Le cadre choisi est **4R** : quatre mouvements qui structurent à la fois la présentation et la décision éditoriale.

| | Mouvement | Question | Application au projet |
|---|---|---|---|
| **R** | **Résultat** | Quel est le gain, et est-il réel ? | +0,022 de macro-F1 hors genre pour B, IC [0,013 ; 0,032] ; +0,033 sur matched. |
| **R** | **Répartition** | Où le gain se concentre-t-il ? Où manque-t-il ? | 4 genres sur 10 avec IC 99,5 % (Bonferroni) excluant zéro ; 2 593 paires fausses pour A et B ; contrôle hors prémisses vues. |
| **R** | **Réglage** | Qu'est-ce qui a été appris, puis gelé ? | Température et seuil visant 80 % de couverture appris sur la calibration, gelés avant les validations. |
| **R** | **Relecture** | Que reste-t-il à décider par un humain ? | 80,6 % de couverture mais 33,3 % de risque résiduel ; le seuil alerte, l'humain décide. |

Le 4R est rappelé sur la diapositive 8 (carte « Méthode · 4R ») et repris dans la fiche participant comme grille de questionnement.

---

## 8. Étape 07 · Pourquoi elle est exclue

La phase **07 · Prompt Library Builder** produit une bibliothèque autonome de 50 prompts exécutifs, des templates et des cartes à imprimer. Elle est explicitement définie dans le workflow comme **un produit séparé, sans lien avec le diaporama**.

Décisions :

- **Aucun livrable de prompts** n'est produit ici : ce n'est ni demandé par l'utilisateur, ni utile à la soutenance, ni cohérent avec un dossier de présentation de projet TALN.
- En conséquence, le volet « 10 prompts de la phase 07 » de la fiche participant (étape 08) est **volontairement omis** et remplacé par un glossaire, une grille 4R et des questions de transfert adaptées au projet.
- Cette exclusion est tracée pour éviter toute ambiguïté : les étapes 01–06 et 08–11 sont complètes ; l'étape 07 est hors périmètre par conception.

---

## 9. Étape 08 · Fiche participant

**Fichier :** `fiche_participant.md` : synthèse imprimable en une fiche (9 sections),

1. Sept points à retenir ;
2. Les trois relations logiques avec exemples ;
3. Terrain et protocole en six points ;
4. Les deux architectures comparées ;
5. Résultats globaux, par genre (IC 99,5 % Bonferroni), contrôle hors prémisses et contrôle systématique de style ;
6. Calibration, couverture, risque résiduel et sensibilité au coût ;
7. Cas réel 142643c, huit cas contrôlés, graines et latence unitaire ;
8. Méthode 4R + questions de transfert ;
9. Interface, prochaines étapes, glossaire et ressources.

La fiche ne contient volontairement pas de prompts (étape 07 exclue) et renvoie aux fichiers sources pour vérification.

---

## 10. Étape 09 · Revue critique

Revue effectuée sur les rendus HTML/PDF, les captures de slides et le PPTX, **sans réécriture à ce stade**.

| Dimension | Note /10 | Constat |
|---|:---:|---|
| Storytelling et arc narratif | 8,8 | Fil rouge clair de la question éditoriale au risque résiduel ; les fusions protocole + architectures et démo + conclusion tiennent en 8 slides sans perdre la preuve. |
| Solidité et exactitude des données | 9,5 | Tous les chiffres sont tracés dans `results.json` ; cas 142643c correctement replacé dans *matched / administration*. |
| Design et hiérarchie visuelle | 8,8 | Thème blanc cohérent de bout en bout ; hiérarchie assurée par les filets, encadrés doux et accents bleu / terracotta ; quelques zones denses (slide 03). |
| Lisibilité et accessibilité | 8,5 | Corps de texte lisible en projection sur fond clair ; certaines légendes et notes sont très petites ; la couleur est toujours doublée par un libellé. |
| Rythme et minutage | 9,0 | 10:45 (645 s) ; la démo est intégrée aux 75 s de la diapositive 8 ; la slide 03 concentre protocole et architectures. |
| Démonstration et robustesse | 8,7 | Démo courte, 3 gestes, secours par capture sur la slide 08 ; dépendance à un environnement local à préparer. |
| Fiche participant | 8,6 | Dense mais utile ; lecture du risque et chiffres clés clarifiés. |
| Traçabilité et reproductibilité | 9,2 | Builds scriptés, source unique `content.py`, contrôle de débordement PPTX automatisé, nombre de slides vérifié. |

**Constats bloquants ou gênants relevés en revue :**

1. **Contrainte 8 diapositives :** la version à 10 slides devait fusionner protocole + architectures (slide 03) et démonstration + conclusion (slide 08) sans surcharger les slides ni perdre les chiffres clés.
2. **Thème blanc :** les fonds sombres de la couverture, de la conclusion et de plusieurs panneaux (challenge, protocole, rejet, cas réel, contrôle) devaient être convertis en surfaces claires, avec recoloriage complet des textes pour le contraste.
3. **Slide 03 :** les étapes d'architecture en PPTX laissaient des cartes trop hautes et débordaient sur la dernière étape du modèle B ; la densité du panneau protocole restait à surveiller.
4. **Slide 02 :** les exemples de relations coupaient mal les guillemets en PPTX et la définition de la contradiction serrait l'exemple.
5. **Slide 07 :** la note de style débordait sur le séparateur « Changement de quantité » dans la carte des tests contrôlés (PPTX).
6. **Slide 08 :** les trois lignes « Prochaines étapes » chevauchaient la ligne « Limites » dans le PPTX ; la carte 4R et le bloc Merci devaient rester aérés.
7. **Cohérence du minutage :** la durée totale devait passer de 11:45 à **10:45** partout (couverture, HTML, PPTX, notes, fiche, README, dossier).
8. **Version PowerPoint :** le PPTX devait rester un fichier natif éditable (formes et textes), avec graphiques PNG 2×, capture d'interface et notes orateur sur les 8 slides.

---

## 11. Étape 10 · Réécritures et corrections ciblées

Les corrections suivantes ont été appliquées dans les sources puis reconstruites :

| Point de revue | Correction |
|---|---|
| Architecture 8 diapositives | `content.py`, `build_deck.py`, `pptx_slides_a.py`, `pptx_slides_b.py`, `build_pptx.py` réécrits pour exactement 8 slides ; total 645 s = 10:45. |
| Thème blanc HTML/PDF | `style.css` entièrement réécrit : palette blanche, panneaux doux, suppression des fonds et panneaux sombres ; nouveaux gabarits pour les 8 slides (`.cover-panel`, `.challenge-panel`, `.arch-card`, `.protocol`, `.seuil-panel`, `.case-panel`, `.r4-card`, etc.). |
| Graphiques | `charts.py` passé en palette blanche ; le schéma d'architecture devenu inutile est retiré (trois graphiques : global, genres, rejet). |
| Thème blanc PPTX | `pptx_helpers.py`, `pptx_slides_a.py` et `pptx_slides_b.py` réécrits : fond `#FFFFFF`, panneaux `#FAF8F2`, textes foncés, accents bleu / terracotta ; plus aucun panneau sombre. |
| Slide 03 (PPTX) | Étapes d'architecture ramenées à 68 px de haut, sous-textes à 6,5 pt ; espaces insécables sur les pourcentages et les guillemets ; dernière étape du modèle B contenue dans sa carte. |
| Slide 02 (PPTX) | Définition des relations à 10,7 pt et exemples descendus à `y = 354` ; espaces insécables dans les guillemets français. |
| Slide 07 (PPTX) | Séparateur et section « Changement de quantité » décalés de 8 px, note de style sur deux lignes sans chevauchement. |
| Slide 08 (PPTX) | Interlignage des « Prochaines étapes » resserré et ligne « Limites » descendue à `y = 522` ; plus aucun chevauchement avec « Merci. ». |
| Durée de couverture | « ≈ 10 min 45 » et « 8 diapositives » alignés dans le HTML, le PPTX, les notes et la documentation. |
| Version PowerPoint | Fichier 16:9 à 8 diapositives, formes natives, graphiques PNG transparents 2×, capture d'interface, notes orateur injectées depuis `content.py` ; `check_pptx.py` vérifie désormais le nombre attendu de 8 slides. |
| Documentation | `README.md`, `fiche_participant.md`, `build_docs.py` et ce dossier mis à jour (8 slides, 10:45, thème blanc, 8 captures `slide-01`…`slide-08`, trois graphiques). |
| Audit qualité · rédaction FR | Suppression des tirets cadratins dans les livrables rédigés (notes, fiche, README, dossier, textes des slides), remplacement du vocabulaire signalé quand un équivalent exact existe, phrases orales longues scindées ; rapport dans `audit_qualite.md`. |
| Audit qualité · rythme | Diapositive 1 portée à 45 s (le script était à 171 mots/min) et diapositive 4 ramenée à 1:15 ; total inchangé 10:45. Démo intégrée aux 75 s de la diapositive 8 avec mémo de clics, sans paroles additionnelles. |
| Audit qualité · lisibilité | Sous-textes des flux d'architecture agrandis (HTML et PPTX) et légende redondante de la diapositive 4 supprimée. |
| Correction Bonferroni et résultats complémentaires | IC par genre passés à 99,5 % (Bonferroni, 10 comparaisons) sur les diapositives 5 et 8 et dans le graphique : 4/10 excluent zéro, *Lettres* rejoint les intervalles qui traversent zéro. Ajout de la sensibilité au coût (diapo 6), des 3 graines, des 500 paires stratifiées et de la latence unitaire (diapo 7). Notes orateur, Q&R et documents de référence alignés ; les formulations de travail futur déjà réalisé ont été retirées. |

Après reconstruction : les 8 slides HTML et le PDF ont été réinspectés visuellement ; le PPTX a été converti en PDF par LibreOffice puis contrôlé page par page : 8 pages, rendu conforme au thème blanc, aucun débordement ni chevauchement.

---

## 12. Étape 11 · Polissage final et contrôles

### Économie de mots et impact

- Titres raccourcis au strict nécessaire ; chaque titre tient sur une ligne ou deux maximum.
- Doublons supprimés entre légende et note orateur ; les notes disent le raisonnement, les slides montrent la preuve.
- La formule finale « Un meilleur lecteur. Pas encore un juge. » est répétée volontairement en titre de la diapositive 08.
- Les consignes de démo sont réduites à trois verbes : **Comparer, Relire, Régler**.

### Contrôles effectués

- [x] **HTML :** `index.html` autonome, 8 sections de slide, polices locales dans `assets/fonts/`, navigation clavier et clic testée sous Playwright (1 → 8, retour arrière, lien `#8`, tiroir de notes `N`, échap), aucune erreur JavaScript.
- [x] **PDF :** 8 pages exactement, format 16:9 (960 × 540 pt, équivalent 1280 × 720 px), sans élément d'interface.
- [x] **PPTX :** 13,333 × 7,5 in, 8 diapositives (contrôle `8 (OK)`), aucun cadre hors limite, contrôle de débordement texte automatisé sans alerte, notes orateur sur les 8 slides, thème blanc vérifié ; conversion LibreOffice contrôlée visuellement (8 pages).
- [x] **Chiffres :** cohérence vérifiée entre `evaluation/results.json`, `report_diagnostics.json`, `seed_variation.json`, `systematic_controls.json`, `latency.json`, `content.py`, les graphiques, les slides et la fiche participant.
- [x] **Bonferroni :** 4 genres sur 10 avec IC 99,5 % excluant zéro ; le texte extrait du PPTX contient `4/10`, `99,5 %`, `500`, `0,0049`, `1,3 ms` et `92,2 %`.
- [x] **Cas 142643c :** classé dans *matched*, genre *administration*, vérité *Contradiction*.
- [x] **Temps :** total 10:45 (645 s), cohérent avec la couverture, `notes_orateur.md` et le README.
- [x] **Exclusion de l'étape 07 :** documentée ici et reflétée dans la fiche participant.
- [x] **Audit qualité :** analyse `human-writer-fr` et grille `presentation-workflow-builder` rejouées après corrections ; détail et scores dans `audit_qualite.md`.

---

## 13. Reproductibilité

Depuis la racine du projet :

```powershell
python -X utf8 presentation/build_deck.py    # index.html, PDF, captures de slides, PNG des graphiques
python -X utf8 presentation/build_pptx.py    # B01_Groupe2_Inference_Hors_Genre.pptx (thème blanc)
python -X utf8 presentation/build_docs.py    # notes_orateur.md depuis content.py
python -X utf8 presentation/check_pptx.py    # contrôle : 8 slides, notes, cadres, débordements
```

Sources principales :

- `presentation/content.py` : notes orateur, transitions, Q&A, script de démo ;
- `presentation/charts.py` : générateurs SVG des trois graphiques ;
- `presentation/style.css` : système visuel blanc et mise en page ;
- `presentation/build_deck.py` : assemblage HTML (8 slides), PDF et captures ;
- `presentation/pptx_helpers.py`, `pptx_slides_a.py`, `pptx_slides_b.py`, `build_pptx.py` : version PowerPoint native (8 slides, thème blanc) ;
- `evaluation/results.json`, `report_diagnostics.json`, `seed_variation.json`, `systematic_controls.json`, `latency.json` : source de vérité des chiffres.
