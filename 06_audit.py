# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 6 : manifeste d'audit.

Produit la preuve de reproductibilite :
  - audit/MANIFEST.json     : taille, date, SHA-256 de chaque artefact
  - audit/ENVIRONMENT.txt   : versions logicielles, OS, commit Git
  - audit/FINGERPRINT.txt   : empreinte des metriques (detection de derive)

Usage : python 06_audit.py
"""
import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import datetime
import importlib.metadata as md

TRACKED_DIRS = ["cleaned", "figures", "tables", "contenu", "logos"]
TRACKED_FILES = [
    "01_exploration.py", "02_preprocess.py", "03_compare_variants.py",
    "04_figures.py", "05_captures.py", "06_audit.py", "07_tables.py",
    "08_compile_report.py", "09_interface.py", "run_all.py", "RAPPORT.pdf", "RAPPORT.tex",
    "rapportCS.cls", "preambule.tex", "bibliography.bib",
    "exploration_stats.json", "preprocess_stats.json", "metrics.json",
    "examples_5.json", "exemples_quantite.json", "exemples_style.json",
    "diagnostics_jaccard_validation_matched.csv",
    "diagnostics_jaccard_validation_mismatched.csv",
    "README.md", "multinli_source.py", "audit/VERIF_RAPPORT.txt",
    "generate_nli_tex.py", "evaluate_nli.py", "verify_nli.py",
    "report_metrics.py", "web/scripts/capture-report.mjs",
    "evaluation/results.json", "evaluation/predictions.csv.gz", "evaluation/report_diagnostics.json",
]
METRIC_FILES = ["exploration_stats.json", "preprocess_stats.json", "metrics.json",
                "evaluation/results.json", "evaluation/report_diagnostics.json"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verifier_rapport(now, require_pdf=True):
    """Contrôle les résultats rattachés au rapport et la limite de pages."""
    import generate_nli_tex as nli

    expected = nli.rendered()
    results = json.loads(nli.RESULTS.read_text(encoding="utf-8"))
    archive = nli.ROOT / "evaluation/predictions.csv.gz"
    checks = [
        ("archive des predictions", results["predictionArchiveSha256"],
         archive.is_file() and sha256(archive) == results["predictionArchiveSha256"]),
    ]
    if require_pdf:
        checks.append(("tableaux LaTeX et courbe", str(nli.TARGET.relative_to(nli.ROOT)),
                       nli.TARGET.is_file() and nli.TARGET.read_text(encoding="utf-8") == expected))
        assets = {
            "figures vectorielles": ("nli", "pdf", ("corpus", "pretraitement", "apprentissage", "genres",
                                                   "confusion", "calibration", "confiance", "rejet",
                                                   "classement", "variantes")),
            "captures React": ("interface", "png", ("comparatif", "cas", "rejet", "audit", "mobile")),
        }
        for label, (folder, extension, names) in assets.items():
            paths = [nli.ROOT / "figures" / folder / f"{name}.{extension}" for name in names]
            present = sum(path.is_file() and path.stat().st_size > 0 for path in paths)
            checks.append((label, f"{present}/{len(paths)} fichiers", present == len(paths)))
        pdf = nli.ROOT / "RAPPORT.pdf"
        log = pdf.with_suffix(".log")
        log_text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
        match = re.search(r"Output written on RAPPORT\.pdf \((\d+) pages", log_text)
        pages = int(match.group(1)) if match else None
        checks.append(("limite de 25 pages", str(pages),
                       pdf.is_file() and pages is not None and 1 <= pages <= 25))
        checks.append(("debordements LaTeX", "0", not re.search(r"Overfull \\[hv]box", log_text)))

    lines = [f"Verification du rapport LaTeX EMSI - {now}", ""]
    for label, value, passed in checks:
        lines.append(f"{'OK    ' if passed else 'ECART '}{label:<30} {value}")
    errors = sum(not passed for _, _, passed in checks)
    lines.extend(["", f"{len(checks)} controles, {errors} ecart(s)."])
    (nli.ROOT / "audit/VERIF_RAPPORT.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return errors, len(checks)


def git_info():
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True,
                             text=True, timeout=15)
        if out.returncode != 0:
            return {"depot": False}
        commit = out.stdout.strip()
        log = subprocess.run(["git", "log", "--oneline", "-20"], capture_output=True,
                             text=True, timeout=15).stdout.strip().splitlines()
        status = subprocess.run(["git", "status", "--porcelain"], capture_output=True,
                                text=True, timeout=15).stdout.strip().splitlines()
        return {"depot": True, "commit": commit, "historique": log,
                "fichiers_modifies": status}
    except Exception as exc:                                  # noqa: BLE001
        return {"depot": False, "erreur": str(exc)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preliminaire", action="store_true",
                        help="Valide les données avant la compilation du PDF.")
    args = parser.parse_args()
    os.makedirs("audit", exist_ok=True)
    now = datetime.datetime.now().isoformat(timespec="seconds")

    ecarts, nb_checks = verifier_rapport(now, require_pdf=not args.preliminaire)

    entries = []
    paths = [p for p in TRACKED_FILES if os.path.exists(p)]
    for d in TRACKED_DIRS:
        if not os.path.isdir(d):
            continue
        for root, _, files in os.walk(d):
            for fn in sorted(files):
                if fn.endswith((".aux", ".log.bak", ".synctex.gz")):
                    continue
                paths.append(os.path.join(root, fn).replace("\\", "/"))

    for p in sorted(set(paths)):
        st = os.stat(p)
        entries.append({
            "chemin": p,
            "octets": st.st_size,
            "modifie_le": datetime.datetime.fromtimestamp(st.st_mtime)
                          .isoformat(timespec="seconds"),
            "sha256": sha256(p),
        })

    packages = {}
    for pkg in ["datasets", "numpy", "pandas", "matplotlib", "pillow", "pyarrow",
                "huggingface_hub", "scikit-learn"]:
        try:
            packages[pkg] = md.version(pkg)
        except md.PackageNotFoundError:
            packages[pkg] = "absent"

    env = {
        "date": now,
        "python": sys.version.replace("\n", " "),
        "plateforme": platform.platform(),
        "machine": platform.machine(),
        "processeur": platform.processor(),
        "paquets": packages,
        "git": git_info(),
    }

    # empreinte des metriques : permet de detecter toute derive entre executions
    fp = hashlib.sha256()
    for name in METRIC_FILES:
        if os.path.exists(name):
            with open(name, encoding="utf-8") as f:
                fp.update(json.dumps(json.load(f), sort_keys=True,
                                     ensure_ascii=False).encode("utf-8"))
    fingerprint = fp.hexdigest()

    manifest = {
        "projet": "B01 - Groupe 2 - Analyse d'inference hors genre (MultiNLI)",
        "genere_le": now,
        "nb_artefacts": len(entries),
        "empreinte_metriques": fingerprint,
        "environnement": env,
        "artefacts": entries,
    }
    with open("audit/MANIFEST.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    with open("audit/ENVIRONMENT.txt", "w", encoding="utf-8") as f:
        f.write(f"Audit genere le {now}\n")
        f.write(f"Python      : {env['python']}\n")
        f.write(f"Plateforme  : {env['plateforme']} ({env['machine']})\n")
        f.write("Paquets     :\n")
        for k, v in packages.items():
            f.write(f"  {k:<18} {v}\n")
        f.write(f"Git         : {env['git']}\n")
        f.write(f"Empreinte des metriques : {fingerprint}\n")

    with open("audit/FINGERPRINT.txt", "w", encoding="utf-8") as f:
        f.write(fingerprint + "\n")

    print(f"Verification du rapport : {nb_checks} valeurs, "
          f"{ecarts} ecart(s) -> audit/VERIF_RAPPORT.txt")
    print(f"Manifeste : {len(entries)} artefacts -> audit/MANIFEST.json")
    print(f"Environnement -> audit/ENVIRONMENT.txt")
    print(f"Empreinte des metriques : {fingerprint}")
    if env["git"].get("depot"):
        print(f"Commit Git : {env['git']['commit'][:12]} "
              f"({len(env['git']['historique'])} commits)")
    else:
        print("Aucun depot Git detecte")
    return 1 if ecarts else 0


if __name__ == "__main__":
    raise SystemExit(main())
