"""
MODULE 3 — ÉVALUATION BIBLIOGRAPHIQUE
Lit les fichiers .txt du dossier biblio/ (articles, papiers académiques),
les évalue avec l'IA au regard de la problématique, et intègre les résultats
dans sources_codees.csv.
Trois modes : ajouter les nouveaux seulement / sélectionner / reconstruire.
"""

import csv
import time
import shutil
from datetime import datetime

import config
from orchestrator.ui import console, header_module, ok, warn
from orchestrator.llm import appeler_claude_json


def _contexte_eval():
    return (
        f"Tu évalues des sources pour un travail de recherche.\n\n"
        f"PROBLÉMATIQUE : {config.RESEARCH_QUESTION}\n\n"
        f"CADRE THÉORIQUE : {', '.join(config.CADRE_THEORIQUE.keys())}\n\n"
        f"LACUNES VISÉES : "
        + " / ".join(f"{k}) {v['intitule']}" for k, v in config.LACUNES_LITTERATURE.items())
    )


def evaluer_fichier_biblio(nom_fichier, texte):
    """Évalue un fichier texte comme source bibliographique.
    Retourne un dict (score, label, thèmes, justification…) ou None."""
    texte_court = texte[:4000]
    premiere_ligne = next((l.strip() for l in texte.splitlines() if l.strip()), nom_fichier)
    titre = premiere_ligne[:120] if len(premiere_ligne) < 120 else nom_fichier

    prompt = (
        f"Évalue cette source pour le travail de recherche.\n"
        f"Nom du fichier : {nom_fichier}\n"
        f"Titre probable : {titre}\n"
        f"Texte : {texte_court}\n\n"
        "Réponds UNIQUEMENT en JSON valide :\n"
        '{"score": <1-10>, '
        '"label": "<Incontournable|Très pertinent|Pertinent|Peu pertinent|Non pertinent>", '
        '"themes": ["<thème1>", "<thème2>"], '
        '"justification": "<2-3 phrases précises>", '
        '"auteurs_enrichis": "<auteurs du cadre théorique enrichis, ou Aucun>", '
        '"lacune_adressee": "<numéro et intitulé, ou Aucune>", '
        '"titre_detecte": "<titre propre extrait du texte si trouvé, sinon nom du fichier>"}'
    )
    return appeler_claude_json(_contexte_eval(), prompt, max_tokens=500, defaut=None)


def module_evaluation_biblio():
    header_module("3", "Évaluation bibliographique")

    config.BIBLIO_DIR.mkdir(exist_ok=True)
    fichiers = sorted(config.BIBLIO_DIR.glob("*.txt"))

    if not fichiers:
        print(f"\n  ⚠️  Aucun fichier .txt dans {config.BIBLIO_DIR}/")
        print("     Dépose tes articles en .txt dans ce dossier et relance.")
        return

    sources_existantes = {}
    if config.SOURCES_CSV.exists():
        with open(config.SOURCES_CSV, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                sources_existantes[row.get("titre", "")] = row

    print(f"\n  📁 {len(fichiers)} fichier(s) dans biblio/ · "
          f"{len(sources_existantes)} sources déjà dans le CSV\n")

    for i, f in enumerate(fichiers, 1):
        nb_mots = len(f.read_text(encoding="utf-8", errors="replace").split())
        deja = "  ✅ déjà évalué" if f.stem in [s[:len(f.stem)] for s in sources_existantes] else ""
        print(f"  [{i}] {f.name:<52} ~{nb_mots} mots{deja}")

    print("\n  Mode d'évaluation :")
    print("    [N] Nouveaux seulement  — évalue les fichiers absents du CSV")
    print("    [S] Sélection manuelle  — tu choisis les numéros")
    print("    [R] Reconstruire        — ré-évalue tout et recrée sources_codees.csv")
    print("    [0] Annuler\n")
    mode = input("  Ton choix (N/S/R/0) : ").strip().upper()

    if mode == "0" or not mode:
        print("  Annulé.")
        return

    if mode == "N":
        titres_existants = set(sources_existantes.keys())
        selection = [f for f in fichiers
                     if not any(f.stem.lower() in t.lower() or t.lower() in f.stem.lower()
                                for t in titres_existants)]
        if not selection:
            ok("Tous les fichiers sont déjà dans le CSV. Rien à ajouter.")
            return
        print(f"\n  {len(selection)} nouveau(x) fichier(s) à évaluer.")
        ecraser = False

    elif mode == "S":
        print("\n  Numéros à évaluer (ex: 1 3 5) :")
        try:
            indices = [int(x) - 1 for x in input("  > ").split()]
            selection = [fichiers[i] for i in indices if 0 <= i < len(fichiers)]
        except (ValueError, IndexError):
            print("  Choix invalide.")
            return
        if not selection:
            return
        print(f"\n  {len(selection)} fichier(s) sélectionné(s).")
        ecraser = False

    elif mode == "R":
        selection = fichiers
        print("\n  ⚠️  Mode reconstruction : sources_codees.csv sera REMPLACÉ.")
        if config.SOURCES_CSV.exists():
            backup = config.SOURCES_CSV.with_name("sources_codees_backup.csv")
            shutil.copy(config.SOURCES_CSV, backup)
            print(f"     Sauvegarde créée : {backup.name}")
        rep = input("  Confirmer ? (o/N) : ").strip().lower()
        if rep not in ("o", "oui", "y"):
            print("  Annulé.")
            return
        ecraser = True
    else:
        print("  Choix invalide.")
        return

    nouvelles_lignes, total_ok = [], 0

    for i, f in enumerate(selection, 1):
        console.print(f"\n  [bold blue]\\[{i}/{len(selection)}][/] {f.name[:52]}")
        texte = f.read_text(encoding="utf-8", errors="replace")
        data = evaluer_fichier_biblio(f.stem, texte)

        if not data:
            warn("Évaluation échouée, ignoré.")
            continue

        score = data.get("score", 0)
        label = data.get("label", "")
        coul = "green" if score >= 7 else "yellow" if score >= 4 else "red"
        console.print(f"      [{coul}]●[/] [bold]{score}/10[/]  {label}")

        nouvelles_lignes.append({
            "titre":                data.get("titre_detecte") or f.stem,
            "url":                  f"biblio/{f.name}",
            "date_publication":     "Non renseignée",
            "type_source":          "Document texte / Article",
            "score_claude":         score,
            "label_claude":         label,
            "themes":               " | ".join(data.get("themes", [])),
            "justification_claude": data.get("justification", ""),
            "auteurs_enrichis":     data.get("auteurs_enrichis", ""),
            "lacune_adressee":      data.get("lacune_adressee", ""),
            "resume_court":         texte[:400].replace("\n", " ").strip(),
            "date_collecte":        datetime.now().strftime("%Y-%m-%d") + " (module 3)",
        })
        total_ok += 1
        time.sleep(0.3)

    if not nouvelles_lignes:
        print("\n  Aucune source évaluée avec succès.")
        return

    if ecraser:
        with open(config.SOURCES_CSV, "w", newline="", encoding="utf-8") as f_out:
            writer = csv.DictWriter(f_out, fieldnames=nouvelles_lignes[0].keys())
            writer.writeheader()
            writer.writerows(nouvelles_lignes)
        print(f"\n  ✅ sources_codees.csv reconstruit : {total_ok} sources")
    else:
        existe = config.SOURCES_CSV.exists()
        with open(config.SOURCES_CSV, "a", newline="", encoding="utf-8") as f_out:
            writer = csv.DictWriter(f_out, fieldnames=nouvelles_lignes[0].keys())
            if not existe:
                writer.writeheader()
            writer.writerows(nouvelles_lignes)
        print(f"\n  ✅ {total_ok} source(s) ajoutée(s) dans sources_codees.csv")

    labels = {}
    for l in nouvelles_lignes:
        labels[l["label_claude"]] = labels.get(l["label_claude"], 0) + 1
    for lab in ["Incontournable", "Très pertinent", "Pertinent", "Peu pertinent", "Non pertinent"]:
        if lab in labels:
            print(f"     {lab} : {labels[lab]}")
