"""
Orchestrateur de recherche qualitative — point d'entrée
========================================================

Lance le menu interactif et délègue chaque choix au module correspondant.
Toute la configuration (sujet, cadre théorique, grille, chemins, prompts)
vit dans config.py : ce fichier et le paquet orchestrator/ n'ont jamais
besoin d'être modifiés pour changer de sujet de recherche.

Usage :  python main.py
"""

from rich.panel import Panel
from rich import box

import config
from orchestrator.ui import console, banner, menu, warn
from orchestrator.llm import verifier_cle
from orchestrator.data_io import charger_verbatims, charger_sources

from orchestrator.modules.codage import module_codage_transcripts
from orchestrator.modules.biblio import module_evaluation_biblio
from orchestrator.modules.triangulation import module_triangulation
from orchestrator.modules.lacunes import module_lacunes
from orchestrator.modules.verification import module_verification
from orchestrator.modules.enrichissement import module_enrichissement
from orchestrator.modules.synthese import module_synthese
from orchestrator.modules.graphe import module_graphe


def main():
    verifier_cle()
    config.OUTPUT_DIR.mkdir(exist_ok=True)

    banner()
    console.print("  [dim]Chargement des données…[/]")
    verbatims = charger_verbatims()
    sources   = charger_sources()

    while True:
        choix = menu()
        try:
            if   choix == "2": module_codage_transcripts()
            elif choix == "3": module_evaluation_biblio()
            elif choix == "4": module_triangulation(verbatims, sources)
            elif choix == "5": module_lacunes(verbatims)
            elif choix == "6": module_verification(sources)
            elif choix == "7": sources = module_enrichissement(sources)
            elif choix == "8": module_synthese(verbatims, sources)
            elif choix == "9": module_graphe(verbatims, sources)
            elif choix == "A":
                module_triangulation(verbatims, sources)
                module_lacunes(verbatims)
                module_verification(sources)
                module_synthese(verbatims, sources)
                module_graphe(verbatims, sources)
                console.print()
                console.print(Panel("[bold green]Rapport complet généré dans outputs/[/]",
                                    border_style="green", box=box.ROUNDED, expand=False))
            elif choix == "0":
                console.print("\n  [cyan]À bientôt.[/]\n")
                break
            else:
                warn(f"Choix invalide : [bold]{choix}[/]")
        except KeyboardInterrupt:
            console.print("\n  [yellow]⚠  Module interrompu — retour au menu.[/]\n")
        except Exception as e:
            console.print(f"\n  [red]✗  Erreur dans le module : {e}[/]\n")


if __name__ == "__main__":
    main()
