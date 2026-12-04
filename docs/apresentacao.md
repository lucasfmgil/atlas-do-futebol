# Atlas do Futebol — Apresentação

**Mapa interativo:** https://lucasfmgil.github.io/atlas-do-futebol/

## O que é

O Atlas do Futebol é um projeto open source que mapeia a geografia do futebol: clubes, estádios e ligas. A primeira edição é dedicada ao **futebol brasileiro**. Ela mostra os **64 clubes das Séries A, B e C de 2027**, cada um no **estádio onde manda seus jogos**.

## O que o mapa mostra

- **Um ponto por clube,** na coordenada do seu estádio mandante, com cores por série: A verde, B azul, C laranja.
- **Filtro por série** e enquadramento automático em todo o país.
- **Ficha de cada clube:**
  - nome oficial;
  - cidade e UF;
  - estádio e capacidade;
  - ano de fundação;
  - movimento de 2026 para 2027 (promovido, rebaixado ou permanece);
  - link para o Wikidata.
- **Estádios compartilhados:**
  - Maracanã: Flamengo e Fluminense.
  - Serra Dourada: Vila Nova e Goiás.
  - Presidente Vargas: Ceará e Floresta.

  Esses clubes aparecem lado a lado, sem que a coordenada real seja alterada. A ficha indica com quem o estádio é dividido.

- **Download do GeoJSON** com todos os clubes, para quem quiser reutilizar os dados.

## Como a base foi construída

| Etapa | Fonte | Como foi feita |
|---|---|---|
| Quem joga cada série em 2027 | CBF | Classificação final de 2026 e regulamentos das competições (acessos e rebaixamentos) |
| Estádio mandante e coordenadas | Wikidata (CC0) | Extraídos automaticamente. Para 3 clubes sem estádio no Wikidata, o mandante foi definido pelo histórico de jogos da CBF |
| Nomes de exibição | Projeto | Nome curto padronizado, como "Atlético-MG" e "Botafogo-SP" |

## Qualidade e validação

- **Esquemas congelados:** os dados (`docs/esquema-dados.md`) e o GeoJSON do mapa (`docs/esquema-geojson.md`) seguem esquemas versionados. Uma mudança de estrutura exige uma nova versão.
- **Validadores automáticos:** conferem tipos, valores permitidos, coordenadas e a coerência entre dados, GeoJSON e página publicada. Rodam antes de toda publicação.
- **Transparência:** cada dado deduzido, e não lido de uma fonte, está identificado. As dúvidas em aberto ficam registradas em `docs/pendencias.md`.

## Publicação

O site é publicado no **GitHub Pages** pelo **GitHub Actions**. A cada mudança nos dados ou no código, o site é montado e validado e, só então, publicado. A publicação usa apenas os dados versionados no repositório, por isso o resultado é reproduzível. Detalhes em `docs/publicacao.md`.

## Próximos passos

- Incluir a Série D de 2027 quando a CBF divulgar os participantes.
- Resolver as confirmações externas registradas em `docs/pendencias.md`.
- Expandir o atlas para outros países e competições.

## Licença

- **Código:** MIT.
- **Dados:** CC BY 4.0. A fonte principal é o Wikidata (CC0).
- **Mapa de fundo:** © colaboradores do OpenStreetMap.
