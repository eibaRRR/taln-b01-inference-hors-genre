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
import re
import subprocess
import sys
import datetime
import importlib.metadata as md

TRACKED_DIRS = ["cleaned", "figures", "logs", "audit", "tables", "contenu", "logos"]
TRACKED_FILES = [
    "01_exploration.py", "02_preprocess.py", "03_compare_variants.py",
    "04_figures.py", "05_captures.py", "06_audit.py", "07_tables.py",
    "08_compile_report.py", "run_all.py", "RAPPORT.pdf", "RAPPORT.tex",
    "rapportCS.cls", "preambule.tex", "bibliography.bib",
    "exploration_stats.json", "preprocess_stats.json", "metrics.json",
    "examples_5.json", "exemples_quantite.json", "exemples_style.json",
    "diagnostics_jaccard_validation_matched.csv",
    "diagnostics_jaccard_validation_mismatched.csv",
    "README.md",
]
METRIC_FILES = ["exploration_stats.json", "preprocess_stats.json", "metrics.json"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fr_int(n):
    return f"{n:,}".replace(",", "\\,")


def fr_dec(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def verifier_rapport(now):
    """Relit les sources LaTeX et verifie que chaque valeur citee existe bien
    dans les fichiers de resultats. Ecrit audit/VERIF_RAPPORT.txt."""
    morceaux = []
    if os.path.exists("RAPPORT.tex"):
        morceaux.append(open("RAPPORT.tex", encoding="utf-8").read())
    for root, _, files in os.walk("contenu"):
        for fn in sorted(files):
            if fn.endswith(".tex"):
                morceaux.append(open(os.path.join(root, fn), encoding="utf-8").read())
    texte = "\n".join(morceaux)

    e = json.load(open("exploration_stats.json", encoding="utf-8"))
    p = json.load(open("preprocess_stats.json", encoding="utf-8"))
    m = json.load(open("metrics.json", encoding="utf-8"))
    checks = []

    def add(label, value):
        checks.append((label, value, value in texte))

    add("lignes d'entrainement", fr_int(e["splits"]["train"]["n"]))
    add("lignes matched", fr_int(e["splits"]["validation_matched"]["n"]))
    add("lignes mismatched", fr_int(e["splits"]["validation_mismatched"]["n"]))

    q = e["splits"]["train"]["qualite"]
    add("doublons d'entrainement", str(q["doublons_premise_hypothese"]))
    add("traits conditionnels", fr_int(q["trait_union_conditionnel"]))
    add("mojibake", fr_int(q["mojibake_probable"]))

    v1m = p["variantes"]["v1_minimal"]["validation_matched"]
    v1x = p["variantes"]["v1_minimal"]["validation_mismatched"]
    add("lignes modifiees v1 matched", fr_dec(v1m["pct_lignes_modifiees"], 1))
    add("lignes modifiees v1 mismatched", fr_dec(v1x["pct_lignes_modifiees"], 1))

    v2m = p["variantes"]["v2_agressif"]["validation_matched"]
    v2x = p["variantes"]["v2_agressif"]["validation_mismatched"]
    add("quantites deformees v2 matched", fr_int(v2m["lignes_quantite_deformee"]))
    add("quantites deformees v2 mismatched", fr_int(v2x["lignes_quantite_deformee"]))
    add("vocabulaire v2 matched", fr_int(v2m["apres"]["vocabulaire"]))
    add("lignes allongees v2", fr_int(v2x["lignes_ou_le_nombre_de_mots_augmente"]))

    mm = m["variantes"]
    add("macro-F1 v1 matched", fr_dec(mm["v1_minimal"]["validation_matched"]["macro_f1"]))
    add("macro-F1 v2 matched", fr_dec(mm["v2_agressif"]["validation_matched"]["macro_f1"]))
    add("macro-F1 v1 mismatched", fr_dec(mm["v1_minimal"]["validation_mismatched"]["macro_f1"]))
    add("macro-F1 v2 mismatched", fr_dec(mm["v2_agressif"]["validation_mismatched"]["macro_f1"]))
    add("AURC v1 matched", fr_dec(mm["v1_minimal"]["validation_matched"]["risque_couverture"]["aurc"]))
    add("AURC v1 mismatched", fr_dec(mm["v1_minimal"]["validation_mismatched"]["risque_couverture"]["aurc"]))

    pts = mm["v1_minimal"]["validation_matched"]["risque_couverture"]["points"]
    add("risque a couverture totale", fr_dec(pts[0]["risque"]))
    add("risque a 50 pourcent", fr_dec(pts[5]["risque"]))

    f1m = mm["v1_minimal"]["validation_matched"]["macro_f1"]
    f1x = mm["v1_minimal"]["validation_mismatched"]["macro_f1"]
    add("ecart entre splits", fr_dec(f1x - f1m))

    genres = []
    for split in ("validation_matched", "validation_mismatched"):
        genres += list(mm["v1_minimal"][split]["par_genre"].values())
    f1s = [g["macro_f1"] for g in genres]
    add("ecart entre genres", fr_dec(max(f1s) - min(f1s)))

    conf = mm["v1_minimal"]["validation_matched"]["matrice_confusion"]["valeurs"]
    add("neutres predits", fr_int(sum(row[1] for row in conf)))

    for ex in m["cinq_exemples"]:
        add("exemple " + ex["tag"], ex["pairID"])

    pages = None
    if os.path.exists("RAPPORT.log"):
        log = open("RAPPORT.log", encoding="utf-8", errors="replace").read()
        trouve = re.search(r"Output written on RAPPORT\.pdf \((\d+) pages", log)
        if trouve:
            pages = int(trouve.group(1))
    checks.append(("limite de 25 pages", str(pages), pages is not None and pages <= 25))

    lignes = [f"Verification du rapport LaTeX - {now}", ""]
    for label, valeur, ok in checks:
        lignes.append(f"{'OK   ' if ok else 'ECART'} {label:<32} {valeur}")
    ecarts = sum(1 for _, _, ok in checks if not ok)
    lignes.append("")
    if ecarts:
        lignes.append(f"{ecarts} ecart(s) : une valeur du rapport ne vient pas des resultats.")
    else:
        lignes.append(f"{len(checks)} valeurs verifiees, aucune divergence.")
    with open("audit/VERIF_RAPPORT.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")
    return ecarts, len(checks)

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

    ecarts, nb_checks = verifier_rapport(now)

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
