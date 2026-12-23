"""Independently recompute the final metrics from the row-level prediction archive."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, log_loss

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "evaluation/results.json"
ARCHIVE = ROOT / "evaluation/predictions.csv.gz"
MODELS = ("linear", "alignment")
SPLITS = ("validation_matched", "validation_mismatched")


def check(condition, description):
    if not condition:
        raise ValueError(description)


def close(got, expected, description):
    check(math.isclose(got, expected, rel_tol=1e-6, abs_tol=1e-8),
          f"{description}: got {got}, expected {expected}")


def source_rows(split):
    path = ROOT / "cleaned/v1_minimal" / (split + ".jsonl")
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def main():
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    with ARCHIVE.open("rb") as handle:
        check(hashlib.file_digest(handle, "sha256").hexdigest() == results["predictionArchiveSha256"],
              "Prediction archive fingerprint mismatch")
    inputs = {split: source_rows(split) for split in SPLITS}
    predictions = {(split, model): [] for split in SPLITS for model in MODELS}
    with gzip.open(ARCHIVE, "rt", newline="", encoding="utf-8") as handle:
        for record in csv.DictReader(handle):
            key = (record["split"], record["model"])
            index = int(record["row"])
            check(index == len(predictions[key]), f"Missing, duplicated or out-of-order row: {key} {index}")
            row = inputs[key[0]][index]
            check((record["pair_id"], record["genre"], int(record["gold"])) ==
                  (row["pairID"], row["genre"], row["label"]), f"Source misalignment: {key} {index}")
            predictions[key].append([float(record[f"p_{name}"]) for name in results["classes"]])
    verified = 0
    for split, source in inputs.items():
        reference = results["splits"][split]
        y = np.array([row["label"] for row in source])
        genres = np.array([row["genre"] for row in source])
        probabilities = {}
        for model, metrics in reference["models"].items():
            p = np.array(predictions[split, model])
            check(p.shape == (len(source), 3), f"Invalid dimensions for {split}/{model}")
            check(np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all() and
                  np.allclose(p.sum(axis=1), 1), "Invalid probability")
            probabilities[model] = p
            pred = p.argmax(axis=1)
            matrix = confusion_matrix(y, pred, labels=[0, 1, 2])
            check(matrix.tolist() == metrics["matrix"], "Confusion matrix mismatch")
            close(accuracy_score(y, pred), metrics["accuracy"], "Accuracy")
            close(f1_score(y, pred, labels=[0, 1, 2], average="macro"), metrics["macroF1"], "Macro-F1")
            close(log_loss(y, p, labels=[0, 1, 2]), metrics["nll"], "Calibrated log loss")
            close(np.square(np.eye(3)[y] - p).sum(axis=1).mean(), metrics["brier"], "Brier")
            for genre, details in reference["genres"].items():
                mask = genres == genre
                close(f1_score(y[mask], pred[mask], labels=[0, 1, 2], average="macro"),
                      details["models"][model], "Genre macro-F1")
            score = p.max(axis=1)
            previous = 0
            eligible_order = sorted(zip(score, y != pred, strict=True), reverse=True)
            cursor = cumulative_errors = 0
            area = 0.0
            while cursor < len(source):
                threshold = eligible_order[cursor][0]
                while cursor < len(source) and eligible_order[cursor][0] == threshold:
                    cumulative_errors += int(eligible_order[cursor][1])
                    cursor += 1
                area += (cursor-previous)/len(source) * cumulative_errors/cursor
                previous = cursor
            close(area, metrics["curve"]["aurc"], "Tie-preserving AURC")
            for point in [*metrics["curve"]["points"], metrics["rejection"]]:
                mask = score >= point["threshold"]
                check(int(mask.sum()) == point["accepted"], "Threshold coverage count mismatch")
                close(mask.mean(), point["coverage"], "Threshold coverage")
                if mask.any():
                    close((y[mask] != pred[mask]).mean(), point["risk"], "Threshold risk")
                else:
                    check(point["risk"] is None, "Risk is undefined with no retained rows")
            verified += len(source)
        close(np.mean(probabilities["linear"].argmax(1) != probabilities["alignment"].argmax(1)),
              reference["disagreementRate"], "Disagreement")
    for item in results["examples"]:
        for model, record in item["models"].items():
            p = predictions[item["split"], model][item["row"]]
            check(p == record["probabilities"], "Case probability mismatch")
            check(int(np.argmax(p)) == record["prediction"], "Case class mismatch")
    print(f"{verified:,} prediction rows verified against source metadata, probabilities and recomputed metrics.")


if __name__ == "__main__":
    main()
