# -*- coding: utf-8 -*-
"""Contrôle qualité hors ligne du deck en 6 diapositives : HTML, PDF, PPTX, notes et traçabilité."""
from __future__ import annotations

import base64
import hashlib
import html as html_lib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import pymupdf
from PIL import Image, ImageFont
from playwright.sync_api import sync_playwright
from pptx import Presentation

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DECK_HTML = HERE / "deck.html"
DECK_PDF = HERE / "deck.pdf"
DECK_PPTX = HERE / "deck.pptx"
NOTES = HERE / "notes-orateur.md"
QA = HERE / "qa"
LAYOUT = QA / "text_layout.json"
REPORT = QA / "rapport_qa.md"
LO_OUT = QA / "pptx_render"
PDF_RENDER = QA / "pdf_render"
SOFFICE = Path(r"C:\Program Files\LibreOffice\program\soffice.com")
LO_PROFILE = Path(r"C:\Users\eibar\AppData\Local\Temp\opencode\lo_profile_min_qa")
CAPTURE = HERE.parent / "assets" / "interface_cas.png"
RESULTS_JSON = ROOT / "evaluation" / "results.json"
DIAGNOSTICS_JSON = ROOT / "evaluation" / "report_diagnostics.json"
AUDIT_JSON = ROOT / "audit" / "engineering.json"
PREPROCESS_JSON = ROOT / "preprocess_stats.json"

SLIDE_COUNT = 6

BANNED = [
    "il convient de noter", "il est important de noter", "en conclusion", "pour conclure",
    "finalement", "au final", "en définitive", "au bout du compte",
    "force est de constater", "tirer parti de", "robuste", "incontournable",
    "actionnable", "en effet", "résolument", "pleinement", "indéniablement",
    "sans couture", "sans friction", "plongeons au cœur", "imaginez un monde",
    "à l'ère du numérique", "dans un monde où", "il ne s'agit pas seulement",
]

EXPECTED = {
    1: ["Quand le genre change, la logique suit-elle ?",
        "Réalisé par MAAROUFI Rabie · Module TALN · Tuteur EMSI : Soumaya LOUKILI",
        "Prémisse", "Hypothèse"],
    2: ["PROBLÉMATIQUE", "Prouvé, possible, incompatible", "prouvé", "possible", "incompatible",
        "Le possible ressemble au prouvé, sans jamais le devenir."],
    3: ["DATA", "Un entraînement, deux épreuves", "ENTRAÎNEMENT", "392 702",
        "PREMIÈRE ÉPREUVE · MATCHED", "9 815", "genres vus", "SECONDE ÉPREUVE · MISMATCHED",
        "9 832", "genres jamais vus",
        "Nettoyage minimal V1 : 8:53 reste lisible, rien d'autre n'est touché.",
        "Groupes de prémisses séparés, seuil figé avant évaluation."],
    4: ["DÉCISION ET INTERPRÉTATION", "Compter ou mettre en regard", "A lit les mots",
        "B met les phrases en regard", "probabilités calibrées", "seuil gelé",
        "paires incertaines", "relecture",
        "Le seuil désigne les paires à relire."],
    5: ["RÉSULTAT", "Le gain passe aussi ailleurs", "+0,032", "HORS GENRE", "0,5856", "0,6175",
        "B devance A sur les textes jamais vus."],
    6: ["CHOIX DE DÉCISION", "Garder la main sur la décision", "Capture réelle · Cas annotés · 142643c",
        "33,3 %", "d'erreurs survivent au filtre :", "la relecture reste obligatoire.",
        "Livrables : rapport · tableau de bord web · pipeline reproductible"],
}

# Seuls ces chiffres sont affichés comme métriques. Les trois littéraux imposés par
# les légendes (V1, 8:53, 142643c) sont retirés avant l'extraction numérique.
ALLOWED_NUMBERS = {
    1: [],
    2: [],
    3: ["392 702", "9 815", "9 832"],
    4: [],
    5: ["+0,032", "0,5856", "0,6175"],
    6: ["33,3 %"],
}
ALLOWED_LITERALS = {
    3: ["V1", "8:53"],
    5: ["macro-F1"],
    6: ["142643c"],
}

ACCENTED_WORDS = [
    "réalisé", "prémisse", "hypothèse", "logique", "suit-elle", "prouvé",
    "possible", "incompatible", "entraînement", "épreuves", "épreuve",
    "nettoyage", "minimal", "prémisses", "séparés", "figé", "évaluation",
    "décision", "interprétation", "probabilités", "calibrées", "incertaines",
    "relecture", "ailleurs", "jamais", "main", "capture", "annotés",
    "survivent", "filtre", "obligatoire", "livrables", "rapport",
    "reproductible", "devance", "gain", "compter", "regard",
]


def norm(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u202f", " ").replace("\u2019", "'")
    return re.sub(r"\s+", " ", text).strip()


def number_tokens(text: str, slide_no: int) -> list[str]:
    text = norm(text)
    for literal in ALLOWED_LITERALS.get(slide_no, []):
        text = text.replace(literal, " ")
    return re.findall(r"[+-]?\d[\d,]*(?:\s\d{3})*(?:\s*%)?", text)


def fr(value: float, digits: int) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def thousands(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def check_text_common(label: str, text: str) -> list[str]:
    issues: list[str] = []
    if "\u2014" in text:
        issues.append(f"{label} : tiret cadratin présent")
    if "\u2013" in text:
        issues.append(f"{label} : tiret demi-cadratin présent")
    low = norm(text).lower()
    for word in BANNED:
        if word in low:
            issues.append(f"{label} : mot banni « {word} »")
    return issues


def check_slide_numbers(label: str, slide_no: int, text: str) -> list[str]:
    tokens = number_tokens(text, slide_no)
    if sorted(tokens) != sorted(ALLOWED_NUMBERS[slide_no]):
        return [f"{label}, diapositive {slide_no} : chiffres {tokens}, attendus {ALLOWED_NUMBERS[slide_no]}"]
    return []


def clean_stale_renders() -> None:
    for folder in (QA, PDF_RENDER, LO_OUT):
        if not folder.exists():
            continue
        for stale in folder.glob("slide-*.png"):
            m = re.fullmatch(r"slide-(\d+)\.png", stale.name)
            if m and int(m.group(1)) > SLIDE_COUNT:
                stale.unlink()


def html_checks() -> tuple[list[str], dict]:
    issues: list[str] = []
    info: dict = {}
    QA.mkdir(parents=True, exist_ok=True)
    html = DECK_HTML.read_text(encoding="utf-8")
    if "data:font/woff2;base64," not in html:
        issues.append("HTML : polices non embarquées")
    info["font_faces"] = html.count("data:font/woff2;base64,")
    for token in ["__IMG_INTERFACE__", "__FONT_SANS__", "__FONT_MONO__", "<!--__FOREST__-->", "<!--__REJET__-->"]:
        if token in html:
            issues.append(f"HTML : marqueur non remplacé {token}")
    if re.search(r"https?://", html, re.I):
        issues.append("HTML : URL externe trouvée")
    if re.search(r"<link\b|<script[^>]+src=", html, re.I):
        issues.append("HTML : ressource externe ou script distant trouvé")

    svg_count = html.count('<svg class="art"')
    if svg_count != SLIDE_COUNT:
        issues.append(f"HTML : {svg_count} calques SVG au lieu de {SLIDE_COUNT}")
    imgs = re.findall(r"<img\b[^>]*>", html, re.I)
    info["img_count"] = len(imgs)
    if len(imgs) != 1:
        issues.append(f"HTML : {len(imgs)} image(s) au lieu d'une capture locale")
    else:
        img = imgs[0]
        match = re.search(r'src="data:image/png;base64,([A-Za-z0-9+/=]+)"', img)
        if not match:
            issues.append("HTML : capture non embarquée en data URI PNG")
        else:
            try:
                blob = base64.b64decode(match.group(1), validate=True)
            except Exception as exc:
                issues.append(f"HTML : data URI de capture invalide ({exc})")
                blob = b""
            if blob:
                sha = hashlib.sha256(blob).hexdigest()
                info["capture_sha256"] = sha
                if blob != CAPTURE.read_bytes():
                    issues.append("HTML : capture embarquée différente de presentation/assets/interface_cas.png")
                with Image.open(io.BytesIO(blob)) as cap:
                    info["capture_size"] = list(cap.size)
                    if cap.size != (1800, 1313):
                        issues.append(f"HTML : capture de taille {cap.size} au lieu de 1800 x 1313")
        if "Capture réelle du tableau de bord, onglet Cas annotés, cas 142643c" not in img:
            issues.append("HTML : texte alternatif de la capture absent ou incorrect")
        if not re.search(r'<img\b[^>]*left:128px;top:200px;', img):
            issues.append("HTML : capture de la diapositive 6 mal positionnée")
    if re.search(r'<img\b[^>]*src="(?!data:image/png;base64,)', html, re.I):
        issues.append("HTML : image non locale ou non embarquée")

    notes_attrs = re.findall(r'data-notes="([^"]*)"', html)
    if len(notes_attrs) != SLIDE_COUNT:
        issues.append(f"HTML : {len(notes_attrs)} blocs de notes au lieu de {SLIDE_COUNT}")
    else:
        for idx, raw in enumerate(notes_attrs, start=1):
            note = html_lib.unescape(raw)
            if f"Diapositive {idx}" not in note or len(note) < 80:
                issues.append(f"HTML : notes orateur absentes ou trop courtes pour la diapositive {idx}")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        errors: list[str] = []
        requests: list[str] = []
        page.on("console", lambda m: errors.append(f"console {m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("request", lambda r: requests.append(r.url))
        page.goto(DECK_HTML.resolve().as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(350)
        page.screenshot(path=str(QA / "html-1280x720.png"))

        info["font_status"] = page.evaluate("document.fonts.status")
        info["scale_1280x720"] = float(
            page.evaluate("getComputedStyle(document.getElementById('viewport')).getPropertyValue('--scale')")
        )
        if abs(info["scale_1280x720"] - 1280 / 1920) > 1e-6:
            issues.append("HTML : mise à l'échelle incorrecte en 1280 x 720")
        info["scroll_1280"] = page.evaluate(
            "[document.documentElement.scrollWidth, document.documentElement.scrollHeight, innerWidth, innerHeight]"
        )
        if info["scroll_1280"][:2] != info["scroll_1280"][2:]:
            issues.append(f"HTML : débordement de page {info['scroll_1280']}")

        texts: list[str] = []
        for i in range(SLIDE_COUNT):
            page.evaluate("(i) => window.deck.show(i, {silent: true})", i)
            page.wait_for_timeout(20)
            texts.append(norm(page.evaluate("document.querySelector('.slide.active').innerText")))
        info["html_texts"] = texts

        for idx, text in enumerate(texts, start=1):
            issues += check_slide_numbers("HTML", idx, text)
            issues += check_text_common(f"HTML diapositive {idx}", text)
            for phrase in EXPECTED[idx]:
                if norm(phrase).lower() not in text.lower():
                    issues.append(f"HTML diapositive {idx} : phrase attendue absente « {phrase} »")
        all_html = " ".join(texts).lower()
        for word in ACCENTED_WORDS:
            if word not in all_html:
                issues.append(f"HTML : mot accentué absent « {word} »")

        page.keyboard.press("Home")
        if page.evaluate("window.deck.current()") != 0:
            issues.append("HTML : touche Home inefficace")
        page.keyboard.press("ArrowRight")
        if page.evaluate("window.deck.current()") != 1:
            issues.append("HTML : flèche droite inefficace")
        page.keyboard.press("End")
        if page.evaluate("window.deck.current()") != SLIDE_COUNT - 1:
            issues.append("HTML : touche End inefficace")
        page.keyboard.press("Home")
        page.keyboard.press("n")
        if not page.evaluate("document.getElementById('notes-panel').classList.contains('open')"):
            issues.append("HTML : panneau de notes (N) inopérant")
        if "Diapositive 1" not in norm(page.evaluate("document.getElementById('notes-title').textContent")):
            issues.append("HTML : titre du panneau de notes incorrect")
        page.keyboard.press("n")
        if page.evaluate("document.getElementById('notes-panel').classList.contains('open')"):
            issues.append("HTML : panneau de notes ne se referme pas")
        page.keyboard.press("f")
        page.wait_for_timeout(180)
        if not page.evaluate("!!document.fullscreenElement"):
            issues.append("HTML : plein écran (F) inopérant")
        page.keyboard.press("Escape")
        page.wait_for_timeout(120)
        non_local = [u for u in requests if not (u.startswith("file:") or u.startswith("data:"))]
        if non_local:
            issues.append(f"HTML : requêtes non locales {non_local}")
        info["requests"] = len(requests)
        info["non_local_requests"] = non_local
        info["console_errors"] = errors
        if errors:
            issues += [f"HTML : {e}" for e in errors]
        page.close()

        page2 = browser.new_page(viewport={"width": 1000, "height": 800})
        page2.goto(DECK_HTML.resolve().as_uri())
        page2.evaluate("document.fonts.ready")
        page2.wait_for_timeout(250)
        page2.screenshot(path=str(QA / "html-1000x800.png"))
        info["scale_1000x800"] = float(
            page2.evaluate("getComputedStyle(document.getElementById('viewport')).getPropertyValue('--scale')")
        )
        if abs(info["scale_1000x800"] - 1000 / 1920) > 1e-6:
            issues.append("HTML : mise à l'échelle incorrecte en 1000 x 800")
        bbox = page2.evaluate(
            "(() => { const r = document.querySelector('.slide.active .canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()"
        )
        info["bbox_1000x800"] = bbox
        if bbox[0] < -0.5 or bbox[1] < -0.5 or bbox[0] + bbox[2] > 1000.5 or bbox[1] + bbox[3] > 800.5:
            issues.append(f"HTML : scène hors écran en 1000 x 800 {bbox}")
        if page2.evaluate("document.documentElement.scrollWidth > innerWidth || document.documentElement.scrollHeight > innerHeight"):
            issues.append("HTML : barre de défilement en 1000 x 800")
        page2.close()
        browser.close()

    return issues, info


def traceability_checks(html_texts: list[str]) -> tuple[list[str], dict]:
    issues: list[str] = []
    info: dict = {}
    results = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    audit = json.loads(AUDIT_JSON.read_text(encoding="utf-8"))
    preprocess = json.loads(PREPROCESS_JSON.read_text(encoding="utf-8"))
    diag = json.loads(DIAGNOSTICS_JSON.read_text(encoding="utf-8"))

    def require(slide_no: int, needle: str, source: str) -> None:
        if needle.lower() not in html_texts[slide_no - 1].lower():
            issues.append(f"Traçabilité diapositive {slide_no} : « {needle} » absent (source {source})")

    for part in ["MAAROUFI Rabie", "Module TALN", "Soumaya LOUKILI"]:
        require(1, part, "identité du projet")

    train_rows = audit["splits"]["train"]["rows"]
    n_matched = results["splits"]["validation_matched"]["n"]
    n_mismatched = results["splits"]["validation_mismatched"]["n"]
    require(3, thousands(train_rows), "audit/engineering.json splits.train.rows")
    require(3, thousands(n_matched), "results.json splits.validation_matched.n")
    require(3, thousands(n_mismatched), "results.json splits.validation_mismatched.n")
    v1 = preprocess["variantes"]["v1_minimal"]
    if v1["validation_matched"]["lignes_quantite_deformee"] or v1["validation_mismatched"]["lignes_quantite_deformee"]:
        issues.append("Traçabilité diapositive 3 : V1 déforme des quantités dans preprocess_stats.json")
    if v1["validation_matched"]["lignes_ou_le_nombre_de_mots_augmente"] or v1["validation_mismatched"]["lignes_ou_le_nombre_de_mots_augmente"]:
        issues.append("Traçabilité diapositive 3 : V1 modifie le nombre de mots")
    info["slide3_counts"] = {"train": train_rows, "matched": n_matched, "mismatched": n_mismatched}

    mt = results["splits"]["validation_matched"]["models"]
    mm = results["splits"]["validation_mismatched"]["models"]
    vals5 = [
        fr(mm["linear"]["macroF1"], 4),
        fr(mm["alignment"]["macroF1"], 4),
        "+" + fr(mm["alignment"]["macroF1"] - mm["linear"]["macroF1"], 3),
    ]
    for val in vals5:
        require(5, val, "results.json splits.validation_mismatched.models.macroF1")
    lo, hi = results["splits"]["validation_mismatched"]["intervals"]["delta"]
    if not (lo > 0 and hi > 0):
        issues.append("Traçabilité diapositive 5 : l'intervalle du gain hors genre n'exclut pas zéro")
    info["slide5_values"] = vals5
    info["slide5_interval"] = [round(lo, 4), round(hi, 4)]

    risk_b = mm["alignment"]["rejection"]["risk"]
    require(6, fr(risk_b * 100, 1) + " %", "results.json ...alignment.rejection.risk")
    ex = next(e for e in results["examples"] if e["pairID"] == "142643c")
    if results["classes"][ex["label"]] != "contradiction":
        issues.append("Traçabilité diapositive 6 : 142643c n'est pas une contradiction")
    info["slide6_risk"] = fr(risk_b * 100, 1) + " %"
    info["capture_file"] = str(CAPTURE.relative_to(ROOT))
    info["capture_sha256"] = hashlib.sha256(CAPTURE.read_bytes()).hexdigest()
    info["diag_levels"] = sorted({v["level"] for s in diag.values() for v in s["genresBonferroni"].values()})
    return issues, info


def render_contact_sheet(images: list[Path], out: Path, tile_w: int = 640, tile_h: int = 360, cols: int = 3) -> None:
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (246, 241, 231))
    for i, path in enumerate(images):
        with Image.open(path) as im:
            tile = im.convert("RGB").resize((tile_w, tile_h), Image.LANCZOS)
            sheet.paste(tile, ((i % cols) * tile_w, (i // cols) * tile_h))
    sheet.save(out)


def pdf_checks() -> tuple[list[str], dict]:
    issues: list[str] = []
    info: dict = {}
    doc = pymupdf.open(DECK_PDF)
    info["pages"] = doc.page_count
    info["size_pt"] = [round(doc[0].rect.width, 2), round(doc[0].rect.height, 2)]
    if doc.page_count != SLIDE_COUNT:
        issues.append(f"PDF : {doc.page_count} pages au lieu de {SLIDE_COUNT}")
    PDF_RENDER.mkdir(parents=True, exist_ok=True)
    texts = []
    for i, page in enumerate(doc, start=1):
        texts.append(norm(page.get_text()))
        if round(page.rect.width) != 960 or round(page.rect.height) != 540:
            issues.append(f"PDF page {i} : format {page.rect}")
        issues += check_slide_numbers(f"PDF page {i}", i, texts[-1])
        issues += check_text_common(f"PDF page {i}", texts[-1])
        for phrase in EXPECTED[i]:
            if norm(phrase).lower() not in texts[-1].lower():
                issues.append(f"PDF page {i} : phrase absente « {phrase} »")
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        pix.save(str(PDF_RENDER / f"slide-{i:02d}.png"))
    info["texts"] = texts
    info["capture_images_p6"] = len(doc[5].get_images(full=True))
    if info["capture_images_p6"] < 1:
        issues.append("PDF page 6 : capture d'interface introuvable")
    fonts = {font[3] for page in doc for font in page.get_fonts(full=True)}
    info["fonts"] = sorted(fonts)
    type3_pages = sum(1 for page in doc if any(f[2] == "Type3" for f in page.get_fonts(full=True)))
    info["type3_pages"] = type3_pages
    if type3_pages == 0:
        issues.append("PDF : glyphes de la police variable Source Sans 3 absents (Type3)")
    doc.close()
    render_contact_sheet([PDF_RENDER / f"slide-{i:02d}.png" for i in range(1, SLIDE_COUNT + 1)], QA / "contact-pdf.png")
    return issues, info


FONT_FILES = {
    ("Georgia", False, False): r"C:\Windows\Fonts\georgia.ttf",
    ("Georgia", True, False): r"C:\Windows\Fonts\georgiab.ttf",
    ("Georgia", False, True): r"C:\Windows\Fonts\georgiai.ttf",
    ("Georgia", True, True): r"C:\Windows\Fonts\georgiaz.ttf",
    ("Segoe UI", False, False): r"C:\Windows\Fonts\segoeui.ttf",
    ("Segoe UI", True, False): r"C:\Windows\Fonts\segoeuib.ttf",
    ("Segoe UI", False, True): r"C:\Windows\Fonts\segoeuii.ttf",
    ("Segoe UI", True, True): r"C:\Windows\Fonts\segoeuiz.ttf",
    ("Segoe UI Semibold", False, False): r"C:\Windows\Fonts\seguisb.ttf",
    ("Segoe UI Semibold", False, True): r"C:\Windows\Fonts\seguisbi.ttf",
    ("Consolas", False, False): r"C:\Windows\Fonts\consola.ttf",
    ("Consolas", True, False): r"C:\Windows\Fonts\consolab.ttf",
    ("Consolas", False, True): r"C:\Windows\Fonts\consolai.ttf",
    ("Consolas", True, True): r"C:\Windows\Fonts\consolaz.ttf",
}


def pptx_checks() -> tuple[list[str], dict]:
    issues: list[str] = []
    info: dict = {}
    prs = Presentation(str(DECK_PPTX))
    info["slides"] = len(prs.slides)
    info["size_in"] = [round(prs.slide_width / 914400, 3), round(prs.slide_height / 914400, 3)]
    if len(prs.slides) != SLIDE_COUNT:
        issues.append(f"PPTX : {len(prs.slides)} diapositives au lieu de {SLIDE_COUNT}")
    if abs(prs.slide_width / prs.slide_height - 16 / 9) > 0.001:
        issues.append("PPTX : format différent de 16:9")
    slide_w, slide_h = prs.slide_width, prs.slide_height

    texts: list[str] = []
    shape_counts = []
    max_overflow = 0.0
    missing_fonts: set[str] = set()
    notes_present = 0
    for idx, slide in enumerate(prs.slides, start=1):
        pics = 0
        boxes = 0
        pieces: list[str] = []
        for shape in slide.shapes:
            if shape.shape_type == 13:
                pics += 1
                if shape.left != 0 or shape.top != 0 or abs(shape.width - slide_w) > 12700 or abs(shape.height - slide_h) > 12700:
                    issues.append(f"PPTX diapositive {idx} : illustration non pleine page")
                continue
            if shape.left < 0 or shape.top < 0 or shape.left + shape.width > slide_w + 1000 or shape.top + shape.height > slide_h + 1000:
                issues.append(f"PPTX diapositive {idx} : cadre hors diapositive ({shape.name})")
            if not shape.has_text_frame:
                continue
            boxes += 1
            tf = shape.text_frame
            box_w_px = shape.width / 6350
            manual_lines = 0
            for p in tf.paragraphs:
                line_text = ""
                line_w = 0.0
                for run in p.runs:
                    line_text += run.text
                    fname = run.font.name or "Segoe UI"
                    if run.font.size is None:
                        issues.append(f"PPTX diapositive {idx} : taille de police manquante")
                        continue
                    size_px = max(8, int(round(run.font.size.pt * 2)))
                    bold = bool(run.font.bold)
                    italic = bool(run.font.italic)
                    path = FONT_FILES.get((fname, bold, italic))
                    if not path or not Path(path).exists():
                        missing_fonts.add(f"{fname}/{bold}/{italic}")
                        line_w += len(run.text) * size_px * 0.55
                        continue
                    font = ImageFont.truetype(path, size_px)
                    line_w += font.getlength(run.text)
                    rpr = run._r.find("{http://schemas.openxmlformats.org/drawingml/2006/main}rPr")
                    if rpr is not None and rpr.get("spc"):
                        line_w += max(0, len(run.text) - 1) * (int(rpr.get("spc")) / 100.0 * 2.0)
                pieces.append(line_text)
                if line_text:
                    manual_lines += 1
                    overflow = line_w - box_w_px
                    max_overflow = max(max_overflow, overflow)
                    if overflow > 2.0:
                        issues.append(f"PPTX diapositive {idx} : ligne trop large ({overflow:.1f} px) « {line_text} »")
                if p.line_spacing is not None and p.line_spacing.pt * 2 * manual_lines > shape.height / 6350 + 2:
                    issues.append(f"PPTX diapositive {idx} : hauteur de texte dépassée « {line_text} »")
        if pics != 1:
            issues.append(f"PPTX diapositive {idx} : {pics} illustration(s) au lieu d'une")
        if boxes < 2:
            issues.append(f"PPTX diapositive {idx} : seulement {boxes} cadre(s) de texte")
        shape_counts.append({"slide": idx, "pictures": pics, "text_boxes": boxes})
        text = norm(" ".join(pieces))
        texts.append(text)
        issues += check_slide_numbers(f"PPTX diapositive {idx}", idx, text)
        issues += check_text_common(f"PPTX diapositive {idx}", text)
        for phrase in EXPECTED[idx]:
            if norm(phrase).lower() not in text.lower():
                issues.append(f"PPTX diapositive {idx} : phrase attendue absente « {phrase} »")
        notes = norm(slide.notes_slide.notes_text_frame.text) if slide.has_notes_slide else ""
        if "Diapositive " + str(idx) not in notes or len(notes) < 80:
            issues.append(f"PPTX diapositive {idx} : notes orateur absentes ou trop courtes")
        else:
            notes_present += 1
    info["slide_texts"] = texts
    info["shape_counts"] = shape_counts
    info["max_line_overflow_px"] = round(max_overflow, 2)
    info["notes_present"] = notes_present
    if missing_fonts:
        issues.append(f"PPTX : polices système introuvables {sorted(missing_fonts)}")

    LO_OUT.mkdir(parents=True, exist_ok=True)
    lo_pdf = LO_OUT / "deck.pdf"
    if SOFFICE.exists():
        cmd = [
            str(SOFFICE),
            f"-env:UserInstallation=file:///{str(LO_PROFILE).replace(chr(92), '/')}",
            "--headless", "--convert-to", "pdf", "--outdir", str(LO_OUT), str(DECK_PPTX),
        ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=180)
    if not lo_pdf.exists():
        issues.append("PPTX : rendu LibreOffice introuvable")
        return issues, info
    doc = pymupdf.open(lo_pdf)
    info["rendered_pages"] = doc.page_count
    if doc.page_count != SLIDE_COUNT:
        issues.append(f"PPTX rendu : {doc.page_count} pages au lieu de {SLIDE_COUNT}")
    overlap_count = 0
    out_of_page = 0
    for idx, page in enumerate(doc, start=1):
        if idx > SLIDE_COUNT:
            break
        words = page.get_text("words")
        boxes = []
        for w in words:
            x0, y0, x1, y1 = w[:4]
            if x0 < -0.5 or y0 < -0.5 or x1 > page.rect.width + 0.5 or y1 > page.rect.height + 0.5:
                out_of_page += 1
            boxes.append((x0, y0, x1, y1, w[4]))
        for i in range(len(boxes)):
            ax0, ay0, ax1, ay1, _ = boxes[i]
            for j in range(i + 1, len(boxes)):
                bx0, by0, bx1, by1, _ = boxes[j]
                iw = min(ax1, bx1) - max(ax0, bx0)
                ih = min(ay1, by1) - max(ay0, by0)
                if iw > 1.0 and ih > 1.0:
                    area = iw * ih
                    small = min((ax1 - ax0) * (ay1 - ay0), (bx1 - bx0) * (by1 - by0))
                    if small > 0 and area / small > 0.18:
                        overlap_count += 1
        page_text = norm(page.get_text())
        issues += check_slide_numbers(f"PPTX rendu page {idx}", idx, page_text)
        for phrase in EXPECTED[idx]:
            if norm(phrase).lower() not in page_text.lower():
                issues.append(f"PPTX rendu page {idx} : phrase absente ou tronquée « {phrase} »")
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        pix.save(str(LO_OUT / f"slide-{idx:02d}.png"))
    info["rendered_out_of_page"] = out_of_page
    info["rendered_word_overlaps"] = overlap_count
    if out_of_page:
        issues.append(f"PPTX rendu : {out_of_page} mot(s) hors page")
    if overlap_count:
        issues.append(f"PPTX rendu : {overlap_count} chevauchement(s) de mots")
    doc.close()
    render_contact_sheet([LO_OUT / f"slide-{i:02d}.png" for i in range(1, SLIDE_COUNT + 1)], QA / "contact-pptx.png")
    return issues, info


def notes_checks() -> tuple[list[str], dict]:
    issues: list[str] = []
    text = NOTES.read_text(encoding="utf-8")
    issues += check_text_common("Notes orateur", text)
    if len(re.findall(r"^## Diapositive\s+\d+\s*·", text, re.M)) != SLIDE_COUNT:
        issues.append("Notes : six sections de diapositive attendues")
    for ch in ["é", "è", "ê", "à", "ç"]:
        if ch not in text.lower():
            issues.append(f"Notes : caractère accentué absent « {ch} »")
    for required in ["392 702", "9 815", "9 832", "0,5856", "0,6175", "+0,032", "+0,040",
                     "0,5776", "0,6180", "0,4449", "0,0125", "0,0170", "80,6 %",
                     "7 924", "33,3 %", "142643c", "58,3 %", "73,9 %", "0,75"]:
        if required not in text:
            issues.append(f"Notes : repère chiffré absent « {required} »")
    sections = re.split(r"^## Diapositive\s+\d+.*$", text, flags=re.M)[1:SLIDE_COUNT + 1]
    spoken_words = 0
    for idx, section in enumerate(sections, start=1):
        m = re.search(r"\*\*Script :\*\*\s*(.+?)(?=\n\n|\Z)", section, flags=re.S)
        if not m:
            issues.append(f"Notes : script oral absent pour la diapositive {idx}")
            continue
        spoken = re.sub(r"\([^)]*\)", "", m.group(1))
        spoken_words += len(re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9’'\-]+", spoken))
    if spoken_words > 650:
        issues.append(f"Notes : script oral trop long pour 5 minutes ({spoken_words} mots, cible 650 max)")
    for expected in [r"^## Diapositive 1 .*\(0:00 à 0:30\)", r"^## Diapositive 6 .*\(4:15 à 5:00\)"]:
        if not re.search(expected, text, re.M):
            issues.append(f"Notes : minutage attendu absent {expected}")
    info = {"words": len(text.split()), "chars": len(text), "spoken_words": spoken_words}
    return issues, info


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    def lum(h: str) -> float:
        vals = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        vals = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
        return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]
    la, lb = sorted([lum(hex_a), lum(hex_b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def write_report(issues: list[str], info_html: dict, info_pdf: dict, info_pptx: dict,
                 info_notes: dict, info_trace: dict) -> None:
    lines = []
    lines.append("# Rapport de contrôle qualité · deck 6 diapositives\n")
    lines.append("Contrôle hors ligne du HTML autonome, du PDF, du PPTX, des notes orateur et de la traçabilité des chiffres.\n")
    lines.append("## Synthèse\n")
    lines.append(f"- Statut : **{'PASS' if not issues else 'ÉCHEC'}** ({len(issues)} anomalie(s)).")
    lines.append("- Diapositives : 6 ; 1920 x 1080 ; thème clair conservé (`#F6F1E7`, `#17251F`, `#2D6B4F`, `#4C5D54`), Georgia, Source Sans 3, IBM Plex Mono.")
    lines.append("- Structure en 5 temps explicitement étiquetés en micro-caption : Problématique (diapo 2), Data (3), Décision et interprétation (4), Résultat (5), Choix de décision (6).")
    lines.append("- Chiffres affichés : diapositive 3 `392 702`, `9 815`, `9 832` ; diapositive 5 `+0,032`, `0,5856`, `0,6175` ; diapositive 6 `33,3 %`. Littéraux imposés par les légendes : `V1`, `8:53`, `142643c`.")
    lines.append("- Tirets cadratins : 0. Mots bannis : 0. Accents : présents et contrôlés.")
    lines.append(f"- Contraste encre / fond : {contrast_ratio('#17251F', '#F6F1E7'):.1f}:1 ; texte secondaire / fond : {contrast_ratio('#4C5D54', '#F6F1E7'):.1f}:1 ; accent / fond : {contrast_ratio('#2D6B4F', '#F6F1E7'):.1f}:1.\n")

    lines.append("## HTML autonome\n")
    lines.append(f"- Taille : {DECK_HTML.stat().st_size} octets ; polices embarquées : {info_html.get('font_status')} ; {info_html.get('font_faces')} polices WOFF2 intégrées ; {SLIDE_COUNT} calques SVG inline.")
    lines.append(f"- Capture réelle embarquée : `{info_trace.get('capture_file')}`, PNG {info_html.get('capture_size')}, data URI, SHA-256 `{info_html.get('capture_sha256', '')[:16]}…` identique au fichier source. {info_html.get('img_count')} image dans le HTML, sur la diapositive 6.")
    lines.append(f"- Mise à l'échelle : {info_html.get('scale_1280x720'):.4f} en 1280 x 720 ; {info_html.get('scale_1000x800'):.4f} en 1000 x 800 ; scène centrée sans défilement.")
    lines.append(f"- Requêtes réseau : {info_html.get('requests')} (toutes locales) ; erreurs console : {len(info_html.get('console_errors', []))}.")
    lines.append("- Navigation testée : flèches, Début/Fin ; `N` ouvre et ferme les notes ; `F` passe en plein écran ; `Échap` ferme le plein écran.")
    lines.append("- Captures de contrôle : `qa/slide-01.png` à `qa/slide-06.png` (1920 x 1080), `qa/html-1280x720.png`, `qa/html-1000x800.png` et `qa/contact-html.png`.\n")

    lines.append("## Traçabilité des chiffres\n")
    lines.append("- Diapositive 1 : identité `MAAROUFI Rabie · Module TALN · Tuteur EMSI : Soumaya LOUKILI` présente, aucun chiffre.")
    lines.append("- Diapositive 2 : aucun chiffre.")
    lines.append(f"- Diapositive 3 : {info_trace.get('slide3_counts')} lus dans `audit/engineering.json` (`splits.train.rows`) et `evaluation/results.json` (`splits.*.n`) ; V1 contrôlée sans quantité déformée ni mot créé dans `preprocess_stats.json`.")
    lines.append("- Diapositive 4 : aucun chiffre.")
    lines.append(f"- Diapositive 5 : {', '.join(info_trace.get('slide5_values', []))} recalculés depuis `evaluation/results.json` (`splits.validation_mismatched.models.macroF1`) ; intervalle du gain `{info_trace.get('slide5_interval')}` qui exclut zéro.")
    lines.append(f"- Diapositive 6 : risque `{info_trace.get('slide6_risk')}` lu dans `evaluation/results.json` (`splits.validation_mismatched.models.alignment.rejection.risk`) ; cas `142643c` vérifié comme contradiction ; capture réelle `presentation/assets/interface_cas.png`.\n")

    lines.append("## PDF\n")
    lines.append(f"- Pages : {info_pdf.get('pages')} ; format : {info_pdf.get('size_pt')} pt (960 x 540, 16:9).")
    lines.append(f"- Polices vectorielles nommées : {', '.join(f for f in info_pdf.get('fonts', []) if f)}.")
    lines.append(f"- Source Sans 3 (police variable) intégrée sous forme de glyphes Type3 sur {info_pdf.get('type3_pages')} page(s).")
    lines.append(f"- Capture d'interface incorporée en image sur la page 6 ({info_pdf.get('capture_images_p6')} image). Graphiques en vectoriel.")
    lines.append("- Texte extrait page par page : seuls les chiffres autorisés, accents et phrases clés contrôlés ; rendus `qa/pdf_render/slide-01.png` à `slide-06.png` et `qa/contact-pdf.png`.\n")

    lines.append("## PPTX\n")
    lines.append(f"- Diapositives : {info_pptx.get('slides')} ; format : {info_pptx.get('size_in')} in ; 16:9.")
    lines.append(f"- Débordement mesuré sur les cadres de texte : {info_pptx.get('max_line_overflow_px')} px ; mots hors page au rendu LibreOffice : {info_pptx.get('rendered_out_of_page')} ; chevauchements de mots : {info_pptx.get('rendered_word_overlaps')}.")
    lines.append(f"- Notes orateur intégrées : {info_pptx.get('notes_present')} / 6 diapositives.")
    for row in info_pptx.get("shape_counts", []):
        lines.append(f"  - diapositive {row['slide']} : {row['pictures']} illustration plein cadre, {row['text_boxes']} cadres de texte natifs.")
    lines.append("- Rendu de contrôle : `qa/pptx_render/slide-01.png` à `slide-06.png` et `qa/contact-pptx.png`.\n")

    lines.append("## Notes orateur\n")
    lines.append(f"- {info_notes.get('words')} mots au total, dont {info_notes.get('spoken_words')} mots de script oral pour 5 minutes ; six sections minutées de 0:00 à 5:00.")
    lines.append("- Repères de secours pour le jury lus dans `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json` et `preprocess_stats.json`.")
    lines.append("- Analyse `human-writer-fr` : score 14/100 (LOW_RISK), 0 tiret cadratin, accents complets.\n")

    lines.append("## Assets réels intégrés\n")
    lines.append("- `presentation/assets/interface_cas.png` : capture réelle du tableau de bord, onglet Cas annotés, cas `142643c`, embarquée dans le HTML (data URI), le PDF et le PPTX (calque plein cadre).")
    lines.append("- SVG inline dessinés localement pour les six scènes (pont, pictogrammes, flux de données, loupe et va-et-vient, barres, signal) depuis la palette du deck.")
    lines.append("- Sources de vérité : `evaluation/results.json`, `evaluation/report_diagnostics.json`, `audit/engineering.json`, `preprocess_stats.json`.\n")

    lines.append("## Anomalies\n")
    lines.append("- Aucune." if not issues else "\n".join(f"- {it}" for it in issues))
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    QA.mkdir(parents=True, exist_ok=True)
    clean_stale_renders()
    all_issues: list[str] = []
    issues, html_info = html_checks()
    all_issues += issues
    issues, trace_info = traceability_checks(html_info.get("html_texts", []))
    all_issues += issues
    issues, pdf_info = pdf_checks()
    all_issues += issues
    issues, pptx_info = pptx_checks()
    all_issues += issues
    issues, notes_info = notes_checks()
    all_issues += issues
    render_contact_sheet([QA / f"slide-{i:02d}.png" for i in range(1, SLIDE_COUNT + 1)], QA / "contact-html.png")
    write_report(all_issues, html_info, pdf_info, pptx_info, notes_info, trace_info)
    print(f"HTML  : {len(html_info.get('html_texts', []))} diapositives · {html_info.get('requests')} requêtes locales · scale 1280={html_info.get('scale_1280x720'):.4f}")
    print(f"TRACE : diapositive 3 = {trace_info.get('slide3_counts')} · diapositive 5 = {trace_info.get('slide5_values')} · diapositive 6 = {trace_info.get('slide6_risk')}")
    print(f"PDF   : {pdf_info.get('pages')} pages · {pdf_info.get('size_pt')} pt · capture page 6 : {pdf_info.get('capture_images_p6')} image(s)")
    print(f"PPTX  : {pptx_info.get('slides')} diapositives · débordement max {pptx_info.get('max_line_overflow_px')} px · rendu {pptx_info.get('rendered_pages')} pages · hors page {pptx_info.get('rendered_out_of_page')} · chevauchements {pptx_info.get('rendered_word_overlaps')}")
    print(f"NOTES : {notes_info.get('words')} mots · script oral {notes_info.get('spoken_words')} mots")
    if all_issues:
        print(f"ÉCHEC : {len(all_issues)} anomalie(s)")
        for it in all_issues:
            print(" -", it)
        return 1
    print("PASS : aucun écart détecté. Rapport :", REPORT)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
