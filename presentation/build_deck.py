# -*- coding: utf-8 -*-
"""Construit la présentation B01 · Groupe 2 (8 diapositives, thème blanc).

Génère :
  - presentation/index.html (diaporama interactif autonome, 8 diapositives)
  - presentation/B01_Groupe2_Inference_Hors_Genre.pdf (via Playwright)
  - presentation/assets/slides/slide-01.png … slide-08.png (contrôle visuel)
  - presentation/assets/charts/*.png (graphiques 2x pour le PPTX)

Usage : python -X utf8 presentation/build_deck.py
"""
from __future__ import annotations

import json
from pathlib import Path

from charts import svg_genres, svg_global, svg_rejet
from content import DEMO_SCRIPT, QA, SLIDES
from metrics_text import M, signed3

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "presentation"
ASSETS = OUT / "assets"
CHARTS = ASSETS / "charts"
SLIDES_DIR = ASSETS / "slides"
PDF_NAME = "B01_Groupe2_Inference_Hors_Genre.pdf"
HTML_NAME = "index.html"

TOTAL = len(SLIDES)
TOTAL_SECONDS = sum(s["seconds"] for s in SLIDES)
COVER_TIME = f"{TOTAL_SECONDS // 60} min {TOTAL_SECONDS % 60:02d}"

ACCENT_OPEN = "«\u00a0"
ACCENT_CLOSE = "\u00a0»"


def header(kicker: str, num: int, title: str, sub: str) -> str:
    return (
        f'<div class="abs kicker hdr-kicker">{kicker}</div>\n'
        f'<div class="abs top-meta hdr-meta">{num:02d} / {TOTAL:02d}&nbsp;&nbsp;·&nbsp;&nbsp;Inférence hors genre</div>\n'
        f'<h2 class="abs headline">{title}</h2>\n'
        f'<p class="abs subtext">{sub}</p>\n'
        '<div class="abs header-rule"></div>\n'
    )


def footer(num: int, label: str) -> str:
    return (
        '<div class="abs footer-rule"></div>\n'
        f'<div class="abs footer"><span>B01&nbsp;·&nbsp;Groupe&nbsp;2&nbsp;·&nbsp;Inférence hors genre</span>'
        f'<span>{num:02d}&nbsp;/&nbsp;{TOTAL:02d}&nbsp;&nbsp;·&nbsp;&nbsp;{label}</span></div>\n'
    )


def slide_1() -> str:
    return f"""
<section class="slide" id="slide-1" data-title="Inférence hors genre" aria-label="Diapositive 1 : Inférence hors genre">
  <div class="abs cover-top-rule"></div>
  <div class="abs" style="left:64px;top:82px;width:760px">
    <div class="cover-kicker">PROJET TALN&nbsp;&nbsp;·&nbsp;&nbsp;B01 · GROUPE 2</div>
    <h1 class="cover-title display">Inférence<br>hors genre<span class="accent-dot">.</span></h1>
    <p class="cover-sub">Une conclusion tient-elle encore quand le texte change&nbsp;?</p>
    <p class="cover-sub2">Comparaison de deux architectures sur MultiNLI : de la prédiction probabiliste à la décision de relecture éditoriale.</p>
  </div>

  <div class="abs" style="left:64px;top:512px;display:flex;gap:9px">
    <span class="chip chip-blue">Implication&nbsp;&nbsp;⇒</span>
    <span class="chip chip-grey">Neutre&nbsp;&nbsp;∼</span>
    <span class="chip chip-terra">Contradiction&nbsp;&nbsp;⊥</span>
  </div>

  <div class="abs cover-meta" style="left:64px;top:610px;line-height:1.7">
    {TOTAL} diapositives&nbsp;&nbsp;·&nbsp;&nbsp;≈ {COVER_TIME}&nbsp;&nbsp;·&nbsp;&nbsp;Décembre 2026<br>
    Méthode de présentation&nbsp;: 4R · Résultat · Répartition · Réglage · Relecture
  </div>
  <div class="abs" style="left:64px;top:688px;width:1152px;height:1px;background:var(--rule)"></div>

  <div class="abs cover-panel">
    <div class="cover-panel-k">REPÈRES DU PROJET</div>
    <div class="cover-stat">
      <div class="cover-num">19 647</div>
      <div class="cover-lab">paires de validation évaluées · 9 815 matched, 9 832 mismatched</div>
    </div>
    <div class="cover-stat">
      <div class="cover-num terra">{M['GAP_MISMATCHED']}</div>
      <div class="cover-lab">de macro-F1 hors genre pour B, IC 95&nbsp;% {M['GAP_MISMATCHED_CI']}</div>
    </div>
    <div class="cover-stat">
      <div class="cover-num">{M['REJ_RISK_B']}</div>
      <div class="cover-lab">d'erreurs résiduelles parmi les {M['REJ_COV_B']} de paires conservées par B</div>
    </div>
    <div class="cover-legend">
      <span class="dot" style="background:#1F46B8"></span>A&nbsp;: TF-IDF + logistique &nbsp;&nbsp;
      <span class="dot" style="background:#B33B1F"></span>B&nbsp;: alignement neuronal<br>
      Seuil de rejet gelé sur la calibration, jamais réajusté sur les validations.
    </div>
  </div>
</section>
"""


def slide_2() -> str:
    return f"""
<section class="slide" id="slide-2" data-title="Le problème" aria-label="Diapositive 2 : Le problème">
  {header("LE PROBLÈME", 2, "Plausible ne veut pas dire justifié.", "En contexte éditorial, une conclusion peut être compatible avec l'extrait sans être garantie par lui.")}

  <div class="abs card rel-card" style="left:64px">
    <div class="rel-idx">01&nbsp;&nbsp;·&nbsp;&nbsp;IMPLICATION</div>
    <div class="rel-symbol" style="color:var(--blue);margin-top:8px">⇒</div>
    <div class="rel-name">La preuve est là.</div>
    <div class="rel-def">Si la prémisse est vraie, l'hypothèse l'est aussi.</div>
    <div class="rel-sub">{ACCENT_OPEN}Le rapport a été publié.{ACCENT_CLOSE} ⇒ {ACCENT_OPEN}Le rapport existe.{ACCENT_CLOSE}</div>
    <div class="rel-bottom" style="color:var(--blue)">Relation soutenue par l'extrait</div>
  </div>
  <div class="abs card rel-card" style="left:294px">
    <div class="rel-idx">02&nbsp;&nbsp;·&nbsp;&nbsp;NEUTRE</div>
    <div class="rel-symbol" style="color:var(--muted);margin-top:8px">∼</div>
    <div class="rel-name">Preuve absente.</div>
    <div class="rel-def">Compatible avec l'extrait, mais non démontrée par lui.</div>
    <div class="rel-sub">{ACCENT_OPEN}Le rapport a été publié.{ACCENT_CLOSE} ∼ {ACCENT_OPEN}Un économiste l'a rédigé.{ACCENT_CLOSE}</div>
    <div class="rel-bottom">Compatible ≠ garanti</div>
  </div>
  <div class="abs card rel-card" style="left:524px">
    <div class="rel-idx">03&nbsp;&nbsp;·&nbsp;&nbsp;CONTRADICTION</div>
    <div class="rel-symbol" style="color:var(--terra);margin-top:8px">⊥</div>
    <div class="rel-name">Conflit logique.</div>
    <div class="rel-def">Les deux phrases ne peuvent pas être vraies ensemble.</div>
    <div class="rel-sub">{ACCENT_OPEN}Les dépenses ont augmenté.{ACCENT_CLOSE} ⊥ {ACCENT_OPEN}Les dépenses ont baissé.{ACCENT_CLOSE}</div>
    <div class="rel-bottom" style="color:var(--terra)">À repérer en priorité</div>
  </div>

  <div class="abs card output-strip">
    <div class="kicker">CE QUE L'OUTIL DOIT RENDRE</div>
    <div style="display:flex;gap:13px;margin-top:12px">
      <div class="out-col">
        <div class="out-num">01&nbsp;&nbsp;PROBABILITÉS</div>
        <div class="out-title">Trois scores explicites</div>
        <div class="out-desc">P(Implication), P(Neutre), P(Contradiction)&nbsp;: la confiance ne se cache pas derrière une étiquette.</div>
      </div>
      <div class="out-col">
        <div class="out-num">02&nbsp;&nbsp;RELECTURE</div>
        <div class="out-title">Un signal de relecture</div>
        <div class="out-desc">Accepter la relation ou renvoyer la paire à un humain quand le score passe sous le seuil.</div>
      </div>
      <div class="out-col">
        <div class="out-num">03&nbsp;&nbsp;TRAÇABILITÉ</div>
        <div class="out-title">Une décision contrôlable</div>
        <div class="out-desc">Scores calibrés, seuil gelé, diagnostics&nbsp;: chaque décision peut être auditée et rejouée.</div>
      </div>
    </div>
  </div>

  <div class="abs panel-soft challenge-panel">
    <div class="kicker kicker-terra">POURQUOI C'EST DIFFICILE</div>
    <div class="challenge-title display">Le genre change,<br>la relation non.</div>
    <div class="challenge-text">Un même schéma logique s'exprime dans une fiction, un rapport administratif ou une lettre. Le modèle doit transférer la relation, pas le décor.</div>
    <div style="margin-top:13px">
      <div class="challenge-row">
        <div class="challenge-val">5 → 5</div>
        <div class="challenge-desc">genres vus à l'entraînement / genres jamais vus en validation</div>
      </div>
      <div class="challenge-row">
        <div class="challenge-val">3</div>
        <div class="challenge-desc">classes équilibrées dans chaque genre&nbsp;: le hasard plafonne à 33&nbsp;%</div>
      </div>
      <div class="challenge-row">
        <div class="challenge-val">0</div>
        <div class="challenge-desc">exposition au test officiel&nbsp;: il reste hors du périmètre évalué</div>
      </div>
    </div>
    <div class="challenge-quote">Un score moyen peut cacher un genre où le modèle ne progresse pas, ou régresse.</div>
  </div>
  {footer(2, "Le problème")}
</section>
"""


def slide_3() -> str:
    return f"""
<section class="slide" id="slide-3" data-title="Protocole & architectures" aria-label="Diapositive 3 : Protocole et architectures">
  {header("PROTOCOLE & ARCHITECTURES", 3, "Un protocole verrouillé, deux architectures.", "9 815 paires matched (5 genres vus), 9 832 mismatched (5 genres inédits)&nbsp;: mêmes classes, même nettoyage V1.")}

  <div class="abs card arch-card" style="left:64px">
    <div class="arch-title-row">
      <span class="badge blue">A</span>
      <div class="arch-title display">TF-IDF + logistique</div>
      <div class="arch-pills" style="margin-left:auto">
        <span class="arch-pill blue">{M['TRAIN_A_S']} s CPU</span>
        <span class="arch-pill blue">{M['ITERS_A']} itérations</span>
      </div>
    </div>
    <div class="flow-row">
      <div class="flow-step blue">
        <div class="flow-head">Prémisse + hypothèse</div>
        <div class="flow-sub">Deux textes en anglais</div>
      </div>
      <div class="flow-step blue">
        <div class="flow-head">TF-IDF 1–2 mots</div>
        <div class="flow-sub">65 000 traits · canaux P / H / min</div>
      </div>
      <div class="flow-step blue">
        <div class="flow-head">+ 6 variables</div>
        <div class="flow-sub">cosinus, longueurs, négations, recouvrement numérique</div>
      </div>
      <div class="flow-step blue">
        <div class="flow-head">Régression L2</div>
        <div class="flow-sub">3 scores de classe</div>
      </div>
    </div>
    <div class="arch-foot">C = 4 · référence rapide et inspectable, sans plongement neuronal</div>
  </div>

  <div class="abs card arch-card" style="left:654px">
    <div class="arch-title-row">
      <span class="badge terra">B</span>
      <div class="arch-title display">Réseau d'alignement</div>
      <div class="arch-pills" style="margin-left:auto">
        <span class="arch-pill terra">{M['TRAIN_B_S']} s CPU</span>
        <span class="arch-pill terra">5 époques</span>
      </div>
    </div>
    <div class="flow-row">
      <div class="flow-step terra">
        <div class="flow-head">Jetons → 48 d</div>
        <div class="flow-sub">Troncature 68 / 32 jetons</div>
      </div>
      <div class="flow-step terra">
        <div class="flow-head">Convolution locale</div>
        <div class="flow-sub">Fenêtre de largeur 3</div>
      </div>
      <div class="flow-step terra">
        <div class="flow-head">Alignement P ↔ H</div>
        <div class="flow-sub">Chaque mot pondère l'autre phrase</div>
      </div>
      <div class="flow-step terra">
        <div class="flow-head">Pooling</div>
        <div class="flow-sub">comparaison source / aligné / diff / produit, moyenne et max → 3 scores</div>
      </div>
    </div>
    <div class="arch-foot">1 486 723 paramètres (≈ 1,49 M) · interaction explicite entre les phrases</div>
  </div>

  <div class="abs panel-soft protocol">
    <div class="protocol-head">
      <div class="kicker kicker-terra">PROTOCOLE VERROUILLÉ</div>
      <div class="protocol-meta">FIT 124 952&nbsp;&nbsp;·&nbsp;&nbsp;DEV 19 470&nbsp;&nbsp;·&nbsp;&nbsp;CALIBRATION 19 905&nbsp;&nbsp;·&nbsp;&nbsp;TEST OFFICIEL NON UTILISÉ</div>
    </div>
    <div class="protocol-grid">
      <div class="proto-step">
        <div class="proto-num">01&nbsp;&nbsp;GROUPES</div>
        <div class="proto-title">Une prémisse, un seul rôle</div>
        <div class="proto-body">Hachage déterministe des prémisses&nbsp;: <b>32 %</b> pour le fit, <b>5 %</b> pour le développement, <b>5 %</b> pour la calibration. Le reste du train source (392 702 paires) est laissé en réserve pour le budget CPU.</div>
      </div>
      <div class="proto-step">
        <div class="proto-num">02&nbsp;&nbsp;NETTOYAGE</div>
        <div class="proto-title">V1 minimal, V2 écarté</div>
        <div class="proto-body">V1 compacte les espaces et harmonise la typographie. V2 est agressif&nbsp;: il découpe <b>«&nbsp;8:53&nbsp;»</b> en <b>«&nbsp;8 53&nbsp;»</b> et efface des marqueurs oraux. Les deux modèles partagent donc V1.</div>
      </div>
      <div class="proto-step">
        <div class="proto-num">03&nbsp;&nbsp;GEL</div>
        <div class="proto-title">Calibrer, puis figer</div>
        <div class="proto-body">Température et seuil visant <b>80 % de couverture</b> sont appris sur la calibration, puis gelés avant d'ouvrir matched et mismatched. Aucun réglage ne sera refait sur les validations.</div>
      </div>
      <div class="proto-step">
        <div class="proto-num">04&nbsp;&nbsp;ÉVALUATION</div>
        <div class="proto-title">Validation en aveugle</div>
        <div class="proto-body">Le <b>test officiel MultiNLI</b> n'est jamais touché. Les intervalles à 95 % sont appariés par prémisse, avec <b>1 000 bootstraps groupés</b> et les mêmes tirages pour A et B.</div>
      </div>
    </div>
  </div>

  <div class="abs guardrail"><b>À retenir&nbsp;:</b> matched et mismatched diffèrent aussi par le contenu des paires&nbsp;; l'écart mesure un transfert, pas un effet causal isolé du style.</div>
  {footer(3, "Protocole & architectures")}
</section>
"""


def slide_4() -> str:
    return f"""
<section class="slide" id="slide-4" data-title="Résultat principal" aria-label="Diapositive 4 : Résultat principal">
  {header("RÉSULTAT PRINCIPAL", 4, "Un gain réel, pas une révolution.", "Même protocole, mêmes paires&nbsp;: B améliore la macro-F1 sur les deux validations, avec des intervalles appariés qui excluent zéro.")}

  <div class="abs" style="left:64px;top:172px">{svg_global()}</div>
  <div class="abs caption" style="left:64px;top:604px;width:680px">Lecture&nbsp;: échelle resserrée entre 0,57 et 0,635 pour rendre le gain visible.</div>

  <div class="abs card result-card" style="top:180px">
    <div class="result-head">
      <div class="kicker-sm">VALIDATION MATCHED&nbsp;·&nbsp;9 815 PAIRES</div>
      <div class="delta-pill">Δ {M['GAP_MATCHED']}</div>
    </div>
    <div class="result-values">
      <div class="result-model"><span class="badge blue">A</span><span class="result-val blue">{M['A_MATCHED']}</span></div>
      <span class="result-arrow">→</span>
      <div class="result-model"><span class="badge terra">B</span><span class="result-val terra">{M['B_MATCHED']}</span></div>
    </div>
    <div class="result-ci">IC 95&nbsp;% apparié&nbsp;: <b>{M['GAP_MATCHED_CI']}</b>, exclut zéro.</div>
  </div>

  <div class="abs card result-card" style="top:338px">
    <div class="result-head">
      <div class="kicker-sm">VALIDATION MISMATCHED&nbsp;·&nbsp;9 832 PAIRES</div>
      <div class="delta-pill">Δ {M['GAP_MISMATCHED']}</div>
    </div>
    <div class="result-values">
      <div class="result-model"><span class="badge blue">A</span><span class="result-val blue">{M['A_MISMATCHED']}</span></div>
      <span class="result-arrow">→</span>
      <div class="result-model"><span class="badge terra">B</span><span class="result-val terra">{M['B_MISMATCHED']}</span></div>
    </div>
    <div class="result-ci">IC 95&nbsp;% apparié&nbsp;: <b>{M['GAP_MISMATCHED_CI']}</b>, exclut zéro.</div>
  </div>

  <div class="abs panel-soft paired-panel">
    <div class="kicker">OÙ SE JOUE LE GAIN&nbsp;·&nbsp;MISMATCHED</div>
    <div class="paired-grid">
      <div><div class="paired-val">{M['PAIRED_BOTH']}</div><div class="paired-lab">les deux justes</div></div>
      <div><div class="paired-val">{M['PAIRED_A_ONLY']}</div><div class="paired-lab">A seul juste</div></div>
      <div><div class="paired-val terra">{M['PAIRED_B_ONLY']}</div><div class="paired-lab">B seul juste</div></div>
    </div>
    <div class="paired-foot"><b>{M['PAIRED_NET']} paires</b> au solde net sur 9 832, mais <b>{M['PAIRED_NEITHER']}</b> paires fausses pour les deux modèles.</div>
  </div>
  {footer(4, "Résultat principal")}
</section>
"""


def slide_5() -> str:
    rows_sig = [(g["label"], signed3(g["delta"]))
                for g in sorted(M["GENRE_EXCL"], key=lambda g: g["delta"], reverse=True)]
    rows_unsig = [(g["label"], signed3(g["delta"])) for g in M["GENRE_TRAVERSE"]]

    def rows(items: list[tuple[str, str]], sig: bool) -> str:
        cls = "genre-row sig" if sig else "genre-row unsig"
        return "\n".join(
            f'<div class="{cls}"><span>{name}</span><span class="v">{val}</span></div>'
            for name, val in items
        )

    subtitle = (f"{M['GENRE_EXCL_WORD'].capitalize()} genres sur dix excluent zéro après "
                f"correction de Bonferroni&nbsp;; {M['GENRE_REST_WORD']} autres restent "
                f"compatibles avec l'absence de gain.")
    return f"""
<section class="slide" id="slide-5" data-title="Transfert par genre" aria-label="Diapositive 5 : Transfert par genre">
  {header("TRANSFERT PAR GENRE", 5, "B gagne, mais pas partout.", subtitle)}

  <div class="abs" style="left:64px;top:176px">{svg_genres()}</div>

  <div class="abs card genre-card" style="left:846px;top:180px;height:344px">
    <div class="genre-big">
      <div class="genre-big-num">{M['GENRE_MAX_DELTA']}</div>
      <div class="genre-big-text">Face à face&nbsp;: le gain le plus net, porté par B hors genre.</div>
    </div>
    <div class="genre-sep"></div>
    <div class="genre-group-title">IC 99,5&nbsp;% corrigé qui exclut zéro</div>
    {rows(rows_sig, True)}
    <div class="genre-sep"></div>
    <div class="genre-group-title">IC 99,5&nbsp;% corrigé qui traverse zéro</div>
    {rows(rows_unsig, False)}
  </div>

  <div class="abs panel-soft control-panel">
    <div class="kicker">CONTRÔLE HORS PRÉMISSES VUES</div>
    <div class="control-title display">Le gain ne vient pas d'un recouvrement.</div>
    <div class="control-body">Après retrait des prémisses déjà vues au fit (100 matched, 6 mismatched), B reste à <b>{M['UNSEEN_B_MATCHED']}</b> et <b>{M['UNSEEN_B_MISMATCHED']}</b>.</div>
  </div>
  {footer(5, "Transfert par genre")}
</section>
"""


def slide_6() -> str:
    return f"""
<section class="slide" id="slide-6" data-title="Fiabilité & rejet" aria-label="Diapositive 6 : Fiabilité et rejet">
  {header("FIABILITÉ & REJET", 6, "80 % de couverture, 33 % d'erreurs résiduelles.", "Le seuil gelé de B pour viser 80 % de couverture en calibration laisse encore un tiers d'erreurs parmi les paires conservées hors genre.")}

  <div class="abs" style="left:64px;top:172px">{svg_rejet()}</div>
  <div class="abs caption" style="left:64px;top:604px;width:680px">Lecture&nbsp;: à couverture égale, plus la courbe est basse, mieux le modèle classe ses erreurs. Les points marquent les seuils gelés appris sur la calibration.</div>

  <div class="abs panel-soft seuil-panel">
    <div class="kicker kicker-terra">SEUIL GELÉ&nbsp;·&nbsp;MODÈLE B&nbsp;·&nbsp;MISMATCHED</div>
    <div class="seuil-cols">
      <div class="seuil-col">
        <div class="seuil-num">{M['REJ_COV_B']}</div>
        <div class="seuil-lab">des paires sont conservées<br><span style="font-size:12px">{M['REJ_ACCEPTED_B']} paires gardées sur 9 832</span></div>
      </div>
      <div class="seuil-col">
        <div class="seuil-num terra">{M['REJ_RISK_B']}</div>
        <div class="seuil-lab">des paires gardées restent fausses<br><span style="font-size:12px">1 décision sur 3 à relire</span></div>
      </div>
    </div>
    <div class="seuil-foot">Modèle A au même seuil&nbsp;: <b>{M['REJ_COV_A']}</b> de couverture, <b style="color:var(--terra)">{M['REJ_RISK_A']}</b> de risque.</div>
  </div>

  <div class="abs card calib-card">
    <div class="kicker-sm">CALIBRATION&nbsp;·&nbsp;ECE MATCHED / MISMATCHED</div>
    <div class="calib-row"><span class="lab">A&nbsp;· TF-IDF + logistique</span><span class="calib-val"><span class="a">{M['ECE_A']}</span></span></div>
    <div class="calib-row"><span class="lab">B&nbsp;· alignement neuronal</span><span class="calib-val"><span class="b">{M['ECE_B']}</span></span></div>
    <div class="calib-note">Valeurs matched / mismatched · AURC mismatched&nbsp;: A {M['AURC_A_MISMATCHED']}, B {M['AURC_B_MISMATCHED']}.</div>
  </div>

  <div class="abs editor-callout">
    <div class="editor-title display">Le seuil optimal dépend du coût.</div>
    <div class="editor-text">Modèle B, mismatched&nbsp;: coûts égaux, le seuil {M['COST_THR_R1']} garde {M['COST_COV_R1']} des paires&nbsp;; si une contradiction manquée coûte 10 fois plus cher, le seuil {M['COST_THR_R10']} ne garde que {M['COST_COV_R10']}.</div>
    <div class="editor-foot">Limite&nbsp;: MultiNLI ne fixe pas le coût éditorial réel.</div>
  </div>
  {footer(6, "Fiabilité & rejet")}
</section>
"""


def slide_7() -> str:
    def dots(model: str, correct: int) -> str:
        return "".join(
            f'<span class="dotmark {"blue" if model == "A" else "terra" if i < correct else ""}"></span>'
            for i in range(8)
        )

    return f"""
<section class="slide" id="slide-7" data-title="Limites & robustesse" aria-label="Diapositive 7 : Quand la confiance se trompe">
  {header("LIMITES & ROBUSTESSE", 7, "Quand la confiance se trompe.", "Le cas 142643c est en matched&nbsp;: les deux modèles prédisent une implication avec assurance, alors que l'annotation est une contradiction.")}

  <div class="abs case-panel">
    <div class="case-head">
      <div class="kicker">CAS RÉEL&nbsp;·&nbsp;142643C&nbsp;·&nbsp;MATCHED</div>
      <span class="tag-contra">VÉRITÉ&nbsp;: CONTRADICTION</span>
    </div>
    <div class="case-title display">Même acteur, même objet, verbe opposé.</div>

    <div class="case-block">
      <div class="case-lab">PRÉMISSE&nbsp;· TRADUCTION</div>
      <div class="case-text">Les hypothèses technologiques standard du scénario A ont été utilisées par l'EIA pour <span class="hl-blue">développer</span> les projections de référence AEO2001.</div>
    </div>
    <div class="case-block">
      <div class="case-lab">HYPOTHÈSE&nbsp;· TRADUCTION</div>
      <div class="case-text">L'EIA a utilisé ces hypothèses standard pour <span class="hl-terra">éliminer</span> les projections de référence AEO2001.</div>
    </div>

    <div class="pred-box">
      <div class="pred-row">
        <span class="pred-name"><span class="badge blue" style="width:20px;height:20px;font-size:12px;border-radius:4px">A</span>&nbsp; prédit <b style="color:var(--blue)">Implication</b></span>
        <span class="pred-val" style="color:var(--blue)">{M['CASE_A_PRED']}</span>
      </div>
      <div class="pred-bar"><span style="width:{M['CASE_A_PRED_W']}%;background:#5B7CE6"></span></div>
      <div class="pred-row" style="margin-top:11px">
        <span class="pred-name"><span class="badge terra" style="width:20px;height:20px;font-size:12px;border-radius:4px">B</span>&nbsp; prédit <b style="color:var(--terra)">Implication</b></span>
        <span class="pred-val" style="color:var(--terra)">{M['CASE_B_PRED']}</span>
      </div>
      <div class="pred-bar"><span style="width:{M['CASE_B_PRED_W']}%;background:#D96A4A"></span></div>
      <div class="pred-note">Vérité&nbsp;: Contradiction · P(Contradiction) = {M['CASE_A_CONTRA']} pour A, {M['CASE_B_CONTRA']} pour B.</div>
    </div>

    <div class="case-insight">Le piège est lexical&nbsp;: les deux verbes portent sur le même acteur et le même objet. <b>Le recouvrement de mots ne mesure pas la relation logique.</b></div>
    <div class="case-evidence">
      <div class="kicker kicker-terra" style="font-size:9.5px;white-space:nowrap">INDICE LOCAL&nbsp;·&nbsp;B</div>
      <div class="case-evidence-text">Retirer <span style="color:var(--terra);font-weight:600">«&nbsp;eliminate&nbsp;»</span> augmente la probabilité de la classe prédite (Implication) de <b>{M['CASE_B_EVIDENCE_MAG']}</b>.</div>
    </div>
  </div>

  <div class="abs robust-intro" style="top:180px">Huit cas artisanaux non représentatifs, complétés par des contrôles systématiques, trois graines et une mesure de latence.</div>

  <div class="abs card robust-card" style="top:232px">
    <div class="kicker-sm">TESTS CONTRÔLÉS&nbsp;·&nbsp;8 CAS ARTISANAUX</div>
    <div class="robust-title display">Aucun modèle ne tient partout.</div>

    <div class="kicker-sm" style="margin-top:14px">REFORMULATION DE STYLE</div>
    <div class="test-row">
      <div class="test-label"><span class="badge blue" style="width:19px;height:19px;font-size:11px;border-radius:4px">A</span> Style</div>
      <div class="test-dots">{dots('A', M['CTRL_STYLE_A_N'])}</div>
      <div class="test-score">{M['CTRL_STYLE_A']} <span class="test-meta">corrects</span></div>
    </div>
    <div class="test-row">
      <div class="test-label"><span class="badge terra" style="width:19px;height:19px;font-size:11px;border-radius:4px">B</span> Style</div>
      <div class="test-dots">{dots('B', M['CTRL_STYLE_B_N'])}</div>
      <div class="test-score">{M['CTRL_STYLE_B']} <span class="test-meta">corrects</span></div>
    </div>
    <div class="test-note">B réussit {M['CTRL_STYLE_B']} formulations ({M['CTRL_STYLE_B_STABLE']} paires stables et justes sur 4)&nbsp;; A {M['CTRL_STYLE_A']} ({M['CTRL_STYLE_A_STABLE']} seule paire stable et juste).</div>

    <div class="genre-sep" style="margin:10px 0 8px"></div>
    <div class="kicker-sm">CHANGEMENT DE QUANTITÉ</div>
    <div class="test-row">
      <div class="test-label"><span class="badge blue" style="width:19px;height:19px;font-size:11px;border-radius:4px">A</span> Quantité</div>
      <div class="test-dots">{dots('A', M['CTRL_QTY_A_N'])}</div>
      <div class="test-score">{M['CTRL_QTY_A']} <span class="test-meta">corrects</span></div>
    </div>
    <div class="test-row">
      <div class="test-label"><span class="badge terra" style="width:19px;height:19px;font-size:11px;border-radius:4px">B</span> Quantité</div>
      <div class="test-dots">{dots('B', M['CTRL_QTY_B_N'])}</div>
      <div class="test-score">{M['CTRL_QTY_B']} <span class="test-meta">corrects</span></div>
    </div>
    <div class="test-note">A réussit {M['CTRL_QTY_A']}, B {M['CTRL_QTY_B']}&nbsp;: B conserve souvent la même classe quand la quantité change.</div>
  </div>

  <div class="abs caveat-card">
    <div class="kicker kicker-terra">CONTRÔLES MESURÉS&nbsp;·&nbsp;AU-DELÀ DES 8 CAS</div>
    <div style="margin-top:4px;font-size:12.1px;line-height:1.3;color:#3B463F">{M['SYS_N']} paires stratifiées, ponctuation retirée&nbsp;: exactitude A <b>{M['SYS_ACC_A']}</b>, B <b>{M['SYS_ACC_B']}</b>, stabilité B <b>{M['SYS_STABLE_B']}</b> (les 4 cas de quantité restent manuels).<br>{M['SEED_COUNT']} graines&nbsp;: écart-type macro-F1 de B <b>{M['SEED_SD_B_MATCHED']}</b> matched, <b>{M['SEED_SD_B_MISMATCHED']}</b> mismatched&nbsp;; A déterministe (0,0000).<br>Latence unitaire (CPU, batch 1)&nbsp;: médiane A <b>{M['LAT_MED_A']}</b>, B <b>{M['LAT_MED_B']}</b>&nbsp;; p95 {M['LAT_P95_A']} / {M['LAT_P95_B']}.</div>
  </div>
  {footer(7, "Limites & robustesse")}
</section>
"""


def slide_8() -> str:
    r4 = [
        ("R", "Résultat", f"Un gain réel hors genre&nbsp;: {M['GAP_MISMATCHED']}, IC {M['GAP_MISMATCHED_CI']}."),
        ("R", "Répartition", f"{M['GENRE_EXCL_WORD'].capitalize()} genres gagnent, {M['GENRE_REST_WORD']} restent incertains&nbsp;; {M['PAIRED_NEITHER']} paires fausses pour A et B."),
        ("R", "Réglage", f"Calibrer et geler sur la calibration avant d'évaluer&nbsp;; {M['REJ_COV_B']} de couverture."),
        ("R", "Relecture", f"{M['REJ_RISK_B']} d'erreurs résiduelles&nbsp;: le seuil alerte, l'humain décide."),
    ]
    r4_html = "\n".join(
        f'<div class="r4-item"><div class="r4-letter">{letter}</div><div>'
        f'<div class="r4-name">{name}</div><div class="r4-desc">{desc}</div></div></div>'
        for letter, name, desc in r4
    )
    return f"""
<section class="slide" id="slide-8" data-title="Démonstration & conclusion" aria-label="Diapositive 8 : Démonstration et conclusion">
  {header("DÉMONSTRATION & CONCLUSION", 8, "Un meilleur lecteur. Pas encore un juge.", "Le réseau d'alignement est un meilleur lecteur&nbsp;; le risque résiduel interdit encore d'en faire un juge automatique.")}

  <div class="abs shot-frame">
    <img src="assets/interface_cas.png" alt="Capture d'écran de l'interface : onglet Cas annotés, cas 142643c, probabilités comparées de A et B." loading="eager">
  </div>
  <div class="abs shot-caption">Capture réelle&nbsp;· Cas annotés · 142643c, Administration, matched.</div>

  <div class="abs demo-strip">
    <div class="demo-mini">
      <div class="demo-mini-top"><span class="n">01</span><span class="t">Comparer</span></div>
      <div class="b">Basculer matched / mismatched et lire les IC appariés.</div>
    </div>
    <div class="demo-mini">
      <div class="demo-mini-top"><span class="n">02</span><span class="t">Relire</span></div>
      <div class="b">Ouvrir 142643c, cliquer un mot, voir varier le score.</div>
    </div>
    <div class="demo-mini">
      <div class="demo-mini-top"><span class="n">03</span><span class="t">Régler</span></div>
      <div class="b">Déplacer le seuil, lire couverture et risque.</div>
    </div>
  </div>

  <div class="abs close-stats">
    <div class="close-stat">
      <div class="close-num">{M['GAP_MISMATCHED']}</div>
      <div class="close-lab">de macro-F1 hors genre pour B, IC 95&nbsp;% {M['GAP_MISMATCHED_CI']}</div>
      <div class="close-sub">Seuil de gain réel</div>
    </div>
    <div class="close-stat">
      <div class="close-num terra">{M['REJ_RISK_B']}</div>
      <div class="close-lab">d'erreurs parmi les {M['REJ_COV_B']} de paires conservées par B</div>
      <div class="close-sub">{M['REJ_ACCEPTED_B']} paires gardées sur 9 832</div>
    </div>
    <div class="close-stat">
      <div class="close-num">{M['GENRE_EXCL_COUNT']}/10</div>
      <div class="close-lab">genres où l'intervalle de l'écart B − A exclut zéro</div>
      <div class="close-sub">IC 99,5&nbsp;% corrigé · {len(M['GENRE_TRAVERSE'])} incertains</div>
    </div>
  </div>

  <div class="abs r4-card">
    <div class="r4-head"><span class="k">MÉTHODE&nbsp;·&nbsp;4R</span><span class="t">Ce que la présentation a démontré</span></div>
    <div class="r4-grid">
      {r4_html}
    </div>
  </div>

  <div class="abs next-block">
    <div class="kicker kicker-terra">PROCHAINES ÉTAPES</div>
    <div class="next-lines">
      <b>Valider sur de vrais dossiers éditoriaux</b>, avec un coût d'erreur fixé par les utilisateurs.<br>
      <b>Étendre les contrôles systématiques</b> aux quatre cas de quantité et à d'autres genres.<br>
      <b>Réserver le test officiel MultiNLI</b> à une évaluation finale unique.
    </div>
    <div class="limits-note">Limites&nbsp;: validations officielles seulement, coût éditorial non fixé par MultiNLI, 8 cas artisanaux, aucun test officiel.</div>
  </div>

  <div class="abs thanks-block">
    <div class="thanks-big display">Merci.</div>
    <div class="thanks-sub">Questions &amp; discussion · B01 Groupe 2</div>
  </div>

  {footer(8, "Fin")}
</section>
"""


def build_html() -> str:
    slides_html = "\n".join([slide_1(), slide_2(), slide_3(), slide_4(), slide_5(), slide_6(), slide_7(), slide_8()])
    notes_payload = [
        {
            "num": s["num"],
            "title": s["title"],
            "kicker": s["kicker"],
            "duration": s["duration"],
            "notes": s["notes"],
            "transition": s["transition"],
        }
        for s in SLIDES
    ]
    notes_json = json.dumps(notes_payload, ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>Inférence hors genre · B01 Groupe 2</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="progress" id="progress"></div>
  <div id="viewport">
    <div id="stageWrap">
{slides_html}
    </div>
  </div>

  <div class="ui" role="toolbar" aria-label="Contrôles de présentation">
    <button id="prev" type="button" aria-label="Diapositive précédente">←</button>
    <span class="counter" id="counter">01 / {TOTAL:02d}</span>
    <button id="next" type="button" aria-label="Diapositive suivante">→</button>
    <span class="sep"></span>
    <button id="notesBtn" type="button" aria-label="Afficher les notes orateur">Notes <kbd>N</kbd></button>
    <button id="fullBtn" type="button" aria-label="Plein écran">Plein écran <kbd>F</kbd></button>
  </div>

  <div class="notes-drawer" id="notesDrawer" aria-live="polite">
    <h3 id="noteHead"></h3>
    <p id="noteBody"></p>
    <p class="tr" id="noteTransition"></p>
    <div class="hint">N ou Échap pour fermer&nbsp;·&nbsp;← → pour naviguer&nbsp;·&nbsp;F pour le plein écran</div>
  </div>

<script>
const SLIDE_NOTES = {notes_json};
(function () {{
  const slides = Array.from(document.querySelectorAll('.slide'));
  const total = slides.length;
  const wrap = document.getElementById('stageWrap');
  const counter = document.getElementById('counter');
  const progress = document.getElementById('progress');
  const noteHead = document.getElementById('noteHead');
  const noteBody = document.getElementById('noteBody');
  const noteTransition = document.getElementById('noteTransition');
  let current = 0;

  function fromHash() {{
    const n = parseInt((location.hash || '').replace('#', ''), 10);
    return Number.isFinite(n) ? Math.min(total - 1, Math.max(0, n - 1)) : 0;
  }}

  function renderNotes() {{
    const d = SLIDE_NOTES[current];
    if (!d) return;
    noteHead.textContent = `Diapositive ${{String(d.num).padStart(2, '0')}} · ${{d.title}} · ${{d.duration}}`;
    noteBody.textContent = d.notes;
    noteTransition.textContent = 'Transition : ' + d.transition;
  }}

  function show(index, updateHash = true) {{
    current = Math.min(total - 1, Math.max(0, index));
    slides.forEach((s, i) => {{
      s.classList.toggle('active', i === current);
      s.setAttribute('aria-hidden', i === current ? 'false' : 'true');
    }});
    counter.textContent = String(current + 1).padStart(2, '0') + ' / ' + String(total).padStart(2, '0');
    progress.style.width = ((current + 1) / total * 100) + '%';
    renderNotes();
    if (updateHash) history.replaceState(null, '', '#' + (current + 1));
  }}

  function fit() {{
    if (document.body.classList.contains('capture')) return;
    const s = Math.min((window.innerWidth - 28) / 1280, (window.innerHeight - 82) / 720);
    wrap.style.transform = 'scale(' + Math.max(0.2, s).toFixed(4) + ')';
  }}

  function toggleNotes(force) {{
    const on = typeof force === 'boolean' ? force : !document.body.classList.contains('notes-open');
    document.body.classList.toggle('notes-open', on);
    document.getElementById('notesBtn').setAttribute('aria-pressed', on ? 'true' : 'false');
  }}

  function toggleFullscreen() {{
    if (!document.fullscreenElement) {{
      if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {{}});
    }} else if (document.exitFullscreen) {{
      document.exitFullscreen().catch(() => {{}});
    }}
  }}

  document.getElementById('prev').addEventListener('click', () => show(current - 1));
  document.getElementById('next').addEventListener('click', () => show(current + 1));
  document.getElementById('notesBtn').addEventListener('click', () => toggleNotes());
  document.getElementById('fullBtn').addEventListener('click', toggleFullscreen);

  window.addEventListener('keydown', (e) => {{
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const k = e.key;
    if (k === 'ArrowRight' || k === 'PageDown' || k === ' ' || k === 'Enter') {{
      if (e.target && e.target.closest && e.target.closest('button')) return;
      e.preventDefault(); show(current + 1);
    }} else if (k === 'ArrowLeft' || k === 'PageUp') {{
      e.preventDefault(); show(current - 1);
    }} else if (k === 'Home') {{
      e.preventDefault(); show(0);
    }} else if (k === 'End') {{
      e.preventDefault(); show(total - 1);
    }} else if (k === 'n' || k === 'N') {{
      e.preventDefault(); toggleNotes();
    }} else if (k === 'f' || k === 'F') {{
      e.preventDefault(); toggleFullscreen();
    }} else if (k === 'Escape') {{
      toggleNotes(false);
    }}
  }});
  window.addEventListener('resize', fit);
  window.addEventListener('hashchange', () => show(fromHash(), false));

  if (new URLSearchParams(location.search).has('capture')) {{
    document.body.classList.add('capture');
  }}
  show(fromHash(), false);
  fit();
  document.fonts.ready.then(fit);
}})();
</script>
</body>
</html>
"""
    return html


CHART_SPECS = [
    ("global", svg_global, 680, 420),
    ("genres", svg_genres, 760, 470),
    ("rejet", svg_rejet, 680, 420),
]


def export_with_playwright() -> None:
    from playwright.sync_api import sync_playwright

    # 1) Pages autonomes pour rendre les graphiques en PNG 2x (pour le PPTX).
    CHARTS.mkdir(parents=True, exist_ok=True)
    for name, fn, width, height in CHART_SPECS:
        svg = fn()
        page_html = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<link rel="stylesheet" href="../../style.css">
<style>html,body{{margin:0;padding:0;background:transparent;overflow:hidden}}#chart{{width:{width}px;height:{height}px}}</style>
</head><body><div id="chart">{svg}</div></body></html>"""
        (CHARTS / f"{name}.html").write_text(page_html, encoding="utf-8")

    html_path = OUT / HTML_NAME
    pdf_path = OUT / PDF_NAME

    with sync_playwright() as p:
        browser = p.chromium.launch()
        # --- Rendu des graphiques ---
        ctx = browser.new_context(viewport={"width": 1200, "height": 600}, device_scale_factor=2)
        page = ctx.new_page()
        for name, fn, width, height in CHART_SPECS:
            page.goto((CHARTS / f"{name}.html").resolve().as_uri(), wait_until="load")
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(150)
            page.locator("#chart").screenshot(path=str(CHARTS / f"{name}.png"), omit_background=True)
            print(f"[chart] {name}.png ({width * 2}x{height * 2})")
        ctx.close()

        # --- PDF et captures de contrôle ---
        ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1)
        page = ctx.new_page()
        page.goto(html_path.resolve().as_uri(), wait_until="load")
        page.evaluate("document.body.classList.add('capture')")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        total = page.locator(".slide").count()
        SLIDES_DIR.mkdir(parents=True, exist_ok=True)
        for i in range(1, total + 1):
            page.evaluate(
                """(i) => {
                  document.querySelectorAll('.slide').forEach((s, k) => s.classList.toggle('active', k === i - 1));
                }""",
                i,
            )
            page.wait_for_timeout(70)
            el = page.locator(f"#slide-{i}")
            el.screenshot(path=str(SLIDES_DIR / f"slide-{i:02d}.png"))
        page.evaluate(
            """() => {
              document.querySelectorAll('.slide').forEach((s, k) => s.classList.toggle('active', k === 0));
            }"""
        )
        page.pdf(
            path=str(pdf_path),
            width="13.333333in",
            height="7.5in",
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            print_background=True,
            prefer_css_page_size=True,
        )
        print(f"[pdf] {pdf_path.name} ({total} diapositives attendues)")
        ctx.close()
        browser.close()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    html = build_html()
    (OUT / HTML_NAME).write_text(html, encoding="utf-8")
    print(f"[html] {HTML_NAME} ({len(html):,} caractères, {TOTAL} diapositives, total {COVER_TIME})")
    export_with_playwright()


if __name__ == "__main__":
    main()
