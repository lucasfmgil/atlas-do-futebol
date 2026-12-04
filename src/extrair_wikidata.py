"""Extrai do Wikidata os clubes brasileiros das Séries A–D, seus estádios e coordenadas.

Uso:
    python src/extrair_wikidata.py

Gera:
    data/raw/wikidata_clubes_br.json   resposta original do Wikidata (reprodutibilidade)
    data/processed/clubes.csv          um clube por linha
    data/processed/estadios.csv        um estádio por linha, com latitude/longitude
    data/processed/ligas.csv           as ligas consultadas

Limitação conhecida: a propriedade "liga" (P118) do Wikidata mistura ligas atuais e
passadas, então a coluna `ligas` de clubes.csv não indica a divisão atual do clube.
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
RAW = RAIZ / "data" / "raw" / "wikidata_clubes_br.json"
PROCESSED = RAIZ / "data" / "processed"

LIGAS = {
    "Q206813": "Campeonato Brasileiro Série A",
    "Q610175": "Campeonato Brasileiro Série B",
    "Q2037826": "Campeonato Brasileiro Série C",
    "Q931513": "Campeonato Brasileiro Série D",
}

# Um resultado por (clube, liga, estádio atual). Estádios com data de término (P582)
# são ignorados; a capacidade vem agregada porque um estádio pode ter vários valores.
CONSULTA = """
SELECT ?clube ?clubeLabel ?liga ?fundacao ?sede ?sedeLabel
       ?estadio ?estadioLabel ?rank ?coord ?cidade ?cidadeLabel
       (MAX(?cap) AS ?capacidade)
WHERE {
  VALUES ?liga { %s }
  ?clube wdt:P31 wd:Q476028 ;
         wdt:P118 ?liga .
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
GROUP BY ?clube ?clubeLabel ?liga ?fundacao ?sede ?sedeLabel
         ?estadio ?estadioLabel ?rank ?coord ?cidade ?cidadeLabel
""" % " ".join(f"wd:{q}" for q in LIGAS)

PONTO = re.compile(r"Point\(\s*(-?[\d.]+)\s+(-?[\d.]+)\s*\)")


def consultar() -> dict:
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": CONSULTA, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def qid(uri: str) -> str:
    return uri.rsplit("/", 1)[-1]


def valor(linha: dict, campo: str) -> str:
    return linha.get(campo, {}).get("value", "")


def processar(bruto: dict) -> tuple[list[dict], list[dict]]:
    clubes: dict[str, dict] = {}
    estadios: dict[str, dict] = {}

    for b in bruto["results"]["bindings"]:
        c = qid(valor(b, "clube"))
        clube = clubes.setdefault(c, {
            "qid": c,
            "nome": valor(b, "clubeLabel"),
            "fundacao": valor(b, "fundacao")[:4],
            "sede_qid": qid(valor(b, "sede")) if valor(b, "sede") else "",
            "sede": valor(b, "sedeLabel"),
            "ligas": set(),
            "estadios": {},  # qid -> preferido?
        })
        clube["ligas"].add(qid(valor(b, "liga")))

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
    for clube in clubes.values():
        # Estádio principal: o de rank preferido; empate resolvido pelo QID para ser determinístico.
        ordem = sorted(clube["estadios"].items(), key=lambda kv: (not kv[1], int(kv[0][1:])))
        linhas_clubes.append({
            "qid": clube["qid"],
            "nome": clube["nome"],
            "fundacao": clube["fundacao"],
            "sede_qid": clube["sede_qid"],
            "sede": clube["sede"],
            "estadio_qid": ordem[0][0] if ordem else "",
            "outros_estadios_qid": ";".join(q for q, _ in ordem[1:]),
            "ligas_qid": ";".join(sorted(clube["ligas"], key=lambda q: int(q[1:]))),
        })

    linhas_clubes.sort(key=lambda r: (r["nome"].casefold(), r["qid"]))
    linhas_estadios = sorted(estadios.values(), key=lambda r: (r["nome"].casefold(), r["qid"]))
    return linhas_clubes, linhas_estadios


def gravar_csv(caminho: Path, linhas: list[dict], campos: list[str]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def main() -> int:
    print("Consultando o Wikidata...")
    bruto = consultar()
    bruto["results"]["bindings"].sort(key=lambda b: json.dumps(b, sort_keys=True))

    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_text(json.dumps(bruto, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    clubes, estadios = processar(bruto)
    gravar_csv(PROCESSED / "clubes.csv", clubes, list(clubes[0]) if clubes else [])
    gravar_csv(PROCESSED / "estadios.csv", estadios, list(estadios[0]) if estadios else [])
    gravar_csv(PROCESSED / "ligas.csv", [{"qid": q, "nome": n} for q, n in LIGAS.items()], ["qid", "nome"])

    sem_estadio = sum(1 for c in clubes if not c["estadio_qid"])
    sem_coord = sum(1 for e in estadios if not e["latitude"])
    print(f"{len(clubes)} clubes ({sem_estadio} sem estádio atual)")
    print(f"{len(estadios)} estádios ({sem_coord} sem coordenadas)")
    print(f"Arquivos gravados em {RAW.parent.relative_to(RAIZ)} e {PROCESSED.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
