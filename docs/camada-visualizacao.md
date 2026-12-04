# Camada de visualização

Arquivos em `data/visualizacao/`, usados **apenas** por `src/gerar_mapa.py`.

Esta camada **não faz parte do esquema congelado** (`docs/esquema-dados.md`, v1.0): não altera nenhuma coluna de `data/curadoria/` nem de `data/processed/`, e o validador (`src/validar_dados.py`) não depende dela. Ela pode ser apagada sem quebrar a base. O mapa só volta a usar a grafia da CBF e deixa fora os clubes sem estádio.

## `nomes_exibicao.csv`

| Coluna | Regra |
|---|---|
| `cbf_id` | ID do clube na CBF (o mesmo de `data/curadoria/`) |
| `nome_exibicao` | nome curto usado nos rótulos do mapa |

Convenção (do projeto, não de uma fonte externa):

1. O nome popular usado na imprensa ("Vasco", "Bragantino", "Sport"), sem "SAF", "FC" ou caixa alta.
2. Sufixo `-UF` quando o nome popular é compartilhado com outro clube conhecido: Botafogo-SP, Botafogo-PB, Atlético-MG, Atlético-GO, Athletico-PR, América-MG, Operário-PR, Nacional-AM, Barra-SC, Ypiranga-RS. O Botafogo do Rio fica só "Botafogo".

Sem linha para um clube, o mapa usa `nome_cbf`.

## `estadios_complementares.csv`

Estádio para clubes cujo item no Wikidata **não tem** estádio-sede (`P115`). É usado só quando `data/processed/clubes.csv` não tem `estadio_qid` para o clube. Se o Wikidata passar a ter o estádio, a extração normal prevalece e a linha daqui é ignorada; o gerador avisa quando isso acontece.

| Coluna | Regra |
|---|---|
| `cbf_id` | ID do clube na CBF |
| `estadio_qid` | QID do estádio no Wikidata |
| `estadio` | nome do estádio |
| `latitude`, `longitude` | graus decimais WGS84, copiados do `P625` do estádio no Wikidata |
| `capacidade` | copiada do `P1083` do estádio no Wikidata |
| `fonte_coordenadas` | de onde vieram as coordenadas |
| `evidencia_mando` | por que este estádio é o do clube (fonte explícita) |

No mapa e no GeoJSON, esses clubes trazem `fonte_estadio = "camada de visualização"`, e o popup informa isso.
