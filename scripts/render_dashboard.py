#!/usr/bin/env python3
"""Renderiza os dados do dashboard (docs/data.js) a partir das métricas.

O dashboard é 100% estático: nenhum fetch, nenhuma dependência externa.
Os dados são embutidos em docs/data.js, gerado por este script a partir
de data/processed/metricas.json + data/raw/*.csv.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW = REPO_ROOT / "data" / "raw"
DOCS = REPO_ROOT / "docs"


def _ler_csv(nome: str) -> list[dict]:
    with open(RAW / nome, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    metricas_path = REPO_ROOT / "data" / "processed" / "metricas.json"
    if not metricas_path.exists():
        print("ERRO: metricas.json não existe — rode build_dataset.py antes.", file=sys.stderr)
        return 1
    metricas = json.loads(metricas_path.read_text(encoding="utf-8"))
    dados = {
        "versao_dataset": metricas["versao_dataset"],
        "gerado_em": metricas["gerado_em"],
        "serie_anual": metricas["serie_anual"],
        "total_anos_fechados_2021_2025": metricas["total_anos_fechados_2021_2025"],
        "total_serie_com_parcial_2026": metricas["total_serie_com_parcial_2026"],
        "total_declarado_balanco_6_anos": metricas["total_declarado_balanco_6_anos"],
        "divergencia_soma_vs_declarado": metricas["divergencia_soma_vs_declarado"],
        "crescimento_2021_2025_pct": metricas["crescimento_2021_2025_pct"],
        "cagr_2021_2025_pct": metricas["cagr_2021_2025_pct"],
        "jan_set_2025": metricas["jan_set_2025"],
        "jan_set_2026": metricas["jan_set_2026"],
        "crescimento_jan_set_2026_pct": metricas["crescimento_jan_set_2026_pct"],
        "decisoes_total": metricas["decisoes_total"],
        "decisoes_publicas": metricas["decisoes_publicas"],
        "decisoes_privadas": metricas["decisoes_privadas"],
        "decisoes_com_sancao": metricas["decisoes_com_sancao"],
        "decisoes_arquivadas": metricas["decisoes_arquivadas"],
        "decisoes_nascidas_de_incidente": metricas["decisoes_nascidas_de_incidente"],
        "multas_quantidade": metricas["multas_quantidade"],
        "multas_total_brl": metricas["multas_total_brl"],
        "artigos_mais_sancionados": metricas["artigos_mais_sancionados"],
        "decisoes_por_setor": metricas["decisoes_por_setor"],
        "decisoes_por_ano": metricas["decisoes_por_ano"],
        "medidas_preventivas_total": metricas["medidas_preventivas_total"],
        "requerimentos_2025_total": metricas["requerimentos_2025_total"],
        "requerimentos_2026_jan_ago": metricas["requerimentos_2026_jan_ago"],
        "tempo_medio_decisao_2024_dias": metricas["tempo_medio_decisao_2024_dias"],
        "avisos": metricas["avisos"],
        "decisoes": _ler_csv("decisoes_sancionadoras.csv"),
        "medidas_preventivas": _ler_csv("medidas_preventivas.csv"),
        "a_verificar": _ler_csv("a_verificar.csv"),
        "requerimentos": _ler_csv("requerimentos_titulares.csv"),
    }
    DOCS.mkdir(parents=True, exist_ok=True)
    destino = DOCS / "data.js"
    destino.write_text(
        "/* Gerado por scripts/render_dashboard.py — não editar à mão. */\n"
        "window.INCIDENTES_ANPD = "
        + json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False)
        + ";\n",
        encoding="utf-8",
    )
    print(f"Dashboard data gerado: {destino} ({destino.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
