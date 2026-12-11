"""Testes do build (DuckDB) e da concordância entre motores."""
from __future__ import annotations

import duckdb

from incidentes_anpd_dados.build import REPO_ROOT

DUCKDB_PATH = REPO_ROOT / "data" / "processed" / "incidentes.duckdb"


def test_duckdb_existe_e_tem_as_tabelas():
    assert DUCKDB_PATH.exists()
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    try:
        tabelas = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
        assert {"comunicados_anuais", "decisoes", "medidas_preventivas", "requerimentos"} <= tabelas
        assert con.execute("SELECT COUNT(*) FROM comunicados_anuais").fetchone()[0] == 6
        assert con.execute("SELECT COUNT(*) FROM decisoes").fetchone()[0] == 11
    finally:
        con.close()


def test_duckdb_crescimento_anual_view():
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    try:
        linhas = con.execute(
            "SELECT ano, comunicados, crescimento_pct FROM vw_crescimento_anual ORDER BY ano"
        ).fetchall()
        por_ano = {ano: (total, pct) for ano, total, pct in linhas}
        assert por_ano[2022][1] == 47.85  # 275/186 - 1
        assert por_ano[2025][1] == 17.56  # 395/336 - 1
        assert por_ano[2021][1] is None  # sem ano anterior
    finally:
        con.close()


def test_duckdb_sancoes_por_artigo_view():
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    try:
        linhas = dict(
            con.execute("SELECT artigo, decisoes FROM vw_sancoes_por_artigo").fetchall()
        )
        assert linhas["art. 48"] == 6
        assert linhas["art. 49"] == 4
        assert linhas["art. 38"] == 3
    finally:
        con.close()


def test_analyze_concorda_entre_motores():
    import subprocess
    import sys

    proc = subprocess.run(
        [sys.executable, "scripts/analyze.py"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "concordam" in proc.stdout
