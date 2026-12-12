#!/usr/bin/env python3
"""Gera o notebook reproduzível (notebooks/analise-incidentes-anpd.ipynb).

O notebook é gerado a partir deste script (fonte única de verdade) e
depois executado do zero com `jupyter nbconvert --to notebook --execute`.
Nada no notebook é digitado à mão: cada célula é construída aqui.
"""
from __future__ import annotations

import sys
from pathlib import Path

import nbformat as nbf

REPO_ROOT = Path(__file__).resolve().parents[1]
DESTINO = REPO_ROOT / "notebooks" / "analise-incidentes-anpd.ipynb"


def celula_md(texto: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(texto.strip())


def celula_codigo(codigo: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell(codigo.strip())


def construir() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    }
    nb.cells = [
        celula_md(
            """# Incidentes na ANPD — análise reproduzível (2021–2026)

**Pergunta:** o que os números públicos da ANPD mostram sobre os avisos de
incidente de segurança e as decisões sancionadoras — e o que eles ainda não
mostram?

**Regra deste notebook:** nenhum número sem fonte pública citada com data.
Número sem fonte vai para `data/raw/a_verificar.csv` e **não** é usado como
fato. Divergência entre fontes oficiais é registrada, nunca ajustada.

**Fontes:** ANPD, Balanço 6 anos (05/11/2026); ANPD, 3º Relatório de Ciclo
de Monitoramento (12/2025); Futture.ai, "LGPD, 5 anos de sanções"
(18/11/2026). Registro completo em `data/raw/fontes.csv`.

**Como executar do zero:** `jupyter nbconvert --to notebook --execute notebooks/analise-incidentes-anpd.ipynb`
"""
        ),
        celula_codigo(
            """import json
from pathlib import Path

import duckdb
import polars as pl

REPO = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
RAW = REPO / "data" / "raw"
print("repo:", REPO)
print("duckdb:", duckdb.__version__, "| polars:", pl.__version__)
"""
        ),
        celula_md(
            """## 1. Carregar e validar os dados brutos

A validação é o primeiro passo: colunas obrigatórias, sem nulos, anos em
2021–2026, 2026 marcado como parcial. Se qualquer regra falhar, o notebook
para aqui — dado ruim nunca vira gráfico.
"""
        ),
        celula_codigo(
            """import sys

sys.path.insert(0, str(REPO / "src"))
from incidentes_anpd_dados.validate import validar_tudo

erros = validar_tudo()
assert not erros, "validação falhou: " + "\\n".join(erros)
print("OK: todos os CSVs brutos passaram na validação.")
"""
        ),
        celula_md(
            """## 2. Série anual de comunicados (DuckDB)

Os comunicados de incidente de segurança recebidos pela ANPD, por ano.
2026 é parcial (janeiro a setembro).
"""
        ),
        celula_codigo(
            """con = duckdb.connect(str(REPO / "data" / "processed" / "incidentes.duckdb"), read_only=True)
serie = con.execute(
    "SELECT ano, comunicados, periodo FROM comunicados_anuais ORDER BY ano"
).fetchall()
con.close()
for ano, total, periodo in serie:
    print(f"{ano}: {total:>4} comunicados ({periodo})")
"""
        ),
        celula_md(
            """## 3. Crescimento — a mesma conta em Polars

O crescimento 2021→2025 e o comparativo janeiro–setembro de 2026,
calculados em Polars e conferidos contra o SQL do passo anterior.
"""
        ),
        celula_codigo(
            """anual = pl.read_csv(RAW / "comunicados_anuais.csv").with_columns(
    pl.col("ano").cast(pl.Int64), pl.col("comunicados").cast(pl.Int64)
)
fechados = anual.filter(pl.col("periodo") == "ano fechado")
c2021 = fechados.filter(pl.col("ano") == 2021)["comunicados"][0]
c2025 = fechados.filter(pl.col("ano") == 2025)["comunicados"][0]
print(f"2021: {c2021} → 2025: {c2025} = +{(c2025 / c2021 - 1) * 100:.2f}%")
print(f"CAGR 2021–2025: {((c2025 / c2021) ** (1 / 4) - 1) * 100:.2f}% ao ano")
periodo = pl.read_csv(RAW / "comunicados_periodo_2026.csv").with_columns(
    pl.col("comunicados").cast(pl.Int64)
)
p25 = periodo.filter(pl.col("periodo").str.contains("2025"))["comunicados"][0]
p26 = periodo.filter(pl.col("periodo").str.contains("2026"))["comunicados"][0]
print(f"jan–set 2025: {p25} → jan–set 2026: {p26} = +{(p26 / p25 - 1) * 100:.2f}%")
"""
        ),
        celula_md(
            """## 4. Achado de qualidade de dados: a soma não fecha em 3

A soma da série (1.967) é três comunicados maior que o total declarado no
Balanço 6 anos (1.964). O projeto **não** ajusta os números para fechar a
conta: a divergência é registrada como achado, com as variantes por ano em
`data/raw/a_verificar.csv`.
"""
        ),
        celula_codigo(
            """total_serie = int(anual["comunicados"].sum())
total_declarado = 1964
print(f"soma da série: {total_serie}")
print(f"total declarado no Balanço 6 anos: {total_declarado}")
print(f"divergência: {total_serie - total_declarado} comunicados "
      f"({(total_serie - total_declarado) / total_declarado * 100:.2f}%)")
assert total_serie - total_declarado == 3
"""
        ),
        celula_md(
            """## 5. Decisões sancionadoras: quem foi sancionado, por quê

As 11 decisões de 1ª instância (jul/2023–out/2026). O art. 48 — comunicar
o incidente em até 3 dias úteis — é o artigo mais sancionado.
"""
        ),
        celula_codigo(
            """decisoes = pl.read_csv(RAW / "decisoes_sancionadoras.csv").with_columns(
    pl.col("multa_brl").cast(pl.Float64)
)
print("decisões:", decisoes.height)
print("contra órgãos públicos:", decisoes.filter(pl.col("tipo_agente") == "pública").height)
print("contra empresas privadas:", decisoes.filter(pl.col("tipo_agente") == "privada").height)
print("nascidas de incidente:", decisoes.filter(pl.col("nasceu_de_incidente") == "sim").height)
multas = decisoes.filter(pl.col("multa_brl") > 0)
print(f"multas: {multas.height} — total R$ {multas['multa_brl'].sum():,.2f}")
from incidentes_anpd_dados.metrics import extrair_artigos

com_sancao = decisoes.filter(pl.col("sancao") != "Arquivamento")
for artigo in ["48", "49", "38"]:
    # Com contexto de "art./arts.": "art. 148" e "48 mil" não são art. 48.
    n = sum(1 for v in com_sancao["infracoes"] if artigo in extrair_artigos(v))
    print(f"art. {artigo}: {n} decisões com sanção")
"""
        ),
        celula_md(
            """## 6. O que NÃO dá para afirmar (ainda)

A lista de pendências de verificação — o notebook imprime, não esconde.
O número "971 comunicados em 2026" está aqui, não na análise.
"""
        ),
        celula_codigo(
            """a_verificar = pl.read_csv(RAW / "a_verificar.csv")
print(f"itens a verificar: {a_verificar.height}")
for item, status in zip(a_verificar["item"], a_verificar["status"]):
    print(f"- [{status}] {item}")
"""
        ),
        celula_md(
            """## 7. Métricas finais (o JSON que alimenta relatório e dashboard)
"""
        ),
        celula_codigo(
            """from incidentes_anpd_dados.metrics import calcular_metricas

metricas = calcular_metricas()
print(json.dumps(
    {k: metricas[k] for k in [
        "total_anos_fechados_2021_2025", "total_serie_com_parcial_2026",
        "divergencia_soma_vs_declarado", "crescimento_2021_2025_pct",
        "crescimento_jan_set_2026_pct", "decisoes_total",
        "multas_total_brl", "medidas_preventivas_total",
        "requerimentos_2025_total", "requerimentos_2026_jan_ago",
    ]},
    ensure_ascii=False, indent=2, allow_nan=False,
))
"""
        ),
    ]
    return nb


def main() -> int:
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(construir(), str(DESTINO))
    print(f"Notebook gerado: {DESTINO}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
