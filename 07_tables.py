# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 7 : tableaux LaTeX generes depuis les donnees.

Aucun chiffre du rapport n'est saisi a la main : chaque tableau est produit
ici a partir de exploration_stats.json, preprocess_stats.json, metrics.json,
des manifestes de figures et du manifeste d'audit.

Usage   : python 07_tables.py
Sorties : tables/*.tex
"""
import json
import os
import datetime

OUT = "tables"
CLASSES = ["entailment", "neutral", "contradiction"]
SPLITS = [("validation_matched", "matched"), ("validation_mismatched", "mismatched")]
VARIANTS = ["v1_minimal", "v2_agressif"]


def esc(s):
    """Echappe les caracteres speciaux LaTeX."""
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"),
                 ("$", r"\$"), ("#", r"\#"), ("_", r"\_"), ("{", r"\{"),
                 ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")]:
        s = s.replace(a, b)
    return s


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  tables/{name}")


def num(x):
    """Entier avec separateur de milliers LaTeX."""
    return f"{int(x):,}".replace(",", r"\,")


def fr(x, n=3):
    """Nombre au format francais (virgule decimale)."""
    return f"{x:.{n}f}".replace(".", ",")


def pct(x, n=1):
    return f"{100 * x:.{n}f}".replace(".", ",") + r"~\%"


def pathcell(s):
    """Chemin en \\texttt avec coupures possibles (paquet seqsplit)."""
    return r"\texttt{\seqsplit{" + esc(s) + "}}"


def main():
    explo = json.load(open("exploration_stats.json", encoding="utf-8"))
    prep = json.load(open("preprocess_stats.json", encoding="utf-8"))
    met = json.load(open("metrics.json", encoding="utf-8"))

    # ------------------------------------------------------- splits / genres
    rows = []
    for split, lab in SPLITS:
        s = explo["splits"][split]
        genres = ", ".join(sorted(s["genres"]))
        rows.append(f"{lab} & {s['n']:,}".replace(",", r"\,") +
                    f" & {esc(genres)} & " +
                    " & ".join(num(s["labels"][c]) for c in CLASSES) + r" \\")
    write("tab_splits.tex",
          "{\\footnotesize\\begin{tabular}{lr>{\\raggedright\\arraybackslash"
          "\\hyphenpenalty=10000}p{4.6cm}rrr}\n\\toprule\n"
          "Split & $n$ & Genres & Entailment & Neutral & Contradiction \\\\\n"
          "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------- genres x labels (x2)
    for split, lab in SPLITS:
        s = explo["splits"][split]
        rows = []
        for g in sorted(s["croisement_genre_label"]):
            c = s["croisement_genre_label"][g]
            n = sum(c.values())
            rows.append(f"{esc(g)} & {n} & " +
                        " & ".join(f"{c[k]} ({pct(c[k] / n, 0)})" for k in CLASSES) +
                        r" \\")
        write(f"tab_genre_labels_{lab}.tex",
              "\\begin{tabular}{lrrrr}\n\\toprule\n"
              "Genre & $n$ & Entailment & Neutral & Contradiction \\\\\n\\midrule\n"
              + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ------------------------------------------------------------ longueurs
    rows = []
    for split, lab in SPLITS:
        lg = explo["splits"][split]["longueurs_par_genre"]
        for g in sorted(lg):
            d = lg[g]
            rows.append(f"{lab} & {esc(g)} & {d['n']} & "
                        f"{fr(d['premise']['moyenne'], 1)} & {d['premise']['mediane']:.0f} & "
                        f"{fr(d['hypothesis']['moyenne'], 1)} & {d['hypothesis']['mediane']:.0f} & "
                        f"{fr(d['ratio_hyp_prem'], 2)} \\\\")
    write("tab_longueurs.tex",
          "\\begin{tabular}{llrrrrrr}\n\\toprule\n"
          "Split & Genre & $n$ & Pr\\'emisse moy. & m\\'ed. & Hypoth\\`ese moy. & m\\'ed. & ratio \\\\\n"
          "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # -------------------------------------------------------------- qualite
    rows = []
    for split, lab in [("train", "train")] + SPLITS:
        q = explo["splits"][split]["qualite"]
        rows.append(f"{lab} & {q['premise_vide']} & {q['hypothese_vide']} & "
                    f"{q['doublons_premise_hypothese']} & "
                    f"{q['trait_union_conditionnel']} & {q['mojibake_probable']} & "
                    f"{q['point_sans_espace']} & {q['caracteres_non_ascii']} \\\\")
    write("tab_qualite.tex",
          "{\\scriptsize\\begin{tabular}{lrrrrrrr}\n\\toprule\n"
          "Split & Pr\\'em. vide & Hyp. vide & Doubl. & Tiret cond. & Mojibake & "
          "Point coll\\'e & Non-ASCII \\\\\n\\midrule\n"
          + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------------------- artefact
    rows = []
    for split, lab in SPLITS:
        d = explo["splits"][split]["longueur_hypothese_par_label"]
        rows.append(f"{lab} & " + " & ".join(
            f"{fr(d[c]['moyenne'], 2)} ({fr(d[c]['ecart_type'], 2)})" for c in CLASSES)
            + r" \\")
    write("tab_artefact.tex",
          "\\begin{tabular}{lccc}\n\\toprule\n"
          "Split & Entailment & Neutral & Contradiction \\\\\n\\midrule\n"
          + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # -------------------------------------------------------- pretraitement
    # Tableau transpose : les quatre combinaisons variante x split tiennent en
    # colonnes, les indicateurs en lignes. Une seule ligne de 8 colonnes
    # debordait de 115 pt de la largeur de texte.
    cells = {}
    for v in VARIANTS:
        for split, lab in SPLITS:
            cells[(v, lab)] = prep["variantes"][v][split]
    combos = [(v, lab) for v in VARIANTS for _, lab in SPLITS]
    head = "Indicateur & " + " & ".join(
        "\\shortstack{%s\\\\%s}" % (
            v.replace("v1_minimal", "V1").replace("v2_agressif", "V2").replace("_", r"\_"),
            "mism." if lab == "mismatched" else lab)
        for v, lab in combos) + r" \\"
    lignes = []
    lignes.append("Lignes modifi\\'ees & " + " & ".join(
        pct(cells[(v, lab)]["pct_lignes_modifiees"] / 100)
        for v, lab in combos) + r" \\")
    lignes.append("$\\Delta$ mots & " + " & ".join(
        num(cells[(v, lab)]["apres"]["mots"] - cells[(v, lab)]["avant"]["mots"])
        for v, lab in combos) + r" \\")
    lignes.append("$\\Delta$ vocabulaire & " + " & ".join(
        num(cells[(v, lab)]["apres"]["vocabulaire"]
            - cells[(v, lab)]["avant"]["vocabulaire"])
        for v, lab in combos) + r" \\")
    lignes.append("Quantit\\'es d\\'eform\\'ees & " + " & ".join(
        num(cells[(v, lab)]["lignes_quantite_deformee"])
        for v, lab in combos) + r" \\")
    lignes.append("Lignes o\\`u le nombre de mots augmente & " + " & ".join(
        num(cells[(v, lab)]["lignes_ou_le_nombre_de_mots_augmente"])
        for v, lab in combos) + r" \\")
    lignes.append("N\\'egations perdues & " + " & ".join(
        num(cells[(v, lab)]["lignes_avec_negation_avant"]
            - cells[(v, lab)]["lignes_avec_negation_apres"])
        for v, lab in combos) + r" \\")
    write("tab_pretraitement.tex",
          "{\\footnotesize\\begin{tabular}{p{5.4cm}rrrr}\n\\toprule\n"
          + head + "\n\\midrule\n" + "\n".join(lignes)
          + "\n\\bottomrule\n\\end{tabular}}\n")
    # ---------------------------------------------------- metriques globales
    rows = []
    for v in VARIANTS:
        for split, lab in SPLITS:
            r = met["variantes"][v][split]
            b = r["macro_f1_bootstrap"]
            rows.append(f"{esc(v)} & {lab} & {r['n']} & {fr(r['exactitude'])} & "
                        f"{fr(r['macro_f1'])} & [{fr(b['ic95_bas'])}, {fr(b['ic95_haut'])}] & "
                        f"{fr(r['risque_couverture']['aurc'])} \\\\")
    write("tab_metriques_globales.tex",
          "{\\small\\begin{tabular}{llrrrrr}\n\\toprule\n"
          "Variante & Split & $n$ & Exactitude & Macro-F1 & IC 95 \\% & AURC \\\\\n"
          "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------------------ par classe
    for v in VARIANTS:
        rows = []
        for split, lab in SPLITS:
            r = met["variantes"][v][split]
            for c in CLASSES:
                d = r["par_classe"][c]
                rows.append(f"{lab} & {c} & {d['support']} & {fr(d['precision'])} & "
                            f"{fr(d['rappel'])} & {fr(d['f1'])} \\\\")
        write(f"tab_par_classe_{v}.tex",
              "\\begin{tabular}{llrrrr}\n\\toprule\n"
              "Split & Classe & Support & Pr\\'ecision & Rappel & F1 \\\\\n\\midrule\n"
              + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ------------------------------------------------------ macro-F1 par genre
    for split, lab in SPLITS:
        rows = []
        genres = sorted(met["variantes"]["v1_minimal"][split]["par_genre"])
        for g in genres:
            d1 = met["variantes"]["v1_minimal"][split]["par_genre"][g]
            d2 = met["variantes"]["v2_agressif"][split]["par_genre"][g]
            b1, b2 = d1["macro_f1_bootstrap"], d2["macro_f1_bootstrap"]
            rows.append(f"{esc(g)} & {d1['n']} & {fr(d1['exactitude'])} & "
                        f"{fr(d1['macro_f1'])} & [{fr(b1['ic95_bas'])}, {fr(b1['ic95_haut'])}] & "
                        f"{fr(d2['macro_f1'])} & [{fr(b2['ic95_bas'])}, {fr(b2['ic95_haut'])}] \\\\")
        write(f"tab_macro_f1_genre_{lab}.tex",
              "\\begin{tabular}{lrrrrrr}\n\\toprule\n"
              "Genre & $n$ & Exact. V1 & Macro-F1 V1 & IC 95 \\% V1 & Macro-F1 V2 & IC 95 \\% V2 \\\\\n"
              "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ------------------------------------------------------ risque-couverture
    rows = []
    covs = [p["couverture"] for p in
            met["variantes"]["v1_minimal"]["validation_matched"]["risque_couverture"]["points"]]
    for cov in covs:
        cells = []
        for v in VARIANTS:
            for split, _ in SPLITS:
                pts = {p["couverture"]: p["risque"] for p in
                       met["variantes"][v][split]["risque_couverture"]["points"]}
                cells.append(fr(pts[cov]))
        rows.append(f"{pct(cov, 0)} & " + " & ".join(cells) + r" \\")
    write("tab_risque_couverture.tex",
          "\\begin{tabular}{lrrrr}\n\\toprule\n"
          "Couverture & V1 matched & V1 mismatched & V2 matched & V2 mismatched \\\\\n"
          "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

    # ---------------------------------------------------- matrices de confusion
    for v in VARIANTS:
        blocks = []
        for split, lab in SPLITS:
            m = met["variantes"][v][split]["matrice_confusion"]["valeurs"]
            lines = [f"\\multicolumn{{4}}{{l}}{{\\textit{{{lab}}}}} \\\\"]
            for i, c in enumerate(CLASSES):
                lines.append(f"\\quad {c} & " + " & ".join(str(x) for x in m[i]) + r" \\")
            blocks.append("\n".join(lines))
        write(f"tab_confusion_{v}.tex",
              "\\begin{tabular}{lrrr}\n\\toprule\n"
              "V\\'erit\\'e $\\downarrow$ / Pr\\'ediction $\\rightarrow$ & "
              "Entailment & Neutral & Contradiction \\\\\n\\midrule\n"
              + "\n\\midrule\n".join(blocks) + "\n\\bottomrule\n\\end{tabular}\n")

    # ---------------------------------------------------------- 5 exemples
    ex = json.load(open("examples_5.json", encoding="utf-8"))
    pred = {e["tag"]: e for e in met["cinq_exemples"]}
    rows = []
    for e in ex:
        p = pred[e["tag"]]
        v1 = p["predictions"]["v1_minimal"]
        v2 = p["predictions"]["v2_agressif"]
        rows.append(
            f"{esc(e['tag'])} & {esc(e['genre'])} & {e['pairID']} & "
            f"{e['label_name']} & {fr(e['jaccard_mots_contenu'], 2)} & "
            f"{v1['label']} ({fr(v1['confiance'], 2)}) & "
            f"{v2['label']} ({fr(v2['confiance'], 2)}) \\\\")
    write("tab_cinq_exemples.tex",
          "{\\scriptsize\\begin{tabular}{lllrrll}\n\\toprule\n"
          "Cas & Genre & pairID & V\\'erit\\'e & Jaccard & V1 (conf.) & V2 (conf.) \\\\\n"
          "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------- textes des 5 exemples
    rows = []
    for e in ex:
        rows.append(
            f"\\textbf{{{esc(e['tag'])}}} ({esc(e['genre'])}, {e['pairID']}, "
            f"v\\'erit\\'e : \\textit{{{e['label_name']}}})\\\\\n"
            f"P ({e['premise_mots']} mots) : {esc(e['premise'])}\\\\\n"
            f"H ({e['hypothesis_mots']} mots) : {esc(e['hypothesis'])}\\\\[2pt]")
    write("tab_textes_exemples.tex", "\n".join(rows) + "\n")

    # ------------------------------------------------------ reserve quantites
    q = json.load(open("exemples_quantite.json", encoding="utf-8"))
    rows = [f"{e['pairID']} & {esc(e['genre'])} & {e['label_name']} & "
            f"{esc(e['premise'])} & {esc(e['hypothesis'])} \\\\" for e in q]
    write("tab_exemples_quantite.tex",
          "{\\small\\begin{tabular}{lll>{\\raggedright\\arraybackslash}p{5.2cm}"
          ">{\\raggedright\\arraybackslash}p{4.4cm}}\n\\toprule\n"
          "pairID & Genre & V\\'erit\\'e & Pr\\'emisse & Hypoth\\`ese \\\\\n\\midrule\n"
          + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------------ exemples de style
    st = json.load(open("exemples_style.json", encoding="utf-8"))
    rows = [f"{e['id']} & {e['relation']} & {esc(e['premise'])} & "
            f"{esc(e['hypothesis'])} & {esc(e['variante_style'])} \\\\" for e in st]
    write("tab_exemples_style.tex",
          "{\\small\\begin{tabular}{ll>{\\raggedright\\arraybackslash}p{4.1cm}"
          ">{\\raggedright\\arraybackslash}p{3.4cm}"
          ">{\\raggedright\\arraybackslash}p{3.6cm}}\n\\toprule\n"
          "ID & Relation & Pr\\'emisse & Hypoth\\`ese & Variante de style \\\\\n\\midrule\n"
          + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------------ inventaire figures
    fm = json.load(open("figures/figures_manifest.json", encoding="utf-8"))
    cm = json.load(open("figures/captures_manifest.json", encoding="utf-8"))
    def base(p):
        return os.path.basename(str(p).replace("\\", "/"))
    rows = [f"\\texttt{{{esc(base(f['fichier']))}}} & {esc(f['titre'])} & "
            f"{pathcell(', '.join(f['sources']))} \\\\" for f in fm]
    rows += [f"\\texttt{{{esc(base(c['fichier']))}}} & {esc(c['titre'])} & "
             f"{pathcell(c['source'])} \\\\" for c in cm["captures"]]
    write("tab_inventaire_figures.tex",
          "{\\scriptsize\\begin{tabular}{>{\\raggedright\\arraybackslash}p{5.6cm}"
          ">{\\raggedright\\arraybackslash}p{4.8cm}"
          ">{\\raggedright\\arraybackslash}p{4.4cm}}\n\\toprule\n"
          "Fichier (dans \\texttt{figures/}) & R\\^ole & Source des donn\\'ees \\\\\n\\midrule\n"
          + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # -------------------------------------------------------------- audit
    if os.path.exists("audit/MANIFEST.json"):
        man = json.load(open("audit/MANIFEST.json", encoding="utf-8"))
        key = [a for a in man["artefacts"]
               if a["chemin"].endswith((".py", ".json", ".csv", ".tex", ".md", ".pdf"))
               and not a["chemin"].startswith(("logs/", "figures/capture"))]
        rows = [f"{pathcell(a['chemin'])} & {a['octets']:,}".replace(",", r"\,") +
                f" & \\texttt{{{a['sha256'][:16]}\\ldots}} \\\\" for a in key]
        write("tab_manifest.tex",
              "{\\footnotesize\\begin{tabular}{p{8.6cm}rr}\n\\toprule\n"
              "Fichier & Octets & SHA-256 (16 premiers caract\\`eres) \\\\\n\\midrule\n"
              + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

        write("tab_audit_resume.tex",
              "\\begin{tabular}{ll}\n\\toprule\n"
              f"Date de g\\'en\\'eration & {esc(man['genere_le'])} \\\\\n"
              f"Artefacts couverts & {man['nb_artefacts']} \\\\\n"
              f"Empreinte des m\\'etriques & \\texttt{{{man['empreinte_metriques'][:24]}\\ldots}} \\\\\n"
              f"Python & {esc(man['environnement']['python'].split()[0])} \\\\\n"
              f"Plateforme & {esc(man['environnement']['plateforme'])} \\\\\n"
              + "\n".join(f"{esc(k)} & {esc(v)} \\\\"
                          for k, v in man["environnement"]["paquets"].items())
              + "\n\\bottomrule\n\\end{tabular}\n")

    # ----------------------------------------------------------- historique
    if os.path.exists("audit/HISTORY.jsonl"):
        hist = [json.loads(l) for l in open("audit/HISTORY.jsonl", encoding="utf-8")]
        rows = []
        for h in hist:
            etapes = ", ".join(f"{e['etape'].split('_')[0]} ({e['duree_s']}~s)"
                               for e in h["etapes"])
            rows.append(f"{esc(h['run_id'])} & {esc(h['statut'])} & "
                        f"{fr(h['duree_totale_s'], 1)}~s & {len(h['etapes'])} & "
                        f"{esc(etapes)} \\\\")
        write("tab_historique.tex",
              "{\\footnotesize\\begin{tabular}{p{2.6cm}lp{1.5cm}rp{6.6cm}}\n\\toprule\n"
              "Ex\\'ecution & Statut & Dur\\'ee & \\'Etapes & D\\'etail \\\\\n\\midrule\n"
              + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")

    # ------------------------------------------------- journal de la derniere
    # On ne retient que les executions TERMINEES (run.json ecrit a la fin) :
    # steps.jsonl est incremental et peut etre vide en cours d'execution.
    run_dirs = sorted(d for d in os.listdir("logs") if os.path.isdir(os.path.join("logs", d)))
    last = None
    for d in reversed(run_dirs):
        candidate = os.path.join("logs", d)
        run_file = os.path.join(candidate, "run.json")
        if not os.path.exists(run_file):
            continue
        data = json.load(open(run_file, encoding="utf-8"))
        # on ne montre qu'une execution complete et reussie
        if data.get("statut") == "succes" and len(data.get("etapes", [])) >= 8:
            last = candidate
            break
    if last:
        etapes = json.load(open(os.path.join(last, "run.json"),
                                encoding="utf-8"))["etapes"]
        rows = [f"{esc(e['etape'])} & {esc(e['description'])} & {e['code_sortie']} & "
                f"{fr(e['duree_s'], 2)}~s & {num(e['octets_journal'])}"
                f" & {pathcell(os.path.basename(e['journal']))} \\\\" for e in etapes]
        write("tab_derniere_execution.tex",
              "{\\scriptsize\\begin{tabular}{p{3.6cm}p{3.6cm}rrrp{3.9cm}}\n\\toprule\n"
              "\\'Etape & R\\^ole & Code & Dur\\'ee & Octets & Journal \\\\\n\\midrule\n"
              + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}}\n")
        # Resume ASCII regenere depuis run.json : evite tout caractere non
        # ASCII que listings ne sait pas relire dans un \lstinputlisting.
        run = json.load(open(os.path.join(last, "run.json"), encoding="utf-8"))
        n_exec = len(run["etapes"])
        n_etapes = len({e["etape"] for e in run["etapes"]})
        lines = [f"Execution {run['run_id']} : {n_exec} executions, {n_etapes} etapes distinctes"]
        for e in run["etapes"]:
            flag = "OK " if e["code_sortie"] == 0 else "ECHEC"
            lines.append(f"[{flag}] {e['etape']:<28} {e['duree_s']:7.2f} s")
        lines.append(f"Termine en {run['duree_totale_s']:.1f} s - statut : {run['statut']}")
        write("run_summary.txt", "\n".join(lines) + "\n")

    write("tab_date.tex", datetime.datetime.now().strftime("%d/%m/%Y") + "\n")
    print(">> tableaux ecrits dans tables/")


if __name__ == "__main__":
    main()
