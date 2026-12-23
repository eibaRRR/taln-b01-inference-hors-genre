# -*- coding: utf-8 -*-
"""Notes orateur et métadonnées de la présentation B01 · Groupe 2 (8 diapositives)."""

from metrics_text import M

SLIDES = [
    {
        "num": 1,
        "title": "Inférence hors genre",
        "kicker": "Ouverture",
        "duration": "0:45",
        "seconds": 45,
        "notes": (
            "Bonjour. Tout le projet tient dans une question d'éditeur : quand une conclusion est rédigée dans un autre genre que l'extrait qu'elle résume, peut-on encore lui faire confiance ? "
            "Nous avons comparé deux systèmes sur MultiNLI, avec le même protocole. "
            f"Trois chiffres : 19 647 paires évaluées, un gain de {M['GAP_MISMATCHED']} point de macro-F1 hors genre pour le réseau d'alignement, et surtout {M['REJ_RISK_B']} d'erreurs résiduelles parmi les paires qu'il garde. "
            "C'est ce dernier chiffre qui fixe le cadre : un outil de relecture, pas un juge."
        ),
        "transition": "Commençons par le problème que le système doit résoudre.",
    },
    {
        "num": 2,
        "title": "Plausible ne veut pas dire justifié",
        "kicker": "Le problème",
        "duration": "1:05",
        "seconds": 65,
        "notes": (
            "Le système reçoit deux textes en anglais, une prémisse et une hypothèse, et doit dire quelle relation les unit. "
            "L'implication, c'est quand l'extrait garantit la conclusion. La contradiction, quand les deux ne peuvent pas être vrais ensemble. "
            "Le neutre est le cas le plus subtil : l'hypothèse est compatible avec l'extrait, mais celui-ci ne fournit pas la preuve ; il manque une information. C'est très fréquent en contexte éditorial. "
            "La difficulté n'est pas seulement de classer ces trois cas, mais de le faire quand le genre change : cinq genres à l'entraînement, cinq genres jamais vus en validation. "
            "Et comme une erreur confiante coûte cher, on ne demande pas seulement une étiquette : on veut trois probabilités et un signal de relecture."
        ),
        "transition": "Pour que la comparaison ait un sens, nous avons verrouillé le protocole et choisi deux architectures complémentaires.",
    },
    {
        "num": 3,
        "title": "Un protocole verrouillé, deux architectures",
        "kicker": "Protocole & architectures",
        "duration": "2:00",
        "seconds": 120,
        "notes": (
            "Le corpus est MultiNLI : 392 702 paires d'entraînement et deux validations. Matched contient 9 815 paires sur cinq genres présents dans le train ; mismatched 9 832 paires sur cinq genres absents : face-à-face, lettres, rapports du 11-Septembre, ouvrages OUP et revues Verbatim. Les classes sont équilibrées dans chaque genre, donc le macro-F1 est la mesure principale. "
            "Le protocole est verrouillé. Les paires sont groupées par prémisse : 32 % pour le fit, 5 % pour le développement, 5 % pour la calibration. Le reste du train source est laissé en réserve pour le budget CPU. Nous gardons le nettoyage V1 minimal et écartons V2, qui découpe « 8:53 » en « 8 53 » et efface des marqueurs oraux. La température et le seuil de rejet visant 80 % de couverture sont appris sur la calibration, puis gelés avant d'ouvrir les validations. Le test officiel n'est pas utilisé et les intervalles à 95 % sont appariés par prémisse, avec 1 000 bootstraps groupés. "
            "Sur ces mêmes partitions, deux architectures. A, notre référence rapide et inspectable, combine TF-IDF 1–2 mots, canaux prémisse / hypothèse / minimum, six variables de paire et une régression logistique L2. Coût : " + M['TRAIN_A_S'] + " secondes de CPU. B est un réseau d'alignement compact. Il projette chaque mot en 48 dimensions, applique une convolution locale, aligne les mots des deux phrases, compare et agrège par moyenne et maximum. 1,49 million de paramètres, " + M['TRAIN_B_S'] + " secondes de CPU. Le gain comparera deux chaînes complètes, pas une brique isolée."
        ),
        "transition": "Voyons maintenant ce que donnent ces deux modèles sur les validations.",
    },
    {
        "num": 4,
        "title": "Un gain réel, pas une révolution",
        "kicker": "Résultat principal",
        "duration": "1:15",
        "seconds": 75,
        "notes": (
            f"Sur les genres vus, A obtient {M['A_MATCHED']} de macro-F1 et B {M['B_MATCHED']}, soit un écart de {M['GAP_MATCHED']}, avec un intervalle de confiance à 95 % de {M['GAP_MATCHED_CI']}. "
            f"Sur les genres jamais vus, A obtient {M['A_MISMATCHED']} et B {M['B_MISMATCHED']}, soit {M['GAP_MISMATCHED']}, avec un intervalle de {M['GAP_MISMATCHED_CI']}. Les deux intervalles excluent zéro : le gain est réel sur ce jeu de données. "
            "Il faut quand même le lire avec mesure. Le gain est plus faible hors genre, et l'exactitude plafonne autour de 62 %. Sur mismatched, B apporte " + M['PAIRED_B_ONLY'] + " victoires uniques, mais A en garde " + M['PAIRED_A_ONLY'] + " : le gain net est de " + M['PAIRED_NET'] + " paires sur 9 832. "
            "C'est mieux, ce n'est pas un changement de nature."
        ),
        "transition": "Ce gain moyen cache cependant des situations très différentes selon les genres.",
    },
    {
        "num": 5,
        "title": "B gagne, mais pas partout",
        "kicker": "Transfert par genre",
        "duration": "1:30",
        "seconds": 90,
        "notes": (
            f"Quand on descend au niveau des genres, le tableau se fragmente. Après correction de Bonferroni pour dix comparaisons, {M['GENRE_EXCL_WORD']} intervalles à 99,5 % excluent zéro : fiction, administration, téléphone, face-à-face et lettres. Le gain le plus net est en face-à-face, {M['GENRE_MAX_DELTA']}. "
            "Pour la presse Slate, les guides de voyage, le 11-Septembre, les ouvrages OUP et Verbatim, l'intervalle traverse zéro : on ne peut pas affirmer que B fait mieux. Le gain le plus faible est en 11-Septembre. "
            "C'est important pour un usage éditorial : on ne peut pas promettre un gain uniforme sur tous les types de textes. "
            "J'ai aussi vérifié que le gain ne venait pas des prémisses déjà vues pendant l'entraînement : en les retirant, B reste à " + M['UNSEEN_B_MATCHED'] + " sur matched et " + M['UNSEEN_B_MISMATCHED'] + " sur mismatched. Le résultat tient."
        ),
        "transition": "Reste la question qui compte le plus pour l'éditeur : quand le modèle accepte une paire, peut-on lui faire confiance ?",
    },
    {
        "num": 6,
        "title": "80 % de couverture, 33 % d'erreurs résiduelles",
        "kicker": "Fiabilité & rejet",
        "duration": "1:25",
        "seconds": 85,
        "notes": (
            "Les probabilités brutes sont calibrées par température sur une partition dédiée du train. Après calibration, l'ECE descend à " + M['ECE_B'].split('/')[1].strip() + " pour B sur mismatched (" + M['ECE_A'].split('/')[1].strip() + " pour A), ce qui est bas. Mais une bonne calibration ne veut pas dire zéro erreur. "
            f"Le seuil de rejet de B est fixé sur la calibration pour viser 80 % de couverture, puis appliqué tel quel hors genre. Résultat : B conserve {M['REJ_COV_B']} des paires mismatched, et parmi ces paires conservées, {M['REJ_RISK_B']} sont encore mal classées. "
            "Autrement dit, même en rejetant près d'une paire sur cinq, un tiers des décisions restantes reste faux. A fait un peu moins bien sur les deux tableaux : " + M['REJ_COV_A'] + " de couverture pour " + M['REJ_RISK_A'] + " de risque. "
            f"J'ai aussi fait varier le coût des erreurs sur le modèle B, en mismatched. Si toutes les erreurs coûtent pareil, le seuil optimal {M['COST_THR_R1']} garde {M['COST_COV_R1']} des paires. Si une contradiction manquée coûte dix fois plus cher, le seuil {M['COST_THR_R10']} ne garde plus que {M['COST_COV_R10']} des paires. Mais MultiNLI ne fixe pas le vrai coût éditorial."
        ),
        "transition": "Pour comprendre ce qui résiste, regardons un cas réel et quelques cas construits.",
    },
    {
        "num": 7,
        "title": "Quand la confiance se trompe",
        "kicker": "Limites & robustesse",
        "duration": "1:30",
        "seconds": 90,
        "notes": (
            f"Voici le cas 142643c. La prémisse dit que les hypothèses ont servi à produire des projections ; l'hypothèse dit qu'elles ont servi à les éliminer. Même agent, même objet, mais la relation est une contradiction. Les deux modèles prédisent une implication, et B avec {M['CASE_B_PRED']} de probabilité. Le recouvrement lexical ne mesure pas la relation logique. "
            "J'ai construit huit cas artisanaux. Style : B réussit 5 cas sur 8, A 3 sur 8. Quantité : A 5 sur 8, B 2 sur 8. Ils ne donnent pas un taux d'erreur. "
            f"J'ai ensuite mesuré {M['SYS_N']} paires stratifiées, ponctuation retirée : A atteint {M['SYS_ACC_A']}, B {M['SYS_ACC_B']}, et B garde la même prédiction sur {M['SYS_STABLE_B']} des paires ; les quatre cas de quantité restent manuels. Avec {M['SEED_COUNT']} graines, l'écart-type de macro-F1 de B vaut {M['SEED_SD_B_MATCHED']} sur matched et {M['SEED_SD_B_MISMATCHED']} sur mismatched ; A est déterministe. Enfin, la latence unitaire sur CPU, une paire à la fois, a une médiane de {M['LAT_MED_A']} pour A et {M['LAT_MED_B']} pour B, avec des p95 de {M['LAT_P95_A']} et {M['LAT_P95_B']}."
        ),
        "transition": "Tout cela est observable dans l'interface de relecture que nous avons développée.",
    },
    {
        "num": 8,
        "title": "Un meilleur lecteur. Pas encore un juge.",
        "kicker": "Démonstration & conclusion",
        "duration": "1:15",
        "seconds": 75,
        "notes": (
            "Cette interface React lit les résultats vérifiés ; elle n'entraîne rien. Trois gestes : comparer matched et mismatched, ouvrir un genre ; relire le cas 142643c en cliquant sur « eliminate » pour voir bouger le score ; régler le seuil et lire le compromis couverture / risque. Si la démo ne passe pas, la capture sert de secours. "
            f"Trois chiffres pour conclure : {M['GAP_MISMATCHED']} de macro-F1 hors genre, avec un intervalle qui exclut zéro ; {M['REJ_COV_B']} de couverture, mais {M['REJ_RISK_B']} d'erreurs parmi les paires conservées ; et {M['GENRE_EXCL_COUNT']} genres sur 10 seulement où l'écart exclut zéro après correction de Bonferroni. Les trois graines et les {M['SYS_N']} paires sans ponctuation vont dans le même sens : B varie peu, mais reste fragile. "
            "Un meilleur lecteur, pas encore un juge. La suite : de vrais dossiers éditoriaux avec un coût fixé par les utilisateurs, et le test officiel gardé pour la fin. Merci."
        ),
        "transition": "Place aux questions.",
    },
]

TOTAL_SECONDS = sum(s["seconds"] for s in SLIDES)

QA = [
    ("Pourquoi le gain hors genre est-il plus faible que sur matched ?",
     "Les genres mismatched sont absents du train : le modèle doit transférer ses régularités vers des registres, des longueurs et des vocabulaires différents. L'écart " + M['GAP_MISMATCHED'] + " reste positif avec un IC qui exclut zéro, mais il ne faut pas promettre le même gain partout : après correction de Bonferroni, " + str(len(M['GENRE_TRAVERSE'])) + " genres ont un IC 99,5 % qui traverse zéro."),
    ("Le gain de B vient-il de prémisses déjà vues à l'entraînement ?",
     "Le contrôle hors prémisses vues retire les paires dont la prémisse normalisée apparaît dans le fit (100 en matched, 6 en mismatched). Les scores de B restent " + M['UNSEEN_B_MATCHED'] + " et " + M['UNSEEN_B_MISMATCHED'] + " : le gain n'est pas porté par ce recouvrement. Le protocole principal reste sur les partitions officielles."),
    ("Pourquoi ne pas avoir utilisé un Transformer préentraîné ?",
     "Le rapport justifie le budget et la vérification : un Transformer déjà ajusté sur MultiNLI compliquerait le contrôle d'exposition aux données, et un grand modèle entraîné localement dépasserait le budget CPU. Le réseau B est volontairement compact (1,49 M de paramètres) et entraînable localement."),
    ("Pourquoi 33,3 % de risque alors que l'ECE est basse (0,017) ?",
     "L'ECE mesure l'écart moyen entre confiance et exactitude sur des tranches ; elle ne garantit pas que chaque prédiction acceptée est sûre. Le seuil à 80 % de couverture retire surtout les paires peu confiantes, mais il reste un tiers d'erreurs parmi les paires conservées, y compris des erreurs très confiantes comme 142643c."),
    ("Pourquoi le seuil est-il choisi sur la calibration et pas sur la validation ?",
     "Pour éviter toute fuite d'information : la calibration est issue du train. Le seuil qui vise 80 % de couverture y est appris, puis gelé et appliqué tel quel à matched et mismatched. Les scores finaux ne servent jamais à régler le seuil."),
    ("Les huit cas contrôlés sont-ils représentatifs ?",
     "Non, et le rapport le dit explicitement : ce sont des cas construits à la main pour sonder des comportements précis (invariance au style, sensibilité aux quantités). Ils ne donnent pas un taux d'erreur généralisable. J'ai complété par un contrôle systématique sur " + M['SYS_N'] + " paires stratifiées par genre avec ponctuation retirée : exactitude A " + M['SYS_ACC_A'] + ", B " + M['SYS_ACC_B'] + ", stabilité B " + M['SYS_STABLE_B'] + " ; les quatre cas de quantité restent manuels."),
    ("Pourquoi le test officiel n'est-il pas utilisé ?",
     "Le périmètre du projet est la validation matched/mismatched et l'audit du protocole. Le test officiel MultiNLI est laissé de côté pour éviter toute adaptation sur le test et parce que le rapport se concentre sur la comparaison matched/mismatched. Le protocole final devrait le réserver à une évaluation unique après gel complet."),
    ("Le modèle B tient-il face aux changements de style et de quantité ?",
     "Pas de façon universelle. Sur les quatre cas de style, B réussit " + M['CTRL_STYLE_B'] + " formulations contre " + M['CTRL_STYLE_A'] + " pour A ; sur les " + M['SYS_N'] + " paires sans ponctuation, B reste stable sur " + M['SYS_STABLE_B'] + " des paires. Sur les quatre cas de quantité, A réussit " + M['CTRL_QTY_A'] + " contre " + M['CTRL_QTY_B'] + " pour B. Le point fort dépend donc de la tâche ; aucun des deux modèles n'est fiable sur tout."),
    ("Quelle est la prochaine étape la plus utile ?",
     "Deux priorités : (1) valider sur de vrais dossiers éditoriaux avec des coûts d'erreur fixés par les utilisateurs (une contradiction manquée n'a pas le même coût qu'un neutre signalé), et (2) étendre le contrôle systématique aux quatre cas de quantité, encore manuels, puis réserver le test officiel à une évaluation unique."),
]

DEMO_SCRIPT = [
    ("Avant la prise de parole (hors minutage)", "Ouvrir web/dist/index.html ou lancer `npm --prefix web run dev` puis ouvrir l'adresse locale. Garder le rapport PDF (`RAPPORT.pdf`) et la capture `presentation/assets/interface_cas.png` en secours."),
    ("Pendant « comparer » (≈ 20 s)", "Ouvrir l'onglet « Comparatif ». Cliquer sur « Mismatched » : montrer " + M['A_MISMATCHED'] + " pour A et " + M['B_MISMATCHED'] + " pour B, l'écart " + M['GAP_MISMATCHED'] + " et l'intervalle. Cliquer sur un genre, par exemple « Face à face » (" + M['GENRE_MAX_DELTA'] + ") puis « Presse Slate » (intervalle qui traverse zéro)."),
    ("Pendant « relire » (≈ 25 s)", "Ouvrir « Cas annotés », rester sur MultiNLI, sélectionner « Les mêmes mots, un autre sens » (142643c). Montrer les trois probabilités de A puis de B. Cliquer sur le mot souligné « eliminate » (ou un autre mot surligné) pour afficher la variation de probabilité après retrait."),
    ("Pendant « régler » (≈ 20 s)", "Ouvrir « Seuil de rejet », choisir « Mismatched » et le modèle B. Montrer le point gelé : couverture " + M['REJ_COV_B'] + ", risque " + M['REJ_RISK_B'] + ", " + M['REJ_ACCEPTED_B'] + " paires gardées. Déplacer légèrement le curseur pour montrer le compromis, puis cliquer sur « Revenir au seuil de calibration »."),
    ("Pendant la conclusion (≈ 10 s)", "Revenir à l'onglet « Comparatif » ou laisser la capture affichée. Les onglets « Protocole » et « Audit des données » restent disponibles pour les questions."),
]
