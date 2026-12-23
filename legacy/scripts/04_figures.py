# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Seance 1 / etape 4 : figures du rapport.

Toutes les figures sont construites a partir des fichiers JSON/CSV produits
par les etapes 1 a 3 : aucun chiffre n'est recalcule ici.

Usage   : python 04_figures.py
Entrees : exploration_stats.json, preprocess_stats.json, metrics.json,
          diagnostics_jaccard_validation_*.csv
Sorties : figures/*.pdf (+ figures/*.png) et figures/figures_manifest.json
"""
import json
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

FIG = "figures"
CLASSES = ["entailment", "neutral", "contradiction"]
COLORS = {"entailment": "#4c78a8", "neutral": "#f58518", "contradiction": "#e45756"}
VCOL = {"v1_minimal": "#2b6cb0", "v2_agressif": "#c05621"}

plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
    "savefig.bbox": "tight",
})

manifest = []


def save(fig, name, title, sources):
    os.makedirs(FIG, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"))
    plt.close(fig)
    manifest.append({"fichier": f"figures/{name}.pdf", "titre": title,
                     "sources": sources})
    print(f"  figures/{name}.pdf")


def fig_labels_genre(explo):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
    for ax, split, titre in zip(axes, ["validation_matched", "validation_mismatched"],
                                ["matched", "mismatched"]):
        cross = explo["splits"][split]["croisement_genre_label"]
        genres = sorted(cross)
        bottom = np.zeros(len(genres))
        for c in CLASSES:
            vals = np.array([cross[g].get(c, 0) for g in genres], dtype=float)
            pct = 100 * vals / vals.sum() * len(genres) / len(genres)
            ax.bar(genres, pct, bottom=bottom, label=c, color=COLORS[c], width=0.72)
            for i, (v, b) in enumerate(zip(pct, bottom)):
                if v > 4:
                    ax.text(i, b + v / 2, f"{v:.0f}", ha="center", va="center",
                            fontsize=7, color="white")
            bottom += pct
        ax.set_title(f"Répartition des labels par genre ({titre})")
        ax.set_ylabel("part (%)")
        ax.set_ylim(0, 100)
        ax.tick_params(axis="x", rotation=20)
        # legende dans la bande vide au-dessus des barres (60 %) : elle ne
        # recouvre ni le titre ni les etiquettes
        ax.legend(frameon=False, fontsize=7.5, loc="upper center", ncol=3,
                  bbox_to_anchor=(0.5, 1.0))
    save(fig, "fig1_labels_par_genre",
         "Repartition des labels par genre", ["exploration_stats.json"])


def fig_longueurs(explo):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
    for ax, split, titre in zip(axes, ["validation_matched", "validation_mismatched"],
                                ["matched", "mismatched"]):
        lg = explo["splits"][split]["longueurs_par_genre"]
        genres = sorted(lg)
        pos = np.arange(len(genres))
        prem = [lg[g]["premise"]["mediane"] for g in genres]
        hyp = [lg[g]["hypothesis"]["mediane"] for g in genres]
        ax.bar(pos - 0.19, prem, width=0.36, label="prémisse", color="#4c78a8")
        ax.bar(pos + 0.19, hyp, width=0.36, label="hypothèse", color="#f58518")
        for i, (p, h) in enumerate(zip(prem, hyp)):
            ax.text(i - 0.19, p + 0.4, f"{p:.0f}", ha="center", fontsize=7)
            ax.text(i + 0.19, h + 0.4, f"{h:.0f}", ha="center", fontsize=7)
        ax.set_xticks(pos, genres, rotation=20)
        ax.set_title(f"Longueur médiane en mots ({titre})")
        ax.set_ylabel("mots")
    axes[0].legend(frameon=False, fontsize=8)
    save(fig, "fig2_longueurs_par_genre",
         "Longueurs medianes par genre", ["exploration_stats.json"])


def fig_artefact(explo):
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    splits = ["validation_matched", "validation_mismatched"]
    x = np.arange(len(CLASSES))
    w = 0.36
    for k, (split, titre, col) in enumerate(zip(splits, ["matched", "mismatched"],
                                                ["#2b6cb0", "#c05621"])):
        d = explo["splits"][split]["longueur_hypothese_par_label"]
        moy = [d[c]["moyenne"] for c in CLASSES]
        et = [d[c]["ecart_type"] for c in CLASSES]
        ax.bar(x + (k - 0.5) * w, moy, width=w, yerr=et, capsize=3,
               label=titre, color=col)
        for i, m in enumerate(moy):
            ax.text(i + (k - 0.5) * w, m + 0.25, f"{m:.2f}", ha="center", fontsize=7)
    ax.set_xticks(x, CLASSES)
    ax.set_ylabel("longueur moyenne de l'hypothèse (mots)")
    ax.set_title("Artefact : la longueur de l'hypothèse dépend du label")
    ax.legend(frameon=False, fontsize=8)
    save(fig, "fig3_artefact_longueur_hypothese",
         "Longueur de l'hypothese par label", ["exploration_stats.json"])


def fig_pretraitement(prep):
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.6))
    splits = ["validation_matched", "validation_mismatched"]
    labels = ["matched", "mismatched"]
    variants = ["v1_minimal", "v2_agressif"]

    ax = axes[0, 0]
    for i, v in enumerate(variants):
        vals = [prep["variantes"][v][s]["pct_lignes_modifiees"] for s in splits]
        ax.bar(np.arange(2) + (i - 0.5) * 0.36, vals, width=0.36, label=v, color=VCOL[v])
        for j, val in enumerate(vals):
            ax.text(j + (i - 0.5) * 0.36, val + 1, f"{val:.1f}", ha="center", fontsize=7)
    ax.set_title("Lignes modifiées (%)")
    ax.set_xticks(np.arange(2), labels)
    ax.set_ylim(0, 118)   # marge pour l'etiquette a 100 %

    ax = axes[0, 1]
    for i, v in enumerate(variants):
        avant = [prep["variantes"][v][s]["avant"]["vocabulaire"] for s in splits]
        apres = [prep["variantes"][v][s]["apres"]["vocabulaire"] for s in splits]
        ax.bar(np.arange(2) + (i - 0.5) * 0.36, apres, width=0.36, label=v, color=VCOL[v])
        for j, (a, b) in enumerate(zip(avant, apres)):
            ax.text(j + (i - 0.5) * 0.36, b + 200, f"{b}\n({(b - a) / a:+.0%})",
                    ha="center", fontsize=6.5)
    ax.set_title("Vocabulaire après prétraitement")
    ax.set_xticks(np.arange(2), labels)
    ax.set_ylim(0, 24000)

    ax = axes[1, 0]
    for i, v in enumerate(variants):
        vals = [prep["variantes"][v][s]["lignes_quantite_deformee"] for s in splits]
        ax.bar(np.arange(2) + (i - 0.5) * 0.36, vals, width=0.36, label=v, color=VCOL[v])
        for j, val in enumerate(vals):
            ax.text(j + (i - 0.5) * 0.36, val + 25, f"{val}", ha="center", fontsize=7)
    ax.set_title("Lignes dont une quantité est déformée")
    ax.set_xticks(np.arange(2), labels)
    ax.set_ylim(0, 1650)

    ax = axes[1, 1]
    for i, v in enumerate(variants):
        vals = [prep["variantes"][v][s]["lignes_ou_le_nombre_de_mots_augmente"]
                for s in splits]
        ax.bar(np.arange(2) + (i - 0.5) * 0.36, vals, width=0.36, label=v, color=VCOL[v])
        for j, val in enumerate(vals):
            ax.text(j + (i - 0.5) * 0.36, val + 15, f"{val}", ha="center", fontsize=7)
    ax.set_title("Lignes où le nombre de mots augmente")
    ax.set_xticks(np.arange(2), labels)
    ax.set_ylim(0, 1000)

    fig.suptitle("Effet du prétraitement : V1 minimal vs V2 agressif", y=1.01)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    handles, labels_leg = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels_leg, frameon=False, fontsize=8, ncol=2,
               loc="lower center", bbox_to_anchor=(0.5, 0.0))
    save(fig, "fig4_effet_pretraitement",
         "Effet compare de V1 et V2", ["preprocess_stats.json"])


def fig_macro_f1(metrics):
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4), sharey=True)
    for ax, split, titre in zip(axes, ["validation_matched", "validation_mismatched"],
                                ["matched", "mismatched"]):
        genres = sorted(metrics["variantes"]["v1_minimal"][split]["par_genre"])
        x = np.arange(len(genres))
        for i, v in enumerate(["v1_minimal", "v2_agressif"]):
            d = metrics["variantes"][v][split]["par_genre"]
            moy = [d[g]["macro_f1"] for g in genres]
            lo = [d[g]["macro_f1"] - d[g]["macro_f1_bootstrap"]["ic95_bas"] for g in genres]
            hi = [d[g]["macro_f1_bootstrap"]["ic95_haut"] - d[g]["macro_f1"] for g in genres]
            ax.bar(x + (i - 0.5) * 0.36, moy, width=0.36, yerr=[lo, hi], capsize=2.5,
                   label=v, color=VCOL[v])
        ax.set_xticks(x, genres, rotation=20)
        ax.set_title(f"Macro-F1 par genre ({titre})")
        ax.set_ylabel("macro-F1")
        ax.set_ylim(0, 0.6)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Macro-F1 par genre, sonde sans entrainement (IC 95 % bootstrap)", y=1.02)
    save(fig, "fig5_macro_f1_par_genre",
         "Macro-F1 par genre avec IC 95 %", ["metrics.json"])


def fig_risque_couverture(metrics):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
    for ax, split, titre in zip(axes, ["validation_matched", "validation_mismatched"],
                                ["matched", "mismatched"]):
        for v in ["v1_minimal", "v2_agressif"]:
            rc = metrics["variantes"][v][split]["risque_couverture"]
            cov = [p["couverture"] for p in rc["points"]]
            risk = [p["risque"] for p in rc["points"]]
            ax.plot(cov, risk, marker="o", ms=3.5, color=VCOL[v],
                    label=f"{v} (AURC={rc['aurc']:.3f})")
        ax.axhline(metrics["variantes"]["v1_minimal"][split]["risque_couverture"]
                   ["points"][0]["risque"], ls=":", lw=1, color="grey")
        ax.set_xlabel("couverture")
        ax.set_title(f"Risque-couverture ({titre})")
        ax.invert_xaxis()
        ax.legend(frameon=False, fontsize=7.5)
    axes[0].set_ylabel("risque (1 - exactitude)")
    fig.suptitle("Rejeter sur la confiance heuristique ne réduit presque pas le risque",
                 y=1.07)
    save(fig, "fig6_risque_couverture",
         "Courbes risque-couverture", ["metrics.json"])


def fig_confusion(metrics):
    fig, axes = plt.subplots(2, 2, figsize=(6.8, 5.6))
    for i, v in enumerate(["v1_minimal", "v2_agressif"]):
        for j, (split, titre) in enumerate(zip(
                ["validation_matched", "validation_mismatched"], ["matched", "mismatched"])):
            ax = axes[i, j]
            m = np.array(metrics["variantes"][v][split]["matrice_confusion"]["valeurs"])
            im = ax.imshow(m, cmap="Blues")
            for a in range(3):
                for b in range(3):
                    ax.text(b, a, f"{m[a, b]}", ha="center", va="center", fontsize=8,
                            color="white" if m[a, b] > m.max() * 0.55 else "black")
            ax.set_xticks(range(3), ["E", "N", "C"])
            ax.set_yticks(range(3), ["E", "N", "C"])
            ax.set_xlabel("prédiction")
            ax.set_ylabel("vérité")
            ax.set_title(f"{v} / {titre}", fontsize=9)
            ax.grid(False)
    fig.suptitle("Matrices de confusion de la sonde (E=entailment, N=neutral, C=contradiction)",
                 y=1.0)
    fig.tight_layout()
    save(fig, "fig7_matrices_confusion",
         "Matrices de confusion", ["metrics.json"])


def fig_jaccard():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
    for ax, split, titre in zip(axes, ["validation_matched", "validation_mismatched"],
                                ["matched", "mismatched"]):
        rows = list(csv.DictReader(open(f"diagnostics_jaccard_{split}.csv",
                                        encoding="utf-8")))
        data = [[float(r["jaccard"]) for r in rows if r["label"] == str(i)]
                for i in range(3)]
        bp = ax.boxplot(data, patch_artist=True, widths=0.55, showfliers=False)
        ax.set_xticks(range(1, 4), CLASSES)
        for patch, c in zip(bp["boxes"], CLASSES):
            patch.set_facecolor(COLORS[c])
            patch.set_alpha(0.75)
        for i, d in enumerate(data):
            ax.text(i + 1, np.median(d) + 0.02, f"{np.median(d):.2f}",
                    ha="center", fontsize=7)
        ax.set_title(f"Jaccard des mots de contenu ({titre})")
        ax.set_ylabel("Jaccard")
    fig.suptitle("Le recouvrement lexical sépare entailment du reste, "
                 "mais pas neutral de contradiction", y=1.02)
    save(fig, "fig8_jaccard_par_label",
         "Recouvrement lexical par label", ["diagnostics_jaccard_validation_*.csv"])


def main():
    print("Génération des figures")
    explo = json.load(open("exploration_stats.json", encoding="utf-8"))
    prep = json.load(open("preprocess_stats.json", encoding="utf-8"))
    metrics = json.load(open("metrics.json", encoding="utf-8"))

    fig_labels_genre(explo)
    fig_longueurs(explo)
    fig_artefact(explo)
    fig_pretraitement(prep)
    fig_macro_f1(metrics)
    fig_risque_couverture(metrics)
    fig_confusion(metrics)
    fig_jaccard()

    with open(os.path.join(FIG, "figures_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f">> {len(manifest)} figures ecrites dans {FIG}/")


if __name__ == "__main__":
    main()
