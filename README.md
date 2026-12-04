# Atlas do Futebol

Projeto open source para mapear o futebol mundial: clubes, estádios, ligas e sua geografia.

> Status: fundação do projeto. O mapa ainda não foi implementado.

## Estrutura

| Pasta     | Conteúdo                                   |
|-----------|--------------------------------------------|
| `src/`    | Código-fonte (Python)                       |
| `data/`   | Dados brutos e tratados (CSV, JSON, GeoJSON) |
| `assets/` | Imagens, ícones, estilos                    |
| `output/` | Arquivos gerados (mapas, relatórios) — não versionado |
| `docs/`   | Documentação complementar                   |

## Documentos

- [ROADMAP.md](ROADMAP.md) — fases do projeto
- [ARCHITECTURE.md](ARCHITECTURE.md) — decisões técnicas
- [TASKS.md](TASKS.md) — tarefas em andamento

## Como usar

Extrair os dados do Wikidata para os clubes da lista de curadoria (Brasil, Séries A–D de 2026):

```powershell
python src/extrair_wikidata.py
```

Lê `data/curadoria/divisoes_2026.csv` (clubes de cada série, conferidos com a CBF) e gera `data/raw/wikidata_clubes_br.json` e os CSVs em `data/processed/` (`clubes.csv`, `estadios.csv`, `ligas.csv`).

## Requisitos

- Git
- Python 3.12+
- GitHub CLI (`gh`) — opcional, para publicar no GitHub
- VS Code — opcional

## Licença

- **Código:** [MIT](LICENSE).
- **Dados** (`data/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR). Fonte principal: [Wikidata](https://www.wikidata.org) (CC0).
