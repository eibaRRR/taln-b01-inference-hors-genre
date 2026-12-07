# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Orchestrateur : execute toute la chaine, journalise chaque etape, enregistre
l'historique des executions.

Usage : python run_all.py
        python run_all.py --skip 01_exploration.py   (rejouer a partir d'une etape)

Sorties : logs/<run_id>/*.log, logs/<run_id>/run.json, audit/HISTORY.jsonl
"""
import json
import os
import subprocess
import sys
import time
import datetime
import platform

STEPS = [
    ("01_exploration.py", "Exploration du corpus, 5 exemples"),
    ("02_preprocess.py", "Pretraitement V1/V2, avant/apres"),
    ("03_compare_variants.py", "Metriques, sonde, risque-couverture"),
    ("04_figures.py", "Figures du rapport"),
    ("05_captures.py", "Captures d'ecran des journaux"),
    ("06_audit.py", "Manifeste d'audit (avant tableaux)"),
    ("07_tables.py", "Tableaux LaTeX generes depuis les donnees"),
    ("08_compile_report.py", "Compilation du rapport PDF"),
    ("06_audit.py", "Manifeste d'audit final (couvre tableaux et PDF)"),
]


def main():
    skip_index = 0
    if "--skip" in sys.argv:
        skip_name = sys.argv[sys.argv.index("--skip") + 1]
        names = [s for s, _ in STEPS]
        if skip_name not in names:
            raise SystemExit(f"Etape inconnue : {skip_name}")
        skip_index = names.index(skip_name)

    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    logdir = os.path.join("logs", run_id)
    os.makedirs(logdir, exist_ok=True)
    with open(os.path.join(logdir, "steps.jsonl"), "w", encoding="utf-8"):
        pass  # un identifiant de run ne doit jamais melanger deux executions
    os.makedirs("audit", exist_ok=True)

    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"

    print(f"Execution {run_id} — {len(STEPS)} etapes")
    records = []
    started = time.time()
    failed = False

    for i, (script, description) in enumerate(STEPS):
        if i < skip_index:
            print(f"  [ignore] {script}")
            continue
        t0 = time.time()
        proc = subprocess.run([sys.executable, script], capture_output=True,
                              text=True, encoding="utf-8", errors="replace", env=env)
        dur = time.time() - t0
        log_path = os.path.join(logdir, script.replace(".py", ".log"))
        if os.path.exists(log_path):
            log_path = os.path.join(logdir, script.replace(".py", "_final.log"))
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"# {script} — {description}\n")
            f.write(f"# debut : {datetime.datetime.now().isoformat(timespec='seconds')}\n")
            f.write(f"# duree : {dur:.2f} s\n")
            f.write(f"# code de sortie : {proc.returncode}\n\n")
            f.write(proc.stdout)
            if proc.stderr:
                f.write("\n# --- stderr ---\n")
                f.write(proc.stderr)
        rec = {"etape": script, "description": description,
               "code_sortie": proc.returncode, "duree_s": round(dur, 2),
               "journal": log_path.replace("\\", "/"),
               "octets_journal": os.path.getsize(log_path)}
        records.append(rec)
        with open(os.path.join(logdir, "steps.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        status = "OK " if proc.returncode == 0 else "ECHEC"
        print(f"  [{status}] {script:<26} {dur:7.2f} s  -> {log_path}")
        if proc.returncode != 0:
            failed = True
            print(proc.stdout[-2000:])
            print(proc.stderr[-2000:])
            break

    total = time.time() - started
    run = {
        "run_id": run_id,
        "debut": datetime.datetime.now().isoformat(timespec="seconds"),
        "duree_totale_s": round(total, 2),
        "python": sys.version.split()[0],
        "plateforme": platform.platform(),
        "etapes": records,
        "statut": "echec" if failed else "succes",
    }
    with open(os.path.join(logdir, "run.json"), "w", encoding="utf-8") as f:
        json.dump(run, f, ensure_ascii=False, indent=2)

    with open("audit/HISTORY.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(run, ensure_ascii=False) + "\n")

    print(f"Termine en {total:.1f} s — statut : {run['statut']}")
    print(f"Historique : audit/HISTORY.jsonl  |  journaux : {logdir}/")

    with open(os.path.join(logdir, "summary.txt"), "w", encoding="utf-8") as f:
        f.write(f"Execution {run_id} : {len(records)} etapes executees\n")
        for rec in records:
            f.write(f"[{'OK ' if rec['code_sortie'] == 0 else 'ECHEC'}] "
                    f"{rec['etape']:<26} {rec['duree_s']:7.2f} s  -> {rec['journal']}\n")
        f.write(f"Termine en {total:.1f} s - statut : {run['statut']}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
