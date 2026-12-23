# -*- coding: utf-8 -*-
"""Diapositives 1 à 4 · version PowerPoint native (8 diapositives, thème blanc)."""
from __future__ import annotations

from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from pptx_helpers import (
    BLUE, BLUE_BAR, BLUE_LINE, BLUE_SOFT, BODY, COVER_TIME, DISPLAY, INK, MONO, MUTED,
    MUTED_2, ORANGE, PAPER, RULE, RULE_2, SOFT, SUBTEXT, SYMBOL, TERRA, TERRA_BAR,
    TERRA_LINE, TERRA_SOFT, TOTAL_SLIDES, X,
    add_badge, add_card, add_chart_image, add_chip, add_footer, add_header, add_hline,
    add_notes, add_panel_soft, add_rect, add_text, add_vline, fit_size, set_bg, text_px,
)

CHARTS = Path(__file__).resolve().parent / "assets" / "charts"

from metrics_text import M


def slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_hline(slide, 64, 58, 1152, RULE, 1.0)
    add_text(slide, 64, 80, 720, 16, "PROJET TALN  ·  B01 · GROUPE 2", size=9.0, color=TERRA, font=MONO, bold=True)
    add_text(slide, 64, 100, 800, 198, [
        {"runs": ["Inférence"], "line": 0.92},
        {"runs": [("hors genre", {}), (".", {"color": ORANGE})], "line": 0.92},
    ], size=72, color=INK, font=DISPLAY, bold=True, line=0.92)
    add_text(slide, 64, 316, 760, 42, "Une conclusion tient-elle encore quand le texte change ?", size=18.5, color=INK)
    add_text(slide, 64, 356, 660, 56,
             "Comparaison de deux architectures sur MultiNLI : de la prédiction probabiliste à la décision de relecture éditoriale.",
             size=12.4, color=MUTED, line=1.22)

    # Trois chips de relations
    cx = 64
    for label, fill, line, col in (
        ("Implication  ⇒", BLUE_SOFT, BLUE_LINE, BLUE),
        ("Neutre  ∼", SOFT, RULE, MUTED),
        ("Contradiction  ⊥", TERRA_SOFT, TERRA_LINE, TERRA),
    ):
        w = text_px(label, BODY, 9.4) + 24
        add_rect(slide, cx, 512, w, 30, fill=fill, line=line, radius=15)
        add_text(slide, cx, 512.5, w, 29, label, size=9.4, color=col, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
        cx += w + 9

    add_text(slide, 64, 610, 780, 56, [
        {"runs": [f"{TOTAL_SLIDES} DIAPOSITIVES  ·  ≈ {COVER_TIME.upper()}  ·  DÉCEMBRE 2026"], "size": 7.8, "color": MUTED_2},
        {"runs": ["MÉTHODE DE PRÉSENTATION : 4R · RÉSULTAT · RÉPARTITION · RÉGLAGE · RELECTURE"], "size": 7.2, "color": MUTED_2},
    ], font=MONO, line=1.55)
    add_hline(slide, 64, 688, 1152, RULE, 1.0)

    # Panneau de repères (surface claire)
    add_panel_soft(slide, 864, 148, 352, 448, radius=14)
    add_text(slide, 888, 168, 304, 15, "REPÈRES DU PROJET", size=7.6, color=MUTED_2, font=MONO, bold=True)
    stats = [
        ("19 647", INK, "paires de validation évaluées · 9 815 matched, 9 832 mismatched"),
        (M["GAP_MISMATCHED"], TERRA, f"de macro-F1 hors genre pour B, IC 95 % {M['GAP_MISMATCHED_CI']}"),
        (M["REJ_RISK_B"], INK, f"d'erreurs résiduelles parmi les {M['REJ_COV_B']} de paires conservées par B"),
    ]
    ys = [194, 296, 398]
    for (val, col, lab), yy in zip(stats, ys):
        add_text(slide, 888, yy, 304, 40, val, size=28.5, color=col, font=DISPLAY, bold=True)
        add_text(slide, 888, yy + 37, 304, 38, lab, size=10, color=MUTED, line=1.17)
        add_hline(slide, 888, yy + 84, 304, RULE_2, 1.0)

    add_rect(slide, 888, 495, 8, 8, fill=BLUE, line=None, radius=4)
    add_text(slide, 901, 490, 280, 16, "A : TF-IDF + logistique", size=8.0, color=MUTED)
    add_rect(slide, 888, 513, 8, 8, fill=TERRA, line=None, radius=4)
    add_text(slide, 901, 508, 280, 16, "B : alignement neuronal", size=8.0, color=MUTED)
    add_text(slide, 888, 530, 304, 42,
             "Seuil de rejet gelé sur la calibration, jamais réajusté sur les validations.",
             size=8.2, color=MUTED_2, line=1.2)
    add_notes(slide, 1)


def slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "LE PROBLÈME", 2, "Plausible ne veut pas dire justifié.",
        "En contexte éditorial, une conclusion peut être compatible avec l'extrait sans être garantie par lui.",
    )

    cards = [
        dict(x=64, idx="01  ·  IMPLICATION", sym="⇒", sym_col=BLUE, name="La preuve est là.",
             definition="Si la prémisse est vraie, l'hypothèse l'est aussi.",
             example="«\u00a0Le rapport a été publié.\u00a0» ⇒ «\u00a0Le rapport existe.\u00a0»",
             bottom="RELATION SOUTENUE PAR L'EXTRAIT", bcol=BLUE),
        dict(x=294, idx="02  ·  NEUTRE", sym="∼", sym_col=MUTED, name="Preuve absente.",
             definition="Compatible avec l'extrait, mais non démontrée par lui.",
             example="«\u00a0Le rapport a été publié.\u00a0» ∼ «\u00a0Un économiste l'a rédigé.\u00a0»",
             bottom="COMPATIBLE ≠ GARANTI", bcol=MUTED_2),
        dict(x=524, idx="03  ·  CONTRADICTION", sym="⊥", sym_col=TERRA, name="Conflit logique.",
             definition="Les deux phrases ne peuvent pas être vraies ensemble.",
             example="«\u00a0Les dépenses ont augmenté.\u00a0» ⊥ «\u00a0Les dépenses ont baissé.\u00a0»",
             bottom="À REPÉRER EN PRIORITÉ", bcol=TERRA),
    ]
    for c in cards:
        x = c["x"]
        add_card(slide, x, 180, 218, 288, radius=12)
        add_text(slide, x + 17, 197, 186, 14, c["idx"], size=7.4, color=MUTED_2, font=MONO)
        add_text(slide, x + 17, 215, 80, 38, c["sym"], size=23.5, color=c["sym_col"], font=SYMBOL, bold=True)
        add_text(slide, x + 17, 258, 186, 27, c["name"], size=17.2, color=INK, font=DISPLAY, bold=True)
        add_text(slide, x + 17, 290, 184, 58, c["definition"], size=10.7, color="33433C", line=1.10)
        add_text(slide, x + 17, 354, 184, 58, c["example"], size=9.4, color=MUTED, line=1.17)
        add_hline(slide, x + 17, 422, 184, RULE_2, 1.0)
        add_text(slide, x + 17, 430, 184, 28, c["bottom"], size=6.6, color=c["bcol"], font=MONO, bold=True, line=1.2)

    # Bandeau des sorties attendues (carte blanche)
    add_card(slide, 64, 484, 678, 180, radius=12)
    add_text(slide, 82, 498, 620, 14, "CE QUE L'OUTIL DOIT RENDRE", size=7.8, color=MUTED, font=MONO, bold=True)
    out_cols = [
        (82, "01  PROBABILITÉS", "Trois scores explicites",
         "P(Implication), P(Neutre), P(Contradiction) : la confiance ne se cache pas derrière une étiquette."),
        (302, "02  RELECTURE", "Un signal de relecture",
         "Accepter la relation ou renvoyer la paire à un humain quand le score passe sous le seuil."),
        (522, "03  TRAÇABILITÉ", "Une décision contrôlable",
         "Scores calibrés, seuil gelé, diagnostics : chaque décision peut être auditée et rejouée."),
    ]
    for x, num, title, desc in out_cols:
        add_text(slide, x, 514, 198, 14, num, size=7.4, color=TERRA, font=MONO, bold=True)
        add_text(slide, x, 530, 198, 22, title, size=12.4, color=INK, font=DISPLAY, bold=True)
        add_text(slide, x, 554, 194, 92, desc, size=9.6, color=MUTED, line=1.16)

    # Panneau « pourquoi c'est difficile » (surface claire)
    add_panel_soft(slide, 760, 180, 456, 484, radius=14)
    add_text(slide, 788, 202, 400, 15, "POURQUOI C'EST DIFFICILE", size=7.9, color=TERRA, font=MONO, bold=True)
    add_text(slide, 788, 220, 400, 68, [
        {"runs": ["Le genre change,"], "line": 0.96},
        {"runs": ["la relation non."], "line": 0.96},
    ], size=21, color=INK, font=DISPLAY, bold=True)
    add_text(slide, 788, 296, 398, 68,
             "Un même schéma logique s'exprime dans une fiction, un rapport administratif ou une lettre. Le modèle doit transférer la relation, pas le décor.",
             size=10.9, color=MUTED, line=1.18)
    rows = [
        ("5 → 5", "genres vus à l'entraînement / genres jamais vus en validation"),
        ("3", "classes équilibrées dans chaque genre : le hasard plafonne à 33 %"),
        ("0", "exposition au test officiel : il reste hors du périmètre évalué"),
    ]
    for i, (val, desc) in enumerate(rows):
        ry = 374 + i * 54
        add_hline(slide, 788, ry, 400, RULE_2, 1.0)
        add_text(slide, 788, ry + 10, 92, 34, val, size=15.8, color=INK, font=DISPLAY, bold=True)
        add_text(slide, 882, ry + 10, 306, 36, desc, size=9.3, color=MUTED, line=1.18)
    add_hline(slide, 788, 562, 400, RULE_2, 1.0)
    add_text(slide, 788, 574, 400, 54,
             "Un score moyen peut cacher un genre où le modèle ne progresse pas, ou régresse.",
             size=10.2, color=TERRA, line=1.18)
    add_footer(slide, 2, "LE PROBLÈME")
    add_notes(slide, 2)


def slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "PROTOCOLE & ARCHITECTURES", 3, "Un protocole verrouillé, deux architectures.",
        "9 815 paires matched (5 genres vus), 9 832 mismatched (5 genres inédits) : mêmes classes, même nettoyage V1.",
    )

    def arch_card(base_x, letter, color, soft, title, pills, steps, foot):
        add_card(slide, base_x, 172, 562, 200, radius=12)
        inner_x = base_x + 18
        inner_w = 526
        # Ligne de titre
        add_badge(slide, inner_x, 194, letter, color, d=24, size=12)
        add_text(slide, inner_x + 33, 195, 250, 22, title, size=14.6, color=INK, font=DISPLAY,
                 bold=True, line=1.0)
        # Pilules à droite
        px = inner_x + inner_w
        for label in reversed(pills):
            w = text_px(label, MONO, 7.1, True) + 16
            px -= w
            add_rect(slide, px, 194, w, 22, fill=soft, line=None, radius=11)
            add_text(slide, px, 194.5, w, 21, label, size=7.1, color=color, font=MONO, bold=True,
                     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            px -= 5
        # Quatre étapes du pipeline
        gap = 8
        step_w = (inner_w - gap * 3) / 4
        flow_y = 228
        flow_h = 72
        for i, (head, sub) in enumerate(steps):
            sx = inner_x + i * (step_w + gap)
            add_rect(slide, sx, flow_y, step_w, flow_h, fill=SOFT, line=RULE_2, radius=8)
            add_rect(slide, sx, flow_y, 3, flow_h, fill=color, line=None, radius=1.5)
            hsize = fit_size(head, BODY, 8.4, step_w - 18, bold=True, min_size=6.4)
            add_text(slide, sx + 10, flow_y + 8, step_w - 16, 14, head, size=hsize, color=INK,
                     bold=True, line=1.0)
            add_text(slide, sx + 9, flow_y + 24, step_w - 14, flow_h - 28, sub, size=7.0,
                     color=MUTED, line=1.13)
        add_text(slide, inner_x, 348, inner_w, 14, foot, size=7.0, color=MUTED_2, font=MONO)

    arch_card(
        64, "A", BLUE, BLUE_SOFT, "TF-IDF + logistique",
        [f"{M['TRAIN_A_S']} s CPU", f"{M['ITERS_A']} itérations"],
        [
            ("Prémisse + hypothèse", "Deux textes en anglais"),
            ("TF-IDF 1–2 mots", "65 000 traits · canaux P / H / min"),
            ("+ 6 variables", "cosinus, longueurs, négations, recouvrement numérique"),
            ("Régression L2", "3 scores de classe"),
        ],
        "C = 4 · référence rapide et inspectable, sans plongement neuronal",
    )
    arch_card(
        654, "B", TERRA, TERRA_SOFT, "Réseau d'alignement",
        [f"{M['TRAIN_B_S']} s CPU", "5 époques"],
        [
            ("Jetons → 48 d", "Troncature 68 / 32 jetons"),
            ("Convolution locale", "Fenêtre de largeur 3"),
            ("Alignement P ↔ H", "Chaque mot pondère l'autre phrase"),
            ("Pooling", "comparaison source / aligné / diff / produit, moyenne et max → 3 scores"),
        ],
        "1 486 723 paramètres (≈ 1,49 M) · interaction explicite entre les phrases",
    )

    # Panneau protocole (surface claire)
    add_panel_soft(slide, 64, 386, 1152, 222, radius=14)
    add_text(slide, 88, 404, 380, 14, "PROTOCOLE VERROUILLÉ", size=8.0, color=TERRA, font=MONO, bold=True)
    add_text(slide, 620, 404, 572, 14,
             "FIT 124 952  ·  DEV 19 470  ·  CALIBRATION 19 905  ·  TEST OFFICIEL NON UTILISÉ",
             size=7.4, color=MUTED_2, font=MONO, align=PP_ALIGN.RIGHT)
    cols = [
        ("01  GROUPES", "Une prémisse, un seul rôle", [
            ("Hachage déterministe des prémisses : ", {}), ("32\u00a0%", {"bold": True, "color": INK}),
            (" pour le fit, ", {}), ("5\u00a0%", {"bold": True, "color": INK}),
            (" pour le développement, ", {}), ("5\u00a0%", {"bold": True, "color": INK}),
            (" pour la calibration. Le reste du train source (392 702 paires) est laissé en réserve pour le budget CPU.", {}),
        ]),
        ("02  NETTOYAGE", "V1 minimal, V2 écarté", [
            ("V1 compacte les espaces et harmonise la typographie. V2 est agressif : il découpe ", {}),
            ("«\u00a08:53\u00a0»", {"bold": True, "color": INK}), (" en ", {}), ("«\u00a08 53\u00a0»", {"bold": True, "color": INK}),
            (" et efface des marqueurs oraux. Les deux modèles partagent donc V1.", {}),
        ]),
        ("03  GEL", "Calibrer, puis figer", [
            ("Température et seuil visant ", {}), ("80\u00a0% de couverture", {"bold": True, "color": INK}),
            (" sont appris sur la calibration, puis gelés avant d'ouvrir matched et mismatched. Aucun réglage ne sera refait sur les validations.", {}),
        ]),
        ("04  ÉVALUATION", "Validation en aveugle", [
            ("Le ", {}), ("test officiel MultiNLI", {"bold": True, "color": INK}),
            (" n'est jamais touché. Les intervalles à 95 % sont appariés par prémisse, avec ", {}),
            ("1\u00a0000\u00a0bootstraps groupés", {"bold": True, "color": INK}), (" et les mêmes tirages pour A et B.", {}),
        ]),
    ]
    xs = [88, 370, 652, 934]
    for i, (num, title, runs) in enumerate(cols):
        x = xs[i] + (16 if i > 0 else 0)
        w = 242 if i > 0 else 244
        if i > 0:
            add_vline(slide, xs[i] - 12, 431, 128, RULE, 1.0)
        add_text(slide, x, 431, w, 14, num, size=7.2, color=TERRA, font=MONO, bold=True)
        add_text(slide, x, 447, w, 24, title, size=13.0, color=INK, font=DISPLAY, bold=True)
        add_text(slide, x, 476, w, 120, [{"runs": runs, "line": 1.15}], size=9.4, color=MUTED, line=1.15)

    add_text(slide, 64, 622, 1152, 22, [{"runs": [
        ("À retenir : ", {"bold": True, "color": INK}),
        ("matched et mismatched diffèrent aussi par le contenu des paires ; l'écart mesure un transfert, pas un effet causal isolé du style.", {"color": MUTED}),
    ]}], size=9.3, color=MUTED)
    add_footer(slide, 3, "PROTOCOLE & ARCHITECTURES")
    add_notes(slide, 3)


def slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "RÉSULTAT PRINCIPAL", 4, "Un gain réel, pas une révolution.",
        "Même protocole, mêmes paires : B améliore la macro-F1 sur les deux validations, avec des intervalles appariés qui excluent zéro.",
    )
    add_chart_image(slide, CHARTS / "global.png", 64, 172, 680, 420,
                    "Macro-F1 comparée de A et B",
                    "Graphique comparant la macro-F1 de A et B sur matched et mismatched, avec intervalles appariés.")
    add_text(slide, 64, 602, 680, 40,
             "Lecture : échelle resserrée entre 0,57 et 0,635 pour rendre le gain visible.",
             size=9.0, color=MUTED, line=1.15)

    def result_card(y, label, delta, a_val, b_val, ci):
        add_card(slide, 764, y, 452, 146, radius=12)
        add_text(slide, 782, y + 13, 310, 14, label, size=7.4, color=MUTED, font=MONO, bold=True)
        add_rect(slide, 1120, y + 11, 78, 22, fill=TERRA_SOFT, line=None, radius=11)
        add_text(slide, 1120, y + 11.5, 78, 21, delta, size=7.6, color=TERRA, font=MONO, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_badge(slide, 782, y + 45, "A", BLUE, d=24, size=12)
        add_text(slide, 814, y + 35, 112, 42, a_val, size=20.5, color=BLUE, font=DISPLAY, bold=True)
        add_text(slide, 922, y + 38, 40, 36, "→", size=14.5, color=MUTED_2, align=PP_ALIGN.CENTER)
        add_badge(slide, 964, y + 45, "B", TERRA, d=24, size=12)
        add_text(slide, 996, y + 35, 140, 42, b_val, size=20.5, color=TERRA, font=DISPLAY, bold=True)
        add_text(slide, 782, y + 91, 416, 22, [{"runs": [
            ("IC 95 % apparié : ", {}), (ci, {"bold": True, "color": INK}), (", exclut zéro.", {}),
        ]}], size=9.2, color=MUTED)

    result_card(180, "VALIDATION MATCHED  ·  9 815 PAIRES", "Δ " + M["GAP_MATCHED"], M["A_MATCHED"], M["B_MATCHED"], M["GAP_MATCHED_CI"])
    result_card(338, "VALIDATION MISMATCHED  ·  9 832 PAIRES", "Δ " + M["GAP_MISMATCHED"], M["A_MISMATCHED"], M["B_MISMATCHED"], M["GAP_MISMATCHED_CI"])

    add_panel_soft(slide, 764, 500, 452, 164, radius=14)
    add_text(slide, 782, 514, 416, 14, "OÙ SE JOUE LE GAIN  ·  MISMATCHED", size=7.3, color=MUTED, font=MONO, bold=True)
    metrics = [
        (782, M["PAIRED_BOTH"], INK, "les deux justes"),
        (902, M["PAIRED_A_ONLY"], INK, "A seul juste"),
        (1022, M["PAIRED_B_ONLY"], TERRA, "B seul juste"),
    ]
    for x, val, col, lab in metrics:
        add_text(slide, x, 535, 170, 34, val, size=19.5, color=col, font=DISPLAY, bold=True)
        add_text(slide, x, 568, 170, 26, lab, size=8.6, color=MUTED, line=1.15)
    add_hline(slide, 782, 600, 416, RULE_2, 1.0)
    add_text(slide, 782, 610, 416, 40, [{"runs": [
        (M["PAIRED_NET"] + " paires", {"bold": True, "color": TERRA}),
        (" au solde net sur 9 832, mais ", {}),
        (M["PAIRED_NEITHER"], {"bold": True, "color": TERRA}),
        (" paires fausses pour les deux modèles.", {}),
    ], "line": 1.18}], size=9.3, color=MUTED)
    add_footer(slide, 4, "RÉSULTAT PRINCIPAL")
    add_notes(slide, 4)
