"""Load fitted artefacts saved by evaluate_nli.py --save-models.

Scripts that need a trained model (latency, systematic controls) use this
loader instead of retraining, so every measured run is tied to one saved
artefact directory: evaluation/models_seed<seed>/. Artefacts are plain
arrays (linear.npz) plus a weights-only torch state dict; no pickle
deserialization is involved anywhere in the loading path.
"""
from pathlib import Path

import evaluate_nli as ev

ROOT = Path(__file__).resolve().parent


def load_models(seed_dir):
    models, meta = ev.load_saved_models(Path(seed_dir), device="cpu")
    return models, meta["temperatures"]


def default_seed_dir(preferred=(37411, 37412, 37413)):
    base = ROOT / "evaluation"
    for seed in preferred:
        candidate = base / f"models_seed{seed}"
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "No saved model directory found. Run: python evaluate_nli.py --seed 37411 --save-models")
