# Regras visuais do mapa

Implementadas em `src/gerar_mapa.py`. Elas valem só para a tela: nenhuma altera os dados nem o GeoJSON.

## Pontos

- Um círculo por clube, com raio de 7 px e borda escura de 1 px.
- A cor indica a série: A verde `#1b7f3b`, B azul `#1f5fbf`, C laranja `#d9822b`, D roxo `#8a4fbf`.
- O rótulo ao passar o mouse é o `nome_exibicao`.

## Estádios compartilhados

Quando `clubes_no_estadio > 1`, os clubes do mesmo estádio teriam pontos sobrepostos. A regra é:

1. **A posição real não muda.** O GeoJSON guarda a coordenada verdadeira do estádio para todos os clubes que o dividem.
2. **Afastamento só na tela.** Os `n` clubes ficam igualmente espaçados num círculo de **8 px** de raio (`DESLOCAMENTO_PX` em `src/gerar_mapa.py`) ao redor do ponto real.
   - O clube `i` (0, 1, …, n−1) fica no ângulo `2π·i/n`, começando à direita e girando no sentido horário na tela.
   - Com 2 clubes, um fica à direita e o outro à esquerda.
3. **Ordem estável.** `i` segue a ordem das features no GeoJSON (série, depois nome de exibição). Por isso cada clube ocupa sempre o mesmo lado.
4. **Constante em qualquer zoom.** O afastamento é medido em pixels e recalculado a cada mudança de zoom. Os pontos ficam visíveis lado a lado tanto no mapa do Brasil inteiro quanto no zoom de rua, e no zoom de rua ficam a poucos metros do estádio.
5. **Popup informa.** O popup do clube mostra "Divide com", seguido dos outros clubes do mesmo estádio.

Casos atuais (2027):

| Estádio | Clubes |
|---|---|
| Maracanã (Jornalista Mário Filho) | Flamengo (A), Fluminense (A) |
| Serra Dourada | Vila Nova (A), Goiás (B) |
| Presidente Vargas (Fortaleza) | Ceará (B), Floresta (C) |

## Estádio vindo da camada de visualização

Quando `fonte_estadio = "camada de visualização"`, o popup acrescenta uma nota ao nome do estádio: o Wikidata não liga o clube ao estádio, e o vínculo vem de `data/visualizacao/estadios_complementares.csv`.

## Mapa de fundo e créditos

- O mapa de fundo é o OpenStreetMap padrão (tiles públicos).
- O rodapé dá crédito ao OpenStreetMap, ao Wikidata (CC0) e à CBF.
- Ao abrir, o mapa se enquadra em todos os clubes. O filtro por série fica no canto superior direito.
