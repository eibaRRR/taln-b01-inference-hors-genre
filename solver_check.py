"""Solver check for model A: does LogisticRegression converge with more iterations?

Trains LinearNLI on the same fit partition as evaluate_nli.py, with
max_iter=1000 (instead of the canonical 120) and compares macro-F1 on both
validation splits against the canonical run (120 iterations, stopped at the
bound). Writes evaluation/solver_check.json. This script does not modify the
canonical results; it only measures the effect of the iteration bound.
"""
import json
import time
from pathlib import Path

import numpy as np
import torch
from datasets import load_dataset
from scipy.special import softmax

from threadpoolctl import threadpool_limits

import evaluate_nli as ev
from multinli_source import DATASET, REVISION

ROOT = Path(__file__).resolve().parent


def main():
    # Same BLAS thread limit as evaluate_nli.py: without it, thread-count
    # changes alone shifted model A macro-F1 by up to 0.002 between scripts.
    with threadpool_limits(limits=ev.THREADS):
        _run()


def _run():
    torch.set_num_threads(ev.THREADS)
    source = load_dataset(DATASET, revision=REVISION)
    data, _training_premises = ev.load_train(source)
    pairs = {name: ev.raw_fields(rows) for name, rows in data.items()}
    labels = {name: np.array([r["label"] for r in rows]) for name, rows in data.items()}

    model = ev.LinearNLI()
    model.classifier.set_params(max_iter=1000)
    started = time.perf_counter()
    model.fit(pairs["fit"], labels["fit"])
    train_seconds = time.perf_counter() - started
    iterations = int(model.classifier.n_iter_.max())
    print(f"max_iter=1000 -> converged in {iterations} iterations, {train_seconds:.1f}s")

    payload = {"maxIterBound": 1000, "iterationsUsed": iterations,
               "trainSeconds": train_seconds, "splits": {}}
    canon = json.loads((ROOT / "evaluation/results.json").read_text(encoding="utf-8"))
    for split in ev.SPLITS:
        rows = list(source[split].select_columns(["premise", "hypothesis", "label"]))
        pair = ev.raw_fields(rows)
        y = np.array([r["label"] for r in rows])
        prob = softmax(model.predict(pair).astype(np.float64), axis=1)
        f1 = float(ev.macro_f1(ev.confusion(y, prob.argmax(axis=1))))
        canon_f1 = canon["splits"][split]["models"]["linear"]["macroF1"]
        payload["splits"][split] = {
            "macroF1_maxiter1000": f1,
            "macroF1_canon120": canon_f1,
            "delta": f1 - canon_f1,
        }
        print(split, payload["splits"][split])
    out = ROOT / "evaluation/solver_check.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
