# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

Atlas do Futebol is an open source project to map world football (clubs, stadiums, leagues and their geography). It is in **Phase 3 (publishing on GitHub Pages)**. There are no external dependencies (stdlib only) and no lint or test setup yet. Do not invent commands; add them here once they exist.

The project name is **Atlas do Futebol** (repo `lucasfmgil/atlas-do-futebol`). Keep the name in Portuguese — never translate it to English.

The user communicates in Portuguese (pt-BR); project documents are written in Portuguese.

## Commands

```powershell
python src/extrair_wikidata.py        # latest season in data/curadoria/ (currently 2027)
python src/extrair_wikidata.py 2026   # a specific season
python src/validar_dados.py            # checks data against the frozen schema; exit 1 on error
python src/gerar_mapa.py               # writes output/clubes_<ano>.geojson + output/mapa_<ano>.html, then runs the GeoJSON validator
python src/validar_geojson.py          # checks the GeoJSON against its frozen schema; exit 1 on error
python src/publicar.py                 # builds site/ for GitHub Pages (validates data + GeoJSON)
python -m http.server 8000 --directory site   # test the published site locally
```

**The data schema is frozen (v1.0, `docs/esquema-dados.md`).** Don't add, rename, remove or reorder columns without bumping the schema version, updating `src/validar_dados.py`, and logging it in the doc's history table. Run the validator after any data change. Integrity status: `docs/relatorio-integridade-2027.md`.

Uses only the standard library. Output is sorted so reruns produce minimal diffs; Wikidata edits upstream still change the data.

## Data pipeline

- **Scope comes from curation, attributes from Wikidata.** `data/curadoria/divisoes_<ano>.csv` is the hand-curated list of clubs per season, each mapped to a Wikidata QID; it's the source of truth for which clubs exist and their `serie`. `divisoes_2026.csv` = 2026 Séries A–D as played (CBF standings; Série D names/UF checked against the REC Anexo A). `divisoes_2027.csv` = 2027 Séries A–C derived from 2026 final standings + promotion/relegation rules (`movimento` column); Série D 2027 is not included because its participants come from state championships and CBF hadn't published them. Rows with `revisar=sim` are uncertain; a blank `wikidata_qid` means no Wikidata item.
- 2026 promotion/relegation rules (CBF RECs): A drops 4 (art. 8); B promotes top 2 + 2 playoff winners, drops 4 (art. 5); C promotes top 2 of each 2nd-phase group, drops only 2 (arts. 5, 42); D promotes 4 semifinalists + 2 playoff winners (art. 6). So Série C 2027 has 24 clubs.
- Wikidata's league property (`P118`) mixes current and past leagues and season items (`P3450`) have no participants (`P1923`) — don't derive divisions from Wikidata.
- `src/extrair_wikidata.py` runs one SPARQL query (POST, `VALUES` over the curated QIDs) for label, founding (`P571`), HQ (`P159`), current home venue (`P115` without end date `P582`), coordinates (`P625`), capacity (`P1083`) and location (`P131`).
- `data/raw/wikidata_clubes_br.json` is the raw response; `data/processed/{clubes,estadios,ligas}.csv` are derived from it plus the curation. `clubes.csv` has one row per curated club (also those without a QID), referencing stadiums by `estadio_qid`; `ligas.csv` maps `serie` letter → league QID.
- Known data gaps: some clubs have no current venue in Wikidata and some stadiums lack coordinates (2027 A–C: 61/64 clubs mappable); some stadiums' `cidade` is a state because `P131` points there.
- New season: add `data/curadoria/divisoes_<ano>.csv`; the script picks the latest file by name. `data/processed/` holds only the season last extracted.

## Map

- `src/gerar_mapa.py` reads `data/processed/` plus the **visualization layer** `data/visualizacao/` and writes to `output/` (git-ignored). The layer (`nomes_exibicao.csv` = short display names; `estadios_complementares.csv` = stadium for clubs whose Wikidata item lacks `P115`, used only when extraction found none) is outside the frozen schema — see `docs/camada-visualizacao.md`. Put display-only fixes there, never in `data/curadoria/` or `data/processed/`. The GeoJSON is embedded in the HTML so the file opens without a server; coordinates are the stadium's. Clubs still without stadium/coordinates are left out and listed in `docs/pendencias.md` (currently none: 64/64 on the 2027 map).
- **The GeoJSON format is frozen too** (`docs/esquema-geojson.md`, id `atlas-do-futebol/clubes-geojson/1.0`, stored in the file's `esquema` member): exact property order and types, `[lon, lat]`, ≤6 decimals. Changing it means bumping `ESQUEMA_GEOJSON` in `gerar_mapa.py`, `ESQUEMA` in `validar_geojson.py` and the doc's history.
- Visual rules (`docs/regras-visuais.md`): shared stadiums (`clubes_no_estadio > 1`) are spread on a screen-space circle of `DESLOCAMENTO_PX` = 8 px in feature order; the GeoJSON keeps the true coordinates.

## Publishing

- `.github/workflows/pages.yml` runs `python src/publicar.py` on pushes to `main` touching `data/`, `src/` or the workflow, then deploys `site/` to GitHub Pages. The build never calls Wikidata — it only uses versioned `data/`.
- `site/` (git-ignored, recreated each build) holds `index.html` (loads `clubes_<ano>.geojson` via `fetch`), the GeoJSON and `.nojekyll`. `output/mapa_<ano>.html` embeds the GeoJSON instead. `gerar_mapa.gerar_html(..., fonte=...)` switches between the two; the validator checks both.
- Details: `docs/publicacao.md`.

## Living documents — keep them in sync

- `ROADMAP.md` — phases (0 Fundação → 1 Dados → 2 Primeiro mapa → 3 Publicação).
- `ARCHITECTURE.md` — technical decisions. Decided: Wikidata (CC0) as main source, CSV in `data/processed/` + generated GeoJSON, Wikidata QID as entity id, `venv` + `requirements.txt`, code MIT, data CC BY 4.0, initial scope Brazil Séries A–D. Map: Leaflet 1.9.4 + OSM tiles. Don't pick open items silently; propose and record the decision there.
- Data sourcing rules: OpenStreetMap data would force ODbL on derived data; Wikipedia text is CC BY-SA; scraping sites like Transfermarkt/Sofascore is off-limits.
- `TASKS.md` — current task list; update it when finishing or starting work.
- `docs/pendencias.md` — clubs left off the map and open issues for the final map.

## Intended architecture

```
data/  ──►  src/ (processing, Python 3.12+)  ──►  output/ (generated maps)
                    ▲
                 assets/
```

- `output/` is generated and git-ignored (only `output/.gitkeep` is tracked).
- Empty folders are kept with `.gitkeep`.
- Large or restrictively licensed datasets must not go into `data/` without review.

## Environment

Windows 11, PowerShell 5.1. Installed: Git 2.56, Python 3.12 (`python`), GitHub CLI (`gh`), VS Code. Default branch is `main`. Do not install tools or packages without asking the user first.
