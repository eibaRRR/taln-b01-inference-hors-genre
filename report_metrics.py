"""Recompute diagnostics and draw vector figures for the EMSI engineering report."""
import csv
import gzip
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    average_precision_score, balanced_accuracy_score, classification_report,
    cohen_kappa_score, matthews_corrcoef, precision_recall_curve, roc_auc_score, roc_curve,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures/nli"
SPLITS = ("validation_matched", "validation_mismatched")
SHORT = ("Matched", "Mismatched")
MODELS = ("linear", "alignment")
LABELS = ("Implication", "Neutre", "Contradiction")
PALETTE = ("#2352a0", "#a74a27")
CLASS = ("#3d7b4f", "#a98234", "#766580")
GENRES = {
    "fiction": "Fiction", "government": "Administration", "slate": "Presse Slate", "telephone": "Téléphone",
    "travel": "Guide de voyage", "facetoface": "Face à face", "letters": "Lettres", "nineeleven": "Rapport du 11-Septembre",
    "oup": "Ouvrages OUP", "verbatim": "Revue Verbatim",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "axes.titlesize": 10.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.labelcolor": "#303c35", "axes.edgecolor": "#758276",
    "grid.color": "#d9e0d9", "grid.linewidth": .55, "pdf.fonttype": 42,
})


def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))


def save(figure, name):
    figure.savefig(OUT/f"{name}.pdf", bbox_inches="tight", pad_inches=.09,
                   metadata={"Title": name, "CreationDate": None})
    plt.close(figure)


def probability_array(results):
    loaded = {(s, k): [] for s in SPLITS for k in MODELS}
    with gzip.open(ROOT/"evaluation/predictions.csv.gz", "rt", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["split"], row["model"]
            if len(loaded[key]) != int(row["row"]):
                raise ValueError(f"Invalid row order in {key}")
            loaded[key].append([int(row["gold"]), *(float(row["p_"+label]) for label in results["classes"])])
    return {key: np.asarray(val) for key, val in loaded.items()}


def measure(y, p):
    pred = p.argmax(1)
    truth = np.eye(3)[y]
    report = classification_report(y,pred,labels=np.arange(3),output_dict=True,zero_division=0)
    matrix = np.zeros((3,3),dtype=int)
    np.add.at(matrix, (y,pred), 1)
    tn = len(y)-matrix.sum(0)-matrix.sum(1)+np.diag(matrix)
    error = pred != y
    return {
        "balancedAccuracy": balanced_accuracy_score(y,pred), "mcc": matthews_corrcoef(y,pred),
        "kappa": cohen_kappa_score(y,pred), "weightedF1": report["weighted avg"]["f1-score"],
        "macroPrecision": report["macro avg"]["precision"],
        "macroRocAuc": roc_auc_score(truth,p,average="macro"),
        "macroAP": average_precision_score(truth,p,average="macro"),
        "errorAuc": roc_auc_score(error,-p.max(1)),
        "class": [{
            "precision": report[str(i)]["precision"], "recall": report[str(i)]["recall"],
            "f1": report[str(i)]["f1-score"], "n": int(report[str(i)]["support"]),
            "specificity": float(tn[i]/(len(y)-matrix.sum(1)[i])),
            "rocAuc": roc_auc_score(truth[:,i], p[:,i]), "averagePrecision": average_precision_score(truth[:,i],p[:,i]),
        } for i in range(3)],
    }


def selective(y,p,coverage):
    sorted_scores = np.sort(p.max(1))[::-1]
    threshold = sorted_scores[int(np.ceil(coverage*len(y)))-1]
    accept = p.max(1) >= threshold
    return {"coverage": float(accept.mean()), "risk": float((p[accept].argmax(1)!=y[accept]).mean())}


def _macro_f1_from_counts(counts):
    """counts: (..., 3, 3) confusion matrices -> macro-F1 along last axes."""
    diagonal = np.diagonal(counts, axis1=-2, axis2=-1)
    denominator = counts.sum(axis=-1) + counts.sum(axis=-2)
    f1 = np.divide(2*diagonal, denominator, out=np.zeros_like(diagonal, dtype=float),
                   where=denominator > 0)
    return f1.mean(axis=-1)


def genre_bonferroni_intervals(y, pred_a, pred_b, premises, genres, seed=37411, draws=5000):
    """Grouped bootstrap delta (B-A) per genre at Bonferroni level 99.5%.

    Ten genre intervals are reported (5 per split); the family-wise level of
    95% therefore uses alpha = .05/10 = .005 per interval.
    """
    out = {}
    for gi, genre in enumerate(sorted(set(genres))):
        mask = np.array([g == genre for g in genres])
        group_idx = {}
        # Group by casefolded premise, like evaluate_nli.normalized, so the
        # bootstrap clusters match the training-split grouping exactly.
        codes = [group_idx.setdefault(p.casefold(), len(group_idx)) for p in np.asarray(premises)[mask]]
        counts = np.zeros((len(group_idx), 2, 9), dtype=np.int32)
        for j, pred in enumerate((pred_a[mask], pred_b[mask])):
            np.add.at(counts[:, j], (codes, 3*y[mask] + pred), 1)
        rng = np.random.default_rng(seed + 100*gi)
        n = len(counts)
        deltas = []
        for i in range(0, draws, 250):
            batch = rng.integers(n, size=(min(250, draws-i), n))
            summed = counts[batch].sum(axis=1).reshape(-1, 2, 3, 3)
            f1 = _macro_f1_from_counts(summed)
            deltas.append(f1[:, 1] - f1[:, 0])
        deltas = np.concatenate(deltas)
        out[genre] = {"level": 0.995, "draws": draws,
                      "delta": np.quantile(deltas, [.0025, .9975]).tolist()}
    return out


def cost_sensitivity(y, p):
    """Expected cost vs acceptance threshold for several editorial cost ratios.

    Accepted error cost: 1 unit, except a missed contradiction (gold =
    contradiction, accepted prediction different) costed R units. A rejected
    pair costs 1 unit (human review). The real editorial ratio R is not fixed
    by MultiNLI, so this table quantifies how the optimal operating point
    moves with R instead of pretending a single optimum exists.
    """
    pred = p.argmax(1)
    scores = p.max(1)
    missed_contra = (y == 2) & (pred != 2)
    other_error = (pred != y) & (y != 2)
    rows = []
    for ratio in (1, 3, 5, 10):
        best = None
        for threshold in np.unique(np.quantile(scores, np.linspace(0, 1, 201))):
            accepted = scores >= threshold
            cost = (ratio*(accepted & missed_contra).sum()
                    + (accepted & other_error).sum()
                    + (~accepted).sum()) / len(y)
            if best is None or cost < best["costPerPair"]:
                best = {"ratio": ratio, "threshold": float(threshold),
                        "coverage": float(accepted.mean()),
                        "risk": float((pred[accepted] != y[accepted]).mean()) if accepted.any() else None,
                        "costPerPair": float(cost)}
        rows.append(best)
    return rows


def diagnose(results, arrays):
    diagnostics = {}
    for split in SPLITS:
        a,b = [arrays[split,key] for key in MODELS]
        y = a[:,0].astype(int)
        if len(y) != results["splits"][split]["n"] or not np.array_equal(a[:,0],b[:,0]):
            raise ValueError(f"Unequal evaluation rows for {split}")
        if not all(np.allclose(p[:,1:].sum(1),1) and np.isfinite(p).all() for p in (a,b)):
            raise ValueError(f"Invalid probabilities for {split}")
        hit_a = a[:,1:].argmax(1)==y
        hit_b = b[:,1:].argmax(1)==y
        with (ROOT/f"cleaned/v1_minimal/{split}.jsonl").open(encoding="utf-8") as stream:
            cleaned_rows = [json.loads(row) for row in stream]
        length = np.array([len(row["premise"].split()) for row in cleaned_rows])
        diagnostics[split] = {
            "paired": {"both": int((hit_a&hit_b).sum()), "aOnly": int((hit_a&~hit_b).sum()),
                       "bOnly": int((~hit_a&hit_b).sum()), "neither": int((~hit_a&~hit_b).sum())},
            "models": {},
            "genresBonferroni": genre_bonferroni_intervals(
                y, a[:,1:].argmax(1), b[:,1:].argmax(1),
                [row["premise"] for row in cleaned_rows],
                [row["genre"] for row in cleaned_rows]),
            "costSensitivity": cost_sensitivity(y, b[:,1:]),
        }
        for key, full in zip(MODELS,(a,b),strict=True):
            p = full[:,1:]
            rows = []
            for label,mask in (("1 à 12 mots",length<=12),("13 à 24 mots",(length>12)&(length<=24)),
                               ("25 mots et plus",length>24)):
                sub = classification_report(y[mask],p[mask].argmax(1),labels=np.arange(3),output_dict=True,zero_division=0)
                rows.append({"range":label,"n":int(mask.sum()),"macroF1":sub["macro avg"]["f1-score"],
                             "accuracy":sub["accuracy"]})
            data = {
                **measure(y,p), "length": rows,
                "sharedCoverage": {str(c):selective(y,p,c) for c in (0.5,0.8,0.9,1.0)},
            }
            recorded = results["splits"][split]["models"][key]
            if any(abs(m["f1"]-f)>1e-10 for m,f in zip(data["class"],recorded["classF1"],strict=True)):
                raise ValueError(f"Class F1 mismatch: {split}, {key}")
            diagnostics[split]["models"][key] = data
    return diagnostics


def plot_corpus(audit):
    fig,axs=plt.subplots(1,2,figsize=(8.3,2.65),layout="constrained", sharex=True)
    for ax,s,caption in zip(axs,SPLITS,SHORT,strict=True):
        genres=audit["splits"][s]["genres"]
        y=np.arange(len(genres))
        left=np.zeros(len(genres))
        for i,(label,color) in enumerate(zip(LABELS,CLASS,strict=True)):
            val=np.array([v[i] for v in genres.values()])
            ax.barh(y,val,left=left,color=color,height=.57,label=label)
            left+=val
        ax.set(yticks=y,yticklabels=[GENRES[g] for g in genres],title=caption,xlabel="Nombre de paires")
        ax.invert_yaxis()
        ax.grid(axis="x")
        ax.set_axisbelow(True)
    axs[-1].legend(loc="upper center",bbox_to_anchor=(.15,-.33),ncols=3,frameon=False)
    save(fig,"corpus")


def plot_preprocess(audit):
    fig,axs=plt.subplots(1,2,figsize=(8.3,2.35),layout="constrained")
    for i,(field,title) in enumerate((("changed","Paires modifiées"),("quantityMarkerFieldsChanged","Champs avec marqueurs de quantité modifiés"))):
        ax=axs[i]
        for j,(variant,label,color) in enumerate(zip(("v1_minimal","v2_agressif"),("V1 minimale","V2 agressive"),PALETTE,strict=True)):
            val=[audit["exports"][s][variant][field] for s in SPLITS]
            bars=ax.bar(np.arange(2)+(j-.5)*.31,val,width=.29,color=color,label=label)
            ax.bar_label(bars,padding=3,fmt="%d",fontsize=8)
        ax.set(xticks=range(2),xticklabels=SHORT,title=title,ylim=(0,max(ax.get_ylim()[1],100)*1.12))
        ax.grid(axis="y")
        ax.set_axisbelow(True)
    axs[0].legend(frameon=False,loc="upper left",fontsize=8)
    save(fig,"pretraitement")


def plot_training(results):
    history=results["models"]["alignment"]["history"]
    ep=[e["epoch"] for e in history]
    fig,axs=plt.subplots(1,2,figsize=(8.3,2.4),layout="constrained")
    for ax,(field,title,color) in zip(axs,(("loss","Perte moyenne sur le train",PALETTE[0]),
                                          ("devF1","Macro-F1 sur le développement",PALETTE[1])),strict=True):
        values=[e[field] for e in history]
        ax.plot(ep,values,marker="o",color=color)
        ax.set(xticks=ep,xlabel="Époque",title=title)
        ax.grid(axis="y")
        if field=="devF1":
            chosen=results["models"]["alignment"]["bestEpoch"]
            ax.axvline(chosen,color="#616b60",linestyle=":",label=f"Époque retenue : {chosen}")
            ax.legend(frameon=False,fontsize=8,loc="lower right")
    save(fig,"apprentissage")


def plot_genres(results, diagnostics=None):
    fig,axs=plt.subplots(1,2,figsize=(8.3,2.6),layout="constrained",sharex=True)
    for ax,s,title in zip(axs,SPLITS,SHORT,strict=True):
        groups=results["splits"][s]["genres"]
        points=np.array([g["models"]["alignment"]-g["models"]["linear"] for g in groups.values()])
        corrected=(diagnostics or {}).get(s,{}).get("genresBonferroni",{})
        if corrected:
            intervals=np.array([corrected[g]["delta"] for g in groups]).T
        else:
            intervals=np.array([g["intervals"]["delta"] for g in groups.values()]).T
        y=np.arange(len(points))
        ax.hlines(y,intervals[0],intervals[1],color=PALETTE[1],lw=1.15)
        ax.scatter(points,y,color=PALETTE[1],s=15,zorder=3)
        ax.axvline(0,color="#405348",linestyle="--",lw=.85)
        ax.set(yticks=y,yticklabels=[GENRES[g] for g in groups],title=title,xlabel="Différence de macro-F1 (B − A)")
        ax.invert_yaxis()
        ax.grid(axis="x")
    save(fig,"genres")


def plot_confusion(results):
    fig,axs=plt.subplots(2,2,figsize=(8.1,4.55),layout="constrained")
    for i,(s,split) in enumerate(zip(SPLITS,SHORT,strict=True)):
        for j,k in enumerate(MODELS):
            ax=axs[i,j]
            mat=np.array(results["splits"][s]["models"][k]["matrix"])
            ratios=mat/mat.sum(1,keepdims=True)
            image=ax.imshow(ratios,vmin=0,vmax=1,cmap="Blues",aspect="auto")
            ax.set(title=f"{split} | {'AB'[j]}",xticks=range(3),yticks=range(3),
                   xticklabels=("Impl.","Neutre","Contr."),yticklabels=LABELS if j==0 else ("","",""))
            for a in range(3):
                for b in range(3):
                    ax.text(b,a,f"{mat[a,b]:,}\n{ratios[a,b]:.0%}".replace(","," "),ha="center",va="center",
                            fontsize=8.5,color="white" if ratios[a,b]>.56 else "#183146")
    fig.colorbar(image,ax=axs,shrink=.7,label="Part de la classe réelle")
    save(fig,"confusion")


def plot_reliability(results, arrays):
    fig,axs=plt.subplots(1,2,figsize=(8.3,3.05),layout="constrained",sharex=True,sharey=True)
    for ax,s,title in zip(axs,SPLITS,SHORT,strict=True):
        ax.plot((.29,1),(.29,1),color="#777e75",linestyle="--",lw=.8,label="Calibration idéale")
        for k,color,letter in zip(MODELS,PALETTE,"AB",strict=True):
            bins=results["splits"][s]["models"][k]["bins"]
            x,y,n = ([d[field] for d in bins] for field in ("confidence","accuracy","count"))
            ax.plot(x,y,color=color,lw=1)
            ax.scatter(x,y,s=9+64*np.asarray(n)/max(n),label=letter,color=color,alpha=.82)
        ax.set(title=title,xlabel="Probabilité moyenne",xlim=(.29,1.01),ylim=(.27,1.01))
        ax.grid()
    axs[0].set_ylabel("Exactitude observée")
    axs[1].legend(frameon=False,loc="lower right",fontsize=8)
    save(fig,"calibration")

    fig,axs=plt.subplots(2,2,figsize=(8.1,4.6),layout="constrained",sharex=True,sharey=True)
    for i,(s,split) in enumerate(zip(SPLITS,SHORT,strict=True)):
        for j,k in enumerate(MODELS):
            ax=axs[i,j]
            rows=arrays[s,k]
            p=rows[:,1:]
            correct=p.argmax(1)==rows[:,0].astype(int)
            values=p.max(1)
            bins=np.linspace(1/3,1,12)
            for mask,color,label in [(correct,"#326745","Correct"),(~correct,"#a74a27","Erreur")]:
                hist,_=np.histogram(values[mask],bins)
                ax.stairs(hist/mask.sum(),bins,color=color,label=label,lw=1.65)
            ax.set(title=f"{split} | {'AB'[j]}")
            ax.grid(axis="y")
    axs[0,1].legend(frameon=False,fontsize=8)
    fig.supxlabel("Probabilité maximale après calibration")
    fig.supylabel("Part des paires dans chaque groupe")
    save(fig,"confiance")


def plot_risk(results):
    fig,axs=plt.subplots(1,2,figsize=(8.3,2.85),layout="constrained",sharex=True,sharey=True)
    for ax,s,title in zip(axs,SPLITS,SHORT,strict=True):
        for k,color,letter in zip(MODELS,PALETTE,"AB",strict=True):
            m=results["splits"][s]["models"][k]
            ax.plot([p["coverage"] for p in m["curve"]["points"]],
                    [p["risk"] for p in m["curve"]["points"]],label=letter,color=color)
            pt=m["rejection"]
            ax.scatter(pt["coverage"],pt["risk"],color=color,edgecolor="white",s=42,zorder=3)
        ax.axvline(.8,color="#747d73",lw=.7,linestyle=":")
        ax.set(title=title,xlabel="Couverture",xlim=(0,1.01),ylim=(0,.55))
        ax.grid()
    axs[0].set_ylabel("Taux d’erreur conditionnel")
    axs[-1].legend(frameon=False,loc="lower right")
    save(fig,"rejet")


def plot_ranking(arrays):
    fig,axs=plt.subplots(2,2,figsize=(8.1,4.75),layout="constrained")
    for i,(s,split) in enumerate(zip(SPLITS,SHORT,strict=True)):
        roc,pr=axs[i]
        roc.plot((0,1),(0,1),color="#788174",ls="--",lw=.7)
        pr.axhline(1/3,color="#788174",ls="--",lw=.7)
        for k,color,label in zip(MODELS,PALETTE,"AB",strict=True):
            rows=arrays[s,k]
            truth=np.eye(3)[rows[:,0].astype(int)].ravel()
            p=rows[:,1:].ravel()
            fpr,tpr,_=roc_curve(truth,p)
            precision,recall,_=precision_recall_curve(truth,p)
            roc.plot(fpr,tpr,color=color,label=label)
            pr.plot(recall,precision,color=color,label=label)
        roc.set(title=f"{split} | ROC micro",xlabel="Taux de faux positifs",ylabel="Taux de vrais positifs")
        pr.set(title=f"{split} | Précision-rappel micro",xlabel="Rappel",ylabel="Précision")
        for ax in (roc,pr):
            ax.grid()
            ax.set(xlim=(0,1),ylim=(0,1.02))
    axs[0,0].legend(frameon=False,fontsize=8)
    save(fig,"classement")


def plot_controls(results):
    rows=results["controls"]
    fig,ax=plt.subplots(figsize=(8.1,2.8),layout="constrained")
    good=np.empty((len(rows),4),dtype=int)
    for i,row in enumerate(rows):
        for j,key in enumerate(MODELS):
            good[i,2*j:2*j+2]=np.asarray(row["models"][key]).argmax(1)==row["gold"]
    from matplotlib.colors import ListedColormap
    ax.imshow(good,aspect="auto",cmap=ListedColormap(["#efd3c8","#c5e0cc"]),vmin=0,vmax=1)
    ax.set(xticks=range(4),xticklabels=("A | Original","A | Variante","B | Original","B | Variante"),
           yticks=range(len(rows)),yticklabels=[r["id"] for r in rows])
    ax.tick_params(axis="both",length=0)
    for i,row in enumerate(good):
        for j,x in enumerate(row):
            ax.text(j,i,"Correct" if x else "Erreur",ha="center",va="center",fontsize=8.5,color="#262e27")
    ax.axvline(1.5,color="white",linewidth=2)
    ax.axhline(3.5,color="white",linewidth=2)
    save(fig,"variantes")


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    results=read("evaluation/results.json")
    audit=read("audit/engineering.json")
    arrays=probability_array(results)
    diagnostics=diagnose(results,arrays)
    (ROOT/"evaluation/report_diagnostics.json").write_text(json.dumps(diagnostics,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    # Freshness sidecar: generate_nli_tex.py (via 08_compile_report.py)
    # refuses to build tables if results/predictions changed without a
    # diagnostics rerun, instead of silently mixing stale diagnostics.
    freshness = {
        name: hashlib.sha256((ROOT / "evaluation" / name).read_bytes()).hexdigest()
        for name in ("results.json", "predictions.csv.gz")
    }
    (ROOT / "evaluation/diagnostics_freshness.json").write_text(
        json.dumps(freshness, indent=2) + "\n", encoding="utf-8")
    plot_corpus(audit)
    plot_preprocess(audit)
    plot_training(results)
    plot_genres(results, diagnostics)
    plot_confusion(results)
    plot_reliability(results,arrays)
    plot_risk(results)
    plot_ranking(arrays)
    plot_controls(results)
    print("Detailed metrics and 10 vector figures generated.")


if __name__ == "__main__":
    main()
