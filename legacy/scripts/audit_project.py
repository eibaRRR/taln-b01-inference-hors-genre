"""Audit the B01 corpus, exports, historical metrics and submission artifacts."""
import csv
import hashlib
import importlib
import json
from collections import Counter, defaultdict
from itertools import combinations, zip_longest
from pathlib import Path

import numpy as np
from datasets import load_dataset
from multinli_source import DATASET, REVISION

ROOT = Path(__file__).resolve().parent
SPLITS = ("train", "validation_matched", "validation_mismatched")
LABELS = ("entailment", "neutral", "contradiction")
PREP = importlib.import_module("02_preprocess")
PROBE = importlib.import_module("03_compare_variants")
VARIANTS = tuple(PREP.VARIANTS)
EXPECTED = dict(zip(SPLITS, (392702, 9815, 9832)))
FIELDS = ("pairID", "genre", "label", "premise", "hypothesis")


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def normalized(text):
    return " ".join(text.split())


def count_duplicates(values):
    groups = Counter(values)
    return {"groups": sum(count > 1 for count in groups.values()),
            "extra": sum(count - 1 for count in groups.values())}


def threshold_curve(labels, predictions, scores):
    """Keep score ties intact, using the exact attainable coverage at each threshold."""
    groups = defaultdict(lambda: [0, 0])
    for label, predicted, score in zip(labels, predictions, scores, strict=True):
        entry = groups[round(float(score), 12)]
        entry[0] += 1
        entry[1] += int(label != predicted)
    accepted = errors = 0
    area = 0.0
    points = []
    for score, (count, wrong) in sorted(groups.items(), reverse=True):
        accepted += count
        errors += wrong
        risk = errors / accepted
        points.append({"threshold": score, "coverage": accepted / len(labels),
                       "risk": risk, "accepted": accepted})
        area += risk * count / len(labels)
    return {"points": points, "aurc": area, "maxTie": max(count for count, _ in groups.values())}


def confusion_and_f1(actual, prediction):
    """Use counts directly, independently of the historical metric formatter."""
    matrix = np.bincount(actual * 3 + prediction, minlength=9).reshape(3, 3)
    return matrix, f1(matrix)


def f1(matrix):
    tp = np.diagonal(matrix, axis1=-2, axis2=-1)
    total = matrix.sum(axis=-1) + matrix.sum(axis=-2)
    return np.divide(2 * tp, total, out=np.zeros_like(tp, dtype=float), where=total > 0).mean(axis=-1)


def cluster_intervals(rows, true, predictions, groups, seed):
    """Resample exact source premises; use identical resamples for both variants."""
    buckets = defaultdict(list)
    for index in groups:
        buckets[normalized(rows[index]["premise"]).casefold()].append(index)
    counts = np.zeros((len(buckets), 2, 9), dtype=np.int32)
    for i, indices in enumerate(buckets.values()):
        for v, pred in enumerate(predictions):
            counts[i, v] = np.bincount(true[indices] * 3 + pred[indices], minlength=9)
    generator = np.random.default_rng(seed)
    scores = []
    for _ in range(20):
        idx = generator.integers(0, len(buckets), size=(50, len(buckets)))
        scores.extend(f1(counts[idx].sum(axis=1).reshape(-1, 2, 3, 3)))
    samples = np.asarray(scores)
    intervals = np.quantile(np.column_stack((samples, samples[:, 1] - samples[:, 0])), [.025, .975], axis=0)
    return {"clusters": len(buckets), "draws": len(samples),
            "v1_minimal": intervals[:, 0].tolist(), "v2_agressif": intervals[:, 1].tolist(),
            "delta": intervals[:, 2].tolist()}


def main():
    source = load_dataset(DATASET, revision=REVISION)
    old_metrics = read("metrics.json")["variantes"]
    old_preprocess = read("preprocess_stats.json")["variantes"]
    old_exploration = read("exploration_stats.json")["splits"]
    audit = {"source": {"dataset": DATASET, "revision": REVISION}, "splits": {},
             "crossSplit": {}, "exports": {}, "examples": [], "manifest": {}}
    fingerprints = {}
    failures = []
    for split in SPLITS:
        # Limit the in-memory materialization to fields used by the audit.
        rows = list(source[split].select_columns([*FIELDS, "promptID"]))
        print(f"{split}: {len(rows):,} rows", flush=True)
        by_genre = defaultdict(Counter)
        for row in rows:
            by_genre[row["genre"]][row["label"]] += 1
        keys = [tuple(row[field] for field in FIELDS[-2:]) for row in rows]
        labels_by_pair = defaultdict(set)
        for key, row in zip(keys, rows, strict=True):
            labels_by_pair[key].add(row["label"])
        ids = defaultdict(list)
        for i, row in enumerate(rows):
            ids[row["pairID"]].append(i)
        collisions = {key: index for key, index in ids.items() if len(index) > 1}
        audit["splits"][split] = {
            "rows": len(rows), "genres": {g: [c[i] for i in range(3)] for g, c in sorted(by_genre.items())},
            "empty": {field: sum(not row[field].strip() for row in rows) for field in FIELDS[-2:]},
            "labels": [sum(c[i] for c in by_genre.values()) for i in range(3)],
            "invalidLabels": sum(row["label"] not in (0, 1, 2) for row in rows),
            "pairIds": count_duplicates(row["pairID"] for row in rows),
            "idCollisionDetails": [{"pairID": key, "rows": index,
                                   "labels": [rows[i]["label"] for i in index]}
                                  for key, index in sorted(collisions.items())] if split != "train" else [],
            "exactPairs": count_duplicates(keys),
            "conflictingExactPairs": sum(len(values) > 1 for values in labels_by_pair.values()),
        }
        fingerprints[split] = {
            "pairIDs": set(ids),
            "promptIDs": {row["promptID"] for row in rows},
            "premisesNormalized": {normalized(key[0]).casefold() for key in keys},
            "pairsNormalized": {(normalized(p).casefold(), normalized(h).casefold()) for p, h in keys},
        }
        stats = audit["splits"][split]
        if (len(rows) != EXPECTED[split] or any(stats["empty"].values()) or stats["invalidLabels"]
                or stats["labels"] != [old_exploration[split]["labels"][name] for name in LABELS]):
            failures.append(f"source integrity: {split}")
        if split == "train":
            continue
        audit["exports"][split] = {}
        true = np.array([row["label"] for row in rows])
        all_predictions = []
        for v, transform in PREP.VARIANTS.items():
            cleaned_path = ROOT / "cleaned" / v / f"{split}.jsonl"
            clean_rows = []
            with cleaned_path.open(encoding="utf-8") as handle:
                clean_rows.extend(map(json.loads, handle))
            mismatches = changed = empty = non_idempotent = 0
            gains_neg = losses_neg = qty_marker_changes = 0
            for raw, cleaned in zip_longest(rows, clean_rows):
                if raw is None or cleaned is None:
                    mismatches += 1
                    continue
                want = {field: raw[field] for field in FIELDS[:3]}
                want["label_name"] = LABELS[raw["label"]]
                for field in FIELDS[-2:]:
                    want[field] = transform(raw[field])
                changed += any(raw[field] != cleaned[field] for field in FIELDS[-2:])
                mismatches += want != cleaned
                empty += any(not cleaned[field].strip() for field in FIELDS[-2:])
                non_idempotent += any(transform(cleaned[field]) != cleaned[field] for field in FIELDS[-2:])
                for field in FIELDS[-2:]:
                    before, after = raw[field], cleaned[field]
                    neg_before = bool(PREP.NEG.search(before.replace("\u2019", "'")))
                    neg_after = bool(PREP.NEG.search(after))
                    gains_neg += not neg_before and neg_after
                    losses_neg += neg_before and not neg_after
                    qty_marker_changes += PREP.QTY.findall(before.lower()) != PREP.QTY.findall(after.lower())
            preds, score, jaccard = map(np.asarray, zip(*[
                PROBE.sonde(row["premise"], row["hypothesis"]) for row in clean_rows
            ], strict=True))
            preds = preds.astype(int)
            all_predictions.append(preds)
            matrix, macro = confusion_and_f1(true, preds)
            previous = old_metrics[v][split]
            expected_changed = old_preprocess[v][split]["lignes_modifiees"]
            if (mismatches or changed != expected_changed or abs(macro - previous["macro_f1"]) > .0001
                    or previous["matrice_confusion"]["valeurs"] != matrix.tolist()):
                failures.append(f"validation export or metrics: {split} {v}")
            genre_f1 = {}
            for genre in by_genre:
                mask = np.array([row["genre"] == genre for row in rows])
                genre_f1[genre] = confusion_and_f1(true[mask], preds[mask])[1]
                if abs(genre_f1[genre] - previous["par_genre"][genre]["macro_f1"]) > .0001:
                    failures.append(f"genre metric: {split} {v} {genre}")
            csv_mismatches = None
            if v == "v1_minimal":
                with (ROOT / f"diagnostics_jaccard_{split}.csv").open(encoding="utf-8", newline="") as handle:
                    expected_csv = [
                        [r["pairID"], r["genre"], str(r["label"]), f"{j:.4f}", f"{c:.4f}", str(p)]
                        for r, p, c, j in zip(clean_rows, preds, score, jaccard, strict=True)
                    ]
                    reader = csv.reader(handle)
                    header = next(reader)
                    csv_mismatches = int(header != ["pairID", "genre", "label", "jaccard", "confiance", "prediction"])
                    csv_mismatches += sum(a != b for a, b in zip_longest(reader, expected_csv))
                    if csv_mismatches:
                        failures.append(f"diagnostic CSV: {split}")
            audit["exports"][split][v] = {
                "rows": len(clean_rows), "verifiedMismatches": mismatches, "changed": changed, "emptyAfter": empty,
                "nonIdempotentRows": non_idempotent, "negationMarkerFieldsLost": losses_neg,
                "negationMarkerFieldsGained": gains_neg, "quantityMarkerFieldsChanged": qty_marker_changes,
                "macroF1": macro, "genreF1": genre_f1, "curve": threshold_curve(true, preds, score),
                "csvMismatches": csv_mismatches, "sha256": digest(cleaned_path),
                "exactPairs": count_duplicates((r["premise"], r["hypothesis"]) for r in clean_rows),
            }
        audit["exports"][split]["bootstrap"] = cluster_intervals(rows, true, all_predictions, range(len(rows)), seed=735)
        if split == "validation_matched":
            for example in read("examples_5.json"):
                matches = ids[example["pairID"]]
                if len(matches) != 1 or any(example[field] != rows[matches[0]][field] for field in FIELDS):
                    failures.append(f"example lookup: {example['pairID']}")
                audit["examples"].append({
                    **example,
                    "variants": {v: {"premise": fn(example["premise"]), "hypothesis": fn(example["hypothesis"])}
                                 for v, fn in PREP.VARIANTS.items()},
                })
    for a, b in combinations(SPLITS, 2):
        audit["crossSplit"][f"{a}/{b}"] = {
            key: len(values & fingerprints[b][key]) for key, values in fingerprints[a].items()
        }
    old_manifest = read("audit/MANIFEST.json")
    audited_files = old_manifest["artefacts"]
    mismatches = []
    for entry in audited_files:
        path = ROOT / entry["chemin"]
        if not path.is_file() or digest(path) != entry["sha256"]:
            mismatches.append({"path": entry["chemin"], "type": "changed" if path.is_file() else "missing"})
    audit["manifest"] = {"filesChecked": len(audited_files), "mismatches": mismatches,
                         "revision": old_manifest["environnement"]["git"]["commit"]}
    audit["failures"] = failures
    out = ROOT / "audit" / "engineering.json"
    out.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{out.name}: {len(failures)} integrity failures; {len(mismatches)} legacy manifest differences", flush=True)
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
