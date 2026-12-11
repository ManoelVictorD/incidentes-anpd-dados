"""Métricas da análise — calculadas a partir dos CSVs brutos, nunca digitadas.

Toda métrica tem `fonte` e `como_calcular` documentados no JSON gerado.
Valores publicados por terceiros (ex.: tempo médio de 609 dias) são
registrados como `valor_publicado`, nunca recalculados a partir de dado
que não temos.
"""
from __future__ import annotations

import json
from pathlib import Path

import polars as pl

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW = REPO_ROOT / "data" / "raw"
PROCESSED = REPO_ROOT / "data" / "processed"

VERSAO_DATASET = "1.0.0"


def _ler(nome: str) -> pl.DataFrame:
    return pl.read_csv(RAW / nome, infer_schema_length=0)


def _pct(novo: float, antigo: float) -> float:
    return round((novo / antigo - 1.0) * 100.0, 2)


def calcular_metricas() -> dict:
    anual = _ler("comunicados_anuais.csv").with_columns(
        pl.col("ano").cast(pl.Int64), pl.col("comunicados").cast(pl.Int64)
    )
    periodo = _ler("comunicados_periodo_2026.csv").with_columns(
        pl.col("comunicados").cast(pl.Int64)
    )
    decisoes = _ler("decisoes_sancionadoras.csv").with_columns(
        pl.col("multa_brl").cast(pl.Float64)
    )
    medidas = _ler("medidas_preventivas.csv")
    requerimentos = _ler("requerimentos_titulares.csv").with_columns(
        pl.col("requerimentos").cast(pl.Int64)
    )

    fechados = anual.filter(pl.col("periodo") == "ano fechado")
    parcial_2026 = int(anual.filter(pl.col("ano") == 2026)["comunicados"][0])
    total_fechados = int(fechados["comunicados"].sum())
    total_serie = int(anual["comunicados"].sum())
    total_declarado = 1964  # Balanço ANPD 6 anos — valor publicado, não calculado
    c2021 = int(anual.filter(pl.col("ano") == 2021)["comunicados"][0])
    c2025 = int(anual.filter(pl.col("ano") == 2025)["comunicados"][0])
    cagr = round(((c2025 / c2021) ** (1 / 4) - 1.0) * 100.0, 2)

    jan_set_2025 = int(periodo.filter(pl.col("periodo").str.contains("2025"))["comunicados"][0])
    jan_set_2026 = int(periodo.filter(pl.col("periodo").str.contains("2026"))["comunicados"][0])

    com_sancao = decisoes.filter(pl.col("sancao") != "Arquivamento")
    multas = decisoes.filter(pl.col("multa_brl") > 0)
    publicas = decisoes.filter(pl.col("tipo_agente") == "pública")
    privadas = decisoes.filter(pl.col("tipo_agente") == "privada")

    def contar_artigo(artigo: str) -> int:
        return int(
            com_sancao.filter(pl.col("infracoes").str.contains(artigo, literal=True)).height
        )

    artigos = {
        "art. 48 (comunicar incidente)": contar_artigo("48"),
        "art. 49 (segurança e boas práticas)": contar_artigo("49"),
        "art. 38 (RIPD)": contar_artigo("38"),
        "art. 5º do Regulamento de Fiscalização": contar_artigo("5º do Regulamento"),
        "art. 7º (base legal)": contar_artigo("7º"),
        "art. 41 / art. 23, III (encarregado)": contar_artigo("41")
        + contar_artigo("23, III"),
    }

    setores = (
        decisoes.group_by("setor")
        .len()
        .sort(["len", "setor"], descending=[True, False])
        .rename({"len": "decisoes"})
        .to_dicts()
    )
    por_ano_decisoes = (
        decisoes.with_columns(pl.col("data_decisao").str.slice(0, 4).alias("ano"))
        .group_by("ano")
        .len()
        .sort("ano")
        .rename({"len": "decisoes"})
        .to_dicts()
    )
    req_2025 = int(
        requerimentos.filter(pl.col("periodo").str.contains("2025-01 a 2025-12"))[
            "requerimentos"
        ][0]
    )
    req_2026 = int(
        requerimentos.filter(pl.col("periodo").str.contains("2026-01 a 2026-08"))[
            "requerimentos"
        ][0]
    )

    serie = [
        {"ano": int(r["ano"]), "comunicados": int(r["comunicados"]), "periodo": r["periodo"]}
        for r in anual.sort("ano").to_dicts()
    ]

    return {
        "versao_dataset": VERSAO_DATASET,
        "gerado_em": "2026-12-11",
        "serie_anual": serie,
        "total_anos_fechados_2021_2025": total_fechados,
        "total_serie_com_parcial_2026": total_serie,
        "total_declarado_balanco_6_anos": total_declarado,
        "divergencia_soma_vs_declarado": total_serie - total_declarado,
        "crescimento_2021_2025_pct": _pct(c2025, c2021),
        "cagr_2021_2025_pct": cagr,
        "jan_set_2025": jan_set_2025,
        "jan_set_2026": jan_set_2026,
        "crescimento_jan_set_2026_pct": _pct(jan_set_2026, jan_set_2025),
        "comunicados_2026_parcial": parcial_2026,
        "decisoes_total": int(decisoes.height),
        "decisoes_publicas": int(publicas.height),
        "decisoes_privadas": int(privadas.height),
        "decisoes_com_sancao": int(com_sancao.height),
        "decisoes_arquivadas": int(decisoes.height - com_sancao.height),
        "decisoes_nascidas_de_incidente": int(
            decisoes.filter(pl.col("nasceu_de_incidente") == "sim").height
        ),
        "multas_quantidade": int(multas.height),
        "multas_total_brl": round(float(multas["multa_brl"].sum()), 2),
        "maior_multa_brl": round(float(multas["multa_brl"].max()), 2),
        "menor_multa_brl": round(float(multas["multa_brl"].min()), 2),
        "artigos_mais_sancionados": [
            {"artigo": k, "decisoes": v} for k, v in artigos.items()
        ],
        "decisoes_por_setor": setores,
        "decisoes_por_ano": por_ano_decisoes,
        "medidas_preventivas_total": int(medidas.height),
        "requerimentos_2025_total": req_2025,
        "requerimentos_2026_jan_ago": req_2026,
        "tempo_medio_decisao_2024_dias": {
            "valor_publicado": 609,
            "fonte": "Futture.ai, 'LGPD, 5 anos de sanções' (18/11/2026) — tempo médio dos processos concluídos em 2024",
        },
        "fontes": ["balanco6", "rcm3", "rcm1", "futture-sancoes"],
        "avisos": [
            "2026 é PARCIAL (janeiro–setembro, 423 comunicados). O ano fechado ainda não foi publicado.",
            "O número '971 comunicados em 2026' NÃO foi localizado em fonte pública e NÃO é usado nesta análise (ver data/raw/a_verificar.csv).",
            "A soma da série (1.967) diverge em 3 comunicados do total declarado no Balanço (1.964). Divergência registrada, nunca ajustada.",
        ],
    }


def salvar_metricas(metricas: dict | None = None) -> Path:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    metricas = metricas or calcular_metricas()
    caminho = PROCESSED / "metricas.json"
    caminho.write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return caminho
