# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Orchestrateur : execute toute la chaine, journalise chaque etape, enregistre
l'historique des executions.

Usage : python run_all.py
        python run_all.py --skip evaluate_nli.py   (rejouer a partir d'une etape)

Sorties : logs/<run_id>/*.log, logs/<run_id>/run.json, audit/HISTORY.jsonl
"""
import argparse
import json
import os
import subprocess
import sys
import time
import datetime
import platform
from pathlib import Path

STEPS = [
    # Chaine actuelle du rapport NLI (resultats canoniques, graine 37411) :
    # 02_preprocess produit les exports nettoyés, 06_audit le manifeste et
    # audit/engineering.json, evaluate_nli.py entraîne A/B et écrit
    # evaluation/results.json + predictions.csv.gz, verify_nli.py les
    # recompute, report_metrics.py produit diagnostics (intervalles
    # Bonferroni par genre, sensibilité au coût) et les figures
    # vectorielles figures/nli/, 08_compile régénère les tables et le PDF.
    # Les scripts historiques 01/03/04/05/07/09 (sonde lexicale, anciennes
    # figures/tables/interface) sont archives dans legacy/ et ne font plus
    # partie de la chaine par défaut.
    ("02_preprocess.py", "Pretraitement V1/V2 et exports nettoyes"),
    ("06_audit.py", "Manifeste d'audit et statistiques du corpus"),
    ("evaluate_nli.py", "Entrainement A/B et predictions canoniques"),
    ("verify_nli.py", "Verification des predictions contre le corpus"),
    ("report_metrics.py", "Diagnostics, intervalles corriges et figures NLI"),
    ("08_compile_report.py", "Compilation du rapport PDF"),
]
# Etapes optionnelles (hors chaine par defaut, artefacts requis) :
#   python evaluate_nli.py --seed 37412 --save-models
#   python evaluate_nli.py --seed 37413 --save-models
#   python seed_variation.py        -> evaluation/seed_variation.json
#   python measure_latency.py       -> evaluation/latency.json (batch de 1)
#   python systematic_controls.py   -> evaluation/systematic_controls.json
#   python solver_check.py          -> evaluation/solver_check.json (borne solveur A)
#   python retrain_linear_seeds.py  -> evaluation/linear_seeds.json (A par graine)


def main():
    names = [script for script, _ in STEPS]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip", choices=list(dict.fromkeys(names)), help="Rejoue à partir de cette étape.")
    args = parser.parse_args()
    skip_index = names.index(args.skip) if args.skip else 0
    os.chdir(Path(__file__).resolve().parent)

    started_at = datetime.datetime.now()
    run_id = started_at.strftime("%Y%m%d-%H%M%S-%f")
    logdir = os.path.join("logs", run_id)
    os.makedirs(logdir, exist_ok=False)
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
        flags = ["--preliminaire"] if script == "06_audit.py" and i == names.index(script) else []
        proc = subprocess.run([sys.executable, script, *flags], capture_output=True,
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
        "debut": started_at.isoformat(timespec="seconds"),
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
