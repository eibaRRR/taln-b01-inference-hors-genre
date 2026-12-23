# -*- coding: utf-8 -*-
"""Contrôle qualité du PPTX : 8 diapositives, fond blanc, notes, cadres, débordements estimés."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import ImageFont
from pptx import Presentation
from pptx.enum.dml import MSO_FILL

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pptx_helpers import BODY, FONT_FILES  # noqa: E402
from metrics_text import M  # noqa: E402

DECK = HERE / "B01_Groupe2_Inference_Hors_Genre.pptx"
DPI = 96
EXPECTED_SLIDES = 8


def main() -> None:
    prs = Presentation(str(DECK))
    n = len(prs.slides)
    flag = "OK" if n == EXPECTED_SLIDES else f"ATTENDU {EXPECTED_SLIDES}"
    print(f"Diapositives : {n} ({flag})  ·  format {prs.slide_width / 914400:.3f} × {prs.slide_height / 914400:.1f} in")
    meta_issues: list[tuple] = []
    if n != EXPECTED_SLIDES:
        meta_issues.append((0, "NOMBRE", n, EXPECTED_SLIDES))
    overflow_issues: list[tuple] = []
    out_of_bounds: list[tuple] = []
    non_white: list[int] = []
    corpus_parts: list[str] = []
    for si, slide in enumerate(prs.slides, 1):
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        corpus_parts.append(notes)
        if len(notes) < 100:
            meta_issues.append((si, "NOTES", len(notes)))
        bg = slide.background.fill
        try:
            is_white = bg.type == MSO_FILL.SOLID and str(bg.fore_color.rgb).upper() == "FFFFFF"
        except Exception:
            is_white = False
        if not is_white:
            non_white.append(si)
        for sh in slide.shapes:
            if sh.left < 0 or sh.top < 0 or sh.left + sh.width > prs.slide_width + 2000 or sh.top + sh.height > prs.slide_height + 2000:
                out_of_bounds.append((si, sh.name, round(sh.left / 914400 * 96), round(sh.top / 914400 * 96),
                                      round(sh.width / 914400 * 96), round(sh.height / 914400 * 96)))
            if not sh.has_text_frame:
                continue
            tf = sh.text_frame
            if not tf.text.strip():
                continue
            corpus_parts.append(tf.text)
            w_px = sh.width / 914400 * DPI
            h_px = sh.height / 914400 * DPI
            left_px = sh.left / 914400 * DPI
            top_px = sh.top / 914400 * DPI
            inner_w = w_px - (tf.margin_left + tf.margin_right) / 914400 * DPI
            total_h = 0.0
            for p in tf.paragraphs:
                runs = []
                for r in p.runs:
                    sz = r.font.size.pt if r.font.size else 12
                    fn = r.font.name or BODY
                    bold = bool(r.font.bold)
                    key = fn + ("|b" if bold else "")
                    path = FONT_FILES.get(key, FONT_FILES.get(fn, FONT_FILES[BODY]))
                    px = max(1, round(sz * 4 / 3))
                    font = ImageFont.truetype(path, px)
                    runs.append((r.text, font, sz, px))
                if not runs:
                    total_h += 4
                    continue
                max_px = max(r[3] for r in runs)
                tokens = []
                for text, font, sz, px in runs:
                    for part in re.split(r"(\s+)", text):
                        if part:
                            tokens.append((part, font.getlength(part), px))
                lines, line_w = 1, 0.0
                for tok, tw, px in tokens:
                    if tok.isspace():
                        if line_w > 0:
                            line_w += tw * 0.5
                        continue
                    if line_w > 0 and line_w + tw > inner_w + 1:
                        lines += 1
                        line_w = tw
                    else:
                        line_w += tw
                ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.0
                total_h += lines * max_px * ls
                if p.space_before is not None:
                    total_h += p.space_before.pt * 4 / 3
                if p.space_after is not None:
                    total_h += p.space_after.pt * 4 / 3
            if total_h > h_px + 3.5 and top_px < 700:
                overflow_issues.append((si, round(left_px), round(top_px), round(w_px), round(h_px), round(total_h, 1),
                                        tf.text[:84].replace("\n", " / ")))
    # Assertions de valeurs canoniques (source unique : metrics_text.M,
    # dérivé des JSON d'évaluation). Un deck périmé doit échouer ici.
    corpus = " ".join(corpus_parts).replace(" ", " ")
    required = [M["A_MATCHED"], M["B_MATCHED"], M["A_MISMATCHED"], M["B_MISMATCHED"],
                M["GAP_MATCHED"], M["GAP_MISMATCHED"], M["GAP_MATCHED_CI"], M["GAP_MISMATCHED_CI"],
                M["REJ_COV_B"], M["REJ_RISK_B"], "Bonferroni"]
    missing = [s for s in required if s.replace(" ", " ") not in corpus]
    stale = [s for s in ("0,5849", "0,5956", "+0,033", "+0,022") if s in corpus]
    genre_counts = {int(x) for x in re.findall(r"(\d+)\s*/\s*10", corpus)}
    genre_ok = M["GENRE_EXCL_COUNT"] in genre_counts or \
        f"{M['GENRE_EXCL_WORD']} genres sur dix" in corpus.lower()
    value_issues = [f"absent: {s}" for s in missing] + [f"périmé: {s}" for s in stale]
    if not genre_ok:
        value_issues.append(f"compte genres Bonferroni attendu {M['GENRE_EXCL_COUNT']}/10")
    print("Valeurs canoniques :", value_issues or "OK")
    print("Fonds non blancs :", non_white or "aucun")
    print("Hors cadre :", out_of_bounds or "aucun")
    print("Alertes de débordement :", len(overflow_issues))
    for it in overflow_issues:
        print("  slide %d @(%d,%d) boîte %dx%d → %.1f px :: %s" % it)
    for it in meta_issues:
        print("  méta :", it)
    if meta_issues or out_of_bounds or non_white or overflow_issues or value_issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
