"""
MODULE 5 — DÉTECTION DES LACUNES ET BIAIS
Heatmap de couverture du corpus sur les axes de la grille analytique,
documentation du biais méthodologique déclaré dans config.BIAS_NOTE,
et recommandations IA de questions d'entretien pour combler les lacunes.
"""

import json
from collections import Counter

from rich.panel import Panel
from rich.table import Table
from rich import box

import config
from orchestrator.ui import console, header_module, corpus_vide, fichier_genere, titre_ia
from orchestrator.llm import appeler_claude
from orchestrator.data_io import ecrire_md, ecrire_csv
from orchestrator.detection import scorer_axes


def module_lacunes(verbatims):
    if not verbatims:
        corpus_vide()
        return
    header_module("5", "Détection des lacunes et biais")

    total = len(verbatims)
    couverture = {axe: {cat: 0 for cat in cats} for axe, cats in config.GRILLE.items()}
    for v in verbatims:
        texte = str(v.get("Verbatim", "")) + " " + str(v.get("Note", ""))
        for axe, cats in scorer_axes(texte).items():
            for cat, score in cats.items():
                if score > 0:
                    couverture[axe][cat] += 1

    console.print("  [bold]Heatmap de couverture[/]\n")
    lacunes, rows = [], []
    for axe, cats in couverture.items():
        tbl = Table(box=box.SIMPLE, show_header=False, padding=(0, 1), expand=False)
        tbl.add_column("st", width=2)
        tbl.add_column("dimension", min_width=30)
        tbl.add_column("barre")
        tbl.add_column("pct", justify="right")
        for cat, n in sorted(cats.items(), key=lambda x: -x[1]):
            pct = round(n / total * 100)
            blocs = pct // 5
            if n / total >= config.SEUIL_BONNE_COUVERTURE:
                statut, label, coul = "[green]●[/]", "Bonne couverture", "green"
            elif n / total >= config.SEUIL_LACUNE:
                statut, label, coul = "[yellow]●[/]", "Couverture partielle", "yellow"
            else:
                statut, label, coul = "[red]●[/]", "LACUNE", "red"
                lacunes.append({"axe": axe, "categorie": cat, "pct": pct, "n": n})
            barre = f"[{coul}]{'█' * blocs}[/][dim]{'░' * (20 - blocs)}[/]"
            tbl.add_row(statut, cat.replace("_", " "), barre, f"[{coul}]{pct}%[/] [dim]({n})[/]")
            rows.append({"axe": axe, "categorie": cat, "nb_verbatims": n,
                         "total": total, "pct_couverture": pct, "statut": label})
        console.print(Panel(tbl, title=f"[bold]{axe.replace('_', ' ').title()}[/]",
                            border_style="dim", box=box.ROUNDED, expand=False))

    # ── Biais méthodologique déclaré ──────────────────────────────────────────
    repartition = Counter(v["source_entreprise"] for v in verbatims)
    rep_str = " · ".join(f"[cyan]{e}[/] {n}" for e, n in repartition.most_common())
    if config.BIAS_NOTE:
        console.print()
        console.print(Panel(
            f"{config.BIAS_NOTE}\n[dim]Répartition :[/] {rep_str}",
            title="[bold yellow]🔍 Biais méthodologique[/]", border_style="yellow",
            box=box.ROUNDED, expand=False))
    console.print()
    titre_ia("Analyse des lacunes par l'IA…")

    prompt = f"""Analyse ces lacunes de couverture dans un corpus de {total} verbatims codés,
issus de : {config.CORPUS_DESCRIPTION}.

PROBLÉMATIQUE : {config.RESEARCH_QUESTION}
{f"BIAIS DÉCLARÉ : {config.BIAS_NOTE}" if config.BIAS_NOTE else ""}

LACUNES (couverture < {round(config.SEUIL_LACUNE * 100)}%) :
{json.dumps(lacunes, ensure_ascii=False, indent=2)}

RÉPARTITION DES SOURCES : {dict(repartition.most_common())}

Pour chaque lacune, en markdown :
1. Raison structurelle probable de la sous-représentation
2. Ce que le biais déclaré y ajoute (le cas échéant)
3. Questions d'entretien primaire précises pour combler la lacune

Termine par une recommandation synthétique sur les priorités du terrain à venir."""

    analyse = appeler_claude(config.PERSONA_METHODO, prompt)

    ecrire_csv(config.OUTPUT_DIR / "lacunes_coverage.csv", rows)
    entete_biais = (f"## Biais méthodologique\n\n{config.BIAS_NOTE} "
                    f"Répartition : {dict(repartition.most_common())}.\n\n"
                    if config.BIAS_NOTE else "")
    ecrire_md(
        config.OUTPUT_DIR / "lacunes_analyse.md",
        "Détection des lacunes et biais — Module 5",
        entete_biais + "## Analyse des lacunes et recommandations terrain\n\n" + analyse,
        meta=[f"Verbatims : {total}",
              f"Lacunes détectées : {len(lacunes)}",
              f"Cellules analysées : {len(rows)}"],
    )
    fichier_genere("lacunes_coverage.csv + lacunes_analyse.md", "outputs/")
