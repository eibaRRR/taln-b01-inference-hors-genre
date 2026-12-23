# -*- coding: utf-8 -*-
"""Helpers de mise en page PowerPoint (coordonnées en pixels 1280×720, thème blanc)."""
from __future__ import annotations

from pathlib import Path

from PIL import ImageFont
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

from content import SLIDES

# Palette · thème blanc (identique au CSS du diaporama HTML)
INK = "14201C"
PAPER = "FFFFFF"
SOFT = "FAF8F2"
RULE = "DED8CC"
RULE_2 = "ECE7DD"
MUTED = "58645E"
MUTED_2 = "7C867F"
SUBTEXT = "4F5D57"
BLUE = "1F46B8"
BLUE_SOFT = "EEF3FF"
BLUE_LINE = "C9D7F8"
BLUE_BAR = "5B7CE6"
TERRA = "B33B1F"
TERRA_SOFT = "FBEEE9"
TERRA_CALLOUT = "FCF3EF"
TERRA_LINE = "E9CEC3"
TERRA_BAR = "D96A4A"
ORANGE = "D9552D"

BODY = "Arial"
DISPLAY = "Trebuchet MS"
MONO = "Consolas"
SYMBOL = "Segoe UI Symbol"

TOTAL_SLIDES = len(SLIDES)
TOTAL_SECONDS = sum(s["seconds"] for s in SLIDES)
COVER_TIME = f"{TOTAL_SECONDS // 60} min {TOTAL_SECONDS % 60:02d}"

FONT_FILES = {
    BODY: r"C:\Windows\Fonts\arial.ttf",
    BODY + "|b": r"C:\Windows\Fonts\arialbd.ttf",
    DISPLAY: r"C:\Windows\Fonts\trebuc.ttf",
    DISPLAY + "|b": r"C:\Windows\Fonts\trebucbd.ttf",
    MONO: r"C:\Windows\Fonts\consola.ttf",
    MONO + "|b": r"C:\Windows\Fonts\consolab.ttf",
}
_FONT_CACHE: dict[tuple[str, bool, int], ImageFont.FreeTypeFont] = {}


def text_px(text: str, font: str, size_pt: float, bold: bool = False) -> float:
    """Largeur approchée d'un texte en pixels 96 dpi (mesure TrueType réelle)."""
    px = max(1, int(round(size_pt * 4 / 3)))
    key = (font, bold, px)
    if key not in _FONT_CACHE:
        path = FONT_FILES.get(font + ("|b" if bold else ""), FONT_FILES[BODY])
        _FONT_CACHE[key] = ImageFont.truetype(path, px)
    return float(_FONT_CACHE[key].getlength(text))


def fit_size(text: str, font: str, size: float, max_w: float, *, bold: bool = False,
             min_size: float = 5.5) -> float:
    """Réduit une taille de police (pt) jusqu'à tenir dans max_w (px)."""
    s = size
    while s > min_size and text_px(text, font, s, bold) > max_w:
        s -= 0.25
    return s


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def X(px: float) -> Inches:
    return Inches(px / 96.0)


def add_rect(slide, x, y, w, h, fill=None, line=None, radius=0, lw=0.75, shape_type=None):
    if shape_type is None:
        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, X(x), X(y), X(w), X(h))
    if radius > 0 and shape_type == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = min(0.5, radius / max(1.0, min(w, h)))
    if fill:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    else:
        shp.fill.background()
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(lw)
    else:
        shp.line.fill.background()
    try:
        shp.shadow.inherit = False
    except Exception:
        pass
    shp.text_frame.text = ""
    return shp


def add_hline(slide, x, y, w, color=RULE, thickness=1.0):
    return add_rect(slide, x, y, w, max(0.75, thickness), fill=color, line=None)


def add_vline(slide, x, y, h, color=RULE, thickness=1.0):
    return add_rect(slide, x, y, max(0.75, thickness), h, fill=color, line=None)


def add_card(slide, x, y, w, h, radius=12, fill=PAPER, line=RULE, lw=0.75):
    return add_rect(slide, x, y, w, h, fill=fill, line=line, radius=radius, lw=lw)


def add_panel_soft(slide, x, y, w, h, radius=14, fill=SOFT, line=RULE, lw=0.75):
    return add_rect(slide, x, y, w, h, fill=fill, line=line, radius=radius, lw=lw)


def add_text(slide, x, y, w, h, paras, *, size=11, color=INK, font=BODY, bold=False,
             italic=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line=1.0,
             after=0, before=0, margins=(0, 0, 0, 0), wrap=True):
    tb = slide.shapes.add_textbox(X(x), X(y), X(w), X(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = X(margins[0])
    tf.margin_top = X(margins[1])
    tf.margin_right = X(margins[2])
    tf.margin_bottom = X(margins[3])
    if isinstance(paras, str):
        paras = [paras]
    elif isinstance(paras, dict):
        paras = [paras]
    for i, spec in enumerate(paras):
        if isinstance(spec, str):
            spec = {"runs": [spec]}
        elif isinstance(spec, (list, tuple)):
            spec = {"runs": list(spec)}
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = spec.get("align", align)
        p.line_spacing = spec.get("line", line)
        p.space_after = Pt(spec.get("after", after))
        p.space_before = Pt(spec.get("before", before))
        ssize = spec.get("size", size)
        scolor = spec.get("color", color)
        sfont = spec.get("font", font)
        sbold = spec.get("bold", bold)
        sital = spec.get("italic", italic)
        for r in spec.get("runs", []):
            if isinstance(r, str):
                rt, ro = r, {}
            else:
                rt, ro = r
            run = p.add_run()
            run.text = rt
            run.font.name = ro.get("font", sfont)
            run.font.size = Pt(ro.get("size", ssize))
            run.font.bold = ro.get("bold", sbold)
            run.font.italic = ro.get("italic", sital)
            if ro.get("underline"):
                run.font.underline = True
            run.font.color.rgb = rgb(ro.get("color", scolor))
    return tb


def add_badge(slide, x, y, label, fill, d=24, size=12, radius=5, color="FFFFFF"):
    add_rect(slide, x, y, d, d, fill=fill, line=None, radius=radius)
    add_text(slide, x, y + 0.5, d, d - 1, label, size=size, color=color, font=DISPLAY,
             bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=0.9)


def add_chip(slide, x, y, label, *, fill=PAPER, line=RULE, color=INK, h=25, size=9.2,
             font=BODY, bold=False):
    """Dessine une pastille et retourne sa largeur en px."""
    w = text_px(label, font, size, bold) + 23
    add_rect(slide, x, y, w, h, fill=fill, line=line, radius=h / 2, lw=0.75)
    add_text(slide, x, y + 0.5, w, h - 1, label, size=size, color=color, font=font, bold=bold,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=0.95)
    return w


def add_chips_row(slide, x, y, labels, max_w, h=25, gap=6, size=9.2, fill=PAPER,
                  line=RULE, color=INK):
    """Dessine des chips sur une ou plusieurs lignes ; retourne le bas de la dernière ligne."""
    cur_x, cur_y = x, y
    for label in labels:
        w = text_px(label, BODY, size) + 23
        if cur_x > x and cur_x + w > x + max_w:
            cur_x = x
            cur_y += h + gap
        add_rect(slide, cur_x, cur_y, w, h, fill=fill, line=line, radius=h / 2, lw=0.75)
        add_text(slide, cur_x, cur_y + 0.5, w, h - 1, label, size=size, color=color,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=0.95)
        cur_x += w + gap
    return cur_y + h


def add_chart_image(slide, path: Path, x, y, w, h, name, alt):
    pic = slide.shapes.add_picture(str(path), X(x), X(y), X(w), X(h))
    pic.name = name
    try:
        pic._element.nvPicPr.cNvPr.set("descr", alt)
    except Exception:
        pass
    return pic


def add_header(slide, kicker, num, title, sub):
    add_text(slide, 64, 34, 600, 16, kicker, size=8.5, color=MUTED, font=MONO, bold=True)
    add_text(slide, 700, 35, 516, 15, f"{num:02d} / {TOTAL_SLIDES:02d}  ·  Inférence hors genre", size=7.8,
             color=MUTED_2, font=MONO, align=PP_ALIGN.RIGHT)
    size = 30.75
    while size > 23 and text_px(title, DISPLAY, size, True) > 1146:
        size -= 0.5
    add_text(slide, 64, 58, 1152, 46, title, size=size, color=INK, font=DISPLAY, bold=True,
             line=0.98)
    add_text(slide, 64, 111, 1152, 24, sub, size=12.5, color=SUBTEXT, line=1.0)
    add_hline(slide, 64, 151, 1152, RULE, 1.0)


def add_footer(slide, num, label):
    add_hline(slide, 64, 674, 1152, RULE, 1.0)
    add_text(slide, 64, 685, 720, 15, "B01  ·  GROUPE 2  ·  INFÉRENCE HORS GENRE", size=7.4,
             color=MUTED_2, font=MONO)
    add_text(slide, 796, 685, 420, 15, f"{num:02d}  /  {TOTAL_SLIDES:02d}  ·  {label}", size=7.4,
             color=MUTED_2, font=MONO, align=PP_ALIGN.RIGHT)


def set_bg(slide, color=PAPER):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def add_notes(slide, index):
    data = SLIDES[index - 1]
    text = (
        f"[Durée cible : {data['duration']}]\n\n"
        f"{data['notes']}\n\n"
        f"Transition : {data['transition']}"
    )
    slide.notes_slide.notes_text_frame.text = text


def add_dot_row(slide, x, y, count_total, count_filled, fill, d=13, gap=5):
    for i in range(count_total):
        add_rect(slide, x + i * (d + gap), y, d, d, fill=fill if i < count_filled else "E8E2D7",
                 line=None, radius=d / 2, shape_type=MSO_SHAPE.OVAL)
