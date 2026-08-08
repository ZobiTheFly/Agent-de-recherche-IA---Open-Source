"""
MODULE 8 — SYNTHÈSE LONGITUDINALE
Agrège thèmes émergents, répartition du corpus, sources incontournables et un
échantillon de verbatims, puis demande à l'IA un plan structuré de la partie
empirique — fidèle aux données, distinguant l'observé de l'hypothétique.
"""

import json
from collections import Counter

import config
from orchestrator.ui import header_module, corpus_vide, fichier_genere
from orchestrator.llm import appeler_claude
from orchestrator.data_io import ecrire_md


def module_synthese(verbatims, sources):
    if not verbatims:
        corpus_vide()
        return
    header_module("8", "Synthèse longitudinale")

    themes = Counter(str(v.get("Thème", "")) for v in verbatims if v.get("Thème"))
    repartition = Counter(v["source_entreprise"] for v in verbatims)
    incontournables = [s for s in sources if s.get("label_claude") == "Incontournable"]

    print("\n  📊 Thèmes émergents (top 10) :")
    for t, n in themes.most_common(10):
        print(f"     {n:3d}×  {t[:55]}")

    echantillon = [
        {"source": v["source_entreprise"], "theme": v.get("Thème", ""),
         "verbatim": str(v.get("Verbatim", ""))[:180], "note": str(v.get("Note", ""))[:120]}
        for v in verbatims[:70]
    ]

    prompt = f"""Tu aides à structurer la partie empirique d'un travail de recherche.

PROBLÉMATIQUE :
{config.RESEARCH_QUESTION}

CORPUS : {len(verbatims)} verbatims · {len(repartition)} sources ({', '.join(repartition)})
NATURE DU CORPUS : {config.CORPUS_DESCRIPTION}
THÈMES DOMINANTS : {', '.join(t for t, _ in themes.most_common(10))}

SOURCES INCONTOURNABLES :
{json.dumps([{"titre": s["titre"][:70], "apport": s.get("justification_claude", "")[:120]}
             for s in incontournables[:12]], ensure_ascii=False, indent=2)}

ÉCHANTILLON DE VERBATIMS :
{json.dumps(echantillon, ensure_ascii=False, indent=2)}

Génère en markdown académique (français) :
1. **État des lieux** — ce que le corpus montre clairement
2. **Mécanismes émergents** — 3 à 5 mécanismes qui ressortent des données
3. **Convergences** — entre le corpus et la littérature (cite les auteurs)
4. **Zones à confirmer** — ce qui nécessite des données primaires
5. **Plan commenté de la partie empirique** — 3 sections, avec pour chacune
   l'argument et 2-3 verbatims-clés à mobiliser

Reste fidèle aux données. Distingue ce qui est observé de ce qui est hypothétique."""

    print("\n  🤖 Génération de la synthèse par l'IA...")
    synthese = appeler_claude(config.PERSONA_SYNTHESE, prompt, max_tokens=4000)

    ecrire_md(
        config.OUTPUT_DIR / "synthese_empirique.md",
        "Synthèse longitudinale — Module 8",
        synthese,
        meta=[f"Verbatims : {len(verbatims)} · Sources d'entretien : {len(repartition)}",
              f"Sources incontournables : {len(incontournables)}",
              f"Thèmes distincts : {len(themes)}"],
    )
    fichier_genere("synthese_empirique.md", "outputs/")
