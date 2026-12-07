# B01 — Groupe 2 : Analyse d'inférence hors genre (MultiNLI)

**Séance 1 : cadrage, exploration, prétraitement.** Aucun entraînement de modèle, aucune méthode avancée.
Tout ce qui suit a été exécuté sur la machine (Python 3.11.9, `datasets` 5.2.0).

---

## 0. Traçabilité (exigence de la fiche « Données et conditions »)

| Élément | Valeur |
|---|---|
| Corpus | `nyu-mll/multi_nli` (Hugging Face) — https://huggingface.co/datasets/nyu-mll/multi_nli |
| Chargement | `datasets.load_dataset("nyu-mll/multi_nli")`, version 5.2.0, cache local `~/.cache/huggingface` |
| Licence indiquée sur la fiche | **cc-by-3.0** → attribution obligatoire, à revérifier sur la page source avant l'évaluation finale |
| Date de consultation des liens | 20 octobre 2026 (fiche) — corpus chargé aujourd'hui depuis le cache HF |
| Langue | Corpus en anglais ; ce rapport est en français |
| Splits utilisés aujourd'hui | `validation_matched` (9 815) et `validation_mismatched` (9 832) ; `train` (392 702) inspecté en statistiques seulement |
| Fichiers produits | `examples_5.json`, `exemples_quantite.json`, `exemples_style.json`, `preprocess_stats.json`, `compare_variants.json`, `cleaned/v1_minimal/*.jsonl`, `cleaned/v2_agressif/*.jsonl` |

Scripts : `01_exploration.py` → `02_preprocess.py` → `03_compare_variants.py` (exécutables dans cet ordre).

---

## 1. Reformulation du besoin

**Besoin de l'équipe éditoriale.** Un éditeur veut savoir si une **conclusion** (rédigée dans un style donné) est réellement **soutenue** par un **extrait** provenant d'un autre genre de texte (rapport administratif, transcription orale, guide de voyage, essai journalistique…). Il ne veut pas une réponse binaire opaque : il veut **la relation, la justification, et savoir quand le système doit s'abstenir**.

**Reformulation en problème de TALN.** C'est une tâche d'**inférence textuelle (NLI)** à trois classes — *entailment* / *neutral* / *contradiction* — évaluée en **transfert de domaine** : les genres vus à l'entraînement (matched) diffèrent des genres d'évaluation (mismatched). Le cœur du problème n'est pas la performance brute mais **la dégradation hors genre** et **la fiabilité de la confiance affichée**.

**Ce que le système devra produire (cible finale, pas aujourd'hui).**
1. une étiquette parmi 3 ;
2. une **justification** (les mots/segments qui portent la relation) ;
3. un **score d'incertitude** permettant de **rejeter** les cas douteux (courbe risque-couverture) ;
4. une indication de **genre** pour l'analyse par genre.

**Critères de réussite retenus** (rappel de la fiche) : macro-F1 par genre + risque-couverture, **aucune adaptation sur le test**. Les seuils et règles utilisés aujourd'hui sont donc fixés *a priori* et jamais ajustés sur les données d'évaluation.

**Périmètre de la séance.** Cadrage + exploration + prétraitement + comparaison de deux variantes de prétraitement. Pas de modèle, pas d'entraînement.

---

## 2. Exploration du corpus

### 2.1 Structure

| Split | Lignes | Genres |
|---|---|---|
| `train` | 392 702 | fiction, government, slate, telephone, travel |
| `validation_matched` | 9 815 | fiction (1 973), government (1 945), slate (1 955), telephone (1 966), travel (1 976) |
| `validation_mismatched` | 9 832 | facetoface (1 974), letters (1 977), nineeleven (1 974), oup (1 961), verbatim (1 946) |

Colonnes : `promptID`, `pairID`, `premise`, `premise_binary_parse`, `premise_parse`, `hypothesis`, `hypothesis_binary_parse`, `hypothesis_parse`, `genre`, `label`.
Les colonnes `*_parse` sont des analyses syntaxiques pré-calculées : **elles ne seront pas utilisées** (elles ne sont pas disponibles pour du texte réel d'un éditeur, donc les garder créerait un fossé entre l'évaluation et l'usage).

### 2.2 Équilibre des classes

Les trois classes sont équilibrées **à l'intérieur de chaque genre** (~1/3 chacune), dans les deux splits. Conséquence méthodologique : l'exactitude globale est peu informative, **la macro-F1 par genre** est la bonne métrique (elle l'est d'autant plus qu'un genre peut être déséquilibré plus tard).

### 2.3 Longueurs (mots) par genre — `validation_matched`

| Genre | Prémisse (moy.) | Prémisse (méd.) | Hypothèse (moy.) | Ratio H/P |
|---|---|---|---|---|
| fiction | 11.5 | 9 | 8.4 | 0.73 |
| government | 21.3 | 20 | 10.9 | 0.51 |
| slate | 18.9 | 16 | 10.1 | 0.53 |
| telephone | 23.3 | 17 | 9.5 | 0.41 |
| travel | 21.3 | 20 | 10.7 | 0.50 |

Le genre `fiction` a des prémisses deux fois plus courtes que `telephone` : **la longueur est un signal de genre**, donc un raccourci possible pour un modèle. À surveiller.

### 2.4 Artefact connu : la longueur de l'hypothèse corrèle avec le label

| Split | entailment | neutral | contradiction |
|---|---|---|---|
| matched | 9.90 mots | 10.53 | 9.34 |
| mismatched | 11.01 | 11.33 | 10.14 |

Les hypothèses de *contradiction* sont systématiquement plus courtes. Un modèle peut exploiter ce biais sans comprendre la relation : c'est exactement ce qu'il faut neutraliser plus tard (test de robustesse par transformation contrôlée, cf. §6).

### 2.5 Contrôles de qualité

| Split | Prémisse vide | Hypothèse vide | Doublons exacts (premise, hypothesis) |
|---|---|---|---|
| train | 0 | 0 | **125** |
| validation_matched | 0 | 0 | 0 |
| validation_mismatched | 0 | 0 | **2** |

Aucun label `-1` (non annoté) dans les splits de validation. Les 125 doublons de `train` sont à traiter avant tout entraînement ultérieur (risque de fuite entre train et validation si un couple apparaît des deux côtés — à vérifier explicitement).

### 2.6 Défauts de texte repérés (non corrigés automatiquement)

| Défaut | matched | mismatched | Exemple réel |
|---|---|---|---|
| Trait d'union conditionnel `U+00AD` (invisible, coupe les mots) | 45 lignes | 0 | `Crosethe Rue de Rivoli` (travel) |
| Mojibake probable (`??`, `?¨`, symboles phonétiques) | 56 | 28 | `Gruy?¨re` (verbatim), `R??publique` (travel) |
| Point collé au mot suivant | 19 | 3 | `error.The`, `eat.Most` |

Ces défauts sont **concentrés sur certains genres** (travel, verbatim, nineeleven) : ils constituent donc un facteur de bruit **corrélé au genre**, ce qui est précisément le genre de confound qui peut fausser une mesure d'écart matched/mismatched. Décision : on **signale** et on documente, on ne devine pas l'encodage d'origine (ce serait une correction non justifiée).

---

## 3. Les cinq entrées examinées et leurs sorties attendues

Sélection par critères explicites (voir `01_exploration.py`, §6) puis figée par `pairID` pour que la comparaison avant/après soit reproductible. Les 3 cas typiques couvrent les 3 classes et 3 genres ; les 2 cas difficiles sont décrits en détail.

### Exemple 1 — typique, `entailment` (travel, `522e`)
- **P** : « All of the islands are now officially and proudly part of France, not colonies as they were for some three centuries. »
- **H** : « The islands are part of France now instead of just colonies. »
- **Sortie attendue** : `entailment` — paraphrase ; « not colonies » → « instead of just colonies ». Confiance attendue : haute. Justification attendue : « part of France now » ↔ « officially … part of France ».
- **Piège** : la prémisse contient une **négation** (« not colonies ») qui ne doit **pas** être interprétée comme une contradiction.

### Exemple 2 — typique, `neutral` (slate, `117487n`)
- **P** : « 3) Dare you rise to the occasion, like Raskolnikov, and reject the petty rules that govern lesser men? »
- **H** : « Would you rise up and defeaat all evil lords in the town? »
- **Sortie attendue** : `neutral` — l'hypothèse ajoute « evil lords », « town » absents de la prémisse.
- **Piège** : faute de frappe dans l'hypothèse (« defeaat ») → un prétraitement trop agressif ou un lexique fermé la ferait disparaître.

### Exemple 3 — typique, `contradiction` (travel, `9616c`)
- **P** : « The most important directions are simply up and up leads eventually to the cathedral and fortress …, and down inevitably leads to one of three gates through the wall to the new town. »
- **H** : « Go downwards to one of the gates, all of which will lead you into the cathedral. »
- **Sortie attendue** : `contradiction` — « down → gates → new town » vs « down → gates → cathedral ». La contradiction vient de la **destination**, pas d'un mot de négation.
- **Piège** : prémisse longue, information clé à la fin.

### Exemple 4 — **cas difficile 1** : piège lexical (`contradiction`, government, `142643c`)
- **P** : « The standard technology assumptions of scenario A were used by EIA in the development of the AEO2001 reference case projections. »
- **H** : « EIA used the standard technology assumptions to eliminate the AEO2001 reference case projections. »
- **Sortie attendue** : `contradiction` — même agent, même objet, mais « used … in the development of » vs « used … to eliminate ». **Aucun mot de négation.**
- **Jaccard des mots de contenu = 0.75** (le plus élevé du split pour une contradiction sans négation).
- **Pourquoi c'est difficile** : toute approche fondée sur le recouvrement lexical ou sur la présence de négation se trompe ici — et se trompe **avec une confiance maximale**. C'est le cas qui justifie le futur réglage de rejet : le système doit pouvoir dire « je ne sais pas » plutôt que d'affirmer une entailment.
- **Sortie attendue enrichie** : étiquette + mise en évidence du segment porteur (« in the development of » / « to eliminate ») + incertitude non nulle.

### Exemple 5 — **cas difficile 2** : oral + coréférence (`neutral`, telephone, `50830c`)
- **P** (84 mots) : « um-hum um-hum yeah well uh i can see you know it's it's it's it's kind of funny because we it seems like we loan money you know we money with strings attached and if the government changes and the country that we loan the money to um i can see why the might have a different attitude towards paying it back it's a lot us that you know we don't really loan money to to countries we loan money to governments and it's the »
- **H** : « We don't loan a lot of money. »
- **Sortie attendue** : `neutral` — la prémisse dit « we don't really loan money **to countries** », l'hypothèse généralise « we don't loan a lot of money » : l'hypothèse est **plus forte** que ce que la prémisse autorise, mais ne la contredit pas frontalement.
- **Pourquoi c'est difficile** : (a) dysfluences et répétitions, (b) **prémisse tronquée en fin de phrase** (« and it's the ») — le texte source est incomplet, (c) la relation dépend d'une **portée de quantification** (« to countries » / « a lot of money »), (d) la prémisse est 12 fois plus longue que l'hypothèse.
- **Conséquence pratique** : un éditeur peut légitimement fournir un extrait tronqué → le système doit signaler « prémisse incomplète » plutôt que produire une étiquette sûre.

### Réserve pour l'extension « quantités » (binôme) — `exemples_quantite.json`

| pairID | Genre | Prémisse | Hypothèse | Label |
|---|---|---|---|---|
| `98066c` | government | … acceptable if survival in the controls is **80 percent** or greater. | … acceptable when survival rates … come to at least **70 percent**. | contradiction |
| `2073c` | government | … had **five** attorneys. | The program had only **one single** attorney. | contradiction |
| `78013c` | telephone | … my favorite restaurant is always been **the one closest** … | … always at least **a hundred miles** away … | contradiction |

Ces trois cas serviront de base aux **transformations contrôlées de quantités** (changer 80→70, five→one… et vérifier que l'étiquette suit la logique, pas le style).

---

## 4. Pipeline proposé

```
┌──────────────────────────────────────────────────────────────────────────┐
│ 1. ACQUISITION                                                          │
│    Source brute (HF) ou texte de l'éditeur  →  enregistrement brut      │
│    (fichier, version, date, licence)                                     │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│ 2. CONTRÔLES DE QUALITÉ (sans correction automatique)                    │
│    vide ? doublons ? tronqué ? mojibake ? trait d'union conditionnel ?   │
│    → rapport d'anomalies + décision documentée (corriger / signaler)    │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│ 3. PRÉTRAITEMENT  ← travail d'aujourd'hui                                │
│    V1 minimal (retenu) : espaces, apostrophes typographiques, tirets,    │
│                          caractères invisibles                           │
│    V2 agressif (testé) : + minuscules, ponctuation, dysfluences,         │
│                          nombres en chiffres                             │
│    → export JSONL + statistiques avant/après                             │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│ 4. INFÉRENCE (séances suivantes, hors périmètre aujourd'hui)             │
│    Deux approches à comparer :                                           │
│      A. modèle NLI préentraîné, zéro entraînement                        │
│      B. approche de référence sans modèle (règles + recouvrement)        │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│ 5. INCERTITUDE ET REJET                                                  │
│    score de confiance → seuil de rejet → courbe risque-couverture        │
│    (seuil fixé sur dev, jamais sur le test)                              │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│ 6. ÉVALUATION                                                           │
│    macro-F1 par genre × {matched, mismatched}                            │
│    + écart de domaine + risque-couverture + tests de robustesse         │
│      (style, quantités)                                                  │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│ 7. SORTIE ÉDITORIALE                                                     │
│    étiquette + justification (segments porteurs) + incertitude            │
│    + signalement de genre / d'anomalie de source                         │
└──────────────────────────────────────────────────────────────────────────┘
```

**Points de contrôle (garde-fous) à chaque étage**
- Après 3 : le nombre de mots ne doit pas augmenter (V1), aucune expression de quantité ni de négation ne doit disparaître.
- Après 5 : le taux de rejet doit être reporté **par genre**, sinon un rejet global peut masquer un rejet massif sur un seul genre.
- Après 6 : aucune décision (seuil, règle, hyperparamètre) ne doit être prise en regardant le test.

---

## 5. Prétraitement exécuté — comparaison avant/après

Deux variantes, appliquées aux deux splits de validation, exportées dans `cleaned/`.

### V1 « minimal » — retenue
Espaces multiples → un espace ; apostrophes/guillemets typographiques → ASCII ; tirets cadratins → `-` ; points de suspension `…` → `...` ; suppression des caractères invisibles (`U+00AD`, zero-width).
**Ne touche ni à la casse, ni à la ponctuation, ni aux nombres, ni aux dysfluences.**

### V2 « agressif » — testée, non retenue
V1 + minuscules + suppression de la ponctuation (sauf `?`, `%`, `$`) + suppression des dysfluences orales (`uh`, `um`, `you know`, `i mean`…) + nombres en toutes lettres → chiffres (`five` → `5`).

### Résultats

| Mesure | matched V1 | matched V2 | mismatched V1 | mismatched V2 |
|---|---|---|---|---|
| Lignes modifiées | 2 093 (21,3 %) | 9 794 (99,8 %) | 2 345 (23,9 %) | 9 832 (100 %) |
| Caractères | 1 647 131 → 1 644 699 (−2 432) | → 1 601 616 (−45 515) | 1 762 403 → 1 758 762 (−3 641) | → 1 716 663 (−45 740) |
| Mots | 286 426 → 286 426 (**+0**) | → 284 741 (−1 685) | 299 566 → 299 566 (**+0**) | → 300 018 (**+452**) |
| Vocabulaire | 20 607 → 20 601 | → **14 382 (−30 %)** | 19 290 → 19 290 | → **13 004 (−33 %)** |
| Lignes avec quantité | 2 509 → 2 509 | 2 509 → 2 512 | 2 762 → 2 762 | 2 762 → 2 762 |
| Quantités **déformées** | **0** | **1 242** | **0** | **1 362** |
| Lignes avec négation | 3 307 → 3 307 | 3 307 → 3 307 | 3 238 → 3 238 | 3 238 → 3 238 |
| Lignes où le nb de mots **augmente** | **0** | 537 | **0** | **821** |

### Ce que la comparaison avant/après nous apprend

1. **V1 est sûre et réversible** : 0 mot créé ou détruit, 0 quantité déformée, 0 négation perdue. Elle corrige des défauts purement techniques (trait d'union conditionnel qui coupe `Crosethe`, espaces doubles, `…`).
2. **V2 détruit de l'information de genre.** Le nombre de mots **augmente** sur 821 lignes de `mismatched` : la suppression de la ponctuation **coupe des unités qui ne sont pas des mots**.
   - `8:53` → `8 53` (genre **nineeleven**, 1 974 lignes concernées par ce type de texte) ;
   - `U.S.` → `u s` (genre **oup**) ;
   - `50-75%` → conservé de justesse, `9/11` → `9 11`.
   C'est exactement le type de dégradation qui touche **les genres hors distribution** : on dégrade surtout ce qu'on ne connaît pas.
3. **V2 déforme les quantités sur 1 242 / 1 362 lignes** : `one of three gates` → `1 of 3 gates`, `a hundred miles` → `a 100 miles`. Pour un modèle préentraîné, `100` et `a hundred` ne sont pas les mêmes tokens, et l'extension « transformations contrôlées de quantités » a justement besoin de **garder** la forme originale pour mesurer l'effet du changement. V2 rend cette mesure impossible.
4. **V2 réduit le vocabulaire de 30 %** : elle fusionne des formes que le modèle préentraîné distingue (`France` / `france` ne sont pas le même token ; la casse porte du sens dans les acronymes `EIA`, `AEO2001`, `U.S.`).
5. **Les dysfluences supprimées** (`uh`, `um`, `you know`) ne sont pas du bruit neutre : elles signalent le genre oral. Les retirer aide un classifieur lexical mais **supprime l'indice de genre** dont on a besoin pour l'analyse par genre. L'exemple 5 perd « um-hum um-hum … uh … you know » : le texte devient grammaticalement plus propre mais sémantiquement plus ambigu (on ne sait plus que c'est une transcription).

**Décision : V1 est retenue comme prétraitement de référence.** V2 est conservée comme **variante de test** (elle servira de « borne » dans les tests de robustesse : un système qui s'effondre entre V1 et V2 n'est pas robuste).

### Avant/après sur les 5 exemples (extraits)

| Exemple | Brut | V1 | V2 |
|---|---|---|---|
| 1 (travel) | `… part of France, not colonies as they were for some three centuries.` | identique | `… part of france not colonies as they were for some 3 centuries` |
| 3 (travel) | `… one of three gates …` | identique | `… 1 of 3 gates …` |
| 4 (government) | `… used by EIA in the development of the AEO2001 …` | identique | `… used by eia in the development of the aeo2001 …` |
| 5 (telephone) | `um-hum um-hum yeah well uh i can see you know it's …` | espaces normalisés | `um-hum yeah well i can see it's …` (dysfluences retirées, `um`, `you know` disparus) |

Les exemples 1, 2, 3, 4 sont **inchangés par V1** — c'est voulu : V1 ne doit rien changer quand il n'y a rien à corriger.

---

## 6. Travail de binôme : comparaison des deux variantes sur les mêmes exemples

**Objectif.** Mesurer, avec le même instrument et les mêmes exemples, ce que le prétraitement change réellement — sans entraîner de modèle.

**Instrument.** Une **sonde sans entraînement** (règles + recouvrement lexical), volontairement simple :
- si l'hypothèse contient une négation absente de la prémisse → `contradiction` ;
- sinon si Jaccard des mots de contenu ≥ **0,5** → `entailment` ;
- sinon → `neutral` ;
- « confiance » = distance au seuil.
Le seuil 0,5 est **fixé a priori**, jamais ajusté sur les données. Ce n'est **pas** un modèle : c'est un instrument de diagnostic qui mesure (a) l'écart de domaine et (b) la sensibilité au prétraitement.

### 6.1 Résultats globaux (`03_compare_variants.py`)

| Variante | Split | Exactitude | Macro-F1 | F1 (ent / neu / con) |
|---|---|---|---|---|
| V1 | matched | 0.435 | **0.401** | 0.273 / 0.505 / 0.424 |
| V1 | mismatched | 0.459 | **0.435** | 0.313 / 0.512 / 0.480 |
| V2 | matched | 0.442 | **0.411** | 0.280 / 0.509 / 0.444 |
| V2 | mismatched | 0.466 | **0.444** | 0.314 / 0.515 / 0.504 |

**Écart matched → mismatched** : +0.034 (V1) et +0.033 (V2). Contre-intuitif : la sonde fait **mieux** hors genre. Explication : les genres mismatched (`letters`, `oup`) ont des prémisses plus longues et plus redondantes, donc un recouvrement lexical plus élevé. Cela confirme que **le recouvrement lexical est un raccourci de genre**, pas un indicateur de relation logique.

### 6.2 Macro-F1 par genre (V1)

| Matched | macro-F1 | Mismatched | macro-F1 |
|---|---|---|---|
| government | 0.456 | letters | 0.487 |
| slate | 0.391 | facetoface | 0.447 |
| travel | 0.388 | nineeleven | 0.438 |
| fiction | 0.388 | oup | 0.419 |
| telephone | 0.379 | **verbatim** | **0.369** |

`verbatim` (transcriptions écrites de discours) est le genre le plus difficile pour une approche lexicale ; `government` et `letters` (textes formels) les plus faciles. **L'écart entre genres (0.487 vs 0.369) est plus grand que l'écart matched/mismatched (0.034)** → l'analyse par genre est indispensable, et c'est bien ce que demande la fiche.

### 6.3 Effet du prétraitement sur les 5 mêmes exemples

| Exemple | Vérité | V1 (prédiction, confiance) | V2 (prédiction, confiance) |
|---|---|---|---|
| 1 typique entailment | entailment | neutral (0.79) ✗ | neutral (0.79) ✗ |
| 2 typique neutral | neutral | neutral (1.00) ✓ | neutral (1.00) ✓ |
| 3 typique contradiction | contradiction | neutral (1.00) ✗ | neutral (1.00) ✗ |
| 4 **piège lexical** | contradiction | **entailment (1.00) ✗** | **entailment (1.00) ✗** |
| 5 oral + coréférence | neutral | neutral (1.00) ✓ | neutral (1.00) ✓ |

2/5 corrects, et surtout : **l'erreur la plus grave (exemple 4) est commise avec la confiance maximale (1.00)**. V2 n'aide pas sur ces 5 exemples — les deux variantes produisent les mêmes étiquettes.

### 6.4 Risque-couverture (V1)

| Couverture | 100 % | 80 % | 60 % | 50 % |
|---|---|---|---|---|
| Risque matched | 0.565 | 0.548 | 0.538 | 0.537 |
| Risque mismatched | 0.541 | 0.525 | 0.498 | 0.501 |

**Le risque ne baisse presque pas quand on rejette.** La « confiance » de la sonde n'est donc **pas informative** : rejeter sur cette base ne sert à rien. Enseignement direct pour la suite : un réglage de rejet crédible exige un **score calibré** (probabilités d'un vrai modèle + calibration), pas une marge heuristique.

### 6.5 Bilan du binôme

| Question | Réponse |
|---|---|
| Le prétraitement change-t-il les prédictions sur les mêmes exemples ? | Non sur ces 5 cas ; oui statistiquement (+0,010 macro-F1 pour V2). |
| V2 est-elle meilleure ? | **Non.** Elle gagne ~1 point sur une sonde lexicale mais déforme 1 242/1 362 lignes de quantités, casse 821 lignes de `mismatched` et supprime l'indice de genre oral. Gain local, perte structurelle. |
| Lequel retenir ? | **V1**, et garder V2 comme variante de test de robustesse. |
| Ce qui est confirmé | Le recouvrement lexical ne mesure pas la relation logique ; la confiance heuristique est inutilisable pour rejeter. |

---

## 7. Contribution personnelle (début) — cas où le style varie sans changer la relation

Fichier `exemples_style.json` : 4 paires écrites à la main (elles ne viennent **pas** de MultiNLI) servant de graine au futur test d'invariance de style.

| ID | Relation | Ce qui change | Ce qui ne change pas |
|---|---|---|---|
| STYLE-01 | entailment | registre administratif → familier, + version française | l'obligation et l'échéance |
| STYLE-02 | contradiction | oral dysfluent → écrit standard | la négation et « whole » portent la contradiction |
| STYLE-03 | neutral | réécriture journalistique → française | l'information ajoutée absente de la prémisse |
| STYLE-04 | entailment | guide touristique → question rhétorique orale | la relation (et le recouvrement lexical reste très faible) |

Ce jeu est volontairement petit : il sert à vérifier qu'un système **ne change pas d'étiquette** quand seul le style change. Il devra être étendu (objectif : ~50 paires, avec au moins 2 annotateurs) avant l'évaluation finale.

---

## 8. Prochain obstacle

**Le blocage principal : l'absence d'un score de confiance fiable.** Sans lui, ni la courbe risque-couverture, ni le réglage de rejet ne sont faisables — et la sonde d'aujourd'hui montre qu'une confiance heuristique est pire que rien (elle se trompe avec 1.00 de confiance sur le piège lexical). Concrètement, la prochaine séance doit trancher :

1. **Choix des deux approches d'inférence à comparer** (objectif individuel final) : un modèle NLI préentraîné en zéro-shot (à sélectionner selon la licence et la compatibilité avec les versions de bibliothèques disponibles) vs une approche de référence sans modèle. À décider en vérifiant la **compatibilité de version** (`transformers`/`torch` ne sont pas installés sur cette machine : c'est le premier obstacle technique réel).
2. **Calibration** : comment obtenir un score fiable (température, échantillonnage, accord entre plusieurs modèles) et comment fixer le seuil de rejet **sur un split de développement** et non sur le test.
3. **Traitement des 125 doublons de `train`** et la vérification d'absence de fuite train/validation, avant tout entraînement ultérieur.
4. **Correction ou non des 84 lignes mojibake** (`Gruy?¨re`, `R??publique`) : décision à prendre avec l'équipe éditoriale, pas unilatéralement.
5. **Annotation d'un petit jeu de test « style » et « quantités »** hors MultiNLI, pour mesurer l'invariance réelle.

**Point de vigilance à ne pas oublier** : la licence cc-by-3.0 impose de conserver l'attribution, et les conditions originales doivent être revérifiées sur la page source avant l'évaluation finale.
