"""
Exemple de configuration complète — Étude d'origine
====================================================

Cadre théorique de l'étude pour laquelle l'orchestrateur a été développé :
la construction de la légitimité organisationnelle des startups en phase
de lancement. Copiez ce fichier à la racine sous le nom config.py pour
faire tourner l'outil sur un cadre réel et complet.
"""

from pathlib import Path

# ── IDENTITÉ DU PROJET ───────────────────────────────────────────────────────

PROJECT_NAME     = "ORCHESTRATEUR DE RECHERCHE"
PROJECT_SUBTITLE = "Légitimité organisationnelle des startups"
PROJECT_CONTEXT  = "Mémoire de recherche · Sciences de gestion"

# ── CHEMINS ──────────────────────────────────────────────────────────────────

CORPUS_DIR      = Path("./corpus")
SOURCES_CSV     = Path("./sources_codees.csv")
TRANSCRIPTS_DIR = Path("./transcripts")
BIBLIO_DIR      = Path("./biblio")
OUTPUT_DIR      = Path("./outputs")

# ── MODÈLES IA ───────────────────────────────────────────────────────────────

MODELE_ANALYSE = "claude-sonnet-4-6"
MODELE_RAPIDE  = "claude-haiku-4-5"

# ── QUESTION DE RECHERCHE ────────────────────────────────────────────────────

RESEARCH_QUESTION = (
    "Comment les startups en phase de lancement convertissent-elles les "
    "ressources immatérielles de leur équipe fondatrice en légitimité "
    "organisationnelle perçue, auprès de parties prenantes aux logiques "
    "distinctes ?"
)

RESEARCH_DOMAIN = "la construction de la légitimité organisationnelle des startups"

CORPUS_DESCRIPTION = (
    "interviews publiques de fondateurs de startups ayant réussi "
    "(discours secondaire, transcripts YouTube)"
)

BIAS_NOTE = (
    "Toutes les sources proviennent d'entreprises ayant réussi : "
    "biais de survivance structurel à documenter dans la méthodologie."
)

# ── PERSONAS DES PROMPTS ─────────────────────────────────────────────────────

PERSONA_THEORIE  = ("Tu es un expert en théorie des organisations spécialisé "
                    "dans la légitimité des startups.")
PERSONA_METHODO  = "Tu es un expert en méthodologie de recherche qualitative."
PERSONA_BIBLIO   = ("Tu es un bibliothécaire académique en sciences de gestion. "
                    "Tu es rigoureux et n'inventes jamais de référence.")
PERSONA_SYNTHESE = ("Tu es un directeur de mémoire expert en théorie des "
                    "organisations et entrepreneuriat.")

# ── CADRE THÉORIQUE ──────────────────────────────────────────────────────────

CADRE_THEORIQUE = {
    "Suchman (1995)": {
        "concepts": ["légitimité pragmatique", "légitimité normative", "légitimité cognitive",
                     "gagner la légitimité", "maintenir la légitimité", "réparer la légitimité",
                     "managing legitimacy", "strategic legitimacy", "institutional legitimacy"],
        "contribution": "Fondation typologique — triple anatomie de la légitimité organisationnelle",
        "lacune": "N'aborde pas la séquence entre les types ni les ressources immatérielles",
    },
    "Stinchcombe (1965)": {
        "concepts": ["liability of newness", "surmortalité", "nouvelles organisations",
                     "routines", "déficit de légitimité", "nouveauté", "jeune organisation"],
        "contribution": "Fondation du problème — les startups naissent en déficit structurel de légitimité",
        "lacune": "Ne décrit pas les mécanismes pour surmonter ce déficit",
    },
    "Zimmerman & Zeitz (2002)": {
        "concepts": ["légitimité ressource", "seuil de légitimité", "threshold", "conformité",
                     "sélection environnement", "manipulation", "création catégorie",
                     "stratégie de légitimation", "accès aux ressources"],
        "contribution": "Légitimité comme ressource stratégique conditionnant l'accès à toutes les autres",
        "lacune": "Seuil unique sans séquençage par audience",
    },
    "Tornikoski & Newbert (2007)": {
        "concepts": ["légitimité conformante", "légitimité stratégique", "actions fondateurs",
                     "caractéristiques organisationnelles", "émergence organisationnelle",
                     "actions vs caractéristiques"],
        "contribution": "Les actions des fondateurs comptent plus que les caractéristiques formelles",
        "lacune": "Ne documente pas le transfert crédibilité individuelle vers légitimité organisationnelle",
    },
    "Fisher (2020)": {
        "concepts": ["complexité", "continuum gradé", "micro-validations", "audiences multiples",
                     "optimal distinctiveness", "conformité différenciation", "tension",
                     "new venture legitimacy", "gradual legitimacy"],
        "contribution": "Critique du seuil unique — légitimité comme continuum avec micro-validations successives",
        "lacune": "Peu de données empiriques sur les mécanismes séquentiels réels",
    },
    "Fisher et al. (2017)": {
        "concepts": ["investisseurs", "clients", "partenaires institutionnels", "talents",
                     "segmentation audiences", "logiques institutionnelles distinctes",
                     "audience diversity"],
        "contribution": "Segmentation des audiences avec logiques propres",
        "lacune": "Talents sous-documentés, séquence inter-audiences non établie",
    },
    "DiMaggio & Powell (1983)": {
        "concepts": ["isomorphisme", "isomorphisme mimétique", "isomorphisme coercitif",
                     "isomorphisme normatif", "champ organisationnel", "conformité institutionnelle",
                     "pressions institutionnelles"],
        "contribution": "Pressions qui poussent à la conformité — tension avec différenciation",
        "lacune": "Tension conformité/différenciation non résolue pour les startups",
    },
    "Zuckerman (1999)": {
        "concepts": ["coût cognitif", "inclassabilité", "catégorie", "discount",
                     "pénalisation", "évaluation", "illegitimacy discount"],
        "contribution": "Coût cognitif de l'inclassabilité — risque de la sur-différenciation",
        "lacune": "Contexte marché financier, peu transposable aux startups early-stage",
    },
    "Spence (1973)": {
        "concepts": ["signal", "signalement", "asymétrie information", "diplôme",
                     "track record", "signal coûteux", "job market signaling"],
        "contribution": "Théorie des signaux — les fondateurs utilisent des signaux coûteux pour réduire l'asymétrie",
        "lacune": "Signaux individuels vs signaux organisationnels non distingués",
    },
    "Lounsbury & Glynn (2001)": {
        "concepts": ["récit entrepreneurial", "cultural entrepreneurship", "story", "narrative",
                     "acquisition ressources", "légitimité narrative", "storytelling"],
        "contribution": "Le récit comme ressource culturelle pour accéder aux ressources matérielles",
        "lacune": "Peu empirique sur les mécanismes narratifs en phase très précoce",
    },
    "Stuart et al. (1999)": {
        "concepts": ["endorsement", "partenaire légitimant", "alliance", "capital social",
                     "interorganisationnel", "réseau d'alliances"],
        "contribution": "Les partenaires établis transfèrent de la légitimité aux nouvelles ventures",
        "lacune": "Contexte biotechnologie US, généralisation à confirmer",
    },
    "Spigel (2017)": {
        "concepts": ["écosystème entrepreneurial", "ancrage territorial", "ressources territoriales",
                     "capital culturel", "réseaux locaux"],
        "contribution": "L'écosystème comme ressource immatérielle collective",
        "lacune": "Niveau macro, mécanismes micro-fondateurs peu documentés",
    },
    "Deephouse et al. (2017)": {
        "concepts": ["légitimité vs réputation", "crédibilité", "statut",
                     "distinctivité", "comparaison organisationnelle"],
        "contribution": "Distinction légitimité / réputation / crédibilité / statut",
        "lacune": "Transfert crédibilité fondateur vers légitimité organisationnelle non modélisé",
    },
    "Goffman (1959)": {
        "concepts": ["gestion des impressions", "mise en scène", "façade", "présentation de soi",
                     "impression management", "front stage", "back stage"],
        "contribution": "Cadre micro-sociologique de la présentation stratégique de soi",
        "lacune": "Individu, pas organisation — transfert au niveau organisationnel à construire",
    },
}

# ── GRILLE ANALYTIQUE 3 AXES ─────────────────────────────────────────────────

GRILLE = {
    "types_legitimite": {
        "pragmatique": ["intérêt", "utilité", "valeur", "roi", "bénéfice", "résoudre", "solution",
                        "calcul", "échange", "efficacité", "rendement", "traction", "besoin"],
        "normative": ["valeurs", "mission", "éthique", "norme", "responsabilité", "social",
                      "bien", "juste", "impact", "engagement", "confiance", "morale", "raison d'être"],
        "cognitive": ["évidence", "naturel", "acquis", "catégorie", "normal", "standard",
                      "référence", "reconnu", "compris", "logique", "évident", "incontournable"],
    },
    "parties_prenantes": {
        "investisseurs": ["investisseur", "vc", "fond", "levée", "financement", "capital",
                          "valorisation", "pitch", "term sheet", "business angel", "actionnaire"],
        "clients_b2b": ["client", "utilisateur", "vente", "commercial", "adoption",
                        "déploiement", "contrat", "pilote", "poc", "acheteur", "abonné"],
        "partenaires_institutionnels": ["partenaire", "institutionnel", "régulateur", "état",
                                         "label", "certification", "accréditation", "accord",
                                         "alliance", "protocole", "agrément"],
        "talents": ["recruter", "talent", "équipe", "collaborateur", "employé", "candidat",
                    "rejoindre", "culture", " rh ", "onboarding", "ingénieur", "développeur",
                    "embauche", "salarié"],
    },
    "ressources_immaterialles": {
        "recit_narratif": ["histoire", "récit", "narrative", "storytelling", "vision", "mission",
                           "raconter", "discours", "message", "why", "sens"],
        "capital_social": ["réseau", "relation", "contact", "écosystème", "communauté",
                           "recommandation", "introduction", "alumni", "mentor", "accélérateur",
                           "incubateur"],
        "signaux": ["signal", "diplôme", "expérience", "track record", "référence", "preuve",
                    "traction", "benchmark", "expertise", "crédibilité"],
        "visibilite_numerique": ["visibilité", "linkedin", "média", "presse", "réseaux sociaux",
                                  "publication", "article", "interview", "contenu", "followers",
                                  "viral", "audience"],
    },
}

# ── LACUNES DE LA LITTÉRATURE ────────────────────────────────────────────────

LACUNES_LITTERATURE = {
    "1": {
        "intitule": "Perspective séquentielle",
        "description": "Ordre de conviction des audiences, dépendances de chemin entre types de légitimité",
        "mots_cles": ["séquen", "ordre", "étape", "phase", "processuel", "temporel", "path", "stage", "sequential"],
    },
    "2": {
        "intitule": "Tension conformité/différenciation",
        "description": "Comment les fondateurs arbitrent concrètement entre se conformer et se distinguer",
        "mots_cles": ["conformité", "différenciation", "optimal distinctiveness", "distinctive", "isomorph", "catégorie"],
    },
    "3": {
        "intitule": "Conditions de ressources contraintes",
        "description": "Startups sans réseau ni parcours valorisé : comment construire la légitimité sans capital de départ",
        "mots_cles": ["contraint", "ressource limitée", "bricolage", "bootstrap", "sans réseau", "resourceful", "constraint"],
    },
    "4": {
        "intitule": "Transfert crédibilité → légitimité organisationnelle",
        "description": "Quand et comment la crédibilité individuelle du fondateur se transfère à l'organisation",
        "mots_cles": ["transfert", "crédibilité", "individuel", "fondateur", "founder", "credibility", "personal", "transfer"],
    },
    "5": {
        "intitule": "Découplage visibilité numérique / légitimité substantielle",
        "description": "Écart entre légitimité affichée en ligne et légitimité réelle",
        "mots_cles": ["découplage", "visibilité", "numérique", "digital", "online", "impression", "decoupling", "social media"],
    },
}

# ── PHASES SÉQUENTIELLES ─────────────────────────────────────────────────────

PHASES_SEQUENTIELLES = {
    "idéation":   ["avant", "idée", "départ", "début", "naissance", "genèse",
                   "initial", "illégitimité", "personne ne", "rejet", "impossible",
                   "pas cru", "pas de réseau"],
    "lancement":  ["lancement", "lancer", "créer", "premièr", "démarr",
                   "fondation", "lever des fonds", "pitch", "convaincre",
                   "early stage", "phase de lancement"],
    "validation": ["premier client", "traction", "preuve", "validation", "convainc",
                   "partenaire", "investisseur", "seed", "série a",
                   "product market fit"],
    "croissance": ["scale", "croissance", "série b", "levée", "expansion",
                   "recrut", "international", "hypercroissance"],
}

# ── FORMAT DE CITATION ───────────────────────────────────────────────────────

CITATION_STYLE_NAME = "auteur-date"
CITATION_EXAMPLES = (
    "Article : Orlikowski, W. J. (2006). Material knowing. European Journal of IS, 15, 460-466.\n"
    "Ouvrage : Giddens, A. (1984). La constitution de la société. PUF."
)

# ── ANCRES DE RECHERCHE DOCUMENTAIRE ─────────────────────────────────────────

ANCRES_AUTEURS = {
    "Suchman (1995)":             "managing legitimacy strategic institutional approaches",
    "Stinchcombe (1965)":         "liability of newness organizational mortality",
    "Zimmerman & Zeitz (2002)":   "new venture growth building legitimacy threshold resources",
    "Tornikoski & Newbert (2007)": "organizational emergence legitimacy actions new venture",
    "Fisher (2020)":              "complexities of new venture legitimacy",
    "Fisher et al. (2017)":       "legitimacy audience diversity new venture institutional logics",
    "DiMaggio & Powell (1983)":   "institutional isomorphism organizational fields",
    "Zuckerman (1999)":           "categorical imperative illegitimacy discount markets",
    "Spence (1973)":              "job market signaling information asymmetry",
    "Lounsbury & Glynn (2001)":   "cultural entrepreneurship stories legitimacy resource acquisition",
    "Stuart et al. (1999)":       "interorganizational endorsements new venture performance",
    "Spigel (2017)":              "relational organization entrepreneurial ecosystems",
    "Deephouse et al. (2017)":    "organizational legitimacy six key questions reputation",
    "Goffman (1959)":             "presentation of self impression management",
}
ANCRES_LACUNES = {
    "1": "sequential process new venture legitimation stages order audiences",
    "2": "optimal distinctiveness conformity differentiation startup legitimacy",
    "3": "resourcefulness bootstrapping resource constraints startup legitimacy",
    "4": "founder credibility transfer organizational legitimacy new venture",
    "5": "digital legitimacy decoupling social media impression management startup",
}

# ── SEUILS ───────────────────────────────────────────────────────────────────

SEUIL_BONNE_COUVERTURE = 0.20
SEUIL_LACUNE           = 0.08
SEUIL_SOURCES_PAR_DIMENSION = 2

# ── FORMAT DU CORPUS ─────────────────────────────────────────────────────────

COLONNES_CODAGE = ["N°", "Locuteur", "Verbatim", "Code", "Thème",
                   "Émotion", "Posture", "Intensité", "Confiance (%)", "Note"]

# ── RÉGLAGES DU CODAGE ───────────────────────────────────────────────────────

CHUNK_SEUIL         = 8000
CHUNK_TAILLE        = 7000
CHUNK_OVERLAP       = 300
MAX_VERBATIMS_COURT = 18
MAX_VERBATIMS_CHUNK = 3
MAX_VERBATIMS_TOTAL = 30

# ── RÉGLAGES DE L'ENRICHISSEMENT ─────────────────────────────────────────────

MAX_VIDEOS_PAR_CIBLE = 1
MAX_VIDEOS_TOTAL     = 6
LANGUES_TRANSCRIPT   = ["fr", "en", "es", "de", "it", "pt"]
