"""Testes de validação dos dados brutos (baseline A9/A10)."""
from __future__ import annotations

import polars as pl

from incidentes_anpd_dados.validate import (
    RAW,
    carregar_csv,
    validar_comunicados_anuais,
    validar_decisoes,
    validar_tudo,
)


def test_validacao_geral_passal():
    assert validar_tudo() == []


def test_manifest_linhas_conferem():
    import json

    manifesto = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
    for entrada in manifesto["arquivos"]:
        df = carregar_csv(entrada["arquivo"])
        assert len(df) == entrada["linhas"], entrada["arquivo"]


def test_serie_anual_completa_e_parcial_marcada():
    df = carregar_csv("comunicados_anuais.csv")
    anos = sorted(int(a) for a in df["ano"].to_list())
    assert anos == [2021, 2022, 2023, 2024, 2025, 2026]
    assert validar_comunicados_anuais(df) == []
    linha_2026 = df.filter(pl.col("ano") == "2026")
    assert linha_2026["periodo"][0] == "jan-set"
    assert int(linha_2026["comunicados"][0]) == 423


def test_decisoes_onze_e_formatos():
    df = carregar_csv("decisoes_sancionadoras.csv")
    assert len(df) == 11
    assert validar_decisoes(df) == []
    assert set(df["tipo_agente"].to_list()) == {"pública", "privada"}


def test_nenhuma_fonte_sem_registro():
    fontes = carregar_csv("fontes.csv")
    declaradas = set(fontes["fonte_id"].to_list())
    for nome in [
        "comunicados_anuais.csv",
        "decisoes_sancionadoras.csv",
        "medidas_preventivas.csv",
        "requerimentos_titulares.csv",
    ]:
        df = carregar_csv(nome)
        usados = set(df["fonte_id"].to_list())
        assert usados <= declaradas, nome


def test_todas_as_urls_https():
    fontes = carregar_csv("fontes.csv")
    assert all(str(u).startswith("https://") for u in fontes["url"].to_list())


def test_a_verificar_nao_e_fonte_de_numero():
    df = carregar_csv("a_verificar.csv")
    assert len(df) >= 1
    assert "971" in " ".join(df["alegacao"].to_list())
    assert all(s in {"a verificar", "divergência registrada"} for s in df["status"].to_list())
