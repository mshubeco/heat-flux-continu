# HEAT CP Explorer — référence développement

## Objectif

Explorer **plusieurs décompositions CP simples** sur le corpus **canicule** (multi-langue),
pour juger quels tenseurs / configurations font ressortir des régimes de diffusion
potentiellement liés à de la manipulation (hubs, sync lexicale, objets viraux).

Template UI repris au propre depuis `hmpv_coupled_cp/index.html` :
**acteurs agrégés** (comportements corpus) + PCA + fiche composante + heatmap.
Pas de scorecard artificielle.

## Entrée

- CSV : `HEAT/01_corpus/exports_github/canicule_20260520_20260629/corpus_canicule_20260520_20260629.csv`
- Fenêtres : **P1** (20/05→08/06), **P2** (08/06→24/06), **P1P2** (20/05→24/06)

## Lancer

```bash
cd HEAT\03_analyses\pipelines\heat_pipelines\heat_cp_explorer

# Décompositions SIMPLES (défaut MuLOT) — jour / heure / minute séparés
# Prérequis MuLOT : JDK 21+ + scala-cli (jar téléchargé dans <out>/lib/)
# Pool défaut : tous users ≥5 pubs (--min-user-tweets 5 --max-users 0)
py -3.13 build_explorer.py --phase P1 --time-bin day
py -3.13 build_explorer.py --phase P1 --time-bin hour
py -3.13 build_explorer.py --phase P1 --time-bin minute

# Fallback NumPy sparse (sans Scala)
py -3.13 build_explorer.py --phase P1 --time-bin day --backend python

# Couplées en plus (optionnel)
py -3.13 build_explorer.py --phase P1 --time-bin day --with-coupled

# Sorties
#   run_p1_day_simple/index.html + rapport.html
#   run_p1_hour_simple/ …
#   run_p1_minute_simple/ …
#   _mulot/<clé>/  → CSV explicites + lambdas MuLOT
start run_p1_day_simple\rapport.html
```

## Modalités (tenseurs)

Schéma commun : **USER × MID × MINUTE** → `log1p(count)`. Bin temporel = **1 minute** (`YYYY-MM-DD HH:MM` UTC).
Seul le MID change. Couplées = deux cubes avec **même facteur USER**.

| Clé | Modes | Lecture diffusion |
|-----|-------|-------------------|
| `uut` | user × cible RT × minute | amplification relationnelle |
| `uurlt` | user × url × minute | objets URL |
| `uudom` | user × domaine × minute | URL agrégée |
| `uht` | user × hashtag × minute | cadres lexicaux |
| `ubigram` | user × ngram_lemme × temps | n-grammes candidats n=3..4 (PMI+longest-match), tous tweets |
| `uemb` | user × cluster_embedding × temps | **embeddings** MiniLM → KMeans (K=100) — pendant sémantique des n-grammes |
| `utrigram` | user × trigramme_lemme × temps | trigrammes glissants (contraste) |
| `ubigram_orig` | user × ngram × temps | **hors RT** — n-grammes candidats ≥trigramme (production propre) |
| `uemb_orig` | user × cluster_embedding × temps | **hors RT** — mêmes clusters, tweets propres |
| `utrigram_orig` | user × trigramme × temps | **hors RT** — trigrammes glissants |
| `uurlt_orig` | user × url × temps | **hors RT** — URLs (pendant de `uurlt`) |
| `uudom_orig` | user × domaine × temps | **hors RT** — domaines (pendant de `uudom`) |
| `uht_orig` | user × hashtag × temps | **hors RT** — hashtags (pendant de `uht`) |
| `umed_orig` | user × media_type × temps | **hors RT** — photo/video/gif |
| `umedurl_orig` | user × media_url × temps | **hors RT** — URL pièce jointe |
| `ucort` | user × publication cible co-RT × temps | **co-retweet** (MID = tweet original, ≥2 users) |
| `coupled_cort_ubigram_orig` | ubigram_orig ∥ ucort | n-grammes hors RT ∥ co-RT (**défaut**) |
| `coupled_cort_utrigram_orig` | utrigram_orig ∥ ucort | idem trigrammes (**défaut**) |
| `ucd` | user × creation_bin × temps | jour de création (snowflake YYYY-MM-DD) × activité |
| `ucdrt` | user × creation_bin × cible RT | cohortes de création × cibles RT (**sans** bin d’activité) |
| `ucdng` | user × creation_bin × n-gramme | cohortes de création × n-grammes lemmatisés (**sans** bin d’activité) |
| `ubio` / `ubio_ht` | user × bio_ngram\|tag × temps | n-grammes bio candidats (n=3..4, PMI+longest-match) / hashtags |
| `uname` | user × token display_name × temps | proxy profil (toujours dans le CSV) |
| `coupled_ubigram_uurlt` | ubigram_orig ∥ uurlt | **A** N-gramme **hors RT** × URL |
| `coupled_cort_ubigram_orig` | ubigram_orig ∥ ucort | **B** N-gramme hors RT × co-RT (**défaut**) |
| `coupled_ucort_uurlt_orig` | ucort ∥ uurlt_orig | **C** bras co-RT × URL hors RT (triptyque) |
| `coupled_umed_ubigram_orig` | umed_orig ∥ ubigram_orig | **D** Comportement × n-gramme hors RT (**défaut**) |
| `coupled_ucd_ubio` | ucd ∥ ubio | **E** Activité × profil |
| `coupled_uurlt_ucort` | uurlt ∥ ucort | **F** Ressource × synchronisation |
| `coupled_uht_umed_orig` | uht ∥ umed_orig | **G** Frame × type de tweet |
| `coupled_ucd_uut` | ucd ∥ uut | création ∥ RT-cible (**défaut**) |
| `coupled_ucd_ucort` | ucd ∥ ucort | création ∥ co-RT (**défaut**) |
| `coupled_ubio_ucort` | ubio ∥ ucort | bio ∥ co-RT (**défaut**) |
| `coupled_umed_ucort` | umed_orig ∥ ucort | média hors RT ∥ co-RT (**défaut**) |
| `coupled_uut_uurlt` | uurlt ∥ uut | RT-cible + liens (`--with-coupled`) |
| `coupled_uut_ubigram` | ubigram_orig ∥ uut | RT-cible + n-grammes **hors RT** (`--with-coupled`) |

Règle : tout bras **n-gramme / trigramme** d’un couplé = tenseur `*_orig` (publications propres uniquement).
| `uhturl` | user × hashtag × URL | **sans temps** — co-occurrence ht↔URL |
| `ungurl` | user × n-gramme × URL | **sans temps** — n-gramme↔URL |
| `uhturt` | user × hashtag × cible RT | **sans temps** — ht des RT × cibles |
| `hturlt` | hashtag × URL × temps | **sans users** — objets croisés |
| `ngurlt` | n-gramme × URL × temps | **sans users** |
| `nghtt` | n-gramme × hashtag × temps | **sans users** |

Injecter A–G manquants dans un run existant (sans recalcul CP simples) :

```bash
py -3.13 build_explorer.py --out run_p1_day_simple --add-hierarchy-coupled

# Axes alt. sans temps / sans users (inject dans un run existant)
py -3.13 build_explorer.py --out run_p1_day_simple --add-alt-axes
py -3.13 build_explorer.py --out run_p1_hour_simple --add-alt-axes

# Embeddings tweets (MiniLM → clusters) à la place / en plus des n-grammes
py -3.13 build_explorer.py --out run_p1_day_simple --add-embed --embed-k 100
py -3.13 build_explorer.py --out run_p1_hour_simple --add-embed --embed-k 100
```

Bios : CSV intersection + cohort239 + `cache/user_bios.json` ; option `--scrape-bios`.
Création : pas de colonne `user_created_at` → snowflake (≥50 bits) → MID = jour `YYYY-MM-DD` (pas de bins annuels). Les comptes non datables (`unknown`) sont exclus de `ucd` / `ucdrt` / `ucdng` / couplés ucd.
Réseau Ck pour `ucdrt`/`ucdng` : co-occurrence sur le **mode 3** (cibles RT / n-grammes), pas sur les jours de création.

Voir aussi la section **§0 Configurations** dans `rapport.html`.

Valeurs : `log1p(count)`. Algo : **MuLOT** CP-ALS / CoupledALS ([AnnabelleGillet/MuLOT](https://github.com/AnnabelleGillet/MuLOT), wrap `mulot_backend.py` + scala-cli) ; fallback `--backend python` (sparse NumPy). Chaque composante expose `lambda` et `signal_pct` = |λ_r|/Σ|λ|×100.

## N-grammes lemmatisés (multilingue)

- Colonne `language` du CSV → langue simplemma (`fr`, `en`, `es`, `it`, `de`, `pt`, …).
- Fallback `fr` (dominant sur P1).
- Nettoyage : strip `RT @…:`, URLs, mentions ; hashtags → token.
- Tokens ≥ 3 chars, stop-list FR/EN courte, POS non filtrée (simplemma sans spaCy).
- **`ubigram` / `ubigram_orig` / `ubio`** : n-grammes candidats **n=3..4** (PMI≥0,8, df≥2, longest-match non chevauchant) ; fallback trigrammes glissants si aucun candidat. Plus de bigrammes.
- **`utrigram` / `utrigram_orig`** : fenêtres glissantes n=3 (contraste).
- Filtre mid : ≥ `min_users_ngram` users, top `max_bigrams` / `max_trigrams`.
- Tous tweets du pool (y compris RT nettoyés) — le signal de diffusion est aussi dans les RT.
- Run existant : `--filter-ngrams-min3` puis `--remulot` pour aligner les `tensor_*.csv` déjà calculés.

## Acteurs & agrégats (focus analytique)

Pour chaque tenseur, `aggregate` dans le payload :

- **`top_actors`** — Σ |A| sur toutes les composantes ; profils corpus :
  n tweets / RT / propres, top cibles RT, hashtags, URLs précises (`host/path`, cliquables), domaines.
- **`top_mids`** — Σ |B| (cibles RT, URLs, domaines, hashtags, n-grammes…).
- **`top_mids2`** — si couplé : cibles RT de la 2ᵉ couche.

Onglet explorateur **Acteurs** = vue d’ensemble par tenseur.
Les tops par composante C1…CR restent disponibles (comportements attachés aux users).

## Sorties

- `index.html` + `data.js` + `payload.json` — explorateur (onglet Acteurs par défaut)
- **`rapport.html`** — **deux sections d’onglets** :
  1. **Temporalité journalière** — familles Méta / Objets / Hors RT / Profil / Couplés (inchangé)
  2. **Temporalité horaire** — mêmes familles tenseurs (sauf Méta), hash `#mod-hour-<clé>`
  Sous-onglets : **Temps** | **C1…CR** | **Homogénéité / diag**
- **`data.js`** — `window.HEAT_CP` (jour) + optionnel `window.HEAT_CP_HOUR` (fusion `--hour-out`)
- **`rapport_<modalité>.html`** — fiche dédiée (acteurs + objets agrégés en tête)
- **`rapports_index.html`** — hub des rapports
- `tensor_*.csv` · `*/user_explicit.csv` · `pipeline_config.json`

Régénérer les rapports sans relancer le CP :

```bash
# Jour seul
py -3.13 build_rapport.py --out run_p1_day_simple

# Jour + 2e section horaire (fusion payload hour dans data.js)
py -3.13 build_rapport.py --out run_p1_day_simple --hour-out run_p1_hour_simple
start run_p1_day_simple\rapport.html

# Recalcul MuLOT depuis tensor_*.csv (sans reconstruire le corpus)
py -3.13 build_explorer.py --out run_p1_day_simple --remulot --backend mulot
py -3.13 build_explorer.py --out run_p1_hour_simple --remulot --backend mulot
py -3.13 build_rapport.py --out run_p1_day_simple --hour-out run_p1_hour_simple

# N-grammes ≥ trigramme sur un run existant + réseaux dual (couplés)
py -3.13 build_explorer.py --out run_p1_day_simple --filter-ngrams-min3 --remulot --remulot-keys ubigram,ubigram_orig,ubio,coupled_cort_ubigram_orig,coupled_ubigram_uurlt,coupled_umed_ubigram_orig,coupled_uut_ubigram,coupled_ucd_ubio,coupled_ubio_ucort
py -3.13 build_explorer.py --out run_p1_day_simple --rebuild-networks

# Publier sur GitHub Pages (mshubeco/heat-flux-continu/cp-explorer/)
.\sync_to_github_pages.ps1 -Push
```

Aide UI : bouton **?** / onglet « ? Méthode » — schéma CoupledALS MuLOT + lien repo.

### Acteurs & publications

```bash
# Attache pubs corpus (acteurs retenus + match objets MID) + users_excluded
py -3.13 build_explorer.py --out run_p1_day_simple --attach-pubs
py -3.13 build_explorer.py --out run_p1_hour_simple --attach-pubs
py -3.13 build_rapport.py --out run_p1_day_simple --hour-out run_p1_hour_simple
```

- **Retenus** : même ordre de grandeur que w₁ (`10^⌊log₁₀(w₁)⌋`).
- **Exclus (grisés)** : sous le seuil — affichés dans la table, exclus des pubs / comportements / réseau.
- Panneau pubs : filtres Tous / Hors RT / RT seuls · vues Acteurs / Objets MID · tri engagements / date / likes.

### Légendes graphiques (ce qu’on lit / ce que ça dit)

| Graphique | On lit | Ça dit |
|---|---|---|
| Vue acteurs (cartes) | Comptes à forte masse CP + cibles/tags/domaines | Qui émerge, sur quels comportements |
| MID agrégés | Objets pondérés Σ composantes | Top cibles / hashtags / URLs / n-grammes du tenseur |
| Taille du tenseur (barres) | Effectifs users vs mid | Échelle acteurs vs objets |
| Temporalité | Poids par bin et par rang | Quand chaque régime est actif |
| Gini users/mid par rang | Concentration acteurs vs objets | Structure hub vs diffuse de chaque C |
| PCA user | Nuage 2D coloré par rang dominant | Groupes d’acteurs au profil proche |
| Heatmap user×rang | Intensité compte↔composante | Qui est typique de quel régime |
| Tops par composante | Acteurs + comportements + objets | Contenu interprétable de chaque C |


## Runs P1 — simples séparés jour / minute (2026-03-25)

Hub : `COMPARE_BINS.html`.

| Sortie | Bin | Modalités | Fit (logs CP, approx.) |
|---|---|---|---|
| `run_p1_day_simple/` | jour (19 bins) | 6 simples | ~0.77–0.94 selon tenseur |
| `run_p1_minute_simple/` | minute (4k–15k bins) | 6 simples | ~0.97–0.99 (très sparse) |

Minute : fit toujours mauvais (err ≥ 0.97) — utile en complément sync, pas en run principal.
Lecture prioritaire : **day simple** + onglet / sections acteurs.

Couplage : seulement avec `--with-coupled`.

## Historique

- 2026-12-04 — Pool : **tous** les users avec ≥ **5** publications dans la fenêtre (`--min-user-tweets 5`, `--max-users 0` = pas de top-N).
- 2026-12-04 — Couplés : sections résultats toujours visibles — **A × MID₁ × MID₂** (grille 3), **2 signatures** (bras 1 ∥ bras 2), **2 réseaux** ; spatialisation AF+spring ; palettes bras distinctes ; n-grammes **≥trigramme (n=3..4)** ; CLI `--rebuild-networks` / `--filter-ngrams-min3`.
- 2026-12-04 — Couplés : **2 graphes réseau** (un par bras MID₁ / MID₂, ex. co-n-grammes ∥ co-RT) ; n-grammes candidats **≥trigramme**.
- 2026-12-02 — Lectures structurées (`lecture` : Quand / A / MID₁ / MID₂ + « dit / ne dit pas ») — pas de pavé unique ; limite CP explicite (pas tous×tous×mêmes dates).
- 2026-12-02 — CoupledALS : défaut aligné MuLOT README `Map(0→0)` (USER seul) ; `share_time` optionnel non activé.
- 2026-12-02 — `phrase_analyse` / `lecture` injectées dans payload + HTML (`build_rapport.lecture_composante`).
- 2026-12-02 — Canvas émetteurs retenus vs sous-seuil : `canvases/heat-cp-emetteurs-retenus-exclus.canvas.tsx` (P1 jour, 1611 comptes).
- 2026-12-02 — Phrases d’analyse Ck (P1 jour) : `2026-12-02_phrases_analyse_composantes_cp_p1_day.md` (40 modalités × R).
- 2026-12-02 — Couplés (suite) : `mulot_rank` (CSV↔UI) ; seuil acteurs assoupli si &lt;5 ; labels uniques ; `weak_signal` (&lt;1%) ; KPI/MID₂ ; légendes bras 1/2 ; lag h→j ; réseau MID₁∪MID₂ ; `arm_cos` ; cache-bust `data.js?v=`.
- 2026-12-02 — Couplés : alignement de signe A↔A2 avant moyenne (évite rang à acteurs nuls) ; UI A×B sans overflow Plotly ; `repair_coupled_A.py`.
- 2026-12-02 — Composantes C1…CR triées par |λ| Kruskal décroissant (ALS ne garantit pas l’ordre).
- 2026-12-02 — UI axes alt. : graphiques = facteurs CP A×B×C (plus de faux « Acteurs/Temps ») — `has_users` / `has_time` / `mode0_label` / `mode2_label`.
- 2026-12-02 — Couplés à bras n-gramme : toujours `ubigram_orig` / `utrigram_orig` (hors RT) — A (`coupled_ubigram_uurlt`) et `coupled_uut_ubigram` inclus.
- 2026-12-02 — `uemb` / `uemb_orig` : USER × cluster embedding MiniLM (KMeans) × temps — `tweet_embeddings.py`, `--add-embed`.
- 2026-12-02 — Axes alt. CP simples : sans temps (`uhturl`, `ungurl`, `uhturt`) et sans users (`hturlt`, `ngurlt`, `nghtt`) — famille UI « Sans user / temps », `--add-alt-axes`.
- 2026-12-02 — Acteurs & pubs : `users_excluded` (grisés, hors analyses) + panneau publications (filtre RT / objets MID) via `--attach-pubs` / `attach_publications.py`.
- 2026-12-02 — `--remulot` recalcule un run existant depuis `tensor_*.csv` via MuLOT ; section **?** du rapport détaille CP/CoupledALS (CoupledDimension 0→0, λ, wrap `mulot_backend.py`).
- 2026-12-02 — Backend **MuLOT** (wrap Scala `ALS` / `CoupledALS`, jar AnnabelleGillet/MuLOT) par défaut (`--backend mulot|python`) ; λ Kruskal → `% du signal` par composante ; topbar rapport compacte (toggle Jour/Heure + une seule rangée familles/tenseurs).
- 2026-11-26 — Couplés A–G aussi en **temporalité horaire** (`run_p1_hour_simple` + fusion `--hour-out`).
- 2026-11-26 — Rapport Couplés : tenseurs **A–G** (screen hiérarchie) sur base USER×temps — `--add-hierarchy-coupled` + sync Pages.
- 2026-11-26 — `analyse_CP.xlsx` : section **Couplé** A–G (hiérarchie screen) — chaque bras = USER × MID × jour, couplage USER.
- 2026-11-26 — `dispersion_creation_cibles` : page **`publications.html`** (entité tweet) + lien depuis `index.html` (comptes).
- 2026-11-26 — `dispersion_creation_cibles` : métrique **`same_day_rel`** (lift paires créées le même jour) + panneau n≥25.
- 2026-11-26 — Analyse séparée : `../dispersion_creation_cibles/` — HTML dispersion des créations d’interacteurs (RT+reply+quote, ge10) par cible.
- 2026-11-26 — Table acteurs Ck : colonne **Création compte** (date+heure UTC via snowflake `user_id` ; aussi `account_created_at` dans le payload aux prochains runs).
- 2026-11-26 — UI Ck : **brief** (KPI + top5 acteurs/objets) · ordre Qui/quoi → Quand → comportements · signature/réseau/table en **`<details>`** (rendu différé à l’ouverture).
- 2026-11-26 — `rapport.html` : 2e section d’onglets **horaire** (jour intact) ; `build_rapport.py --hour-out run_*_hour_simple` → `HEAT_CP_HOUR`.
- 2026-11-26 — bin `hour` + runs `run_p1_hour_simple/` (HEAT) / `run_full_hour_simple/` (HMPV).
- 2026-11-26 — Hors RT : `uurlt_orig` / `uudom_orig` / `uht_orig` (pendants Objets sans RT ; pas de `uut_orig`).
- 2026-11-26 — Ck : **signature spatio-temporelle** (barres temps + heatmaps acteurs×t / objets×t, pic en pointillés).
- 2026-11-26 — Ck : acteurs filtrés au **même ordre de grandeur** que w₁ (`w ≥ 10^⌊log₁₀(w₁)⌋`) + bandeau tops agrégés cibles/mentions/hashtags/URLs.
- 2026-11-26 — jumeau HMPV FULL : `hmpv_cp_explorer/` → Pages `/cp-explorer-hmpv/` (couplé `coupled_cort_ubigram_orig`).
- 2026-11-26 — onglets Ck : graphe réseau d’échanges (RT / mentions) entre acteurs, survol détaillé.
- 2026-11-26 — `ubio` : n-grammes candidats (n=2..4, PMI≥0.8, df≥2, longest-match) à la place des bigrammes fixes.
- 2026-11-26 — onglets Ck : tableau acteurs (pubs, %RT, bio, top5 cibles/mentions/hashtags/domaines) ; `--enrich-profiles`.
- 2026-11-26 — libellé `ucort` : « status co-RT » → **publication cible co-RT**.
- 2026-11-26 — réseau Ck : poids/couleur/épaisseur des liens = **n_shared** (nb d’objets distincts), plus l’intensité MID (×count).
- 2026-11-26 — sync GitHub Pages : `sync_to_github_pages.ps1 -Push` → `mshubeco/heat-flux-continu` `/cp-explorer/`.
- 2026-11-26 — tenseurs `ucdrt` (émetteur × jour création × cible RT) et `ucdng` (× n-grammes), sans bin d’activité.
- 2026-11-26 — retrait onglet **Tendance** (ordre stable) par tenseur ; défaut = Temps.
- 2026-11-26 — publication GitHub Pages : `mshubeco/heat-flux-continu` → `/cp-explorer/` (rapports + data.js + scripts).
- 2026-11-26 — réseau Ck : survol lien = tooltip custom (hit-test segment, MID partagés) — Plotly `lines` seul ne capturait pas le hover.
- 2026-11-26 — réseau Ck : épaisseur lien ∝ n_shared (nb d’éléments MID) ; sans pastilles sur les arêtes ; couleur nœud ∝ poids CP.
- 2026-11-26 — réseau Ck : survol arête → liste des MID partagés (liés au tenseur) ; noverlap + taille ∝ degré.
- 2026-11-26 — réseau Ck : mono-modalité alignée au tenseur (co-MID révélés / RT pour `uut`), spatialisation AF/PCA 2D, zoom-pan Plotly.
- 2026-11-26 — `ubigram` / `ubigram_orig` (+ couplés) : n-grammes candidats n=2..4 (PMI+longest-match), comme `ubio` ; `utrigram*` reste glissant n=3.
- 2026-11-26 — tops acteurs : domaines → URLs précises (`host/path`, `top_urls`) cliquables (`a.web-link` → https) ; barres MID uurlt/uudom idem.
- 2026-11-26 — handles `@acteur` → X : barres acteurs en HTML (`a.x-link` + `href` natif), chips sous le réseau (Plotly non cliquable sur ticks).
- 2026-11-26 — `ucd` : MID = jour de création (YYYY-MM-DD), plus de bins multi-annuels.
- 2026-11-26 — onglets C1…CR : 3 graphes facteurs (temps × acteurs × objets) par composante.
- 2026-11-26 — bandeau tenseur `a × b × c` partout (onglets, Configs, overview, index, rapports mono) ; clé technique en secondaire.
- 2026-11-26 — UI rapport : familles + Tendance (ordre stable) / Temps / Homogénéité (PCA composantes).
- 2026-03-25 — tenseurs média hors RT : `umed_orig` / `umedurl_orig` + couplés umed∥ucort / umed∥bigram_orig.
- 2026-03-25 — tenseurs profil : `ucd` (création snowflake), `ubio`/`ubio_ht`, `uname` + couplés ucd/ubio.
- 2026-03-25 — tenseurs type pub. : `ubigram_orig` / `utrigram_orig` / `ucort` + couplés `coupled_cort_*_orig` (défaut).
- 2026-03-25 — rapport.html : navigation par onglets tenseurs (sticky) au lieu d’une liste.
- 2026-03-25 — scorecard retirée ; focus acteurs agrégés + comportements (RT/tags/domaines) par tenseur.
- 2026-03-25 — explorateur HEAT ; runs **day** et **minute** séparés, décomp. simples par défaut.
