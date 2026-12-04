"""Extrai do Wikidata os dados dos clubes da lista de curadoria (Brasil, Séries A–D).

Uso:
    python src/extrair_wikidata.py          # usa a temporada mais recente em data/curadoria/
    python src/extrair_wikidata.py 2026     # usa data/curadoria/divisoes_2026.csv

Lê:
    data/curadoria/divisoes_<ano>.csv  clubes da temporada, conferidos com a CBF, com o QID do Wikidata

Gera:
    data/raw/wikidata_clubes_br.json   resposta original do Wikidata (reprodutibilidade)
    data/processed/clubes.csv          um clube por linha, com a série atual
    data/processed/estadios.csv        um estádio por linha, com latitude/longitude
    data/processed/ligas.csv           as séries

A série de cada clube vem da curadoria, não do Wikidata: a propriedade "liga" (P118)
do Wikidata mistura ligas atuais e passadas.
"""

from __future__ import annotations

import csv
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "AtlasDoFutebol/0.1 (https://github.com/lucasfmgil/atlas-do-futebol)"

RAIZ = Path(__file__).resolve().parent.parent
CURADORIA_DIR = RAIZ / "data" / "curadoria"
RAW = RAIZ / "data" / "raw" / "wikidata_clubes_br.json"
PROCESSED = RAIZ / "data" / "processed"

LIGAS = {
    "A": ("Q206813", "Campeonato Brasileiro Série A"),
    "B": ("Q610175", "Campeonato Brasileiro Série B"),
    "C": ("Q2037826", "Campeonato Brasileiro Série C"),
    "D": ("Q931513", "Campeonato Brasileiro Série D"),
}

# Um resultado por (clube, estádio atual). Estádios com data de término (P582) são
# ignorados; a capacidade vem agregada porque um estádio pode ter vários valores.
CONSULTA = """
SELECT ?clube ?clubeLabel ?fundacao ?sede ?sedeLabel
       ?estadio ?estadioLabel ?rank ?coord ?cidade ?cidadeLabel
       (MAX(?cap) AS ?capacidade)
WHERE {
  VALUES ?clube { %s }
  OPTIONAL { ?clube wdt:P571 ?fundacao . }
  OPTIONAL { ?clube wdt:P159 ?sede . }
  OPTIONAL {
    ?clube p:P115 ?st .
    ?st ps:P115 ?estadio ;
        wikibase:rank ?rank .
    FILTER NOT EXISTS { ?st pq:P582 ?fim . }
    FILTER (?rank != wikibase:DeprecatedRank)
    OPTIONAL { ?estadio wdt:P625 ?coord . }
    OPTIONAL { ?estadio wdt:P131 ?cidade . }
    OPTIONAL { ?estadio wdt:P1083 ?cap . }
  }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "pt,pt-br,en". }
}
GROUP BY ?clube ?clubeLabel ?fundacao ?sede ?sedeLabel
         ?estadio ?estadioLabel ?rank ?coord ?cidade ?cidadeLabel
"""

PONTO = re.compile(r"Point\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s*\)")


def arquivo_curadoria(temporada: str | None) -> Path:
    if temporada:
        return CURADORIA_DIR / f"divisoes_{temporada}.csv"
    return max(CURADORIA_DIR.glob("divisoes_*.csv"))


def ler_curadoria(caminho: Path) -> list[dict]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def consultar(qids: list[str]) -> dict:
    consulta = CONSULTA % " ".join(f"wd:{q}" for q in qids)
    corpo = urllib.parse.urlencode({"query": consulta, "format": "json"}).encode()
    req = urllib.request.Request(
        ENDPOINT,
        data=corpo,
        headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def valor(linha: dict, campo: str) -> str:
    return linha.get(campo, {}).get("value", "")


def processar(bruto: dict, curadoria: list[dict]) -> tuple[list[dict], list[dict]]:
    wd: dict[str, dict] = {}
    estadios: dict[str, dict] = {}

    for b in bruto["results"]["bindings"]:
        c = qid(valor(b, "clube"))
        clube = wd.setdefault(c, {
            "nome": valor(b, "clubeLabel"),
            "fundacao": valor(b, "fundacao")[:4],
            "sede_qid": qid(valor(b, "sede")) if valor(b, "sede") else "",
            "estadios": {},  # qid -> preferido?
        })

        if not valor(b, "estadio"):
            continue
        e = qid(valor(b, "estadio"))
        preferido = valor(b, "rank").endswith("PreferredRank")
        clube["estadios"][e] = clube["estadios"].get(e, False) or preferido

        lat = lon = ""
        if m := PONTO.match(valor(b, "coord")):
            lon, lat = m.groups()
        cap = valor(b, "capacidade")
        estadio = estadios.setdefault(e, {
            "qid": e,
            "nome": valor(b, "estadioLabel"),
            "latitude": lat,
            "longitude": lon,
            "capacidade": "",
            "cidade_qid": qid(valor(b, "cidade")) if valor(b, "cidade") else "",
            "cidade": valor(b, "cidadeLabel"),
        })
        if cap:
            atual = int(float(estadio["capacidade"] or 0))
            estadio["capacidade"] = str(max(atual, int(float(cap))))

    linhas_clubes = []
    for r in curadoria:
        dados = wd.get(r["wikidata_qid"], {})
        # Estádio principal: o de rank preferido; empate resolvido pelo QID para ser determinístico.
        ordem = sorted(dados.get("estadios", {}).items(), key=lambda kv: (not kv[1], int(kv[0][1:])))
        linhas_clubes.append({
            "qid": r["wikidata_qid"],
            "cbf_id": r["cbf_id"],
            "nome": dados.get("nome") or r["nome_cbf"],
            "nome_cbf": r["nome_cbf"],
            "serie": r["serie"],
            "temporada": r["temporada"],
            "movimento": r.get("movimento", ""),
            "uf": r["uf"],
            "cidade": r["cidade"],
            "fundacao": dados.get("fundacao", ""),
            "estadio_qid": ordem[0][0] if ordem else "",
            "outros_estadios_qid": ";".join(q for q, _ in ordem[1:]),
        })

    linhas_clubes.sort(key=lambda r: (r["serie"], r["nome"].casefold(), r["cbf_id"]))
    linhas_estadios = sorted(estadios.values(), key=lambda r: (r["nome"].casefold(), r["qid"]))
    return linhas_clubes, linhas_estadios


def gravar_csv(caminho: Path, linhas: list[dict], campos: list[str]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def main() -> int:
    caminho = arquivo_curadoria(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"Curadoria: {caminho.relative_to(RAIZ)}")
    curadoria = ler_curadoria(caminho)
    qids = sorted({r["wikidata_qid"] for r in curadoria if r["wikidata_qid"]}, key=lambda q: int(q[1:]))

    print(f"Consultando o Wikidata para {len(qids)} clubes...")
    bruto = consultar(qids)
    bruto["results"]["bindings"].sort(key=lambda b: json.dumps(b, sort_keys=True))

    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_text(json.dumps(bruto, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    clubes, estadios = processar(bruto, curadoria)
    gravar_csv(PROCESSED / "clubes.csv", clubes, list(clubes[0]))
    gravar_csv(PROCESSED / "estadios.csv", estadios, list(estadios[0]) if estadios else [])
    series = {r["serie"] for r in curadoria}
    gravar_csv(PROCESSED / "ligas.csv",
               [{"serie": s, "qid": q, "nome": n} for s, (q, n) in LIGAS.items() if s in series],
               ["serie", "qid", "nome"])

    sem_qid = sum(1 for c in clubes if not c["qid"])
    sem_estadio = sum(1 for c in clubes if c["qid"] and not c["estadio_qid"])
    sem_coord = sum(1 for e in estadios if not e["latitude"])
    print(f"{len(clubes)} clubes ({sem_qid} sem item no Wikidata, {sem_estadio} sem estádio atual)")
    print(f"{len(estadios)} estádios ({sem_coord} sem coordenadas)")
    print(f"Arquivos gravados em {RAW.parent.relative_to(RAIZ)} e {PROCESSED.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
