# Pendências

Atualizado em 2026-12-04 · Temporada do mapa: 2027 (Séries A–C)

## Clubes fora do mapa

Estes clubes estão na curadoria de 2027, mas **não aparecem no mapa** (`output/mapa_2027.html`) nem no GeoJSON (`output/clubes_2027.geojson`), porque o Wikidata não informa o estádio deles (propriedade `P115`, "estádio-sede"). Sem estádio não há coordenada.

| Clube | Série 2027 | QID no Wikidata | Motivo | Como resolver |
|---|---|---|---|---|
| Maringá FC | B | [Q110761985](https://www.wikidata.org/wiki/Q110761985) | Sem estádio-sede no Wikidata | Cadastrar o estádio no Wikidata (Willie Davids, que aparece como mandante na Série C 2026) ou definir o estádio na curadoria |
| Floresta | C | [Q10282853](https://www.wikidata.org/wiki/Q10282853) | Sem estádio-sede no Wikidata | Idem, conferindo o estádio usado como mandante na Série C 2026 |
| Goiatuba | C | [Q3109914](https://www.wikidata.org/wiki/Q3109914) | Sem estádio-sede no Wikidata | Idem (Divino Garcia Rosa aparece como mandante na Série D 2026) |

Definir o estádio na curadoria exigiria uma coluna nova em `divisoes_<ano>.csv`, o que muda o esquema congelado (v1.0). **Não fazer sem aprovação.** A alternativa que não mexe no esquema é cadastrar o estádio no Wikidata e rodar a extração de novo.

## Dados com dúvida

| Item | Situação |
|---|---|
| Goiatuba x São José-RS (6º promovido da Série D 2026) | Deduzido pela regra de desempate (melhor campanha) e pelo mando do jogo de volta. Confirmar com fonte explícita da CBF. Se o promovido for o São José, troca-se a linha em `divisoes_2027.csv`. |
| Série D 2027 | Não existe ainda: os participantes saem dos estaduais e de critérios da CBF não publicados. |

## Para a versão final do mapa

| Pendência | Impacto |
|---|---|
| Nome de exibição dos clubes | O mapa usa `nome_cbf` ("ITUANO FC", "Vasco da Gama Saf") com a UF para distinguir os dois "Botafogo". Um nome curto padronizado exige uma coluna nova (mudança de esquema). |
| Estádios compartilhados | Hoje os pontos são afastados ~8 px na tela, mantendo a coordenada real no GeoJSON. Validar se essa é a regra visual desejada. |
| Formato do GeoJSON | As propriedades do GeoJSON em `output/` ainda não fazem parte do esquema congelado. Congelar antes de publicar ou de terceiros consumirem o arquivo. |
| Publicação | O mapa ainda não está publicado (fase 3, GitHub Pages). |
| Mapa de fundo | Usa os tiles públicos do OpenStreetMap, adequados para uso leve. Com tráfego alto, trocar por um provedor próprio. |
| Capacidade e fundação | Faltam em 7 estádios e 4 clubes; o popup mostra "—". |
