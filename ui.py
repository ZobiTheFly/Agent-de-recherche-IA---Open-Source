"""
Affichage terminal (Rich) — centralisé pour tout l'orchestrateur.
Aucune logique métier ici : uniquement de la présentation.
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.rule import Rule
from rich import box

import config

console = Console()

# Une couleur d'accent par module, réutilisée dans le menu et les en-têtes
PALETTE = {
    "2": "magenta", "3": "blue", "4": "cyan", "5": "yellow",
    "6": "green", "7": "bright_magenta", "8": "bright_cyan", "9": "bright_green",
}


def header_module(num, titre):
    """En-tête visuel cohérent pour chaque module."""
    couleur = PALETTE.get(num, "cyan")
    console.print()
    console.print(Rule(f"[bold {couleur}] MODULE {num}  ·  {titre} [/]", style=couleur))
    console.print()


def ok(msg):       console.print(f"  [bold green]✓[/]  {msg}")
def warn(msg):     console.print(f"  [bold yellow]⚠[/]  {msg}")
def info(msg):     console.print(f"  [bold cyan]→[/]  {msg}")
def etape(msg):    console.print(f"  [dim]·[/]  [dim]{msg}[/]")
def titre_ia(msg): console.print(f"  [bold magenta]✦[/]  [italic]{msg}[/]")


def corpus_vide():
    console.print(Panel(
        "[yellow]Corpus vide.[/]  Lance [bold cyan]\\[2][/] pour coder des transcripts, "
        "ou [bold bright_magenta]\\[7][/] pour enrichir automatiquement.",
        border_style="yellow", box=box.ROUNDED, padding=(0, 2)))


def fichier_genere(label, chemin):
    """Ligne standardisée pour annoncer un fichier produit."""
    console.print(f"  [green]✓[/]  {label} [dim]→[/] [cyan]{chemin}[/]")


def banner():
    """Bannière d'accueil, construite depuis config.py."""
    console.print()
    console.print(Panel(
        f"[bold cyan]{config.PROJECT_NAME}[/]\n"
        f"[dim]{config.PROJECT_SUBTITLE}[/]\n"
        f"[dim]{config.PROJECT_CONTEXT}[/]",
        box=box.DOUBLE, border_style="cyan", padding=(1, 6), expand=False))


def menu():
    """Affiche le menu groupé et retourne le choix de l'utilisateur."""
    t = Table(box=box.SIMPLE_HEAD, show_header=False, padding=(0, 2), expand=False)
    t.add_column("clé", justify="center", width=4)
    t.add_column("module", min_width=30)
    t.add_column("desc", style="dim")

    t.add_row("", "[bold]DONNÉES[/]  [dim]— alimenter le corpus[/]", "")
    t.add_row("[bold magenta]2[/]", "Codage de transcripts", ".txt  →  Excel dans corpus/")
    t.add_row("[bold blue]3[/]", "Évaluation bibliographique", "biblio/*.txt  →  sources_codees.csv")
    t.add_row("[bold bright_magenta]7[/]", "Enrichissement documentaire", "cherche vidéos + articles")
    t.add_row("", "", "")
    t.add_row("", "[bold]ANALYSE[/]  [dim]— exploiter le corpus[/]", "")
    t.add_row("[bold cyan]4[/]", "Triangulation", "verbatims ↔ cadre théorique")
    t.add_row("[bold yellow]5[/]", "Détection des lacunes", "heatmap de couverture + biais")
    t.add_row("[bold green]6[/]", "Vérification des sources", "fiabilité + format citation")
    t.add_row("[bold bright_cyan]8[/]", "Synthèse longitudinale", "plan de partie empirique")
    t.add_row("", "", "")
    t.add_row("", "[bold]VISUALISATION[/]", "")
    t.add_row("[bold bright_green]9[/]", "Graphe de connaissance", "réseau interactif (HTML)")
    t.add_row("", "", "")
    t.add_row("[bold white]A[/]", "Tout lancer", "rapport analytique complet")
    t.add_row("[bold red]0[/]", "Quitter", "")

    console.print(t)
    return console.input("\n  [bold]Ton choix[/] [dim]›[/] ").strip().upper()
