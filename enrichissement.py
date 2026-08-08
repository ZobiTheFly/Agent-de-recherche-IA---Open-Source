"""
MODULE 7 — ENRICHISSEMENT DOCUMENTAIRE AUTONOME
Cartographie la couverture de la bibliographie contre le cadre théorique
(config.py = revue initiale), repère les dimensions sous-documentées, puis
va chercher de nouvelles sources : vidéos YouTube (transcripts déposés dans
transcripts/) et articles écrits via Exa (évalués et intégrés au CSV).
Nécessite EXA_API_KEY dans .env (en plus de ANTHROPIC_API_KEY).
"""

import re
import csv
import json
import time
from datetime import datetime
from collections import Counter

import config
from orchestrator.ui import header_module, ok
from orchestrator.llm import EXA_API_KEY, client
from orchestrator.data_io import slug

DOMAINES_ACADEMIQUES = ["scholar", "jstor", "sciencedirect", "researchgate",
                        "ssrn", "springer", "wiley"]


# ── Cartographie de la couverture bibliographique ────────────────────────────

def cartographier_bibliographie():
    """Mappe la bibliographie contre auteurs, lacunes et grille analytique."""
    if not config.SOURCES_CSV.exists():
        return None
    with open(config.SOURCES_CSV, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)
                if r.get("label_claude") in ("Incontournable", "Très pertinent")]
    S = config.SEUIL_SOURCES_PAR_DIMENSION

    couv_auteurs = Counter()
    for r in rows:
        txt = (r.get("auteurs_enrichis", "") + " " + r.get("justification_claude", "")).lower()
        for auteur in config.CADRE_THEORIQUE:
            nom = auteur.split("(")[0].strip().lower().replace(" &", "").split()[0]
            if nom in txt:
                couv_auteurs[auteur] += 1

    couv_lacunes = Counter()
    for r in rows:
        m = re.match(r"\s*(?:lacune\s*)?(\d+)", r.get("lacune_adressee", "").lower())
        if m and m.group(1) in config.LACUNES_LITTERATURE:
            couv_lacunes[m.group(1)] += 1

    couv_grille = Counter()
    for r in rows:
        txt = (r.get("themes", "") + " " + r.get("resume_court", "")).lower()
        for axe, cats in config.GRILLE.items():
            for cat, mots in cats.items():
                if any(m in txt for m in mots):
                    couv_grille[f"{axe}/{cat}"] += 1

    return {
        "nb_sources": len(rows), "seuil": S,
        "auteurs": {a: couv_auteurs.get(a, 0) for a in config.CADRE_THEORIQUE},
        "lacunes": {k: couv_lacunes.get(k, 0) for k in config.LACUNES_LITTERATURE},
        "grille": {f"{axe}/{cat}": couv_grille.get(f"{axe}/{cat}", 0)
                   for axe, cats in config.GRILLE.items() for cat in cats},
    }


# ── Requêtes de recherche (ancres config, fallback automatique) ──────────────

def _requete_pour_auteur(auteur):
    ancres = getattr(config, "ANCRES_AUTEURS", {}) or {}
    return ancres.get(auteur, f"{auteur.split('(')[0].strip()} {config.RESEARCH_DOMAIN}")


def _requete_pour_lacune(k):
    ancres = getattr(config, "ANCRES_LACUNES", {}) or {}
    defaut = config.LACUNES_LITTERATURE[k]["intitule"] + " " + config.RESEARCH_DOMAIN
    return ancres.get(k, defaut)


def _requete_pour_dimension(dim):
    cat = dim.split("/")[-1].replace("_", " ")
    return f"{cat} {config.RESEARCH_DOMAIN}"


# ── Recherche vidéo + extraction transcript ──────────────────────────────────

def _chercher_videos(exa, requete, n=5):
    """Recherche YouTube via Exa. Retourne [{titre, url, video_id}]."""
    try:
        res = exa.search(query=requete, num_results=n, type="neural",
                         include_domains=["youtube.com"])
    except Exception:
        return []
    videos = []
    for r in res.results:
        m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", r.url or "")
        if m:
            videos.append({"titre": r.title or "Sans titre", "url": r.url,
                           "video_id": m.group(1)})
    return videos


def _extraire_transcript(video_id):
    """Télécharge les sous-titres YouTube. Retourne (texte, langue) ou (None, raison)."""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        transcript = YouTubeTranscriptApi.get_transcript(
            video_id, languages=config.LANGUES_TRANSCRIPT)
        texte = " ".join(seg["text"].strip() for seg in transcript if seg["text"].strip())
        langue = "auto"
        return (texte, langue) if len(texte) > 300 else (None, "transcript trop court")
    except Exception as e:
        return None, str(e)[:60]


# ── Module principal ─────────────────────────────────────────────────────────

def module_enrichissement(sources):
    header_module("7", "Enrichissement documentaire")

    if not EXA_API_KEY:
        print("\n  ⚠️  EXA_API_KEY manquante dans .env — ce module en a besoin.")
        return sources

    carto = cartographier_bibliographie()
    if carto is None:
        print("\n  ⚠️  sources_codees.csv introuvable.")
        return sources

    S = carto["seuil"]
    cibles = []
    for a, n in carto["auteurs"].items():
        if n < S:
            cibles.append({"type": "auteur", "cle": a, "n": n,
                           "requete": _requete_pour_auteur(a),
                           "label": a.split("(")[0].strip()})
    for k, n in carto["lacunes"].items():
        if n < S:
            cibles.append({"type": "lacune", "cle": k, "n": n,
                           "requete": _requete_pour_lacune(k),
                           "label": f"Lacune {k} ({config.LACUNES_LITTERATURE[k]['intitule']})"})
    for d, n in carto["grille"].items():
        if n < S:
            cibles.append({"type": "dimension", "cle": d, "n": n,
                           "requete": _requete_pour_dimension(d),
                           "label": d})
    cibles.sort(key=lambda c: c["n"])

    print(f"\n  📊 Bibliographie : {carto['nb_sources']} sources")
    print(f"  Seuil de couverture : {S} par dimension\n")

    if not cibles:
        ok("Toutes les dimensions sont déjà bien couvertes. Rien à enrichir.")
        return sources

    print(f"  🎯 {len(cibles)} dimension(s) sous-documentée(s) :\n")
    for c in cibles:
        manque = "vide" if c["n"] == 0 else f"{c['n']} src"
        print(f"     [{manque:>7}] {c['label']}")

    print("\n  Type d'enrichissement :")
    print("    [V] Vidéos YouTube  → transcript .txt dans transcripts/ (prioritaire)")
    print("    [E] Sources écrites → articles via Exa dans sources_codees.csv")
    print("    [T] Les deux")
    choix = input("  Ton choix (V/E/T) : ").strip().upper()
    if choix not in ("V", "E", "T"):
        print("  Annulé.")
        return sources

    faire_video = choix in ("V", "T")
    faire_ecrit = choix in ("E", "T")

    from exa_py import Exa
    from exa_py.api import ContentsOptions, TextContentsOptions
    exa = Exa(api_key=EXA_API_KEY)
    claude = client()

    transcripts_sauves = []
    total_ajoutees = 0

    # ── PHASE VIDÉO ───────────────────────────────────────────────────────────
    if faire_video:
        print("\n  " + "─" * 58)
        print("  🎬 PHASE VIDÉO — téléchargement des transcripts")
        print("  " + "─" * 58)
        print("  Les transcripts sont sauvegardés dans transcripts/,")
        print("  à coder ensuite avec le module [2].")
        print()
        config.TRANSCRIPTS_DIR.mkdir(exist_ok=True)

        total_videos = 0
        for i, c in enumerate(cibles, 1):
            if total_videos >= config.MAX_VIDEOS_TOTAL:
                print(f"\n  (Plafond de {config.MAX_VIDEOS_TOTAL} vidéos atteint.)")
                break
            print(f"\n  [{i}/{len(cibles)}] {c['label']}")
            print(f"     Recherche vidéo : {c['requete']}")
            videos = _chercher_videos(exa, c["requete"], n=5)
            if not videos:
                print("     → aucune vidéo trouvée")
                continue

            telecharges_cible = 0
            for v in videos:
                if (telecharges_cible >= config.MAX_VIDEOS_PAR_CIBLE
                        or total_videos >= config.MAX_VIDEOS_TOTAL):
                    break
                print(f"     🎥 {v['titre'][:60]}")
                transcript, langue = _extraire_transcript(v["video_id"])
                if not transcript:
                    print(f"        ⚠️  pas de transcript ({langue})")
                    continue

                base = slug(v["titre"])
                chemin = config.TRANSCRIPTS_DIR / f"{base}.txt"
                k = 2
                while chemin.exists():
                    chemin = config.TRANSCRIPTS_DIR / f"{base}_{k}.txt"
                    k += 1

                header = (
                    f"TRANSCRIPT YOUTUBE\n{'=' * 60}\n"
                    f"Titre   : {v['titre']}\nURL     : {v['url']}\n"
                    f"Langue  : {langue}\nDimension ciblée : {c['label']}\n"
                    f"{'=' * 60}\n\n"
                )
                with open(chemin, "w", encoding="utf-8") as tf:
                    tf.write(header)
                    tf.write("── TEXTE BRUT (sans horodatage) ──────────────────────────\n\n")
                    tf.write(transcript)

                nb_mots = len(transcript.split())
                print(f"        ✅ ~{nb_mots} mots → transcripts/{chemin.name}")
                transcripts_sauves.append({
                    "label": c["label"], "fichier": chemin.name,
                    "titre": v["titre"], "url": v["url"], "mots": nb_mots,
                })
                telecharges_cible += 1
                total_videos += 1

    # ── PHASE ÉCRITE ──────────────────────────────────────────────────────────
    if faire_ecrit:
        print("\n  " + "─" * 58)
        print("  📄 PHASE ÉCRITE — articles via Exa")
        print("  " + "─" * 58)
        contexte_eval = (
            f"Tu évalues des sources pour un travail de recherche.\n"
            f"PROBLÉMATIQUE : {config.RESEARCH_QUESTION}\n"
            f"CADRE THÉORIQUE : {', '.join(config.CADRE_THEORIQUE.keys())}\n"
            f"LACUNES VISÉES : "
            + " / ".join(f"{k}) {v['intitule']}" for k, v in config.LACUNES_LITTERATURE.items())
        )
        urls_existantes = {r.get("url") for r in sources}

        for i, c in enumerate(cibles, 1):
            print(f"\n  [{i}/{len(cibles)}] {c['label']}")
            print(f"     Requête : {c['requete']}")
            try:
                res = exa.search(query=c["requete"], num_results=6, type="neural",
                                 contents=ContentsOptions(text=TextContentsOptions(max_characters=1500)))
            except Exception as e:
                print(f"     ⚠️  Erreur Exa : {e}")
                continue

            ajoutees_cible = 0
            for r in res.results:
                url = r.url
                if url in urls_existantes:
                    continue
                titre = r.title or "Sans titre"
                texte = getattr(r, "text", "") or ""
                prompt = (f"Évalue cette source pour le travail de recherche.\nTitre : {titre}\n"
                          f"Texte : {texte[:1200]}\n\n"
                          "Réponds UNIQUEMENT en JSON :\n"
                          '{"score": <1-10>, "label": "<Incontournable|Très pertinent|Pertinent|Peu pertinent|Non pertinent>",'
                          ' "themes": ["..."], "justification": "<1-2 phrases>",'
                          ' "auteurs_enrichis": "<auteurs du cadre, ou Aucun>",'
                          ' "lacune_adressee": "<numéro et intitulé, ou Aucune>"}')
                try:
                    msg = claude.messages.create(model=config.MODELE_RAPIDE, max_tokens=400,
                                                 system=contexte_eval,
                                                 messages=[{"role": "user", "content": prompt}])
                    data = json.loads(msg.content[0].text.strip()
                                      .replace("```json", "").replace("```", "").strip())
                except Exception:
                    continue
                if data.get("score", 0) >= 5:
                    ligne = {
                        "titre": titre, "url": url,
                        "date_publication": getattr(r, "published_date", "") or "Non renseignée",
                        "type_source": ("Article académique"
                                        if any(x in url for x in DOMAINES_ACADEMIQUES)
                                        else "Article web"),
                        "score_claude": data.get("score", 0),
                        "label_claude": data.get("label", ""),
                        "themes": " | ".join(data.get("themes", [])),
                        "justification_claude": data.get("justification", ""),
                        "auteurs_enrichis": data.get("auteurs_enrichis", ""),
                        "lacune_adressee": data.get("lacune_adressee", ""),
                        "resume_court": texte[:400].replace("\n", " ").strip(),
                        "date_collecte": datetime.now().strftime("%Y-%m-%d") + " (module 7)",
                    }
                    existe = config.SOURCES_CSV.exists()
                    with open(config.SOURCES_CSV, "a", newline="", encoding="utf-8") as f:
                        writer = csv.DictWriter(f, fieldnames=ligne.keys())
                        if not existe:
                            writer.writeheader()
                        writer.writerow(ligne)
                    urls_existantes.add(url)
                    sources.append(ligne)
                    ajoutees_cible += 1
                    total_ajoutees += 1
                time.sleep(0.2)
            print(f"     → {ajoutees_cible} source(s) écrite(s) ajoutée(s)")

    # ── BILAN ─────────────────────────────────────────────────────────────────
    carto2 = cartographier_bibliographie()
    print("\n" + "=" * 62)
    print("  ✅ ENRICHISSEMENT TERMINÉ")
    print("=" * 62)
    if transcripts_sauves:
        print(f"  🎬 Transcripts téléchargés dans transcripts/ : {len(transcripts_sauves)}")
        for v in transcripts_sauves:
            print(f"     • {v['fichier']} — ~{v['mots']} mots ({v['label']})")
        print("\n  → Code-les avec le module [2] pour les intégrer au corpus.")
    if faire_ecrit:
        print(f"  📄 Sources écrites ajoutées : {total_ajoutees}")
        print(f"     Bibliographie : {carto['nb_sources']} → {carto2['nb_sources']}")

    # Rapport
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    chemin = config.OUTPUT_DIR / "enrichissement_documentaire.md"
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("# Enrichissement documentaire — Module 7\n\n")
        f.write(f"_Généré le {datetime.now().strftime('%Y-%m-%d à %H:%M')}_\n\n")
        if transcripts_sauves:
            f.write("## Transcripts téléchargés (à coder via le module 2)\n\n")
            f.write("| Fichier | Vidéo | Mots | Dimension ciblée |\n|---|---|---|---|\n")
            for v in transcripts_sauves:
                f.write(f"| transcripts/{v['fichier']} | {v['titre'][:50]} | ~{v['mots']} | {v['label']} |\n")
            f.write("\n")
        if faire_ecrit:
            f.write("## Sources écrites (bibliographie)\n\n")
            f.write(f"Sources pertinentes : {carto['nb_sources']} → {carto2['nb_sources']} "
                    f"(+{total_ajoutees})\n\n")
            f.write("| Dimension | Avant | Après |\n|---|---|---|\n")
            for c in cibles:
                if c["type"] == "auteur":
                    apres = carto2["auteurs"].get(c["cle"], 0)
                elif c["type"] == "lacune":
                    apres = carto2["lacunes"].get(c["cle"], 0)
                else:
                    apres = carto2["grille"].get(c["cle"], 0)
                f.write(f"| {c['label']} | {c['n']} | {apres} |\n")
        f.write("\n## Requêtes utilisées\n\n")
        for c in cibles:
            f.write(f"- **{c['label']}** : `{c['requete']}`\n")
    print(f"\n  📄 Détail → {chemin}")
    return sources
