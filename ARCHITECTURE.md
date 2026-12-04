# Arquitetura

> Documento vivo. Decisões ainda em aberto estão marcadas como **A definir**.

## Visão geral

```
data/curadoria/ (lista conferida com a CBF: clube, série, QID)
                          │
Wikidata (SPARQL) ──► data/raw/ (JSON original)
                          │
                  src/ (processamento)
                          │
                          ▼
                  data/processed/ (CSV)  ──►  output/ (GeoJSON, mapas)
                                                  ▲
                                               assets/
```

## Decisões

| Tema              | Decisão          |
|-------------------|------------------|
| Linguagem         | Python 3.12+     |
| Biblioteca de mapa| **A definir** (fase 2) |
| Fonte principal de dados | Wikidata (CC0), via SPARQL |
| Formato de dados  | CSV em `data/processed/` (editável, revisável); GeoJSON gerado em `output/` |
| Identificador     | QID do Wikidata (ex.: `Q508440`) em todas as entidades |
| Gerenciador de dependências | `venv` + `requirements.txt` |
| Licença do código | MIT (`LICENSE`)  |
| Licença dos dados | CC BY 4.0 (`data/`) |
| Escopo inicial    | Brasil, Séries A–D |
| Série atual de cada clube | Lista de curadoria por temporada (`data/curadoria/divisoes_<ano>.csv`), conferida com as tabelas da CBF |

## Fontes de dados

| Fonte | Licença | Uso |
|---|---|---|
| CBF (tabelas de classificação) | Fatos públicos (lista de participantes) | Quais clubes disputam cada série na temporada |
| Wikidata | CC0 | Principal: clubes, estádios, coordenadas, ligas |
| OpenStreetMap | ODbL | Opcional, futuro (contorno de estádios). Dados derivados ficam sob ODbL |
| openfootball | CC0 | Opcional, futuro (resultados) |
| Wikipedia | CC BY-SA | Não usar por enquanto |
| Transfermarkt, Sofascore e similares | Termos proíbem coleta | **Não usar** |

## Limitações conhecidas

- No Wikidata, a liga do clube (`P118`) mistura ligas atuais e passadas, sem data (só 4 de 171 ligações têm data). Os itens das temporadas (ex.: "Série A de 2026") existem, mas não listam participantes. Por isso a série atual vem da curadoria.
- 4 clubes da Série D de 2026 não têm item no Wikidata; 15 não têm estádio atual; 10 estádios não têm coordenadas.

## Convenções

- `output/` é gerado e não entra no Git.
- `data/raw/` guarda a resposta original da fonte, para reprodutibilidade.
- Dados grandes ou com licença restrita não entram em `data/` sem revisão.
