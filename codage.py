"""
MODULE 2 — CODAGE DE TRANSCRIPTS
Lit les fichiers .txt du dossier transcripts/, les code en verbatims
structurés (colonnes définies dans config.COLONNES_CODAGE), et dépose
les .xlsx dans corpus/ où ils rejoignent automatiquement le corpus.
Compatible avec les .txt produits par le module 7 (YouTube) et avec tout
transcript brut (entretien primaire, podcast, conférence…).
"""

import time

import openpyxl
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

import config
from orchestrator.ui import console, header_module, ok, warn, etape
from orchestrator.llm import client, appeler_claude_json
from orchestrator.data_io import lire_transcript_txt, slug, chunker


def _prompt_codage(titre, cible_label, texte, max_verbatims, est_chunk=False):
    """Construit le prompt de codage (transcript court ou chunk).
    Le sujet de recherche vient intégralement de config.py."""
    consigne = (f"Identifie {max_verbatims} verbatims maximum" if est_chunk
                else f"Identifie {config.MAX_VERBATIMS_COURT // 2} à {max_verbatims} verbatims")
    note_chunk = ("\nATTENTION : ceci est un extrait d'un transcript plus long. Ne code que "
                  "les verbatims vraiment saillants de CET extrait, évite les répétitions."
                  if est_chunk else "")
    return (
        f"Tu codes un entretien ou une intervention pour un travail de recherche sur "
        f"{config.RESEARCH_DOMAIN}.\n\n"
        f"PROBLÉMATIQUE : {config.RESEARCH_QUESTION}\n\n"
        f"SOURCE : {titre}\nDIMENSION EN PRIORITÉ : {cible_label}{note_chunk}\n\n"
        f"TRANSCRIPT :\n{texte}\n\n"
        f"{consigne} saillants par rapport à la problématique et au cadre analytique.\n\n"
        "Réponds UNIQUEMENT par un tableau JSON, chaque objet ayant EXACTEMENT ces clés :\n"
        '{"locuteur": "...", "verbatim": "...", "code": "...", "theme": "...", '
        '"emotion": "...", "posture": "...", "intensite": <1-5>, "confiance": <0-100>, '
        '"note": "..."}\n\n'
        "Style : français académique. Verbatims fidèles, notes analytiques reliées au cadre."
    )


def _appel_codage(prompt, modele):
    """Appel API : retourne une liste de verbatims (vide en cas d'échec)."""
    data = appeler_claude_json("", prompt, model=modele, max_tokens=2000, defaut=[])
    return data if isinstance(data, list) else []


def coder_transcript_excel(titre, url, transcript, langue, cible_label, chemin):
    """Code un transcript (court ou long) au format Excel.
    Court (< CHUNK_SEUIL) : appel unique modèle d'analyse.
    Long : chunking modèle rapide + déduplication."""
    est_long = len(transcript) >= config.CHUNK_SEUIL

    if not est_long:
        prompt = _prompt_codage(titre, cible_label, transcript[:8000],
                                config.MAX_VERBATIMS_COURT)
        verbatims = _appel_codage(prompt, config.MODELE_ANALYSE)
    else:
        chunks = chunker(transcript)
        verbatims, vus = [], set()
        prog = Progress(SpinnerColumn(), TextColumn("{task.description}"),
                        BarColumn(bar_width=24), TaskProgressColumn(), console=console)
        prog.start()
        _t = prog.add_task(f"[dim]{len(chunks)} extraits[/]", total=len(chunks))
        for chunk in chunks:
            if len(verbatims) >= config.MAX_VERBATIMS_TOTAL:
                prog.update(_t, completed=len(chunks))
                break
            restant = config.MAX_VERBATIMS_TOTAL - len(verbatims)
            batch = _appel_codage(
                _prompt_codage(titre, cible_label, chunk,
                               min(config.MAX_VERBATIMS_CHUNK, restant), est_chunk=True),
                config.MODELE_RAPIDE)
            for v in batch:
                cle = str(v.get("verbatim", ""))[:60].strip()
                if cle and cle not in vus:
                    vus.add(cle)
                    verbatims.append(v)
            prog.update(_t, advance=1, description=f"[dim]{len(verbatims)} verbatims[/]")
            time.sleep(0.15)
        prog.stop()

    if not verbatims:
        return 0

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(config.COLONNES_CODAGE)
    for i, v in enumerate(verbatims, 1):
        ws.append([i, v.get("locuteur", ""), v.get("verbatim", ""), v.get("code", ""),
                   v.get("theme", ""), v.get("emotion", ""), v.get("posture", ""),
                   v.get("intensite", ""), v.get("confiance", ""), v.get("note", "")])
    meta = wb.create_sheet("source")
    meta.append(["titre", titre]); meta.append(["url", url])
    meta.append(["langue_transcript", langue]); meta.append(["dimension_ciblee", cible_label])
    meta.append(["nb_verbatims", len(verbatims)])
    meta.append(["traitement", "chunking" if est_long else "appel unique"])
    meta.append(["origine", "Module 2/7 - codage transcript"])
    wb.save(chemin)
    return len(verbatims)


def module_codage_transcripts():
    header_module("2", "Codage de transcripts")

    config.TRANSCRIPTS_DIR.mkdir(exist_ok=True)
    fichiers = sorted(config.TRANSCRIPTS_DIR.glob("*.txt"))

    if not fichiers:
        print(f"\n  ⚠️  Aucun fichier .txt dans {config.TRANSCRIPTS_DIR}/")
        print("     Dépose tes transcripts (.txt) dans ce dossier et relance.")
        return

    deja_codes = {f.stem for f in config.CORPUS_DIR.glob("*.xlsx")}

    print(f"\n  {len(fichiers)} transcript(s) trouvé(s) dans transcripts/\n")
    a_traiter = []
    for i, f in enumerate(fichiers, 1):
        nb_mots = len(f.read_text(encoding="utf-8", errors="replace").split())
        deja = "✅ déjà codé" if any(f.stem in d for d in deja_codes) else ""
        print(f"  [{i}] {f.name:<45} ~{nb_mots} mots  {deja}")
        a_traiter.append(f)

    print("\n  Lesquels coder ? (ex: 1 3 5 · A pour tous · Entrée pour annuler)")
    choix = input("  > ").strip().upper()
    if not choix:
        print("  Annulé.")
        return

    if choix == "A":
        selection = a_traiter
    else:
        try:
            indices = [int(x) - 1 for x in choix.split()]
            selection = [a_traiter[i] for i in indices if 0 <= i < len(a_traiter)]
        except (ValueError, IndexError):
            print("  Choix invalide.")
            return
    if not selection:
        print("  Aucun fichier sélectionné.")
        return

    print(f"\n  {len(selection)} fichier(s) sélectionné(s).")
    print("  Contexte / dimension ciblée ? (optionnel, Entrée pour 'entretien')")
    contexte = input("  > ").strip() or "entretien"

    client()  # instancie le client une fois
    config.CORPUS_DIR.mkdir(exist_ok=True)

    total_verbatims, fichiers_crees = 0, []

    for i, f in enumerate(selection, 1):
        texte, titre, url, langue = lire_transcript_txt(f)
        nb_mots = len(texte.split())
        console.print(f"\n  [bold cyan]\\[{i}/{len(selection)}][/] [bold]{titre[:55]}[/]")
        etape(f"{langue} · ~{nb_mots} mots · codage…")

        base = slug(f.stem)
        chemin_xlsx = config.CORPUS_DIR / f"{base}.xlsx"
        k = 2
        while chemin_xlsx.exists():
            chemin_xlsx = config.CORPUS_DIR / f"{base}_{k}.xlsx"
            k += 1

        nb = coder_transcript_excel(titre, url, texte, langue, contexte, chemin_xlsx)
        if nb:
            ok(f"[green]{nb}[/] verbatims [dim]→[/] corpus/{chemin_xlsx.name}")
            total_verbatims += nb
            fichiers_crees.append(chemin_xlsx.name)
        else:
            warn("Codage vide, fichier non créé.")

    print("\n" + "=" * 62)
    print(f"  ✅ MODULE 2 TERMINÉ : {total_verbatims} verbatims dans {len(fichiers_crees)} fichier(s)")
    for f in fichiers_crees:
        print(f"     • corpus/{f}")
    if fichiers_crees:
        print("\n  ⚠️  Relance l'orchestrateur pour que les nouveaux verbatims")
        print("      soient pris en compte dans les modules 4 et 5.")
