"""
MODULE 4 — TRIANGULATION CORPUS / BIBLIOGRAPHIE
Croise chaque verbatim du corpus avec le cadre théorique (config.py) :
identifie les auteurs qui trouvent un écho empirique, les auteurs orphelins,
et les verbatims sans ancrage théorique — puis demande à l'IA de suggérer
des rattachements pour ces derniers.
"""

import json

import config
from orchestrator.ui import header_module, corpus_vide, fichier_genere
from orchestrator.llm import appeler_claude
from orchestrator.data_io import ecrire_md, ecrire_csv
from orchestrator.detection import detecter_auteurs


def module_triangulation(verbatims, sources):
    if not verbatims:
        corpus_vide()
        return
    header_module("4", "Triangulation corpus / bibliographie")

    # ── Ancrage théorique de chaque verbatim ──────────────────────────────────
    resultats, auteurs_corpus = [], set()
    for v in verbatims:
        texte = f"{v.get('Verbatim', '')} {v.get('Note', '')} {v.get('Thème', '')}"
        auteurs = detecter_auteurs(texte)
        auteurs_corpus.update(auteurs)
        resultats.append({
            "source": v["source_entreprise"],
            "theme": str(v.get("Thème", "")),
            "verbatim": str(v.get("Verbatim", ""))[:160],
            "auteurs_detectes": " | ".join(auteurs),
            "ancrage": "ancré" if auteurs else "orphelin",
        })

    # ── Auteurs couverts par la bibliographie ─────────────────────────────────
    auteurs_biblio = set()
    for s in sources:
        txt = (s.get("auteurs_enrichis", "") + " " + s.get("justification_claude", "")).lower()
        for auteur in config.CADRE_THEORIQUE:
            nom = auteur.split("(")[0].strip().lower().replace(" &", "").split()[0]
            if nom in txt:
                auteurs_biblio.add(auteur)

    n_ancres = sum(1 for r in resultats if r["ancrage"] == "ancré")
    n_orphelins = len(resultats) - n_ancres
    auteurs_sans_echo = set(config.CADRE_THEORIQUE) - auteurs_corpus
    auteurs_sans_biblio = set(config.CADRE_THEORIQUE) - auteurs_biblio

    print(f"\n  📚 Auteurs couverts en bibliographie : {len(auteurs_biblio)}/{len(config.CADRE_THEORIQUE)}")
    print(f"  🔗 Verbatims ancrés théoriquement   : {n_ancres}/{len(resultats)}")
    print(f"  ⚠️  Verbatims orphelins              : {n_orphelins}")
    print(f"  📖 Auteurs sans écho empirique       : {len(auteurs_sans_echo)}")
    for a in sorted(auteurs_sans_echo):
        print(f"      → {a}")

    # ── Analyse IA des orphelins ──────────────────────────────────────────────
    print("\n  🤖 Analyse des verbatims orphelins par l'IA...")
    orphelins = [r for r in resultats if r["ancrage"] == "orphelin"][:25]
    prompt = f"""Voici des verbatims d'un corpus de recherche pour lesquels aucun ancrage
théorique n'a été détecté automatiquement. Pour chacun, indique quel auteur du cadre
il pourrait mobiliser et pourquoi le lien a échappé à la détection.

PROBLÉMATIQUE : {config.RESEARCH_QUESTION}

VERBATIMS ORPHELINS :
{json.dumps([{"verbatim": o["verbatim"], "theme": o["theme"]} for o in orphelins], ensure_ascii=False, indent=2)}

CADRE THÉORIQUE :
{json.dumps({k: v["contribution"] for k, v in config.CADRE_THEORIQUE.items()}, ensure_ascii=False, indent=2)}

Réponds en markdown : pour chaque verbatim pertinent, une ligne
**Thème** → *Auteur suggéré* : justification courte. Ignore les verbatims hors-sujet."""

    analyse = appeler_claude(config.PERSONA_THEORIE, prompt)

    ecrire_csv(config.OUTPUT_DIR / "triangulation.csv", resultats)
    ecrire_md(
        config.OUTPUT_DIR / "triangulation_analyse.md",
        "Triangulation corpus / bibliographie — Module 4",
        "## Auteurs sans écho empirique dans le corpus\n\n"
        + ("\n".join(f"- **{a}** — {config.CADRE_THEORIQUE[a]['contribution']}"
                     for a in sorted(auteurs_sans_echo)) or "Aucun")
        + "\n\n## Auteurs absents de la bibliographie collectée\n\n"
        + ("\n".join(f"- {a}" for a in sorted(auteurs_sans_biblio)) or "Aucun")
        + "\n\n## Verbatims orphelins — rattachements suggérés par l'IA\n\n"
        + analyse,
        meta=[f"Verbatims : {len(resultats)}",
              f"Ancrés : {n_ancres} · Orphelins : {n_orphelins}",
              f"Auteurs sans écho : {len(auteurs_sans_echo)}"],
    )
    fichier_genere("triangulation.csv + triangulation_analyse.md", "outputs/")
