"""
Détection lexicale pilotée par config.py : auteurs du cadre théorique,
axes de la grille analytique, dimensions dominantes, phases séquentielles.

Toutes les fonctions travaillent sur du texte brut (verbatim + note) et ne
contiennent aucune connaissance du sujet : celle-ci vit dans config.py.
"""

import config


def _nom_court(auteur):
    """'Zimmerman & Zeitz (2002)' → 'zimmerman' (clé de détection)."""
    return auteur.split("(")[0].strip().lower().replace(" &", "").split()[0]


def detecter_auteurs(texte, nb_concepts=5):
    """Auteurs du cadre théorique mentionnés ou évoqués dans un texte."""
    t = (texte or "").lower()
    trouves = []
    for auteur, data in config.CADRE_THEORIQUE.items():
        if _nom_court(auteur) in t or any(c.lower() in t for c in data["concepts"][:nb_concepts]):
            trouves.append(auteur)
    return trouves


def scorer_axes(texte):
    """Score de chaque catégorie de la grille analytique dans un texte."""
    t = (texte or "").lower()
    return {axe: {cat: sum(1 for m in mots if m in t) for cat, mots in cats.items()}
            for axe, cats in config.GRILLE.items()}


def detecter_dimension(texte, seuil=2):
    """Première dimension 'axe/categorie' atteignant le seuil de mots-clés."""
    t = (texte or "").lower()
    for axe, cats in config.GRILLE.items():
        for cat, mots in cats.items():
            if sum(1 for m in mots if m in t) >= seuil:
                return f"{axe}/{cat}"
    return None


def detecter_phase(texte):
    """Phase séquentielle dominante d'un texte (None si non configurées)."""
    phases = getattr(config, "PHASES_SEQUENTIELLES", {}) or {}
    if not phases:
        return None
    t = (texte or "").lower()
    scores = {phase: sum(1 for m in mots if m in t) for phase, mots in phases.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else list(phases)[min(1, len(phases) - 1)]
