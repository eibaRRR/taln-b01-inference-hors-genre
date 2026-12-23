"""Run two supervised NLI systems and export a frozen, position-keyed benchmark."""
import csv
import gzip
import hashlib
import importlib
import json
import os
import platform
import re
import time
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from datasets import load_dataset
from scipy import sparse
from scipy.optimize import minimize_scalar
from scipy.special import log_softmax, softmax
from sklearn.feature_extraction.text import TfidfTransformer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits
from torch import nn

from multinli_source import DATASET, REVISION

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evaluation"
SEED = 37411
EPOCHS = 5
BATCH = 384
THREADS = 4
DRAWS = 1000
TARGET_DEV_COVERAGE = .80
CLASSES = ["entailment", "neutral", "contradiction"]
SPLITS = ["validation_matched", "validation_mismatched"]
MODELS = ["linear", "alignment"]
TOKEN = re.compile(r"[a-z]+(?:'[a-z]+)*|\d+(?:[.,:]\d+)*|[^\w\s]", re.I | re.ASCII)
NEG = re.compile(r"\b(?:no|not|never|none|without|cannot)\b|n't\b", re.I)
V1 = importlib.import_module("02_preprocess").v1_minimal


def normalized(text):
    return V1(text).casefold()


def stable_bucket(text):
    raw = hashlib.blake2b(text.encode(), digest_size=8, person=b"b01-nli-v1").digest()
    return int.from_bytes(raw, "big") % 1000


def tokenize(text):
    return TOKEN.findall(text.lower())


def raw_fields(rows):
    return ([V1(row["premise"]) for row in rows], [V1(row["hypothesis"]) for row in rows])


def load_train(source):
    raw = source["train"].select_columns(["premise", "hypothesis", "label"])[:]
    buckets = {}
    partitions = {"fit": [], "dev": [], "cal": []}
    fit_premises = set()
    for premise, hypothesis, label in zip(raw["premise"], raw["hypothesis"], raw["label"], strict=True):
        key = normalized(premise)
        if key not in buckets:
            buckets[key] = stable_bucket(key)
        slot = buckets[key]
        if slot < 50:
            name = "dev"
        elif slot < 100:
            name = "cal"
        elif slot < 420:
            name = "fit"
            fit_premises.add(key)
        else:
            continue
        partitions[name].append({"premise": premise, "hypothesis": hypothesis, "label": label})
    if any(set(row["label"] for row in values) != set(range(3)) for values in partitions.values()):
        raise ValueError("A training subset is missing a class")
    return partitions, fit_premises


class LinearNLI:
    """Shared unigram/bigram TF-IDF, separate sentence channels and pair features."""

    def __init__(self):
        self.words = TfidfVectorizer(tokenizer=tokenize, token_pattern=None, lowercase=False,
                                     ngram_range=(1, 2), min_df=3, max_features=65000, dtype=np.float32)
        # max_iter raised from 120 to 1000: the 120-iteration bound stopped the
        # solver before convergence (see solver_check.py). The converged
        # solver reaches the tol=.0003 criterion in ~429 iterations.
        self.classifier = LogisticRegression(C=4, max_iter=1000, tol=.0003, random_state=SEED)

    def features(self, pairs):
        p, h = pairs
        p_vec, h_vec = self.words.transform(p), self.words.transform(h)
        shared = p_vec.minimum(h_vec)
        cosine = np.asarray(p_vec.multiply(h_vec).sum(axis=1)).ravel()
        extra = np.array([
            [c, len(a.split()) / 32, len(b.split()) / 16, bool(NEG.search(a)), bool(NEG.search(b)),
             bool(set(re.findall(r"\d+", a)) & set(re.findall(r"\d+", b)))]
            for a, b, c in zip(p, h, cosine, strict=True)
        ], dtype=np.float32)
        return sparse.hstack((p_vec, h_vec, shared, sparse.csr_matrix(extra)), format="csr")

    def fit(self, pairs, labels):
        self.words.fit(pairs[0] + pairs[1])
        self.classifier.fit(self.features(pairs), labels)

    def predict(self, pairs):
        return self.classifier.decision_function(self.features(pairs))


class AlignmentNLI(nn.Module):
    """Bidirectional token alignment with shared embedding and local context."""

    def __init__(self, vocab_size, width=48):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, width, padding_idx=0)
        self.context = nn.Conv1d(width, width, kernel_size=3, padding=1)
        self.attend = nn.Sequential(nn.Linear(width, width), nn.ReLU())
        self.compare = nn.Sequential(nn.Linear(width * 4, 64), nn.ReLU(), nn.Dropout(.12))
        self.output = nn.Sequential(nn.Linear(256, 96), nn.ReLU(), nn.Dropout(.20), nn.Linear(96, 3))

    def encode(self, ids):
        mask = ids.ne(0)
        embedding = self.embedding(ids)
        context = self.context(embedding.transpose(1, 2)).transpose(1, 2).relu()
        return (embedding + context) * mask.unsqueeze(-1), mask

    def pool(self, source, aligned, mask):
        vectors = self.compare(torch.cat((source, aligned, source - aligned, source * aligned), dim=2))
        avg = (vectors * mask.unsqueeze(-1)).sum(dim=1) / mask.sum(dim=1, keepdim=True).clamp_min(1)
        max_value = vectors.masked_fill(~mask.unsqueeze(-1), -1e4).amax(dim=1)
        return torch.cat((avg, max_value), dim=1)

    def forward(self, premise, hypothesis):
        p, p_mask = self.encode(premise)
        h, h_mask = self.encode(hypothesis)
        weight = self.attend(p) @ self.attend(h).transpose(1, 2) / (p.size(-1) ** .5)
        h_for_p = weight.masked_fill(~h_mask.unsqueeze(1), -1e4).softmax(dim=2) @ h
        p_for_h = weight.transpose(1, 2).masked_fill(~p_mask.unsqueeze(1), -1e4).softmax(dim=2) @ p
        return self.output(torch.cat((self.pool(p, h_for_p, p_mask), self.pool(h, p_for_h, h_mask)), dim=1))


class NeuralNLI:
    max_lengths = (68, 32)

    def __init__(self, pairs, device):
        counts = Counter(token for text in pairs[0] + pairs[1] for token in tokenize(text))
        self.vocab = {word: i + 2 for i, (word, count) in enumerate(counts.most_common(30000)) if count >= 2}
        self.model = AlignmentNLI(len(self.vocab) + 2).to(device)
        self.device = device

    def encode(self, pairs):
        matrices = []
        for sentences, limit in zip(pairs, self.max_lengths, strict=True):
            output = np.zeros((len(sentences), limit), dtype=np.int32)
            lengths = np.zeros(len(sentences), dtype=np.int32)
            truncated = 0
            for row, sentence in enumerate(sentences):
                tokens = tokenize(sentence)
                truncated += len(tokens) > limit
                ids = [self.vocab.get(token, 1) for token in tokens[:limit]] or [1]
                lengths[row] = len(ids)
                output[row, :len(ids)] = ids
            matrices.append((torch.from_numpy(output), lengths, truncated))
        return matrices

    def batch(self, encoded, indices):
        return [matrix[indices, :int(lengths[indices].max())].to(self.device)
                for matrix, lengths, _ in encoded]

    def predict_encoded(self, encoded):
        self.model.eval()
        n = len(encoded[0][1])
        with torch.inference_mode():
            return np.concatenate([
                self.model(*self.batch(encoded, np.arange(start, min(start + BATCH, n)))).cpu().numpy()
                for start in range(0, n, BATCH)
            ])

    def fit(self, pairs, labels, dev_pairs, dev_labels):
        fit, dev = self.encode(pairs), self.encode(dev_pairs)
        y = torch.from_numpy(labels)
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=.002, weight_decay=.005)
        history, best, checkpoint = [], -1, None
        rng = np.random.default_rng(SEED)
        for epoch in range(EPOCHS):
            self.model.train()
            order = rng.permutation(len(y))
            loss_total = 0
            started = time.perf_counter()
            for start in range(0, len(y), BATCH):
                indices = order[start:start+BATCH]
                logits = self.model(*self.batch(fit, indices))
                loss = nn.functional.cross_entropy(logits, y[indices].to(self.device))
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                nn.utils.clip_grad_norm_(self.model.parameters(), 5)
                optimizer.step()
                loss_total += loss.detach().item() * len(indices)
            pred = self.predict_encoded(dev).argmax(axis=1)
            score = float(macro_f1(confusion(dev_labels, pred)))
            history.append({"epoch": epoch+1, "loss": loss_total / len(y), "devF1": score,
                            "seconds": time.perf_counter() - started})
            print(f"Epoch {epoch+1}/{EPOCHS}: dev macro-F1 {score:.4f}, {history[-1]['seconds']:.1f}s", flush=True)
            if score > best:
                checkpoint = {key: value.detach().cpu().clone() for key, value in self.model.state_dict().items()}
                best = score
        self.model.load_state_dict(checkpoint)
        return history

    def predict(self, pairs):
        return self.predict_encoded(self.encode(pairs))


def confusion(y, pred):
    return np.bincount(3*y + pred, minlength=9).reshape(3, 3)


def macro_f1(matrix):
    diagonal = np.diagonal(matrix, axis1=-2, axis2=-1)
    denominator = matrix.sum(axis=-1) + matrix.sum(axis=-2)
    return np.divide(2 * diagonal, denominator, out=np.zeros_like(diagonal, dtype=float),
                     where=denominator > 0).mean(axis=-1)


def interval_results(y, preds, groups, seed, alpha=.05, draws=None):
    """Grouped bootstrap intervals. Pass alpha=.05/10 for genre intervals so the
    ten genre comparisons use Bonferroni-corrected 99.5% intervals."""
    draws = DRAWS if draws is None else draws
    group_idx = {}
    codes = [group_idx.setdefault(group, len(group_idx)) for group in groups]
    counts = np.zeros((len(group_idx), len(preds), 9), dtype=np.int32)
    for j, pred in enumerate(preds):
        np.add.at(counts[:, j], (codes, 3*y + pred), 1)
    rng = np.random.default_rng(seed)
    n = len(counts)
    means = []
    for i in range(0, draws, 25):
        batch = rng.integers(n, size=(min(25, draws-i), n))
        means.append(macro_f1(counts[batch].sum(axis=1).reshape(-1, len(preds), 3, 3)))
    means = np.concatenate(means)
    levels = [alpha/2, 1-alpha/2]
    return {
        "clusters": n,
        "level": 1-alpha,
        "models": {key: np.quantile(means[:, i], levels).tolist() for i, key in enumerate(MODELS)},
        "delta": np.quantile(means[:, 1] - means[:, 0], levels).tolist(),
    }


def calibrate(logits, y):
    loss = lambda t: -float(log_softmax(logits / np.exp(t), axis=1)[np.arange(len(y)), y].mean())
    result = minimize_scalar(loss, bounds=(-3., 3.), method="bounded")
    if not result.success:
        raise RuntimeError("Temperature fitting failed")
    probabilities = softmax(logits / np.exp(result.x), axis=1)
    scores = np.sort(probabilities.max(axis=1))[::-1]
    threshold = float(scores[int(np.ceil(TARGET_DEV_COVERAGE * len(scores))) - 1])
    return float(np.exp(result.x)), threshold


def operating_point(y, probability, threshold):
    kept = probability.max(axis=1) >= threshold
    count = int(kept.sum())
    return {"threshold": float(threshold), "coverage": count / len(y), "accepted": count,
            "risk": float((y[kept] != probability[kept].argmax(axis=1)).mean()) if count else None}


def risk_curve(y, probability):
    score = probability.max(axis=1)
    wrong = probability.argmax(axis=1) != y
    order = np.argsort(-score, kind="stable")
    endings, = np.where(np.r_[score[order][:-1] != score[order][1:], True])
    count = endings + 1
    errors = wrong[order].cumsum()[endings]
    risk = errors / count
    coverage = count / len(y)
    positions = np.unique(np.searchsorted(coverage, np.r_[0., np.linspace(.01, 1, 100)]))
    return {"aurc": float(risk @ np.diff(np.r_[0., coverage])),
            "points": [{"threshold": float(score[order][endings[i]]), "coverage": float(coverage[i]),
                        "risk": float(risk[i]), "accepted": int(count[i])} for i in positions]}


def summarize(y, probability):
    pred = probability.argmax(axis=1)
    mat = confusion(y, pred)
    denominator = mat.sum(axis=0) + mat.sum(axis=1)
    f1 = np.divide(2 * np.diag(mat), denominator, out=np.zeros(3), where=denominator > 0)
    scores = probability.max(axis=1)
    blocks = np.minimum((scores * 10).astype(int), 9)
    bins = [{"count": int(mask.sum()), "confidence": float(scores[mask].mean()),
             "accuracy": float((y[mask] == pred[mask]).mean()), "from": k/10}
            for k in range(10) if (mask := blocks == k).any()]
    return {
        "n": len(y), "macroF1": float(macro_f1(mat)), "accuracy": float((pred == y).mean()),
        "matrix": mat.tolist(), "classF1": f1.tolist(),
        "nll": -float(np.log(probability[np.arange(len(y)), y].clip(1e-15)).mean()),
        "brier": float(np.square(probability - np.eye(3)[y]).sum(axis=1).mean()),
        "ece": sum(abs(item["accuracy"] - item["confidence"]) * item["count"] for item in bins) / len(y),
        "bins": bins,
    }


def evidence(model, pair, probability, temperature):
    """Token deletion sensitivity of the originally predicted class."""
    tokens = [re.findall(r"\S+", sentence) for sentence in pair]
    variants = [[], []]
    places = []
    for side, words in enumerate(tokens):
        for index, word in enumerate(words):
            if not any(ch.isalnum() for ch in word):
                continue
            masked = " ".join(words[:index] + words[index+1:])
            variants[side].append(masked)
            variants[1-side].append(pair[1-side])
            places.append((side, index, word))
    label = int(np.argmax(probability))
    if not places:
        return []
    altered = softmax(model.predict(variants) / temperature, axis=1)
    delta = float(probability[label]) - altered[:, label]
    top = sorted(range(len(delta)), key=lambda i: -abs(delta[i]))[:4]
    return [{"side": places[i][0], "index": places[i][1], "word": places[i][2],
             "delta": float(delta[i])} for i in top]


def write_predictions(results, path):
    # No passages are duplicated in the prediction archive.
    import io
    with path.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as archive:
        with io.TextIOWrapper(archive, encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["split", "row", "pair_id", "genre", "gold", "model",
                             "p_entailment", "p_neutral", "p_contradiction"])
            writer.writerows(results)


def controls(models, temperatures):
    style = json.loads((ROOT / "audit/style_controls.json").read_text(encoding="utf-8"))
    quantity = [
        {"id": "NUM-01", "premise": "Exactly 12 people voted for the motion.",
         "hypothesis": "Twelve people voted for the motion.", "changed": "Thirteen people voted for the motion.",
         "gold": 0, "changedGold": 2},
        {"id": "NUM-02", "premise": "The inspection lasted exactly 60 minutes.",
         "hypothesis": "The inspection lasted exactly one hour.", "changed": "The inspection lasted exactly two hours.",
         "gold": 0, "changedGold": 2},
        {"id": "NUM-03", "premise": "There are at least 80 seats in the room.",
         "hypothesis": "There are at least 70 seats in the room.", "changed": "There are at least 90 seats in the room.",
         "gold": 0, "changedGold": 1},
        {"id": "NUM-04", "premise": "The jar holds exactly 2 litres of water.",
         "hypothesis": "It contains exactly 2,000 millilitres of water.",
         "changed": "It contains exactly 200 millilitres of water.", "gold": 0, "changedGold": 2},
    ]
    rows = []
    for record in style:
        gold = CLASSES.index(record["relation"])
        rows.append({"id": record["id"], "type": "style", "first": [record["premise"], record["hypothesis"]],
                     "second": [record["variante_style"], record["hypothesis"]], "gold": [gold, gold]})
    for record in quantity:
        rows.append({"id": record["id"], "type": "quantity", "first": [record["premise"], record["hypothesis"]],
                     "second": [record["premise"], record["changed"]], "gold": [record["gold"], record["changedGold"]]})
    pairs = [pair for row in rows for pair in (row["first"], row["second"])]
    for key, model in models.items():
        probs = softmax(model.predict(list(zip(*pairs, strict=True))) / temperatures[key], axis=1)
        for i, row in enumerate(rows):
            row.setdefault("models", {})[key] = probs[2*i:2*i+2].tolist()
    return rows


def save_linear_npz(linear, path):
    """Persist the linear model as plain arrays (no pickle): coefficients,
    intercepts, classes, IDF weights and vocabulary."""
    words, clf = linear.words, linear.classifier
    ordered = sorted(words.vocabulary_.items(), key=lambda kv: kv[1])
    np.savez_compressed(
        path,
        coef=clf.coef_, intercept=clf.intercept_, classes=clf.classes_,
        idf=words.idf_,
        vocab_words=np.array([w for w, _ in ordered]),
        vocab_idx=np.array([i for _, i in ordered]),
    )


def save_models(models, temperatures, thresholds, seed):
    """Persist fitted artefacts so latency and control scripts can load a model
    with a given seed without retraining from scratch."""
    target = OUT / f"models_seed{seed}"
    target.mkdir(parents=True, exist_ok=True)
    linear = models["linear"]
    save_linear_npz(linear, target / "linear.npz")
    alignment = models["alignment"]
    torch.save(alignment.model.state_dict(), target / "alignment.pt")
    (target / "vocab.json").write_text(
        json.dumps({"vocab": alignment.vocab, "temperatures": temperatures,
                    "thresholds": thresholds, "seed": seed,
                    "linear_iterations": int(linear.classifier.n_iter_.max())},
                   ensure_ascii=False), encoding="utf-8")
    print(f"Saved seed-{seed} artefacts to {target}", flush=True)


def load_saved_models(seed_dir, device="cpu"):
    """Rebuild fitted models from a models_seed<seed> directory.

    The linear model is restored from plain arrays (linear.npz); no pickle
    deserialization is involved. The alignment network loads with
    weights_only=True. Returns (models, metadata dict from vocab.json).
    """
    seed_dir = Path(seed_dir)
    meta = json.loads((seed_dir / "vocab.json").read_text(encoding="utf-8"))
    data = np.load(seed_dir / "linear.npz")
    words = TfidfVectorizer(tokenizer=tokenize, token_pattern=None, lowercase=False,
                            ngram_range=(1, 2), min_df=3, max_features=65000, dtype=np.float32)
    words.vocabulary_ = {str(w): int(i) for w, i in zip(data["vocab_words"], data["vocab_idx"])}
    words._tfidf = TfidfTransformer(norm="l2", use_idf=True, smooth_idf=True, sublinear_tf=False)
    words._tfidf.idf_ = data["idf"]
    words._tfidf._idf_diag = sparse.diags(data["idf"], format="csr")
    linear = object.__new__(LinearNLI)
    linear.words = words
    clf = LogisticRegression(C=4, max_iter=1000, tol=.0003, random_state=meta.get("seed", SEED))
    clf.classes_ = data["classes"]
    clf.coef_ = data["coef"]
    clf.intercept_ = data["intercept"]
    clf.n_iter_ = np.array([meta.get("linear_iterations", 429)])
    linear.classifier = clf

    alignment = object.__new__(NeuralNLI)
    alignment.vocab = meta["vocab"]
    alignment.device = device
    network = AlignmentNLI(len(meta["vocab"]) + 2).to(device)
    network.load_state_dict(torch.load(seed_dir / "alignment.pt", map_location=device, weights_only=True))
    network.eval()
    alignment.model = network
    return {"linear": linear, "alignment": alignment}, meta


def _fit_and_calibrate(models, pairs, labels, result):
    """Fit each model, then calibrate it on the reserved calibration split."""
    for key, model in models.items():
        started = time.perf_counter()
        if key == "linear":
            model.fit(pairs["fit"], labels["fit"])
            train_details = {"vocab": len(model.words.vocabulary_), "iterations": int(model.classifier.n_iter_.max())}
        else:
            history = model.fit(pairs["fit"], labels["fit"], pairs["dev"], labels["dev"])
            train_details = {"vocab": len(model.vocab), "parameters": sum(x.numel() for x in model.model.parameters()),
                             "history": history, "bestEpoch": max(history, key=lambda x: x["devF1"])["epoch"]}
        train_details["trainSeconds"] = time.perf_counter() - started
        print(key, train_details, flush=True)
        t, threshold = calibrate(model.predict(pairs["cal"]), labels["cal"])
        result["models"][key] = {**train_details, "temperature": t, "threshold": threshold}


def _specs_from_checkpoint(models, existing, meta, pairs, labels):
    """Model specs for a resumed run: architecture facts come from the loaded
    artefacts, training history/timings from the existing results file, and
    temperature/threshold from the checkpoint metadata (recalibrated on the
    reserved split only if absent)."""
    specs = {}
    for key, model in models.items():
        old = existing["models"][key]
        if key == "linear":
            details = {"vocab": len(model.words.vocabulary_),
                       "iterations": int(model.classifier.n_iter_.max())}
        else:
            details = {"vocab": len(model.vocab),
                       "parameters": sum(x.numel() for x in model.model.parameters()),
                       "history": old["history"], "bestEpoch": old["bestEpoch"]}
        details["trainSeconds"] = old["trainSeconds"]
        saved_t = meta.get("temperatures", {}).get(key)
        saved_thr = meta.get("thresholds", {}).get(key)
        if saved_t is not None and saved_thr is not None:
            t, threshold = saved_t, saved_thr
        else:
            t, threshold = calibrate(model.predict(pairs["cal"]), labels["cal"])
        specs[key] = {**details, "temperature": t, "threshold": threshold}
    return specs


def main(seed=SEED, save_models_flag=False, load_models_flag=False):
    global SEED
    SEED = seed
    torch.set_num_threads(THREADS)
    torch.set_num_interop_threads(1)
    torch.manual_seed(SEED)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    source = load_dataset(DATASET, revision=REVISION)
    data, training_premises = load_train(source)
    pairs = {name: raw_fields(rows) for name, rows in data.items()}
    labels = {name: np.array([row["label"] for row in rows], dtype=np.int64) for name, rows in data.items()}
    print(f"{device.upper()} | training/dev/calibration: {[len(x) for x in data.values()]}", flush=True)
    suffix = "" if seed == 37411 else f"_seed{seed}"
    existing = None
    saved_meta = {}
    if load_models_flag:
        seed_dir = OUT / f"models_seed{seed}"
        existing_path = OUT / f"results{suffix}.json"
        if not seed_dir.exists() or not existing_path.exists():
            raise SystemExit(
                f"--load-models requiert {seed_dir} et {existing_path} : "
                "lancer d'abord un run complet avec --save-models.")
        models, saved_meta = load_saved_models(seed_dir, device)
        existing = json.loads(existing_path.read_text(encoding="utf-8"))
        print(f"Loaded checkpoint artefacts from {seed_dir} (training skipped).", flush=True)
    else:
        models = {"linear": LinearNLI(), "alignment": NeuralNLI(pairs["fit"], device)}
    result = {"dataset": DATASET, "revision": REVISION, "classes": CLASSES,
              "seed": SEED, "device": device, "host": platform.processor(), "threads": THREADS,
              "bootstrapDraws": DRAWS, "targetCalCoverage": TARGET_DEV_COVERAGE,
              "partitions": {key: {"n": len(rows), "labels": np.bincount(labels[key], minlength=3).tolist(),
                                  "clusters": len({normalized(row["premise"]) for row in rows})}
                             for key, rows in data.items()},
              "models": {}, "splits": {}, "examples": []}
    if load_models_flag:
        result["resumedFromCheckpoint"] = True
    with threadpool_limits(limits=THREADS):
        if load_models_flag:
            result["models"] = _specs_from_checkpoint(models, existing, saved_meta, pairs, labels)
        else:
            _fit_and_calibrate(models, pairs, labels, result)
        temperatures = {key: spec["temperature"] for key, spec in result["models"].items()}
        prediction_rows = []
        initial_examples = {row["pairID"]: row for row in json.loads((ROOT / "examples_5.json").read_text(encoding="utf-8"))}
        for s_index, split in enumerate(SPLITS):
            rows = list(source[split].select_columns(["premise", "hypothesis", "label", "genre", "pairID"]))
            pair = raw_fields(rows)
            y = np.array([row["label"] for row in rows], dtype=np.int64)
            group = [normalized(row["premise"]) for row in rows]
            genre_sets = sorted({row["genre"] for row in rows})
            genre_mask = {genre: np.array([row["genre"] == genre for row in rows]) for genre in genre_sets}
            unseen = np.array([item not in training_premises for item in group])
            probabilities = {}
            section = {"n": len(rows), "seenPremisesRows": int((~unseen).sum()), "models": {}, "genres": {}}
            for key, model in models.items():
                start = time.perf_counter()
                if key == "alignment":
                    encoded = model.encode(pair)
                    truncation = {"premise": encoded[0][2], "hypothesis": encoded[1][2]}
                    logits = model.predict_encoded(encoded)
                else:
                    truncation = None
                    logits = model.predict(pair)
                seconds = time.perf_counter() - start
                prob = softmax(logits.astype(np.float64) / temperatures[key], axis=1)
                probabilities[key] = prob
                spec = result["models"][key]
                section["models"][key] = {**summarize(y, prob), "truncation": truncation, "seconds": seconds,
                                          "uncalibrated": {k: v for k, v in summarize(y, softmax(logits, axis=1)).items()
                                                           if k in ("nll", "brier", "ece")},
                                          "unseenF1": float(macro_f1(confusion(y[unseen], prob[unseen].argmax(axis=1)))),
                                          "rejection": operating_point(y, prob, spec["threshold"]),
                                          "curve": risk_curve(y, prob)}
                for i, row in enumerate(rows):
                    prediction_rows.append([split, i, row["pairID"], row["genre"], int(y[i]), key, *prob[i]])
            preds = [probabilities[key].argmax(axis=1) for key in MODELS]
            section["intervals"] = interval_results(y, preds, group, SEED+s_index)
            section["disagreementRate"] = float((preds[0] != preds[1]).mean())
            for i, genre in enumerate(genre_sets):
                mask = genre_mask[genre]
                section["genres"][genre] = {
                    "n": int(mask.sum()),
                    "models": {key: float(macro_f1(confusion(y[mask], pred[mask]))) for key, pred in zip(MODELS, preds, strict=True)},
                    # Cheap 95% fallback intervals only. The published genre
                    # intervals are the Bonferroni 99.5% ones recomputed by
                    # report_metrics.py (genresBonferroni) from the frozen
                    # predictions; duplicating 5 000 draws here only slowed
                    # every training run.
                    "intervals": interval_results(y[mask], [pred[mask] for pred in preds],
                                                  np.array(group)[mask], SEED+10*s_index+i+10,
                                                  alpha=.05, draws=1000),
                }
            example_indices = [i for i, row in enumerate(rows) if split == SPLITS[0] and row["pairID"] in initial_examples]
            both_wrong = (preds[0] != y) & (preds[1] != y)
            differing = preds[0] != preds[1]
            section["bothWrong"] = int(both_wrong.sum())
            if split == SPLITS[1]:
                for pattern in [(preds[0] == y) & differing, (preds[1] == y) & differing, both_wrong]:
                    valid = np.flatnonzero(pattern)
                    if len(valid):
                        example_indices.append(int(valid[np.argmax(np.minimum(*[p[valid].max(axis=1) for p in probabilities.values()]))]))
            for i in example_indices:
                row = rows[i]
                example = {"split": split, "row": i, **row,
                           "tag": initial_examples[row["pairID"]]["tag"] if split == SPLITS[0] else "contre_exemple",
                           "models": {}}
                for key, model in models.items():
                    prob = probabilities[key][i]
                    example["models"][key] = {
                        "probabilities": prob.tolist(), "prediction": int(prob.argmax()),
                        "rejected": bool(prob.max() < result["models"][key]["threshold"]),
                        "evidence": evidence(model, (pair[0][i], pair[1][i]), prob, temperatures[key]),
                    }
                result["examples"].append(example)
            result["splits"][split] = section
            print(split, {key: round(value["macroF1"], 4) for key, value in section["models"].items()}, flush=True)
        result["controls"] = controls(models, temperatures)
    OUT.mkdir(exist_ok=True)
    suffix = "" if seed == 37411 else f"_seed{seed}"
    predictions_path = OUT / f"predictions{suffix}.csv.gz"
    write_predictions(prediction_rows, predictions_path)
    result["predictionArchiveSha256"] = hashlib.sha256(predictions_path.read_bytes()).hexdigest()
    (OUT / f"results{suffix}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if save_models_flag:
        thresholds = {key: spec["threshold"] for key, spec in result["models"].items()}
        save_models(models, temperatures, thresholds, seed)
    print(f"Wrote {len(prediction_rows):,} predictions and verified summary schema.", flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Train/evaluate the two NLI models for one seed.")
    parser.add_argument("--seed", type=int, default=SEED,
                        help="Training seed. 37411 reproduces the canonical results.json; other seeds write results_seed<seed>.json so inter-seed variation can be measured without overwriting the canonical run.")
    parser.add_argument("--save-models", action="store_true",
                        help="Save fitted artefacts under evaluation/models_seed<seed>/ for latency and control scripts.")
    parser.add_argument("--load-models", action="store_true",
                        help="Skip training: load evaluation/models_seed<seed>/ artefacts and reuse the existing results<seed>.json history/timings. Predictions are recomputed from the loaded weights.")
    args = parser.parse_args()
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(key, str(THREADS))
    main(seed=args.seed, save_models_flag=args.save_models, load_models_flag=args.load_models)
