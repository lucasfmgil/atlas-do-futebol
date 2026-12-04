"""Valida os dados contra o esquema congelado (docs/esquema-dados.md, versão 1.0).

Uso:
    python src/validar_dados.py

Sai com código 1 se houver erro. Avisos (dados faltando, mas permitidos) não falham.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

VERSAO_ESQUEMA = "1.0"
RAIZ = Path(__file__).resolve().parent.parent
CURADORIA = RAIZ / "data" / "curadoria"
PROCESSED = RAIZ / "data" / "processed"

UFS = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
SERIES = {"A", "B", "C", "D"}
QID = re.compile(r"^Q\d+$")
ANO = re.compile(r"^\d{4}$")
MOVIMENTO = re.compile(r"^(permanece|promovido da Série [A-D]|rebaixado da Série [A-D])$")

COLUNAS_CURADORIA = ["temporada", "serie", None, "cbf_id", "nome_cbf", "uf", "cidade",
                     "wikidata_qid", "revisar", "observacao"]
COLUNAS_CLUBES = ["qid", "cbf_id", "nome", "nome_cbf", "serie", "temporada", "movimento", "uf",
                  "cidade", "fundacao", "estadio_qid", "outros_estadios_qid"]
COLUNAS_ESTADIOS = ["qid", "nome", "latitude", "longitude", "capacidade", "cidade_qid", "cidade"]
COLUNAS_LIGAS = ["serie", "qid", "nome"]

erros: list[str] = []
avisos: list[str] = []


def ler(caminho: Path) -> tuple[list[str], list[dict]]:
    bruto = caminho.read_bytes()
    if b"\r\n" in bruto:
        erros.append(f"{caminho.name}: fim de linha CRLF (esperado LF)")
    with caminho.open(encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        return list(leitor.fieldnames or []), list(leitor)


def checar_unico(nome: str, linhas: list[dict], campo: str) -> None:
    vistos: set[str] = set()
    for r in linhas:
        v = r[campo]
        if v and v in vistos:
            erros.append(f"{nome}: {campo} duplicado: {v}")
        vistos.add(v)


def validar_curadoria(caminho: Path) -> None:
    nome = caminho.name
    ano = re.search(r"divisoes_(\d{4})\.csv$", nome)
    if not ano:
        erros.append(f"{nome}: nome fora do padrão divisoes_<ano>.csv")
        return
    cab, linhas = ler(caminho)
    esperado = [c if c else cab[2] if len(cab) > 2 else "?" for c in COLUNAS_CURADORIA]
    if cab != esperado or cab[2] not in ("grupo_1a_fase", "movimento"):
        erros.append(f"{nome}: colunas {cab} diferem do esquema")
        return
    for i, r in enumerate(linhas, start=2):
        onde = f"{nome}:{i} ({r['nome_cbf']})"
        if r["temporada"] != ano.group(1):
            erros.append(f"{onde}: temporada {r['temporada']} ≠ {ano.group(1)}")
        if r["serie"] not in SERIES:
            erros.append(f"{onde}: serie inválida {r['serie']!r}")
        if cab[2] == "movimento" and not MOVIMENTO.match(r["movimento"]):
            erros.append(f"{onde}: movimento inválido {r['movimento']!r}")
        if not r["cbf_id"].isdigit():
            erros.append(f"{onde}: cbf_id não numérico")
        if not r["nome_cbf"] or not r["cidade"]:
            erros.append(f"{onde}: nome_cbf/cidade vazio")
        if r["uf"] not in UFS:
            erros.append(f"{onde}: uf inválida {r['uf']!r}")
        if r["wikidata_qid"] and not QID.match(r["wikidata_qid"]):
            erros.append(f"{onde}: wikidata_qid inválido")
        if r["revisar"] not in ("", "sim"):
            erros.append(f"{onde}: revisar deve ser 'sim' ou vazio")
        if r["revisar"] and not r["observacao"]:
            erros.append(f"{onde}: revisar=sim sem observacao")
        if r["revisar"]:
            avisos.append(f"{onde}: marcado para revisão")
    checar_unico(nome, linhas, "cbf_id")
    checar_unico(nome, linhas, "wikidata_qid")


def validar_processed() -> None:
    cab, clubes = ler(PROCESSED / "clubes.csv")
    if cab != COLUNAS_CLUBES:
        erros.append(f"clubes.csv: colunas {cab} diferem do esquema")
        return
    cab, estadios_l = ler(PROCESSED / "estadios.csv")
    if cab != COLUNAS_ESTADIOS:
        erros.append(f"estadios.csv: colunas {cab} diferem do esquema")
        return
    cab, ligas = ler(PROCESSED / "ligas.csv")
    if cab != COLUNAS_LIGAS:
        erros.append(f"ligas.csv: colunas {cab} diferem do esquema")

    checar_unico("clubes.csv", clubes, "cbf_id")
    checar_unico("clubes.csv", clubes, "qid")
    checar_unico("estadios.csv", estadios_l, "qid")
    estadios = {e["qid"]: e for e in estadios_l}

    for e in estadios_l:
        onde = f"estadios.csv ({e['nome']})"
        if not QID.match(e["qid"]):
            erros.append(f"{onde}: qid inválido")
        if bool(e["latitude"]) != bool(e["longitude"]):
            erros.append(f"{onde}: latitude e longitude devem vir juntas")
        if e["latitude"]:
            try:
                lat, lon = float(e["latitude"]), float(e["longitude"])
                if not (-34 < lat < 6 and -74 < lon < -34):
                    erros.append(f"{onde}: coordenadas fora do Brasil ({lat}, {lon})")
            except ValueError:
                erros.append(f"{onde}: coordenadas não numéricas")
        if e["capacidade"] and not e["capacidade"].isdigit():
            erros.append(f"{onde}: capacidade não inteira")

    prontos = 0
    for c in clubes:
        onde = f"clubes.csv ({c['nome_cbf']})"
        if c["qid"] and not QID.match(c["qid"]):
            erros.append(f"{onde}: qid inválido")
        if c["serie"] not in SERIES or c["uf"] not in UFS or not ANO.match(c["temporada"]):
            erros.append(f"{onde}: serie/uf/temporada inválida")
        if c["movimento"] and not MOVIMENTO.match(c["movimento"]):
            erros.append(f"{onde}: movimento inválido")
        if c["fundacao"] and not ANO.match(c["fundacao"]):
            erros.append(f"{onde}: fundacao inválida")
        for q in [c["estadio_qid"]] + [x for x in c["outros_estadios_qid"].split(";") if x]:
            if q and q not in estadios:
                erros.append(f"{onde}: estádio {q} não está em estadios.csv")
        e = estadios.get(c["estadio_qid"])
        if e and e["latitude"]:
            prontos += 1
        else:
            avisos.append(f"{onde}: fora do mapa ({'sem estádio' if not e else 'estádio sem coordenadas'})")

    series = {c["serie"] for c in clubes}
    if {l["serie"] for l in ligas} != series:
        erros.append(f"ligas.csv: séries {sorted(l['serie'] for l in ligas)} ≠ séries dos clubes {sorted(series)}")

    print(f"Clubes prontos para o mapa: {prontos} de {len(clubes)}")


def main() -> int:
    print(f"Esquema {VERSAO_ESQUEMA}")
    for caminho in sorted(CURADORIA.glob("*.csv")):
        validar_curadoria(caminho)
    validar_processed()
    for a in avisos:
        print(f"aviso: {a}")
    for e in erros:
        print(f"ERRO: {e}")
    print(f"{len(erros)} erro(s), {len(avisos)} aviso(s)")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
