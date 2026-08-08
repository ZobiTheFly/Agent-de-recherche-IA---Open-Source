"""
MODULE 6 — VÉRIFICATION ET FORMATAGE DES SOURCES
Revérifie la fiabilité des sources jugées les plus pertinentes et génère
les références au format de citation défini dans config.py
(CITATION_STYLE_NAME + CITATION_EXAMPLES), prêtes à coller.
"""

import time

from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

import config
from orchestrator.ui import console, header_module, ok, warn, info, fichier_genere
from orchestrator.llm import appeler_claude_json
from orchestrator.data_io import ecrire_csv


def module_verification(sources):
    header_module("6", "Vérification et formatage des sources")

    if not sources:
        warn("Pas de sources à vérifier (sources_codees.csv manquant).")
        return

    cibles = [s for s in sources if s.get("label_claude") in ("Incontournable", "Très pertinent")]
    info(f"[bold]{len(cibles)}[/] sources à vérifier  [dim](Incontournables + Très pertinentes)[/]")
    console.print()

    resultats = []
    prog = Progress(SpinnerColumn(), TextColumn("{task.description}"),
                    BarColumn(bar_width=30), TaskProgressColumn(), console=console)
    prog.start()
    _t = prog.add_task("Vérification…", total=len(cibles))
    for s in cibles:
        prog.update(_t, description=f"[dim]{s['titre'][:34]}[/]")
        prompt = f"""Vérifie et formate cette source bibliographique pour un travail académique
(format : {config.CITATION_STYLE_NAME}).

TITRE : {s['titre']}
URL : {s['url']}
DATE : {s.get('date_publication', '')}
AUTEURS : {s.get('auteurs_enrichis', '')}
RÉSUMÉ : {s.get('resume_court', '')[:250]}

Réponds UNIQUEMENT en JSON valide :
{{
  "source_reelle": true,
  "fiabilite": "Haute|Moyenne|Faible|Invérifiable",
  "reference_formatee": "Nom, P. (année). Titre. Revue, vol(num), pages.",
  "type": "Article académique|Ouvrage|Working paper|Web|Autre",
  "note": "1 phrase sur la fiabilité"
}}

Exemples du format attendu :
{config.CITATION_EXAMPLES}"""

        data = appeler_claude_json(config.PERSONA_BIBLIO, prompt, max_tokens=500, defaut=None)
        if data is None:
            data = {"source_reelle": None, "fiabilite": "Erreur",
                    "reference_formatee": s["titre"], "type": "", "note": "Parsing échoué"}

        resultats.append({
            "titre": s["titre"], "url": s["url"],
            "label_claude": s["label_claude"], "score_claude": s["score_claude"],
            "fiabilite": data.get("fiabilite"),
            "type": data.get("type"),
            "reference_formatee": data.get("reference_formatee"),
            "note_verification": data.get("note"),
        })
        prog.advance(_t)
        time.sleep(0.2)
    prog.stop()

    haute = sum(1 for r in resultats if r["fiabilite"] == "Haute")
    inverif = sum(1 for r in resultats if r["fiabilite"] == "Invérifiable")
    console.print()
    ok(f"Haute fiabilité : [green]{haute}[/]  ·  Invérifiables : [yellow]{inverif}[/]")

    ecrire_csv(config.OUTPUT_DIR / "sources_verifiees.csv", resultats)

    biblio = sorted([r["reference_formatee"] for r in resultats
                     if r["fiabilite"] in ("Haute", "Moyenne")])
    with open(config.OUTPUT_DIR / "bibliographie_formatee.md", "w", encoding="utf-8") as f:
        f.write("# Bibliographie formatée (sources fiables)\n\n")
        for ref in biblio:
            f.write(f"- {ref}\n")
    fichier_genere("sources_verifiees.csv + bibliographie_formatee.md", "outputs/")
