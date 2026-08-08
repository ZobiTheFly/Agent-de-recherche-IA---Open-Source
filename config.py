"""
Configuration de l'orchestrateur de recherche qualitative
==========================================================

CE FICHIER EST LE SEUL À MODIFIER POUR ADAPTER L'OUTIL À VOTRE RECHERCHE.

Remplacez chaque bloc par le contenu de votre propre cadre théorique.
Un exemple complet et fonctionnel (l'étude d'origine sur la légitimité
des startups) est disponible dans examples/config_legitimite_startups.py :
copiez-le à la place de ce fichier pour voir l'outil tourner sur un vrai cadre.

Aucune modification du code des modules n'est nécessaire : tout ce qui est
spécifique à votre sujet (question de recherche, auteurs, grille, prompts,
format de citation) est défini ici.
"""

from pathlib import Path

# ── IDENTITÉ DU PROJET ───────────────────────────────────────────────────────
# Affichée dans la bannière du terminal et le titre du graphe HTML.

PROJECT_NAME     = "ORCHESTRATEUR DE RECHERCHE"
PROJECT_SUBTITLE = "Votre sujet de recherche ici"
PROJECT_CONTEXT  = "Mémoire / Thèse / Projet de recherche"

# ── CHEMINS ──────────────────────────────────────────────────────────────────
# Les dossiers sont scannés automatiquement : déposer un nouveau fichier
# suffit pour qu'il soit pris en compte au prochain lancement.

CORPUS_DIR      = Path("./corpus")              # fichiers Excel de verbatims codés
SOURCES_CSV     = Path("./sources_codees.csv")  # bibliographie évaluée
TRANSCRIPTS_DIR = Path("./transcripts")         # .txt à coder vers corpus/
BIBLIO_DIR      = Path("./biblio")              # articles .txt à évaluer
OUTPUT_DIR      = Path("./outputs")             # rapports générés

# ── MODÈLES IA ───────────────────────────────────────────────────────────────

MODELE_ANALYSE = "claude-sonnet-4-6"   # analyses qualitatives approfondies
MODELE_RAPIDE  = "claude-haiku-4-5"    # tâches répétitives (évaluation, vérification)

# ── QUESTION DE RECHERCHE ────────────────────────────────────────────────────
# Injectée dans tous les prompts : c'est elle qui oriente le codage,
# l'évaluation bibliographique et la synthèse.

RESEARCH_QUESTION = (
    "Votre question de recherche, formulée précisément, en une ou deux phrases."
)

# Description courte du domaine, utilisée dans les prompts de codage
# (ex : "la construction de la légitimité organisationnelle des startups").
RESEARCH_DOMAIN = "votre objet de recherche"

# Description du corpus, utilisée dans les prompts d'analyse
# (ex : "interviews publiques de fondateurs d'entreprises X, Y, Z").
CORPUS_DESCRIPTION = "description de la nature et de la provenance de votre corpus"

# Note de biais méthodologique à documenter systématiquement (laisser "" si aucune).
# Ex : "Toutes les sources proviennent d'organisations ayant réussi (biais de survivance)."
BIAS_NOTE = ""

# ── PERSONAS DES PROMPTS ─────────────────────────────────────────────────────
# Le "rôle" donné à l'IA pour chaque famille de tâche. Adaptez la discipline.

PERSONA_THEORIE  = "Tu es un expert académique du domaine étudié."
PERSONA_METHODO  = "Tu es un expert en méthodologie de recherche qualitative."
PERSONA_BIBLIO   = ("Tu es un bibliothécaire académique rigoureux. "
                    "Tu n'inventes jamais de référence.")
PERSONA_SYNTHESE = "Tu es un directeur de recherche expérimenté dans la discipline étudiée."

# ── CADRE THÉORIQUE ──────────────────────────────────────────────────────────
# Les auteurs de votre revue de littérature. Pour chaque auteur :
#   - "concepts" : mots-clés servant à la détection automatique dans les verbatims
#   - "contribution" : apport principal (repris dans les analyses)
#   - "lacune" : ce que cet auteur n'adresse pas (utile à la triangulation)
# Copiez un bloc et adaptez-le pour ajouter un auteur.

CADRE_THEORIQUE = {
    "Auteur A (2001)": {
        "concepts": ["concept clé 1", "concept clé 2", "notion associée"],
        "contribution": "Apport principal de cet auteur à votre cadre",
        "lacune": "Ce que cet auteur n'aborde pas",
    },
    "Auteur B (2015)": {
        "concepts": ["autre concept", "terme fréquent dans vos données"],
        "contribution": "Apport principal",
        "lacune": "Limite de ce cadre",
    },
}

# ── GRILLE ANALYTIQUE ────────────────────────────────────────────────────────
# Vos axes d'analyse. La structure est libre : autant d'axes que nécessaire,
# chaque axe contenant des catégories, chaque catégorie une liste de mots-clés
# de détection. Sert à la heatmap de couverture (module 5) et au graphe (module 9).

GRILLE = {
    "axe_1": {
        "categorie_a": ["mot-clé 1", "mot-clé 2", "mot-clé 3"],
        "categorie_b": ["mot-clé 4", "mot-clé 5"],
    },
    "axe_2": {
        "categorie_c": ["mot-clé 6", "mot-clé 7"],
        "categorie_d": ["mot-clé 8", "mot-clé 9"],
    },
}

# ── LACUNES DE LA LITTÉRATURE ────────────────────────────────────────────────
# Les manques que votre recherche entend combler. Servent au module 7
# (enrichissement) pour cibler la recherche documentaire.

LACUNES_LITTERATURE = {
    "1": {
        "intitule": "Première lacune identifiée",
        "description": "Description en une phrase",
        "mots_cles": ["mot", "clé", "détection"],
    },
    "2": {
        "intitule": "Deuxième lacune",
        "description": "Description",
        "mots_cles": ["autres", "mots"],
    },
}

# ── PHASES SÉQUENTIELLES (OPTIONNEL) ─────────────────────────────────────────
# Si votre recherche a une dimension processuelle/temporelle, définissez ici
# les phases ordonnées avec leurs mots-clés de détection. Le graphe (module 9)
# les affichera comme des nœuds reliés en séquence.
# Laissez le dict vide {} pour désactiver cette fonctionnalité.

PHASES_SEQUENTIELLES = {
    # "phase_1": ["mots", "clés", "de", "détection"],
    # "phase_2": ["autres", "mots"],
}

# ── FORMAT DE CITATION ───────────────────────────────────────────────────────
# Utilisé par le module 6 pour formater la bibliographie.
# Adaptez le nom et les exemples au standard exigé par votre établissement
# (APA 7, Chicago, ISO 690, format maison...).

CITATION_STYLE_NAME = "auteur-date"
CITATION_EXAMPLES = (
    "Article : Nom, P. (2006). Titre de l'article. Nom de la Revue, 15, 460-466.\n"
    "Ouvrage : Nom, P. (1984). Titre de l'ouvrage. Éditeur."
)

# ── ANCRES DE RECHERCHE DOCUMENTAIRE (OPTIONNEL) ─────────────────────────────
# Requêtes anglaises pré-écrites pour le module 7, par auteur et par lacune.
# Si un auteur/une lacune n'est pas listé, une requête est générée automatiquement.

ANCRES_AUTEURS = {
    # "Auteur A (2001)": "canonical paper title keywords in english",
}
ANCRES_LACUNES = {
    # "1": "english search query targeting this gap",
}

# ── SEUILS ───────────────────────────────────────────────────────────────────

SEUIL_BONNE_COUVERTURE = 0.20   # >= 20% des verbatims = bonne couverture
SEUIL_LACUNE           = 0.08   # <  8%  des verbatims = lacune
SEUIL_SOURCES_PAR_DIMENSION = 2 # sources min par dimension (module 7)

# ── FORMAT DU CORPUS ─────────────────────────────────────────────────────────
# Colonnes des fichiers Excel de verbatims. L'ordre et les intitulés doivent
# rester cohérents entre le codage (module 2) et les analyses (modules 4/5/8/9).

COLONNES_CODAGE = ["N°", "Locuteur", "Verbatim", "Code", "Thème",
                   "Émotion", "Posture", "Intensité", "Confiance (%)", "Note"]

# ── RÉGLAGES DU CODAGE DE TRANSCRIPTS (module 2) ─────────────────────────────

CHUNK_SEUIL         = 8000   # en-dessous : appel unique / au-dessus : découpage
CHUNK_TAILLE        = 7000   # taille de chaque chunk (caractères)
CHUNK_OVERLAP       = 300    # chevauchement entre chunks
MAX_VERBATIMS_COURT = 18     # verbatims demandés sur un transcript court
MAX_VERBATIMS_CHUNK = 3      # verbatims demandés par chunk
MAX_VERBATIMS_TOTAL = 30     # cap global par transcript long

# ── RÉGLAGES DE L'ENRICHISSEMENT (module 7) ──────────────────────────────────

MAX_VIDEOS_PAR_CIBLE = 1     # vidéos max par dimension ciblée
MAX_VIDEOS_TOTAL     = 6     # vidéos max par run
LANGUES_TRANSCRIPT   = ["fr", "en", "es", "de", "it", "pt"]
