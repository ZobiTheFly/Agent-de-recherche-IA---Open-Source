# 🧭 Orchestrateur de recherche qualitative — Légitimité organisationnelle des startups

> Un assistant de recherche automatisé qui aide à analyser comment les jeunes startups
> se font accepter par les investisseurs, les clients, les partenaires et les talents
> quand elles n'ont encore ni réputation ni historique.

**Cadre** : mémoire de recherche en Master (sciences de gestion), 2025-2026.
**Statut** : projet en cours de développement — le pipeline est fonctionnel mais les
analyses sont encore en phase d'itération et d'amélioration.

---

## 🗺️ Sommaire

1. [En une phrase, pour un lecteur non technique](#-en-une-phrase-pour-un-lecteur-non-technique)
2. [Le problème de recherche](#-le-problème-de-recherche)
3. [Vue d'ensemble du système](#-vue-densemble-du-système)
4. [Les briques de données](#-les-briques-de-données)
5. [Le cerveau du système : `config.py`](#-le-cerveau-du-système-configpy)
6. [Les 9 modules en détail](#-les-9-modules-en-détail)
7. [Un exemple de workflow](#-un-exemple-de-workflow)
8. [Installation](#-installation)
9. [Arborescence du projet](#-arborescence-du-projet)
10. [🔧 Adapter cet outil à votre propre recherche](#-adapter-cet-outil-à-votre-propre-recherche)
11. [Coûts d'utilisation](#-coûts-dutilisation)
12. [Limites et posture méthodologique](#-limites-et-posture-méthodologique)
13. [Note sur l'usage de l'IA](#-note-sur-lusage-de-lia)
14. [Licence](#-licence)

---

## 🎯 En une phrase, pour un lecteur non technique

Ce projet est un **programme informatique** (on l'appelle "orchestrateur" parce qu'il pilote
plusieurs tâches automatisées, un peu comme un chef d'orchestre) qui lit des centaines de
témoignages de fondateurs de startups, les compare à un cadre théorique académique, repère
ce qui manque dans les données, et aide à transformer tout ça en matière première
exploitable pour un mémoire de recherche.

Il ne "pense" pas à la place du chercheur : il **range, croise, mesure et signale**. C'est
un outil d'organisation et d'accélération, pas un rédacteur.

Une image simple : imaginez une table de travail couverte de centaines de post-it (chaque
citation de fondateur), un grand tableau théorique au mur (les concepts académiques), et un
assistant qui, en quelques secondes, va coller chaque post-it au bon endroit du tableau, vous
dire quelles zones du tableau sont vides, et vous proposer d'aller chercher de nouveaux
post-it pour les combler. C'est exactement ce que fait ce programme, en version numérique.

---

## 📚 Le problème de recherche

Le mémoire cherche à répondre à la question suivante :

> *Par quels mécanismes séquentiels les startups en phase de lancement construisent-elles
> leur légitimité organisationnelle, à travers la mobilisation de ressources immatérielles,
> auprès de parties prenantes aux logiques institutionnelles distinctes ?*

En clair : **comment une jeune entreprise, qui n'a ni argent ni réputation au départ,
parvient-elle à convaincre quatre publics très différents (investisseurs, clients B2B,
partenaires institutionnels, talents) qu'elle est sérieuse et digne de confiance — et
dans quel ordre ?**

Pour répondre à cette question, deux ingrédients sont nécessaires :

- **Une théorie** : des concepts académiques établis (la "légitimité organisationnelle" de
  Suchman, la "liability of newness" de Stinchcombe, etc.) qui donnent un vocabulaire précis.
- **Des preuves empiriques** : des extraits de discours réels de fondateurs, où l'on observe
  ces mécanismes se manifester concrètement.

L'orchestrateur sert de pont entre les deux : il aide à faire dialoguer la théorie et le
terrain.

---

## 🏗️ Vue d'ensemble du système

Le système fonctionne en trois grandes étapes : **on nourrit** le système avec des données
brutes, **on les transforme** en données structurées et exploitables, puis **on les
analyse** selon plusieurs angles complémentaires.

```mermaid
flowchart LR
    subgraph ENTREE["📥 1. MATIÈRE PREMIÈRE"]
        A1["🎥 Vidéos YouTube<br/>(interviews fondateurs)"]
        A2["📄 Articles académiques"]
        A3["🎙️ Entretiens primaires"]
    end

    subgraph TRANSFORMATION["⚙️ 2. TRANSFORMATION"]
        B1["Module 7<br/>Recherche & téléchargement"]
        B2["Module 2<br/>Codage IA des verbatims"]
        B3["Module 3<br/>Évaluation biblio IA"]
    end

    subgraph DONNEES["🗄️ 3. DONNÉES STRUCTURÉES"]
        C1["corpus/*.xlsx<br/>Verbatims codés"]
        C2["sources_codees.csv<br/>Bibliographie évaluée"]
        C3["config.py<br/>Cadre théorique"]
    end

    subgraph ANALYSE["🔬 4. ANALYSES"]
        D1["Module 4 — Triangulation"]
        D2["Module 5 — Lacunes & biais"]
        D3["Module 6 — Vérif. sources"]
        D4["Module 8 — Synthèse"]
        D5["Module 9 — Graphe"]
    end

    A1 --> B1 --> B2
    A3 --> B2
    A2 --> B3
    B2 --> C1
    B3 --> C2
    C1 & C2 & C3 --> D1 & D2 & D3 & D4 & D5
```

**Idée à retenir** : tout part de matière première brute (vidéos, articles, entretiens),
passe par une étape de "mise en forme intelligente" assistée par IA, atterrit dans deux
grands fichiers de données (le corpus de verbatims et la bibliographie), puis est analysée
sous cinq angles différents, chacun éclairant une facette du travail empirique.

---

## 🧩 Les briques de données

Avant de détailler les modules, il faut comprendre les trois objets que l'orchestrateur
manipule en permanence.

### 1. Le verbatim

Un **verbatim** est une citation extraite d'un entretien, associée à des métadonnées qui
la rendent exploitable analytiquement. Chaque ligne du corpus suit ce format :

| Champ | Exemple | Rôle |
|---|---|---|
| Locuteur | Fondateur | Qui parle |
| Verbatim | *"Personne ne croyait qu'on y arriverait"* | La citation brute |
| Code | légitimité_initiale | Étiquette analytique courte |
| Thème | Illégitimité perçue | Regroupement thématique |
| Émotion | frustration | Tonalité du propos |
| Posture | nuancé | Distance du locuteur vis-à-vis de son propos |
| Intensité | 4/5 | Force du signal |
| Confiance | 87% | Fiabilité de l'interprétation par l'IA |
| Note | *Liability of newness (Stinchcombe, 1965)...* | Lien avec la théorie |

Le corpus actuel rassemble plusieurs centaines de verbatims issus d'interviews publiques de
fondateurs de startups françaises et internationales.

### 2. La source bibliographique

Un article ou ouvrage académique, évalué par l'IA sur sa pertinence pour la problématique
(score de 1 à 10, label allant de *Incontournable* à *Hors sujet*), puis vérifié et mis au
format de citation académique standard (auteur, année, titre, revue).

### 3. Le cadre théorique

Une structure fixe qui définit **ce qu'on cherche** : les types de légitimité (au sens de
Suchman), les quatre parties prenantes, les ressources immatérielles mobilisées, et les
zones que la littérature existante n'a pas encore couvertes. C'est ce cadre qui sert de
grille de lecture à toutes les analyses automatisées.

```mermaid
flowchart TD
    subgraph GRILLE["Grille analytique à 3 axes (config.py)"]
        direction LR
        L["Types de légitimité<br/>(Suchman, 1995)<br/>━━━━━━━━<br/>Pragmatique<br/>Normative<br/>Cognitive"]
        P["Parties prenantes<br/>━━━━━━━━<br/>Investisseurs<br/>Clients B2B<br/>Partenaires institutionnels<br/>Talents"]
        R["Ressources immatérielles<br/>━━━━━━━━<br/>Capital social<br/>Signaux<br/>Récit narratif<br/>Visibilité numérique"]
    end
    L -.croisé avec.- P -.croisé avec.- R
```

---

## 🧠 Le cerveau du système : `config.py`

`config.py` est le seul fichier que le chercheur doit modifier lui-même : il n'y a aucun
code à toucher, seulement des listes et du texte à ajuster. C'est ce fichier qui "apprend"
à l'IA quel est le cadre théorique du mémoire.

Il contient :

- **14 auteurs académiques** (Suchman, Stinchcombe, Zimmerman & Zeitz, Tornikoski & Newbert,
  Fisher, DiMaggio & Powell, Zuckerman, Spence, Lounsbury & Glynn, Stuart et al., Spigel,
  Deephouse et al., Goffman...), chacun avec ses concepts clés et les lacunes qu'il adresse.
- **La grille analytique à 3 axes** décrite ci-dessus.
- **5 lacunes de littérature identifiées**, avec des mots-clés associés pour les repérer
  automatiquement dans le corpus :
  1. Perspective séquentielle (dans quel ordre les audiences sont convaincues)
  2. Tension conformité / différenciation
  3. Conditions de ressources contraintes (bricolage, bootstrap)
  4. Transfert crédibilité individuelle → légitimité organisationnelle
  5. Découplage visibilité numérique / légitimité substantielle
- **Des seuils numériques** qui définissent, par exemple, à partir de quel pourcentage une
  dimension est considérée comme "bien couverte" ou comme "une lacune".

Modifier ce fichier — ajouter un auteur, changer un seuil, reformuler une lacune — recadre
instantanément toutes les analyses, sans qu'il soit nécessaire de toucher au reste du
programme. C'est aussi la clé pour adapter l'outil à un tout autre sujet de recherche
(voir la [section dédiée](#-adapter-cet-outil-à-votre-propre-recherche)).

---

## ⚙️ Les 9 modules en détail

L'orchestrateur se pilote depuis un menu en ligne de commande. Les modules se répartissent
en trois familles : **alimenter les données**, **les analyser**, et **les visualiser**.

```mermaid
flowchart TD
    subgraph DONNEES["📥 DONNÉES — alimenter le corpus"]
        M2["[2] Codage de transcripts"]
        M3["[3] Évaluation bibliographique"]
        M7["[7] Enrichissement documentaire"]
    end
    subgraph ANALYSE["🔬 ANALYSE — exploiter le corpus"]
        M4["[4] Triangulation"]
        M5["[5] Détection des lacunes"]
        M6["[6] Vérification des sources"]
        M8["[8] Synthèse longitudinale"]
    end
    subgraph VISU["📊 VISUALISATION"]
        M9["[9] Graphe de connaissance"]
    end
    M7 -->|"vidéos trouvées"| M2
    M2 -->|"verbatims codés"| M4
    M3 -->|"sources évaluées"| M6
    M4 --> M8
    M5 --> M8
    M6 --> M8
    M4 --> M9
    M5 --> M9
```

---

### `[2]` Codage de transcripts — *transformer du texte brut en données analytiques*

**À quoi ça sert** : c'est le module qui transforme une transcription brute (souvent
plusieurs milliers de mots, en vrac) en tableau structuré de verbatims prêts à l'analyse.

**Comment ça marche** : le module lit les fichiers `.txt` du dossier `transcripts/`, envoie
le texte à Claude avec pour instruction de repérer les passages pertinents pour la question
de recherche, et de les coder selon les axes de la grille analytique (locuteur, thème,
émotion, posture, intensité, confiance, code, note théorique). Pour les très longs
transcripts, le texte est automatiquement découpé en morceaux traités séparément puis
recollés, avec une barre de progression.

**Entrée** → `transcripts/*.txt` · **Sortie** → un fichier Excel par transcript dans `corpus/`

---

### `[3]` Évaluation bibliographique — *trier ce qui vaut le coup d'être lu*

**À quoi ça sert** : face à un article académique trouvé sur le web, il faut décider s'il
mérite une place dans la bibliographie du mémoire. Ce module automatise ce premier tri.

**Comment ça marche** : chaque article `.txt` du dossier `biblio/` est envoyé à Claude, qui
évalue sa pertinence par rapport à la problématique (score de 1 à 10) et lui attribue un
label (*Incontournable*, *Très pertinent*, *Pertinent*, *Périphérique*, *Hors sujet*).
Trois modes sont proposés : évaluer uniquement les nouveaux articles, choisir une sélection
manuelle, ou tout reconstruire depuis zéro (avec sauvegarde automatique de l'ancienne
version).

**Entrée** → `biblio/*.txt` · **Sortie** → `sources_codees.csv` (bibliographie évaluée)

---

### `[4]` Triangulation — *faire dialoguer le terrain et la théorie*

**À quoi ça sert** : vérifier que chaque concept théorique trouve un écho dans les données
de terrain, et inversement que chaque observation de terrain peut être rattachée à un
concept. C'est le cœur de la démonstration scientifique : sans triangulation, théorie et
empirie restent deux mondes parallèles.

**Comment ça marche** : le module croise automatiquement les verbatims avec les auteurs du
cadre théorique (via une détection de mots-clés puis une analyse qualitative par IA), et
identifie trois catégories : les auteurs bien illustrés par le terrain, les auteurs
"orphelins" (peu ou pas d'écho empirique), et les verbatims qui ne se rattachent à aucune
théorie existante — souvent les plus intéressants, car ils signalent un phénomène non
encore théorisé.

---

### `[5]` Détection des lacunes et biais — *voir ce qui manque*

**À quoi ça sert** : un corpus de recherche n'est jamais complet. Ce module rend visibles,
sous forme de jauges dans le terminal, les zones sous-documentées de la grille analytique —
et alerte sur les biais méthodologiques du corpus.

**Comment ça marche** : pour chaque case de la grille (type de légitimité × partie
prenante × ressource immatérielle), le module calcule le pourcentage de verbatims qui s'y
rattachent, et signale les cases sous les seuils configurés comme lacunes. Le module
documente aussi explicitement le **biais de survivance** (le corpus provient d'entreprises
qui ont réussi). Enfin, Claude génère des recommandations concrètes de questions à poser en
entretien primaire pour combler chaque lacune identifiée.

---

### `[6]` Vérification des sources — *garantir la rigueur académique*

**À quoi ça sert** : s'assurer qu'aucune référence bibliographique n'est inventée ou mal
citée, et produire les références au format de citation académique exigé par
l'établissement, prêtes à copier-coller dans le mémoire.

**Comment ça marche** : chaque source jugée *Incontournable* ou *Très pertinente* par le
module 3 est revérifiée par Claude, qui évalue sa fiabilité (*Haute*, *Moyenne*, *Faible*,
*Invérifiable*) et reformate la citation au standard voulu.

---

### `[7]` Enrichissement documentaire — *aller chercher ce qui manque*

**À quoi ça sert** : une fois les lacunes identifiées (module 5), ce module part
automatiquement à la recherche de nouvelles vidéos d'interviews et de nouveaux articles
académiques ciblant précisément ces zones manquantes.

**Comment ça marche** : le module croise les lacunes documentaires du corpus avec le cadre
théorique, formule des requêtes de recherche ciblées, les envoie à l'API Exa.ai (moteur de
recherche pensé pour l'IA), télécharge automatiquement les sous-titres des vidéos YouTube
pertinentes trouvées, et les dépose dans `transcripts/` — prêts à être codés par le
module 2. Pour les articles académiques, les nouvelles sources sont évaluées par la même
méthode que le module 3 puis intégrées à `sources_codees.csv`.

---

### `[8]` Synthèse longitudinale — *préparer la rédaction*

**À quoi ça sert** : agréger l'ensemble des analyses précédentes en un plan structuré,
utilisable comme point de départ pour organiser la partie empirique du mémoire.

**Comment ça marche** : le module agrège les thèmes émergents les plus fréquents, la
répartition du corpus par entreprise, les sources incontournables, et un échantillon
représentatif de verbatims, puis demande à Claude de proposer une structuration en parties
et sous-parties.

---

### `[9]` Graphe de connaissance — *voir toutes les données d'un coup d'œil*

**À quoi ça sert** : c'est le seul module qui produit un résultat *visuel et interactif*.
Il permet de voir comment tout le corpus s'articule : quels thèmes sont liés à quels
auteurs, quelles entreprises couvrent quelles lacunes, et où se trouvent les mécanismes les
plus "centraux".

**Comment ça marche** : le module construit un réseau où chaque verbatim, thème, auteur,
source, entreprise et lacune devient un point (nœud), relié aux autres par des liens. Il
calcule aussi :
- les **phases séquentielles** du parcours d'une startup (idéation → lancement →
  validation → croissance),
- les **scores de centralité** (plus un nœud a de connexions, plus le mécanisme qu'il
  représente semble récurrent),
- une **courbe de saturation théorique** (à quel point chaque axe de la grille a été
  "rempli" par les données — utile pour savoir quand la collecte peut s'arrêter sur un axe
  donné).

Le résultat est un fichier HTML interactif à ouvrir dans n'importe quel navigateur :
survol pour explorer les connexions, clic sur la légende pour filtrer par type de nœud,
barre de recherche, zoom, déplacement des nœuds à la souris.

---

### `[A]` Tout lancer

Exécute d'affilée les modules 4, 5, 6, 8 et 9 en une seule commande.

---

## 🔄 Un exemple de workflow

Scénario type : une dimension de la grille est identifiée comme sous-documentée et on veut
la renforcer.

```mermaid
sequenceDiagram
    participant U as 👤 Chercheur
    participant O as 🖥️ Orchestrateur
    participant C as 🤖 Claude
    participant E as 🌐 Exa.ai / YouTube

    U->>O: [5] Détection des lacunes
    O->>C: Analyse la couverture du corpus
    C-->>O: Dimension X sous le seuil → lacune
    O-->>U: Jauges + questions d'entretien suggérées

    U->>O: [7] Enrichissement documentaire
    O->>E: Recherche vidéos ciblées sur la dimension X
    E-->>O: Vidéo trouvée + sous-titres
    O-->>U: Nouveau .txt déposé dans transcripts/

    U->>O: [2] Codage de transcripts
    O->>C: Code le transcript en verbatims structurés
    C-->>O: Tableau de verbatims (JSON)
    O-->>U: Nouveau .xlsx déposé dans corpus/

    U->>O: [9] Graphe de connaissance
    O->>O: Recalcule le réseau complet
    O-->>U: Graphe HTML mis à jour
```

**Étape par étape en langage courant :**

1. **On regarde ce qui manque** (module 5) : le système signale les dimensions de la grille
   sous le seuil de couverture.
2. **On va chercher de la matière** (module 7) : le système cherche automatiquement des
   vidéos pertinentes sur YouTube et en télécharge les sous-titres.
3. **On transforme cette matière en données exploitables** (module 2) : le texte brut est
   codé automatiquement en verbatims structurés.
4. **On remet à jour la vue d'ensemble** (module 9) : le graphe de connaissance intègre les
   nouvelles données.

La boucle peut être répétée jusqu'à atteindre la saturation théorique sur les axes visés.

---

## 💻 Installation

### Prérequis (à avoir avant de commencer)

- Python 3.11 ou plus récent (Anaconda est recommandé pour les non-initiés)
- Un compte Anthropic avec accès à l'API Claude
- Un compte Exa.ai (l'offre gratuite suffit — 1 000 requêtes/mois)

### Étapes

```bash
# 1. Récupérer le projet
git clone https://github.com/<compte>/<nom-du-repo>.git
cd <nom-du-repo>

# 2. Installer les dépendances Python
pip install -r requirements.txt

# 3. Créer le fichier de clés API (.env)
# ⚠️ Ne pas utiliser TextEdit sur Mac : ça corrompt le fichier en RTF.
printf 'ANTHROPIC_API_KEY=sk-ant-xxxx\nEXA_API_KEY=exa-xxxx\n' > .env

# 4. Créer les dossiers de travail
mkdir -p corpus transcripts biblio outputs

# 5. Lancer le programme (le menu interactif s'affiche)
python main.py
```

### Dépendances techniques

| Package | À quoi il sert |
|---|---|
| `anthropic` | Communique avec l'IA Claude (analyse et vérification) |
| `openpyxl` | Lit et écrit les fichiers Excel du corpus |
| `python-dotenv` | Charge les clés API de façon sécurisée |
| `exa-py` | Moteur de recherche pour trouver de nouvelles sources (module 7) |
| `youtube-transcript-api` | Télécharge les sous-titres des vidéos YouTube |
| `rich` | Affiche une interface colorée et lisible dans le terminal |

---

## 🗂️ Arborescence du projet

```
orchestrateur-recherche/
│
├── main.py                     ← Point d'entrée : menu et boucle principale
├── config.py                   ← LE fichier à adapter : sujet, cadre, grille, seuils
├── requirements.txt            ← Dépendances Python
├── .env                        ← Clés API (jamais commité, voir .env.example)
├── sources_codees.csv          ← Bibliographie évaluée (généré)
│
├── orchestrator/               ← Le moteur (aucune modification nécessaire)
│   ├── ui.py                   ← Affichage terminal (Rich) : bannière, menu, styles
│   ├── llm.py                  ← Accès à l'API Claude : client, retry, parsing JSON
│   ├── data_io.py              ← Chargement corpus/sources, transcripts, rapports
│   ├── detection.py            ← Détection lexicale pilotée par config.py
│   └── modules/
│       ├── codage.py           ← [2] Codage de transcripts
│       ├── biblio.py           ← [3] Évaluation bibliographique
│       ├── triangulation.py    ← [4] Triangulation corpus / théorie
│       ├── lacunes.py          ← [5] Détection des lacunes et biais
│       ├── verification.py     ← [6] Vérification et formatage des sources
│       ├── enrichissement.py   ← [7] Enrichissement documentaire (Exa/YouTube)
│       ├── synthese.py         ← [8] Synthèse longitudinale
│       └── graphe.py           ← [9] Graphe de connaissance (D3.js)
│
├── examples/
│   └── config_legitimite_startups.py   ← Config complète de l'étude d'origine
│
├── corpus/                     ← Verbatims codés (un Excel par entretien)
├── transcripts/                ← Transcriptions brutes .txt
├── biblio/                     ← Articles académiques .txt à évaluer
└── outputs/                    ← Rapports générés par les modules
```

**Principe d'architecture** : `main.py` ne fait qu'orchestrer ; chaque module
d'analyse est un fichier indépendant dans `orchestrator/modules/` ; tout ce qui
est spécifique au sujet de recherche (question, auteurs, grille, prompts,
personas IA, format de citation) vit exclusivement dans `config.py`. Le moteur
est donc réutilisable tel quel pour n'importe quelle recherche qualitative.

## 🔧 Adapter cet outil à votre propre recherche

L'orchestrateur a été conçu pour une recherche sur la légitimité des startups, mais son
architecture est **générique** : n'importe quelle recherche qualitative fondée sur du
codage de verbatims et un cadre théorique explicite peut le réutiliser. Voici la marche à
suivre.

### Étape 1 — Récupérer le projet

```bash
# Option A : forker le repo sur GitHub (bouton "Fork" en haut à droite),
# puis cloner votre fork
git clone https://github.com/<votre-compte>/<votre-fork>.git

# Option B : cloner directement puis détacher l'historique
git clone https://github.com/<compte>/<nom-du-repo>.git ma-recherche
cd ma-recherche
rm -rf .git && git init
```

Suivez ensuite les étapes d'[installation](#-installation) (dépendances, clés API,
dossiers).

### Étape 2 — Vider les données d'origine

Supprimez le contenu de `corpus/`, `transcripts/`, `biblio/` et le fichier
`sources_codees.csv` : ce sont les données spécifiques à la recherche d'origine. Vos
propres données prendront leur place au fil de vos collectes.

### Étape 3 — Réécrire `config.py` (l'étape essentielle)

C'est ici que tout se joue. Un exemple complet et fonctionnel (l'étude d'origine)
est fourni dans `examples/config_legitimite_startups.py` : gardez-le sous les yeux
comme modèle pendant que vous remplissez le vôtre. `config.py` est abondamment commenté et conçu pour être
modifié sans aucune connaissance en programmation avancée — il suffit de remplacer du
texte. Quatre blocs à adapter :

**a) La problématique** — remplacez la question de recherche par la vôtre. Elle est
injectée dans tous les prompts envoyés à l'IA, c'est elle qui oriente le codage et les
évaluations.

```python
PROBLEMATIQUE = (
    "Votre question de recherche ici, formulée précisément."
)
```

**b) Le cadre théorique** — remplacez les auteurs par ceux de votre revue de littérature.
Chaque auteur est un bloc à copier-coller et adapter : nom, concepts clés (qui servent à la
détection automatique dans les verbatims), contribution, lacune adressée.

**c) La grille analytique** — redéfinissez vos axes d'analyse. La structure à 3 axes
(ici : types de légitimité × parties prenantes × ressources) peut être remplacée par
n'importe quelle grille issue de votre propre cadre : phases d'un processus, types
d'acteurs, catégories de discours, etc.

**d) Les lacunes et les seuils** — listez les lacunes de littérature que votre recherche
entend combler (avec leurs mots-clés de détection), et ajustez les seuils de couverture
selon la taille attendue de votre corpus.

### Étape 4 — Adapter le format de citation (optionnel)

Le module 6 formate les références selon un standard académique précis (auteur-date). Si
votre établissement exige un autre format (APA 7, Chicago, ISO 690...), modifiez simplement
les variables `CITATION_STYLE_NAME` et `CITATION_EXAMPLES` dans `config.py` — c'est du
texte, pas du code.

### Étape 5 — Alimenter et lancer

1. Déposez vos premières transcriptions (`.txt`) dans `transcripts/` et vos articles dans
   `biblio/`.
2. Lancez `python main.py`, codez vos transcripts avec le module 2, évaluez votre
   bibliographie avec le module 3.
3. Itérez avec la boucle lacunes → enrichissement → codage → graphe décrite dans
   [l'exemple de workflow](#-un-exemple-de-workflow).

### Ce qu'il faut savoir avant de se lancer

- **Aucune modification du code principal n'est nécessaire** pour un changement de sujet :
  tout passe par `config.py`. Le format de citation, les colonnes du corpus, les personas
  donnés à l'IA et même les phases temporelles sont tous définis dans `config.py`.
- **La qualité du codage dépend de la qualité de votre grille.** Plus vos concepts et
  mots-clés dans `config.py` sont précis, plus le codage automatique et la triangulation
  seront fiables. Prévoyez un contrôle manuel par échantillonnage (double codage sur une
  fraction du corpus) pour mesurer la fiabilité.
- **L'outil ne remplace pas l'analyse.** Il pré-organise le matériau ; l'interprétation,
  la validation des codages et la rédaction restent votre travail — c'est aussi une
  exigence des chartes d'usage de l'IA de la plupart des établissements.

---

## 💰 Coûts d'utilisation

L'orchestrateur utilise l'API payante d'Anthropic (Claude). Les coûts restent très faibles :

| Opération | Modèle utilisé | Coût approximatif |
|---|---|---|
| Codage d'un transcript court | Claude Sonnet | ~0,03 $ |
| Codage d'un transcript long (avec découpage) | Claude Haiku | ~0,04 $ |
| Évaluation d'une source bibliographique | Claude Haiku | ~0,002 $ |
| Run analytique complet | Sonnet + Haiku | ~0,25 $ |
| Recherche via Exa.ai (module 7) | — | Gratuit (≤ 1 000 requêtes/mois) |

---

## ⚠️ Limites et posture méthodologique

Deux limites structurelles sont volontairement documentées et intégrées à l'analyse plutôt
que masquées :

- **Biais de survivance** : le corpus secondaire provient exclusivement d'entreprises qui
  ont réussi. Les mécanismes observés sont donc ceux de trajectoires qui ont fonctionné —
  les startups qui ont échoué en tentant les mêmes stratégies n'apparaissent nulle part.
  Des entretiens primaires visent en partie à corriger cette limite.
- **Codage assisté par IA** : le codage automatique nécessite un contrôle de fiabilité
  humain (double codage par échantillonnage, attention particulière aux frontières entre
  catégories proches). L'orchestrateur mesure et affiche des indicateurs de confiance,
  mais ne se substitue pas à la validation du chercheur.

---

## 🤖 Note sur l'usage de l'IA

Cet outil a été développé dans le cadre d'un mémoire soumis aux règles d'usage de l'IA de
l'établissement d'accueil. L'orchestrateur automatise des tâches de **traitement**
(triangulation, détection de patterns, vérification de sources) mais **ne produit pas le
texte du mémoire**. L'analyse, l'interprétation critique et la rédaction restent le
travail exclusif de l'auteur.

---

## 📄 Licence

Usage académique. Merci de citer le dépôt d'origine si vous réutilisez ou adaptez cet
outil pour vos propres travaux.
