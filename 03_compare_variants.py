# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 3 : comparaison des deux variantes de pretraitement sur les
MEMES exemples, a l'aide d'une sonde sans entrainement.

La sonde n'est PAS un modele : c'est un instrument de diagnostic qui mesure
(a) l'ecart matched / mismatched, (b) la sensibilite au pretraitement,
(c) l'inutilite d'une confiance heuristique pour rejeter.
Le seuil (Jaccard >= 0.5) est fixe a priori, jamais ajuste sur les donnees.

Usage   : python 03_compare_variants.py
Entrees : cleaned/v1_minimal/*.jsonl, cleaned/v2_agressif/*.jsonl, examples_5.json
Sortie  : metrics.json
"""
import json
import re
import numpy as np

LABELS = {0: "entailment", 1: "neutral", 2: "contradiction"}
CLASSES = ["entailment", "neutral", "contradiction"]
SPLITS = ["validation_matched", "validation_mismatched"]
VARIANTS = ["v1_minimal", "v2_agressif"]
THRESH = 0.5          # fixe a priori
N_BOOT = 2000         # tirages bootstrap
SEED = 20261020       # graine fixe -> intervalles reproductibles

STOP = set("""a an the of to in and or is are was were be been being for on at by with as it its
this that these those i you he she we they them his her their our your my me him us do does did
from have has had will would can could should may might than then so if but""".split())
NEG = re.compile(r"\b(not|no|never|nobody|nothing|none|cannot|without)\b|n't")


def content(s):
    return {w for w in re.findall(r"[a-z0-9']+", s.lower()) if w not in STOP}


def jaccard(a, b):
    A, B = content(a), content(b)
    return len(A & B) / len(A | B) if A and B else 0.0


def sonde(premise, hypothesis):
    """Regle sans entrainement -> (label predit, confiance dans [0,1], jaccard)."""
    j = jaccard(premise, hypothesis)
    neg_p, neg_h = bool(NEG.search(premise)), bool(NEG.search(hypothesis))
    if neg_h and not neg_p:
        return 2, 1.0, j
    if j >= THRESH:
        return 0, min(1.0, (j - THRESH) / (1 - THRESH) + 0.5), j
    return 1, min(1.0, (THRESH - j) / THRESH + 0.5), j


# ------------------------------------------------------------------ metriques
def confusion(y_true, y_pred):
    m = np.zeros((3, 3), dtype=int)
    for t, p in zip(y_true, y_pred):
        m[t, p] += 1
    return m


def from_confusion(m):
    out = {}
    for c in range(3):
        tp = m[c, c]
        fp = m[:, c].sum() - tp
        fn = m[c, :].sum() - tp
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        out[CLASSES[c]] = {"precision": round(float(prec), 4),
                           "rappel": round(float(rec), 4),
                           "f1": round(float(f1), 4),
                           "support": int(m[c, :].sum())}
    macro = round(float(np.mean([out[c]["f1"] for c in CLASSES])), 4)
    return out, macro


def macro_f1_from_arrays(yt, yp):
    """Version vectorisee (pour le bootstrap) : F1 macro a partir des tableaux."""
    cell = np.bincount(yt * 3 + yp, minlength=9).reshape(3, 3)
    f1s = []
    for c in range(3):
        tp = cell[c, c]
        fp = cell[:, c].sum() - tp
        fn = cell[c, :].sum() - tp
        den = 2 * tp + fp + fn
        f1s.append(2 * tp / den if den else 0.0)
    return float(np.mean(f1s))


def bootstrap_ci(yt, yp, rng, n=N_BOOT):
    point = macro_f1_from_arrays(yt, yp)
    vals = np.empty(n)
    n_obs = len(yt)
    for i in range(n):
        idx = rng.integers(0, n_obs, n_obs)
        vals[i] = macro_f1_from_arrays(yt[idx], yp[idx])
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return {"macro_f1": round(point, 4),
            "ic95_bas": round(float(lo), 4),
            "ic95_haut": round(float(hi), 4),
            "n_tirages": n}


def risk_coverage(y_true, y_pred, conf):
    order = np.argsort(-conf, kind="stable")
    err = (np.array(y_true) != np.array(y_pred))[order]
    n = len(err)
    cum_err = np.cumsum(err)
    cover = np.arange(1, n + 1) / n
    risk = cum_err / np.arange(1, n + 1)
    # aire sous la courbe risque-couverture (plus bas = mieux)
    aurc = float(np.trapezoid(risk, cover)) if hasattr(np, "trapezoid") \
        else float(np.trapz(risk, cover))
    points = []
    for cov in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3):
        k = max(1, int(cov * n))
        points.append({"couverture": cov,
                       "risque": round(float(risk[k - 1]), 4),
                       "n": k})
    return {"points": points, "aurc": round(aurc, 4)}


def evaluate(rows, rng):
    yt = np.array([r["label"] for r in rows])
    preds = [sonde(r["premise"], r["hypothesis"]) for r in rows]
    yp = np.array([p[0] for p in preds])
    conf = np.array([p[1] for p in preds])
    jac = np.array([p[2] for p in preds])

    m = confusion(yt, yp)
    per_class, macro = from_confusion(m)
    res = {
        "n": len(rows),
        "exactitude": round(float((yt == yp).mean()), 4),
        "macro_f1": macro,
        "macro_f1_bootstrap": bootstrap_ci(yt, yp, rng),
        "par_classe": per_class,
        "matrice_confusion": {"lignes": "verite", "colonnes": "prediction",
                              "ordre": CLASSES, "valeurs": m.tolist()},
        "risque_couverture": risk_coverage(yt, yp, conf),
    }

    # par genre
    genres = sorted({r["genre"] for r in rows})
    res["par_genre"] = {}
    for g in genres:
        idx = np.array([i for i, r in enumerate(rows) if r["genre"] == g])
        mg = confusion(yt[idx], yp[idx])
        pc, mac = from_confusion(mg)
        res["par_genre"][g] = {
            "n": int(len(idx)),
            "exactitude": round(float((yt[idx] == yp[idx]).mean()), 4),
            "macro_f1": mac,
            "macro_f1_bootstrap": bootstrap_ci(yt[idx], yp[idx], rng, n=1000),
            "par_classe": pc,
        }

    # diagnostic lexical : le recouvrement separe-t-il les classes ?
    res["diagnostic_jaccard"] = {
        c: {"moyenne": round(float(jac[yt == i].mean()), 4),
            "mediane": round(float(np.median(jac[yt == i])), 4),
            "p10": round(float(np.percentile(jac[yt == i], 10)), 4),
            "p90": round(float(np.percentile(jac[yt == i], 90)), 4)}
        for i, c in enumerate(CLASSES)
    }
    # part des contradictions sans mot de negation (pieges lexicaux)
    no_neg = [(r["label"] == 2) and not NEG.search(r["hypothesis"]) for r in rows]
    res["contradictions_sans_negation"] = {
        "n": int(sum(no_neg)),
        "part": round(sum(no_neg) / max(1, sum(1 for r in rows if r["label"] == 2)), 4),
    }
    return res


def main():
    rng = np.random.default_rng(SEED)
    results = {"parametres": {"seuil_jaccard": THRESH, "n_bootstrap": N_BOOT,
                              "graine": SEED,
                              "regle": "negation introduite -> contradiction ; "
                                       "Jaccard >= seuil -> entailment ; sinon neutral"},
               "variantes": {}}

    print("=" * 78)
    print("SONDE SANS ENTRAINEMENT : negation + recouvrement lexical "
          f"(Jaccard >= {THRESH})")
    print(f"Bootstrap : {N_BOOT} tirages, graine {SEED}")
    print("=" * 78)

    for v in VARIANTS:
        results["variantes"][v] = {}
        for sp in SPLITS:
            rows = [json.loads(l) for l in open(f"cleaned/{v}/{sp}.jsonl", encoding="utf-8")]
            results["variantes"][v][sp] = evaluate(rows, rng)
            if v == "v1_minimal":
                # diagnostic lexical par ligne (sert aux figures, sans recalcul)
                with open(f"diagnostics_jaccard_{sp}.csv", "w", encoding="utf-8") as f:
                    f.write("pairID,genre,label,jaccard,confiance,prediction\n")
                    for r in rows:
                        p, c, j = sonde(r["premise"], r["hypothesis"])
                        f.write(f"{r['pairID']},{r['genre']},{r['label']},"
                                f"{j:.4f},{c:.4f},{p}\n")

    for v in VARIANTS:
        print(f"\n### {v}")
        for sp in SPLITS:
            r = results["variantes"][v][sp]
            b = r["macro_f1_bootstrap"]
            print(f"  {sp:<24} n={r['n']}  exactitude={r['exactitude']:.3f}  "
                  f"macro-F1={r['macro_f1']:.3f} "
                  f"[{b['ic95_bas']:.3f}, {b['ic95_haut']:.3f}]")
            for c in CLASSES:
                d = r["par_classe"][c]
                print(f"      {c:<15} P={d['precision']:.3f} R={d['rappel']:.3f} "
                      f"F1={d['f1']:.3f} support={d['support']}")
            print(f"      matrice de confusion {r['matrice_confusion']['valeurs']}")
            for g, d in r["par_genre"].items():
                bg = d["macro_f1_bootstrap"]
                print(f"      {g:<12} n={d['n']:<5} macro-F1={d['macro_f1']:.3f} "
                      f"[{bg['ic95_bas']:.3f}, {bg['ic95_haut']:.3f}]")
            print(f"      AURC={r['risque_couverture']['aurc']:.4f}  "
                  + "  ".join(f"c={p['couverture']:.0%}->{p['risque']:.3f}"
                              for p in r["risque_couverture"]["points"]))
            print(f"      Jaccard par label : "
                  + "  ".join(f"{c}={d['moyenne']:.3f}"
                              for c, d in r["diagnostic_jaccard"].items()))
            print(f"      contradictions sans negation : "
                  f"{r['contradictions_sans_negation']['n']} "
                  f"({r['contradictions_sans_negation']['part']:.1%})")

    print("\n### Ecart matched -> mismatched (macro-F1)")
    for v in VARIANTS:
        a = results["variantes"][v]["validation_matched"]["macro_f1"]
        b = results["variantes"][v]["validation_mismatched"]["macro_f1"]
        print(f"  {v:<14} {a:.4f} -> {b:.4f}  (delta {b - a:+.4f})")

    print("\n### Effet du pretraitement sur les 5 exemples de travail")
    ex = json.load(open("examples_5.json", encoding="utf-8"))
    cinq = []
    for e in ex:
        rec = {"tag": e["tag"], "pairID": e["pairID"], "verite": e["label_name"],
               "predictions": {}}
        for v in VARIANTS:
            rows = {json.loads(l)["pairID"]: json.loads(l)
                    for l in open(f"cleaned/{v}/validation_matched.jsonl", encoding="utf-8")}
            r = rows[e["pairID"]]
            p, c, j = sonde(r["premise"], r["hypothesis"])
            rec["predictions"][v] = {"label": LABELS[p], "confiance": round(c, 3),
                                     "jaccard": round(j, 3),
                                     "correct": LABELS[p] == e["label_name"]}
        cinq.append(rec)
        line = f"  [{e['tag']:<28}] or={e['label_name']:<14}"
        for v in VARIANTS:
            d = rec["predictions"][v]
            line += (f" {v}={d['label']}(conf={d['confiance']:.2f})"
                     f"{'' if d['correct'] else ' FAUX'}")
        print(line)
    results["cinq_exemples"] = cinq

    with open("metrics.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("\n>> metrics.json ecrit")


if __name__ == "__main__":
    main()
