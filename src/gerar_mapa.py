"""Gera o mapa interativo (Leaflet) e o GeoJSON dos clubes a partir de data/processed/.

Uso:
    python src/gerar_mapa.py

Gera (em output/, não versionado):
    output/clubes_<temporada>.geojson   um ponto por clube pronto para o mapa (coordenadas do estádio)
    output/mapa_<temporada>.html        mapa Leaflet; o GeoJSON vai embutido, então abre direto no navegador

Também lê a camada de visualização (data/visualizacao/, fora do esquema congelado;
ver docs/camada-visualizacao.md): nomes de exibição e estádios complementares para
clubes que o Wikidata não liga a um estádio. Clubes ainda sem estádio ou sem
coordenadas ficam fora e são listados na saída (e em docs/pendencias.md).
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROCESSED = RAIZ / "data" / "processed"
VISUALIZACAO = RAIZ / "data" / "visualizacao"
OUTPUT = RAIZ / "output"

LEAFLET = "1.9.4"
ESQUEMA_GEOJSON = "atlas-do-futebol/clubes-geojson/1.0"
DESLOCAMENTO_PX = 8  # estádios compartilhados: raio do círculo de pontos, em pixels de tela
CORES = {"A": "#1b7f3b", "B": "#1f5fbf", "C": "#d9822b", "D": "#8a4fbf"}


def ler(nome: str, pasta: Path = PROCESSED) -> list[dict]:
    caminho = pasta / nome
    if not caminho.exists():
        return []
    with caminho.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def montar_geojson() -> tuple[dict, list[dict]]:
    clubes = ler("clubes.csv")
    estadios = {e["qid"]: e for e in ler("estadios.csv")}
    ligas = {l["serie"]: l for l in ler("ligas.csv")}
    # Camada de visualização (docs/camada-visualizacao.md): fora do esquema congelado.
    nomes = {r["cbf_id"]: r["nome_exibicao"] for r in ler("nomes_exibicao.csv", VISUALIZACAO)}
    complementares = {r["cbf_id"]: r for r in ler("estadios_complementares.csv", VISUALIZACAO)}

    ids = {c["cbf_id"] for c in clubes}
    for cbf_id in sorted(set(nomes) | set(complementares)):
        if cbf_id not in ids:
            print(f"aviso: cbf_id {cbf_id} da camada de visualização não está em clubes.csv")

    features, fora = [], []
    for c in clubes:
        e = estadios.get(c["estadio_qid"])
        fonte = "wikidata"
        if e and c["cbf_id"] in complementares:
            print(f"aviso: {c['nome_cbf']} já tem estádio no Wikidata; linha de estadios_complementares.csv ignorada")
        if not e and c["cbf_id"] in complementares:
            comp = complementares[c["cbf_id"]]
            e = {"qid": comp["estadio_qid"], "nome": comp["estadio"], "latitude": comp["latitude"],
                 "longitude": comp["longitude"], "capacidade": comp["capacidade"]}
            fonte = "camada de visualização"
        if not e or not e["latitude"]:
            fora.append(c)
            continue
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                # GeoJSON usa [longitude, latitude]; 6 casas decimais ≈ 0,1 m
                "coordinates": [round(float(e["longitude"]), 6), round(float(e["latitude"]), 6)],
            },
            # Ordem e tipos congelados em docs/esquema-geojson.md (versão ESQUEMA_GEOJSON).
            "properties": {
                "cbf_id": int(c["cbf_id"]),
                "qid": c["qid"] or None,
                "nome_exibicao": nomes.get(c["cbf_id"]) or c["nome_cbf"],
                "nome": c["nome"],
                "nome_cbf": c["nome_cbf"],
                "temporada": int(c["temporada"]),
                "serie": c["serie"],
                "liga": ligas.get(c["serie"], {}).get("nome", ""),
                "movimento": c["movimento"] or None,
                "uf": c["uf"],
                "cidade": c["cidade"],
                "fundacao": int(c["fundacao"]) if c["fundacao"] else None,
                "estadio_qid": e["qid"],
                "estadio": e["nome"],
                "capacidade": int(e["capacidade"]) if e["capacidade"] else None,
                "fonte_estadio": fonte,
                "clubes_no_estadio": 0,  # preenchido abaixo
            },
        })
    por_estadio: dict[str, int] = {}
    for f in features:
        q = f["properties"]["estadio_qid"]
        por_estadio[q] = por_estadio.get(q, 0) + 1
    for f in features:
        f["properties"]["clubes_no_estadio"] = por_estadio[f["properties"]["estadio_qid"]]
    features.sort(key=lambda f: (f["properties"]["serie"], f["properties"]["nome_exibicao"].casefold(),
                                 f["properties"]["cbf_id"]))
    temporada = clubes[0]["temporada"] if clubes else ""
    return {"type": "FeatureCollection", "esquema": ESQUEMA_GEOJSON, "name": f"clubes_{temporada}",
            "features": features}, fora


HTML = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Atlas do Futebol — __TEMPORADA__</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@__LEAFLET__/dist/leaflet.css"
      integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<script src="https://unpkg.com/leaflet@__LEAFLET__/dist/leaflet.js"
        integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<style>
  html, body { height: 100%; margin: 0; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
  #mapa { height: 100%; }
  .titulo { background: #fff; padding: 8px 12px; border-radius: 6px; box-shadow: 0 1px 4px rgba(0,0,0,.3); }
  .titulo h1 { font-size: 16px; margin: 0; }
  .titulo p { font-size: 12px; margin: 2px 0 0; color: #555; }
  .legenda { background: #fff; padding: 8px 10px; border-radius: 6px; box-shadow: 0 1px 4px rgba(0,0,0,.3); font-size: 13px; line-height: 1.6; }
  .legenda i { display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; border: 1px solid #333; }
  .popup h2 { font-size: 15px; margin: 0 0 2px; }
  .popup .oficial { color: #555; font-size: 12px; margin-bottom: 6px; }
  .popup table { font-size: 12px; border-collapse: collapse; }
  .popup td { padding: 1px 6px 1px 0; vertical-align: top; }
  .popup td:first-child { color: #666; }
  .popup .mov { font-weight: 600; }
  .popup .nota { color: #8a5a00; font-size: 11px; }
</style>
</head>
<body>
<div id="mapa"></div>
<noscript><p style="padding:16px">O mapa precisa de JavaScript.</p></noscript>
<script>
// FONTE: o GeoJSON embutido (output/, abre sem servidor) ou o caminho relativo do
// arquivo publicado (site/, carregado com fetch). Ver docs/publicacao.md.
const FONTE = __FONTE__;
const CORES = __CORES__;
const FORA = __FORA__;
const DESLOC = __DESLOC__;

const mapa = L.map("mapa", { preferCanvas: true }).setView([-14.5, -52], 4);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 18,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> · Dados: <a href="https://www.wikidata.org">Wikidata</a> (CC0), CBF',
}).addTo(mapa);

let DADOS = null;
const camadas = {};
Object.keys(CORES).forEach(s => { camadas[s] = L.layerGroup(); });

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function popup(p) {
  const linhas = [
    ["Série", esc(p.serie)],
    ["Cidade", `${esc(p.cidade)} (${esc(p.uf)})`],
    ["Estádio", esc(p.estadio) + (p.fonte_estadio !== "wikidata" ? ' <span class="nota">(camada de visualização: o Wikidata não liga o clube ao estádio)</span>' : "")],
    ["Capacidade", p.capacidade ? p.capacidade.toLocaleString("pt-BR") : "—"],
    ["Fundação", esc(p.fundacao) || "—"],
  ];
  if (p.clubes_no_estadio > 1) {
    const outros = DADOS.features.filter(o => o.properties.estadio_qid === p.estadio_qid && o.properties.cbf_id !== p.cbf_id)
      .map(o => esc(o.properties.nome_exibicao)).join(", ");
    linhas.splice(3, 0, ["Divide com", outros]);
  }
  if (p.movimento && p.movimento !== "permanece") linhas.unshift(["Em " + esc(p.temporada), `<span class="mov">${esc(p.movimento)}</span>`]);
  const wd = p.qid ? `<a href="https://www.wikidata.org/wiki/${esc(p.qid)}" target="_blank" rel="noopener">Wikidata</a>` : "";
  return `<div class="popup"><h2>${esc(p.nome_exibicao)}</h2><div class="oficial">${esc(p.nome)}</div>
    <table>${linhas.map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join("")}</table>${wd}</div>`;
}

function reposicionar() {
  Object.values(camadas).forEach(g => g.eachLayer(m => {
    if (!m.options.desloc) return;
    m._base ||= m.getLatLng();
    const pt = mapa.latLngToLayerPoint(m._base).add(m.options.desloc);
    m.setLatLng(mapa.layerPointToLatLng(pt));
  }));
}

function caixa(html) {
  const c = L.control({ position: "topleft" });
  c.onAdd = () => { const d = L.DomUtil.create("div", "titulo"); d.innerHTML = html; return d; };
  c.addTo(mapa);
}

function iniciar() {
// Estádios compartilhados: os pontos são afastados só na tela, em círculo de ~8 px.
// O GeoJSON mantém a coordenada real do estádio.
const porEstadio = {};
DADOS.features.forEach(f => (porEstadio[f.properties.estadio_qid] ||= []).push(f));

DADOS.features.forEach(f => {
  const p = f.properties;
  const [lon, lat] = f.geometry.coordinates;
  const grupo = porEstadio[p.estadio_qid];
  const i = grupo.indexOf(f), n = grupo.length;
  const m = L.circleMarker([lat, lon], {
    radius: 7, color: "#222", weight: 1, fillColor: CORES[p.serie], fillOpacity: 0.9,
  }).bindPopup(popup(p)).bindTooltip(esc(p.nome_exibicao));
  if (n > 1) {
    // Regra visual (docs/regras-visuais.md): n clubes no mesmo estádio ficam num círculo de
    // DESLOC px ao redor do ponto real, na ordem das features (série, nome), começando à direita.
    const ang = 2 * Math.PI * i / n;
    m.options.desloc = [Math.cos(ang) * DESLOC, Math.sin(ang) * DESLOC];
  }
  camadas[p.serie]?.addLayer(m);
});

mapa.on("zoomend", reposicionar);

const series = [...new Set(DADOS.features.map(f => f.properties.serie))].sort();
const controle = {};
series.forEach(s => {
  const qtd = DADOS.features.filter(f => f.properties.serie === s).length;
  camadas[s].addTo(mapa);
  controle[`<i style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${CORES[s]};border:1px solid #333"></i> Série ${s} (${qtd})`] = camadas[s];
});
L.control.layers(null, controle, { collapsed: false, position: "topright" }).addTo(mapa);
const limites = L.latLngBounds(DADOS.features.map(f => [f.geometry.coordinates[1], f.geometry.coordinates[0]]));
if (limites.isValid()) mapa.fitBounds(limites, { padding: [30, 30] });
reposicionar();

const baixar = typeof FONTE === "string" ? ` · <a href="${esc(FONTE)}" download>baixar GeoJSON</a>` : "";
caixa(`<h1>Atlas do Futebol — ${esc(DADOS.features[0]?.properties.temporada)}</h1>
  <p>${DADOS.features.length} clubes no mapa${FORA.length ? ` · ${FORA.length} pendentes sem estádio` : ""}${baixar}</p>`);
}

mapa.zoomControl.setPosition("bottomright");
(typeof FONTE === "string"
  ? fetch(FONTE, { cache: "no-cache" }).then(r => { if (!r.ok) throw new Error(`HTTP ${r.status} em ${FONTE}`); return r.json(); })
  : Promise.resolve(FONTE))
  .then(g => { DADOS = g; iniciar(); })
  .catch(e => {
    console.error(e);
    caixa(`<h1>Atlas do Futebol</h1><p>Não foi possível carregar os dados (${esc(e.message)}).</p>`);
  });
</script>
</body>
</html>
"""


def json_js(valor) -> str:
    """JSON seguro para dentro de <script> (não fecha a tag)."""
    return json.dumps(valor, ensure_ascii=False).replace("</", "<\\/")


def gerar_html(geojson: dict, fora: list[dict], fonte: str | None = None) -> str:
    """HTML do mapa. fonte=None embute o GeoJSON; fonte="arquivo.geojson" carrega por fetch."""
    temporada = geojson["name"].split("_")[-1]
    fora_lista = [{"nome_cbf": c["nome_cbf"], "serie": c["serie"], "qid": c["qid"]} for c in fora]
    return (HTML
            .replace("__LEAFLET__", LEAFLET)
            .replace("__TEMPORADA__", temporada)
            .replace("__FONTE__", json_js(fonte if fonte is not None else geojson))
            .replace("__CORES__", json.dumps(CORES))
            .replace("__DESLOC__", str(DESLOCAMENTO_PX))
            .replace("__FORA__", json_js(fora_lista)))


def gravar_geojson(geojson: dict, caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(geojson, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    geojson, fora = montar_geojson()
    temporada = geojson["name"].split("_")[-1]

    caminho_geo = OUTPUT / f"clubes_{temporada}.geojson"
    gravar_geojson(geojson, caminho_geo)
    caminho_html = OUTPUT / f"mapa_{temporada}.html"
    caminho_html.write_text(gerar_html(geojson, fora), encoding="utf-8", newline="\n")

    print(f"{len(geojson['features'])} clubes no mapa; {len(fora)} fora:")
    for c in fora:
        print(f"  - {c['nome_cbf']} (Série {c['serie']}, {c['qid'] or 'sem QID'})")
    print(f"Gerados: {caminho_geo.relative_to(RAIZ)} e {caminho_html.relative_to(RAIZ)}")

    # Valida a saída contra o esquema congelado do GeoJSON.
    import validar_geojson
    return validar_geojson.validar(caminho_geo, caminho_html)


if __name__ == "__main__":
    sys.exit(main())
