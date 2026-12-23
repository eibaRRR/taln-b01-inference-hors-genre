# -*- coding: utf-8 -*-
"""Diapositives 5 à 8 · version PowerPoint native (8 diapositives, thème blanc)."""
from __future__ import annotations

from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from pptx_helpers import (
    BLUE, BLUE_BAR, BLUE_SOFT, BODY, DISPLAY, INK, MONO, MUTED, MUTED_2, PAPER, RULE,
    RULE_2, SOFT, TERRA, TERRA_BAR, TERRA_CALLOUT, TERRA_LINE, TERRA_SOFT,
    add_badge, add_card, add_chart_image, add_dot_row, add_footer, add_header,
    add_hline, add_notes, add_panel_soft, add_rect, add_text, add_vline,
    set_bg, X,
)

CHARTS = Path(__file__).resolve().parent / "assets" / "charts"
SHOT = Path(__file__).resolve().parent / "assets" / "interface_cas.png"

from metrics_text import M, signed3


def slide_5(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "TRANSFERT PAR GENRE", 5, "B gagne, mais pas partout.",
        f"{M['GENRE_EXCL_WORD'].capitalize()} genres sur dix excluent zéro après correction de Bonferroni ; {M['GENRE_REST_WORD']} autres restent compatibles avec l'absence de gain.",
    )
    add_chart_image(slide, CHARTS / "genres.png", 64, 176, 760, 470,
                    "Écart de macro-F1 par genre",
                    "Forêt des écarts B moins A de macro-F1 par genre avec intervalles de confiance à 99,5 % corrigés (Bonferroni).")

    add_card(slide, 846, 180, 370, 344, radius=12)
    add_text(slide, 864, 192, 142, 48, M["GENRE_MAX_DELTA"], size=28.5, color=TERRA, font=DISPLAY, bold=True)
    add_text(slide, 1008, 195, 190, 50, "Face à face : le gain le plus net, porté par B hors genre.",
             size=10.9, color="33433C", line=1.16)
    add_hline(slide, 864, 242, 334, RULE, 1.0)

    add_text(slide, 864, 249, 334, 13, "IC 99,5 % CORRIGÉ QUI EXCLUT ZÉRO", size=7.4, color=MUTED, font=MONO, bold=True)
    sig = [(g["label"], signed3(g["delta"])) for g in sorted(M["GENRE_EXCL"], key=lambda g: g["delta"], reverse=True)]
    for i, (name, val) in enumerate(sig):
        y = 266 + i * 17.4
        add_text(slide, 864, y, 240, 18, name, size=10.4, color="2D3D36")
        add_text(slide, 1104, y, 94, 18, val, size=9.4, color=TERRA, font=MONO, bold=True, align=PP_ALIGN.RIGHT)

    add_hline(slide, 864, 344, 334, RULE_2, 1.0)
    add_text(slide, 864, 351, 334, 13, "IC 99,5 % CORRIGÉ QUI TRAVERSE ZÉRO", size=7.4, color=MUTED, font=MONO, bold=True)
    unsig = [(g["label"], signed3(g["delta"])) for g in M["GENRE_TRAVERSE"]]
    for i, (name, val) in enumerate(unsig):
        y = 367 + i * 17.4
        add_text(slide, 864, y, 240, 18, name, size=10.4, color="59655F")
        add_text(slide, 1104, y, 94, 18, val, size=9.4, color=MUTED, font=MONO, bold=True, align=PP_ALIGN.RIGHT)

    # Panneau de contrôle (surface claire)
    add_panel_soft(slide, 846, 540, 370, 128, radius=12)
    add_text(slide, 864, 553, 334, 14, "CONTRÔLE HORS PRÉMISSES VUES", size=7.4, color=MUTED, font=MONO, bold=True)
    add_text(slide, 864, 568, 334, 22, "Le gain ne vient pas d'un recouvrement.", size=12.4, color=INK,
             font=DISPLAY, bold=True)
    add_text(slide, 864, 591, 334, 66, [{"runs": [
        ("Après retrait des prémisses déjà vues au fit (100 matched, 6 mismatched), B reste à ", {}),
        (M["UNSEEN_B_MATCHED"], {"bold": True, "color": INK}), (" et ", {}), (M["UNSEEN_B_MISMATCHED"], {"bold": True, "color": INK}), (".", {}),
    ], "line": 1.18}], size=10.1, color=MUTED)
    add_footer(slide, 5, "TRANSFERT PAR GENRE")
    add_notes(slide, 5)


def slide_6(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "FIABILITÉ & REJET", 6, "80 % de couverture, 33 % d'erreurs résiduelles.",
        "Le seuil gelé de B pour viser 80 % de couverture en calibration laisse encore un tiers d'erreurs parmi les paires conservées hors genre.",
    )
    add_chart_image(slide, CHARTS / "rejet.png", 64, 172, 680, 420,
                    "Courbes risque-couverture",
                    "Courbes risque-couverture de A et B sur mismatched ; les points marquent les seuils gelés.")
    add_text(slide, 64, 604, 680, 42,
             "Lecture : à couverture égale, plus la courbe est basse, mieux le modèle classe ses erreurs. "
             "Les points marquent les seuils gelés appris sur la calibration.",
             size=9.0, color=MUTED, line=1.15)

    # Seuil gelé B (panneau clair)
    add_panel_soft(slide, 764, 180, 452, 182, radius=14)
    add_text(slide, 784, 197, 416, 14, "SEUIL GELÉ  ·  MODÈLE B  ·  MISMATCHED", size=7.7, color=TERRA,
             font=MONO, bold=True)
    add_text(slide, 784, 218, 200, 48, M["REJ_COV_B"], size=35.25, color=INK, font=DISPLAY, bold=True)
    add_text(slide, 784, 267, 192, 45, [
        {"runs": ["des paires sont conservées"], "size": 10.1, "color": MUTED},
        {"runs": [f"{M['REJ_ACCEPTED_B']} paires gardées sur 9 832"], "size": 9.0, "color": MUTED_2, "before": 3},
    ], line=1.14)
    add_vline(slide, 990, 218, 94, RULE_2, 1.0)
    add_text(slide, 1008, 218, 190, 48, M["REJ_RISK_B"], size=35.25, color=TERRA, font=DISPLAY, bold=True)
    add_text(slide, 1008, 267, 190, 45, [
        {"runs": ["des paires gardées restent fausses"], "size": 10.1, "color": MUTED},
        {"runs": ["1 décision sur 3 à relire"], "size": 9.0, "color": MUTED_2, "before": 3},
    ], line=1.14)
    add_hline(slide, 784, 323, 416, RULE_2, 1.0)
    add_text(slide, 784, 331, 416, 20, [{"runs": [
        ("Modèle A au même seuil : ", {}), (M["REJ_COV_A"], {"bold": True, "color": INK}),
        (" de couverture, ", {}), (M["REJ_RISK_A"], {"bold": True, "color": TERRA}), (" de risque.", {}),
    ]}], size=9.4, color=MUTED)

    # Calibration
    add_card(slide, 764, 376, 452, 136, radius=12)
    add_text(slide, 784, 390, 416, 14, "CALIBRATION  ·  ECE MATCHED / MISMATCHED", size=7.4, color=MUTED,
             font=MONO, bold=True)
    add_text(slide, 784, 412, 280, 20, "A · TF-IDF + logistique", size=10.1, color=MUTED)
    add_text(slide, 1038, 411, 160, 20, M["ECE_A"], size=10.1, color=BLUE, font=MONO, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, 784, 436, 280, 20, "B · alignement neuronal", size=10.1, color=MUTED)
    add_text(slide, 1038, 435, 160, 20, M["ECE_B"], size=10.1, color=TERRA, font=MONO, bold=True, align=PP_ALIGN.RIGHT)
    add_hline(slide, 784, 464, 416, RULE_2, 1.0)
    add_text(slide, 784, 471, 416, 24, f"Valeurs matched / mismatched  ·  AURC mismatched : A {M['AURC_A_MISMATCHED']}, B {M['AURC_B_MISMATCHED']}.",
             size=9.0, color=MUTED)

    # Encadré éditorial (surface claire, accent terracotta à gauche)
    add_rect(slide, 764, 526, 452, 142, fill=TERRA_CALLOUT, line=TERRA_LINE, radius=10)
    add_rect(slide, 764, 534, 4, 126, fill=TERRA, line=None, radius=2)
    add_text(slide, 786, 541, 412, 24, "Le seuil optimal dépend du coût.", size=12.6, color=INK,
             font=DISPLAY, bold=True)
    add_text(slide, 786, 567, 412, 58,
             f"Modèle B, mismatched : coûts égaux, le seuil {M['COST_THR_R1']} garde {M['COST_COV_R1']} des paires ; "
             f"si une contradiction manquée coûte 10 fois plus cher, le seuil {M['COST_THR_R10']} ne garde que {M['COST_COV_R10']}.",
             size=10.0, color="3B3E37", line=1.16)
    add_text(slide, 786, 630, 412, 18, "Limite : MultiNLI ne fixe pas le coût éditorial réel.",
             size=9.2, color="6B584E")
    add_footer(slide, 6, "FIABILITÉ & REJET")
    add_notes(slide, 6)


def slide_7(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "LIMITES & ROBUSTESSE", 7, "Quand la confiance se trompe.",
        "Le cas 142643c est en matched : les deux modèles prédisent une implication avec assurance, alors que l'annotation est une contradiction.",
    )

    # Panneau cas réel (surface claire, accent terracotta)
    add_panel_soft(slide, 64, 180, 566, 484, radius=14)
    add_rect(slide, 64, 180, 4, 484, fill=TERRA, line=None, radius=2)
    add_text(slide, 88, 201, 320, 14, "CAS RÉEL  ·  142643C  ·  MATCHED", size=7.4, color=MUTED,
             font=MONO, bold=True)
    add_rect(slide, 462, 197, 144, 22, fill=TERRA_SOFT, line=TERRA_LINE, radius=11)
    add_text(slide, 462, 197.5, 144, 21, "VÉRITÉ : CONTRADICTION", size=6.7, color=TERRA, font=MONO, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, 88, 226, 518, 32, "Même acteur, même objet, verbe opposé.", size=18.8, color=INK,
             font=DISPLAY, bold=True)

    add_text(slide, 88, 266, 518, 14, "PRÉMISSE  ·  TRADUCTION", size=7.2, color=MUTED_2, font=MONO, bold=True)
    add_text(slide, 88, 280, 518, 44, [{"runs": [
        ("Les hypothèses technologiques standard du scénario A ont été utilisées par l'EIA pour ", {}),
        ("développer", {"bold": True, "color": BLUE}),
        (" les projections de référence AEO2001.", {}),
    ], "line": 1.16}], size=10.5, color="2E3C35")
    add_text(slide, 88, 322, 518, 14, "HYPOTHÈSE  ·  TRADUCTION", size=7.2, color=MUTED_2, font=MONO, bold=True)
    add_text(slide, 88, 336, 518, 44, [{"runs": [
        ("L'EIA a utilisé ces hypothèses standard pour ", {}),
        ("éliminer", {"bold": True, "color": TERRA, "underline": True}),
        (" les projections de référence AEO2001.", {}),
    ], "line": 1.16}], size=10.5, color="2E3C35")

    # Boîte de prédictions (carte blanche)
    add_rect(slide, 88, 386, 518, 122, fill=PAPER, line=RULE, radius=9)
    add_badge(slide, 100, 396, "A", BLUE, d=20, size=10.5, radius=4)
    add_text(slide, 126, 395, 290, 24, [{"runs": [
        ("prédit ", {"color": "33433C"}), ("Implication", {"bold": True, "color": BLUE}),
    ]}], size=10.0, color=INK)
    add_text(slide, 468, 396, 122, 22, M["CASE_A_PRED"], size=10.0, color=BLUE, font=MONO, bold=True, align=PP_ALIGN.RIGHT)
    add_rect(slide, 100, 425, 494, 4, fill="E9E4D9", line=None, radius=2)
    add_rect(slide, 100, 425, 494 * float(M["CASE_A_PRED_W"].replace(",", ".")) / 100, 4, fill=BLUE_BAR, line=None, radius=2)

    add_badge(slide, 100, 444, "B", TERRA, d=20, size=10.5, radius=4)
    add_text(slide, 126, 443, 290, 24, [{"runs": [
        ("prédit ", {"color": "33433C"}), ("Implication", {"bold": True, "color": TERRA}),
    ]}], size=10.0, color=INK)
    add_text(slide, 468, 444, 122, 22, M["CASE_B_PRED"], size=10.0, color=TERRA, font=MONO, bold=True, align=PP_ALIGN.RIGHT)
    add_rect(slide, 100, 473, 494, 4, fill="E9E4D9", line=None, radius=2)
    add_rect(slide, 100, 473, 494 * float(M["CASE_B_PRED_W"].replace(",", ".")) / 100, 4, fill=TERRA_BAR, line=None, radius=2)
    add_text(slide, 100, 485, 494, 16, f"Vérité : Contradiction · P(Contradiction) = {M['CASE_A_CONTRA']} pour A, {M['CASE_B_CONTRA']} pour B.",
             size=8.6, color=MUTED_2)

    add_text(slide, 88, 522, 518, 44, [{"runs": [
        ("Le piège est lexical : les deux verbes portent sur le même acteur et le même objet. ", {}),
        ("Le recouvrement de mots ne mesure pas la relation logique.", {"bold": True, "color": TERRA}),
    ], "line": 1.17}], size=10.5, color="33433C")
    add_hline(slide, 88, 571, 518, RULE_2, 1.0)
    add_text(slide, 88, 581, 128, 30, "INDICE LOCAL  ·  B", size=7.1, color=TERRA, font=MONO, bold=True)
    add_text(slide, 218, 577, 388, 46, [{"runs": [
        ("Retirer ", {}), ("« eliminate »", {"bold": True, "color": TERRA}),
        (" augmente la probabilité de la classe prédite (Implication) de ", {}),
        (M["CASE_B_EVIDENCE_MAG"], {"bold": True, "color": INK}), (".", {}),
    ], "line": 1.17}], size=9.0, color=MUTED)

    # Colonne droite : tests construits
    add_text(slide, 650, 182, 535, 42,
             "Huit cas artisanaux non représentatifs, complétés par des contrôles systématiques, trois graines et une mesure de latence.",
             size=11.8, color="31413A", line=1.18)
    add_card(slide, 650, 232, 566, 292, radius=12)
    add_text(slide, 670, 246, 526, 14, "TESTS CONTRÔLÉS  ·  8 CAS ARTISANAUX", size=7.3, color=MUTED,
             font=MONO, bold=True)
    add_text(slide, 670, 260, 526, 24, "Aucun modèle ne tient partout.", size=15.6, color=INK,
             font=DISPLAY, bold=True)

    add_text(slide, 670, 294, 526, 13, "REFORMULATION DE STYLE", size=7.3, color=MUTED, font=MONO, bold=True)

    def test_row(y, letter, label, fill, count, dot_fill, score):
        add_badge(slide, 670, y, letter, fill, d=19, size=10.0, radius=4)
        add_text(slide, 695, y - 1, 88, 22, label, size=10.0, color="33433C")
        add_dot_row(slide, 790, y + 3, 8, count, dot_fill, d=13, gap=5)
        add_text(slide, 1020, y - 1, 176, 22, [{"runs": [
            (score, {"bold": True, "color": INK, "font": MONO, "size": 9.4}),
            ("  corrects", {"color": MUTED_2, "size": 9.0}),
        ]}], align=PP_ALIGN.RIGHT)

    test_row(310, "A", "Style", BLUE, M["CTRL_STYLE_A_N"], BLUE, M["CTRL_STYLE_A"])
    test_row(335, "B", "Style", TERRA, M["CTRL_STYLE_B_N"], TERRA, M["CTRL_STYLE_B"])
    add_text(slide, 670, 360, 526, 28,
             f"B réussit {M['CTRL_STYLE_B']} formulations ({M['CTRL_STYLE_B_STABLE']} paires stables et justes sur 4) ; A {M['CTRL_STYLE_A']} ({M['CTRL_STYLE_A_STABLE']} seule paire stable et juste).",
             size=9.0, color=MUTED, line=1.18)
    add_hline(slide, 670, 399, 526, RULE_2, 1.0)
    add_text(slide, 670, 407, 526, 13, "CHANGEMENT DE QUANTITÉ", size=7.3, color=MUTED, font=MONO, bold=True)
    test_row(423, "A", "Quantité", BLUE, M["CTRL_QTY_A_N"], BLUE, M["CTRL_QTY_A"])
    test_row(448, "B", "Quantité", TERRA, M["CTRL_QTY_B_N"], TERRA, M["CTRL_QTY_B"])
    add_text(slide, 670, 473, 526, 28,
             f"A réussit {M['CTRL_QTY_A']}, B {M['CTRL_QTY_B']} : B conserve souvent la même classe quand la quantité change.",
             size=9.0, color=MUTED, line=1.18)

    # Contrôles mesurés (surface claire, accent terracotta)
    add_panel_soft(slide, 650, 536, 566, 128, radius=10)
    add_rect(slide, 650, 548, 4, 104, fill=TERRA, line=None, radius=2)
    add_text(slide, 674, 549, 518, 14, "CONTRÔLES MESURÉS  ·  AU-DELÀ DES 8 CAS", size=7.3, color=TERRA, font=MONO, bold=True)
    add_text(slide, 674, 566, 518, 88, [
        {"runs": [
            (f"{M['SYS_N']} paires stratifiées, ponctuation retirée : exactitude A ", {}),
            (M["SYS_ACC_A"], {"bold": True, "color": INK}), (", B ", {}), (M["SYS_ACC_B"], {"bold": True, "color": INK}),
            (", stabilité B ", {}), (M["SYS_STABLE_B"], {"bold": True, "color": INK}),
            (" (les 4 cas de quantité restent manuels).", {}),
        ], "line": 1.18},
        {"runs": [
            (f"{M['SEED_COUNT']} graines : écart-type macro-F1 de B ", {}),
            (M["SEED_SD_B_MATCHED"], {"bold": True, "color": INK}), (" matched, ", {}),
            (M["SEED_SD_B_MISMATCHED"], {"bold": True, "color": INK}), (" mismatched ; A déterministe (0,0000).", {}),
        ], "line": 1.18},
        {"runs": [
            ("Latence unitaire (CPU, batch 1) : médiane A ", {}),
            (M["LAT_MED_A"], {"bold": True, "color": INK}), (", B ", {}),
            (M["LAT_MED_B"], {"bold": True, "color": INK}), (f" ; p95 {M['LAT_P95_A']} / {M['LAT_P95_B']}.", {}),
        ], "line": 1.18},
    ], size=9.2, color="3B463F")
    add_footer(slide, 7, "LIMITES & ROBUSTESSE")
    add_notes(slide, 7)


def slide_8(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, PAPER)
    add_header(
        slide, "DÉMONSTRATION & CONCLUSION", 8, "Un meilleur lecteur. Pas encore un juge.",
        "Le réseau d'alignement est un meilleur lecteur ; le risque résiduel interdit encore d'en faire un juge automatique.",
    )

    # Capture de l'interface
    add_rect(slide, 64, 168, 540, 394, fill=PAPER, line=RULE, radius=4)
    pic = slide.shapes.add_picture(str(SHOT), X(64), X(168), X(540), X(394))
    pic.name = "Capture d'écran · Cas annotés 142643c"
    try:
        pic._element.nvPicPr.cNvPr.set("descr", "Capture réelle de l'interface : onglet Cas annotés, cas 142643c, probabilités comparées de A et B.")
    except Exception:
        pass
    add_rect(slide, 64, 168, 540, 394, fill=None, line=RULE, radius=4, lw=0.9)
    add_text(slide, 64, 568, 540, 16, "Capture réelle  ·  Cas annotés · 142643c, Administration, matched.",
             size=8.4, color=MUTED)

    # Trois gestes de la démonstration
    demo = [
        ("01", "Comparer", "Basculer matched / mismatched et lire les IC appariés."),
        ("02", "Relire", "Ouvrir 142643c, cliquer un mot, voir varier le score."),
        ("03", "Régler", "Déplacer le seuil, lire couverture et risque."),
    ]
    w_mini = (540 - 16) / 3
    for i, (num, title, body) in enumerate(demo):
        x = 64 + i * (w_mini + 8)
        add_panel_soft(slide, x, 592, w_mini, 58, radius=9)
        add_text(slide, x + 9, 599, 18, 12, num, size=6.7, color=TERRA, font=MONO, bold=True)
        add_text(slide, x + 26, 596, w_mini - 34, 15, title, size=8.4, color=INK, font=DISPLAY, bold=True)
        add_text(slide, x + 9, 615, w_mini - 18, 32, body, size=6.9, color=MUTED, line=1.18)

    # Trois chiffres de clôture
    stats = [
        (M["GAP_MISMATCHED"], INK, f"de macro-F1 hors genre pour B, IC 95 % {M['GAP_MISMATCHED_CI']}", "Seuil de gain réel"),
        (M["REJ_RISK_B"], TERRA, f"d'erreurs parmi les {M['REJ_COV_B']} de paires conservées par B", f"{M['REJ_ACCEPTED_B']} paires gardées sur 9 832"),
        (f"{M['GENRE_EXCL_COUNT']}/10", INK, "genres où l'intervalle de l'écart B − A exclut zéro", f"IC 99,5 % corrigé · {len(M['GENRE_TRAVERSE'])} incertains"),
    ]
    w_stat = (586 - 36) / 3
    for i, (num, col, lab, sub) in enumerate(stats):
        x = 630 + i * (w_stat + 18)
        add_hline(slide, x, 170, w_stat, RULE, 1.0)
        add_text(slide, x, 180, w_stat, 36, num, size=23.25, color=col, font=DISPLAY, bold=True)
        add_text(slide, x, 214, w_stat - 4, 36, lab, size=7.8, color=MUTED, line=1.27)
        add_text(slide, x, 251, w_stat - 4, 15, sub, size=6.9, color=MUTED_2)

    # Carte méthode 4R (surface claire)
    add_panel_soft(slide, 630, 270, 586, 172, radius=12)
    add_text(slide, 646, 282, 84, 14, "MÉTHODE  ·  4R", size=6.9, color=TERRA, font=MONO, bold=True)
    add_text(slide, 722, 280, 478, 18, "Ce que la présentation a démontré", size=10.9, color=INK,
             font=DISPLAY, bold=True)
    r4 = [
        ("R", "RÉSULTAT", f"Un gain réel hors genre : {M['GAP_MISMATCHED']}, IC {M['GAP_MISMATCHED_CI']}." ),
        ("R", "RÉPARTITION", f"{M['GENRE_EXCL_WORD'].capitalize()} genres gagnent, {M['GENRE_REST_WORD']} restent incertains ; {M['PAIRED_NEITHER']} paires fausses pour A et B."),
        ("R", "RÉGLAGE", f"Calibrer et geler sur la calibration avant d'évaluer ; {M['REJ_COV_B']} de couverture."),
        ("R", "RELECTURE", f"{M['REJ_RISK_B']} d'erreurs résiduelles : le seuil alerte, l'humain décide."),
    ]
    for i, (letter, name, desc) in enumerate(r4):
        col = i % 2
        row = i // 2
        x = 646 + col * 287
        y = 311 + row * 45
        add_text(slide, x, y - 1, 18, 24, letter, size=15.0, color=TERRA, font=DISPLAY, bold=True)
        add_text(slide, x + 22, y, 245, 13, name, size=8.5, color=INK, font=DISPLAY, bold=True)
        add_text(slide, x + 22, y + 13, 245, 36, desc, size=7.4, color=MUTED, line=1.14)

    # Prochaines étapes
    add_text(slide, 630, 454, 586, 14, "PROCHAINES ÉTAPES", size=7.4, color=TERRA, font=MONO, bold=True)
    add_text(slide, 630, 468, 586, 56, [
        {"runs": [("Valider sur de vrais dossiers éditoriaux", {"bold": True, "color": INK}),
                  (", avec un coût d'erreur fixé par les utilisateurs.", {})], "line": 1.2},
        {"runs": [("Étendre les contrôles systématiques", {"bold": True, "color": INK}),
                  (" aux quatre cas de quantité et à d'autres genres.", {})], "line": 1.2},
        {"runs": [("Réserver le test officiel MultiNLI", {"bold": True, "color": INK}),
                  (" à une évaluation finale unique.", {})], "line": 1.2},
    ], size=8.5, color=MUTED)
    add_text(slide, 630, 522, 586, 16,
             "Limites : validations officielles seulement, coût éditorial non fixé par MultiNLI, 8 cas artisanaux, aucun test officiel.",
             size=6.9, color=MUTED_2)

    # Merci
    add_hline(slide, 630, 548, 586, RULE, 1.0)
    add_text(slide, 630, 558, 240, 40, "Merci.", size=27.0, color=INK, font=DISPLAY, bold=True)
    add_text(slide, 946, 576, 270, 18, "Questions & discussion · B01 Groupe 2", size=8.55, color=TERRA,
             align=PP_ALIGN.RIGHT)
    add_footer(slide, 8, "FIN")
    add_notes(slide, 8)
