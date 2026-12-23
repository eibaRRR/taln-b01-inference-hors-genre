# Notes d'orateur · Inférence hors genre

**B01 · Groupe 2 · Présentation de projet TALN · 8 diapositives · décembre 2026**

Durée cible totale : **10:45** (645 secondes), hors questions. Les minutages sont cumulés depuis le début de la prise de parole ; les transitions sont écrites pour être dites presque mot pour mot.

> **Règle de conduite :** une idée directrice par diapositive, un chiffre par idée. Si le temps manque, raccourcir les développements secondaires (architectures, protocole) mais ne jamais supprimer le chiffre de risque résiduel (33,3 %) ni la phrase de clôture « un meilleur lecteur, pas encore un juge ».

## Vue d'ensemble du minutage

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
| | **Total** | | **10:45** | **10:45** |

## Script diapositive par diapositive

### Diapositive 01 · Inférence hors genre

**Section :** Ouverture · **Durée cible :** 0:45 (de 0:00 à 0:45)

**À dire**

Bonjour. Tout le projet tient dans une question d'éditeur : quand une conclusion est rédigée dans un autre genre que l'extrait qu'elle résume, peut-on encore lui faire confiance ? Nous avons comparé deux systèmes sur MultiNLI, avec le même protocole. Trois chiffres : 19 647 paires évaluées, un gain de +0,032 point de macro-F1 hors genre pour le réseau d'alignement, et surtout 33,3 % d'erreurs résiduelles parmi les paires qu'il garde. C'est ce dernier chiffre qui fixe le cadre : un outil de relecture, pas un juge.

**Transition :** Commençons par le problème que le système doit résoudre.

### Diapositive 02 · Plausible ne veut pas dire justifié

**Section :** Le problème · **Durée cible :** 1:05 (de 0:45 à 1:50)

**À dire**

Le système reçoit deux textes en anglais, une prémisse et une hypothèse, et doit dire quelle relation les unit. L'implication, c'est quand l'extrait garantit la conclusion. La contradiction, quand les deux ne peuvent pas être vrais ensemble. Le neutre est le cas le plus subtil : l'hypothèse est compatible avec l'extrait, mais celui-ci ne fournit pas la preuve ; il manque une information. C'est très fréquent en contexte éditorial. La difficulté n'est pas seulement de classer ces trois cas, mais de le faire quand le genre change : cinq genres à l'entraînement, cinq genres jamais vus en validation. Et comme une erreur confiante coûte cher, on ne demande pas seulement une étiquette : on veut trois probabilités et un signal de relecture.

**Transition :** Pour que la comparaison ait un sens, nous avons verrouillé le protocole et choisi deux architectures complémentaires.

### Diapositive 03 · Un protocole verrouillé, deux architectures

**Section :** Protocole & architectures · **Durée cible :** 2:00 (de 1:50 à 3:50)

**À dire**

Le corpus est MultiNLI : 392 702 paires d'entraînement et deux validations. Matched contient 9 815 paires sur cinq genres présents dans le train ; mismatched 9 832 paires sur cinq genres absents : face-à-face, lettres, rapports du 11-Septembre, ouvrages OUP et revues Verbatim. Les classes sont équilibrées dans chaque genre, donc le macro-F1 est la mesure principale. Le protocole est verrouillé. Les paires sont groupées par prémisse : 32 % pour le fit, 5 % pour le développement, 5 % pour la calibration. Le reste du train source est laissé en réserve pour le budget CPU. Nous gardons le nettoyage V1 minimal et écartons V2, qui découpe « 8:53 » en « 8 53 » et efface des marqueurs oraux. La température et le seuil de rejet visant 80 % de couverture sont appris sur la calibration, puis gelés avant d'ouvrir les validations. Le test officiel n'est pas utilisé et les intervalles à 95 % sont appariés par prémisse, avec 1 000 bootstraps groupés. Sur ces mêmes partitions, deux architectures. A, notre référence rapide et inspectable, combine TF-IDF 1–2 mots, canaux prémisse / hypothèse / minimum, six variables de paire et une régression logistique L2. Coût : 120 secondes de CPU. B est un réseau d'alignement compact. Il projette chaque mot en 48 dimensions, applique une convolution locale, aligne les mots des deux phrases, compare et agrège par moyenne et maximum. 1,49 million de paramètres, 343 secondes de CPU. Le gain comparera deux chaînes complètes, pas une brique isolée.

**Transition :** Voyons maintenant ce que donnent ces deux modèles sur les validations.

### Diapositive 04 · Un gain réel, pas une révolution

**Section :** Résultat principal · **Durée cible :** 1:15 (de 3:50 à 5:05)

**À dire**

Sur les genres vus, A obtient 0,5776 de macro-F1 et B 0,6180, soit un écart de +0,040, avec un intervalle de confiance à 95 % de [0,030 ; 0,051]. Sur les genres jamais vus, A obtient 0,5856 et B 0,6175, soit +0,032, avec un intervalle de [0,022 ; 0,042]. Les deux intervalles excluent zéro : le gain est réel sur ce jeu de données. Il faut quand même le lire avec mesure. Le gain est plus faible hors genre, et l'exactitude plafonne autour de 62 %. Sur mismatched, B apporte 1 513 victoires uniques, mais A en garde 1 190 : le gain net est de +323 paires sur 9 832. C'est mieux, ce n'est pas un changement de nature.

**Transition :** Ce gain moyen cache cependant des situations très différentes selon les genres.

### Diapositive 05 · B gagne, mais pas partout

**Section :** Transfert par genre · **Durée cible :** 1:30 (de 5:05 à 6:35)

**À dire**

Quand on descend au niveau des genres, le tableau se fragmente. Après correction de Bonferroni pour dix comparaisons, cinq intervalles à 99,5 % excluent zéro : fiction, administration, téléphone, face-à-face et lettres. Le gain le plus net est en face-à-face, +0,065. Pour la presse Slate, les guides de voyage, le 11-Septembre, les ouvrages OUP et Verbatim, l'intervalle traverse zéro : on ne peut pas affirmer que B fait mieux. Le gain le plus faible est en 11-Septembre. C'est important pour un usage éditorial : on ne peut pas promettre un gain uniforme sur tous les types de textes. J'ai aussi vérifié que le gain ne venait pas des prémisses déjà vues pendant l'entraînement : en les retirant, B reste à 0,618 sur matched et 0,617 sur mismatched. Le résultat tient.

**Transition :** Reste la question qui compte le plus pour l'éditeur : quand le modèle accepte une paire, peut-on lui faire confiance ?

### Diapositive 06 · 80 % de couverture, 33 % d'erreurs résiduelles

**Section :** Fiabilité & rejet · **Durée cible :** 1:25 (de 6:35 à 8:00)

**À dire**

Les probabilités brutes sont calibrées par température sur une partition dédiée du train. Après calibration, l'ECE descend à 0,017 pour B sur mismatched (0,012 pour A), ce qui est bas. Mais une bonne calibration ne veut pas dire zéro erreur. Le seuil de rejet de B est fixé sur la calibration pour viser 80 % de couverture, puis appliqué tel quel hors genre. Résultat : B conserve 80,6 % des paires mismatched, et parmi ces paires conservées, 33,3 % sont encore mal classées. Autrement dit, même en rejetant près d'une paire sur cinq, un tiers des décisions restantes reste faux. A fait un peu moins bien sur les deux tableaux : 80,5 % de couverture pour 37,0 % de risque. J'ai aussi fait varier le coût des erreurs sur le modèle B, en mismatched. Si toutes les erreurs coûtent pareil, le seuil optimal 0,334 garde 100,0 % des paires. Si une contradiction manquée coûte dix fois plus cher, le seuil 0,742 ne garde plus que 25,0 % des paires. Mais MultiNLI ne fixe pas le vrai coût éditorial.

**Transition :** Pour comprendre ce qui résiste, regardons un cas réel et quelques cas construits.

### Diapositive 07 · Quand la confiance se trompe

**Section :** Limites & robustesse · **Durée cible :** 1:30 (de 8:00 à 9:30)

**À dire**

Voici le cas 142643c. La prémisse dit que les hypothèses ont servi à produire des projections ; l'hypothèse dit qu'elles ont servi à les éliminer. Même agent, même objet, mais la relation est une contradiction. Les deux modèles prédisent une implication, et B avec 73,9 % de probabilité. Le recouvrement lexical ne mesure pas la relation logique. J'ai construit huit cas artisanaux. Style : B réussit 5 cas sur 8, A 3 sur 8. Quantité : A 5 sur 8, B 2 sur 8. Ils ne donnent pas un taux d'erreur. J'ai ensuite mesuré 500 paires stratifiées, ponctuation retirée : A atteint 57,2 %, B 56,6 %, et B garde la même prédiction sur 92,4 % des paires ; les quatre cas de quantité restent manuels. Avec 3 graines, l'écart-type de macro-F1 de B vaut 0,0049 sur matched et 0,0004 sur mismatched ; A est déterministe. Enfin, la latence unitaire sur CPU, une paire à la fois, a une médiane de 2,2 ms pour A et 1,5 ms pour B, avec des p95 de 3,1 ms et 2,2 ms.

**Transition :** Tout cela est observable dans l'interface de relecture que nous avons développée.

### Diapositive 08 · Un meilleur lecteur. Pas encore un juge.

**Section :** Démonstration & conclusion · **Durée cible :** 1:15 (de 9:30 à 10:45)

**À dire**

Cette interface React lit les résultats vérifiés ; elle n'entraîne rien. Trois gestes : comparer matched et mismatched, ouvrir un genre ; relire le cas 142643c en cliquant sur « eliminate » pour voir bouger le score ; régler le seuil et lire le compromis couverture / risque. Si la démo ne passe pas, la capture sert de secours. Trois chiffres pour conclure : +0,032 de macro-F1 hors genre, avec un intervalle qui exclut zéro ; 80,6 % de couverture, mais 33,3 % d'erreurs parmi les paires conservées ; et 5 genres sur 10 seulement où l'écart exclut zéro après correction de Bonferroni. Les trois graines et les 500 paires sans ponctuation vont dans le même sens : B varie peu, mais reste fragile. Un meilleur lecteur, pas encore un juge. La suite : de vrais dossiers éditoriaux avec un coût fixé par les utilisateurs, et le test officiel gardé pour la fin. Merci.

**Transition :** Place aux questions.

## Démonstration live (diapositive 8)

La démonstration live est intégrée aux 75 s de la diapositive 8 : les clics se font pendant que le script nomme les trois gestes. Le déroulé ci-dessous est un mémo de clics, à ne pas lire en plus du script. La capture de l'interface reste le plan de secours si la démo ne passe pas.

1. **Avant la prise de parole (hors minutage)** : Ouvrir web/dist/index.html ou lancer `npm --prefix web run dev` puis ouvrir l'adresse locale. Garder le rapport PDF (`RAPPORT.pdf`) et la capture `presentation/assets/interface_cas.png` en secours.
2. **Pendant « comparer » (≈ 20 s)** : Ouvrir l'onglet « Comparatif ». Cliquer sur « Mismatched » : montrer 0,5856 pour A et 0,6175 pour B, l'écart +0,032 et l'intervalle. Cliquer sur un genre, par exemple « Face à face » (+0,065) puis « Presse Slate » (intervalle qui traverse zéro).
3. **Pendant « relire » (≈ 25 s)** : Ouvrir « Cas annotés », rester sur MultiNLI, sélectionner « Les mêmes mots, un autre sens » (142643c). Montrer les trois probabilités de A puis de B. Cliquer sur le mot souligné « eliminate » (ou un autre mot surligné) pour afficher la variation de probabilité après retrait.
4. **Pendant « régler » (≈ 20 s)** : Ouvrir « Seuil de rejet », choisir « Mismatched » et le modèle B. Montrer le point gelé : couverture 80,6 %, risque 33,3 %, 7 924 paires gardées. Déplacer légèrement le curseur pour montrer le compromis, puis cliquer sur « Revenir au seuil de calibration ».
5. **Pendant la conclusion (≈ 10 s)** : Revenir à l'onglet « Comparatif » ou laisser la capture affichée. Les onglets « Protocole » et « Audit des données » restent disponibles pour les questions.

**Plan de secours :** si l'application ne démarre pas, garder la capture `assets/interface_cas.png` au centre de la diapositive 8 et raconter les trois gestes (comparer, relire, régler) sans cliquer. Le PDF `B01_Groupe2_Inference_Hors_Genre.pdf` et le fichier PPTX contiennent la même capture.

## Questions probables et réponses courtes

**Q1. Pourquoi le gain hors genre est-il plus faible que sur matched ?**

Les genres mismatched sont absents du train : le modèle doit transférer ses régularités vers des registres, des longueurs et des vocabulaires différents. L'écart +0,032 reste positif avec un IC qui exclut zéro, mais il ne faut pas promettre le même gain partout : après correction de Bonferroni, 5 genres ont un IC 99,5 % qui traverse zéro.

**Q2. Le gain de B vient-il de prémisses déjà vues à l'entraînement ?**

Le contrôle hors prémisses vues retire les paires dont la prémisse normalisée apparaît dans le fit (100 en matched, 6 en mismatched). Les scores de B restent 0,618 et 0,617 : le gain n'est pas porté par ce recouvrement. Le protocole principal reste sur les partitions officielles.

**Q3. Pourquoi ne pas avoir utilisé un Transformer préentraîné ?**

Le rapport justifie le budget et la vérification : un Transformer déjà ajusté sur MultiNLI compliquerait le contrôle d'exposition aux données, et un grand modèle entraîné localement dépasserait le budget CPU. Le réseau B est volontairement compact (1,49 M de paramètres) et entraînable localement.

**Q4. Pourquoi 33,3 % de risque alors que l'ECE est basse (0,017) ?**

L'ECE mesure l'écart moyen entre confiance et exactitude sur des tranches ; elle ne garantit pas que chaque prédiction acceptée est sûre. Le seuil à 80 % de couverture retire surtout les paires peu confiantes, mais il reste un tiers d'erreurs parmi les paires conservées, y compris des erreurs très confiantes comme 142643c.

**Q5. Pourquoi le seuil est-il choisi sur la calibration et pas sur la validation ?**

Pour éviter toute fuite d'information : la calibration est issue du train. Le seuil qui vise 80 % de couverture y est appris, puis gelé et appliqué tel quel à matched et mismatched. Les scores finaux ne servent jamais à régler le seuil.

**Q6. Les huit cas contrôlés sont-ils représentatifs ?**

Non, et le rapport le dit explicitement : ce sont des cas construits à la main pour sonder des comportements précis (invariance au style, sensibilité aux quantités). Ils ne donnent pas un taux d'erreur généralisable. J'ai complété par un contrôle systématique sur 500 paires stratifiées par genre avec ponctuation retirée : exactitude A 57,2 %, B 56,6 %, stabilité B 92,4 % ; les quatre cas de quantité restent manuels.

**Q7. Pourquoi le test officiel n'est-il pas utilisé ?**

Le périmètre du projet est la validation matched/mismatched et l'audit du protocole. Le test officiel MultiNLI est laissé de côté pour éviter toute adaptation sur le test et parce que le rapport se concentre sur la comparaison matched/mismatched. Le protocole final devrait le réserver à une évaluation unique après gel complet.

**Q8. Le modèle B tient-il face aux changements de style et de quantité ?**

Pas de façon universelle. Sur les quatre cas de style, B réussit 5/8 formulations contre 3/8 pour A ; sur les 500 paires sans ponctuation, B reste stable sur 92,4 % des paires. Sur les quatre cas de quantité, A réussit 5/8 contre 2/8 pour B. Le point fort dépend donc de la tâche ; aucun des deux modèles n'est fiable sur tout.

**Q9. Quelle est la prochaine étape la plus utile ?**

Deux priorités : (1) valider sur de vrais dossiers éditoriaux avec des coûts d'erreur fixés par les utilisateurs (une contradiction manquée n'a pas le même coût qu'un neutre signalé), et (2) étendre le contrôle systématique aux quatre cas de quantité, encore manuels, puis réserver le test officiel à une évaluation unique.

## Vérifications avant de commencer

- [ ] Diapositive 1 affichée ; minuteur lancé ; eau à portée de main.
- [ ] Interface vérifiée : `index.html` ouverte dans un navigateur (flèches, `N` pour les notes, `F` pour le plein écran).
- [ ] Démo : `npm --prefix web run dev` déjà lancé dans un second terminal, ou capture de secours prête.
- [ ] Seuil de rejet de la démo remis sur « Revenir au seuil de calibration ».
- [ ] Chiffres relus à voix haute : 19 647 paires, +0,032 hors genre, 80,6 % de couverture, 33,3 % de risque, 7 924 paires conservées.
- [ ] Micro testé ; questions prises à la fin, pas pendant les chiffres.

---

*Document généré depuis `content.py` par `build_docs.py` : toute correction de fond doit être faite dans `content.py` puis propagée via les scripts de build.*
