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
import hashlib
import json
import os
import platform
import subprocess
import sys
import datetime
import importlib.metadata as md

TRACKED_DIRS = ["cleaned", "figures", "logs", "audit", "tables"]
TRACKED_FILES = [
    "01_exploration.py", "02_preprocess.py", "03_compare_variants.py",
    "04_figures.py", "05_captures.py", "06_audit.py", "07_tables.py",
    "08_compile_report.py", "run_all.py", "RAPPORT.pdf",
    "exploration_stats.json", "preprocess_stats.json", "metrics.json",
    "examples_5.json", "exemples_quantite.json", "exemples_style.json",
    "diagnostics_jaccard_validation_matched.csv",
    "diagnostics_jaccard_validation_mismatched.csv",
    "RAPPORT.md", "RAPPORT.tex", "README.md", "pipeline.html",
]
METRIC_FILES = ["exploration_stats.json", "preprocess_stats.json", "metrics.json"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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
    os.makedirs("audit", exist_ok=True)
    now = datetime.datetime.now().isoformat(timespec="seconds")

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

    print(f"Manifeste : {len(entries)} artefacts -> audit/MANIFEST.json")
    print(f"Environnement -> audit/ENVIRONMENT.txt")
    print(f"Empreinte des metriques : {fingerprint}")
    if env["git"].get("depot"):
        print(f"Commit Git : {env['git']['commit'][:12]} "
              f"({len(env['git']['historique'])} commits)")
    else:
        print("Aucun depot Git detecte")


if __name__ == "__main__":
    main()
