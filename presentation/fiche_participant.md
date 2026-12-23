# Fiche participant · Inférence hors genre

**B01 · Groupe 2 · Projet TALN · décembre 2026**

> **Question directrice :** une conclusion tient-elle encore quand le texte change de genre ?
>
> **Réponse en une phrase :** le réseau d'alignement améliore réellement la macro-F1 hors genre, mais le risque résiduel reste trop élevé pour automatiser la décision éditoriale.

---

## 1. Sept points à retenir

1. **Le problème est éditorial autant que technique.** Une hypothèse peut être compatible avec un extrait sans être garantie par lui : « plausible » ne veut pas dire « justifié ».
2. **Le protocole est verrouillé avant de regarder les résultats.** Même nettoyage V1, mêmes partitions, calibration et seuil gelés sur la calibration, aucune retouche sur les validations.
3. **Le gain hors genre est réel mais mesuré.** B passe de 0,596 à 0,618 de macro-F1 sur *mismatched* : **+0,022**, IC 95 % apparié **[0,013 ; 0,032]**, qui exclut zéro.
4. **Le gain n'est pas uniforme.** Après correction de Bonferroni (IC 99,5 %, dix comparaisons), quatre genres sur dix seulement excluent zéro ; les six autres restent incertains, dont *Lettres*, avec un écart proche de zéro pour la *Revue Verbatim*.
5. **80 % de couverture ne signifie pas 80 % de confiance.** Le seuil gelé de B conserve 80,6 % des paires *mismatched* ; parmi elles, **33,3 % restent mal classées**.
6. **Le point fort dépend de la tâche.** B résiste mieux aux reformulations de style, A aux changements de quantité ; aucun des deux n'est fiable partout.
7. **L'outil vise la relecture, pas le jugement automatique.** Scores calibrés, seuil gelé, interface d'audit : l'humain garde la décision finale.

---

## 2. Les trois relations logiques

| Relation | Symbole | Définition | Exemple |
|---|:---:|---|---|
| **Implication** | ⇒ | Si la prémisse est vraie, l'hypothèse l'est aussi. La preuve est fournie par l'extrait. | « Le rapport a été publié. » ⇒ « Le rapport existe. » |
| **Neutre** | ∼ | L'hypothèse est compatible avec l'extrait, mais celui-ci ne la démontre pas. Une preuve manque. | « Le rapport a été publié. » ∼ « Un économiste l'a rédigé. » |
| **Contradiction** | ⊥ | Les deux phrases ne peuvent pas être vraies ensemble. | « Les dépenses ont augmenté. » ⊥ « Les dépenses ont baissé. » |

**Ce que l'outil doit rendre :** les trois probabilités (pas seulement une étiquette), un signal de relecture sous le seuil, et des décisions traçables.

---

## 3. Terrain et protocole

- **Corpus :** MultiNLI (392 702 paires d'entraînement). Deux validations de 9 815 paires (*matched*, 5 genres vus) et 9 832 paires (*mismatched*, 5 genres jamais vus). Classes équilibrées dans chaque genre → **macro-F1** comme mesure principale.
- **Nettoyage :** V1 minimal retenu ; V2 agressif écarté (il découpe « 8:53 » en « 8 53 » et efface des indices du registre oral).
- **Partitions étanches :** hachage déterministe des prémisses : 32 % fit, 5 % développement, 5 % calibration, le reste du train source laissé en réserve pour le budget CPU. Fit : 124 952 paires ; développement : 19 470 ; calibration : 19 905.
- **Calibration puis gel :** température et seuil visant 80 % de couverture appris sur la calibration, puis gelés avant d'ouvrir *matched* et *mismatched*.
- **Évaluation :** intervalles de confiance à 95 % appariés par prémisse, 1 000 bootstraps groupés, mêmes tirages pour A et B ; par genre, IC 99,5 % corrigés pour dix comparaisons (Bonferroni). **Le test officiel MultiNLI n'est pas utilisé.**
- **Nuance de lecture :** *matched* et *mismatched* diffèrent aussi par le contenu des paires ; l'écart mesure un transfert, pas un effet causal isolé du style.

---

## 4. Les deux architectures

| | **Modèle A · référence rapide et inspectable** | **Modèle B · interaction explicite** |
|---|---|---|
| **Représentation** | TF-IDF 1–2 mots (65 000 traits), canaux prémisse / hypothèse / minimum, 6 variables de paire | Vecteurs de 48 dimensions, convolution locale, alignement croisé prémisse ↔ hypothèse |
| **Décision** | Régression logistique L2 (C = 4) | Comparaisons source / alignée / différence / produit, pooling moyenne et max, 1 486 723 paramètres |
| **Coût CPU** | 77,2 s (120 itérations) | 576,0 s (5 époques) |
| **Latence unitaire (CPU, batch 1)** | médiane 1,3 ms · p95 2,1 ms | médiane 0,9 ms · p95 1,4 ms |
| **Ce que le gain mesure** | Le gain compare **deux chaînes complètes** : ce n'est pas une ablation isolant l'attention. | |

---

## 5. Résultats clés

### Macro-F1 sur les deux validations

| Validation | Modèle A | Modèle B | Écart B − A | IC 95 % apparié |
|---|---:|---:|---:|---|
| **Matched** · 9 815 paires, genres vus | 0,585 | 0,618 | **+0,033** | [0,023 ; 0,043] |
| **Mismatched** · 9 832 paires, genres inédits | 0,596 | 0,618 | **+0,022** | [0,013 ; 0,032] |

Sur *mismatched*, 4 702 paires sont justes pour A et B, 1 156 ne le sont que pour A, 1 381 que pour B, et **2 593 sont fausses pour les deux**. Le solde net est de +225 paires sur 9 832.

### Transfert par genre (écart B − A)

**IC 99,5 % corrigé (Bonferroni, 10 comparaisons) qui exclut zéro, 4 genres :** Face à face +0,064 · Fiction +0,050 · Téléphone +0,043 · Administration +0,036.

**IC 99,5 % corrigé qui traverse zéro, 6 genres :** Presse Slate +0,021 · Guide de voyage +0,015 · Lettres +0,023 · 11-Septembre +0,014 · Ouvrages OUP +0,008 · Revue Verbatim −0,001.

*Lecture :* la correction de Bonferroni élargit les intervalles par genre ; mieux vaut ne pas conclure à un gain pour un genre dont l'intervalle traverse zéro.

**Contrôle hors prémisses vues :** après retrait des prémisses déjà rencontrées au fit (100 paires *matched*, 6 *mismatched*), B reste à 0,618 / 0,617. Le gain ne vient pas d'un simple recouvrement.

**Contrôle systématique de style :** 500 paires stratifiées (100 par genre), ponctuation retirée ; exactitude A 59,8 %, B 58,6 % ; B garde la même prédiction sur 92,2 % des paires. Les quatre cas de quantité restent manuels.

---

## 6. Fiabilité, calibration et rejet

| Indicateur | Modèle A | Modèle B |
|---|---:|---:|
| ECE *matched* / *mismatched* après calibration | 0,007 / 0,017 | 0,016 / 0,017 |
| AURC *mismatched* | 0,276 | 0,237 |
| Couverture au seuil gelé (*mismatched*) | 80,0 % | 80,6 % |
| Paires conservées (*mismatched*) | 7 866 | 7 924 |
| **Risque résiduel parmi les paires conservées** | **36,2 %** | **33,3 %** |

**À retenir :** une ECE basse signifie que les probabilités sont bien calibrées en moyenne, pas que chaque décision acceptée est sûre. À 80,6 % de couverture, B se trompe encore sur 33,3 % des paires conservées : environ **une décision sur trois** reste à relire. Le seuil alerte, l'humain décide.

**Sensibilité au coût (modèle B, *mismatched*) :** si toutes les erreurs coûtent pareil, le seuil optimal 0,334 conserve 100,0 % des paires ; si une contradiction manquée coûte dix fois plus cher qu'une autre erreur, le seuil 0,742 ne conserve plus que 25,0 % des paires. Limite : MultiNLI ne fixe pas le coût éditorial réel.

---

## 7. Deux manières de se tromper

### Cas réel 142643c · *matched*, genre Administration, vérité : Contradiction

- **Prémisse (traduction) :** « Les hypothèses technologiques standard du scénario A ont été utilisées par l'EIA pour **développer** les projections de référence AEO2001. »
- **Hypothèse (traduction) :** « L'EIA a utilisé ces hypothèses standard pour **éliminer** les projections de référence AEO2001. »
- **Prédictions :** A et B prédisent tous deux **Implication** : 54,8 % pour A, 73,9 % pour B. P(Contradiction) = 15,4 % (A) et 15,8 % (B).
- **Indice local :** retirer le mot « eliminate » augmente la probabilité de la classe prédite (Implication) de **+0,140**, soit +14 points de probabilité.
- **Leçon :** même acteur, même objet, beaucoup de mots communs. **Le recouvrement lexical ne mesure pas la relation logique.**

### Huit cas contrôlés artisanaux (non représentatifs)

| Transformation | Modèle A | Modèle B | Lecture |
|---|---:|---:|---|
| **Reformulation de style** (4 paires, 8 formulations) | 3/8 corrects ; 1/4 paire stable et juste | **5/8 corrects ; 2/4 paires stables et justes** | B résiste mieux au style. |
| **Changement de quantité** (4 paires, 8 formulations) | **5/8 corrects** | 2/8 corrects | A résiste mieux aux quantités ; B conserve souvent la même classe. |

Ces huit cas sondent des comportements précis ; ils ne donnent pas un taux d'erreur généralisable.

**Compléments de robustesse :** trois graines (37411 à 37413) donnent un écart-type de macro-F1 pour B de 0,0049 *matched* et 0,0004 *mismatched* ; A est déterministe. La latence unitaire sur CPU, une paire à la fois, a une médiane de 1,3 ms pour A et 0,9 ms pour B (p95 2,1 et 1,4 ms), à distinguer des temps d'entraînement en lot (77 s et 576 s).

---

## 8. La méthode 4R

| | Étape | Ce que le projet a fait |
|---|---|---|
| **R** | **Résultat** | Établir un gain réel hors genre : +0,022 de macro-F1, IC [0,013 ; 0,032]. |
| **R** | **Répartition** | Descendre par genre : 4 genres sur 10 avec IC 99,5 % excluant zéro, 6 incertains ; 2 593 paires fausses pour A et B. |
| **R** | **Réglage** | Calibrer et geler sur la calibration avant d'évaluer ; 80,6 % de couverture pour B ; sensibilité au coût testée de 100,0 % à 25,0 % de couverture. |
| **R** | **Relecture** | Mesurer le risque résiduel : 33,3 % d'erreurs conservées. Le seuil alerte, l'humain tranche. |

**Dans votre travail :** à quel moment passez-vous d'un tableau de métriques à une décision d'utilisation ? Quels coûts d'erreur pèsent le plus dans votre contexte ?

---

## 9. Interface de relecture et suite du projet

**Interface React locale**, alimentée par le JSON évalué ; elle n'entraîne rien dans le navigateur. Trois gestes :

1. **Comparer** : basculer *matched* / *mismatched*, filtrer par genre, lire les intervalles appariés.
2. **Relire un cas** : ouvrir 142643c, comparer les probabilités A / B, cliquer sur un mot pour voir la variation du score.
3. **Régler le rejet** : déplacer le seuil, lire couverture et risque, revenir au seuil de calibration.

**Prochaines étapes :** valider sur de vrais dossiers éditoriaux avec un coût d'erreur fixé par les utilisateurs ; étendre les contrôles systématiques aux quatre cas de quantité et à d'autres genres ; réserver le test officiel MultiNLI à une évaluation finale unique.

---

## Glossaire

- **Macro-F1 :** moyenne non pondérée des F1 des trois classes ; adaptée à des classes équilibrées.
- **Matched / mismatched :** validations MultiNLI sur genres vus / jamais vus à l'entraînement.
- **ECE (*Expected Calibration Error*) :** écart moyen entre confiance annoncée et exactitude observée.
- **AURC (*Area Under the Risk–Coverage Curve*) :** aire sous la courbe risque-couverture ; plus basse = meilleur classement des erreurs.
- **Couverture :** part des paires conservées par le seuil de rejet.
- **Risque résiduel :** part d'erreurs parmi les paires conservées.

---

## Ressources du projet

- Diaporama interactif : `presentation/index.html` (flèches ← / →, `N` pour les notes, `F` pour le plein écran).
- Version imprimable : `presentation/B01_Groupe2_Inference_Hors_Genre.pdf` (8 pages).
- Version éditable : `presentation/B01_Groupe2_Inference_Hors_Genre.pptx` (notes orateur incluses).
- Rapport et résultats vérifiés : `RAPPORT.pdf`, `evaluation/results.json`, `contenu/chapitre3.tex` à `chapitre5.tex`.
