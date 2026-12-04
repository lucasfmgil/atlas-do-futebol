# Como contribuir

Obrigado pelo interesse no **Atlas do Futebol**. Este guia traz o essencial para preparar o ambiente, gerar o mapa e enviar mudanças.

## 1. Clonar o repositório

```powershell
git clone https://github.com/lucasfmgil/atlas-do-futebol.git
cd atlas-do-futebol
```

## 2. Instalar dependências

O projeto usa **apenas a biblioteca padrão do Python**: não há pacotes para instalar. Basta ter:

- Git
- Python 3.12 ou mais recente

## 3. Gerar o mapa localmente

```powershell
python src/gerar_mapa.py
```

Abra `output/mapa_2027.html` no navegador. Para ver o site exatamente como será publicado:

```powershell
python src/publicar.py
python -m http.server 8000 --directory site
```

Depois acesse http://localhost:8000/.

Só rode `python src/extrair_wikidata.py` se a mudança envolver os dados do Wikidata. Ele consulta a internet e reescreve `data/raw/` e `data/processed/`.

## 4. Rodar os validadores

```powershell
python src/validar_dados.py
python src/validar_geojson.py
```

Os dois precisam terminar com **0 erros**. Avisos são permitidos e correspondem a pendências conhecidas, registradas em [docs/pendencias.md](docs/pendencias.md). O `publicar.py` roda as duas validações, e a publicação automática não acontece se alguma falhar.

## 5. Enviar mudanças

1. Crie uma branch a partir da `main`:

   ```powershell
   git switch -c minha-mudanca
   ```

2. Faça a alteração, rode os validadores e gere o mapa para conferir.
3. Faça commits com mensagens claras, em português.
4. Envie a branch e abra um pull request explicando **o que mudou e qual é a fonte** de cada dado novo.

Ao mexer nos dados, observe onde cada coisa vai:

| Mudança | Onde fica |
|---|---|
| Quais clubes disputam cada série | `data/curadoria/divisoes_<ano>.csv`, com fonte da CBF |
| Estádios, coordenadas, fundação | Wikidata, extraídos por `src/extrair_wikidata.py` |
| Nome curto ou estádio que só serve à exibição | `data/visualizacao/` ([docs/camada-visualizacao.md](docs/camada-visualizacao.md)) |

Use só fontes abertas ou fatos públicos. Não colete dados de sites cujos termos proíbem isso, como o Transfermarkt.

## 6. Esquemas congelados

A estrutura dos dados e do GeoJSON está **congelada**:

- [docs/esquema-dados.md](docs/esquema-dados.md): CSVs de `data/curadoria/` e `data/processed/`.
- [docs/esquema-geojson.md](docs/esquema-geojson.md): o GeoJSON do mapa.

Não adicione, renomeie, remova nem reordene colunas ou propriedades sem, **no mesmo pull request**:

1. subir a versão no documento do esquema (1.1 para acréscimos no fim; 2.0 para qualquer outra mudança);
2. atualizar o validador correspondente (`src/validar_dados.py` ou `src/validar_geojson.py`);
3. registrar a mudança na tabela de histórico do documento.

Se uma necessidade couber na camada de visualização, prefira-a: ela não altera os esquemas.

## Licença

Ao contribuir, você concorda que seu código seja publicado sob a licença [MIT](LICENSE) e seus dados sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR).
