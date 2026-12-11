#!/usr/bin/env python3
"""Renderiza o relatório HTML (report/index.html) a partir das métricas.

Uso: python scripts/render_report.py [--data YYYY-MM-DD]
A flag --data existe para compatibilidade com o CI dos projetos irmãos;
a data é registrada no rodapé do relatório quando informada.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from incidentes_anpd_dados.report import salvar_relatorio

REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=None, help="data de referência (YYYY-MM-DD)")
    args = parser.parse_args()
    metricas_path = REPO_ROOT / "data" / "processed" / "metricas.json"
    if not metricas_path.exists():
        print("ERRO: metricas.json não existe — rode build_dataset.py antes.", file=sys.stderr)
        return 1
    metricas = json.loads(metricas_path.read_text(encoding="utf-8"))
    if args.data:
        metricas["gerado_em"] = args.data
    destino = salvar_relatorio(metricas)
    print(f"Relatório gerado: {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
