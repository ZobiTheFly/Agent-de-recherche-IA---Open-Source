"""
Entrées / sorties de données : chargement du corpus et de la bibliographie,
lecture des transcripts, écriture des rapports Markdown et CSV.
"""

import re
import csv
import unicodedata
from datetime import datetime

import openpyxl

import config
from orchestrator.ui import console


# ── Corpus ───────────────────────────────────────────────────────────────────

def normaliser_source(nom):
    """'airbnb2' → 'airbnb' : regroupe les fichiers d'une même source."""
    return "".join(c for c in nom if not c.isdigit())


def charger_verbatims():
    """Scanne CORPUS_DIR et charge tous les fichiers Excel. Flexible : tout
    nouveau .xlsx déposé est automatiquement pris en compte."""
    config.CORPUS_DIR.mkdir(exist_ok=True)
    fichiers = sorted(config.CORPUS_DIR.glob("*.xlsx"))
    if not fichiers:
        console.print("  [yellow]⚠️  Corpus vide[/] — utilise [bold][2][/] pour coder "
                      "ou [bold][7][/] pour enrichir.")
        return []

    verbatims = []
    for f in fichiers:
        wb = openpyxl.load_workbook(f)
        ws = wb.active
        headers = [cell.value for cell in ws[1]]
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0] is None:
                continue
            d = dict(zip(headers, row))
            d["source_fichier"] = f.stem
            d["source_entreprise"] = normaliser_source(f.stem)
            verbatims.append(d)

    entites = sorted(set(v["source_entreprise"] for v in verbatims))
    console.print(f"  ✅ [green]{len(verbatims)} verbatims[/] · {len(fichiers)} fichiers · "
                  f"[cyan]{', '.join(entites)}[/]")
    return verbatims


def charger_sources():
    """Charge SOURCES_CSV. Re-lu à chaque lancement."""
    if not config.SOURCES_CSV.exists():
        console.print("  [yellow]⚠️  sources_codees.csv introuvable — modules 4 et 6 limités[/]")
        return []
    with open(config.SOURCES_CSV, encoding="utf-8") as f:
        sources = list(csv.DictReader(f))
    pertinentes = [s for s in sources
                   if s.get("label_claude") in ("Incontournable", "Très pertinent", "Pertinent")]
    console.print(f"  ✅ [green]{len(sources)} sources bibliographiques[/] "
                  f"([yellow]{len(pertinentes)} pertinentes[/])")
    return sources


# ── Transcripts ──────────────────────────────────────────────────────────────

def lire_transcript_txt(chemin):
    """Lit un fichier .txt et retourne (texte, titre, url, langue).
    Reconnaît le format YouTube produit par le module 7 et les fichiers bruts."""
    with open(chemin, encoding="utf-8", errors="replace") as f:
        contenu = f.read()

    if "── TEXTE BRUT" in contenu:
        parties = contenu.split("── TEXTE BRUT")
        texte = re.sub(r"─+\s*\n", "", parties[1])
        texte = re.sub(r"^\s*\(sans horodatage\)\s*", "", texte).strip()
    elif "── AVEC HORODATAGE" in contenu:
        texte = re.sub(r"\[\d{2}:\d{2}(?::\d{2})?\]\s*", "", contenu)
        texte = re.sub(r"TRANSCRIPT YOUTUBE.*?={20,}", "", texte, flags=re.DOTALL).strip()
    else:
        texte = contenu.strip()

    titre_m  = re.search(r"Titre\s*:\s*(.+)", contenu)
    url_m    = re.search(r"URL\s*:\s*(.+)", contenu)
    langue_m = re.search(r"Langue\s*:\s*(.+)", contenu)

    titre  = titre_m.group(1).strip()  if titre_m  else chemin.stem
    url    = url_m.group(1).strip()    if url_m    else ""
    langue = langue_m.group(1).strip() if langue_m else "inconnue"

    return texte, titre, url, langue


def slug(texte):
    """Transforme un titre en nom de fichier propre (sans accents ni spéciaux)."""
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode()
    t = re.sub(r"[^\w\s-]", "", t).strip().lower()
    t = re.sub(r"[\s_-]+", "_", t)
    return t[:60] or "transcript"


def chunker(texte, taille=None, overlap=None):
    """Découpe un texte long en chunks qui se chevauchent, sans couper un mot."""
    taille  = taille or config.CHUNK_TAILLE
    overlap = overlap or config.CHUNK_OVERLAP
    chunks, debut = [], 0
    while debut < len(texte):
        fin = min(debut + taille, len(texte))
        if fin < len(texte):
            coupe = texte.rfind("\n", debut + taille // 2, fin)
            if coupe == -1:
                coupe = texte.rfind(" ", debut + taille // 2, fin)
            if coupe != -1:
                fin = coupe
        chunks.append(texte[debut:fin].strip())
        debut = fin - overlap
    return [c for c in chunks if len(c) > 100]


# ── Rapports ─────────────────────────────────────────────────────────────────

def ecrire_md(chemin, titre, contenu, meta=None):
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(f"# {titre}\n\n")
        f.write(f"_Généré le {datetime.now().strftime('%Y-%m-%d à %H:%M')}_\n\n")
        if meta:
            for ligne in meta:
                f.write(f"- {ligne}\n")
            f.write("\n")
        f.write(contenu)


def ecrire_csv(chemin, rows):
    if not rows:
        return
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
