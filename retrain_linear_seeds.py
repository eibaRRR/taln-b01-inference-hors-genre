"""Retrain model A (linear) for each seed with the converged solver.

Model A is deterministic given the training data (lbfgs), which the three
canonical seed runs suggested but did not prove for the converged solver.
This script refits only the logistic regression (shared TF-IDF features are
computed once) for seeds 37411/37412/37413 and writes macro-F1 per split to
evaluation/linear_seeds.json, used by seed_variation.py for the linear model.
"""
import json
import time
from pathlib import Path

import numpy as np
import torch
from datasets import load_dataset
from sklearn.linear_model import LogisticRegression

from threadpoolctl import threadpool_limits

import evaluate_nli as ev
from multinli_source import DATASET, REVISION

ROOT = Path(__file__).resolve().parent
SEEDS = (37411, 37412, 37413)


def main():
    # Same BLAS thread limit as evaluate_nli.py (see solver_check.py).
    with threadpool_limits(limits=ev.THREADS):
        _run()


def _run():
    torch.set_num_threads(ev.THREADS)
    source = load_dataset(DATASET, revision=REVISION)
    data, _ = ev.load_train(source)
    pairs = {name: ev.raw_fields(rows) for name, rows in data.items()}
    labels = {name: np.array([r["label"] for r in rows]) for name, rows in data.items()}

    base = ev.LinearNLI()
    base.words.fit(pairs["fit"][0] + pairs["fit"][1])
    print("Shared TF-IDF fitted.", flush=True)
    fit_features = base.features(pairs["fit"])
    split_features = {}
    split_rows = {}
    for split in ev.SPLITS:
        rows = list(source[split].select_columns(["premise", "hypothesis", "label"]))
        split_rows[split] = np.array([r["label"] for r in rows])
        split_features[split] = base.features(ev.raw_fields(rows))

    payload = {}
    for seed in SEEDS:
        started = time.perf_counter()
        clf = LogisticRegression(C=4, max_iter=1000, tol=.0003, random_state=seed)
        clf.fit(fit_features, labels["fit"])
        entry = {"iterations": int(clf.n_iter_.max()), "seconds": time.perf_counter() - started}
        for split in ev.SPLITS:
            pred = clf.decision_function(split_features[split]).argmax(axis=1)
            entry[split] = float(ev.macro_f1(ev.confusion(split_rows[split], pred)))
        payload[str(seed)] = entry
        print(seed, entry, flush=True)

    out = ROOT / "evaluation/linear_seeds.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
