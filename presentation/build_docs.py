# -*- coding: utf-8 -*-
"""Génère notes_orateur.md à partir de content.py (source unique de vérité)."""
from __future__ import annotations

from pathlib import Path

from content import DEMO_SCRIPT, QA, SLIDES, TOTAL_SECONDS
from metrics_text import M

HERE = Path(__file__).resolve().parent
OUT = HERE / "notes_orateur.md"


def mmss(seconds: int) -> str:
    m, s = divmod(seconds, 60)
    return f"{m}:{s:02d}"


def main() -> None:
    lines: list[str] = []
    total = mmss(TOTAL_SECONDS)
    lines.append("# Notes d'orateur · Inférence hors genre")
    lines.append("")
    lines.append("**B01 · Groupe 2 · Présentation de projet TALN · 8 diapositives · décembre 2026**")
    lines.append("")
    lines.append(
        f"Durée cible totale : **{total}** ({TOTAL_SECONDS} secondes), hors questions. "
        "Les minutages sont cumulés depuis le début de la prise de parole ; les transitions sont écrites pour être dites presque mot pour mot."
    )
    lines.append("")
    lines.append("> **Règle de conduite :** une idée directrice par diapositive, un chiffre par idée. Si le temps manque, "
                 "raccourcir les développements secondaires (architectures, protocole) mais ne jamais supprimer "
                 "le chiffre de risque résiduel (33,3 %) ni la phrase de clôture « un meilleur lecteur, pas encore un juge ».")
    lines.append("")
    lines.append("## Vue d'ensemble du minutage")
    lines.append("")
    lines.append("| # | Diapositive | Section | Durée | Fin cumulée |")
    lines.append("|---:|---|---|---:|---:|")
    elapsed = 0
    for s in SLIDES:
        elapsed += s["seconds"]
        lines.append(
            f"| {s['num']:02d} | {s['title']} | {s['kicker']} | {s['duration']} | {mmss(elapsed)} |"
        )
    lines.append(f"| | **Total** | | **{total}** | **{total}** |")
    lines.append("")
    lines.append("## Script diapositive par diapositive")
    lines.append("")
    elapsed = 0
    for s in SLIDES:
        start = elapsed
        elapsed += s["seconds"]
        lines.append(f"### Diapositive {s['num']:02d} · {s['title']}")
        lines.append("")
        lines.append(
            f"**Section :** {s['kicker']} · **Durée cible :** {s['duration']} "
            f"(de {mmss(start)} à {mmss(elapsed)})"
        )
        lines.append("")
        lines.append("**À dire**")
        lines.append("")
        lines.append(s["notes"])
        lines.append("")
        lines.append(f"**Transition :** {s['transition']}")
        lines.append("")
    lines.append("## Démonstration live (diapositive 8)")
    lines.append("")
    lines.append(
        "La démonstration live est intégrée aux 75 s de la diapositive 8 : les clics se font pendant que le script nomme les trois gestes. "
        "Le déroulé ci-dessous est un mémo de clics, à ne pas lire en plus du script. "
        "La capture de l'interface reste le plan de secours si la démo ne passe pas."
    )
    lines.append("")
    for i, (title, body) in enumerate(DEMO_SCRIPT, 1):
        lines.append(f"{i}. **{title}** : {body}")
    lines.append("")
    lines.append("**Plan de secours :** si l'application ne démarre pas, garder la capture `assets/interface_cas.png` "
                 "au centre de la diapositive 8 et raconter les trois gestes (comparer, relire, régler) sans cliquer. "
                 "Le PDF `B01_Groupe2_Inference_Hors_Genre.pdf` et le fichier PPTX contiennent la même capture.")
    lines.append("")
    lines.append("## Questions probables et réponses courtes")
    lines.append("")
    for i, (q, a) in enumerate(QA, 1):
        lines.append(f"**Q{i}. {q}**")
        lines.append("")
        lines.append(a)
        lines.append("")
    lines.append("## Vérifications avant de commencer")
    lines.append("")
    lines.append("- [ ] Diapositive 1 affichée ; minuteur lancé ; eau à portée de main.")
    lines.append("- [ ] Interface vérifiée : `index.html` ouverte dans un navigateur (flèches, `N` pour les notes, `F` pour le plein écran).")
    lines.append("- [ ] Démo : `npm --prefix web run dev` déjà lancé dans un second terminal, ou capture de secours prête.")
    lines.append("- [ ] Seuil de rejet de la démo remis sur « Revenir au seuil de calibration ».")
    lines.append(f"- [ ] Chiffres relus à voix haute : 19 647 paires, {M['GAP_MISMATCHED']} hors genre, {M['REJ_COV_B']} de couverture, {M['REJ_RISK_B']} de risque, {M['REJ_ACCEPTED_B']} paires conservées.")
    lines.append("- [ ] Micro testé ; questions prises à la fin, pas pendant les chiffres.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("*Document généré depuis `content.py` par `build_docs.py` : toute correction de fond doit être faite dans `content.py` puis propagée via les scripts de build.*")
    lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"[doc] {OUT.name} : {len(lines)} lignes, {OUT.stat().st_size:,} octets")


if __name__ == "__main__":
    main()
