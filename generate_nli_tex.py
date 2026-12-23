"""Generate the EMSI report's tables and risk plot from the measured NLI run."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "evaluation/results.json"
TARGET = ROOT / "tables/nli_final.tex"
MODELS = ("linear", "alignment")
SPLITS = ("validation_matched", "validation_mismatched")
NAMES = ("Implication", "Neutre", "Contradiction")
GENRES = {"fiction": "Fiction", "government": "Administration", "slate": "Presse Slate",
          "telephone": "Téléphone", "travel": "Guide de voyage", "facetoface": "Face à face",
          "letters": "Lettres", "nineeleven": "Rapport du 11-Septembre", "oup": "Ouvrages OUP",
          "verbatim": "Revue Verbatim"}


def dec(n, size=3):
    return f"{n:.{size}f}".replace(".", ",")


def integer(n):
    return f"{n:,}".replace(",", r"\,")


def percent(n):
    return dec(n*100, 1) + r"\,\%" if n is not None else "--"


def ci(bounds):
    return "[" + " ; ".join(dec(x) for x in bounds) + "]"


def delta(n):
    return ("+" if n >= 0 else "") + dec(n)


def name(split):
    return "Matched" if split == SPLITS[0] else "Mismatched"


def macro(key, value):
    return rf"\newcommand{{\nli{key}}}{{{value}}}"


def table(key, cols, headers, rows):
    lines = [r"{\small\begin{tabular}{" + cols + "}", r"\toprule",
             " & ".join(headers) + r" \\", r"\midrule"]
    lines.extend(" & ".join(map(str, row)) + r" \\" for row in rows)
    lines += [r"\bottomrule", r"\end{tabular}}"]
    return macro(key, "\n".join(lines))


def _optional_json(name):
    path = ROOT / "evaluation" / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _check_freshness():
    """Fail loudly if diagnostics were not recomputed after the last
    evaluate_nli.py run (sidecar written by report_metrics.py)."""
    import hashlib
    sidecar = ROOT / "evaluation/diagnostics_freshness.json"
    if not sidecar.exists():
        raise SystemExit(
            "evaluation/diagnostics_freshness.json introuvable : relancer "
            "python report_metrics.py avant 08_compile_report.py.")
    expected = json.loads(sidecar.read_text(encoding="utf-8"))
    for name, sha in expected.items():
        current = hashlib.sha256((ROOT / "evaluation" / name).read_bytes()).hexdigest()
        if current != sha:
            raise SystemExit(
                f"evaluation/{name} a change depuis le dernier report_metrics.py : "
                "relancer python report_metrics.py avant la compilation.")


def rendered():
    _check_freshness()
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    diagnostics = json.loads((ROOT / "evaluation/report_diagnostics.json").read_text(encoding="utf-8"))
    seed_var = _optional_json("seed_variation.json")
    latency = _optional_json("latency.json")
    systematic = _optional_json("systematic_controls.json")

    def _sd(section, split, model):
        try:
            return dec(seed_var[section][split][model]["sd"], 4)
        except (KeyError, TypeError):
            return "--"

    def _lat(model, field):
        try:
            return dec(latency[model][field], 1) + r"\,\text{ms}"
        except (KeyError, TypeError):
            return "--"

    def _sys(model, field):
        try:
            return percent(systematic["punctuation"][model][field])
        except (KeyError, TypeError):
            return "--"

    def _cost(ratio, field, fmt):
        try:
            rows = diagnostics["validation_mismatched"]["costSensitivity"]
            return fmt(next(r[field] for r in rows if r["ratio"] == ratio))
        except (KeyError, StopIteration, TypeError):
            return "--"
    train = data["partitions"]
    fit = data["models"]
    ma, mi = [data["splits"][split] for split in SPLITS]
    a, b = MODELS
    labels = ("A", "B")
    sections = ["% Généré par generate_nli_tex.py. Source : evaluation/results.json."]
    for key, value in {
        "Fit": integer(train["fit"]["n"]),
        "Cal": integer(train["cal"]["n"]), "Total": integer(ma["n"]+mi["n"]),
        "Boot": integer(data["bootstrapDraws"]), "LinearMatched": dec(ma["models"][a]["macroF1"], 4),
        "LinearMismatch": dec(mi["models"][a]["macroF1"], 4),
        "AlignMatched": dec(ma["models"][b]["macroF1"], 4), "AlignMismatch": dec(mi["models"][b]["macroF1"], 4),
        "GapMatched": delta(ma["models"][b]["macroF1"]-ma["models"][a]["macroF1"]),
        "GapMismatch": delta(mi["models"][b]["macroF1"]-mi["models"][a]["macroF1"]),
        "GapMatchedCI": ci(ma["intervals"]["delta"]), "GapMismatchCI": ci(mi["intervals"]["delta"]),
        "AlignCoverage": percent(mi["models"][b]["rejection"]["coverage"]),
        "AlignRisk": percent(mi["models"][b]["rejection"]["risk"]),
        "Epoch": fit[b]["bestEpoch"], "ModelParams": integer(fit[b]["parameters"]),
        "LinearIterations": fit[a]["iterations"],
        "LinearSeconds": dec(fit[a]["trainSeconds"], 1), "AlignSeconds": dec(fit[b]["trainSeconds"], 1),
        "AlignFaceGain": delta(mi["genres"]["facetoface"]["models"][b]-mi["genres"]["facetoface"]["models"][a]),
        "SeedCount": seed_var.get("seeds", "--"),
        "SeedSdLinearMatched": _sd("macroF1", "validation_matched", a),
        "SeedSdAlignMatched": _sd("macroF1", "validation_matched", b),
        "SeedSdLinearMismatch": _sd("macroF1", "validation_mismatched", a),
        "SeedSdAlignMismatch": _sd("macroF1", "validation_mismatched", b),
        "LatencyMedLinear": _lat(a, "medianMs"),
        "LatencyTopLinear": _lat(a, "p95Ms"),
        "LatencyMedAlign": _lat(b, "medianMs"),
        "LatencyTopAlign": _lat(b, "p95Ms"),
        "SysN": integer(systematic["n"]) if "n" in systematic else "--",
        "SysPunctAccLinear": _sys(a, "accuracy"),
        "SysPunctAccAlign": _sys(b, "accuracy"),
        "SysPunctStableAlign": _sys(b, "stability"),
        "CostCovRatioOne": _cost(1, "coverage", percent),
        "CostCovRatioTen": _cost(10, "coverage", percent),
    }.items():
        sections.append(macro(key, value))

    sections.append(table("ProtocolTable", "llrr", ["Origine", "Usage", "Paires", "Prémisses"],
        [("Train", role, integer(train[k]["n"]), integer(train[k]["clusters"]))
         for k, role in [("fit","Apprentissage"),("dev","Choix de l'époque B"),("cal","Calibration et rejet")]]
        + [(name(s), "Évaluation", integer(d["n"]), integer(d["intervals"]["clusters"]))
           for s,d in zip(SPLITS,(ma,mi),strict=True)]))

    global_rows, genre_rows, class_rows, risk_rows, cal_rows = [], [], [], [], []
    for split, section in zip(SPLITS, (ma, mi), strict=True):
        for model, label in zip(MODELS, labels, strict=True):
            m = section["models"][model]
            global_rows.append([name(split), label, dec(m["macroF1"],4), ci(section["intervals"]["models"][model]),
                                percent(m["accuracy"]), dec(m["curve"]["aurc"])])
            class_rows.append([name(split), label, *map(dec,m["classF1"]), dec(m["unseenF1"])])
            cal_rows.append([name(split), label, dec(fit[model]["temperature"]), dec(m["nll"]),
                             dec(m["brier"]), dec(m["uncalibrated"]["ece"]),dec(m["ece"])])
            r = m["rejection"]
            risk_rows.append([name(split), label, dec(r["threshold"]), integer(r["accepted"]), percent(r["coverage"]), percent(r["risk"])])
        corrected = diagnostics.get(split, {}).get("genresBonferroni", {})
        for genre, row in section["genres"].items():
            bounds = corrected.get(genre, {}).get("delta", row["intervals"]["delta"])
            genre_rows.append([name(split), GENRES[genre], integer(row["n"]), dec(row["models"][a]),
                               dec(row["models"][b]), ci(bounds)])
    sections.extend([
        table("GlobalTable","lcrlrr", ["Jeu", "Modèle", "Macro-F1", r"IC 95\,\%", "Exactitude", "AURC"], global_rows),
        table("ClassTable","lcrrrr", ["Jeu", "Modèle", "Implication", "Neutre", "Contrad.", "F1 hors vues"],class_rows),
        table("GenreTable","llrrrl", ["Jeu", "Genre", "$n$", "A", "B",
                ("IC 99,5\\,\\% B--A" if any(diagnostics.get(s, {}).get("genresBonferroni") for s in SPLITS) else "IC 95\\,\\% B--A")], genre_rows),
        table("CalTable","lcrrrrr", ["Jeu", "Modèle", "$T$", "NLL", "Brier", "ECE avant", "ECE après"],cal_rows),
        table("RiskTable","lcrrrr", ["Jeu", "Modèle", "Seuil", "Gardées", "Couverture", "Risque"],risk_rows),
    ])
    def pick(probs):
        return NAMES[max(range(3), key=probs.__getitem__)]
    sections.append(table("ControlTable","l>{\\raggedright\\arraybackslash}p{3.8cm}>{\\raggedright\\arraybackslash}p{3.8cm}>{\\raggedright\\arraybackslash}p{3.8cm}",
        ["Cas", "Attendu", "A", "B"],
        [(row["id"], r" $\to$ ".join(NAMES[gold] for gold in row["gold"]),
          *(r" $\to$ ".join(map(pick,row["models"][key])) for key in MODELS)) for row in data["controls"]]))
    sections.append(table("CaseTable","lllrlr", ["Cas", "Annotation", "A", "Prob. A", "B", "Prob. B"],
        [(row["pairID"], NAMES[row["label"]],
          *(item for key in MODELS for item in (NAMES[row["models"][key]["prediction"]],
                                                percent(max(row["models"][key]["probabilities"])))))
         for row in data["examples"]]))
    aggregate, costs, complete_class, coverage, pairs, lengths = [], [], [], [], [], []
    for split in SPLITS:
        extra = diagnostics[split]
        observed = data["splits"][split]
        paired = extra["paired"]
        pairs.append([name(split), *(integer(paired[key]) for key in ("both", "aOnly", "bOnly", "neither"))])
        for model, letter in zip(MODELS, labels, strict=True):
            model_data = extra["models"][model]
            model_observed = observed["models"][model]
            aggregate.append([name(split), letter, *(dec(model_data[key]) for key in
                ("balancedAccuracy","macroPrecision","weightedF1","mcc","kappa","macroRocAuc","macroAP","errorAuc"))])
            costs.append([name(split), letter, dec(model_observed["seconds"], 2),
                          dec(model_observed["seconds"] / observed["n"] * 1000, 2),
                          integer(model_observed["truncation"]["premise"]) if model_observed["truncation"] else "--",
                          integer(model_observed["truncation"]["hypothesis"]) if model_observed["truncation"] else "--"])
            for i, row in enumerate(model_data["class"]):
                complete_class.append([name(split), letter, NAMES[i], integer(row["n"]),
                                       *(dec(row[k]) for k in ("precision","recall","specificity","f1","rocAuc","averagePrecision"))])
            coverage.append([name(split), letter, *(percent(model_data["sharedCoverage"][str(c)]["risk"]) for c in (.5,.8,.9,1.0))])
            for row in model_data["length"]:
                lengths.append([name(split), letter, row["range"], integer(row["n"]), dec(row["macroF1"]),percent(row["accuracy"])])
    sections.extend([
        table("AggregateTable","lcrrrrrrrr", ["Jeu","Mod.","Acc. équil.","Préc. M.","F1 pond.","MCC",r"$\kappa$","ROC AUC","AP","AUC err."],aggregate),
        table("CostsTable","lcrrrr", ["Jeu","Modèle","Inférence (s)","s / 1\,000 paires","Prémisses tronquées","Hypothèses tronquées"],costs),
        table("CompleteClassTable","lclrrrrrrr", ["Jeu","Mod.","Classe","N","Préc.","Rappel","Spéc.","F1","ROC AUC","AP"],complete_class),
        table("CoverageTable","lcrrrr", ["Jeu","Modèle",r"50\,\%",r"80\,\%",r"90\,\%",r"100\,\%"],coverage),
        table("PairedTable","lrrrr", ["Jeu","Les deux justes","A seul juste","B seul juste","Les deux en erreur"],pairs),
        table("LengthTable","lclrrr", ["Jeu","Modèle","Longueur prémisse","N","Macro-F1","Exactitude"],lengths),
    ])
    return "\n\n".join(sections) + "\n"


def write_tab_splits():
    """Regenerate tables/tab_splits.tex from exploration_stats.json.

    This table (used by chapitre1) was previously produced by the archived
    07_tables.py; keeping its generation here avoids depending on the legacy
    script for a single table. Output is byte-identical to the former file.
    """
    explo = json.loads((ROOT / "exploration_stats.json").read_text(encoding="utf-8"))
    rows = []
    for split, lab in (("validation_matched", "matched"), ("validation_mismatched", "mismatched")):
        s = explo["splits"][split]
        genres = ", ".join(sorted(s["genres"]))
        rows.append(f"{lab} & {integer(s['n'])} & {genres} & " +
                    " & ".join(integer(s["labels"][c]) for c in ("entailment", "neutral", "contradiction")) + r" \\")
    content = ("{\\footnotesize\\begin{tabular}{lr>{\\raggedright\\arraybackslash"
               "\\hyphenpenalty=10000}p{4.6cm}rrr}\n\\toprule\n"
               "Split & $n$ & Genres & Entailment & Neutral & Contradiction \\\\\n"
               "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")
    path = ROOT / "tables/tab_splits.tex"
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8")
        print("  tables/tab_splits.tex régénéré")


def main():
    write_tab_splits()
    contents = rendered()
    if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != contents:
        TARGET.write_text(contents, encoding="utf-8")


if __name__ == "__main__":
    main()
