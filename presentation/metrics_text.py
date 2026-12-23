# -*- coding: utf-8 -*-
"""Source unique des chiffres du deck B01.

Tous les builders (HTML, PPTX, notes) lisent leurs valeurs canoniques ici ;
les valeurs viennent de evaluation/results.json (run canonique, graine
37411), evaluation/report_diagnostics.json (intervalles Bonferroni,
sensibilité au coût) et des mesures complémentaires (graines, latence,
contrôles systématiques). Aucun chiffre du deck n'est recopié à la main :
régénérer les JSON puis relancer les builders suffit.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = json.loads((ROOT / "evaluation/results.json").read_text(encoding="utf-8"))
DIAG = json.loads((ROOT / "evaluation/report_diagnostics.json").read_text(encoding="utf-8"))

GENRE_LABELS_FR = {
    "fiction": "Fiction", "government": "Administration", "slate": "Presse Slate",
    "telephone": "Téléphone", "travel": "Guide de voyage",
    "facetoface": "Face à face", "letters": "Lettres", "nineeleven": "11-Septembre",
    "oup": "Ouvrages OUP", "verbatim": "Revue Verbatim",
}
FR_WORDS = ["Zéro", "Un", "Deux", "Trois", "Quatre", "Cinq", "Six",
            "Sept", "Huit", "Neuf", "Dix"]


def _load(name):
    path = ROOT / "evaluation" / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def fr4(v):
    return f"{v:.4f}".replace(".", ",")


def fr3(v):
    return f"{v:.3f}".replace(".", ",")


def signed3(v):
    return ("+" if v >= 0 else "−") + fr3(abs(v))


def pct1(v):
    return f"{v * 100:.1f}".replace(".", ",") + " %"


def ci(bounds):
    return "[" + " ; ".join(fr3(x) for x in bounds) + "]"


def _french_interval(bounds):
    return ci(bounds)


def build():
    a, b = "linear", "alignment"
    ma = RESULTS["splits"]["validation_matched"]
    mi = RESULTS["splits"]["validation_mismatched"]
    gap_m = ma["models"][b]["macroF1"] - ma["models"][a]["macroF1"]
    gap_x = mi["models"][b]["macroF1"] - mi["models"][a]["macroF1"]

    genres = []
    for split, sec in (("validation_matched", ma), ("validation_mismatched", mi)):
        for key, row in sec["genres"].items():
            delta = row["models"][b] - row["models"][a]
            lo, hi = DIAG[split]["genresBonferroni"][key]["delta"]
            genres.append({
                "key": key, "label": GENRE_LABELS_FR[key], "split": split,
                "delta": delta, "lo": lo, "hi": hi,
                "exclut_zero": lo > 0 or hi < 0,
            })
    excl = [g for g in genres if g["exclut_zero"]]
    traverse = [g for g in genres if not g["exclut_zero"]]

    case = next(e for e in RESULTS["examples"] if e["pairID"] == "142643c")
    paired_x = DIAG["validation_mismatched"]["paired"]
    paired_net = paired_x["bOnly"] - paired_x["aOnly"]

    def _controls(model, kind):
        rows = [r for r in RESULTS["controls"] if r["type"] == kind]
        correct = 0
        stable_juste = 0
        for r in rows:
            preds = [int(max(range(3), key=lambda i, p=p: p[i])) for p in r["models"][model]]
            correct += sum(int(p == g) for p, g in zip(preds, r["gold"]))
            stable_juste += int(preds[0] == preds[1] and preds[0] == r["gold"][0])
        return correct, stable_juste

    ctrl = {(m, k): _controls(m, k) for m in ("linear", "alignment") for k in ("style", "quantity")}
    b_evidence = next((e["delta"] for e in case["models"]["alignment"]["evidence"]
                       if e["word"].casefold() == "eliminate"), 0.0)
    lat = _load("latency.json")
    sysc = _load("systematic_controls.json")
    seeds = _load("seed_variation.json")
    cost = {row["ratio"]: row for row in DIAG["validation_mismatched"]["costSensitivity"]}

    def ms(d, *keys):
        cur = d
        for k in keys:
            cur = cur[k]
        return f"{cur:.1f}".replace(".", ",") + " ms"

    M = {
        "A_MATCHED": fr4(ma["models"][a]["macroF1"]),
        "B_MATCHED": fr4(ma["models"][b]["macroF1"]),
        "A_MISMATCHED": fr4(mi["models"][a]["macroF1"]),
        "B_MISMATCHED": fr4(mi["models"][b]["macroF1"]),
        "GAP_MATCHED": signed3(gap_m),
        "GAP_MISMATCHED": signed3(gap_x),
        "GAP_MATCHED_CI": _french_interval(ma["intervals"]["delta"]),
        "GAP_MISMATCHED_CI": _french_interval(mi["intervals"]["delta"]),
        "PAIRED_BOTH": f"{DIAG['validation_mismatched']['paired']['both']:,}".replace(",", " "),
        "PAIRED_A_ONLY": f"{DIAG['validation_mismatched']['paired']['aOnly']:,}".replace(",", " "),
        "PAIRED_B_ONLY": f"{DIAG['validation_mismatched']['paired']['bOnly']:,}".replace(",", " "),
        "PAIRED_NEITHER": f"{DIAG['validation_mismatched']['paired']['neither']:,}".replace(",", " "),
        "REJ_COV_B": pct1(mi["models"][b]["rejection"]["coverage"]),
        "REJ_RISK_B": pct1(mi["models"][b]["rejection"]["risk"]),
        "REJ_ACCEPTED_B": f"{mi['models'][b]['rejection']['accepted']:,}".replace(",", " "),
        "REJ_COV_A": pct1(mi["models"][a]["rejection"]["coverage"]),
        "REJ_RISK_A": pct1(mi["models"][a]["rejection"]["risk"]),
        "ECE_A": f"{fr3(ma['models'][a]['ece'])} / {fr3(mi['models'][a]['ece'])}",
        "ECE_B": f"{fr3(ma['models'][b]['ece'])} / {fr3(mi['models'][b]['ece'])}",
        "AURC_A_MISMATCHED": fr3(mi["models"][a]["curve"]["aurc"]),
        "AURC_B_MISMATCHED": fr3(mi["models"][b]["curve"]["aurc"]),
        "TRAIN_A_S": str(round(RESULTS["models"][a]["trainSeconds"])),
        "TRAIN_B_S": str(round(RESULTS["models"][b]["trainSeconds"])),
        "ITERS_A": str(RESULTS["models"][a]["iterations"]),
        "UNSEEN_B_MATCHED": fr3(ma["models"][b]["unseenF1"]),
        "UNSEEN_B_MISMATCHED": fr3(mi["models"][b]["unseenF1"]),
        "GENRES": genres,
        "GENRE_EXCL": excl,
        "GENRE_TRAVERSE": traverse,
        "GENRE_EXCL_COUNT": len(excl),
        "GENRE_EXCL_WORD": FR_WORDS[len(excl)].lower(),
        "GENRE_REST_WORD": FR_WORDS[len(traverse)].lower(),
        "CASE_A_PRED": pct1(case["models"][a]["probabilities"][case["models"][a]["prediction"]]),
        "CASE_B_PRED": pct1(case["models"][b]["probabilities"][case["models"][b]["prediction"]]),
        "CASE_A_CONTRA": pct1(case["models"][a]["probabilities"][2]),
        "CASE_B_CONTRA": pct1(case["models"][b]["probabilities"][2]),
        "CASE_A_PRED_W": f"{case['models'][a]['probabilities'][case['models'][a]['prediction']] * 100:.1f}",
        "CASE_B_PRED_W": f"{case['models'][b]['probabilities'][case['models'][b]['prediction']] * 100:.1f}",
        "CASE_B_EVIDENCE": signed3(b_evidence),
        "CASE_B_EVIDENCE_MAG": "+" + fr3(abs(b_evidence)),
        "PAIRED_NET": f"+{paired_net:,}".replace(",", " "),
        "GENRE_MAX_DELTA": signed3(max(g["delta"] for g in genres)),
        "CTRL_STYLE_A": f"{ctrl[('linear', 'style')][0]}/8",
        "CTRL_STYLE_B": f"{ctrl[('alignment', 'style')][0]}/8",
        "CTRL_QTY_A": f"{ctrl[('linear', 'quantity')][0]}/8",
        "CTRL_QTY_B": f"{ctrl[('alignment', 'quantity')][0]}/8",
        "CTRL_STYLE_A_N": ctrl[("linear", "style")][0],
        "CTRL_STYLE_B_N": ctrl[("alignment", "style")][0],
        "CTRL_QTY_A_N": ctrl[("linear", "quantity")][0],
        "CTRL_QTY_B_N": ctrl[("alignment", "quantity")][0],
        "CTRL_STYLE_A_STABLE": ctrl[("linear", "style")][1],
        "CTRL_STYLE_B_STABLE": ctrl[("alignment", "style")][1],
        "SEED_SD_B_MATCHED": fr4(seeds["macroF1"]["validation_matched"]["alignment"]["sd"]) if seeds else "—",
        "SEED_SD_B_MISMATCHED": fr4(seeds["macroF1"]["validation_mismatched"]["alignment"]["sd"]) if seeds else "—",
        "SEED_COUNT": str(seeds.get("seeds", "—")),
        "SYS_ACC_A": pct1(sysc["punctuation"]["linear"]["accuracy"]) if sysc else "—",
        "SYS_ACC_B": pct1(sysc["punctuation"]["alignment"]["accuracy"]) if sysc else "—",
        "SYS_STABLE_B": pct1(sysc["punctuation"]["alignment"]["stability"]) if sysc else "—",
        "SYS_N": f"{sysc['n']:,}".replace(",", " ") if sysc else "—",
        "LAT_MED_A": ms(lat, "linear", "medianMs") if lat else "—",
        "LAT_MED_B": ms(lat, "alignment", "medianMs") if lat else "—",
        "LAT_P95_A": ms(lat, "linear", "p95Ms") if lat else "—",
        "LAT_P95_B": ms(lat, "alignment", "p95Ms") if lat else "—",
        "COST_COV_R1": pct1(cost[1]["coverage"]),
        "COST_COV_R10": pct1(cost[10]["coverage"]),
        "COST_THR_R1": fr3(cost[1]["threshold"]),
        "COST_THR_R10": fr3(cost[10]["threshold"]),
    }
    return M


M = build()
