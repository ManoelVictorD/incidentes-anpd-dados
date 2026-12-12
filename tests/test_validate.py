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


# --- Auditoria 12/12 (frente 3, grupo B): regressões de validação ---

def _df_decisoes(**over):
    dados = {"agente": ["X"], "data_decisao": ["2026-01"], "tipo_agente": ["privada"],
             "setor": ["s"], "infracoes": ["art. 48"], "sancao": ["Multa"],
             "multa_brl": ["100.0"], "nasceu_de_incidente": ["sim"], "fonte_id": ["f1"]}
    dados.update(over)
    return pl.DataFrame(dados)


def test_decisoes_data_impossivel_rejeitada():
    for data in ("2026-13", "2026-00", "9999-99", "0000-01"):
        assert validar_decisoes(_df_decisoes(data_decisao=[data])), data
    assert validar_decisoes(_df_decisoes()) == []


def test_decisoes_multa_nao_finita_rejeitada():
    for multa in ("inf", "NaN", "1e308", "-1", "1.000,50"):
        assert validar_decisoes(_df_decisoes(multa_brl=[multa])), multa


def test_fontes_url_validada_de_verdade():
    from incidentes_anpd_dados.validate import validar_fontes

    def erros(url):
        return validar_fontes(pl.DataFrame({"fonte_id": ["f1"], "url": [url]}), {"f1"})

    assert erros("https://exemplo.com") == []
    assert erros("HTTPS://exemplo.com") == []  # esquema em caixa alta é HTTPS
    for url in ('https://exemplo.com" onclick="alert(1)',
                "https://usuario" + ":senha@exemplo.com",
                "https://", "https://exa mplo.com", "http://exemplo.com"):
        assert erros(url), url


def test_manifest_tipo_errado_vira_erro_nao_excecao(tmp_path, monkeypatch):
    import incidentes_anpd_dados.validate as validate

    for conteudo in ("[]", '{"arquivos":{}}', '{"arquivos":["x"]}',
                     '{"arquivos":null}',
                     '{"arquivos":[{"arquivo":"fontes.csv","linhas":true}]}'):
        (tmp_path / "manifest.json").write_text(conteudo, encoding="utf-8")
        monkeypatch.setattr(validate, "RAW", tmp_path)
        erros = validate.validar_tudo()  # não pode lançar AttributeError/TypeError
        assert erros and any("manifest" in e for e in erros), conteudo


def test_carregar_csv_rejeita_traversal():
    import pytest

    from incidentes_anpd_dados.validate import ErroValidacao

    with pytest.raises(ErroValidacao):
        carregar_csv("../../etc/passwd")
