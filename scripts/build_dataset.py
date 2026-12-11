#!/usr/bin/env python3
"""Build do dataset: valida os CSVs, constrói o DuckDB e recalcula as métricas.

Uso: python scripts/build_dataset.py
Saída: data/processed/{incidentes.duckdb, metricas.json, serie_anual.csv,
decisoes_sancionadoras.csv}
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from incidentes_anpd_dados.build import construir_dataset, resumo_build
from incidentes_anpd_dados.validate import ErroValidacao


def main() -> int:
    try:
        metricas = construir_dataset()
    except ErroValidacao as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    print("Dataset construído (DuckDB + Polars + metricas.json).")
    print(resumo_build(metricas))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
