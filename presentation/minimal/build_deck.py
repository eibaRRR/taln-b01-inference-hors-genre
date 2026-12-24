# -*- coding: utf-8 -*-
"""Construit le deck minimaliste hors ligne : HTML autonome, PDF, captures, calques SVG et PPTX."""
from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

import pymupdf
from PIL import Image
from playwright.sync_api import sync_playwright
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
QA = HERE / "qa"
ART = QA / "art"
FONTS = HERE.parent / "assets" / "fonts"
INTERFACE_CAS = HERE.parent / "assets" / "interface_cas.png"
NOTES = HERE / "notes-orateur.md"
DECK_HTML = HERE / "deck.html"
DECK_PDF = HERE / "deck.pdf"
DECK_PPTX = HERE / "deck.pptx"
LAYOUT_JSON = QA / "text_layout.json"

VIEW_W, VIEW_H = 1920, 1080
SLIDE_COUNT = 6
SLIDE_W_EMU = 12192000
SLIDE_H_EMU = 6858000
PX_EMU = 6350  # 144 px par pouce sur une diapositive 13,333 x 7,5 in
PX_PT = 0.5
BG = RGBColor(0xF6, 0xF1, 0xE7)

TEXT_JS = r"""
() => {
  function getRuns(node) {
    const runs = [];
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      const t = n.nodeValue;
      if (!t || !t.trim()) continue;
      const el = n.parentElement;
      const cs = getComputedStyle(el);
      runs.push({
        text: t,
        color: cs.color,
        fontWeight: cs.fontWeight,
        fontStyle: cs.fontStyle,
        fontFamily: cs.fontFamily,
        fontSize: parseFloat(cs.fontSize),
        letterSpacing: cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing)
      });
    }
    return runs;
  }
  return Array.from(document.querySelectorAll('.slide')).map((slide, si) => {
    const sr = slide.getBoundingClientRect();
    return {
      slide: si + 1,
      texts: Array.from(slide.querySelectorAll('.txt')).map(el => {
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        const lnEls = Array.from(el.children).filter(c => c.classList.contains('ln'));
        let lines;
        if (lnEls.length) {
          lines = lnEls.map(ln => {
            const lr = document.createRange(); lr.selectNodeContents(ln);
            return {runs: getRuns(ln), width: lr.getBoundingClientRect().width};
          });
        } else {
          const lr = document.createRange(); lr.selectNodeContents(el);
          lines = [{runs: getRuns(el), width: lr.getBoundingClientRect().width}];
        }
        return {
          left: r.left - sr.left, top: r.top - sr.top, width: r.width, height: r.height,
          align: cs.textAlign, fontFamily: cs.fontFamily, fontSize: parseFloat(cs.fontSize),
          fontWeight: cs.fontWeight, fontStyle: cs.fontStyle, color: cs.color,
          lineHeight: parseFloat(cs.lineHeight),
          letterSpacing: cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing),
          lines
        };
      })
    };
  });
}
"""


def b64_font(name: str) -> str:
    return base64.b64encode((FONTS / name).read_bytes()).decode("ascii")


def assemble_html() -> None:
    css = (SRC / "styles.css").read_text(encoding="utf-8")
    css = css.replace("__FONT_SANS__", b64_font("source-sans-3-latin-wght-normal.woff2"))
    css = css.replace("__FONT_MONO__", b64_font("ibm-plex-mono-latin-500-normal.woff2"))
    slides = (SRC / "slides_a.html").read_text(encoding="utf-8").strip()
    slides += "\n\n" + (SRC / "slides_b.html").read_text(encoding="utf-8").strip()
    img_b64 = base64.b64encode(INTERFACE_CAS.read_bytes()).decode("ascii")
    slides = slides.replace("__IMG_INTERFACE__", "data:image/png;base64," + img_b64)
    slides = inject_html_notes(slides, parse_notes())
    html_out = (SRC / "shell.html").read_text(encoding="utf-8")
    html_out = html_out.replace("/*__STYLES__*/", css)
    html_out = html_out.replace("<!--__SLIDES__-->", slides)
    html_out = html_out.replace("/*__SCRIPT__*/", (SRC / "deck.js").read_text(encoding="utf-8"))
    DECK_HTML.write_text(html_out, encoding="utf-8")


def render_outputs() -> list[dict]:
    QA.mkdir(parents=True, exist_ok=True)
    ART.mkdir(parents=True, exist_ok=True)
    for folder in (QA, ART):
        for stale in folder.glob("slide-*.png"):
            m = re.fullmatch(r"slide-(\d+)\.png", stale.name)
            if m and int(m.group(1)) > SLIDE_COUNT:
                stale.unlink()
    url = DECK_HTML.resolve().as_uri() + "?capture=1"
    errors: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # 1. Captures de contrôle, PDF et spécifications de texte (1920 x 1080)
        page = browser.new_page(viewport={"width": VIEW_W, "height": VIEW_H}, device_scale_factor=1)
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.goto(url)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(350)
        for i in range(SLIDE_COUNT):
            page.evaluate("(i) => window.deck.show(i, {silent: true})", i)
            page.wait_for_timeout(80)
            page.screenshot(path=str(QA / f"slide-{i + 1:02d}.png"))
        specs = page.evaluate(TEXT_JS)
        LAYOUT_JSON.write_text(json.dumps(specs, ensure_ascii=False, indent=2), encoding="utf-8")
        page.pdf(
            path=str(DECK_PDF),
            width="13.333333in",
            height="7.5in",
            print_background=True,
            margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
            prefer_css_page_size=True,
        )
        page.close()

        # 2. Calques d'illustration transparents, en double résolution pour le PPTX
        art_page = browser.new_page(viewport={"width": VIEW_W, "height": VIEW_H}, device_scale_factor=2)
        art_page.goto(url)
        art_page.evaluate("document.fonts.ready")
        art_page.wait_for_timeout(300)
        art_page.evaluate("document.documentElement.classList.add('art-only')")
        for i in range(SLIDE_COUNT):
            art_page.evaluate("(i) => window.deck.show(i, {silent: true})", i)
            art_page.wait_for_timeout(80)
            path = ART / f"slide-{i + 1:02d}.png"
            art_page.screenshot(path=str(path), omit_background=True)
            with Image.open(path) as im:
                if im.size != (3840, 2160):
                    raise RuntimeError(f"Calque {path.name} : taille {im.size}, attendu 3840 x 2160")
                if im.mode != "RGBA" or im.getpixel((4, 4))[3] != 0:
                    raise RuntimeError(f"Calque {path.name} : fond non transparent")
        art_page.close()
        browser.close()

    if errors:
        raise RuntimeError("Erreurs navigateur :\n" + "\n".join(errors))

    doc = pymupdf.open(DECK_PDF)
    if doc.page_count != SLIDE_COUNT:
        raise RuntimeError(f"PDF : {doc.page_count} pages au lieu de {SLIDE_COUNT}")
    for pg in doc:
        if round(pg.rect.width) != 960 or round(pg.rect.height) != 540:
            raise RuntimeError(f"PDF : format inattendu {pg.rect}")
    doc.close()
    return specs


def css_rgb(value: str) -> RGBColor:
    nums = re.findall(r"[\d.]+", value)
    return RGBColor(int(float(nums[0])), int(float(nums[1])), int(float(nums[2])))


def map_font(family: str, weight: str, italic: str) -> tuple[str, bool, bool]:
    w = int(float(weight or 400))
    it = italic == "italic"
    if "Georgia" in family:
        return "Georgia", w >= 600, it
    if "IBM Plex Mono" in family or "Consolas" in family:
        return "Consolas", w >= 600, it
    if w >= 700:
        return "Segoe UI", True, it
    if w >= 560:
        return "Segoe UI Semibold", False, it
    return "Segoe UI", False, it


def parse_notes() -> list[str]:
    text = NOTES.read_text(encoding="utf-8")
    pat = re.compile(r"^## Diapositive\s+\d+\s*·\s*(.+)$", re.M)
    matches = list(pat.finditer(text))
    blocks: list[str] = []
    for idx, m in enumerate(matches[:SLIDE_COUNT]):
        start = m.end()
        next_heading = re.search(r"^## ", text[start:], re.M)
        end = start + next_heading.start() if next_heading else len(text)
        body = text[start:end].strip().replace("**", "").replace("`", "")
        blocks.append("Diapositive " + str(idx + 1) + " · " + m.group(1).strip() + "\n\n" + body)
    if len(blocks) != SLIDE_COUNT:
        raise RuntimeError(f"Notes orateur : {len(blocks)} sections trouvées au lieu de {SLIDE_COUNT}")
    return blocks


def inject_html_notes(slides: str, notes: list[str]) -> str:
    """Remplace les data-notes des six diapositives par le script de notes-orateur.md."""
    pat = re.compile(r'<section class="slide" data-notes="[^"]*">')
    matches = list(pat.finditer(slides))
    if len(matches) != SLIDE_COUNT or len(notes) != SLIDE_COUNT:
        raise RuntimeError(f"Injection des notes : {len(matches)} diapositives, {len(notes)} notes")
    pieces: list[str] = []
    last = 0
    for match, note in zip(matches, notes):
        attr = html.escape(note, quote=True).replace("\n", "&#10;")
        pieces.append(slides[last:match.start()])
        pieces.append(f'<section class="slide" data-notes="{attr}">')
        last = match.end()
    pieces.append(slides[last:])
    return "".join(pieces)


def set_run_font(run, spec: dict) -> None:
    name, bold, italic = map_font(spec["fontFamily"], str(spec["fontWeight"]), spec["fontStyle"])
    run.font.name = name
    run.font.size = Pt(spec["fontSize"] * PX_PT)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = css_rgb(spec["color"])
    rpr = run._r.get_or_add_rPr()
    rpr.set("lang", "fr-FR")
    spacing = int(round(float(spec.get("letterSpacing") or 0) * 50))
    if spacing:
        rpr.set("spc", str(spacing))


def add_text_box(slide, spec: dict) -> None:
    align = spec["align"]
    if align in ("start", "left"):
        align = "left"
    elif align not in ("center", "right"):
        align = "left"
    max_line_w = max((ln["width"] for ln in spec["lines"]), default=0)
    width = max(spec["width"], max_line_w + 18)
    if align == "left":
        left = spec["left"]
    elif align == "center":
        left = spec["left"] + spec["width"] / 2 - width / 2
    else:
        left = spec["left"] + spec["width"] - width
    height = max(spec["height"], spec["lineHeight"] * len(spec["lines"])) + 24

    box = slide.shapes.add_textbox(
        Emu(int(round(left * PX_EMU))),
        Emu(int(round(spec["top"] * PX_EMU))),
        Emu(int(round(width * PX_EMU))),
        Emu(int(round(height * PX_EMU))),
    )
    box.name = "Texte"
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    for i, line in enumerate(spec["lines"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        p.line_spacing = Pt(spec["lineHeight"] * PX_PT)
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        for run_spec in line["runs"]:
            run = p.add_run()
            run.text = run_spec["text"]
            set_run_font(run, run_spec)


def build_pptx(specs: list[dict]) -> None:
    prs = Presentation()
    prs.slide_width = Emu(SLIDE_W_EMU)
    prs.slide_height = Emu(SLIDE_H_EMU)
    notes = parse_notes()

    for idx in range(SLIDE_COUNT):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = BG
        pic = slide.shapes.add_picture(
            str(ART / f"slide-{idx + 1:02d}.png"),
            0,
            0,
            width=prs.slide_width,
            height=prs.slide_height,
        )
        pic.name = f"Illustration diapositive {idx + 1}"
        for spec in specs[idx]["texts"]:
            add_text_box(slide, spec)
        slide.notes_slide.notes_text_frame.text = notes[idx]

    prs.save(DECK_PPTX)


def main() -> None:
    assemble_html()
    specs = render_outputs()
    build_pptx(specs)
    print(f"HTML : {DECK_HTML.name} ({DECK_HTML.stat().st_size} octets)")
    print(f"PDF  : {DECK_PDF.name} ({SLIDE_COUNT} pages, 960 x 540 pt)")
    print(f"PPTX : {DECK_PPTX.name} ({SLIDE_COUNT} diapositives, {DECK_PPTX.stat().st_size} octets)")
    print(f"Captures : qa/slide-01.png à qa/slide-{SLIDE_COUNT:02d}.png · calques : qa/art/")


if __name__ == "__main__":
    main()
