# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 8 : compilation du rapport LaTeX.

Compile RAPPORT.tex avec latexmk, verifie que le PDF est produit et resume
les avertissements de debordement (overfull hbox). Le PDF fait partie de la
chaine auditee : il est compile AVANT le manifeste final.

Usage   : python 08_compile_report.py
Sorties : RAPPORT.pdf, RAPPORT.log
"""
import os
import re
import subprocess
import sys
from pathlib import Path

from generate_nli_tex import main as generate_tables


def main():
    os.chdir(Path(__file__).resolve().parent)
    if not os.path.exists("RAPPORT.tex"):
        print("RAPPORT.tex absent : rien a compiler")
        return 1
    generate_tables()
    cmd = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error",
           "RAPPORT.tex"]
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    sys.stdout.write(proc.stdout[-4000:])
    if proc.stderr:
        sys.stdout.write(proc.stderr[-2000:])
    if proc.returncode != 0:
        print(f"ECHEC de la compilation (code {proc.returncode})")
        return proc.returncode

    if not os.path.exists("RAPPORT.pdf"):
        print("latexmk a reussi mais RAPPORT.pdf est absent")
        return 1

    overfull = 0
    pages = "?"
    if os.path.exists("RAPPORT.log"):
        log = open("RAPPORT.log", encoding="utf-8", errors="replace").read()
        overfull = len(re.findall(r"Overfull \\hbox", log))
        m = re.search(r"Output written on RAPPORT.pdf \((\d+) pages, (\d+) bytes\)", log)
        if m:
            pages = m.group(1)
    size = os.path.getsize("RAPPORT.pdf")
    print(f"PDF : RAPPORT.pdf, {pages} pages, {size:,} octets")
    print(f"Debordements (overfull hbox) : {overfull}")
    if pages == "?":
        print("Nombre de pages illisible dans RAPPORT.log")
        return 1
    if int(pages) > 25:
        print(f"Le PDF depasse la limite de 25 pages ({pages})")
        return 1
    if overfull:
        print("Attention : des debordements de ligne subsistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
