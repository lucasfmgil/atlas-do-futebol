# Atlas do Futebol

Projeto open source para mapear o futebol mundial: clubes, estádios, ligas e sua geografia.

> Status: fase 3 — publicação no GitHub Pages (https://lucasfmgil.github.io/atlas-do-futebol/). Mapa interativo com os 64 clubes das Séries A–C de 2027.

## Apresentação

O **Atlas do Futebol** mostra onde o futebol brasileiro joga. A primeira edição traz o mapa interativo dos **64 clubes das Séries A, B e C de 2027**, cada um posicionado no **estádio onde manda seus jogos**.

**[Abrir o mapa →](https://lucasfmgil.github.io/atlas-do-futebol/)**

- **Mapa publicado:** cores e filtro por série; ao clicar num clube, aparecem a cidade, o estádio, a capacidade e quem subiu ou desceu de 2026 para 2027.
- **Base validada:**
  - A composição das séries segue a classificação e os regulamentos da CBF.
  - Estádios e coordenadas vêm do Wikidata.
  - Dados e GeoJSON obedecem a esquemas congelados, conferidos automaticamente.
- **Publicação reproduzível:** o GitHub Pages é atualizado pelo GitHub Actions a cada mudança, só depois de passar pelas validações.
- **Dados abertos:** o GeoJSON do mapa pode ser baixado; código sob MIT e dados sob CC BY 4.0.

Apresentação completa: [docs/apresentacao.md](docs/apresentacao.md).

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
- [CONTRIBUTING.md](CONTRIBUTING.md) — como contribuir

## Como usar

Extrair os dados do Wikidata para os clubes da lista de curadoria (por padrão, a temporada mais recente: 2027, Séries A–C):

```powershell
python src/extrair_wikidata.py
```

Lê `data/curadoria/divisoes_<ano>.csv` (clubes de cada série, conferidos com as tabelas e regulamentos da CBF; `python src/extrair_wikidata.py 2026` usa a temporada 2026) e gera `data/raw/wikidata_clubes_br.json` e os CSVs em `data/processed/` (`clubes.csv`, `estadios.csv`, `ligas.csv`).

Validar os dados contra o esquema congelado ([docs/esquema-dados.md](docs/esquema-dados.md)):

```powershell
python src/validar_dados.py
```

Gerar o mapa interativo e o GeoJSON em `output/`:

```powershell
python src/gerar_mapa.py
```

O gerador valida o GeoJSON contra o esquema congelado ([docs/esquema-geojson.md](docs/esquema-geojson.md)); para validar de novo: `python src/validar_geojson.py`. Depois abra `output/mapa_2027.html` no navegador. Nomes curtos e estádios complementares vêm da camada de visualização ([docs/camada-visualizacao.md](docs/camada-visualizacao.md)); pendências em [docs/pendencias.md](docs/pendencias.md).

Montar o site publicado (pasta `site/`) e testar localmente antes de subir:

```powershell
python src/publicar.py
python -m http.server 8000 --directory site
```

A publicação no GitHub Pages é automática a cada push na `main`; veja [docs/publicacao.md](docs/publicacao.md).

## Requisitos

- Git
- Python 3.12+
- GitHub CLI (`gh`) — opcional, para publicar no GitHub
- VS Code — opcional

## Licença

- **Código:** [MIT](LICENSE).
- **Dados** (`data/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR). Fonte principal: [Wikidata](https://www.wikidata.org) (CC0).
