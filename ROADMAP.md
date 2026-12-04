# Roadmap

## Fase 0 — Fundação (concluída)
- [x] Estrutura de pastas e documentos
- [x] Ambiente: Git, Python, GitHub CLI, VS Code
- [x] Repositório Git local + primeiro commit
- [x] Repositório público no GitHub
- [x] Escolher licença (código: MIT)

## Fase 1 — Dados
- [x] Definir fontes de dados: Wikidata (CC0) como principal
- [x] Definir formato: CSV em `data/processed/`, GeoJSON gerado em `output/`
- [x] Definir licença dos dados: CC BY 4.0
- [x] Script de extração do Wikidata (Brasil, Séries A–D)
- [x] Divisão atual de cada clube (curadoria 2026, conferida com a CBF)
- [x] Temporada 2027 (Séries A–C) com acessos e rebaixamentos de 2026
- [ ] Série D 2027, quando a CBF divulgar os participantes
- [x] Relatório de integridade e esquema dos dados congelado (v1.0)
- [ ] Revisão manual dos dados do Brasil

## Fase 2 — Primeiro mapa (concluída)
- [x] Escolher a biblioteca: Leaflet
- [x] GeoJSON e mapa interativo em `output/`
- [x] Os 3 clubes sem estádio e nomes de exibição, via camada de visualização (64 de 64 clubes)
- [x] Regra visual para estádios compartilhados documentada (`docs/regras-visuais.md`)
- [x] Formato do GeoJSON congelado (v1.0) com validador

Fase 2 concluída em 2026-12-04.

## Fase 3 — Publicação (concluída)
- [x] Estratégia: GitHub Actions + `src/publicar.py` → `site/` (`docs/publicacao.md`)
- [x] Site testado localmente (GeoJSON carregado por fetch)
- [x] GitHub Pages ativado e primeiro deploy: https://lucasfmgil.github.io/atlas-do-futebol/
- [x] Apresentação final (`docs/apresentacao.md`) e guia para contribuidores (`CONTRIBUTING.md`)

Fase 3 concluída em 2026-12-04.
