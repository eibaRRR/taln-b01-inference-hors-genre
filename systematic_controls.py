"""Systematic style controls on a stratified sample (replaces hand-picked cases).

The eight original control cases were chosen by hand, so no genre-level rate
could be drawn from them. This script samples 100 mismatched pairs per genre
(500 pairs, deterministic seed), removes punctuation from the premise (a
meaning-preserving surface change that keeps the gold label), and measures
accuracy and prediction stability per model. Output:
evaluation/systematic_controls.json. The four hand-built quantity cases are
unchanged; numeric perturbations have no automatically known gold label, so
they stay a qualitative check.
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from scipy.special import softmax

from threadpoolctl import threadpool_limits

import evaluate_nli as ev
from model_loader import ROOT, default_seed_dir, load_models

THREADS = ev.THREADS
PER_GENRE = 100


def strip_punctuation(text):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text)).strip()


def main():
    # Same BLAS thread limit as evaluate_nli.py (see solver_check.py).
    with threadpool_limits(limits=THREADS):
        _run()


def _run():
    parser = argparse.ArgumentParser(description="Run systematic punctuation-removal controls.")
    parser.add_argument("--seed-dir", default=None)
    parser.add_argument("--per-genre", type=int, default=PER_GENRE)
    parser.add_argument("--out", default="evaluation/systematic_controls.json")
    args = parser.parse_args()

    torch.set_num_threads(THREADS)
    seed_dir = Path(args.seed_dir) if args.seed_dir else default_seed_dir()
    models, temperatures = load_models(seed_dir)

    rows = [json.loads(line) for line in
            (ROOT / "cleaned/v1_minimal/validation_mismatched.jsonl").open(encoding="utf-8")]
    by_genre = defaultdict(list)
    for i, row in enumerate(rows):
        by_genre[row["genre"]].append(i)
    rng = np.random.default_rng(37411)
    sample_idx = []
    for genre in sorted(by_genre):
        sample_idx.extend(sorted(rng.choice(by_genre[genre], size=args.per_genre, replace=False).tolist()))
    sample = [rows[i] for i in sample_idx]
    y = np.array([row["label"] for row in sample])
    genres = [row["genre"] for row in sample]
    original = ([row["premise"] for row in sample], [row["hypothesis"] for row in sample])
    altered = ([strip_punctuation(row["premise"]) for row in sample], [row["hypothesis"] for row in sample])

    results = {"n": len(sample), "perGenre": args.per_genre, "punctuation": {}, "byGenre": {}}
    predictions = {}
    for key, model in models.items():
        pred_original = softmax(model.predict(original) / temperatures[key], axis=1).argmax(1)
        pred_altered = softmax(model.predict(altered) / temperatures[key], axis=1).argmax(1)
        predictions[key] = (pred_original, pred_altered)
        results["punctuation"][key] = {
            "accuracyOriginal": float((pred_original == y).mean()),
            "accuracy": float((pred_altered == y).mean()),
            "stability": float((pred_altered == pred_original).mean()),
        }
        print(key, results["punctuation"][key], flush=True)
    for genre in sorted(set(genres)):
        mask = np.array([g == genre for g in genres])
        results["byGenre"][genre] = {}
        for key, (pred_original, pred_altered) in predictions.items():
            results["byGenre"][genre][key] = {
                "accuracy": float((pred_altered[mask] == y[mask]).mean()),
                "stability": float((pred_altered[mask] == pred_original[mask]).mean()),
            }
    results["artefacts"] = str(seed_dir.relative_to(ROOT))
    out = ROOT / args.out
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out} (n={len(sample)})")


if __name__ == "__main__":
    main()
