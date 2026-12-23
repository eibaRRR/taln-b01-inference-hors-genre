# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 5 : captures d'ecran des resultats.

Les journaux d'execution (logs/<run_id>/*.log) sont rendus en images de type
terminal, afin que le rapport papier contienne la trace exacte de ce qui a
ete execute. Aucun chiffre n'est ressaisi a la main.

Usage   : python 05_captures.py [run_id]
Entrees : logs/<run_id>/*.log   (par defaut : la derniere execution)
Sorties : figures/capture_*.png + figures/captures_manifest.json
"""
import json
import os
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont

FIG = "figures"
FONT = r"C:\Windows\Fonts\consola.ttf"
FONT_BOLD = r"C:\Windows\Fonts\consolab.ttf"
BG = (24, 26, 31)
FG = (220, 223, 228)
TITLE_BG = (44, 48, 56)
ACCENT = (122, 162, 247)
WIDTH_CHARS = 108
LINE_H = 17
PAD = 16


def latest_run():
    runs = sorted(d for d in os.listdir("logs")
                  if os.path.isdir(os.path.join("logs", d)))
    if not runs:
        raise SystemExit("Aucun journal dans logs/ : lancer run_all.py d'abord.")
    return runs[-1]


def read_log(run_id, name):
    path = os.path.join("logs", run_id, name)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def section(text, start, end):
    """Extrait une section du journal : reperes uniques, sinon rien.
    Une capture absente vaut mieux qune capture qui melange deux sections."""
    i = text.find(start)
    j = text.find(end)
    if i < 0 or j < i:
        return ""
    return text[i:j]


def render(text, path, title, max_lines=70):
    lines = []
    for raw in text.splitlines():
        raw = raw.rstrip()
        if not raw:
            lines.append("")
            continue
        wrapped = textwrap.wrap(raw, WIDTH_CHARS, replace_whitespace=False,
                                drop_whitespace=False) or [""]
        lines.extend(wrapped)
    omitted = 0
    if len(lines) > max_lines:
        omitted = len(lines) - max_lines
        lines = lines[:max_lines]
        lines.append(f"... ({omitted} lignes omises, journal complet dans logs/)")

    font = ImageFont.truetype(FONT, 14)
    font_b = ImageFont.truetype(FONT_BOLD, 14)
    w = int(font.getlength("M" * WIDTH_CHARS)) + 2 * PAD
    h = len(lines) * LINE_H + 2 * PAD + 30
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, 28], fill=TITLE_BG)
    for i, col in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        d.ellipse([10 + i * 18, 9, 22 + i * 18, 21], fill=col)
    d.text((70, 6), title, font=font_b, fill=FG)
    y = 28 + PAD
    for ln in lines:
        color = ACCENT if ln.startswith("###") or ln.startswith("===") else FG
        d.text((PAD, y), ln, font=font, fill=color)
        y += LINE_H
    os.makedirs(FIG, exist_ok=True)
    img.save(path)
    return {"fichier": path, "titre": title, "lignes": len(lines),
            "lignes_omises": omitted}


def main():
    run_id = sys.argv[1] if len(sys.argv) > 1 else latest_run()
    print(f"Captures depuis logs/{run_id}/")
    e = read_log(run_id, "01_exploration.log")
    p = read_log(run_id, "02_preprocess.log")
    m = read_log(run_id, "03_compare_variants.log")
    f = read_log(run_id, "04_figures.log")

    # jupes : hauteur de chaque image en fraction de sa largeur. Sept captures
    # completes pousseraient le rapport au-dela de la limite de pages, on
    # coupe donc la fin de la section la plus longue (limite explicite).
    jobs = [
        (section(e, "2. GENRES, LABELS ET LONGUEURS", "3. LES 5 ENTREES"),
         "capture_01_genres_labels.png",
         "01_exploration.py — genres, labels, longueurs, qualite", 46),
        (section(e, "3. LES 5 ENTREES", "4. RESERVE"),
         "capture_02_cinq_exemples.png",
         "01_exploration.py — les 5 entrees examinees", 40),
        (section(p, "VARIANTE v1_minimal", "AVANT / APRES SUR LES 5"),
         "capture_03_pretraitement.png",
         "02_preprocess.py — avant / apres, V1 vs V2", 44),
        (section(p, "AVANT / APRES SUR LES 5", "EFFET DE V2 SUR LES EXEMPLES"),
         "capture_04_avant_apres_exemples.png",
         "02_preprocess.py — avant / apres sur les 5 exemples", 44),
        (section(m, "SONDE SANS ENTRAINEMENT", "### v2_agressif"),
         "capture_05_metriques_v1.png",
         "03_compare_variants.py — metriques V1 (IC 95 % bootstrap)", 58),
        (section(m, "### Ecart matched", "### Effet du pretraitement"),
         "capture_06_ecart_et_5_exemples.png",
         "03_compare_variants.py — ecart de domaine et 5 exemples", 64),
        (f, "capture_07_figures.png", "04_figures.py — figures generees", 20),
    ]

    manifest = []
    for text, name, title, max_lines in jobs:
        if not text.strip():
            print(f"  [ignore] {name} : section absente du journal")
            continue
        info = render(text, os.path.join(FIG, name), f"{title}  |  run {run_id}",
                      max_lines=max_lines)
        info["source"] = f"logs/{run_id}/"
        manifest.append(info)
        print(f"  {info['fichier']}  ({info['lignes']} lignes)")

    with open(os.path.join(FIG, "captures_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump({"run_id": run_id, "captures": manifest}, fh,
                  ensure_ascii=False, indent=2)
    print(f">> {len(manifest)} captures ecrites")


if __name__ == "__main__":
    main()
