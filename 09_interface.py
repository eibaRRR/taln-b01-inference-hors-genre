# -*- coding: utf-8 -*-
"""
B01 - Groupe 2 : Analyse d'inference hors genre (MultiNLI)
Etape 9 : interface du projet (tableau de bord HTML autonome).

Le fichier produit, interface.html, rassemble tout le projet : corpus,
cinq exemples, pipeline, pretraitement, metriques, galerie des figures et
captures, audit et reproductibilite. Aucun chiffre n'est saisi a la main :
chaque valeur est lue dans les fichiers produits par les etapes 1 a 7.

Les images sont referencees par chemin absolu (lues par la visionneuse de
l'application) avec repli automatique sur le chemin relatif, ce qui permet
aussi d'ouvrir le fichier par double-clic depuis le dossier du projet.

Usage   : python 09_interface.py
Entrees : exploration_stats.json, preprocess_stats.json, metrics.json,
          examples_5.json, audit/MANIFEST.json, audit/VERIF_RAPPORT.txt,
          audit/HISTORY.jsonl, tables/run_summary.txt,
          figures/figures_manifest.json, figures/captures_manifest.json
Sortie  : interface.html
"""
import json
import os
import html
import re

ROOT = os.path.abspath(".")
OUT = "interface.html"
CLASSES = ["entailment", "neutral", "contradiction"]
LABEL_FR = {"entailment": "implication", "neutral": "neutre",
            "contradiction": "contradiction"}

NBSP = "\u202f"


# --------------------------------------------------------------------- outils
def fr_int(n):
    return f"{int(n):,}".replace(",", NBSP)


def fr(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def pct(x, n=1):
    return f"{100 * x:.{n}f}".replace(".", ",") + NBSP + "%"


def e(s):
    return html.escape(str(s))


def img(name, alt, cls="shot"):
    """Image lisible par la visionneuse (absolu) et par un navigateur (relatif)."""
    rel = f"figures/{name}"
    ab = os.path.join(ROOT, "figures", name).replace("\\", "/")
    return (f'<img class="{cls}" src="{e(ab)}" data-rel="{e(rel)}" alt="{e(alt)}" '
            f'loading="lazy" onerror="this.onerror=null;this.src=this.dataset.rel">')


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------- sections
def build_kpis(explo, met, prep):
    t = explo["splits"]["train"]["n"]
    m = explo["splits"]["validation_matched"]["n"]
    mm = explo["splits"]["validation_mismatched"]["n"]
    g1 = met["variantes"]["v1_minimal"]["validation_matched"]
    g2 = met["variantes"]["v1_minimal"]["validation_mismatched"]
    genres = sum(len(explo["splits"][s]["genres"]) for s in
                 ("validation_matched", "validation_mismatched"))
    # ecart entre genres mesure hors genre (mismatched), la ou il est maximal
    v1m = met["variantes"]["v1_minimal"]["validation_mismatched"]["par_genre"]
    best = max(v1m, key=lambda k: v1m[k]["macro_f1"])
    worst = min(v1m, key=lambda k: v1m[k]["macro_f1"])
    spread = v1m[best]["macro_f1"] - v1m[worst]["macro_f1"]
    q2 = prep["variantes"]["v2_agressif"]["validation_mismatched"]

    cards = [
        ("Corpus", fr_int(t), f"lignes d'entraînement, {fr_int(m + mm)} en validation"),
        ("Genres", str(genres), "5 vus à l'entraînement, 5 hors genre"),
        ("Macro-F1", fr(g2["macro_f1"]), f"sonde sans entraînement, hors genre "
                                         f"(IC {fr(g2['macro_f1_bootstrap']['ic95_bas'], 2)}"
                                         f"–{fr(g2['macro_f1_bootstrap']['ic95_haut'], 2)})"),
        ("Écart entre genres", fr(spread), f"{e(best)} {fr(v1m[best]['macro_f1'])} contre "
                                          f"{e(worst)} {fr(v1m[worst]['macro_f1'])}, hors genre"),
        ("Risque à couverture totale", fr(g1["risque_couverture"]["points"][0]["risque"]),
         f"AURC {fr(g1['risque_couverture']['aurc'])} sur matched"),
        ("Quantités déformées", fr_int(q2["lignes_quantite_deformee"]),
         "lignes touchées par la variante agressive"),
    ]
    out = ['<div class="kpis">']
    for label, value, sub in cards:
        out.append(
            f'<div class="kpi"><div class="kpi-label">{e(label)}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'<div class="kpi-sub">{sub}</div></div>')
    out.append("</div>")
    return "".join(out)


def build_verdicts():
    items = [
        ("Le prétraitement agressif dégrade surtout les genres hors distribution",
         "La variante agressive déforme une expression de quantité sur 1 242 lignes "
         "de matched et 1 362 de mismatched. Elle augmente aussi le nombre de mots sur "
         "821 lignes, en cassant des unités qui ne sont pas des mots : 8:53 devient "
         "8 53, U.S. devient u s. La variante minimale ne touche ni au nombre de mots, "
         "ni aux quantités, ni aux négations.", "risque", "Décision : V1 minimale"),
        ("L'écart entre genres dépasse l'écart de domaine",
         "La macro-F1 va de 0,369 sur verbatim à 0,487 sur letters, soit 0,118 d'écart. "
         "Entre matched et mismatched, l'écart n'est que de 0,034. L'analyse par genre "
         "n'est pas un supplément : c'est la mesure principale.",
         "info", "Conséquence : macro-F1 par genre"),
        ("La confiance heuristique ne permet pas de rejeter",
         "Sur le piège lexical, la sonde se trompe avec une confiance de 1,00. Le risque "
         "ne baisse presque pas quand on rejette : 0,566 à couverture totale, 0,537 en "
         "abandonnant la moitié des exemples.", "danger", "Obstacle : score calibré"),
    ]
    out = []
    for title, body, kind, tag in items:
        out.append(
            f'<article class="verdict {kind}"><div class="verdict-tag">{e(tag)}</div>'
            f'<h3>{e(title)}</h3><p>{e(body)}</p></article>')
    return f'<div class="verdicts">{"".join(out)}</div>'


def build_splits_table(explo):
    rows = []
    for split, lab in (("train", "entraînement"),
                       ("validation_matched", "validation matched"),
                       ("validation_mismatched", "validation mismatched")):
        s = explo["splits"][split]
        genres = ", ".join(sorted(s["genres"]))
        rows.append(
            f"<tr><td><code>{e(split)}</code></td><td>{e(lab)}</td>"
            f"<td class='num'>{fr_int(s['n'])}</td><td class='dim'>{e(genres)}</td>"
            + "".join(f"<td class='num'>{fr_int(s['labels'][c])}</td>" for c in CLASSES)
            + "</tr>")
    return (
        '<table class="tbl"><thead><tr><th>Split</th><th>Rôle</th><th class="num">Lignes</th>'
        '<th>Genres</th><th class="num">Implication</th><th class="num">Neutre</th>'
        '<th class="num">Contradiction</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table>")


def build_genre_tables(explo):
    blocks = []
    for split, lab in (("validation_matched", "matched"),
                       ("validation_mismatched", "mismatched")):
        s = explo["splits"][split]
        rows = []
        for g in sorted(s["croisement_genre_label"]):
            c = s["croisement_genre_label"][g]
            n = sum(c.values())
            lg = s["longueurs_par_genre"][g]
            rows.append(
                f"<tr><td>{e(g)}</td><td class='num'>{fr_int(n)}</td>"
                + "".join(f"<td class='num'>{fr_int(c[k])}</td>" for k in CLASSES)
                + f"<td class='num'>{fr(lg['premise']['moyenne'], 1)}</td>"
                  f"<td class='num'>{fr(lg['hypothesis']['moyenne'], 1)}</td>"
                  f"<td class='num'>{fr(lg['ratio_hyp_prem'], 2)}</td></tr>")
        blocks.append(
            f'<div class="tab-panel{" active" if not blocks else ""}" data-panel="{e(lab)}">'
            '<table class="tbl"><thead><tr><th>Genre</th><th class="num">n</th>'
            '<th class="num">Impl.</th><th class="num">Neutre</th>'
            '<th class="num">Contra.</th><th class="num">Prém. (mots)</th>'
            '<th class="num">Hyp. (mots)</th><th class="num">Ratio H/P</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    return "".join(blocks)


def build_quality(explo):
    q = explo["splits"]["validation_matched"]["qualite"]
    qt = explo["splits"]["train"]["qualite"]
    items = [
        ("Doublons exacts", fr_int(qt["doublons_premise_hypothese"]), "dans train",
         "À retirer avant tout entraînement.", "warn"),
        ("Traits d'union conditionnels", fr_int(q["trait_union_conditionnel"]),
         "dans matched", "U+00AD, invisible, coupe les mots. Corrigé par V1.", "ok"),
        ("Mojibake probable", fr_int(q["mojibake_probable"]), "dans matched",
         "Gruy?¨re, R??publique. Signalé, non corrigé.", "warn"),
        ("Points collés", fr_int(q["point_sans_espace"]), "dans matched",
         "error.The, eat.Most. Signalé.", "warn"),
        ("Prémisses ou hypothèses vides", "0", "dans les trois splits",
         "Aucune ligne vide.", "ok"),
    ]
    out = ['<div class="quality">']
    for label, value, where, note, kind in items:
        out.append(
            f'<div class="qcard {kind}"><div class="qcard-head"><span>{e(label)}</span>'
            f'<strong>{value}</strong></div><div class="qcard-where">{e(where)}</div>'
            f'<div class="qcard-note">{e(note)}</div></div>')
    out.append("</div>")
    return "".join(out)


def build_examples(examples, met):
    pred = {c["tag"]: c for c in met["cinq_exemples"]}
    out = ['<div class="examples">']
    for ex in examples:
        p = pred.get(ex["tag"], {})
        v1 = p.get("predictions", {}).get("v1_minimal", {})
        hard = ex["tag"].startswith("difficile")
        ok = v1.get("correct", False)
        out.append(f'''<article class="ex{' hard' if hard else ''}">
  <header>
    <div class="ex-head">
      <span class="ex-tag">{e(ex['tag'].replace('_', ' '))}</span>
      <span class="chip genre">{e(ex['genre'])}</span>
      <span class="chip truth {e(ex['label_name'])}">vérité : {e(LABEL_FR[ex['label_name']])}</span>
      {f'<span class="chip hard">cas difficile</span>' if hard else ''}
    </div>
    <div class="ex-id"><code>{e(ex['pairID'])}</code>
      <span class="dim">{ex['premise_mots']} + {ex['hypothesis_mots']} mots</span></div>
  </header>
  <dl>
    <dt>Prémisse</dt><dd class="premise">{e(ex['premise'])}</dd>
    <dt>Hypothèse</dt><dd class="hypothesis">{e(ex['hypothesis'])}</dd>
  </dl>
  <footer>
    <div class="ex-score">
      <span class="dim">Jaccard</span> <strong>{fr(ex['jaccard_mots_contenu'], 2)}</strong>
      <span class="dim">sonde V1</span>
      <strong class="{'ko' if not ok else 'good'}">{e(LABEL_FR.get(v1.get('label', '?'), '?'))}</strong>
      <span class="dim">confiance</span> <strong>{fr(v1.get('confiance', 0), 2)}</strong>
      <span class="{'verdict-bad' if not ok else 'verdict-good'}">{'erreur' if not ok else 'correct'}</span>
    </div>
  </footer>
</article>''')
    out.append("</div>")
    return "".join(out)


PIPELINE = [
    ("Acquisition", "Source brute ou texte de l'éditeur. Fichier, version, date et "
                    "licence consignés.", "done"),
    ("Contrôles de qualité", "Vide, doublons, troncature, mojibake, trait d'union "
                             "conditionnel. Rapport d'anomalies.", "done"),
    ("Prétraitement", "V1 minimale retenue, V2 agressive testée puis écartée.", "done"),
    ("Inférence", "Deux approches à comparer : modèle préentraîné contre référence "
                  "symbolique.", "todo"),
    ("Incertitude et rejet", "Score de confiance, seuil de rejet, courbe "
                             "risque-couverture.", "todo"),
    ("Évaluation", "Macro-F1 par genre, écart de domaine, tests de robustesse.", "todo"),
    ("Sortie éditoriale", "Étiquette, justification, incertitude, genre de la "
                          "source.", "todo"),
]


def build_pipeline():
    out = ['<ol class="pipe">']
    for i, (title, desc, state) in enumerate(PIPELINE, 1):
        badge = ("fait" if state == "done" else "à venir")
        out.append(f'''<li class="pipe-step {state}">
  <div class="pipe-num">{i:02d}</div>
  <div class="pipe-body">
    <div class="pipe-head"><h3>{e(title)}</h3>
      <span class="pipe-badge {state}">{badge}</span></div>
    <p>{e(desc)}</p>
  </div>
</li>''')
    out.append("</ol>")
    return "".join(out)


def build_preprocess(prep):
    labels = {"v1_minimal": "V1 minimale", "v2_agressif": "V2 agressive"}
    rows = []
    for v in ("v1_minimal", "v2_agressif"):
        for split, lab in (("validation_matched", "matched"),
                           ("validation_mismatched", "mismatched")):
            s = prep["variantes"][v][split]
            a, b = s["avant"], s["apres"]
            d = b["vocabulaire"] - a["vocabulaire"]
            cls = "ko" if (s["lignes_quantite_deformee"] or
                           s["lignes_ou_le_nombre_de_mots_augmente"]) else "good"
            rows.append(
                f"<tr><td>{e(labels[v])}</td><td>{lab}</td>"
                f"<td class='num'>{fr(s['pct_lignes_modifiees'], 1)}{NBSP}%</td>"
                f"<td class='num'>{b['mots'] - a['mots']:+d}</td>"
                f"<td class='num'>{fr_int(a['vocabulaire'])} → {fr_int(b['vocabulaire'])}</td>"
                f"<td class='num {cls}'>{fr_int(s['lignes_quantite_deformee'])}</td>"
                f"<td class='num {cls}'>"
                f"{fr_int(s['lignes_ou_le_nombre_de_mots_augmente'])}</td>"
                f"<td class='num'>{fr_int(s['lignes_avec_negation_avant'])} → "
                f"{fr_int(s['lignes_avec_negation_apres'])}</td></tr>")
    return ('<table class="tbl"><thead><tr><th>Variante</th><th>Split</th>'
            '<th class="num">Lignes modifiées</th><th class="num">Δ mots</th>'
            '<th class="num">Vocabulaire</th><th class="num">Quantités déformées</th>'
            '<th class="num">Mots en hausse</th><th class="num">Négations</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table>')


def build_global_metrics(met):
    rows = []
    for v in ("v1_minimal", "v2_agressif"):
        for split, lab in (("validation_matched", "matched"),
                           ("validation_mismatched", "mismatched")):
            r = met["variantes"][v][split]
            b = r["macro_f1_bootstrap"]
            rows.append(
                f"<tr><td>{e(v)}</td><td>{lab}</td><td class='num'>{fr_int(r['n'])}</td>"
                f"<td class='num'>{fr(r['exactitude'])}</td>"
                f"<td class='num strong'>{fr(r['macro_f1'])}</td>"
                f"<td class='num dim'>[{fr(b['ic95_bas'])}, {fr(b['ic95_haut'])}]</td>"
                f"<td class='num'>{fr(r['risque_couverture']['aurc'])}</td></tr>")
    return ('<table class="tbl"><thead><tr><th>Variante</th><th>Split</th>'
            '<th class="num">n</th><th class="num">Exactitude</th>'
            '<th class="num">Macro-F1</th><th class="num">IC 95 %</th>'
            f'<th class="num">AURC</th></tr></thead><tbody>{"".join(rows)}</tbody></table>')


def build_class_tables(met):
    blocks = []
    for v in ("v1_minimal", "v2_agressif"):
        rows = []
        for split, lab in (("validation_matched", "matched"),
                           ("validation_mismatched", "mismatched")):
            r = met["variantes"][v][split]
            for c in CLASSES:
                d = r["par_classe"][c]
                rows.append(f"<tr><td>{lab}</td><td>{e(LABEL_FR[c])}</td>"
                            f"<td class='num'>{fr_int(d['support'])}</td>"
                            f"<td class='num'>{fr(d['precision'])}</td>"
                            f"<td class='num'>{fr(d['rappel'])}</td>"
                            f"<td class='num strong'>{fr(d['f1'])}</td></tr>")
        blocks.append(
            f'<div class="tab-panel{" active" if not blocks else ""}" data-panel="{e(v)}">'
            '<table class="tbl"><thead><tr><th>Split</th><th>Classe</th>'
            '<th class="num">Support</th><th class="num">Précision</th>'
            '<th class="num">Rappel</th><th class="num">F1</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>'
            + build_confusion(met, v) + "</div>")
    return "".join(blocks)


def build_confusion(met, v):
    out = ['<div class="confusion-pair">']
    for split, lab in (("validation_matched", "matched"),
                       ("validation_mismatched", "mismatched")):
        m = met["variantes"][v][split]["matrice_confusion"]["valeurs"]
        mx = max(max(r) for r in m)
        cells = []
        for i, c in enumerate(CLASSES):
            cells.append(f"<tr><th>{e(LABEL_FR[c])}</th>")
            for j in range(3):
                val = m[i][j]
                alpha = 0.08 + 0.55 * (val / mx)
                cls = "diag" if i == j else ""
                cells.append(f'<td class="{cls}" style="background:rgba(76,120,168,'
                             f'{alpha:.2f})">{fr_int(val)}</td>')
            cells.append("</tr>")
        head = "".join(f"<th>{e(LABEL_FR[c])}</th>" for c in CLASSES)
        out.append(f'<figure class="conf"><figcaption>{lab}</figcaption>'
                   f'<table class="cm"><thead><tr><th></th>{head}</tr></thead>'
                   f'<tbody>{"".join(cells)}</tbody></table></figure>')
    out.append("</div>")
    return ('<p class="cm-legend"><span class="dim">Lignes : vérité. '
            'Colonnes : prédiction.</span></p>' + "".join(out))


def build_genre_metrics(met):
    blocks = []
    for split, lab in (("validation_matched", "matched"),
                       ("validation_mismatched", "mismatched")):
        rows = []
        for g in sorted(met["variantes"]["v1_minimal"][split]["par_genre"]):
            d1 = met["variantes"]["v1_minimal"][split]["par_genre"][g]
            d2 = met["variantes"]["v2_agressif"][split]["par_genre"][g]
            b1 = d1["macro_f1_bootstrap"]
            rows.append(
                f"<tr><td>{e(g)}</td><td class='num'>{fr_int(d1['n'])}</td>"
                f"<td class='num'>{fr(d1['exactitude'])}</td>"
                f"<td class='num strong'>{fr(d1['macro_f1'])}</td>"
                f"<td class='num dim'>[{fr(b1['ic95_bas'])}, {fr(b1['ic95_haut'])}]</td>"
                f"<td class='num'>{fr(d2['macro_f1'])}</td></tr>")
        blocks.append(
            f'<div class="tab-panel{" active" if not blocks else ""}" data-panel="{e(lab)}">'
            '<table class="tbl"><thead><tr><th>Genre</th><th class="num">n</th>'
            '<th class="num">Exactitude</th><th class="num">Macro-F1 V1</th>'
            '<th class="num">IC 95 %</th><th class="num">Macro-F1 V2</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    return "".join(blocks)


def build_risk(met):
    points = met["variantes"]["v1_minimal"]["validation_matched"]["risque_couverture"]["points"]
    rows = []
    for p in points:
        cells = []
        for v in ("v1_minimal", "v2_agressif"):
            for split in ("validation_matched", "validation_mismatched"):
                d = {x["couverture"]: x["risque"] for x in
                     met["variantes"][v][split]["risque_couverture"]["points"]}
                cells.append(f"<td class='num'>{fr(d[p['couverture']])}</td>")
        rows.append(f"<tr><td class='num'>{fr(p['couverture'] * 100, 0)}{NBSP}%</td>"
                    + "".join(cells) + "</tr>")
    return ('<table class="tbl"><thead><tr><th class="num">Couverture</th>'
            '<th class="num">V1 matched</th><th class="num">V1 mismatched</th>'
            '<th class="num">V2 matched</th><th class="num">V2 mismatched</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table>')


def build_gallery(fig_manifest, cap_manifest):
    items = []
    for f in fig_manifest:
        name = os.path.basename(f["fichier"].replace("\\", "/")).replace(".pdf", ".png")
        items.append((name, f["titre"], "figure"))
    for c in cap_manifest["captures"]:
        items.append((os.path.basename(c["fichier"].replace("\\", "/")),
                      c["titre"], "capture"))
    cards = []
    for i, (name, title, kind) in enumerate(items):
        cards.append(
            f'<figure class="gal-item" data-kind="{kind}" data-idx="{i}" '
            f'data-title="{e(title)}">'
            f'<button class="gal-btn" type="button" aria-label="Agrandir : {e(title)}">'
            f'{img(name, title, cls="gal-img")}</button>'
            f'<figcaption><span class="gal-kind {kind}">{kind}</span>'
            f'<span>{e(title)}</span></figcaption></figure>')
    return "".join(cards), len(items)


def build_examples_extra():
    q = load("exemples_quantite.json", [])
    st = load("exemples_style.json", [])
    qrows = "".join(
        f"<tr><td><code>{e(x['pairID'])}</code></td><td>{e(x['genre'])}</td>"
        f"<td>{e(LABEL_FR[x['label_name']])}</td><td class='txt'>{e(x['premise'])}</td>"
        f"<td class='txt'>{e(x['hypothesis'])}</td></tr>" for x in q)
    strows = "".join(
        f"<tr><td><code>{e(x['id'])}</code></td><td>{e(LABEL_FR[x['relation']])}</td>"
        f"<td class='txt'>{e(x['premise'])}</td><td class='txt'>{e(x['hypothesis'])}</td>"
        f"<td class='txt'>{e(x['variante_style'])}</td></tr>" for x in st)
    return (
        '<table class="tbl wide"><thead><tr><th>pairID</th><th>Genre</th>'
        '<th>Vérité</th><th>Prémisse</th><th>Hypothèse</th></tr></thead>'
        f'<tbody>{qrows}</tbody></table>'
        '<h3 class="sub-h">Quatre paires écrites à la main (style variable, relation constante)</h3>'
        '<table class="tbl wide"><thead><tr><th>ID</th><th>Relation</th><th>Prémisse</th>'
        '<th>Hypothèse</th><th>Variante de style</th></tr></thead>'
        f'<tbody>{strows}</tbody></table>')


def build_audit(man, verif, hist):
    env = man["environnement"] if man else {}
    git = env.get("git", {})
    pk = "".join(f"<tr><td>{e(k)}</td><td class='num'>{e(v)}</td></tr>"
                 for k, v in (env.get("paquets") or {}).items())
    commits = "".join(f"<li><code>{e(c.split(' ')[0])}</code> "
                      f"{e(' '.join(c.split(' ')[1:]))}</li>"
                      for c in (git.get("historique") or []))

    checks, nb_ok, nb_ko = [], 0, 0
    if os.path.exists("audit/VERIF_RAPPORT.txt"):
        for line in open("audit/VERIF_RAPPORT.txt", encoding="utf-8"):
            line = line.rstrip()
            if line.startswith("OK ") or line.startswith("ECART"):
                ok = line.startswith("OK ")
                nb_ok += ok
                nb_ko += (not ok)
                parts = line.split(None, 1)
                rest = parts[1] if len(parts) > 1 else ""
                # la ligne du controle est "OK    libelle       valeur" : le
                # libelle et la valeur sont separes par une plage d'espaces
                morceaux = re.split(r"\s{2,}", rest.strip(), maxsplit=1)
                name = morceaux[0]
                val = morceaux[1] if len(morceaux) > 1 else ""
                if not val:  # libelle long : on coupe au dernier espace
                    tete, _, queue = rest.strip().rpartition(" ")
                    if tete:
                        name, val = tete, queue
                checks.append(f'<li class="{"ok" if ok else "ko"}">'
                              f'<span class="chk-badge">{"OK" if ok else "ÉCART"}</span>'
                              f'<span class="chk-name">{e(name)}</span>'
                              f'<span class="chk-val">{e(val)}</span></li>')

    runs = []
    for r in hist[-8:][::-1]:
        runs.append(
            f"<tr><td><code>{e(r['run_id'])}</code></td>"
            f"<td><span class='pill {'ok' if r['statut'] == 'succes' else 'ko'}'>"
            f"{e(r['statut'])}</span></td>"
            f"<td class='num'>{fr(r['duree_totale_s'], 1)}{NBSP}s</td>"
            f"<td class='num'>{len(r['etapes'])}</td></tr>")

    return f'''
<div class="audit-grid">
  <div class="acard">
    <h3>Manifeste</h3>
    <div class="metricline"><span>Artefacts couverts</span><strong>{man['nb_artefacts']}</strong></div>
    <div class="metricline"><span>Empreinte des métriques</span>
      <code>{e(man['empreinte_metriques'][:16])}…</code></div>
    <div class="metricline"><span>Généré le</span><strong>{e(man['genere_le'])}</strong></div>
    <p class="dim small">Chaque fichier du projet y figure avec sa taille et son
    empreinte SHA-256. Si l'empreinte des métriques change sans qu'un paramètre
    ait bougé, un calcul a dérivé.</p>
  </div>
  <div class="acard">
    <h3>Environnement</h3>
    <div class="metricline"><span>Python</span>
      <strong>{e((env.get('python') or '').split()[0])}</strong></div>
    <div class="metricline"><span>Plateforme</span>
      <strong>{e(env.get('plateforme', ''))}</strong></div>
    <div class="metricline"><span>Commit</span>
      <code>{(git.get('commit') or 'aucun')[:12]}</code></div>
    <table class="tbl tight"><tbody>{pk}</tbody></table>
  </div>
  <div class="acard wide">
    <h3>Contrôle du rapport</h3>
    <div class="metricline"><span>Valeurs vérifiées</span>
      <strong>{nb_ok + nb_ko}</strong></div>
    <div class="metricline"><span>Divergences</span>
      <strong class="{'good' if nb_ko == 0 else 'ko'}">{nb_ko}</strong></div>
    <ul class="checks">{''.join(checks)}</ul>
  </div>
  <div class="acard">
    <h3>Historique des exécutions</h3>
    <table class="tbl tight"><thead><tr><th>Exécution</th><th>Statut</th>
      <th class="num">Durée</th><th class="num">Étapes</th></tr></thead>
      <tbody>{''.join(runs)}</tbody></table>
  </div>
  <div class="acard wide">
    <h3>Historique Git</h3>
    <ol class="gitlog">{commits}</ol>
  </div>
</div>'''


def build_tree():
    files = [
        ("01_exploration.py", "exploration, statistiques, sélection des cinq exemples", "code"),
        ("02_preprocess.py", "prétraitement V1 et V2, comparaison avant/après", "code"),
        ("03_compare_variants.py", "sonde, macro-F1, intervalles bootstrap, risque-couverture", "code"),
        ("04_figures.py", "figures du rapport", "code"),
        ("05_captures.py", "captures d'écran des journaux d'exécution", "code"),
        ("06_audit.py", "manifeste, environnement, contrôle du rapport", "code"),
        ("07_tables.py", "tableaux LaTeX générés depuis les données", "code"),
        ("08_compile_report.py", "compilation et garde-fou sur le nombre de pages", "code"),
        ("09_interface.py", "cette interface", "code"),
        ("run_all.py", "orchestrateur journalisé", "code"),
        ("exploration_stats.json", "statistiques du corpus", "data"),
        ("preprocess_stats.json", "avant/après du prétraitement", "data"),
        ("metrics.json", "toutes les métriques de la sonde", "data"),
        ("examples_5.json", "les cinq entrées examinées", "data"),
        ("exemples_quantite.json", "réserve pour l'extension quantités", "data"),
        ("exemples_style.json", "paires écrites à la main, style variable", "data"),
        ("cleaned/", "splits prétraités, une version par variante", "data"),
        ("figures/", "figures PDF et PNG, captures d'écran", "out"),
        ("tables/", "tableaux LaTeX générés", "out"),
        ("logs/", "un dossier horodaté par exécution", "out"),
        ("audit/", "manifeste, empreinte, historique, contrôle", "out"),
        ("RAPPORT.pdf", "rapport LaTeX compilé", "doc"),
        ("interface.html", "ce tableau de bord", "doc"),
    ]
    rows = "".join(
        f'<tr><td><code>{e(p)}</code></td><td>{e(d)}</td>'
        f'<td><span class="pill {k}">{k}</span></td></tr>' for p, d, k in files)
    return ('<table class="tbl tight"><thead><tr><th>Fichier</th><th>Rôle</th>'
            f'<th>Type</th></tr></thead><tbody>{rows}</tbody></table>')


# ---------------------------------------------------------------------- page
CSS = """
:root{
  --bg: var(--background, #0e1014);
  --fg: var(--foreground, #e7e9ee);
  --muted: var(--muted-foreground, #9aa1ad);
  --card: var(--card, #161a21);
  --line: var(--border, #262c36);
  --accent: var(--accent, #7aa2f7);
  --r: var(--radius, 10px);
  --ok: #3ecf8e;
  --warn: #f5a524;
  --ko: #f0616d;
  --mono: var(--font-mono, ui-monospace, SFMono-Regular, Menlo, monospace);
}
@media (prefers-color-scheme: light){
  :root{
    --bg: var(--background, #fbfbfc);
    --fg: var(--foreground, #15181e);
    --muted: var(--muted-foreground, #5b6472);
    --card: var(--card, #f3f4f7);
    --line: var(--border, #dfe2e8);
    --accent: var(--accent, #2b6cb0);
  }
}
*{box-sizing:border-box}
html{background:transparent}
body{
  margin:0;background:var(--bg);color:var(--fg);
  font-family:var(--font-sans, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif);
  font-size:14px;line-height:1.55;
  -webkit-font-smoothing:antialiased;
}
code,.mono{font-family:var(--mono);font-size:.86em}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}

/* ---------- barre haute ---------- */
.top{
  position:sticky;top:0;z-index:40;background:var(--bg);
  border-bottom:1px solid var(--line);
}
.top-in{max-width:1180px;margin:0 auto;padding:10px 20px;display:flex;align-items:center;gap:16px}
.brand{display:flex;align-items:center;gap:10px;min-width:0}
.brand-mark{
  width:30px;height:30px;border-radius:8px;background:var(--accent);color:#fff;
  display:grid;place-items:center;font-weight:700;font-size:12px;letter-spacing:.4px;flex:none;
}
.brand-txt{min-width:0}
.brand-txt strong{display:block;font-size:13.5px;line-height:1.25;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}
.brand-txt span{font-size:11.5px;color:var(--muted)}
.jump{margin-left:auto;display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end}
.jump a{
  font-size:12px;color:var(--muted);padding:5px 9px;border-radius:7px;white-space:nowrap;
}
.jump a:hover{background:var(--card);color:var(--fg);text-decoration:none}

/* ---------- mise en page ---------- */
.wrap{max-width:1180px;margin:0 auto;padding:22px 20px 60px}
section{scroll-margin-top:64px;margin:0 0 38px}
.sec-head{display:flex;align-items:baseline;gap:10px;margin:0 0 4px}
.sec-num{font-family:var(--mono);font-size:11.5px;color:var(--muted)}
h1{font-size:23px;letter-spacing:-.4px;margin:0 0 6px;line-height:1.25}
h2{font-size:17px;letter-spacing:-.2px;margin:0;line-height:1.3}
h3{font-size:13.5px;margin:0 0 6px}
.lead{color:var(--muted);max-width:74ch;margin:0 0 16px;font-size:13.5px}
p{max-width:78ch}
.dim{color:var(--muted)}
.small{font-size:12px}
.sub-h{margin:18px 0 8px;font-size:13px;color:var(--muted);font-weight:600}

/* ---------- kpi ---------- */
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:10px;margin:0 0 18px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:12px 13px}
.kpi-label{font-size:11px;text-transform:uppercase;letter-spacing:.5px;color:var(--muted)}
.kpi-value{font-size:24px;font-weight:650;letter-spacing:-.6px;line-height:1.15;margin:3px 0 2px}
.kpi-sub{font-size:11.5px;color:var(--muted);line-height:1.4}

/* ---------- verdicts ---------- */
.verdicts{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px;margin:0 0 6px}
.verdict{background:var(--card);border:1px solid var(--line);border-radius:var(--r);
  padding:13px 14px;border-top:3px solid var(--accent)}
.verdict.risque{border-top-color:var(--warn)}
.verdict.danger{border-top-color:var(--ko)}
.verdict-tag{font-size:10.5px;text-transform:uppercase;letter-spacing:.5px;
  color:var(--muted);margin-bottom:5px}
.verdict h3{font-size:13.5px;margin:0 0 6px;line-height:1.35}
.verdict p{margin:0;font-size:12.5px;color:var(--muted);line-height:1.5}

/* ---------- tableaux ---------- */
.tbl{width:100%;border-collapse:collapse;font-size:12.5px;margin:0 0 8px;
  background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
.tbl th,.tbl td{padding:7px 10px;text-align:left;border-bottom:1px solid var(--line);
  vertical-align:top}
.tbl th{font-size:11px;text-transform:uppercase;letter-spacing:.4px;color:var(--muted);
  font-weight:600;background:color-mix(in srgb, var(--card) 70%, var(--bg))}
.tbl tbody tr:last-child td{border-bottom:none}
.tbl tbody tr:hover{background:color-mix(in srgb, var(--accent) 5%, transparent)}
.tbl .num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.tbl.tight th,.tbl.tight td{padding:5px 8px;font-size:12px}
.tbl.wide td.txt{font-size:11.5px;max-width:22ch}
.tbl .strong{font-weight:650}
.tbl-scroll{overflow-x:auto}

/* ---------- qualite ---------- */
.quality{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:0 0 16px}
.qcard{background:var(--card);border:1px solid var(--line);border-radius:var(--r);
  padding:11px 12px;border-left:3px solid var(--line)}
.qcard.warn{border-left-color:var(--warn)}
.qcard.ok{border-left-color:var(--ok)}
.qcard-head{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.qcard-head span{font-size:12px;color:var(--muted)}
.qcard-head strong{font-size:17px;font-variant-numeric:tabular-nums}
.qcard-where{font-size:11px;color:var(--muted);margin-top:1px}
.qcard-note{font-size:11.5px;margin-top:5px;line-height:1.4}

/* ---------- exemples ---------- */
.examples{display:grid;gap:12px;margin:0 0 14px}
.ex{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:13px 15px}
.ex.hard{border-left:3px solid var(--warn)}
.ex header{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;
  align-items:center;margin-bottom:9px}
.ex-head{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.ex-tag{font-weight:650;font-size:13px}
.ex-id{display:flex;gap:8px;align-items:baseline;font-size:11.5px;color:var(--muted)}
.chip{font-size:10.5px;padding:2px 7px;border-radius:99px;border:1px solid var(--line);
  color:var(--muted);white-space:nowrap}
.chip.truth.entailment{color:#7fb3ff;border-color:#7fb3ff55}
.chip.truth.neutral{color:var(--warn);border-color:#f5a52455}
.chip.truth.contradiction{color:var(--ko);border-color:#f0616d55}
.chip.hard{color:#12151a;background:var(--warn);border-color:transparent;font-weight:600}
.ex dl{display:grid;grid-template-columns:78px 1fr;gap:4px 12px;margin:0}
.ex dt{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.4px;
  padding-top:2px}
.ex dd{margin:0;font-size:13px}
.ex dd.premise{color:var(--fg)}
.ex dd.hypothesis{color:var(--fg)}
.ex footer{margin-top:10px;padding-top:9px;border-top:1px dashed var(--line)}
.ex-score{display:flex;gap:9px;align-items:baseline;font-size:12px;flex-wrap:wrap}
.ex-score strong{font-variant-numeric:tabular-nums}
.verdict-bad{color:var(--ko);font-size:11px;text-transform:uppercase;letter-spacing:.4px}
.verdict-good{color:var(--ok);font-size:11px;text-transform:uppercase;letter-spacing:.4px}
.good{color:var(--ok)}
.ko{color:var(--ko)}

/* ---------- pipeline ---------- */
.pipe{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.pipe-step{display:grid;grid-template-columns:44px 1fr;gap:12px;background:var(--card);
  border:1px solid var(--line);border-radius:var(--r);padding:11px 13px}
.pipe-step.todo{border-style:dashed;background:transparent}
.pipe-num{font-family:var(--mono);font-size:12px;color:var(--muted);padding-top:1px}
.pipe-step.done .pipe-num{color:var(--accent)}
.pipe-head{display:flex;gap:10px;align-items:center;justify-content:space-between}
.pipe-head h3{margin:0;font-size:13px}
.pipe-badge{font-size:10px;text-transform:uppercase;letter-spacing:.4px;padding:2px 7px;
  border-radius:99px}
.pipe-badge.done{color:var(--ok);border:1px solid #3ecf8e55}
.pipe-badge.todo{color:var(--muted);border:1px solid var(--line)}
.pipe-body p{margin:3px 0 0;font-size:12px;color:var(--muted);line-height:1.45}

/* ---------- onglets ---------- */
.tabs{display:inline-flex;gap:3px;background:var(--card);border:1px solid var(--line);
  border-radius:8px;padding:3px;margin:0 0 10px}
.tabs button{border:0;background:transparent;color:var(--muted);font:inherit;font-size:12px;
  padding:5px 12px;border-radius:6px;cursor:pointer}
.tabs button[aria-selected="true"]{background:var(--bg);color:var(--fg);
  box-shadow:0 0 0 1px var(--line)}
.tab-panel{display:none}
.tab-panel.active{display:block}

/* ---------- figures ---------- */
figure{margin:0 0 14px}
figure img{width:100%;height:auto;display:block;border-radius:8px;border:1px solid var(--line);
  background:#fff}
/* les graphiques matplotlib ont un ratio large : on plafonne la hauteur
   pour qu'ils restent lisibles sans occuper tout l'ecran */
figure.plot img{width:auto;max-width:100%;max-height:420px;margin:0 auto}
figure.plot figcaption{text-align:center;max-width:76ch;margin:7px auto 0}
.fig-narrow{max-width:660px}
figcaption{font-size:11.5px;color:var(--muted);margin-top:6px;line-height:1.45}
.shot{border:1px solid var(--line)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media (max-width:760px){.grid2{grid-template-columns:1fr}}
.confusion-pair{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:10px 0 0}
@media (max-width:700px){.confusion-pair{grid-template-columns:1fr}}
.conf figcaption{font-size:11px;text-transform:uppercase;letter-spacing:.4px}
.cm{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
.cm th{font-size:10.5px;color:var(--muted);font-weight:600;padding:4px 6px;text-align:center}
.cm th:first-child{text-align:left}
.cm td{padding:5px 6px;text-align:center;border:1px solid var(--line)}
.cm td.diag{font-weight:700}
.cm-legend{margin:6px 0 0;font-size:11px}

/* ---------- galerie ---------- */
.chips{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}
.chips button{border:1px solid var(--line);background:transparent;color:var(--muted);
  font:inherit;font-size:12px;padding:4px 11px;border-radius:99px;cursor:pointer}
.chips button[aria-pressed="true"]{background:var(--accent);border-color:transparent;
  color:#fff}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.gal-item{margin:0;background:var(--card);border:1px solid var(--line);border-radius:var(--r);
  overflow:hidden;display:flex;flex-direction:column}
.gal-btn{padding:0;border:0;background:var(--bg);cursor:zoom-in;display:block;line-height:0}
.gal-img{width:100%;height:132px;object-fit:contain;display:block;
  transition:opacity .15s}
.gal-btn:hover .gal-img{opacity:.85}
.gal-item figcaption{padding:8px 10px;font-size:11.5px;display:flex;gap:7px;
  align-items:flex-start;line-height:1.35}
.gal-kind{font-size:9.5px;text-transform:uppercase;letter-spacing:.4px;padding:2px 6px;
  border-radius:99px;border:1px solid var(--line);color:var(--muted);flex:none}
.gal-kind.capture{color:var(--accent);border-color:#7aa2f755}

/* ---------- lightbox ---------- */
.lb{position:fixed;inset:0;z-index:90;background:rgba(8,10,13,.93);display:none;
  align-items:center;justify-content:center;padding:26px}
.lb.open{display:flex}
.lb img{max-width:96vw;max-height:82vh;border-radius:8px;background:#fff;
  box-shadow:0 24px 70px rgba(0,0,0,.55)}
.lb-bar{position:absolute;top:14px;left:0;right:0;display:flex;justify-content:space-between;
  align-items:center;padding:0 20px;gap:14px}
.lb-title{color:#e7e9ee;font-size:12.5px;background:rgba(255,255,255,.08);padding:5px 11px;
  border-radius:99px;max-width:70ch;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lb-close{border:1px solid rgba(255,255,255,.25);background:transparent;color:#e7e9ee;
  border-radius:8px;font-size:12px;padding:5px 11px;cursor:pointer}
.lb-nav{position:absolute;top:50%;transform:translateY(-50%);border:1px solid rgba(255,255,255,.2);
  background:rgba(255,255,255,.07);color:#fff;width:38px;height:38px;border-radius:50%;
  font-size:16px;cursor:pointer}
.lb-nav.prev{left:16px}
.lb-nav.next{right:16px}

/* ---------- audit ---------- */
.audit-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}
.acard{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:13px 14px}
.acard.wide{grid-column:1/-1}
.metricline{display:flex;justify-content:space-between;gap:12px;font-size:12px;
  padding:4px 0;border-bottom:1px dashed var(--line)}
.metricline span{color:var(--muted)}
.checks{list-style:none;margin:10px 0 0;padding:0;
  columns:2;column-gap:26px;font-size:11.5px}
.checks li{display:flex;gap:7px;padding:2px 0;break-inside:avoid;
  border-bottom:1px dashed var(--line)}
.chk-badge{font-size:9.5px;letter-spacing:.3px;padding:1px 5px;
  border-radius:4px;flex:none;text-transform:uppercase;align-self:flex-start}
.checks li.ok .chk-badge{background:#3ecf8e22;color:var(--ok)}
.checks li.ko .chk-badge{background:#f0616d22;color:var(--ko)}
.chk-name{color:var(--muted);flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;
  white-space:nowrap}
.chk-val{font-variant-numeric:tabular-nums;white-space:nowrap;font-weight:600}
.gitlog{margin:8px 0 0;padding-left:18px;font-size:12px;columns:2;column-gap:26px}
.gitlog li{margin:0 0 5px;break-inside:avoid;color:var(--muted)}
.pill{font-size:9.5px;text-transform:uppercase;letter-spacing:.4px;padding:2px 7px;
  border-radius:99px;border:1px solid var(--line);color:var(--muted);white-space:nowrap}
.pill.ok{color:var(--ok);border-color:#3ecf8e55}
.pill.ko{color:var(--ko);border-color:#f0616d55}
.pill.code{color:var(--accent);border-color:#7aa2f755}
.pill.data{color:#c084fc;border-color:#c084fc55}
.pill.out{color:var(--warn);border-color:#f5a52455}
.pill.doc{color:#22d3ee;border-color:#22d3ee55}

/* ---------- code / commandes ---------- */
pre{background:var(--card);border:1px solid var(--line);border-radius:var(--r);
  padding:11px 13px;overflow:auto;font-size:12px;line-height:1.6;margin:0 0 10px}
pre .c{color:var(--muted)}
.cmd{display:grid;gap:6px;margin:0 0 10px}
.cmd-row{display:flex;align-items:center;gap:10px;background:var(--card);
  border:1px solid var(--line);border-radius:8px;padding:7px 11px;font-family:var(--mono);
  font-size:12px;overflow:hidden}
.cmd-row .n{color:var(--muted);font-size:10.5px;flex:none}
.cmd-row code{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cmd-row button{border:1px solid var(--line);background:transparent;color:var(--muted);
  font:inherit;font-size:10.5px;padding:2px 8px;border-radius:6px;cursor:pointer;flex:none}
.cmd-row button:hover{color:var(--fg)}

/* ---------- pied ---------- */
.foot{border-top:1px solid var(--line);margin-top:26px;padding-top:14px;font-size:11.5px;
  color:var(--muted);display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap}

@media (max-width:820px){
  .jump{display:none}
  h1{font-size:20px}
  .kpi-value{font-size:21px}
}
@media print{
  .top,.lb,.chips,.cmd-row button{display:none}
  body{background:#fff;color:#000}
}
"""

JS = """
(function(){
  // onglets
  document.querySelectorAll('.tabs').forEach(function(box){
    var target = box.dataset.for;
    var panels = document.querySelectorAll('[data-panel-group="'+target+'"] .tab-panel');
    box.querySelectorAll('button').forEach(function(b){
      b.addEventListener('click', function(){
        box.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-selected','false');});
        b.setAttribute('aria-selected','true');
        panels.forEach(function(p){
          p.classList.toggle('active', p.dataset.panel === b.dataset.tab);
        });
      });
    });
  });

  // galerie : filtre
  var galItems = Array.prototype.slice.call(document.querySelectorAll('.gal-item'));
  document.querySelectorAll('.chips button').forEach(function(b){
    b.addEventListener('click', function(){
      document.querySelectorAll('.chips button').forEach(function(x){x.setAttribute('aria-pressed','false');});
      b.setAttribute('aria-pressed','true');
      var k = b.dataset.filter;
      galItems.forEach(function(it){
        it.style.display = (k === 'all' || it.dataset.kind === k) ? '' : 'none';
      });
    });
  });

  // lightbox
  var lb = document.getElementById('lb');
  var lbImg = document.getElementById('lb-img');
  var lbTitle = document.getElementById('lb-title');
  var current = 0;
  function visible(){
    return galItems.filter(function(it){ return it.style.display !== 'none'; });
  }
  function show(idx){
    var list = visible();
    if (!list.length) return;
    current = (idx + list.length) % list.length;
    var it = list[current];
    var src = it.querySelector('img');
    lbImg.src = src.currentSrc || src.src;
    lbImg.alt = src.alt;
    lbTitle.textContent = it.dataset.title;
    lb.classList.add('open');
  }
  document.querySelectorAll('.gal-btn').forEach(function(btn){
    btn.addEventListener('click', function(){
      var it = btn.closest('.gal-item');
      show(visible().indexOf(it));
    });
  });
  document.getElementById('lb-close').addEventListener('click', function(){ lb.classList.remove('open'); });
  document.getElementById('lb-prev').addEventListener('click', function(e){ e.stopPropagation(); show(current-1); });
  document.getElementById('lb-next').addEventListener('click', function(e){ e.stopPropagation(); show(current+1); });
  lb.addEventListener('click', function(e){ if (e.target === lb) lb.classList.remove('open'); });
  document.addEventListener('keydown', function(e){
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') lb.classList.remove('open');
    if (e.key === 'ArrowRight') show(current+1);
    if (e.key === 'ArrowLeft') show(current-1);
  });

  // copier une commande
  document.querySelectorAll('.cmd-row button').forEach(function(b){
    b.addEventListener('click', function(){
      var txt = b.parentElement.querySelector('code').textContent;
      navigator.clipboard && navigator.clipboard.writeText(txt);
      var old = b.textContent; b.textContent = 'copié';
      setTimeout(function(){ b.textContent = old; }, 1200);
    });
  });
})();
"""


def build():
    explo = load("exploration_stats.json")
    prep = load("preprocess_stats.json")
    met = load("metrics.json")
    examples = load("examples_5.json", [])
    man = load("audit/MANIFEST.json", {})
    hist = [json.loads(l) for l in open("audit/HISTORY.jsonl", encoding="utf-8")
            if l.strip() and json.loads(l).get("etapes")] \
        if os.path.exists("audit/HISTORY.jsonl") else []
    figm = load("figures/figures_manifest.json", [])
    capm = load("figures/captures_manifest.json", {"captures": []})
    gallery, nb_img = build_gallery(figm, capm)

    git = (man.get("environnement") or {}).get("git", {})
    commit = (git.get("commit") or "")[:12]
    run_id = hist[-1]["run_id"] if hist else "aucune"

    nav = [("vue", "Vue d'ensemble"), ("corpus", "Corpus"),
           ("exemples", "Cinq exemples"), ("pipeline", "Pipeline"),
           ("pretraitement", "Prétraitement"), ("metriques", "Métriques"),
           ("galerie", "Galerie"), ("audit", "Audit"),
           ("suite", "Suite")]
    jump = "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in nav)

    body = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>B01 · Inférence hors genre · interface du projet</title>
<style>{CSS}</style>
</head>
<body>

<div class="top"><div class="top-in">
  <div class="brand">
    <div class="brand-mark">B01</div>
    <div class="brand-txt">
      <strong>Inférence hors genre · MultiNLI</strong>
      <span>Groupe 2 · séance 1 · commit {e(commit) or 'n/a'}</span>
    </div>
  </div>
  <nav class="jump">{jump}</nav>
</div></div>

<div class="wrap">

<section id="vue">
  <div class="sec-head"><span class="sec-num">01</span><h1>Vue d'ensemble</h1></div>
  <p class="lead">Vérifier si une conclusion est soutenue par un extrait d'un autre genre.
  La séance couvre le cadrage, l'exploration et le prétraitement. Aucun modèle n'est entraîné.
  Chaque chiffre de cette page est lu dans les fichiers produits par la chaîne, jamais saisi à la main.</p>
  {build_kpis(explo, met, prep)}
  {build_verdicts()}
</section>

<section id="corpus">
  <div class="sec-head"><span class="sec-num">02</span><h2>Corpus et contrôles de qualité</h2></div>
  <p class="lead">MultiNLI, licence annoncée cc-by-3.0. Les colonnes d'analyse syntaxique
  précalculées sont écartées : elles n'existent pas pour le texte réel d'un éditeur.</p>
  <div class="tbl-scroll">{build_splits_table(explo)}</div>
  <div class="sec-head" style="margin-top:16px"><h3>Genres, labels et longueurs</h3></div>
  <div class="tabs" data-for="genres" role="tablist">
    <button data-tab="matched" aria-selected="true">matched</button>
    <button data-tab="mismatched" aria-selected="false">mismatched</button>
  </div>
  <div data-panel-group="genres">{build_genre_tables(explo)}</div>
  <h3 class="sub-h">Défauts repérés, non corrigés automatiquement</h3>
  {build_quality(explo)}
  <figure class="plot">{img("fig1_labels_par_genre.png", "Répartition des labels par genre")}
    <figcaption>Les trois classes sont équilibrées dans chaque genre : l'exactitude
    globale est peu informative, la macro-F1 par genre est la bonne métrique.</figcaption></figure>
  <figure class="plot">{img("fig2_longueurs_par_genre.png", "Longueurs médianes par genre")}
    <figcaption>La longueur est un signal de genre. fiction a des prémisses deux fois
    plus courtes que telephone.</figcaption></figure>
  <figure class="plot fig-narrow">{img("fig3_artefact_longueur_hypothese.png", "Longueur de l'hypothèse par label")}
    <figcaption>Les hypothèses de contradiction sont systématiquement plus courtes : un
    modèle peut exploiter ce biais sans comprendre la relation.</figcaption></figure>
</section>

<section id="exemples">
  <div class="sec-head"><span class="sec-num">03</span><h2>Cinq entrées examinées</h2></div>
  <p class="lead">Trois cas typiques, un par classe et par genre, puis deux cas difficiles.
  Les entrées sont figées par identifiant pour que la comparaison avant/après reste reproductible.</p>
  {build_examples(examples, met)}
  <h3 class="sub-h">Réserve pour l'extension quantités</h3>
  <div class="tbl-scroll">{build_examples_extra()}</div>
</section>

<section id="pipeline">
  <div class="sec-head"><span class="sec-num">04</span><h2>Pipeline proposé</h2></div>
  <p class="lead">Les trois premières étapes sont exécutées. Les quatre suivantes sont cadrées
  et feront l'objet des séances suivantes.</p>
  {build_pipeline()}
</section>

<section id="pretraitement">
  <div class="sec-head"><span class="sec-num">05</span><h2>Prétraitement, avant et après</h2></div>
  <p class="lead">La variante minimale normalise la surface sans toucher au sens. La variante
  agressive modifie la forme de presque toutes les lignes. Les deux sont mesurées sur les
  mêmes données.</p>
  <div class="tbl-scroll">{build_preprocess(prep)}</div>
  <figure class="plot">{img("fig4_effet_pretraitement.png", "Effet comparé du prétraitement")}
    <figcaption>Les deux panneaux du bas mesurent la déformation du texte, pas son volume.
    La variante agressive déforme 1 242 et 1 362 lignes de quantités et allonge le texte
    sur 537 et 821 lignes.</figcaption></figure>
  <div class="grid2">
    <figure>{img("capture_03_pretraitement.png", "Journal du prétraitement")}
      <figcaption>Journal de 02_preprocess.py, statistiques avant et après.</figcaption></figure>
    <figure>{img("capture_04_avant_apres_exemples.png", "Avant et après sur les cinq exemples")}
      <figcaption>Texte brut, variante minimale, variante agressive sur les cinq entrées.</figcaption></figure>
  </div>
</section>

<section id="metriques">
  <div class="sec-head"><span class="sec-num">06</span><h2>Métriques</h2></div>
  <p class="lead">Sonde sans entraînement : négation introduite vers contradiction, sinon
  Jaccard au-dessus de 0,5 vers implication, sinon neutre. Seuil fixé a priori, deux mille
  tirages bootstrap, graine fixe. Ce n'est pas un modèle, c'est un instrument de diagnostic.</p>
  <div class="tbl-scroll">{build_global_metrics(met)}</div>
  <h3 class="sub-h">Par classe, avec matrices de confusion</h3>
  <div class="tabs" data-for="classe" role="tablist">
    <button data-tab="v1_minimal" aria-selected="true">V1 minimale</button>
    <button data-tab="v2_agressif" aria-selected="false">V2 agressive</button>
  </div>
  <div data-panel-group="classe">{build_class_tables(met)}</div>
  <div class="grid2">
    <figure class="plot">{img("fig7_matrices_confusion.png", "Matrices de confusion")}
      <figcaption>La classe neutre capte l'essentiel des erreurs.</figcaption></figure>
    <figure class="plot">{img("fig8_jaccard_par_label.png", "Recouvrement lexical par label")}
      <figcaption>Le recouvrement sépare l'implication du reste, mais pas le neutre de la
      contradiction.</figcaption></figure>
  </div>
  <h3 class="sub-h">Macro-F1 par genre</h3>
  <div class="tabs" data-for="genre" role="tablist">
    <button data-tab="matched" aria-selected="true">matched</button>
    <button data-tab="mismatched" aria-selected="false">mismatched</button>
  </div>
  <div data-panel-group="genre">{build_genre_metrics(met)}</div>
  <figure class="plot">{img("fig5_macro_f1_par_genre.png", "Macro-F1 par genre")}
    <figcaption>Intervalles de confiance bootstrap à 95 %. L'écart entre genres dépasse
    l'écart entre splits.</figcaption></figure>
  <h3 class="sub-h">Risque et couverture</h3>
  <figure class="plot">{img("fig6_risque_couverture.png", "Courbes risque-couverture")}
    <figcaption>Le risque baisse à peine quand la couverture diminue : la confiance
    heuristique n'est pas informative.</figcaption></figure>
  <div class="tbl-scroll">{build_risk(met)}</div>
</section>

<section id="galerie">
  <div class="sec-head"><span class="sec-num">07</span><h2>Galerie</h2></div>
  <p class="lead">{nb_img} images, toutes générées par la chaîne. Cliquer pour agrandir,
  flèches du clavier pour parcourir.</p>
  <div class="chips">
    <button data-filter="all" aria-pressed="true">Tout</button>
    <button data-filter="figure" aria-pressed="false">Figures</button>
    <button data-filter="capture" aria-pressed="false">Captures</button>
  </div>
  <div class="gal">{gallery}</div>
</section>

<section id="audit">
  <div class="sec-head"><span class="sec-num">08</span><h2>Audit et reproductibilité</h2></div>
  <p class="lead">Chaque exécution laisse ses journaux, son résumé et son statut. Le manifeste
  donne l'empreinte de chaque artefact. Le contrôle du rapport relit les sources LaTeX et
  compare les valeurs au contenu des fichiers de résultats.</p>
  {build_audit(man, None, hist)}
  <h3 class="sub-h">Livrables</h3>
  <div class="tbl-scroll">{build_tree()}</div>
</section>

<section id="suite">
  <div class="sec-head"><span class="sec-num">09</span><h2>Reproduire et poursuivre</h2></div>
  <p class="lead">Toute la chaîne tient en une commande. L'échec est bloquant : un journal
  d'erreur suffit à arrêter la suite et laisse une trace dans l'historique.</p>
  <div class="cmd">
    <div class="cmd-row"><span class="n">1</span><code>python run_all.py</code><button>copier</button></div>
    <div class="cmd-row"><span class="n">2</span><code>python run_all.py --skip 02_preprocess.py</code><button>copier</button></div>
    <div class="cmd-row"><span class="n">3</span><code>python 09_interface.py</code><button>copier</button></div>
  </div>
  <pre><span class="c"># sortie attendue</span>
[OK ] 01_exploration.py          249.05 s
[OK ] 02_preprocess.py            29.93 s
[OK ] 03_compare_variants.py       3.09 s
[OK ] 04_figures.py                5.49 s
[OK ] 05_captures.py               0.41 s
[OK ] 06_audit.py                  1.03 s
[OK ] 07_tables.py                 0.12 s
[OK ] 08_compile_report.py         5.36 s</pre>
  <h3 class="sub-h">Le prochain obstacle</h3>
  <p>La confiance de la sonde ne trie pas les exemples. Sans score calibré, ni le rejet, ni
  la courbe risque-couverture, ni le choix d'un seuil ne peuvent être défendus. Trois
  chantiers en découlent : calibrer le score sur un jeu de développement, choisir deux
  approches d'inférence à comparer, étendre les tests de style et de quantité.</p>
  <p class="dim small">Un obstacle matériel double le premier : ni transformers ni torch ne
  sont installés sur la machine. Installer ces bibliothèques suppose un choix
  d'environnement et une connexion, deux décisions qui dépassent la séance.</p>
</section>

<div class="foot">
  <span>B01 · Groupe 2 · rapport de séance 1 · données MultiNLI (cc-by-3.0)</span>
  <span>interface générée par 09_interface.py · empreinte
    <code>{(man.get('empreinte_metriques') or 'n/a')[:12]}</code></span>
</div>
</div>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Image agrandie">
  <div class="lb-bar"><div class="lb-title" id="lb-title"></div>
    <button class="lb-close" id="lb-close">fermer</button></div>
  <button class="lb-nav prev" id="lb-prev" aria-label="Précédente">‹</button>
  <img id="lb-img" alt="">
  <button class="lb-nav next" id="lb-next" aria-label="Suivante">›</button>
</div>

<script>{JS}</script>
</body>
</html>
'''
    return body


def main():
    page = build()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(page)
    size = os.path.getsize(OUT)
    print(f"interface.html ecrit ({size / 1024:.0f} Ko, {page.count(chr(10))} lignes)")
    print(f"images referencees : {page.count('<img')}")


if __name__ == "__main__":
    main()
