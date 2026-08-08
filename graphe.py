"""
MODULE 9 — GRAPHE DE CONNAISSANCE + VISUALISATION RÉSEAU
Construit un graphe JSON des relations entre thèmes, auteurs, lacunes,
sources, entités du corpus et (si configurées) phases séquentielles.
Génère un HTML interactif (D3.js) visualisable dans tout navigateur.
Calcule aussi la centralité des nœuds et la courbe de saturation théorique.
"""

import re
import json
from datetime import datetime
from collections import Counter

from rich.panel import Panel
from rich.table import Table
from rich import box

import config
from orchestrator.ui import console, header_module, info, fichier_genere
from orchestrator.detection import detecter_auteurs, detecter_dimension, detecter_phase


# ── Métriques ────────────────────────────────────────────────────────────────

def _calculer_centralite(nodes, edges):
    """Degré de centralité : nb de liens entrants + sortants par nœud."""
    deg = {nid: 0 for nid in nodes}
    for e in edges:
        if e["source"] in deg:
            deg[e["source"]] += 1
        if e["target"] in deg:
            deg[e["target"]] += 1
    return deg


def _calculer_saturation(verbatims):
    """Courbe de saturation : nouveaux codes/thèmes par fichier successif."""
    fichiers = sorted(set(v["source_fichier"] for v in verbatims))
    vus_codes, vus_themes = set(), set()
    courbe = []
    for fich in fichiers:
        batch = [v for v in verbatims if v["source_fichier"] == fich]
        nv_codes = sum(1 for v in batch
                       if str(v.get("Code", "")) not in vus_codes and str(v.get("Code", "")))
        nv_themes = sum(1 for v in batch
                        if str(v.get("Thème", "")) not in vus_themes and str(v.get("Thème", "")))
        for v in batch:
            vus_codes.add(str(v.get("Code", "")))
            vus_themes.add(str(v.get("Thème", "")))
        gain = (nv_codes + nv_themes) / max(len(batch) * 2, 1)
        courbe.append({"fichier": fich, "nouveaux_codes": nv_codes,
                       "nouveaux_themes": nv_themes, "gain": round(gain, 3)})
    sature = len(courbe) >= 3 and all(c["gain"] < 0.1 for c in courbe[-3:])
    taux = round(1 - (courbe[-1]["gain"] if courbe else 1), 2)
    return {"courbe": courbe, "sature": sature, "taux_saturation": taux,
            "nb_fichiers": len(fichiers)}


# ── Construction du graphe ───────────────────────────────────────────────────

def _id_auteur(auteur):
    return f"auteur_{auteur.split('(')[0].strip().replace(' ', '_').replace('&', 'et')}"


def module_graphe(verbatims, sources):
    header_module("9", "Graphe de connaissance")

    if not verbatims:
        print("\n  ⚠️  Corpus vide — lance [2] d'abord.")
        return

    info(f"[bold]{len(verbatims)}[/] verbatims · [bold]{len(sources)}[/] sources · "
         f"[bold]{len(config.CADRE_THEORIQUE)}[/] auteurs")
    console.print()

    # ── Saturation ────────────────────────────────────────────────────────────
    sat = _calculer_saturation(verbatims)
    barre = "█" * int(sat["taux_saturation"] * 20) + "░" * (20 - int(sat["taux_saturation"] * 20))
    statut_sat = "[green]Saturé[/]" if sat["sature"] else "[yellow]En cours[/]"
    console.print(Panel(
        f"[bold]Saturation théorique[/] · {statut_sat}\n"
        f"[cyan]{barre}[/]  {int(sat['taux_saturation'] * 100)}%  sur {sat['nb_fichiers']} fichier(s)\n"
        + ("\n[dim]→ Les 3 dernières sources n'apportent plus de nouveaux codes. "
           "Le terrain est suffisant.[/]" if sat["sature"] else
           "\n[dim]→ Le corpus continue de produire de nouveaux thèmes. "
           "Sources supplémentaires recommandées.[/]"),
        border_style="green" if sat["sature"] else "yellow",
        box=box.ROUNDED, expand=False))
    console.print()

    nodes, edges = {}, []
    edge_id = [0]

    def ajouter_noeud(nid, label, type_, extra=None):
        if nid not in nodes:
            nodes[nid] = {"id": nid, "label": label[:60], "type": type_, **(extra or {})}

    def ajouter_lien(source, cible, relation):
        edges.append({"id": edge_id[0], "source": source, "target": cible, "relation": relation})
        edge_id[0] += 1

    # ── Nœuds auteurs / lacunes / entités ─────────────────────────────────────
    for auteur, data in config.CADRE_THEORIQUE.items():
        ajouter_noeud(_id_auteur(auteur), auteur.split("(")[0].strip(), "auteur",
                      {"contribution": data["contribution"][:80]})
    for k, lac in config.LACUNES_LITTERATURE.items():
        ajouter_noeud(f"lacune_{k}", f"Lacune {k}: {lac['intitule']}", "lacune")
    entites = sorted(set(v["source_entreprise"] for v in verbatims))
    for ent in entites:
        ajouter_noeud(f"ent_{ent}", ent.capitalize(), "entreprise")

    # ── Thèmes agrégés depuis les verbatims ───────────────────────────────────
    themes_cumules = {}
    for v in verbatims:
        theme = str(v.get("Thème", "") or "")
        texte = f"{v.get('Verbatim', '')} {v.get('Note', '')} {theme}"
        if theme and len(theme) > 3:
            tid = f"theme_{theme[:40].replace(' ', '_').replace('/', '_')}"
            if tid not in themes_cumules:
                themes_cumules[tid] = {"label": theme, "count": 0,
                                       "sources": set(), "auteurs": set()}
            themes_cumules[tid]["count"] += 1
            themes_cumules[tid]["sources"].add(v["source_entreprise"])

            for auteur in detecter_auteurs(texte, nb_concepts=4):
                themes_cumules[tid]["auteurs"].add(_id_auteur(auteur))

            dim = detecter_dimension(texte)
            if dim:
                dim_id = f"dim_{dim.replace('/', '_')}"
                ajouter_noeud(dim_id, dim.split("/")[-1].replace("_", " "), "dimension")
                ajouter_lien(tid, dim_id, "couvre")

            ajouter_lien(tid, f"ent_{v['source_entreprise']}", "observé_chez")

    for tid, data in themes_cumules.items():
        ajouter_noeud(tid, f"{data['label'][:45]} ({data['count']}×)", "theme",
                      {"count": data["count"]})
        for aid in data["auteurs"]:
            if aid in nodes:
                ajouter_lien(tid, aid, "illustre")

    # ── Sources bibliographiques ──────────────────────────────────────────────
    for s in sources:
        if s.get("label_claude") not in ("Incontournable", "Très pertinent"):
            continue
        sid = f"source_{s['titre'][:30].replace(' ', '_').replace('/', '_')}"
        ajouter_noeud(sid, s["titre"][:45], "source",
                      {"score": s.get("score_claude", ""), "label": s.get("label_claude", "")})
        ae = s.get("auteurs_enrichis", "")
        if ae and ae.lower() not in ("aucun", ""):
            for auteur in config.CADRE_THEORIQUE:
                nom = auteur.split("(")[0].strip().lower().split()[0]
                if nom in ae.lower():
                    aid = _id_auteur(auteur)
                    if aid in nodes:
                        ajouter_lien(sid, aid, "enrichit")
        m = re.match(r"\s*(?:lacune\s*)?(\d+)", s.get("lacune_adressee", "").lower())
        if m and f"lacune_{m.group(1)}" in nodes:
            ajouter_lien(sid, f"lacune_{m.group(1)}", "adresse")

    # ── Phases séquentielles (si configurées) ─────────────────────────────────
    phases = list(getattr(config, "PHASES_SEQUENTIELLES", {}) or {})
    if phases:
        for phase in phases:
            ajouter_noeud(f"phase_{phase}", phase.capitalize(), "phase")
        for i in range(len(phases) - 1):
            ajouter_lien(f"phase_{phases[i]}", f"phase_{phases[i + 1]}", "precede")
        for tid, tdata in themes_cumules.items():
            phase = detecter_phase(tdata["label"])
            if phase:
                ajouter_lien(tid, f"phase_{phase}", "se_produit_en")

    # ── Centralité ────────────────────────────────────────────────────────────
    centralite = _calculer_centralite(nodes, edges)
    for nid, deg in centralite.items():
        nodes[nid]["centralite"] = deg

    top5 = sorted(centralite.items(), key=lambda x: -x[1])[:5]
    tbl_c = Table(box=box.SIMPLE, show_header=True, padding=(0, 2))
    tbl_c.add_column("Rang", justify="center", width=4)
    tbl_c.add_column("Nœud", min_width=40)
    tbl_c.add_column("Type", width=12)
    tbl_c.add_column("Liens", justify="right", width=6)
    for rang, (nid, deg) in enumerate(top5, 1):
        n = nodes.get(nid, {})
        tbl_c.add_row(str(rang), n.get("label", "")[:45], n.get("type", ""), str(deg))
    console.print(Panel(tbl_c, title="[bold]Nœuds les plus centraux[/]",
                        border_style="bright_green", box=box.ROUNDED, expand=False))
    console.print()

    # ── Sauvegarde JSON + HTML ────────────────────────────────────────────────
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    graphe = {
        "meta": {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "nb_verbatims": len(verbatims), "nb_sources": len(sources),
            "nb_noeuds": len(nodes), "nb_liens": len(edges),
        },
        "nodes": list(nodes.values()),
        "edges": edges,
    }
    chemin_json = config.OUTPUT_DIR / "graphe_connaissance.json"
    with open(chemin_json, "w", encoding="utf-8") as f:
        json.dump(graphe, f, ensure_ascii=False, indent=2)

    print(f"\n  📊 Graphe construit : {len(nodes)} nœuds · {len(edges)} liens")
    types = Counter(n["type"] for n in nodes.values())
    for t, n in sorted(types.items(), key=lambda x: -x[1]):
        print(f"     {t:<15} {n} nœuds")

    print("\n  🌐 Génération de la visualisation réseau...")
    chemin_html = config.OUTPUT_DIR / "graphe_connaissance.html"
    _generer_html_graphe(graphe, chemin_html)
    fichier_genere("Visualisation réseau (ouvrir dans le navigateur)",
                   "outputs/graphe_connaissance.html")
    fichier_genere("Graphe (données brutes)", "outputs/graphe_connaissance.json")


# ── Génération HTML (D3.js, autonome, aucun serveur requis) ──────────────────

def _generer_html_graphe(graphe, chemin):
    couleurs = {
        "auteur":     "#6366f1",
        "lacune":     "#ef4444",
        "theme":      "#10b981",
        "source":     "#3b82f6",
        "entreprise": "#f59e0b",
        "dimension":  "#8b5cf6",
        "phase":      "#ec4899",
    }
    graphe_json = json.dumps(graphe, ensure_ascii=False)
    couleurs_json = json.dumps(couleurs)
    titre = f"{config.PROJECT_NAME} — Graphe de connaissance"

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>{titre}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          background: #0f1117; color: #e2e8f0; overflow: hidden; }}
  #header {{ position: fixed; top: 0; left: 0; right: 0; height: 52px;
             background: #1e2130; border-bottom: 1px solid #2d3748; z-index: 100;
             display: flex; align-items: center; padding: 0 20px; gap: 16px; }}
  #header h1 {{ font-size: 14px; font-weight: 600; }}
  #meta {{ font-size: 12px; color: #718096; }}
  #legend {{ display: flex; gap: 12px; margin-left: auto; }}
  .leg {{ display: flex; align-items: center; gap: 5px; font-size: 11px; cursor: pointer;
          user-select: none; }}
  .leg.off {{ opacity: .3; }}
  .leg-dot {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }}
  #tooltip {{ position: fixed; background: #1e2130; border: 1px solid #2d3748;
              border-radius: 8px; padding: 10px 14px; font-size: 12px; pointer-events: none;
              display: none; max-width: 280px; z-index: 200;
              box-shadow: 0 8px 24px rgba(0,0,0,.5); }}
  #tooltip .tt-type {{ font-size: 10px; text-transform: uppercase; letter-spacing: .05em;
                       color: #718096; margin-bottom: 4px; }}
  #tooltip .tt-label {{ font-weight: 600; margin-bottom: 4px; }}
  #tooltip .tt-detail {{ color: #a0aec0; font-size: 11px; line-height: 1.4; }}
  #controls {{ position: fixed; bottom: 20px; left: 20px; z-index: 100; display: flex; gap: 8px; }}
  .btn {{ background: #2d3748; border: 1px solid #4a5568; color: #e2e8f0; padding: 6px 12px;
          border-radius: 6px; cursor: pointer; font-size: 12px; }}
  .btn:hover {{ background: #4a5568; }}
  #search {{ position: fixed; top: 62px; right: 20px; z-index: 100;
             background: #1e2130; border: 1px solid #2d3748; color: #e2e8f0;
             padding: 6px 12px; border-radius: 6px; font-size: 12px; width: 200px; }}
  #search::placeholder {{ color: #718096; }}
  svg {{ width: 100vw; height: 100vh; margin-top: 52px; cursor: grab; }}
  svg:active {{ cursor: grabbing; }}
  .node {{ cursor: pointer; }}
  .node circle {{ stroke-width: 1.5; transition: r .15s; }}
  .node:hover circle {{ stroke-width: 3; }}
  .node text {{ font-size: 10px; fill: #e2e8f0; pointer-events: none;
                text-shadow: 0 1px 3px #0f1117; }}
  .link {{ stroke-opacity: 0.35; stroke-width: 1; }}
  .link.highlighted {{ stroke-opacity: 0.9; stroke-width: 2; }}
  .dimmed {{ opacity: 0.08; }}
</style>
</head>
<body>
<div id="header">
  <h1>{titre}</h1>
  <span id="meta"></span>
  <div id="legend"></div>
</div>
<input id="search" placeholder="Rechercher un nœud…" />
<div id="tooltip">
  <div class="tt-type" id="tt-type"></div>
  <div class="tt-label" id="tt-label"></div>
  <div class="tt-detail" id="tt-detail"></div>
</div>
<div id="controls">
  <button class="btn" onclick="resetZoom()">Recentrer</button>
  <button class="btn" onclick="toggleLabels()">Étiquettes</button>
</div>
<svg id="graph"></svg>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js"></script>
<script>
const DATA = {graphe_json};
const COLORS = {couleurs_json};
const nodes = DATA.nodes, edges = DATA.edges;
let showLabels = true;

document.getElementById('meta').textContent =
  DATA.meta.nb_noeuds + ' nœuds · ' + DATA.meta.nb_liens + ' liens · ' + DATA.meta.date;

// Légende cliquable (filtre par type)
const activeTypes = new Set(nodes.map(n => n.type));
const legend = document.getElementById('legend');
[...new Set(nodes.map(n => n.type))].forEach(t => {{
  const el = document.createElement('div');
  el.className = 'leg';
  el.innerHTML = '<span class="leg-dot" style="background:' + (COLORS[t] || '#888') + '"></span>' + t;
  el.onclick = () => {{
    if (activeTypes.has(t)) activeTypes.delete(t); else activeTypes.add(t);
    el.classList.toggle('off');
    updateVisibility();
  }};
  legend.appendChild(el);
}});

const svg = d3.select('#graph');
const W = window.innerWidth, H = window.innerHeight - 52;
const g = svg.append('g');
const zoom = d3.zoom().scaleExtent([.15, 4]).on('zoom', e => g.attr('transform', e.transform));
svg.call(zoom);

const sim = d3.forceSimulation(nodes)
  .force('link', d3.forceLink(edges).id(d => d.id).distance(d => {{
    const types = [d.source.type, d.target.type];
    if (types.includes('auteur') && types.includes('theme')) return 90;
    if (types.includes('lacune')) return 120;
    return 70;
  }}))
  .force('charge', d3.forceManyBody().strength(d => d.type === 'theme' ? -180 : -120))
  .force('center', d3.forceCenter(W / 2, H / 2))
  .force('collide', d3.forceCollide(28));

const link = g.append('g').selectAll('line').data(edges).enter().append('line')
  .attr('class', 'link')
  .attr('stroke', d => {{
    const rel = d.relation;
    if (rel === 'illustre') return '#6366f1';
    if (rel === 'adresse')  return '#ef4444';
    if (rel === 'enrichit') return '#3b82f6';
    if (rel === 'couvre')   return '#8b5cf6';
    if (rel === 'precede')  return '#ec4899';
    return '#4a5568';
  }});

const node = g.append('g').selectAll('.node').data(nodes).enter().append('g')
  .attr('class', 'node')
  .call(d3.drag()
    .on('start', (e, d) => {{ if (!e.active) sim.alphaTarget(.3).restart(); d.fx = d.x; d.fy = d.y; }})
    .on('drag',  (e, d) => {{ d.fx = e.x; d.fy = e.y; }})
    .on('end',   (e, d) => {{ if (!e.active) sim.alphaTarget(0); d.fx = null; d.fy = null; }}));

node.append('circle')
  .attr('r', d => d.type === 'auteur' ? 16 : d.type === 'lacune' ? 14 :
                   d.type === 'entreprise' ? 12 : d.count ? Math.min(5 + d.count * 1.2, 18) : 8)
  .attr('fill', d => COLORS[d.type] || '#888')
  .attr('stroke', d => d3.color(COLORS[d.type] || '#888').brighter(.8));

const labels = node.append('text')
  .attr('dy', d => (d.type === 'auteur' ? 20 : 14))
  .attr('text-anchor', 'middle')
  .text(d => d.label);

// Tooltip + mise en évidence des voisins
const tt = document.getElementById('tooltip');
node.on('mouseover', (e, d) => {{
  document.getElementById('tt-type').textContent = d.type;
  document.getElementById('tt-label').textContent = d.label;
  document.getElementById('tt-detail').textContent =
    (d.count ? d.count + ' verbatim(s) ' : '') + (d.contribution || '');
  tt.style.display = 'block';
  const voisins = new Set([d.id]);
  edges.forEach(l => {{
    if (l.source.id === d.id) voisins.add(l.target.id);
    if (l.target.id === d.id) voisins.add(l.source.id);
  }});
  node.classed('dimmed', n => !voisins.has(n.id));
  link.classed('highlighted', l => l.source.id === d.id || l.target.id === d.id);
  link.classed('dimmed', l => l.source.id !== d.id && l.target.id !== d.id);
}})
.on('mousemove', e => {{
  tt.style.left = (e.clientX + 14) + 'px';
  tt.style.top  = (e.clientY - 10) + 'px';
}})
.on('mouseout', () => {{
  tt.style.display = 'none';
  node.classed('dimmed', false);
  link.classed('highlighted', false).classed('dimmed', false);
}});

sim.on('tick', () => {{
  link.attr('x1', d => d.source.x).attr('y1', d => d.source.y)
      .attr('x2', d => d.target.x).attr('y2', d => d.target.y);
  node.attr('transform', d => `translate(${{d.x}},${{d.y}})`);
}});

function updateVisibility() {{
  node.style('display', d => activeTypes.has(d.type) ? null : 'none');
  link.style('display', d => activeTypes.has(d.source.type) && activeTypes.has(d.target.type) ? null : 'none');
}}
function resetZoom() {{ svg.transition().duration(500).call(zoom.transform, d3.zoomIdentity); }}
function toggleLabels() {{
  showLabels = !showLabels;
  labels.style('display', showLabels ? null : 'none');
}}

document.getElementById('search').addEventListener('input', function() {{
  const q = this.value.toLowerCase();
  node.classed('dimmed', d => q.length > 1 && !d.label.toLowerCase().includes(q));
  link.classed('dimmed', q.length > 1);
}});
</script>
</body>
</html>"""

    with open(chemin, "w", encoding="utf-8") as f:
        f.write(html)
