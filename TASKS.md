# Tarefas

## Em andamento
- [ ] Confirmações externas listadas em `docs/pendencias.md`

## Próximas
- [ ] Confirmar o 6º promovido da Série D 2026 (Goiatuba x São José, decidido por melhor campanha)
- [ ] Série D 2027: montar a curadoria quando a CBF divulgar os participantes
- [ ] Conferir `uf` e `cidade` das Séries A–C (preenchidos à mão)
- [ ] Série D 2026: 7 linhas com `revisar=sim` (6 sem item no Wikidata, Serra Branca)
- [ ] Corrigir `cidade` de estádios em que o Wikidata aponta o estado

## Concluídas
- [x] Estrutura inicial de pastas e documentos
- [x] Instalar Git 2.56.1, Python 3.12.10, GitHub CLI 2.106.0, VS Code 1.149.0
- [x] `git init` (branch `main`)
- [x] Identidade Git configurada e primeiro commit
- [x] Repositório público no GitHub: https://github.com/lucasfmgil/atlas-do-futebol
- [x] Licença do código: MIT (`LICENSE`)
- [x] Fase 1: fontes (Wikidata), formato (CSV + GeoJSON) e licença dos dados (CC BY 4.0)
- [x] Script `src/extrair_wikidata.py`: 152 clubes, 136 estádios
- [x] Curadoria 2026: 156 clubes das Séries A–D (CBF), 152 ligados ao Wikidata; 126 com coordenadas
- [x] Revisão da Série D 2026 pelo REC (Anexo A): Sampaio, Operário-MT, Cascavel confirmados; Porto Seguro (BA), Maricá e Abecat corrigidos
- [x] Curadoria 2027 (Séries A–C, 64 clubes) com acessos e rebaixamentos de 2026; 61 com coordenadas
- [x] Fase 3 concluída: site publicado no GitHub Pages, apresentação final e `CONTRIBUTING.md`
- [x] Fase 3: `src/publicar.py`, pasta `site/` e workflow `.github/workflows/pages.yml`; site testado localmente
- [x] Esquema do GeoJSON congelado (v1.0) + `src/validar_geojson.py`; regras visuais documentadas; fase 2 concluída
- [x] Camada de visualização (`data/visualizacao/`): nomes de exibição e estádios de Maringá, Floresta e Goiatuba; mapa com 64 de 64 clubes
- [x] Fase 2: Leaflet escolhido; `src/gerar_mapa.py` gera `output/clubes_2027.geojson` e `output/mapa_2027.html` (61 clubes)
- [x] Relatório de integridade (`docs/relatorio-integridade-2027.md`) e esquema congelado v1.0 com validador
