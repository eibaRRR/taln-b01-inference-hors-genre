"""One-shot conversion of linear.pkl checkpoints to the pickle-free format.

For each evaluation/models_seed<seed>/linear.pkl: load it once (trusted,
local artefacts only), rewrite it as linear.npz via
evaluate_nli.save_linear_npz, add thresholds/linear_iterations to
vocab.json from the matching results file, verify that the rebuilt model
gives bit-identical decision values on 200 mismatched pairs, then delete
the pickle. Aborts without deleting anything if equivalence fails.
"""
import json
import pickle
from pathlib import Path

import numpy as np

import evaluate_nli as ev

ROOT = Path(__file__).resolve().parent
import __main__
__main__.tokenize = ev.tokenize  # pickled vectorizers reference __main__.tokenize


def main():
    rows = [json.loads(l) for l in
            (ROOT / "cleaned/v1_minimal/validation_mismatched.jsonl").open(encoding="utf-8")][:200]
    pairs = ([r["premise"] for r in rows], [r["hypothesis"] for r in rows])
    for seed_dir in sorted((ROOT / "evaluation").glob("models_seed*")):
        pkl = seed_dir / "linear.pkl"
        if not pkl.exists():
            print(f"{seed_dir.name}: already converted (no linear.pkl), skipping.")
            continue
        seed = int(seed_dir.name.rsplit("seed", 1)[1])
        with pkl.open("rb") as stream:
            saved = pickle.load(stream)  # conversion-time only, trusted local artefact
        linear = object.__new__(ev.LinearNLI)
        linear.words, linear.classifier = saved["words"], saved["classifier"]
        ev.save_linear_npz(linear, seed_dir / "linear.npz")

        meta_path = seed_dir / "vocab.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        results_name = "results.json" if seed == 37411 else f"results_seed{seed}.json"
        results = json.loads((ROOT / "evaluation" / results_name).read_text(encoding="utf-8"))
        meta["thresholds"] = {k: v["threshold"] for k, v in results["models"].items()}
        meta["linear_iterations"] = int(linear.classifier.n_iter_.max())
        meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

        models, _meta = ev.load_saved_models(seed_dir, device="cpu")
        before = linear.predict(pairs)
        after = models["linear"].predict(pairs)
        diff = float(np.abs(before - after).max())
        if not np.array_equal(before, after):
            raise SystemExit(f"{seed_dir.name}: prediction mismatch (max diff {diff}), pickle kept.")
        pkl.unlink()
        print(f"{seed_dir.name}: linear.pkl -> linear.npz (identical predictions, pickle removed).")


if __name__ == "__main__":
    main()
