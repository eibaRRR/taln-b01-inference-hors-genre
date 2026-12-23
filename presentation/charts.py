# -*- coding: utf-8 -*-
"""Graphiques SVG de la présentation B01 · Groupe 2.

Toutes les valeurs sont lues dans evaluation/results.json afin d'éviter
toute divergence entre le rapport, les figures et les diapositives.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = json.loads((ROOT / "evaluation" / "results.json").read_text(encoding="utf-8"))
DIAGNOSTICS = json.loads((ROOT / "evaluation" / "report_diagnostics.json").read_text(encoding="utf-8"))

# Écarts par genre : calculés depuis RESULTS (B − A par genre), jamais recopiés.
def _genre_delta(split, key):
    g = RESULTS["splits"][split]["genres"][key]["models"]
    return g["alignment"] - g["linear"]


FR_COUNT_WORDS = ["Zéro", "Un", "Deux", "Trois", "Quatre", "Cinq",
                  "Six", "Sept", "Huit", "Neuf", "Dix"]

INK = "#14201C"
MUTED = "#5B6761"
MUTED_2 = "#7C867F"
RULE = "#DED8CC"
BLUE = "#1F46B8"
TERRA = "#B33B1F"
PAPER = "#FFFFFF"
SOFT = "#FAF8F2"


def f(v: float, dec: int = 3) -> str:
    return f"{v:.{dec}f}".replace(".", ",")


def signed(v: float, dec: int = 3) -> str:
    sign = "+" if v >= 0 else "\u2212"
    return f"{sign}{abs(v):.{dec}f}".replace(".", ",")


def esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def svg_global() -> str:
    """Macro-F1 A vs B sur matched et mismatched, avec IC appariés."""
    A, B = "linear", "alignment"
    matched = RESULTS["splits"]["validation_matched"]
    mismatched = RESULTS["splits"]["validation_mismatched"]
    xmin, xmax = 0.57, 0.635
    x0, x1 = 118, 648
    y_top, y_bot = 48, 340

    def X(v: float) -> float:
        return x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)

    p: list[str] = []
    p.append('<svg class="chart-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 420" width="680" height="420" role="img" aria-label="Macro-F1 des modèles A et B sur matched et mismatched">')
    # Légende
    p.append(f'<circle cx="10" cy="15" r="5" fill="{BLUE}"/><text x="22" y="19" class="svg-label">A · TF-IDF + logistique</text>')
    p.append(f'<circle cx="250" cy="15" r="5" fill="{TERRA}"/><text x="262" y="19" class="svg-label">B · alignement neuronal</text>')
    p.append(f'<line x1="486" y1="15" x2="508" y2="15" stroke="{MUTED}" stroke-width="4" stroke-linecap="round" opacity=".55"/><text x="516" y="19" class="svg-label">IC 95 % apparié</text>')

    # Grille + axe X
    for tick in (0.58, 0.60, 0.62):
        xt = X(tick)
        p.append(f'<line x1="{xt:.1f}" y1="{y_top}" x2="{xt:.1f}" y2="{y_bot}" stroke="{RULE}" stroke-width="1" opacity=".8"/>')
        p.append(f'<text x="{xt:.1f}" y="364" class="svg-sub" text-anchor="middle">{f(tick, 2)}</text>')
    p.append(f'<line x1="{x0}" y1="{y_bot}" x2="{x1}" y2="{y_bot}" stroke="{INK}" stroke-width="1.2" opacity=".55"/>')

    rows = [
        (matched, "MATCHED", "genres vus", 126),
        (mismatched, "MISMATCHED", "genres jamais vus", 258),
    ]
    for data, title, subtitle, yc in rows:
        p.append(f'<text x="0" y="{yc - 3}" class="svg-rowtitle">{title}</text>')
        p.append(f'<text x="0" y="{yc + 15}" class="svg-sub">{subtitle}</text>')
        p.append(f'<line x1="{x0}" y1="{yc}" x2="{x1}" y2="{yc}" stroke="{RULE}" stroke-width="1" stroke-dasharray="2 5" opacity=".8"/>')
        a_val = data["models"][A]["macroF1"]
        b_val = data["models"][B]["macroF1"]
        a_lo, a_hi = data["intervals"]["models"][A]
        b_lo, b_hi = data["intervals"]["models"][B]
        # Connecteur A -> B
        p.append(f'<line x1="{X(a_val):.1f}" y1="{yc}" x2="{X(b_val):.1f}" y2="{yc}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="3 4" opacity=".5"/>')
        for (lo, hi, val, col) in ((a_lo, a_hi, a_val, BLUE), (b_lo, b_hi, b_val, TERRA)):
            p.append(f'<line x1="{X(lo):.1f}" y1="{yc}" x2="{X(hi):.1f}" y2="{yc}" stroke="{col}" stroke-width="6" stroke-linecap="round" opacity=".38"/>')
            p.append(f'<line x1="{X(lo):.1f}" y1="{yc}" x2="{X(hi):.1f}" y2="{yc}" stroke="{col}" stroke-width="2" stroke-linecap="round" opacity=".85"/>')
            p.append(f'<circle cx="{X(val):.1f}" cy="{yc}" r="7.5" fill="{col}" stroke="{PAPER}" stroke-width="2.5"/>')
            p.append(f'<text x="{X(val):.1f}" y="{yc - 17}" class="svg-val" text-anchor="middle" fill="{col}">{f(val)}</text>')
        delta = data["intervals"]["delta"]
        gap = b_val - a_val
        px, py, pw, ph = 558, yc - 34, 90, 24
        p.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{SOFT}" stroke="{RULE}" stroke-width="1"/>')
        p.append(f'<text x="{px + pw / 2}" y="{py + 16.5}" class="svg-pill" text-anchor="middle" fill="{TERRA}">Δ {signed(gap)}</text>')

    p.append(f'<text x="0" y="396" class="svg-foot">Barre épaisse : IC 95 % apparié (1 000 bootstraps groupés par prémisse)</text>')
    p.append(f'<text x="680" y="396" class="svg-foot" text-anchor="end">Macro-F1 · échelle zoomée</text>')
    p.append("</svg>")
    return "\n".join(p)


def svg_genres() -> str:
    """Forest plot de l'écart B − A et de son IC 99,5 % corrigé par genre (Bonferroni)."""
    A, B = "linear", "alignment"
    labels = {
        "fiction": "Fiction", "government": "Administration", "slate": "Presse Slate",
        "telephone": "Téléphone", "travel": "Guide de voyage",
        "facetoface": "Face à face", "letters": "Lettres", "nineeleven": "11-Septembre",
        "oup": "Ouvrages OUP", "verbatim": "Revue Verbatim",
    }
    groups = [
        ("GENRES VUS · MATCHED", "validation_matched", ["fiction", "telephone", "government", "slate", "travel"]),
        ("GENRES JAMAIS VUS · MISMATCHED", "validation_mismatched", ["facetoface", "letters", "nineeleven", "oup", "verbatim"]),
    ]
    dmin, dmax = -0.035, 0.10
    xl, xr = 178, 650

    def X(v: float) -> float:
        return xl + (v - dmin) / (dmax - dmin) * (xr - xl)

    y_axis = 400
    p: list[str] = []
    p.append('<svg class="chart-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 470" width="760" height="470" role="img" aria-label="Écart de macro-F1 entre B et A par genre avec intervalles de confiance">')
    # Légende
    p.append(f'<circle cx="10" cy="13" r="5.5" fill="{TERRA}"/><text x="22" y="17" class="svg-label">IC 99,5 % exclut zéro</text>')
    p.append(f'<circle cx="168" cy="13" r="5" fill="{PAPER}" stroke="{MUTED_2}" stroke-width="2"/><text x="180" y="17" class="svg-label">IC 99,5 % traverse zéro</text>')
    p.append(f'<text x="760" y="17" class="svg-foot" text-anchor="end">Écart B − A de macro-F1 · IC corrigés</text>')

    # Grille verticale
    for tick in (0.0, 0.03, 0.06, 0.09):
        xt = X(tick)
        if tick != 0.0:
            p.append(f'<line x1="{xt:.1f}" y1="34" x2="{xt:.1f}" y2="{y_axis}" stroke="{RULE}" stroke-width="1" opacity=".8"/>')
        p.append(f'<text x="{xt:.1f}" y="421" class="svg-sub" text-anchor="middle">{signed(tick, 2) if tick else "0"}</text>')
    p.append(f'<line x1="{X(0):.1f}" y1="34" x2="{X(0):.1f}" y2="{y_axis}" stroke="{INK}" stroke-width="1.5" opacity=".85"/>')
    p.append(f'<line x1="{xl}" y1="{y_axis}" x2="{xr}" y2="{y_axis}" stroke="{INK}" stroke-width="1" opacity=".35"/>')

    row_y = 72
    step = 31
    for gi, (gt, split, keys) in enumerate(groups):
        if gi == 1:
            row_y = 254
        y_head = 48 if gi == 0 else 230
        p.append(f'<text x="0" y="{y_head}" class="svg-group">{gt}</text>')
        data = RESULTS["splits"][split]["genres"]
        bonferroni = DIAGNOSTICS[split]["genresBonferroni"]
        for i, key in enumerate(keys):
            g = data[key]
            delta = _genre_delta(split, key)
            lo, hi = bonferroni[key]["delta"]
            sig = lo > 0 or hi < 0
            col = TERRA if sig else MUTED_2
            yc = row_y + i * step
            p.append(f'<text x="4" y="{yc + 4.5}" class="svg-label">{esc(labels[key])}</text>')
            p.append(f'<line x1="{X(lo):.1f}" y1="{yc}" x2="{X(hi):.1f}" y2="{yc}" stroke="{col}" stroke-width="3.2" stroke-linecap="round" opacity="{0.95 if sig else 0.78}"/>')
            if sig:
                p.append(f'<circle cx="{X(delta):.1f}" cy="{yc}" r="5.6" fill="{TERRA}" stroke="{PAPER}" stroke-width="1.8"/>')
            else:
                p.append(f'<circle cx="{X(delta):.1f}" cy="{yc}" r="5.2" fill="{PAPER}" stroke="{MUTED_2}" stroke-width="2"/>')
            p.append(f'<text x="752" y="{yc + 4.5}" class="svg-val" text-anchor="end" fill="{TERRA if sig else MUTED}">{signed(delta)}</text>')
    p.append('<text x="0" y="447" class="svg-foot">IC 99,5 % corrigés pour 10 comparaisons (Bonferroni).</text>')
    _excl = sum(1 for sp in ("validation_matched", "validation_mismatched")
                for vals in DIAGNOSTICS[sp]["genresBonferroni"].values()
                if vals["delta"][0] > 0 or vals["delta"][1] < 0)
    p.append(f'<text x="0" y="462" class="svg-foot">{FR_COUNT_WORDS[_excl]} intervalles excluent zéro ; '
             f'{FR_COUNT_WORDS[10 - _excl].lower()} traversent zéro.</text>')
    p.append("</svg>")
    return "\n".join(p)


def svg_rejet() -> str:
    """Courbes risque-couverture sur mismatched + seuils gelés."""
    A, B = "linear", "alignment"
    data = RESULTS["splits"]["validation_mismatched"]["models"]
    x0, x1 = 66, 648
    yt, yb = 56, 350

    def X(cov: float) -> float:
        return x0 + cov * (x1 - x0)

    def Y(risk: float) -> float:
        return yb - (risk / 0.5) * (yb - yt)

    p: list[str] = []
    p.append('<svg class="chart-svg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 420" width="680" height="420" role="img" aria-label="Courbes risque-couverture des modèles A et B sur mismatched">')
    # Légende
    p.append(f'<circle cx="10" cy="15" r="5" fill="{BLUE}"/><text x="22" y="19" class="svg-label">A · TF-IDF + logistique</text>')
    p.append(f'<circle cx="240" cy="15" r="5" fill="{TERRA}"/><text x="252" y="19" class="svg-label">B · alignement neuronal</text>')
    p.append(f'<line x1="470" y1="15" x2="492" y2="15" stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="3 3"/><text x="500" y="19" class="svg-label">cible 80 %</text>')

    # Grille
    for i in range(6):
        risk = i * 0.1
        yy = Y(risk)
        p.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{RULE}" stroke-width="1" opacity=".8"/>')
        p.append(f'<text x="{x0 - 10}" y="{yy + 4:.1f}" class="svg-sub" text-anchor="end">{int(round(risk * 100))} %</text>')
    for cov in (0.0, 0.25, 0.5, 0.75, 1.0):
        xx = X(cov)
        p.append(f'<line x1="{xx:.1f}" y1="{yt}" x2="{xx:.1f}" y2="{yb}" stroke="{RULE}" stroke-width="1" opacity=".65"/>')
        p.append(f'<text x="{xx:.1f}" y="372" class="svg-sub" text-anchor="middle">{int(cov * 100)} %</text>')
    p.append(f'<line x1="{x0}" y1="{yb}" x2="{x1}" y2="{yb}" stroke="{INK}" stroke-width="1.2" opacity=".6"/>')

    # Cible 80 %
    p.append(f'<line x1="{X(0.8):.1f}" y1="{yt - 4}" x2="{X(0.8):.1f}" y2="{yb}" stroke="{MUTED}" stroke-width="1.3" stroke-dasharray="4 4" opacity=".8"/>')
    p.append(f'<text x="{X(0.8) + 6:.1f}" y="49" class="svg-foot">couverture cible 80 %</text>')

    # Courbes
    for key, col in ((A, BLUE), (B, TERRA)):
        pts = data[key]["curve"]["points"]
        coords = " ".join(f"{X(pt['coverage']):.1f},{Y(pt['risk']):.1f}" for pt in pts)
        p.append(f'<polyline points="{coords}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')

    # Points de fonctionnement gelés
    rej_a = data[A]["rejection"]
    rej_b = data[B]["rejection"]
    pa = (X(rej_a["coverage"]), Y(rej_a["risk"]))
    pb = (X(rej_b["coverage"]), Y(rej_b["risk"]))
    for (xx, yy), col in ((pa, BLUE), (pb, TERRA)):
        p.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="8.5" fill="{PAPER}"/>')
        p.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="5.5" fill="{col}"/>')
    # Appel de lecture : seuils gelés (placé dans la zone libre en haut à gauche)
    p.append(f'<rect x="88" y="68" width="342" height="62" rx="8" fill="{SOFT}" stroke="{RULE}" stroke-width="1"/>')
    p.append(f'<circle cx="103" cy="85" r="4.5" fill="{BLUE}"/>')
    p.append(f'<text x="114" y="89" class="svg-foot" fill="#1E2B25" font-weight="600">A&nbsp;· seuil gelé : {f(rej_a["coverage"] * 100, 1)}&nbsp;% couvert, {f(rej_a["risk"] * 100, 1)}&nbsp;% de risque</text>')
    p.append(f'<circle cx="103" cy="108" r="4.5" fill="{TERRA}"/>')
    p.append(f'<text x="114" y="112" class="svg-foot" fill="#1E2B25" font-weight="600">B&nbsp;· seuil gelé : {f(rej_b["coverage"] * 100, 1)}&nbsp;% couvert, {f(rej_b["risk"] * 100, 1)}&nbsp;% de risque</text>')

    # Titres des axes
    p.append('<text x="357" y="397" class="svg-axis" text-anchor="middle">Couverture (paires conservées)</text>')
    p.append('<text transform="translate(17,203) rotate(-90)" class="svg-axis" text-anchor="middle">Risque d\'erreur</text>')
    p.append("</svg>")
    return "\n".join(p)




if __name__ == "__main__":
    # Test rapide : longueurs des SVG
    for name, fn in (("global", svg_global), ("genres", svg_genres), ("rejet", svg_rejet)):
        print(name, len(fn()))
