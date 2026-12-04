# Esquema dos dados — versão 1.0 (congelada)

Congelado em 2026-12-04. A partir desta versão, os nomes, a ordem e o significado das colunas abaixo não mudam sem:

1. subir a versão deste documento (1.1 quando só adiciona colunas no fim; 2.0 quando renomeia, remove ou muda significado);
2. atualizar `src/validar_dados.py`;
3. registrar a mudança na tabela de histórico no fim deste arquivo.

O validador confere tudo isto automaticamente:

```powershell
python src/validar_dados.py
```

Regras gerais: CSV em UTF-8, fim de linha LF, separador vírgula, primeira linha com o cabeçalho. Campo vazio = valor desconhecido.

## `data/curadoria/divisoes_<ano>.csv` — curadoria (editada à mão)

Uma linha por clube na temporada. É a fonte de verdade sobre quais clubes existem e em que série estão.

| # | Coluna | Tipo | Obrigatória | Regra |
|---|---|---|---|---|
| 1 | `temporada` | ano | sim | igual ao `<ano>` do nome do arquivo |
| 2 | `serie` | texto | sim | `A`, `B`, `C` ou `D` |
| 3 | `grupo_1a_fase` **ou** `movimento` | texto | não | `grupo_1a_fase`: grupo da 1ª fase (temporada já disputada). `movimento`: `permanece`, `promovido da Série X` ou `rebaixado da Série X` (temporada derivada da anterior) |
| 4 | `cbf_id` | inteiro | sim | ID do clube no site da CBF; único no arquivo |
| 5 | `nome_cbf` | texto | sim | grafia exatamente como na CBF |
| 6 | `uf` | texto | sim | uma das 27 siglas de UF |
| 7 | `cidade` | texto | sim | município sede do clube |
| 8 | `wikidata_qid` | texto | não | `Q` + dígitos; único no arquivo; vazio = sem item no Wikidata |
| 9 | `revisar` | texto | não | `sim` ou vazio |
| 10 | `observacao` | texto | não | origem da informação e dúvidas; obrigatória quando `revisar=sim` |

## `data/processed/clubes.csv` — gerado

Uma linha por clube da curadoria usada na última extração.

| # | Coluna | Tipo | Regra |
|---|---|---|---|
| 1 | `qid` | texto | QID do clube ou vazio |
| 2 | `cbf_id` | inteiro | único |
| 3 | `nome` | texto | rótulo do Wikidata; `nome_cbf` quando não há QID |
| 4 | `nome_cbf` | texto | copiado da curadoria |
| 5 | `serie` | texto | `A`–`D` |
| 6 | `temporada` | ano | |
| 7 | `movimento` | texto | copiado da curadoria; vazio em temporadas sem a coluna |
| 8 | `uf` | texto | sigla de UF |
| 9 | `cidade` | texto | copiado da curadoria |
| 10 | `fundacao` | ano | ou vazio |
| 11 | `estadio_qid` | texto | QID que existe em `estadios.csv`, ou vazio |
| 12 | `outros_estadios_qid` | texto | QIDs separados por `;`, todos em `estadios.csv` |

## `data/processed/estadios.csv` — gerado

| # | Coluna | Tipo | Regra |
|---|---|---|---|
| 1 | `qid` | texto | único |
| 2 | `nome` | texto | rótulo do Wikidata |
| 3 | `latitude` | decimal | WGS84, entre −34 e 6, ou vazio |
| 4 | `longitude` | decimal | WGS84, entre −74 e −34, ou vazio; vazio junto com `latitude` |
| 5 | `capacidade` | inteiro | ou vazio |
| 6 | `cidade_qid` | texto | QID do `P131` do Wikidata, ou vazio |
| 7 | `cidade` | texto | rótulo do `P131`; pode ser bairro, município ou estado (não padronizado) |

## `data/processed/ligas.csv` — gerado

| # | Coluna | Tipo | Regra |
|---|---|---|---|
| 1 | `serie` | texto | `A`–`D`, único |
| 2 | `qid` | texto | QID da liga no Wikidata |
| 3 | `nome` | texto | nome da competição |

## Definição de "pronto para o mapa"

Um clube está pronto quando tem `estadio_qid` e o estádio tem `latitude` e `longitude`.

## Histórico

| Versão | Data | Mudança |
|---|---|---|
| 1.0 | 2026-12-04 | Primeira versão congelada |
