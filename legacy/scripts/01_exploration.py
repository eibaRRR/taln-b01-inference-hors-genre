# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 1 : exploration du corpus et selection de 5 exemples.

Usage   : python 01_exploration.py
Entrees : nyu-mll/multi_nli (cache Hugging Face)
Sorties : exploration_stats.json   (toutes les statistiques citees dans le rapport)
          examples_5.json          (les 5 entrees examinees)
          exemples_quantite.json   (reserve pour l'extension "quantites")
"""
import json
import re
import statistics
import collections
from datasets import load_dataset
from multinli_source import DATASET as DS_NAME, REVISION

LABELS = {0: "entailment", 1: "neutral", 2: "contradiction"}
CLASSES = ["entailment", "neutral", "contradiction"]

STOP = set("""a an the of to in and or is are was were be been being for on at by with as it its
this that these those i you he she we they them his her their our your my me him us do does did
from have has had will would can could should may might than then so if but""".split())

# motifs de qualite (signales, jamais corriges automatiquement)
FLAG_SOFT_HYPHEN = "\u00ad"
FLAG_MOJIBAKE = re.compile(r"\?{2}|\?[\u00a8\u00a1\u00a4]|\u02e8|\u02e0")
FLAG_NO_SPACE = re.compile(r"[a-z][.?!][A-Z]")

# les 5 exemples sont choisis par criteres explicites puis figes par pairID
PICKS = [
    ("typique_entailment", "522e"),
    ("typique_neutral", "117487n"),
    ("typique_contradiction", "9616c"),
    ("difficile_piege_lexical", "142643c"),
    ("difficile_oral_coreference", "50830c"),
]
QUANTITE_IDS = ["98066c", "2073c", "78013c"]


def content_words(s):
    return [w for w in re.findall(r"[a-z0-9']+", s.lower()) if w not in STOP]


def jaccard(a, b):
    A, B = set(content_words(a)), set(content_words(b))
    return len(A & B) / len(A | B) if A and B else 0.0


def describe_lengths(values):
    v = sorted(values)
    n = len(v)
    return {
        "n": n,
        "moyenne": round(statistics.mean(v), 2),
        "ecart_type": round(statistics.pstdev(v), 2),
        "min": v[0],
        "q1": v[n // 4],
        "mediane": statistics.median(v),
        "q3": v[(3 * n) // 4],
        "max": v[-1],
    }


def main():
    ds = load_dataset(DS_NAME, revision=REVISION)
    stats = {
        "dataset": DS_NAME,
        "licence_indiquee": "cc-by-3.0 (a verifier sur la page source)",
        "colonnes": ds["train"].column_names,
        "splits": {},
    }

    print("=" * 78)
    print("1. STRUCTURE DU CORPUS")
    print("=" * 78)
    print(ds)
    print("\nColonnes :", stats["colonnes"])

    print()
    print("=" * 78)
    print("2. GENRES, LABELS ET LONGUEURS PAR SPLIT")
    print("=" * 78)

    for split in ds:
        d = ds[split]
        genres = collections.Counter(d["genre"])
        labels = collections.Counter(LABELS[x] for x in d["label"])
        cross = collections.defaultdict(collections.Counter)
        for g, lab in zip(d["genre"], d["label"]):
            cross[g][LABELS[lab]] += 1

        pl = [len(x.split()) for x in d["premise"]]
        hl = [len(x.split()) for x in d["hypothesis"]]

        by_genre_lengths = {}
        for g in sorted(cross):
            idx = [i for i, gg in enumerate(d["genre"]) if gg == g]
            gp = [pl[i] for i in idx]
            gh = [hl[i] for i in idx]
            by_genre_lengths[g] = {
                "n": len(idx),
                "premise": describe_lengths(gp),
                "hypothesis": describe_lengths(gh),
                "ratio_hyp_prem": round(statistics.mean(gh) / statistics.mean(gp), 3),
            }

        # artefact : longueur de l'hypothese par label
        hyp_by_label = {}
        for c in CLASSES:
            vals = [hl[i] for i, lab in enumerate(d["label"]) if LABELS[lab] == c]
            hyp_by_label[c] = describe_lengths(vals)

        # controles de qualite
        seen, dup = set(), 0
        for p, h in zip(d["premise"], d["hypothesis"]):
            k = (p, h)
            if k in seen:
                dup += 1
            seen.add(k)

        flags = {
            "trait_union_conditionnel": sum(1 for p, h in zip(d["premise"], d["hypothesis"])
                                            if FLAG_SOFT_HYPHEN in p or FLAG_SOFT_HYPHEN in h),
            "mojibake_probable": sum(1 for p, h in zip(d["premise"], d["hypothesis"])
                                     if FLAG_MOJIBAKE.search(p + h)),
            "point_sans_espace": sum(1 for p, h in zip(d["premise"], d["hypothesis"])
                                     if FLAG_NO_SPACE.search(p + h)),
            "caracteres_non_ascii": sum(1 for p, h in zip(d["premise"], d["hypothesis"])
                                        if any(ord(c) > 127 for c in p + h)),
        }

        stats["splits"][split] = {
            "n": len(d),
            "genres": dict(genres),
            "labels": dict(labels),
            "labels_non_annotes": sum(1 for x in d["label"] if x == -1),
            "croisement_genre_label": {g: dict(c) for g, c in sorted(cross.items())},
            "longueurs_globales": {"premise": describe_lengths(pl),
                                   "hypothesis": describe_lengths(hl)},
            "longueurs_par_genre": by_genre_lengths,
            "longueur_hypothese_par_label": hyp_by_label,
            "qualite": {
                "premise_vide": sum(1 for x in d["premise"] if not x.strip()),
                "hypothese_vide": sum(1 for x in d["hypothesis"] if not x.strip()),
                "doublons_premise_hypothese": dup,
                **flags,
            },
        }

        print(f"\n--- {split} : {len(d)} lignes ---")
        print("genres :", dict(genres))
        print("labels :", dict(labels), "| non annotes :",
              stats["splits"][split]["labels_non_annotes"])
        print(f"{'genre':<14}{'n':>7}{'entail':>9}{'neutral':>9}{'contra':>9}"
              f"{'prem_moy':>10}{'hyp_moy':>9}{'ratio':>7}")
        for g in sorted(cross):
            c = cross[g]
            L = by_genre_lengths[g]
            print(f"{g:<14}{sum(c.values()):>7}{c['entailment']:>9}{c['neutral']:>9}"
                  f"{c['contradiction']:>9}{L['premise']['moyenne']:>10.1f}"
                  f"{L['hypothesis']['moyenne']:>9.1f}{L['ratio_hyp_prem']:>7.2f}")
        print("longueur hypothese par label :",
              {c: hyp_by_label[c]["moyenne"] for c in CLASSES})
        print("qualite :", stats["splits"][split]["qualite"])

    # ------------------------------------------------------------ 5 exemples
    print()
    print("=" * 78)
    print("3. LES 5 ENTREES EXAMINEES")
    print("=" * 78)
    vm = ds["validation_matched"]
    by_id = {x["pairID"]: x for x in vm}

    out = []
    for tag, pid in PICKS:
        x = by_id.get(pid)
        if x is None:
            print(f"[{tag}] pairID {pid} introuvable")
            continue
        rec = {
            "tag": tag,
            "pairID": x["pairID"],
            "genre": x["genre"],
            "label": x["label"],
            "label_name": LABELS[x["label"]],
            "premise": x["premise"],
            "hypothesis": x["hypothesis"],
            "premise_mots": len(x["premise"].split()),
            "hypothesis_mots": len(x["hypothesis"].split()),
            "jaccard_mots_contenu": round(jaccard(x["premise"], x["hypothesis"]), 3),
        }
        out.append(rec)
        print(f"\n[{rec['tag']}]  genre={rec['genre']}  label={rec['label_name']}  "
              f"pairID={rec['pairID']}  Jaccard={rec['jaccard_mots_contenu']}")
        print(f"  P ({rec['premise_mots']} mots) : {rec['premise']}")
        print(f"  H ({rec['hypothesis_mots']} mots) : {rec['hypothesis']}")

    with open("examples_5.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    # ------------------------------------------- reserve "quantites" (binome)
    print()
    print("=" * 78)
    print("4. RESERVE POUR L'EXTENSION 'QUANTITES'")
    print("=" * 78)
    q_out = []
    for pid in QUANTITE_IDS:
        x = by_id.get(pid)
        if x is None:
            continue
        q_out.append({"pairID": x["pairID"], "genre": x["genre"], "label": x["label"],
                      "label_name": LABELS[x["label"]],
                      "premise": x["premise"], "hypothesis": x["hypothesis"]})
        print(f"\n[{x['pairID']}] {x['genre']} / {LABELS[x['label']]}")
        print("  P:", x["premise"])
        print("  H:", x["hypothesis"])
    with open("exemples_quantite.json", "w", encoding="utf-8") as f:
        json.dump(q_out, f, ensure_ascii=False, indent=2)

    with open("exploration_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print(f"\n>> exploration_stats.json ({len(stats['splits'])} splits), "
          f"examples_5.json ({len(out)}), exemples_quantite.json ({len(q_out)}) ecrits")


if __name__ == "__main__":
    main()
