# Relatório de integridade da base — temporada 2027

Data: 2026-12-04 · Base: `data/curadoria/divisoes_2027.csv` + `data/processed/` (Séries A–C, 64 clubes)

## 1. Clubes prontos para o mapa

**61 de 64** (95%). Um clube está pronto quando tem QID no Wikidata, estádio atual e coordenadas do estádio.

| Série | Clubes | Prontos |
|---|---|---|
| A | 20 | 20 |
| B | 20 | 19 |
| C | 24 | 22 |

Verificação de posição: as coordenadas dos 61 estádios ficam dentro do Brasil e, em 60 casos, a até 15 km da sede do clube no Wikidata. A exceção é o Corinthians (16,3 km, Neo Química Arena em Itaquera), o que é esperado.

## 2. Clubes sem coordenadas

Nenhum estádio cadastrado está sem coordenadas. Os 3 clubes fora do mapa estão sem coordenadas porque **não têm estádio** (item 3).

## 3. Clubes sem estádio confirmado

| Clube | Série 2027 | QID | Situação |
|---|---|---|---|
| Maringá FC | B | Q110761985 | Wikidata sem estádio-sede (`P115`) |
| Floresta | C | Q10282853 | Wikidata sem estádio-sede |
| Goiatuba | C | Q3109914 | Wikidata sem estádio-sede |

Atenção também a:
- **Estádios compartilhados:** Maracanã (Flamengo e Fluminense) e Serra Dourada (Goiás e Vila Nova). No mapa, os pontos de cada par vão se sobrepor.
- **Clubes com mais de um estádio atual no Wikidata:** Atlético Mineiro (usado: Arena MRV) e Atlético Goianiense (usado: Antônio Accioly). O estádio principal é o de rank preferido no Wikidata.

## 4. Padronização dos campos

### Padronizados

| Campo | Regra |
|---|---|
| `qid`, `estadio_qid`, `cidade_qid` | `Q` + dígitos (Wikidata) |
| `cbf_id` | inteiro, ID do clube no site da CBF |
| `serie` | `A`, `B`, `C` ou `D` |
| `temporada` | ano com 4 dígitos |
| `movimento` | `permanece`, `promovido da Série X`, `rebaixado da Série X` |
| `uf` | sigla de 2 letras de uma das 27 UFs |
| `latitude`, `longitude` | graus decimais, WGS84, ponto como separador |
| `capacidade` | inteiro (maior valor registrado no Wikidata) |
| `fundacao` | ano com 4 dígitos |
| Arquivos | CSV UTF-8, fim de linha LF, ordenação estável |

### Ainda precisam de padronização

| Campo | Problema |
|---|---|
| `nome_cbf` | Grafia crua da CBF, com caixa e sufixos inconsistentes ("ITUANO FC", "Vasco da Gama Saf", "Botafogo Pb Saf"). Dois clubes se chamam "Botafogo". Falta um nome de exibição. |
| `nome` | Nome oficial completo do Wikidata ("Sport Club Corinthians Paulista"), longo demais para rótulos. |
| `cidade` (estádio) | Vem do `P131` do Wikidata, que mistura município, bairro ("Maracanã", "Itaquera") e estado ("Amazonas"). Diverge da cidade do clube em 17 casos. |
| `cidade` e `uf` (clube) | Preenchidos à mão, sem QID do município. |
| `latitude`, `longitude` | Precisão varia de 3 a 9 casas decimais. |
| `capacidade` | Falta em 7 estádios e não tem data de referência. |
| `fundacao` | Falta em 4 clubes (Athletic, Maringá, Amazonas, Barra). |

## 5. Origem das decisões

### Fonte explícita

| Decisão | Fonte |
|---|---|
| Clubes de cada série em 2026 | Tabelas de classificação no site da CBF |
| Classificação final de 2026 e resultados dos mata-matas | Site da CBF |
| Quantos sobem e descem em cada série | Regulamentos (REC) de 2026: A art. 8º; B art. 5º; C arts. 5º e 42; D art. 6º |
| Nome oficial e UF dos clubes da Série D 2026 | REC Série D 2026, Anexo A |
| Estádio, coordenadas, capacidade, fundação, nome completo | Wikidata (CC0) |

### Deduzido

| Decisão | Como foi deduzido | Risco |
|---|---|---|
| Composição de 2027 (A–C) | Classificação de 2026 + regras dos RECs | Baixo; não houve lista oficial da CBF |
| Série C 2027 com 24 clubes | Conta: 20 − 4 promovidos − 2 rebaixados + 4 da B + 6 da D | Baixo |
| Goiatuba promovido em vez do São José-RS | Empate em pontos e saldo; o desempate é a melhor campanha; o Goiatuba teve o mando da volta, que cabe ao de melhor campanha | **Médio** — marcado com `revisar=sim` |
| Ligação clube → QID do Wikidata | Comparação automática de nome e cidade + revisão manual | Baixo para A–C; validado pela distância estádio–sede |
| `uf` e `cidade` dos clubes das Séries A–C | Conhecimento prévio; a CBF não publica nas tabelas | Baixo |
| Estádio principal quando há mais de um | Rank preferido no Wikidata | Baixo |

## 6. Pendências que impedem um mapa preciso

1. **3 clubes sem estádio** (Maringá, Floresta, Goiatuba): ficam fora do mapa até que o estádio seja cadastrado ou definido em curadoria.
2. **Goiatuba x São José-RS:** confirmar o 6º promovido da Série D com fonte explícita.
3. **Série D 2027 inexistente:** o mapa de 2027 cobre só as Séries A–C.
4. **Nome de exibição:** sem ele, os rótulos mostram "Botafogo" duas vezes ou nomes oficiais longos.
5. **Estádios compartilhados:** é preciso uma regra visual para pontos sobrepostos.

Não impedem o mapa: capacidade e fundação faltantes, `cidade` do estádio e precisão variável das coordenadas (todas têm ao menos 3 casas decimais, cerca de 100 m).
