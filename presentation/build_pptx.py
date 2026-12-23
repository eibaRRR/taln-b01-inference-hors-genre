# -*- coding: utf-8 -*-
"""Assemble le fichier PowerPoint éditable B01 · Groupe 2 (8 diapositives, thème blanc).

Prérequis : python -X utf8 presentation/build_deck.py (pour les PNG des graphiques).
Usage : python -X utf8 presentation/build_pptx.py
"""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from pptx_slides_a import slide_1, slide_2, slide_3, slide_4
from pptx_slides_b import slide_5, slide_6, slide_7, slide_8

HERE = Path(__file__).resolve().parent
OUT = HERE / "B01_Groupe2_Inference_Hors_Genre.pptx"


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    for fn in (slide_1, slide_2, slide_3, slide_4, slide_5, slide_6, slide_7, slide_8):
        fn(prs)
    cp = prs.core_properties
    cp.title = "Inférence hors genre · B01 Groupe 2"
    cp.subject = "Une conclusion tient-elle encore quand le texte change ? Comparaison de deux architectures sur MultiNLI."
    cp.author = "B01 · Groupe 2"
    cp.keywords = "TALN, MultiNLI, inférence hors genre, calibration, rejet, relecture éditoriale"
    cp.comments = "Diaporama 8 diapositives, thème blanc, notes orateur incluses. Graphiques et captures issus de evaluation/results.json."
    prs.save(str(OUT))
    print(f"[pptx] {OUT.name} · {len(prs.slides)} diapositives, {OUT.stat().st_size:,} octets")


if __name__ == "__main__":
    main()
