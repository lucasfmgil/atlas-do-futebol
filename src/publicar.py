"""Monta a pasta de publicação site/ para o GitHub Pages.

Uso:
    python src/publicar.py

Passos (para no primeiro erro):
    1. valida a base contra o esquema congelado (src/validar_dados.py);
    2. monta o GeoJSON a partir de data/processed/ + data/visualizacao/ (sem acessar a internet);
    3. recria site/ com index.html, clubes_<ano>.geojson e .nojekyll;
    4. valida o GeoJSON publicado e confere que o index.html carrega exatamente esse arquivo.

site/ é gerado e não vai para o Git. O GitHub Actions (.github/workflows/pages.yml) roda este
mesmo script e publica site/. Ver docs/publicacao.md.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gerar_mapa  # noqa: E402
import validar_dados  # noqa: E402
import validar_geojson  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SITE = RAIZ / "site"
MARCA = ".gerado-por-publicar"


def limpar_site() -> None:
    """Apaga site/ só se ele foi criado por este script (tem o arquivo-marca)."""
    if SITE.exists():
        if not (SITE / MARCA).exists():
            raise SystemExit(f"ERRO: {SITE} existe e não foi gerado por publicar.py; não vou apagar.")
        shutil.rmtree(SITE)
    SITE.mkdir()
    (SITE / MARCA).write_text("Pasta gerada por src/publicar.py. Pode apagar.\n", encoding="utf-8")


def main() -> int:
    print("== 1. Validação da base (esquema dos dados v1.0)")
    if validar_dados.main() != 0:
        print("ERRO: a base não passou na validação; nada foi publicado.")
        return 1

    print("\n== 2. Montagem do GeoJSON")
    geojson, fora = gerar_mapa.montar_geojson()
    temporada = geojson["name"].split("_")[-1]
    nome_geo = f"clubes_{temporada}.geojson"
    print(f"{len(geojson['features'])} clubes no mapa; {len(fora)} fora")

    print("\n== 3. Pasta site/")
    limpar_site()
    gerar_mapa.gravar_geojson(geojson, SITE / nome_geo)
    (SITE / "index.html").write_text(gerar_mapa.gerar_html(geojson, fora, fonte=nome_geo),
                                     encoding="utf-8", newline="\n")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")  # serve os arquivos como estão, sem Jekyll
    for p in sorted(SITE.iterdir()):
        print(f"  site/{p.name} ({p.stat().st_size:,} bytes)".replace(",", "."))

    print("\n== 4. Validação do que será publicado")
    if validar_geojson.validar(SITE / nome_geo, SITE / "index.html") != 0:
        print("ERRO: o site gerado não passou na validação.")
        return 1

    print("\nPronto. Teste local: python -m http.server 8000 --directory site  →  http://localhost:8000/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
