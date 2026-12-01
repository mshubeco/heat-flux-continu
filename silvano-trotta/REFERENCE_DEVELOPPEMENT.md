# @silvano_trotta — publications multi-corpus

Généré : 2026-12-01T09:46:17Z

## Contenu

- `trotta_compil.html` / `index.html` — onglets **@silvano_trotta** / **@StatChrisCotton** + filtres corpus
- `data.js` — silvano · `data_statchriscotton.js` — cotton (29 pubs)
- `children_*.js` (silvano) · `children_cotton_*.js` (cotton)
- `build_extract_cotton.py` — extraction cotton (CSV + HMPV FULL + tep2022)
- `enrich_origins.py` — tweet d’origine (`origin`) pour quotes/replies
- `data.js` — publications + métadonnées corpus
- `children_{corpus}.js` (+ `.json` / `.json.gz` COVID) — enfants à la demande
- `publications.csv` — table plate des publications
- `build_extract.py` — reconstruction

## Sources

- **COVID (vaccin_complot_2)** (`covid`) — schéma Postgres local covid_bot — pubs=839 — enfants=354845
- **TEP 2022** (`tep`) — schéma Postgres tep2022 (local covid_bot:5433) — pubs=0 — enfants=0 — note: Vérifié sur tep2022.tweet (98,157,903 lignes) : 0 publication pour @silvano_trotta (32867753) et 0 pour @silvanotrotta (33965788) [contrôle sn/uid = 0]. Le compte est bien dans tep2022.user, mais il n’a aucun tweet collecté dans ce corpus TEP.
- **Canicule (HEAT)** (`canicule`) — 2026-05-20 → 2026-06-29 — pubs=46 — enfants=1600
- **Ebola** (`ebola`) — collecte 2026 (mai) + ebola_2 2026-01→09 — pubs=10 — enfants=49
- **HMPV FULL (PADMEN)** (`hmpv`) — 2025-01-01 → 2025-06-30 · cascade FR+EN + CSV FULL — pubs=3 — enfants=880
- **Mpox** (`mpox`) — 2024-06-13 → 2025-01-13 — pubs=10 — enfants=2899
- **Hantavirus** (`hantavirus`) — 2026-05-05 → 2026-05-20 — pubs=35 — enfants=121

## Définitions

- Publication = auteur @silvano_trotta / uid 32867753.
- HMPV FULL = PADMEN `cascade_fr/en.parquet` (pubs) + CSV Cocktail FULL (enfants RT).
- Enfant = RT/reply/quote du même corpus pointant vers la publication.
- COVID : compteurs affichés = effectifs d’enfants corpus.
- TEP : vérifié 0 tweet dans `tep2022.tweet` malgré présence dans `tep2022.user`.

## Publication GitHub Pages

https://mshubeco.github.io/heat-flux-continu/silvano-trotta/
