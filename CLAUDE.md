# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project state

Atlas do Futebol is an open source project to map world football (clubs, stadiums, leagues and their geography). It is at **Phase 0 (foundation)**: there is no source code, no dependencies, no build, lint or test setup yet. The map has not been implemented. Do not invent commands; add them here once they exist.

The project name is **Atlas do Futebol** (repo `lucasfmgil/atlas-do-futebol`). Keep the name in Portuguese — never translate it to English.

The user communicates in Portuguese (pt-BR); project documents are written in Portuguese.

## Living documents — keep them in sync

- `ROADMAP.md` — phases (0 Fundação → 1 Dados → 2 Primeiro mapa → 3 Publicação).
- `ARCHITECTURE.md` — technical decisions. Several are still **A definir** (map library, data format CSV/GeoJSON, dependency manager `venv`+`requirements.txt` vs `uv`, data license — code is MIT, data license is decided in Phase 1 to match the data sources). Don't pick these silently; propose and record the decision there.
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
