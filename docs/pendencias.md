# Pendências

Atualizado em 2026-12-04 · Temporada do mapa: 2027 (Séries A–C) · Esquema dos dados: v1.0 (inalterado)

## Resolvido

### Os 3 clubes sem estádio voltaram ao mapa

O Wikidata não liga estes clubes a um estádio (falta a propriedade `P115`), mas os estádios existem no Wikidata com coordenadas. O vínculo foi feito na **camada de visualização** (`data/visualizacao/estadios_complementares.csv`, ver `docs/camada-visualizacao.md`), sem alterar o esquema congelado.

| Clube | Série 2027 | Estádio usado | Coordenadas | Evidência do mando |
|---|---|---|---|---|
| Maringá FC | B | Willie Davids ([Q5402185](https://www.wikidata.org/wiki/Q5402185)) | Wikidata `P625` | CBF: 13 jogos no Willie Davids no histórico da Série C 2026 |
| Floresta | C | Presidente Vargas, Fortaleza ([Q10277413](https://www.wikidata.org/wiki/Q10277413)) | Wikidata `P625` | CBF: 9 jogos no Presidente Vargas e 4 no Domingão (Horizonte) na Série C 2026 |
| Goiatuba | C | Divino Garcia Rosa ([Q10276875](https://www.wikidata.org/wiki/Q10276875)) | Wikidata `P625` | CBF: 10 jogos no Divino Garcia Rosa no histórico da Série D 2026 |

No mapa, o popup desses clubes avisa que o estádio vem da camada de visualização, e o GeoJSON marca `fonte_estadio = "camada de visualização"`.

### Nome de exibição

`data/visualizacao/nomes_exibicao.csv` dá um nome curto aos 64 clubes de 2027 ("Vasco", "Atlético-MG", "Botafogo-SP", "Botafogo-PB"), usado nos rótulos e popups. Não há mais nomes repetidos. A grafia da CBF (`nome_cbf`) continua intacta nos dados.

### Fechamento da fase 2

- Formato do GeoJSON congelado: `docs/esquema-geojson.md` (v1.0), validado por `src/validar_geojson.py`.
- Regra visual dos estádios compartilhados documentada em `docs/regras-visuais.md` (Maracanã, Serra Dourada, Presidente Vargas).

## Depende de confirmação externa

| Item | O que falta | Como confirmar |
|---|---|---|
| Goiatuba x São José-RS (6º promovido da Série D 2026) | Dedução pela regra de desempate (melhor campanha) e pelo mando do jogo de volta | Tabela da Série C 2027 ou comunicado da CBF. Se for o São José, trocar a linha em `divisoes_2027.csv` |
| Série D 2027 | Lista de participantes | Regulamento da Série D 2027 (CBF) |
| Estádio do Floresta | O clube usou dois estádios em 2026 (Presidente Vargas e Domingão); adotado o mais frequente | Termo de Indicação de Estádio 2027 do clube ou tabela da Série C 2027 |
| Estádios dos 3 clubes no Wikidata | Os itens dos clubes não têm `P115` | Cadastrar `P115` no Wikidata (edição pública, feita por uma conta do usuário). Depois disso, a extração normal passa a cobrir os 3, e a camada complementar deixa de ser usada |

## Ainda em aberto (decisão do projeto)

| Item | Situação |
|---|---|
| Nomes de exibição | Convenção do projeto, não de fonte externa. Revisar se algum nome deve mudar |
| Estádio do Ceará | O Wikidata registra o Presidente Vargas como estádio do Ceará, que divide o ponto com o Floresta; o Ceará manda muitos jogos no Castelão. Conferir no Wikidata |
| Publicação | Pronta para publicar; falta ativar o Pages no GitHub (`docs/publicacao.md`) |
| Mapa de fundo | Tiles públicos do OpenStreetMap, adequados para uso leve |
| Capacidade e fundação | Faltam em alguns estádios e clubes; o popup mostra "—" |
