"""Aggregate macro-F1 across training seeds (inter-seed variation).

Reads evaluation/results.json (seed 37411) plus every results_seed<seed>.json
produced by `evaluate_nli.py --seed <seed>`, and writes per split/model
mean, standard deviation (ddof=1), min and max to
evaluation/seed_variation.json. Three seeds remain a small sample: the
standard deviation is reported as measured, not as a guarantee.
"""
import glob
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evaluation"
MODELS = ("linear", "alignment")
SPLITS = ("validation_matched", "validation_mismatched")


def main():
    files = [OUT / "results.json"] + sorted(
        Path(p) for p in glob.glob(str(OUT / "results_seed*.json")))
    runs = []
    for path in files:
        if path.exists():
            runs.append(json.loads(path.read_text(encoding="utf-8")))
    if not runs:
        raise SystemExit("No results*.json found in evaluation/")
    payload = {"seeds": len(runs), "seedValues": [r["seed"] for r in runs], "macroF1": {}}
    # Linear model: prefer the converged-solver retraining
    # (evaluation/linear_seeds.json) when present, so all seeds share the
    # same max_iter=1000 solver as the canonical run.
    linear_seeds_path = OUT / "linear_seeds.json"
    linear_seeds = json.loads(linear_seeds_path.read_text(encoding="utf-8")) \
        if linear_seeds_path.exists() else {}
    for split in SPLITS:
        payload["macroF1"][split] = {}
        for model in MODELS:
            if model == "linear" and linear_seeds:
                values = [float(linear_seeds[str(r["seed"])][split]) for r in runs]
            else:
                values = [float(r["splits"][split]["models"][model]["macroF1"]) for r in runs]
            payload["macroF1"][split][model] = {
                "values": values,
                "mean": float(np.mean(values)),
                "sd": float(np.std(values, ddof=1)) if len(values) > 1 else 0.0,
                "min": float(np.min(values)),
                "max": float(np.max(values)),
            }
            print(split, model, payload["macroF1"][split][model])
    out = OUT / "seed_variation.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(runs)} seeds)")


if __name__ == "__main__":
    main()
