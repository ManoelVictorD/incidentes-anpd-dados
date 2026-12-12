#!/usr/bin/env python3
"""Análise — as mesmas agregações em DuckDB (SQL) e em Polars, comparadas.

Se os dois motores discordarem, o script falha: nenhuma métrica vai para
o relatório sem concordância entre os motores (defesa contra erro de
implementação num único caminho).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from incidentes_anpd_dados.metrics import calcular_metricas

REPO_ROOT = Path(__file__).resolve().parents[1]
DUCKDB_PATH = REPO_ROOT / "data" / "processed" / "incidentes.duckdb"


def agregacoes_duckdb() -> dict:
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    try:
        total_fechados = con.execute(
            "SELECT SUM(comunicados) FROM comunicados_anuais WHERE periodo = 'ano fechado'"
        ).fetchone()[0]
        total_serie = con.execute(
            "SELECT SUM(comunicados) FROM comunicados_anuais"
        ).fetchone()[0]
        c2021 = con.execute(
            "SELECT comunicados FROM comunicados_anuais WHERE ano = 2021"
        ).fetchone()[0]
        c2025 = con.execute(
            "SELECT comunicados FROM comunicados_anuais WHERE ano = 2025"
        ).fetchone()[0]
        decisoes = con.execute("SELECT COUNT(*) FROM decisoes").fetchone()[0]
        publicas = con.execute(
            "SELECT COUNT(*) FROM decisoes WHERE tipo_agente = 'pública'"
        ).fetchone()[0]
        multas = con.execute(
            "SELECT COUNT(*), SUM(multa_brl) FROM decisoes WHERE multa_brl > 0"
        ).fetchone()
        art48 = con.execute(
            "SELECT COUNT(*) FROM decisoes WHERE sancao <> 'Arquivamento' "
            "AND regexp_matches(infracoes, 'arts?\\.[^;]*\\b48\\b')"
        ).fetchone()[0]
        return {
            "total_anos_fechados_2021_2025": int(total_fechados),
            "total_serie_com_parcial_2026": int(total_serie),
            "crescimento_2021_2025_pct": round((c2025 / c2021 - 1) * 100, 2) if c2021 else None,
            "decisoes_total": int(decisoes),
            "decisoes_publicas": int(publicas),
            "multas_quantidade": int(multas[0]),
            "multas_total_brl": round(float(multas[1]), 2),
            "art48_decisoes": int(art48),
        }
    finally:
        con.close()


def agregacoes_polars() -> dict:
    metricas = calcular_metricas()
    art48 = next(
        a["decisoes"]
        for a in metricas["artigos_mais_sancionados"]
        if a["artigo"].startswith("art. 48")
    )
    return {
        "total_anos_fechados_2021_2025": metricas["total_anos_fechados_2021_2025"],
        "total_serie_com_parcial_2026": metricas["total_serie_com_parcial_2026"],
        "crescimento_2021_2025_pct": metricas["crescimento_2021_2025_pct"],
        "decisoes_total": metricas["decisoes_total"],
        "decisoes_publicas": metricas["decisoes_publicas"],
        "multas_quantidade": metricas["multas_quantidade"],
        "multas_total_brl": metricas["multas_total_brl"],
        "art48_decisoes": art48,
    }


def main() -> int:
    if not DUCKDB_PATH.exists():
        print(f"ERRO: {DUCKDB_PATH} não existe — rode build_dataset.py antes.", file=sys.stderr)
        return 1
    sql = agregacoes_duckdb()
    pld = agregacoes_polars()
    divergentes = {k: (sql[k], pld[k]) for k in sql if sql[k] != pld[k]}
    print(json.dumps({"duckdb": sql, "polars": pld}, ensure_ascii=False, indent=2, allow_nan=False))
    if divergentes:
        print(f"ERRO: motores divergem em: {divergentes}", file=sys.stderr)
        return 1
    print("OK: DuckDB e Polars concordam em todas as agregações.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
