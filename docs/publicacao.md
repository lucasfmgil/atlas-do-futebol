# Publicação no GitHub Pages

## Estratégia

**GitHub Actions monta e publica o site a cada push.** Nenhum arquivo gerado vai para o Git.

```
data/ (versionado) ──► src/publicar.py ──► site/ (gerado, ignorado pelo Git) ──► GitHub Pages
                         │
                         ├─ valida a base (esquema dos dados v1.0)
                         ├─ monta o GeoJSON (sem internet; usa só data/)
                         └─ valida o GeoJSON publicado (esquema GeoJSON v1.0)
```

- **Pasta de publicação separada:** `site/`, recriada do zero a cada build. Contém apenas `index.html`, `clubes_<ano>.geojson` e `.nojekyll`.
- **Mesmo script local e na nuvem:** `.github/workflows/pages.yml` roda `python src/publicar.py`, o mesmo comando usado localmente. Se a validação falhar, nada é publicado.
- **Reproduzível:** o build usa só a biblioteca padrão do Python 3.12 e os arquivos versionados em `data/`. Ele **não** consulta o Wikidata. A extração (`src/extrair_wikidata.py`) continua manual, e o resultado é revisado e versionado antes de publicar.
- **Quando publica:**
  - automaticamente, a cada push na `main` que altera `data/`, `src/` ou o workflow;
  - manualmente, pela aba **Actions → Publicar mapa → Run workflow**.

## Como o HTML carrega os dados

| Onde | Como o GeoJSON chega ao mapa | Por quê |
|---|---|---|
| `site/index.html` (publicado) | `fetch("clubes_<ano>.geojson")`, arquivo na mesma pasta | O GeoJSON publicado é o mesmo que o mapa usa, e qualquer pessoa pode baixá-lo (link "baixar GeoJSON") |
| `output/mapa_<ano>.html` (local) | embutido no HTML | Abre com duplo clique, sem servidor |

O validador confere os dois casos. No site, o `index.html` precisa apontar para o arquivo validado, na mesma pasta. Se o arquivo não carregar, o mapa mostra uma mensagem de erro em vez de ficar vazio.

## Configuração única no GitHub (feita uma vez)

O Pages precisa usar o GitHub Actions como fonte. Há duas formas:

- **Pelo site:** repositório → **Settings → Pages → Build and deployment → Source: GitHub Actions**.
- **Pelo terminal:**

  ```powershell
  gh api -X POST repos/lucasfmgil/atlas-do-futebol/pages -f build_type=workflow
  ```

O endereço público será **https://lucasfmgil.github.io/atlas-do-futebol/**.

## Como publicar

1. Altere os dados ou o código e rode o teste local (abaixo).
2. Faça o commit e o push para a `main`.
3. Acompanhe em **Actions → Publicar mapa (GitHub Pages)**. O job `build` valida e monta `site/`, e o `deploy` publica.

## Como testar localmente antes de subir

```powershell
python src/publicar.py
```

```powershell
python -m http.server 8000 --directory site
```

Abra http://localhost:8000/ e confira:

- o título mostra "64 clubes no mapa · baixar GeoJSON";
- o filtro mostra Série A (20), B (20) e C (24);
- clicar num clube abre o popup.

É preciso usar o servidor, e não abrir `site/index.html` com duplo clique: o navegador bloqueia `fetch` em arquivos locais (`file://`). Para ver o mapa sem servidor, use `output/mapa_<ano>.html`, gerado por `python src/gerar_mapa.py`.

## Dependências externas em tempo de uso

| Recurso | Origem | Observação |
|---|---|---|
| Leaflet 1.9.4 | unpkg.com | Versão fixa, com verificação de integridade (SRI) |
| Mapa de fundo | tile.openstreetmap.org | Uso leve; com tráfego alto, trocar de provedor |
