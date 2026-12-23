# Script de présentation · Analyse d'inférence hors genre

Projet B01 · Groupe 2 · MultiNLI. Durée visée : 9 minutes 20 maximum, 10 minutes avec les questions. Huit diapositives. Chaque section donne un repère pour la mémoire, le script à dire, puis la relance à lancer au public. Les pauses et les réponses attendues sont indiquées entre parenthèses.

Fil des huit diapositives : le projet et la question, la tâche et la paire réelle, l'architecture des deux modèles, le gain hors genre, le forest plot des dix genres, la courbe risque-couverture, le cas réel 142643c, puis la capture de l'interface et les livrables.

## Diapositive 1 · Analyse d'inférence hors genre (0:00 à 1:00)

**Repère :** un projet, deux validations, dix genres.

**Script :** Bonjour. Je suis Rabie Maaroufi, du groupe 2. Notre projet porte sur l'inférence textuelle hors genre. Nous voulions savoir si un modèle qui relie une prémisse à une hypothèse tient encore quand le texte change de genre. Nous avons travaillé sur MultiNLI : 392 702 paires d'entraînement, 9 815 paires de validation sur les cinq genres vus, et 9 832 paires sur cinq genres jamais vus. Le pont de l'image représente le lien logique entre prémisse et hypothèse. (Levez la main.) À votre avis, ce lien résiste-t-il quand on passe d'un rapport administratif à une transcription orale ou à un guide de voyage ? Gardez votre réponse en tête.

**Transition :** Pour mesurer cela, nous avons fixé la tâche, la métrique et le prétraitement.

## Diapositive 2 · Trois façons de conclure (1:00 à 2:10)

**Repère :** trois classes, macro-F1, nettoyage minimal.

**Script :** Notre tâche comporte trois classes : implication, neutre, contradiction. Sur la diapositive, la paire réelle 522e, tirée de MultiNLI, illustre une implication : les îles font désormais partie de la France, et l'hypothèse le dit aussi. Les trois classes sont équilibrées dans chaque genre, donc nous mesurons avec le macro-F1. Nous avons comparé deux prétraitements. La version agressive gagnait un point sur une sonde lexicale, mais elle déformait des quantités et cassait des tokens comme U.S. ou 8:53. Nous avons gardé la version minimale : aucun mot créé, aucune quantité modifiée, aucune négation perdue. Pour éviter les fuites, les découpages sont groupés par prémisse : 124 952 paires pour l'entraînement, 19 470 pour le développement, 19 905 pour la calibration. Le test officiel n'est pas utilisé. (Vote à main levée.) Fallait-il garder le nettoyage agressif ? (Laisser voter.) La réponse est non : son gain était local, sa perte structurelle.

**Transition :** Avec ces données, nous avons entraîné et comparé deux modèles.

## Diapositive 3 · Deux lecteurs (2:10 à 3:20)

**Repère :** A compte, B aligne.

**Script :** Le modèle A est notre référence : TF-IDF et régression logistique. Il regarde trois canaux, P, H et le minimum terme à terme, puis un solveur converge en 429 itérations sur 65 000 traits. Le modèle B est notre réseau d'alignement. Il projette les jetons dans une dimension 48, tronque la prémisse à 68 jetons et l'hypothèse à 32, aligne les deux phrases dans les deux sens, compare chaque jeton selon quatre vues, source, aligné, différence et produit, puis agrège par moyenne et maximum. Il compte 1 486 723 paramètres. Les deux modèles apprennent sur les mêmes lignes, avec les mêmes partitions et le même protocole de calibration. (Question au public.) À votre avis, lequel coûte le moins cher ? (Laisser répondre.) A, bien sûr. La vraie question est de savoir si B fait mieux, et de combien.

**Transition :** Voici le chiffre principal.

## Diapositive 4 · B lit mieux, même ailleurs (3:20 à 4:25)

**Repère :** 0,586 contre 0,618, un gain de 0,032.

**Script :** Sur la validation hors genre, les barres affichent le macro-F1 : 0,5856 pour A et 0,6175 pour B. L'écart est de +0,032. À votre avis, c'est un petit gain ou un gain massif ? (Laisser répondre.) C'est un petit gain, mais il est net : l'intervalle de confiance à 95 % du gain va de 0,0223 à 0,0423, donc il exclut zéro. Sur les genres vus, le gain monte à +0,040, entre 0,030 et 0,051. Les modèles et les seuils ont été gelés avant l'évaluation, et l'intervalle vient d'un bootstrap par prémisse. (Vote.) Ce gain justifie-t-il de remplacer A par B ? (Laisser voter.) Pas si vite : la moyenne ne dit pas où le gain tient.

**Transition :** Encore faut-il que ce gain tienne sur chaque genre.

## Diapositive 5 · Le transfert échoue parfois (4:25 à 5:35)

**Repère :** cinq points verts, cinq points gris.

**Script :** Regardez les dix genres du forest plot. Chaque trait est l'intervalle de confiance, corrigé par Bonferroni à 99,5 %. Cinq intervalles excluent zéro : face à face, administration, fiction, téléphone et lettres. En face à face, le gain atteint +0,0655. Cinq autres traversent zéro : Presse Slate, guide de voyage, 11-Septembre, ouvrages OUP et revue Verbatim. (Vote à main levée.) Combien de genres gardent un gain significatif ? (Laisser voter.) Cinq sur dix. Le +0,032 est donc une moyenne. C'est pour cela que nous montrons les dix genres, et pas seulement le score global.

**Transition :** Deuxième limite : même quand le filtre garde une paire, la réponse peut être fausse.

## Diapositive 6 · Le filtre aide, il ne juge pas (5:35 à 6:50)

**Repère :** un seuil gelé, un tiers d'erreurs.

**Script :** Pour aider l'éditeur à décider, nous avons ajouté un filtre : le modèle peut s'abstenir sur les paires peu sûres. Le seuil est appris sur la partition de calibration pour viser 80 % de couverture, puis il est gelé à 0,445. Sur la courbe, en abscisse la couverture, en ordonnée le risque parmi les paires gardées. Hors genre, B garde 7 924 paires sur 9 832, soit 80,6 % de couverture. Sur ces paires gardées, combien d'erreurs accepteriez-vous ? Cinq, dix, vingt pour cent ? (Laisser répondre.) Le risque observé est de 33,3 %. Une paire gardée sur trois est mal classée. A garde 7 911 paires, avec 37,0 % d'erreurs. Les probabilités sont pourtant bien calibrées : l'ECE vaut 0,0125 pour A et 0,0170 pour B. Une bonne calibration moyenne ne garantit pas chaque décision. Le filtre trie le bruit. Il ne remplace pas la vérification.

**Transition :** Un cas précis montre ce que ça donne.

## Diapositive 7 · Confiant, et faux (6:50 à 8:00)

**Repère :** développer, éliminer, même confiance.

**Script :** Le cas 142643c vient de la validation matched, genre government. La prémisse dit que l'EIA a utilisé des hypothèses technologiques pour développer des projections. L'hypothèse dit que ces mêmes hypothèses servent à éliminer ces projections. Le label correct est contradiction. (Question.) À votre avis, que prédisent les modèles ? (Laisser répondre.) Les deux prédisent une implication : A avec 58,3 % de probabilité, B avec 73,9 %. Les deux se trompent, et B se trompe avec plus d'assurance. Les phrases partagent beaucoup de mots, et le sens s'inverse. Un score élevé mesure la confiance, pas la compréhension.

**Transition :** Alors, que retenons-nous du projet ?

## Diapositive 8 · Un meilleur lecteur, pas un juge (8:00 à 9:20)

**Repère :** trois gestes, trois chiffres.

**Script :** La capture à gauche est réelle : c'est l'onglet Cas annotés du tableau de bord, ouvert sur le cas 142643c. Le projet a produit trois livrables : le rapport final, ce tableau de bord web pour explorer les probabilités, les genres et le seuil de rejet, et une chaîne reproductible avec journaux et empreintes SHA-256. B est un meilleur lecteur que A : +0,032 hors genre, un gain significatif sur 5 genres sur 10. Mais il reste un modèle à relire : 33,3 % des paires gardées par le filtre sont mal classées, et les erreurs peuvent être confiantes. (Sondage.) Accepteriez-vous ce filtre dans votre travail sans relecture ? Levez la main. (Pause.) Moi, non. Trois gestes suffisent : comparer les scores sur les genres vus et jamais vus, relire les cas difficiles, signaler les paires incertaines avant de décider. Le modèle éclaire la décision. Il ne la remplace pas. Merci. Je prends vos questions.

**Transition :** Fin du script. Passer aux questions.

## Repères pour les questions

**Qui a réalisé le projet ?**
Projet B01, groupe 2 : MAAROUFI Rabie, module TALN, tuteur EMSI Soumaya LOUKILI. Sujet : analyse d'inférence hors genre sur MultiNLI. Le corpus contient 392 702 paires d'entraînement, 9 815 paires de validation `matched` (genres vus : fiction, government, slate, telephone, travel) et 9 832 paires de validation `mismatched` (genres jamais vus : facetoface, letters, nineeleven, oup, verbatim). Le test officiel n'est pas utilisé.

**Quel exemple réel figure sur la diapositive 2 ?**
La paire 522e, validation `matched`, genre `travel`, label implication : « All of the islands are now officially and proudly part of France, not colonies as they were for some three centuries. » et « The islands are part of France now instead of just colonies. » Elle vient du champ `examples` de `evaluation/results.json`.

**Quel protocole avez-vous suivi ?**
Les partitions d'entraînement sont groupées par prémisse normalisée : 124 952 paires pour le fit (40 783 groupes), 19 470 pour le développement (6 345 groupes) et 19 905 pour la calibration (6 488 groupes). Les deux modèles apprennent sur les mêmes lignes. Les modèles, températures et seuils sont figés avant l'évaluation. La calibration vise une couverture de 80 %. Les intervalles principaux viennent d'un bootstrap groupé par prémisse, 1 000 tirages. Le rapport recalcule les intervalles par genre sur 5 000 tirages et applique Bonferroni pour ramener le niveau à 99,5 % sur les dix comparaisons.

**Pourquoi avoir écarté le prétraitement agressif ?**
La variante V2 gagnait environ un point de macro-F1 sur une sonde lexicale, mais elle déformait 1 242 lignes de quantité dans `validation_matched` et 1 362 dans `validation_mismatched`. Sur `mismatched`, 821 lignes voyaient en plus leur nombre de mots augmenter, et des formes comme `U.S.` ou `8:53` étaient abîmées. La variante V1 minimale a été retenue : aucun mot créé ou détruit, aucune quantité déformée, aucune négation perdue.

**Que valent exactement les modèles A et B ?**
A est une régression logistique sur TF-IDF et des statistiques de paire : 65 000 traits, 429 itérations, environ 120 secondes d'entraînement, température 1,8648 et seuil 0,4515. Il utilise trois canaux TF-IDF, P, H et le minimum terme à terme, plus six variables de paire. B est un réseau d'alignement : 30 000 entrées, 1 486 723 paramètres, dimension 48, troncature 68 pour la prémisse et 32 pour l'hypothèse, cinq époques, environ 343 secondes d'entraînement, meilleur F1 de développement 0,6180 à l'époque 5, température 1,2277 et seuil 0,4449. Il utilise un alignement bidirectionnel, quatre comparaisons (source, aligné, différence, produit) et un pooling moyenne et maximum.

**Que valent exactement le +0,032 et le +0,040 ?**
Sur `validation_mismatched`, le macro-F1 passe de 0,5856 pour A à 0,6175 pour B, soit un écart de +0,0319 arrondi à +0,032. L'intervalle de confiance à 95 % du gain est [0,0223 ; 0,0423]. Sur `validation_matched`, A obtient 0,5776, B 0,6180, écart +0,0404 arrondi à +0,040, intervalle [0,0304 ; 0,0510].

**Pourquoi cinq genres sur dix ?**
Avec dix comparaisons de genre, la correction de Bonferroni place le niveau des intervalles à 99,5 %. Cinq intervalles excluent zéro : fiction (+0,0433), administration (+0,0612), téléphone (+0,0391), face-à-face (+0,0655) et lettres (+0,0353). Les cinq autres traversent zéro : slate (+0,0315), travel (+0,0259), nineeleven (+0,0124), oup (+0,0138) et verbatim (+0,0317). Le forest plot de la diapositive 5 est tracé depuis `evaluation/report_diagnostics.json` et `evaluation/results.json`.

**Pourquoi 33,3 % d'erreurs alors que le modèle est calibré ?**
La couverture cible est de 80 %, apprise sur la calibration. Sur `validation_mismatched`, B garde 7 924 paires sur 9 832, soit 80,6 % de couverture, et le risque parmi les paires gardées est de 33,3 %. Son seuil gelé vaut 0,4449, arrondi à 0,445 sur la diapositive. A garde 7 911 paires, 80,5 % de couverture, pour un risque de 37,0 %. L'ECE de B sur `validation_mismatched` vaut 0,0170, celle de A 0,0125. La courbe risque-couverture de la diapositive 6 est tracée depuis le champ `curve` de `evaluation/results.json`. Sur `validation_matched`, B garde 7 880 paires sur 9 815 (80,3 %) avec un risque de 33,2 %.

**Que montre le cas 142643c ?**
C'est un cas `validation_matched`, genre government. La prémisse parle du développement de projections dans un rapport de l'EIA. L'hypothèse dit que les mêmes hypothèses servent à éliminer ces projections. Le label correct est contradiction. Pourtant A prédit une implication avec 58,3 % de probabilité et B avec 73,9 %. Les deux se trompent, et B se trompe avec plus d'assurance. Le recouvrement lexical en mots de contenu atteint 0,75. La capture de la diapositive 8 vient de `presentation/assets/interface_cas.png`, onglet Cas annotés, même cas.

**Pourquoi ne pas avoir utilisé un modèle préentraîné ?**
Le modèle B a été entraîné localement pour garder la maîtrise du protocole et un coût de calcul compatible avec la machine. Un modèle déjà ajusté sur MultiNLI aurait compliqué le contrôle d'exposition aux données. Le réseau d'alignement reste compact, avec 1 486 723 paramètres, et il s'entraîne sur CPU.

**Quels sont les livrables et les limites ?**
Le projet fournit `RAPPORT.pdf`, le tableau de bord React dans `web/` et une chaîne reproductible : `run_all.py`, journaux par exécution, manifeste SHA-256 des artefacts, résultats dans `evaluation/results.json` et diagnostics dans `evaluation/report_diagnostics.json`. Limites : deux modèles seulement, corpus en anglais, test officiel non utilisé, et un risque de 33,3 % parmi les paires acceptées par le filtre. Le système sert à trier et à signaler, pas à décider seul.

## Avant de commencer

Ouvrir `deck.html` dans un navigateur, vérifier les flèches, `F` pour le plein écran et `N` pour les notes. Lire une fois à voix haute les trois repères chiffrés : +0,032, 5 genres sur 10, 33,3 %. Garder `deck.pdf` en secours si la projection du navigateur pose problème. La capture de l'interface est embarquée dans le HTML et dans le PPTX.
