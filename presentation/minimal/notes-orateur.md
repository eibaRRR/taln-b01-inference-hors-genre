# Script de présentation · Quand le genre change, la logique suit-elle ?

Projet B01 · Groupe 2 · Module TALN · Tuteur EMSI : Soumaya LOUKILI. Soutenance de 5 minutes, six diapositives. Le fil : lire, signaler, garder la main. Chaque section donne le temps visé, le repère à retenir, le script à dire, puis la relance au public. Les pauses et les réponses attendues sont indiquées entre parenthèses.

Fil des six temps : le titre, puis la problématique, les données, la décision et interprétation, le résultat, et le choix de décision.

## Diapositive 1 · Quand le genre change, la logique suit-elle ? (0:00 à 0:30)

**Repère :** le pont entre prémisse et hypothèse.

**Script :** Bonjour. Je suis Rabie Maaroufi, du groupe 2. Nous avons travaillé sur MultiNLI, où l'on demande si une hypothèse découle d'une prémisse. Le pont que vous voyez porte ce lien. Il plie au milieu : c'est la question du projet. Quand le texte change de genre, la conclusion tient-elle encore ? J'ai gardé cette image pour toute la présentation. (Pause.) Gardez-la en tête.

**Transition :** D'abord, trois issues possibles.

## Diapositive 2 · Prouvé, possible, incompatible (0:30 à 1:30)

**Repère :** le possible ressemble au prouvé.

**Script :** Trois verdicts existent. Prouvé : la prémisse impose l'hypothèse. Incompatible : elle la contredit. Possible : les deux phrases peuvent être vraies ensemble, sans que la première prouve la seconde. Ce dernier cas nous a piégés au début. Nous en avons gardé la leçon : il forme une classe à part, « neutre ». Sur la phrase des îles, la prémisse dit qu'elles font partie de la France et l'hypothèse le répète : c'est prouvé. Mais beaucoup de paires restent seulement compatibles. (Question.) Laquelle confond-on le plus souvent avec le prouvé ? (Laisser répondre.) Le possible, justement.

**Transition :** Avant de comparer les modèles, voici les données.

## Diapositive 3 · Un entraînement, deux épreuves (1:30 à 2:30)

**Repère :** un lot pour apprendre, deux pour tester.

**Script :** Nous avons commencé par le corpus officiel. Nous avons gardé 392 702 paires pour l'entraînement. Puis deux épreuves : 9 815 paires sur cinq genres déjà vus, et 9 832 sur cinq genres jamais vus. La seconde compte le plus pour nous. Nous avons nettoyé le texte au minimum : une heure comme 8:53 reste lisible, et nous n'avons touché ni aux nombres ni aux négations. Les découpages séparent les groupes de prémisses. Le seuil de décision a été figé avant l'évaluation. (Question.) Pourquoi deux épreuves ? Pour voir si le modèle apprend à lire, ou s'il retient les genres connus.

**Transition :** Deux lecteurs ont alors été comparés.

## Diapositive 4 · Compter ou mettre en regard (2:30 à 3:30)

**Repère :** A compte, B compare, le seuil hésite.

**Script :** Le premier lecteur, A, compte les mots avec TF-IDF et une régression logistique. Le second, B, met les deux phrases en regard, mot à mot, dans les deux sens. J'ai gardé cette opposition : une loupe d'un côté, un va-et-vient de l'autre. Les deux donnent trois probabilités calibrées. Nous avons ajouté un seuil gelé : il ne tranche pas les paires incertaines, il les désigne pour relecture. Le seuil dit où s'arrête la confiance du modèle. (Question.) Pour trier des dossiers, préféreriez-vous le plus rapide ou celui qui sait dire « à relire » ? (Laisser répondre.) Celui qui signale le doute, dans notre cas.

**Transition :** Sur les genres jamais vus, le résultat est le suivant.

## Diapositive 5 · Le gain passe aussi ailleurs (3:30 à 4:15)

**Repère :** +0,032 hors genre.

**Script :** Sur la seconde épreuve, A obtient 0,5856 et B 0,6175. L'écart est de +0,032. C'est un petit gain, mais l'intervalle de confiance à 95 % exclut zéro, donc il tient. B devance A sur des textes jamais vus, pas seulement sur des textes déjà connus. Sur les genres vus, l'écart monte à +0,040 ; je garde ce repère pour vos questions. (Pause.) Un gain de trois points ne fait pas un modèle parfait.

**Transition :** D'où le choix final.

## Diapositive 6 · Garder la main sur la décision (4:15 à 5:00)

**Repère :** on relit, on n'automatise pas.

**Script :** La capture vient de notre tableau de bord, sur le cas 142643c. Vous voyez les trois probabilités des deux modèles, côte à côte. Le filtre garde beaucoup de paires, mais 33,3 % d'erreurs survivent quand même. Nous avons donc fait un choix simple : la relecture reste obligatoire, on ne délègue pas la décision. Le rapport, le tableau de bord web et la chaîne reproductible sont livrés avec le projet. Merci, je prends vos questions.

**Transition :** Fin du script, place aux questions.

## Repères pour les questions

**Les scores sur les deux validations.**
Sur `validation_matched`, A obtient 0,5776 et B 0,6180, soit +0,040 avec un intervalle à 95 % de [0,030 ; 0,051]. Sur `validation_mismatched`, A obtient 0,5856 et B 0,6175, soit +0,032 avec un intervalle de [0,022 ; 0,042]. Ces valeurs viennent de `evaluation/results.json`, champs `splits.*.models.macroF1` et `intervals.delta`.

**Le seuil et la calibration.**
Le seuil de B est figé à 0,4449 après calibration sur la partition `cal` visant 80 % de couverture. Sur `validation_mismatched`, B garde 7 924 paires sur 9 832, soit 80,6 % de couverture, avec 33,3 % d'erreurs parmi les paires gardées. L'ECE vaut 0,0125 pour A et 0,0170 pour B. Le seuil de A vaut 0,4515, pour 7 911 paires gardées et 37,0 % d'erreurs.

**Le cas 142643c.**
Il vient de `validation_matched`, genre government. La prémisse parle du développement de projections de l'EIA, l'hypothèse dit que les mêmes hypothèses servent à les éliminer. La vérité est contradiction. Pourtant A prédit implication à 58,3 % et B à 73,9 %. Le recouvrement lexical en mots de contenu vaut 0,75 dans `audit/engineering.json`. La capture de la diapositive 6 montre ce cas dans l'onglet Cas annotés.

**Le prétraitement.**
La variante V1 minimale garde les nombres et les négations intactes, aucun mot n'est créé ni supprimé. La variante V2 agressive déformait 1 242 lignes de quantité sur `validation_matched` et 1 362 sur `validation_mismatched`, d'après `preprocess_stats.json`. C'est pour cela que 8:53 reste lisible.

## Avant de commencer

Ouvrir `deck.html` dans un navigateur, vérifier les flèches, `F` pour le plein écran et `N` pour les notes. Lire une fois à voix haute les deux repères chiffrés affichés : +0,032 et 33,3 %. Garder `deck.pdf` en secours si la projection pose problème.
