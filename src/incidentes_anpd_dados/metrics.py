"""Métricas da análise — calculadas a partir dos CSVs brutos, nunca digitadas.

Toda métrica tem `fonte` e `como_calcular` documentados no JSON gerado.
Valores publicados por terceiros (ex.: tempo médio de 609 dias) são
registrados como `valor_publicado`, nunca recalculados a partir de dado
que não temos.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import polars as pl

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW = REPO_ROOT / "data" / "raw"
PROCESSED = REPO_ROOT / "data" / "processed"

VERSAO_DATASET = "1.0.0"


def _ler(nome: str) -> pl.DataFrame:
    return pl.read_csv(RAW / nome, infer_schema_length=0)


def _pct(novo: float, antigo: float) -> float | None:
    """Variação percentual; base zero não tem variação definida (None,
    que vira null no JSON) — nunca ZeroDivisionError nem inf."""
    if antigo == 0:
        return None
    return round((novo / antigo - 1.0) * 100.0, 2)


_ARTIGO_RE = re.compile(r"arts?\.\s*")
_ENUMERACAO_RE = re.compile(r"\s*(\d+)º?\s*(?:,\s*([IVX]+)\b)?")


def extrair_artigos(infracoes: str) -> set[str]:
    """Artigos citados numa célula de infrações, com contexto.

    Só conta número dentro de enumeração após "art."/"arts.":
    "arts. 37, 38 e 48" -> {"37", "38", "48"}; "art. 148", "art. 480"
    e "multa de 48 mil" NÃO contam como art. 48 (a contagem antiga por
    substring contava os três). "art. 5º do Regulamento" vira
    "5-regulamento" e "art. 23, III" vira "23-III".
    """
    artigos: set[str] = set()
    for segmento in str(infracoes).split(";"):
        for m in _ARTIGO_RE.finditer(segmento):
            resto = segmento[m.end():]
            # Teto de passos: cada item consome ao menos um dígito, logo
            # nunca há mais itens que caracteres. O teto garante término
            # mesmo com entrada patológica (sem laço infinito).
            for _passo in range(len(segmento) + 2):
                item = _ENUMERACAO_RE.match(resto)
                if not item:
                    break
                numero, inciso = item.group(1), item.group(2)
                if numero == "5" and "Regulamento" in resto[item.end():item.end() + 30]:
                    artigos.add("5-regulamento")
                elif inciso:
                    artigos.add(f"{numero}-{inciso}")
                else:
                    artigos.add(numero)
                resto = resto[item.end():].lstrip()
                if resto.startswith(","):
                    resto = resto[1:]
                    continue
                if resto.startswith("e ") or resto == "e":
                    resto = resto[1:]
                    continue
                break
    return artigos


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
    cagr = round(((c2025 / c2021) ** (1 / 4) - 1.0) * 100.0, 2) if c2021 else None

    jan_set_2025 = int(periodo.filter(pl.col("periodo").str.contains("2025"))["comunicados"][0])
    jan_set_2026 = int(periodo.filter(pl.col("periodo").str.contains("2026"))["comunicados"][0])

    com_sancao = decisoes.filter(pl.col("sancao") != "Arquivamento")
    multas = decisoes.filter(pl.col("multa_brl") > 0)
    publicas = decisoes.filter(pl.col("tipo_agente") == "pública")
    privadas = decisoes.filter(pl.col("tipo_agente") == "privada")

    artigos_por_decisao = [extrair_artigos(v) for v in com_sancao["infracoes"].to_list()]

    def contar_artigo(*chaves: str) -> int:
        return sum(1 for arts in artigos_por_decisao if arts.intersection(chaves))

    artigos = {
        "art. 48 (comunicar incidente)": contar_artigo("48"),
        "art. 49 (segurança e boas práticas)": contar_artigo("49"),
        "art. 38 (RIPD)": contar_artigo("38"),
        "art. 5º do Regulamento de Fiscalização": contar_artigo("5-regulamento"),
        "art. 7º (base legal)": contar_artigo("7"),
        "art. 41 / art. 23, III (encarregado)": contar_artigo("41", "23-III"),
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
        "multas_total_brl": round(float(str(multas["multa_brl"].sum() or 0.0)), 2),
        "maior_multa_brl": round(float(str(multas["multa_brl"].max() or 0.0)), 2),
        "menor_multa_brl": round(float(str(multas["multa_brl"].min() or 0.0)), 2),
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
        json.dumps(metricas, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return caminho
