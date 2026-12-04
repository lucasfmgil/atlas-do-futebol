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

## Requisitos

- Git
- Python 3.12+
- GitHub CLI (`gh`) — opcional, para publicar no GitHub
- VS Code — opcional

## Licença

- **Código:** [MIT](LICENSE).
- **Dados** (`data/`): a definir na fase 1, conforme as fontes usadas (CC BY 4.0 ou ODbL).
