# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

Atlas do Futebol is an open source project to map world football (clubs, stadiums, leagues and their geography). It is in **Phase 1 (data)**. There are no external dependencies and no lint or test setup yet; the map has not been implemented (Phase 2). Do not invent commands; add them here once they exist.

The project name is **Atlas do Futebol** (repo `lucasfmgil/atlas-do-futebol`). Keep the name in Portuguese — never translate it to English.

The user communicates in Portuguese (pt-BR); project documents are written in Portuguese.

## Commands

```powershell
python src/extrair_wikidata.py   # reads data/curadoria/, queries Wikidata, rewrites data/raw/ and data/processed/
```

Uses only the standard library. Output is sorted so reruns produce minimal diffs; Wikidata edits upstream still change the data.

## Data pipeline

- **Scope comes from curation, attributes from Wikidata.** `data/curadoria/divisoes_2026.csv` is the hand-curated list of 2026 Série A–D clubs (from the CBF standings pages), each mapped to a Wikidata QID. It's the source of truth for which clubs exist and their `serie`; `uf` and `cidade` were filled in manually. Rows with `revisar=sim` are uncertain mappings; a blank `wikidata_qid` means the club has no Wikidata item.
- Wikidata's league property (`P118`) mixes current and past leagues and season items (`P3450`) have no participants (`P1923`) — don't derive divisions from Wikidata.
- `src/extrair_wikidata.py` runs one SPARQL query (POST, `VALUES` over the curated QIDs) for label, founding (`P571`), HQ (`P159`), current home venue (`P115` without end date `P582`), coordinates (`P625`), capacity (`P1083`) and location (`P131`).
- `data/raw/wikidata_clubes_br.json` is the raw response; `data/processed/{clubes,estadios,ligas}.csv` are derived from it plus the curation. `clubes.csv` has one row per curated club (also those without a QID), referencing stadiums by `estadio_qid`; `ligas.csv` maps `serie` letter → league QID.
- Known data gaps: some clubs have no current venue in Wikidata and some stadiums lack coordinates (126/156 clubs are mappable); some stadiums' `cidade` is a state because `P131` points there.
- New season: add `data/curadoria/divisoes_<ano>.csv` and point `CURADORIA` in the script at it.

## Living documents — keep them in sync

- `ROADMAP.md` — phases (0 Fundação → 1 Dados → 2 Primeiro mapa → 3 Publicação).
- `ARCHITECTURE.md` — technical decisions. Decided: Wikidata (CC0) as main source, CSV in `data/processed/` + generated GeoJSON, Wikidata QID as entity id, `venv` + `requirements.txt`, code MIT, data CC BY 4.0, initial scope Brazil Séries A–D. Still **A definir**: map library (Phase 2). Don't pick open items silently; propose and record the decision there.
- Data sourcing rules: OpenStreetMap data would force ODbL on derived data; Wikipedia text is CC BY-SA; scraping sites like Transfermarkt/Sofascore is off-limits.
- `TASKS.md` — current task list; update it when finishing or starting work.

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
