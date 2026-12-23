# -*- coding: utf-8 -*-
"""Génère les calques SVG des figures depuis les JSON canoniques du projet."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = HERE / "src"
RESULTS = ROOT / "evaluation" / "results.json"
DIAGNOSTICS = ROOT / "evaluation" / "report_diagnostics.json"

INK = "#17251F"
MUTED = "#4C5D54"
ACCENT = "#2D6B4F"
LINE = "#C9C2B3"
GRID = "#E3DDCF"
GRAY = "#8E887A"

GENRE_ORDER = {
    "validation_matched": ["fiction", "government", "slate", "telephone", "travel"],
    "validation_mismatched": ["facetoface", "letters", "nineeleven", "oup", "verbatim"],
}


def fmt(value: float) -> str:
    return f"{value:.3f}"


def forest_svg() -> str:
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    diag = json.loads(DIAGNOSTICS.read_text(encoding="utf-8"))
    xmin, xmax = -0.03, 0.10
    parts = ['<svg class="art" data-plot="forest" viewBox="0 0 1920 1080" aria-hidden="true">']

    panels = {
        "validation_matched": (478, 928),
        "validation_mismatched": (1342, 1792),
    }
    centers = [382, 444, 506, 568, 630]
    for split, (x0, x1) in panels.items():
        scale = (x1 - x0) / (xmax - xmin)

        def xpos(value: float) -> float:
            return x0 + (value - xmin) * scale

        zero = xpos(0.0)
        parts.append(f'<line x1="{zero:.1f}" y1="334" x2="{zero:.1f}" y2="666" stroke="{MUTED}" stroke-width="3" stroke-dasharray="8 10"/>')
        parts.append(f'<line x1="{x0}" y1="678" x2="{x1}" y2="678" stroke="{LINE}" stroke-width="3"/>')
        for tick in (0.0, 0.04, 0.08):
            xt = xpos(tick)
            parts.append(f'<line x1="{xt:.1f}" y1="678" x2="{xt:.1f}" y2="687" stroke="{LINE}" stroke-width="3"/>')
        for genre, cy in zip(GENRE_ORDER[split], centers):
            lo, hi = diag[split]["genresBonferroni"][genre]["delta"]
            mean = (
                results["splits"][split]["genres"][genre]["models"]["alignment"]
                - results["splits"][split]["genres"][genre]["models"]["linear"]
            )
            significant = lo > 0
            color = ACCENT if significant else GRAY
            parts.append(
                f'<line x1="{xpos(lo):.1f}" y1="{cy}" x2="{xpos(hi):.1f}" y2="{cy}" '
                f'stroke="{color}" stroke-width="7" stroke-linecap="round"/>'
            )
            parts.append(f'<circle cx="{xpos(mean):.1f}" cy="{cy}" r="14" fill="{color}"/>')

    # Légende
    parts.append(f'<circle cx="650" cy="792" r="10" fill="{ACCENT}"/>')
    parts.append(f'<circle cx="1024" cy="792" r="10" fill="{GRAY}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def rejet_svg() -> str:
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    split = results["splits"]["validation_mismatched"]
    x0, x1 = 260.0, 1180.0
    y0, y1 = 330.0, 760.0
    risk_max = 0.45

    def px(cov: float) -> float:
        return x0 + cov * (x1 - x0)

    def py(risk: float) -> float:
        return y1 - risk / risk_max * (y1 - y0)

    parts = ['<svg class="art" data-plot="rejet" viewBox="0 0 1920 1080" aria-hidden="true">']
    # Grille
    for risk in (0.1, 0.2, 0.3, 0.4):
        yy = py(risk)
        parts.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="2"/>')
    for cov in (0.25, 0.5, 0.75, 1.0):
        xx = px(cov)
        parts.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" stroke="{GRID}" stroke-width="2"/>')
    # Axes
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{INK}" stroke-width="4"/>')
    parts.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{INK}" stroke-width="4"/>')
    # Cible 80 %
    xt = px(0.8)
    parts.append(f'<line x1="{xt:.1f}" y1="{y0}" x2="{xt:.1f}" y2="{y1}" stroke="{MUTED}" stroke-width="3" stroke-dasharray="6 10"/>')

    def curve_path(points: list[dict]) -> str:
        coords = [f"{px(p['coverage']):.1f},{py(p['risk']):.1f}" for p in points]
        return "M " + " L ".join(coords)

    # Courbes A (pointillés) puis B (trait plein)
    parts.append(
        f'<path d="{curve_path(split["models"]["linear"]["curve"]["points"])}" fill="none" '
        f'stroke="{GRAY}" stroke-width="5" stroke-dasharray="14 9" stroke-linejoin="round" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="{curve_path(split["models"]["alignment"]["curve"]["points"])}" fill="none" '
        f'stroke="{ACCENT}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
    )
    # Points au seuil gelé
    for mk, color, radius in (("linear", GRAY, 12), ("alignment", ACCENT, 15)):
        rej = split["models"][mk]["rejection"]
        cx, cy = px(rej["coverage"]), py(rej["risk"])
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius}" fill="{color}" stroke="#F6F1E7" stroke-width="4"/>'
        )
    # Légende
    parts.append(f'<line x1="300" y1="366" x2="360" y2="366" stroke="{GRAY}" stroke-width="5" stroke-dasharray="14 9"/>')
    parts.append(f'<line x1="650" y1="366" x2="710" y2="366" stroke="{ACCENT}" stroke-width="7"/>')
    # Petit entonnoir
    cx = 1362
    parts.append(f'<ellipse cx="{cx}" cy="264" rx="68" ry="12" fill="#F6F1E7" stroke="{INK}" stroke-width="5"/>')
    parts.append(
        f'<path d="M {cx - 60} 266 C {cx - 46} 290 {cx - 26} 310 {cx - 16} 324 L {cx - 16} 346 '
        f'Q {cx} 352 {cx + 16} 346 L {cx + 16} 324 C {cx + 26} 310 {cx + 46} 290 {cx + 60} 266 Z" '
        f'fill="#EBE5D8" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    )
    for i in range(4):
        parts.append(f'<circle cx="{cx - 30 + i * 20}" cy="256" r="4.5" fill="{INK}"/>')
    parts.append(f'<circle cx="{cx - 7}" cy="368" r="6" fill="{ACCENT}"/>')
    parts.append(f'<circle cx="{cx + 11}" cy="376" r="5" fill="{ACCENT}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def generate() -> None:
    SRC.mkdir(parents=True, exist_ok=True)
    (SRC / "gen_forest.svg").write_text(forest_svg(), encoding="utf-8")
    (SRC / "gen_rejet.svg").write_text(rejet_svg(), encoding="utf-8")


if __name__ == "__main__":
    generate()
    print("SVG générés : src/gen_forest.svg, src/gen_rejet.svg")
