"""Valida o GeoJSON do mapa contra o esquema congelado (docs/esquema-geojson.md, versão 1.0).

Uso:
    python src/validar_geojson.py                          # o clubes_<ano>.geojson mais recente em output/
    python src/validar_geojson.py output/clubes_2027.geojson

Também confere que o GeoJSON embutido em output/mapa_<ano>.html é idêntico ao arquivo e
que os clubes batem com data/processed/clubes.csv. Sai com código 1 se houver erro.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ESQUEMA = "atlas-do-futebol/clubes-geojson/1.0"
RAIZ = Path(__file__).resolve().parent.parent
OUTPUT = RAIZ / "output"
PROCESSED = RAIZ / "data" / "processed"

UFS = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
QID = re.compile(r"^Q\d+$")
MOVIMENTO = re.compile(r"^(permanece|promovido da Série [A-D]|rebaixado da Série [A-D])$")
FONTES = {"wikidata", "camada de visualização"}

TOPO = ["type", "esquema", "name", "features"]
FEATURE = ["type", "geometry", "properties"]
# (nome, tipos aceitos, pode ser null)
PROPRIEDADES = [
    ("cbf_id", int, False),
    ("qid", str, True),
    ("nome_exibicao", str, False),
    ("nome", str, False),
    ("nome_cbf", str, False),
    ("temporada", int, False),
    ("serie", str, False),
    ("liga", str, False),
    ("movimento", str, True),
    ("uf", str, False),
    ("cidade", str, False),
    ("fundacao", int, True),
    ("estadio_qid", str, False),
    ("estadio", str, False),
    ("capacidade", int, True),
    ("fonte_estadio", str, False),
    ("clubes_no_estadio", int, False),
]


def casas_decimais(x: float) -> int:
    s = repr(x)
    return len(s.split(".")[1]) if "." in s and "e" not in s else 0


def validar(caminho: Path, caminho_html: Path | None = None) -> int:
    erros: list[str] = []
    avisos: list[str] = []

    bruto = caminho.read_bytes()
    if b"\r\n" in bruto:
        erros.append("fim de linha CRLF (esperado LF)")
    try:
        g = json.loads(bruto.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"ERRO: {caminho.name} não é JSON UTF-8 válido: {exc}")
        return 1

    if list(g) != TOPO:
        erros.append(f"chaves do topo {list(g)} ≠ {TOPO}")
    if g.get("type") != "FeatureCollection":
        erros.append("type ≠ FeatureCollection")
    if g.get("esquema") != ESQUEMA:
        erros.append(f"esquema {g.get('esquema')!r} ≠ {ESQUEMA!r}")
    m = re.fullmatch(r"clubes_(\d{4})", str(g.get("name", "")))
    if not m:
        erros.append(f"name {g.get('name')!r} fora do padrão clubes_<ano>")
    elif caminho.stem != g["name"]:
        erros.append(f"name {g['name']!r} ≠ nome do arquivo {caminho.stem!r}")
    temporada = int(m.group(1)) if m else None

    features = g.get("features") if isinstance(g.get("features"), list) else []
    nomes_props = [p for p, _, _ in PROPRIEDADES]
    vistos_cbf: set[int] = set()
    vistos_nome: set[str] = set()
    por_estadio: dict[str, int] = {}

    for i, f in enumerate(features):
        p = f.get("properties", {}) if isinstance(f, dict) else {}
        onde = f"feature {i} ({p.get('nome_exibicao', '?')})"
        if not isinstance(f, dict) or list(f) != FEATURE:
            erros.append(f"{onde}: chaves {list(f) if isinstance(f, dict) else type(f)} ≠ {FEATURE}")
            continue
        if f["type"] != "Feature":
            erros.append(f"{onde}: type ≠ Feature")

        geo = f["geometry"]
        if not isinstance(geo, dict) or list(geo) != ["type", "coordinates"] or geo.get("type") != "Point":
            erros.append(f"{onde}: geometry deve ser Point com as chaves type e coordinates")
        else:
            c = geo["coordinates"]
            if (not isinstance(c, list) or len(c) != 2
                    or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in c)):
                erros.append(f"{onde}: coordinates deve ser [longitude, latitude]")
            else:
                lon, lat = c
                if not (-74 < lon < -34 and -34 < lat < 6):
                    erros.append(f"{onde}: coordenada fora do Brasil ({lon}, {lat}); ordem é [lon, lat]")
                if casas_decimais(float(lon)) > 6 or casas_decimais(float(lat)) > 6:
                    erros.append(f"{onde}: mais de 6 casas decimais")

        if list(p) != nomes_props:
            erros.append(f"{onde}: propriedades {list(p)} ≠ {nomes_props}")
            continue
        if isinstance(p["estadio_qid"], str):
            por_estadio[p["estadio_qid"]] = por_estadio.get(p["estadio_qid"], 0) + 1
        if isinstance(p["cbf_id"], (int, str)):
            vistos_cbf.add(int(p["cbf_id"])) if str(p["cbf_id"]).isdigit() else None
        for nome, tipo, nulo in PROPRIEDADES:
            v = p[nome]
            if v is None:
                if not nulo:
                    erros.append(f"{onde}: {nome} não pode ser null")
            elif not isinstance(v, tipo) or isinstance(v, bool):
                erros.append(f"{onde}: {nome} deve ser {tipo.__name__}, veio {type(v).__name__}")
            elif tipo is str and not v.strip():
                erros.append(f"{onde}: {nome} vazio (use null se permitido)")
        if any(e.startswith(onde) for e in erros):
            continue

        if p["cbf_id"] <= 0:
            erros.append(f"{onde}: cbf_id deve ser positivo")
        if sum(1 for o in features if isinstance(o, dict) and o.get("properties", {}).get("cbf_id") == p["cbf_id"]) > 1:
            erros.append(f"{onde}: cbf_id duplicado {p['cbf_id']}")
        if p["nome_exibicao"] in vistos_nome:
            erros.append(f"{onde}: nome_exibicao duplicado")
        vistos_nome.add(p["nome_exibicao"])
        if p["qid"] is not None and not QID.match(p["qid"]):
            erros.append(f"{onde}: qid inválido")
        if not QID.match(p["estadio_qid"]):
            erros.append(f"{onde}: estadio_qid inválido")
        if p["temporada"] != temporada:
            erros.append(f"{onde}: temporada {p['temporada']} ≠ {temporada} do name")
        if p["serie"] not in {"A", "B", "C", "D"}:
            erros.append(f"{onde}: serie inválida")
        if p["movimento"] is not None and not MOVIMENTO.match(p["movimento"]):
            erros.append(f"{onde}: movimento inválido")
        if p["uf"] not in UFS:
            erros.append(f"{onde}: uf inválida")
        if p["fundacao"] is not None and not 1850 <= p["fundacao"] <= (temporada or 9999):
            erros.append(f"{onde}: fundacao fora do intervalo")
        if p["capacidade"] is not None and p["capacidade"] <= 0:
            erros.append(f"{onde}: capacidade deve ser positiva")
        if p["fonte_estadio"] not in FONTES:
            erros.append(f"{onde}: fonte_estadio inválida")
        if p["clubes_no_estadio"] < 1:
            erros.append(f"{onde}: clubes_no_estadio deve ser ≥ 1")

    props_ok = [f["properties"] for f in features
                if isinstance(f, dict) and list(f.get("properties", {})) == nomes_props]
    for p in props_ok:
        if (isinstance(p["estadio_qid"], str) and isinstance(p["clubes_no_estadio"], int)
                and por_estadio.get(p["estadio_qid"]) != p["clubes_no_estadio"]):
            erros.append(f"{p['nome_exibicao']}: clubes_no_estadio={p['clubes_no_estadio']}, "
                         f"mas há {por_estadio.get(p['estadio_qid'])} clubes em {p['estadio_qid']}")
    try:
        chaves = [(p["serie"], p["nome_exibicao"].casefold(), p["cbf_id"]) for p in props_ok]
        if chaves != sorted(chaves):
            erros.append("features fora da ordem (serie, nome_exibicao, cbf_id)")
    except (TypeError, AttributeError):
        pass

    # Coerência com a base
    clubes_csv = PROCESSED / "clubes.csv"
    if clubes_csv.exists():
        with clubes_csv.open(encoding="utf-8", newline="") as fh:
            base = {int(r["cbf_id"]): r for r in csv.DictReader(fh)}
        for p in props_ok:
            r = base.get(p["cbf_id"]) if isinstance(p["cbf_id"], int) else None
            if r is None:
                erros.append(f"{p['nome_exibicao']}: cbf_id {p['cbf_id']} não está em clubes.csv")
            elif (r["serie"], r["uf"], r["qid"] or None) != (p["serie"], p["uf"], p["qid"]):
                erros.append(f"{p['nome_exibicao']}: serie/uf/qid diferem de clubes.csv")
        for cbf_id, r in base.items():
            if cbf_id not in vistos_cbf:
                avisos.append(f"{r['nome_cbf']} está em clubes.csv mas não no mapa")

    # O HTML deve embutir exatamente o mesmo GeoJSON (output/) ou apontar para este arquivo (site/)
    if caminho_html is None:
        caminho_html = caminho.with_name(caminho.name.replace("clubes_", "mapa_").replace(".geojson", ".html"))
    if caminho_html.exists():
        html = caminho_html.read_text(encoding="utf-8")
        m_html = re.search(r"^const FONTE = (.*);$", html, re.M)
        if not m_html:
            erros.append(f"{caminho_html.name}: não encontrei 'const FONTE = ...;'")
        else:
            fonte = json.loads(m_html.group(1).replace("<\\/", "</"))
            if isinstance(fonte, str):
                alvo = (caminho_html.parent / fonte).resolve()
                if "/" in fonte or "\\" in fonte or fonte.startswith("."):
                    erros.append(f"{caminho_html.name}: FONTE deve ser um nome de arquivo na mesma pasta, veio {fonte!r}")
                elif alvo != caminho.resolve():
                    erros.append(f"{caminho_html.name}: carrega {fonte!r}, mas o GeoJSON validado é {caminho.name!r}")
            elif fonte != g:
                erros.append(f"{caminho_html.name}: GeoJSON embutido difere de {caminho.name}")
    else:
        avisos.append(f"{caminho_html.name} não existe; conferência do HTML pulada")

    print(f"Esquema GeoJSON {ESQUEMA}: {caminho.relative_to(RAIZ) if caminho.is_relative_to(RAIZ) else caminho}")
    print(f"{len(features)} clubes; {sum(1 for n in por_estadio.values() if n > 1)} estádio(s) compartilhado(s)")
    for a in avisos:
        print(f"aviso: {a}")
    for e in erros:
        print(f"ERRO: {e}")
    print(f"{len(erros)} erro(s), {len(avisos)} aviso(s)")
    return 1 if erros else 0


def main() -> int:
    if len(sys.argv) > 1:
        caminho = Path(sys.argv[1]).resolve()
    else:
        candidatos = sorted(OUTPUT.glob("clubes_*.geojson"))
        if not candidatos:
            print("ERRO: nenhum output/clubes_*.geojson; rode python src/gerar_mapa.py")
            return 1
        caminho = candidatos[-1]
    return validar(caminho)


if __name__ == "__main__":
    sys.exit(main())
