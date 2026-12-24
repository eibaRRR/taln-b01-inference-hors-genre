# Script de présentation · Analyse d'inférence hors genre

Projet B01 · Groupe 2 · Module TALN · Tuteur EMSI : Soumaya LOUKILI. Soutenance de 5 minutes, six diapositives. Le fil : problème, données, méthode, résultat, interprétation, décision. Chaque section donne le temps visé, le repère à retenir, le script à dire, puis la relance au public. Les pauses et les réponses attendues sont indiquées entre parenthèses.

## Diapositive 1 · Peut-on vérifier une conclusion sur un type de texte jamais vu à l'entraînement ? (0:00 à 0:40)

**Repère :** lundi contre lundi matin.

**Script :** Bonjour. Je suis Rabie Maaroufi, du groupe 2. Notre projet s'appelait « Analyse d'inférence hors genre ». Nous avons posé une question simple : peut-on vérifier une conclusion sur un type de texte jamais vu à l'entraînement ? Regardez l'exemple. L'extrait dit que la réunion est prévue lundi. La conclusion ajoute « matin ». Elle est possible, mais rien ne la prouve. Nous avons donc noté cette paire « neutre ». Tout le projet tient dans ce piège : deux phrases se ressemblent, sans que l'une prouve l'autre.

**Transition :** D'abord, d'où viennent les textes ?

## Diapositive 2 · Sur quels textes travaille-t-on ? (0:40 à 1:30)

**Repère :** un corpus disponible, deux validations.

**Script :** Nous avons utilisé MultiNLI, un corpus de paires de phrases en anglais. Chaque paire contient un extrait, une conclusion, et une annotation : implication, contradiction ou neutre. Le corpus disponible compte 392 702 paires. Attention : nous n'avons pas tout utilisé pour ajuster les modèles. L'ajustement a porté sur 124 952 paires, puis le développement et la calibration ont suivi leurs propres lots. Nous avons ensuite gardé deux validations : 9 815 paires sur des genres connus, et 9 832 sur des genres absents de l'entraînement. Notre nettoyage est resté minimal. Une heure comme 8:53 reste lisible, et les groupes de prémisses n'ont jamais été mélangés entre les lots.

**Transition :** Reste une question : pourquoi deux modèles ?

## Diapositive 3 · Pourquoi comparer deux modèles ? (1:30 à 2:20)

**Repère :** A compare des mots, B les met en correspondance.

**Script :** Nous avons comparé deux approches. Le modèle A sert de point de référence. Il s'appuie surtout sur les mots présents et sur leur recouvrement entre les deux phrases. Le modèle B fait autre chose : il met les mots des deux phrases en correspondance, dans les deux sens. Nous voulions savoir si cette façon de lire classe mieux les conclusions quand le genre du texte change. Les deux modèles ont appris sur les mêmes lignes, avec le même protocole. C'est ce qui rend la comparaison honnête. (Question.) À votre avis, laquelle résiste le mieux à un genre nouveau ? (Laisser répondre.) Nous avons mesuré.

**Transition :** Voici le score principal.

## Diapositive 4 · Hors genre, B obtient le meilleur score (2:20 à 3:05)

**Repère :** +0,032 point de macro-F1.

**Script :** Sur les genres jamais vus, A obtient 0,5856 et B 0,6175. La mesure est le macro-F1 : chaque classe compte autant que les deux autres. Ce n'est pas un pourcentage de bonnes réponses. L'écart est de +0,032 point après arrondi. L'intervalle de confiance à 95 % exclut zéro, donc le gain tient. Sur les genres connus, l'écart monte à +0,040, avec 0,5776 pour A et 0,6180 pour B. Je garde ces repères pour vos questions. (Pause.) Le signal est clair, mais un score ne dit pas encore comment le modèle lit une phrase.

**Transition :** Un cas réel montre la limite.

## Diapositive 5 · Que signifie ce gain sur une phrase réelle ? (3:05 à 3:55)

**Repère :** développer contre éliminer.

**Script :** Prenons le cas 142643c, tiré de la validation sur genres connus. L'extrait parle de projections développées à partir d'hypothèses de l'EIA. La conclusion dit que ces hypothèses servent à éliminer ces projections. J'ai mis les deux verbes en évidence : « development » contre « eliminate ». La bonne réponse est contradiction. Pourtant B prédit implication, avec 73,9 %. A se trompe aussi, avec 58,3 %. Le message est simple : B fait mieux en moyenne, pourtant il peut manquer un changement de sens décisif. Les phrases partagent presque tous les mots, mais un seul verbe inverse le sens.

**Transition :** D'où la décision finale.

## Diapositive 6 · Quel usage retenir ? (3:55 à 4:40)

**Repère :** retenir B pour signaler, pas pour décider.

**Script :** Nous retenons B comme aide à la relecture. Sur les genres nouveaux, après filtrage des cas incertains, B se trompe encore sur 33,3 % des paires qu'il conserve. Le seuil de B vaut 0,4449, figé avant l'évaluation : il garde 7 924 paires sur 9 832, soit 80,6 % de couverture. Nous avons donc gardé la main. Le modèle signale les conclusions à vérifier. La personne qui relit décide. Le rapport, le tableau de bord web et la chaîne reproductible sont livrés avec le projet. Merci, je prends vos questions.

**Transition :** Fin du script, place aux questions.

## Repères pour les questions

**D'où vient le 392 702 et de quoi parle le reste ?**
Le nombre 392 702 compte les paires du train MultiNLI dans `audit/engineering.json`. Les modèles n'ont pas appris sur toutes : l'ajustement a porté sur la partition `fit` de 124 952 paires, puis le développement sur 19 470 et la calibration sur 19 905 paires, dans `evaluation/results.json`. Les validations comptent 9 815 paires sur genres connus et 9 832 sur genres jamais vus.

**Que valent exactement les scores ?**
Sur `validation_mismatched`, A obtient 0,5856 et B 0,6175 en macro-F1, soit +0,032 après arrondi, avec un intervalle à 95 % de [0,022 ; 0,042]. Sur `validation_matched`, A obtient 0,5776 et B 0,6180, soit +0,040, avec un intervalle de [0,030 ; 0,051]. Le macro-F1 donne le même poids aux trois classes ; ce n'est pas un taux de réponses exactes.

**Pourquoi 33,3 % alors que le modèle est calibré ?**
La calibration vise 80 % de couverture sur la partition `cal`. Le seuil de B est figé à 0,4449. Sur `validation_mismatched`, B garde 7 924 paires sur 9 832, soit 80,6 %, et le risque parmi ces paires vaut 33,3 %. L'ECE vaut 0,0125 pour A et 0,0170 pour B : les probabilités sont correctes en moyenne, sans garantir chaque paire.

**Que montre le cas 142643c ?**
Il vient de `validation_matched`, genre government. La prémisse parle du développement de projections, l'hypothèse dit qu'elles servent à les éliminer. La vérité est contradiction. A prédit implication à 58,3 % et B à 73,9 %. Le recouvrement lexical en mots de contenu vaut 0,75 dans `audit/engineering.json`.

**Pourquoi un nettoyage minimal ?**
La variante V1 garde les nombres et les négations intacts. La variante V2 agressive déformait 1 242 lignes de quantité sur `validation_matched` et 1 362 sur `validation_mismatched`, d'après `preprocess_stats.json`. C'est pour cela que 8:53 reste lisible sur la diapositive 2.

## Avant de commencer

Ouvrir `deck.html` dans un navigateur, vérifier les flèches, `F` pour le plein écran et `N` pour les notes. Lire une fois à voix haute les repères affichés : +0,032 et 33,3 %. Préparer la réponse sur le sous-ensemble d'entraînement (124 952 paires) si le jury demande pourquoi 392 702 paires sont seulement disponibles. Garder `deck.pdf` en secours.
