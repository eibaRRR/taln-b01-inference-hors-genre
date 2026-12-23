# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 : pretraitement et comparaison avant/apres, deux variantes.

  V1 "minimal"     : nettoyage de surface, sans toucher au sens ni aux indices
                     de negation / de quantite.
  V2 "agressif"    : V1 + minuscules, ponctuation retiree, dysfluences orales
                     retirees, nombres en toutes lettres -> chiffres.

Usage : python 02_preprocess.py
Sorties : cleaned/v1_minimal/*.jsonl, cleaned/v2_agressif/*.jsonl,
          preprocess_stats.json
"""
import json
import os
import re
import collections
from datasets import load_dataset
from multinli_source import DATASET, REVISION

LABELS = {0: "entailment", 1: "neutral", 2: "contradiction"}
SPLITS_OUT = ["validation_matched", "validation_mismatched"]

# ---------------------------------------------------------------- V1 : minimal
TYPO = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " ",
}
# caracteres invisibles (trait d'union conditionnel, zero-width) : purement
# techniques, ils ne portent aucun sens -> on les retire.
INVISIBLE = "\u00ad\u200b\u200c\u200d\ufeff"


def v1_minimal(s):
    """Nettoyage de surface : espaces, apostrophes typographiques, tirets,
    caracteres invisibles. Ne touche ni a la casse, ni a la ponctuation,
    ni aux nombres, ni aux marqueurs de negation."""
    s = s.strip()
    for ch in INVISIBLE:
        s = s.replace(ch, "")
    for a, b in TYPO.items():
        s = s.replace(a, b)
    s = re.sub(r"\s+", " ", s)
    return s


# motifs de qualite signales mais NON corriges automatiquement
FLAG_SOFT_HYPHEN = re.compile("\u00ad")
FLAG_MOJIBAKE = re.compile(r"\?{2}|\?[\u00a8\u00a1\u00a4]|\u02e8|\u02e0")
FLAG_NO_SPACE = re.compile(r"[a-z][.?!][A-Z]")


# ------------------------------------------------------------- V2 : agressif
FILLERS = ["uh", "um", "uh-huh", "um-hum", "you know", "i mean", "well,"]
NUMWORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
    "hundred": "100", "thousand": "1000",
}
KEEP_PUNCT = {"?", "%", "$"}


def v2_agressif(s):
    s = v1_minimal(s).lower()
    for f in FILLERS:
        s = s.replace(" " + f + " ", " ")
    s = re.sub(r"[^\w\s%?$'\-]", " ", s)          # ponctuation forte retiree
    s = re.sub(r"\s+", " ", s).strip()
    toks = []
    for t in s.split():
        toks.append(NUMWORDS.get(t, t))
    return " ".join(toks)


VARIANTS = {"v1_minimal": v1_minimal, "v2_agressif": v2_agressif}

# ------------------------------------------------------------------- mesures
QTY = re.compile(r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|"
                 r"twenty|thirty|forty|fifty|hundred|thousand|percent|half|"
                 r"third|quarter|double|triple)\b", re.I)
NEG = re.compile(r"\b(not|no|never|nobody|nothing|none|cannot|without|n't)\b|n't", re.I)


def measure(texts):
    return {
        "lignes": len(texts),
        "caracteres": sum(len(t) for t in texts),
        "mots": sum(len(t.split()) for t in texts),
        "mots_moyens": round(sum(len(t.split()) for t in texts) / max(1, len(texts)), 2),
        "vocabulaire": len({w for t in texts for w in t.lower().split()}),
    }


def main():
    ds = load_dataset(DATASET, revision=REVISION)
    os.makedirs("cleaned", exist_ok=True)
    stats = {"dataset": DATASET, "variantes": {}}

    for vname, fn in VARIANTS.items():
        stats["variantes"][vname] = {}
        for split in SPLITS_OUT:
            d = ds[split]
            prem = [fn(x) for x in d["premise"]]
            hyp = [fn(x) for x in d["hypothesis"]]
            raw = [x["premise"] + " " + x["hypothesis"] for x in d]
            new = [p + " " + h for p, h in zip(prem, hyp)]

            changed = sum(1 for a, b in zip(raw, new) if a != b)
            qty_before = sum(1 for t in raw if QTY.search(t))
            qty_after = sum(1 for t in new if QTY.search(t))
            # une expression de quantite est "deformee" si le nombre de
            # nombres differents ou leur forme change
            qty_deformed = 0
            for a, b in zip(raw, new):
                na = re.findall(r"\d+", a.lower())
                nb = re.findall(r"\d+", b.lower())
                wa = {w for w in NUMWORDS if re.search(r"\b%s\b" % w, a.lower())}
                wb = {w for w in NUMWORDS if re.search(r"\b%s\b" % w, b.lower())}
                if na != nb or wa != wb:
                    qty_deformed += 1
            neg_before = sum(1 for t in raw if NEG.search(t))
            neg_after = sum(1 for t in new if NEG.search(t))
            flags = {
                "trait_union_conditionnel": sum(1 for t in raw if FLAG_SOFT_HYPHEN.search(t)),
                "mojibake_probable": sum(1 for t in raw if FLAG_MOJIBAKE.search(t)),
                "point_sans_espace": sum(1 for t in raw if FLAG_NO_SPACE.search(t)),
            }
            rows_more_words = sum(1 for a, b in zip(raw, new)
                                  if len(b.split()) > len(a.split()))

            before, after = measure(raw), measure(new)
            stats["variantes"][vname][split] = {
                "avant": before,
                "apres": after,
                "lignes_modifiees": changed,
                "pct_lignes_modifiees": round(100 * changed / len(raw), 1),
                "lignes_avec_quantite_avant": qty_before,
                "lignes_avec_quantite_apres": qty_after,
                "lignes_quantite_deformee": qty_deformed,
                "lignes_avec_negation_avant": neg_before,
                "lignes_avec_negation_apres": neg_after,
                "lignes_ou_le_nombre_de_mots_augmente": rows_more_words,
                "signalements_qualite": flags,
            }

            outdir = os.path.join("cleaned", vname)
            os.makedirs(outdir, exist_ok=True)
            path = os.path.join(outdir, split + ".jsonl")
            with open(path, "w", encoding="utf-8") as f:
                for x, p, h in zip(d, prem, hyp):
                    f.write(json.dumps({
                        "pairID": x["pairID"], "genre": x["genre"],
                        "label": x["label"], "label_name": LABELS[x["label"]],
                        "premise": p, "hypothesis": h,
                    }, ensure_ascii=False) + "\n")

    with open("preprocess_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------- affichage
    for vname in VARIANTS:
        print("=" * 78)
        print(f"VARIANTE {vname}")
        print("=" * 78)
        for split in SPLITS_OUT:
            s = stats["variantes"][vname][split]
            b, a = s["avant"], s["apres"]
            print(f"\n--- {split} ---")
            print(f"  lignes                 : {b['lignes']}")
            print(f"  lignes modifiees       : {s['lignes_modifiees']} "
                  f"({s['pct_lignes_modifiees']} %)")
            print(f"  caracteres   avant/apres: {b['caracteres']} -> {a['caracteres']} "
                  f"({a['caracteres'] - b['caracteres']:+d})")
            print(f"  mots         avant/apres: {b['mots']} -> {a['mots']} "
                  f"({a['mots'] - b['mots']:+d})")
            print(f"  mots moyens  avant/apres: {b['mots_moyens']} -> {a['mots_moyens']}")
            print(f"  vocabulaire  avant/apres: {b['vocabulaire']} -> {a['vocabulaire']}")
            print(f"  lignes avec quantite   : {s['lignes_avec_quantite_avant']} -> "
                  f"{s['lignes_avec_quantite_apres']} "
                  f"(deformees : {s['lignes_quantite_deformee']})")
            print(f"  lignes avec negation   : {s['lignes_avec_negation_avant']} -> "
                  f"{s['lignes_avec_negation_apres']}")
            print(f"  lignes ou le nb de mots augmente : "
                  f"{s['lignes_ou_le_nombre_de_mots_augmente']}")
            print(f"  signalements qualite (brut) : {s['signalements_qualite']}")

    # ----------------------------------------- avant/apres sur les 5 exemples
    if os.path.exists("examples_5.json"):
        ex = json.load(open("examples_5.json", encoding="utf-8"))
        print("\n" + "=" * 78)
        print("AVANT / APRES SUR LES 5 EXEMPLES DE TRAVAIL")
        print("=" * 78)
        for e in ex:
            print(f"\n[{e['tag']}] {e['genre']} / {e['label_name']} ({e['pairID']})")
            print(f"  P brut : {e['premise']}")
            print(f"  P V1   : {v1_minimal(e['premise'])}")
            print(f"  P V2   : {v2_agressif(e['premise'])}")
            print(f"  H brut : {e['hypothesis']}")
            print(f"  H V1   : {v1_minimal(e['hypothesis'])}")
            print(f"  H V2   : {v2_agressif(e['hypothesis'])}")

    if os.path.exists("exemples_quantite.json"):
        ex = json.load(open("exemples_quantite.json", encoding="utf-8"))
        print("\n" + "=" * 78)
        print("EFFET DE V2 SUR LES EXEMPLES DE QUANTITE (extension binome)")
        print("=" * 78)
        for e in ex:
            print(f"\n[{e['pairID']}] {e['label_name']}")
            print(f"  P brut : {e['premise']}")
            print(f"  P V2   : {v2_agressif(e['premise'])}")
            print(f"  H brut : {e['hypothesis']}")
            print(f"  H V2   : {v2_agressif(e['hypothesis'])}")

    print("\n>> cleaned/ et preprocess_stats.json ecrits")


if __name__ == "__main__":
    main()
