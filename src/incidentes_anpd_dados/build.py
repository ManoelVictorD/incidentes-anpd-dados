"""Build do dataset (Bronze → Silver → Gold).

- Bronze: CSVs brutos em data/raw (versionados, nunca alterados pelo build).
- Silver: validação + tipagem + DuckDB em data/processed/incidentes.duckdb.
- Gold: série anual + métricas em data/processed (metricas.json, serie_anual.csv).

O build é idempotente e determinístico: rodar duas vezes gera os mesmos
arquivos byte a byte (ordenação explícita em toda saída).
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import polars as pl

from .metrics import calcular_metricas, salvar_metricas
from .validate import RAW, ErroValidacao, validar_tudo

REPO_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = REPO_ROOT / "data" / "processed"


def construir_duckdb(caminho: Path) -> None:
    """Carrega os CSVs validados no DuckDB e cria as views da camada Gold."""
    if caminho.exists():
        caminho.unlink()
    con = duckdb.connect(str(caminho))
    try:
        con.execute(
            "CREATE TABLE comunicados_anuais AS "
            "SELECT CAST(ano AS INTEGER) AS ano, "
            "CAST(comunicados AS INTEGER) AS comunicados, "
            "periodo, fonte_id FROM read_csv_auto(?)",
            [str(RAW / "comunicados_anuais.csv")],
        )
        con.execute(
            "CREATE TABLE decisoes AS "
            "SELECT agente, data_decisao, tipo_agente, setor, infracoes, sancao, "
            "CAST(multa_brl AS DOUBLE) AS multa_brl, nasceu_de_incidente, fonte_id "
            "FROM read_csv_auto(?)",
            [str(RAW / "decisoes_sancionadoras.csv")],
        )
        con.execute(
            "CREATE TABLE medidas_preventivas AS "
            "SELECT * FROM read_csv_auto(?)",
            [str(RAW / "medidas_preventivas.csv")],
        )
        con.execute(
            "CREATE TABLE requerimentos AS "
            "SELECT periodo, CAST(requerimentos AS INTEGER) AS requerimentos, fonte_id "
            "FROM read_csv_auto(?)",
            [str(RAW / "requerimentos_titulares.csv")],
        )
        con.execute(
            "CREATE OR REPLACE VIEW vw_crescimento_anual AS "
            "SELECT ano, comunicados, periodo, "
            "LAG(comunicados) OVER (ORDER BY ano) AS anterior, "
            "ROUND((comunicados::DOUBLE / NULLIF(LAG(comunicados) OVER (ORDER BY ano), 0) - 1) * 100, 2) "
            "AS crescimento_pct FROM comunicados_anuais ORDER BY ano"
        )
        con.execute(
            "CREATE OR REPLACE VIEW vw_sancoes_por_artigo AS "
            "SELECT 'art. 48' AS artigo, COUNT(*) AS decisoes FROM decisoes "
            "WHERE sancao <> 'Arquivamento' AND regexp_matches(infracoes, 'arts?\\.[^;]*\\b48\\b') "
            "UNION ALL SELECT 'art. 49', COUNT(*) FROM decisoes "
            "WHERE sancao <> 'Arquivamento' AND regexp_matches(infracoes, 'arts?\\.[^;]*\\b49\\b') "
            "UNION ALL SELECT 'art. 38', COUNT(*) FROM decisoes "
            "WHERE sancao <> 'Arquivamento' AND regexp_matches(infracoes, 'arts?\\.[^;]*\\b38\\b') "
            "ORDER BY decisoes DESC"
        )
    finally:
        con.close()


def construir_dataset() -> dict:
    """Roda validação + DuckDB + métricas. Retorna as métricas calculadas."""
    erros = validar_tudo()
    if erros:
        raise ErroValidacao("validação falhou:\n- " + "\n- ".join(erros))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    construir_duckdb(PROCESSED / "incidentes.duckdb")
    metricas = calcular_metricas()
    salvar_metricas(metricas)
    anual = pl.read_csv(RAW / "comunicados_anuais.csv", infer_schema_length=0)
    anual.sort("ano").write_csv(PROCESSED / "serie_anual.csv")
    decisoes = pl.read_csv(RAW / "decisoes_sancionadoras.csv", infer_schema_length=0)
    decisoes.sort("data_decisao").write_csv(PROCESSED / "decisoes_sancionadoras.csv")
    return metricas


def resumo_build(metricas: dict) -> str:
    return json.dumps(
        {
            "total_anos_fechados_2021_2025": metricas["total_anos_fechados_2021_2025"],
            "total_serie_com_parcial_2026": metricas["total_serie_com_parcial_2026"],
            "divergencia_soma_vs_declarado": metricas["divergencia_soma_vs_declarado"],
            "crescimento_jan_set_2026_pct": metricas["crescimento_jan_set_2026_pct"],
            "decisoes_total": metricas["decisoes_total"],
            "multas_total_brl": metricas["multas_total_brl"],
        },
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
    )
