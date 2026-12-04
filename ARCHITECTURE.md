# Arquitetura

> Documento vivo. Decisões ainda em aberto estão marcadas como **A definir**.

## Visão geral

```
data/  ──►  src/ (processamento)  ──►  output/ (mapas gerados)
                    ▲
                 assets/
```

## Decisões

| Tema              | Decisão          |
|-------------------|------------------|
| Linguagem         | Python 3.12+     |
| Biblioteca de mapa| **A definir**    |
| Formato de dados  | **A definir** (CSV / GeoJSON) |
| Gerenciador de dependências | **A definir** (`venv` + `requirements.txt` ou `uv`) |
| Licença do código | MIT (`LICENSE`)  |
| Licença dos dados | **A definir** na fase 1 (CC BY 4.0 ou ODbL), conforme as fontes |

## Convenções

- `output/` é gerado e não entra no Git.
- Dados grandes ou com licença restrita não entram em `data/` sem revisão.
