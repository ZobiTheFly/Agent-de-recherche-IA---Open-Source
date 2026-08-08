"""
Accès à l'API Claude — client unique, retry réseau, parsing JSON.
Tous les modules passent par ces fonctions : aucun appel API direct ailleurs.
"""

import os
import sys
import json
import time

import anthropic
from dotenv import load_dotenv
from rich.panel import Panel

import config
from orchestrator.ui import console

load_dotenv()
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
EXA_API_KEY       = os.environ.get("EXA_API_KEY", "")

_client = None


def verifier_cle():
    """Arrête le programme si la clé Anthropic est absente du .env."""
    if not ANTHROPIC_API_KEY:
        console.print(Panel("[bold red]ANTHROPIC_API_KEY manquante[/] dans le fichier .env",
                            border_style="red", title="❌ Erreur"))
        sys.exit(1)


def client():
    """Client Anthropic partagé (instancié une seule fois)."""
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def appeler_claude(system_prompt, user_prompt, model=None, max_tokens=4000):
    """Appel simple : retourne le texte de la réponse (ou un message d'erreur)."""
    model = model or config.MODELE_ANALYSE
    try:
        msg = client().messages.create(
            model=model, max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return msg.content[0].text.strip()
    except Exception as e:
        return f"[Erreur Claude : {e}]"


def _nettoyer_json(brut):
    return brut.strip().replace("```json", "").replace("```", "").strip()


def appeler_claude_json(system_prompt, user_prompt, model=None,
                        max_tokens=500, essais=3, defaut=None):
    """Appel avec réponse JSON attendue. Retry sur erreurs réseau (3 essais).
    Retourne le dict/list parsé, ou `defaut` en cas d'échec."""
    model = model or config.MODELE_RAPIDE
    for tentative in range(1, essais + 1):
        try:
            msg = client().messages.create(
                model=model, max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return json.loads(_nettoyer_json(msg.content[0].text))
        except json.JSONDecodeError:
            return defaut
        except Exception as e:
            transitoire = ("Connection" in str(e) or "timeout" in str(e).lower()
                           or "503" in str(e))
            if transitoire and tentative < essais:
                console.print(f"        [yellow]⚠ réseau (essai {tentative}/{essais}), "
                              f"nouvelle tentative dans 5s…[/]")
                time.sleep(5)
                continue
            return defaut
    return defaut
