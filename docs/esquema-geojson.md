# Esquema do GeoJSON — versão 1.0 (congelada)

Identificador: `atlas-do-futebol/clubes-geojson/1.0` · Congelado em 2026-12-04

Arquivo: `output/clubes_<ano>.geojson`, gerado por `src/gerar_mapa.py`. A mesma estrutura vai embutida em `output/mapa_<ano>.html`. É o formato que o mapa e qualquer consumidor externo (fase 3) devem esperar.

Validação automática (o gerador também a executa ao final e falha se houver erro):

```powershell
python src/validar_geojson.py
```

Este esquema é independente do esquema dos dados (`docs/esquema-dados.md`). Mudanças seguem a mesma política: 1.1 quando só adiciona propriedades no fim; 2.0 quando renomeia, remove, muda tipo ou significado. Atualize `ESQUEMA_GEOJSON` em `src/gerar_mapa.py`, `ESQUEMA` em `src/validar_geojson.py` e o histórico abaixo.

## Arquivo

- JSON em UTF-8, fim de linha LF, conforme o GeoJSON (RFC 7946). As coordenadas estão em WGS84.
- Chaves do topo, nesta ordem: `type`, `esquema`, `name`, `features`.

| Chave | Valor |
|---|---|
| `type` | `"FeatureCollection"` |
| `esquema` | `"atlas-do-futebol/clubes-geojson/1.0"` (membro estrangeiro permitido pela RFC 7946) |
| `name` | `"clubes_<ano>"`, igual ao nome do arquivo |
| `features` | lista de clubes, ordenada por `serie`, `nome_exibicao` (sem diferenciar maiúsculas) e `cbf_id` |

## Feature

Chaves, nesta ordem: `type` (`"Feature"`), `geometry`, `properties`.

`geometry` é sempre `{"type": "Point", "coordinates": [longitude, latitude]}`:

- **longitude primeiro**, como manda o GeoJSON;
- no máximo 6 casas decimais;
- dentro do Brasil (longitude entre −74 e −34, latitude entre −34 e 6);
- é a coordenada **real do estádio**. O afastamento visual de estádios compartilhados não altera este valor (`docs/regras-visuais.md`).

## Propriedades

Todas presentes, nesta ordem. "null?" indica se o valor pode ser `null`.

| # | Propriedade | Tipo | null? | Significado / regra |
|---|---|---|---|---|
| 1 | `cbf_id` | inteiro | não | ID do clube na CBF; único; chave para `data/` |
| 2 | `qid` | texto | sim | QID do clube no Wikidata (`Q` + dígitos) |
| 3 | `nome_exibicao` | texto | não | nome curto do mapa (`data/visualizacao/nomes_exibicao.csv`, ou `nome_cbf`); único |
| 4 | `nome` | texto | não | nome oficial (rótulo do Wikidata) |
| 5 | `nome_cbf` | texto | não | grafia da CBF |
| 6 | `temporada` | inteiro | não | igual ao ano de `name` |
| 7 | `serie` | texto | não | `A`, `B`, `C` ou `D` |
| 8 | `liga` | texto | não | nome da competição |
| 9 | `movimento` | texto | sim | `permanece`, `promovido da Série X`, `rebaixado da Série X`; `null` em temporadas sem essa informação |
| 10 | `uf` | texto | não | sigla de uma das 27 UFs |
| 11 | `cidade` | texto | não | município sede do clube (curadoria) |
| 12 | `fundacao` | inteiro | sim | ano de fundação |
| 13 | `estadio_qid` | texto | não | QID do estádio no Wikidata |
| 14 | `estadio` | texto | não | nome do estádio |
| 15 | `capacidade` | inteiro | sim | lugares, maior valor no Wikidata (> 0) |
| 16 | `fonte_estadio` | texto | não | `wikidata` (extração normal) ou `camada de visualização` (`estadios_complementares.csv`) |
| 17 | `clubes_no_estadio` | inteiro | não | quantos clubes do arquivo usam o mesmo `estadio_qid` (≥ 1) |

Textos não podem ser vazios: quando a propriedade aceita, a ausência é `null`.

## Coerência verificada pelo validador

- Cada `cbf_id` existe em `data/processed/clubes.csv`, com a mesma `serie`, `uf` e `qid`.
- Clubes de `clubes.csv` ausentes do mapa geram **aviso**, não erro.
- `clubes_no_estadio` bate com a contagem real por `estadio_qid`.
- O GeoJSON embutido em `mapa_<ano>.html` é idêntico ao arquivo.

## Exemplo

```json
{
 "type": "Feature",
 "geometry": {"type": "Point", "coordinates": [-49.276944, -25.448333]},
 "properties": {
  "cbf_id": 20052, "qid": "Q506832", "nome_exibicao": "Athletico-PR",
  "nome": "Club Athletico Paranaense", "nome_cbf": "Athletico Paranaense",
  "temporada": 2027, "serie": "A", "liga": "Campeonato Brasileiro Série A",
  "movimento": "permanece", "uf": "PR", "cidade": "Curitiba", "fundacao": 1924,
  "estadio_qid": "Q606803", "estadio": "Estádio Mário Celso Petraglia",
  "capacidade": 42372, "fonte_estadio": "wikidata", "clubes_no_estadio": 1
 }
}
```

## Histórico

| Versão | Data | Mudança |
|---|---|---|
| 1.0 | 2026-12-04 | Primeira versão congelada |
