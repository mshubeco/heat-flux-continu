# @silvano_trotta — publications multi-corpus

Généré : 2026-12-01T09:06:42Z

## Contenu

- `index.html` — interface filtrable (onglets corpus, recherche, médias, enfants)
- `data.js` — publications + métadonnées corpus
- `children_{corpus}.js` — enfants par parent (script injecté à la demande, compatible `file://`)
- `children_{corpus}.json` — même contenu JSON (interop / archives)
- `publications.csv` — table plate des publications
- `build_extract.py` — reconstruction

## Volumes (2026-12-01)

| Corpus | Pubs | Enfants |
|---|---:|---:|
| COVID | 839 | 354 845 |
| TEP | 0 | 0 |
| Canicule | 46 | 1 600 |
| Ebola | 10 | 49 |
| HMPV | 2 | 657 |
| Mpox | 10 | 2 899 |
| Hantavirus | 35 | 121 |

Note : enfants COVID servis en `children_covid.json.gz` (~13 Mo) via `fetch` + `DecompressionStream`.

## Publication GitHub Pages

Repo : `mshubeco/heat-flux-continu`  
Dossier miroir : `Desktop/Dynamique_reseau/heat_flux_github_pages/silvano-trotta/`  
URL : https://mshubeco.github.io/heat-flux-continu/silvano-trotta/

## Sources

- **COVID (vaccin_complot_2)** (`covid`) — schéma Postgres local covid_bot — pubs=839 — enfants=354845
- **TEP 2022** (`tep`) — schéma Postgres tep2022 — pubs=0 — enfants=0
- **Canicule (HEAT)** (`canicule`) — 2026-05-20 → 2026-06-29 — pubs=46 — enfants=1600
- **Ebola** (`ebola`) — collecte 2026 (mai) + ebola_2 2026-01→09 — pubs=10 — enfants=49
- **HMPV** (`hmpv`) — 2025-01-01 → 2025-06-30 — pubs=2 — enfants=657
- **Mpox** (`mpox`) — 2024-06-13 → 2025-01-13 — pubs=10 — enfants=2899
- **Hantavirus** (`hantavirus`) — 2026-05-05 → 2026-05-20 — pubs=35 — enfants=121

## Définitions

- Publication = ligne dont `user_screen_name` / `user_id` = @silvano_trotta / 32867753.
- Enfant = RT, reply ou quote **présent dans le même corpus** pointant vers cette publication.
- Médias = `media_url`/`media_type` (CSV) ou `tweet_media` (Postgres COVID).
- COVID : compteurs RT/reply/quote affichés = effectifs d’enfants corpus (schéma sans like_count).
- TEP : compte présent, 0 tweet indexé.
