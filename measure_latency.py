"""Measure single-pair inference latency (batch size 1) on CPU.

The report's batch timings (seconds per 1,000 pairs) do not describe the
latency of one isolated pair, which includes tokenisation/encoding overhead
per call. This script times model.predict() on single pairs, after a warmup,
and writes median/p95 statistics to evaluation/latency.json.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from threadpoolctl import threadpool_limits

import evaluate_nli as ev
from model_loader import ROOT, default_seed_dir, load_models

THREADS = ev.THREADS


def main():
    # Same BLAS thread limit as evaluate_nli.py (see solver_check.py).
    with threadpool_limits(limits=THREADS):
        _run()


def _run():
    parser = argparse.ArgumentParser(description="Measure single-pair CPU latency per model.")
    parser.add_argument("--seed-dir", default=None, help="Artefact directory (default: first available models_seed<seed>).")
    parser.add_argument("--n", type=int, default=200, help="Number of single pairs to time.")
    parser.add_argument("--out", default="evaluation/latency.json")
    args = parser.parse_args()

    torch.set_num_threads(THREADS)
    seed_dir = Path(args.seed_dir) if args.seed_dir else default_seed_dir()
    models, _temperatures = load_models(seed_dir)

    rows = [json.loads(line) for line in
            (ROOT / "cleaned/v1_minimal/validation_mismatched.jsonl").open(encoding="utf-8")]
    rng = np.random.default_rng(37411)
    indices = rng.choice(len(rows), size=args.n, replace=False)
    sample = [rows[i] for i in sorted(indices)]

    results = {}
    for key, model in models.items():
        # Warmup calls (allocator/JIT-free paths, vocabulary transforms).
        for row in sample[:5]:
            model.predict(([row["premise"]], [row["hypothesis"]]))
        times_ms = []
        for row in sample:
            started = time.perf_counter()
            model.predict(([row["premise"]], [row["hypothesis"]]))
            times_ms.append((time.perf_counter() - started) * 1000)
        times = np.asarray(times_ms)
        results[key] = {
            "n": int(len(times)),
            "medianMs": float(np.median(times)),
            "p95Ms": float(np.quantile(times, .95)),
            "meanMs": float(times.mean()),
            "minMs": float(times.min()),
            "maxMs": float(times.max()),
        }
        print(key, results[key], flush=True)

    payload = {**results, "device": "cpu", "threads": THREADS,
               "artefacts": str(seed_dir.relative_to(ROOT))}
    out = ROOT / args.out
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
