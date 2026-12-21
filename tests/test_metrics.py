"""Testes das métricas — cada número publicado é conferido contra o dado bruto."""
from __future__ import annotations


def test_totais_da_serie(metricas):
    assert metricas["total_anos_fechados_2021_2025"] == 1544  # 186+275+352+336+395
    assert metricas["total_serie_com_parcial_2026"] == 1967  # + 423
    assert metricas["total_declarado_balanco_6_anos"] == 1964
    assert metricas["divergencia_soma_vs_declarado"] == 3
    assert metricas["serie_anual"][0] == {"ano": 2021, "comunicados": 186, "periodo": "ano fechado"}
    assert metricas["serie_anual"][-1] == {"ano": 2026, "comunicados": 423, "periodo": "jan-set"}


def test_crescimentos_publicados(metricas):
    # +112,37% de 2021 a 2025; CAGR 20,73% a.a.; +31,78% jan–set 2026.
    assert metricas["crescimento_2021_2025_pct"] == 112.37
    assert metricas["cagr_2021_2025_pct"] == 20.72
    assert metricas["jan_set_2025"] == 321
    assert metricas["jan_set_2026"] == 423
    assert metricas["crescimento_jan_set_2026_pct"] == 31.78


def test_decisoes(metricas):
    assert metricas["decisoes_total"] == 11
    assert metricas["decisoes_publicas"] == 9
    assert metricas["decisoes_privadas"] == 2
    assert metricas["decisoes_com_sancao"] == 10
    assert metricas["decisoes_arquivadas"] == 1
    assert metricas["decisoes_nascidas_de_incidente"] == 7


def test_multas(metricas):
    assert metricas["multas_quantidade"] == 2
    assert metricas["multas_total_brl"] == 153784071.33  # 14.400 + 153.769.671,33
    assert metricas["maior_multa_brl"] == 153769671.33
    assert metricas["menor_multa_brl"] == 14400.0


def test_artigos_mais_sancionados(metricas):
    artigos = {a["artigo"]: a["decisoes"] for a in metricas["artigos_mais_sancionados"]}
    assert artigos["art. 48 (comunicar incidente)"] == 6
    assert artigos["art. 49 (segurança e boas práticas)"] == 4
    assert artigos["art. 38 (RIPD)"] == 3


def test_requerimentos_e_medidas(metricas):
    assert metricas["requerimentos_2025_total"] == 12701
    assert metricas["requerimentos_2026_jan_ago"] == 9548
    assert metricas["medidas_preventivas_total"] == 6
    assert metricas["tempo_medio_decisao_2024_dias"]["valor_publicado"] == 609


def test_avisos_registram_o_que_nao_se_afirma(metricas):
    texto = " ".join(metricas["avisos"])
    assert "971" in texto
    assert "PARCIAL" in texto
    assert "1.967" in texto or "1967" in texto


# --- Auditoria 12/12 (frente 3, grupo B): regressões de métricas ---

def test_pct_base_zero_nao_explode():
    from incidentes_anpd_dados.metrics import _pct

    assert _pct(10, 0) is None
    assert _pct(0, 0) is None
    assert _pct(110, 100) == 10.0


def test_extrair_artigos_com_contexto():
    from incidentes_anpd_dados.metrics import extrair_artigos

    assert "48" not in extrair_artigos("art. 148")
    assert "48" not in extrair_artigos("art. 480")
    assert "48" not in extrair_artigos("multa de 48 mil")
    assert extrair_artigos("art. 41 e art. 23, III") == {"41", "23-III"}
    assert extrair_artigos("arts. 37, 38 e 48; art. 5º do Regulamento") == {
        "37", "38", "48", "5-regulamento"}


def test_salvar_metricas_rejeita_inf_nan(tmp_path, monkeypatch):
    import pytest

    import incidentes_anpd_dados.metrics as metrics

    monkeypatch.setattr(metrics, "PROCESSED", tmp_path)
    with pytest.raises(ValueError):
        metrics.salvar_metricas({"a": float("inf")})
    with pytest.raises(ValueError):
        metrics.salvar_metricas({"a": float("nan")})


# --- Frente H2 21/12: mutação — calcular_metricas nunca era chamada
# pelos testes de mutação (454/545 mutantes sem teste, score 11,2%).
# Conferência exata do dict inteiro contra o JSON publicado mata os
# mutantes de cálculo; salvar confere bytes e caminho exatos.

def test_calcular_metricas_reproduz_json_publicado(metricas):
    from incidentes_anpd_dados.metrics import calcular_metricas

    assert calcular_metricas() == metricas


def test_salvar_metricas_bytes_e_caminho_exatos(tmp_path, monkeypatch):
    import json

    import incidentes_anpd_dados.metrics as metrics

    monkeypatch.setattr(metrics, "PROCESSED", tmp_path / "sub")
    caminho = metrics.salvar_metricas({"b": "ação", "a": 1})
    assert caminho == tmp_path / "sub" / "metricas.json"
    esperado = json.dumps(
        {"b": "ação", "a": 1}, ensure_ascii=False, indent=2, allow_nan=False
    ) + "\n"
    assert caminho.read_text(encoding="utf-8") == esperado


def test_pct_fronteiras_exatas():
    from incidentes_anpd_dados.metrics import _pct

    assert _pct(100, 100) == 0.0
    assert _pct(50, 100) == -50.0
    assert _pct(1, 3) == -66.67
    assert _pct(2, 3) == -33.33


def test_extrair_artigos_fronteiras():
    from incidentes_anpd_dados.metrics import extrair_artigos

    assert extrair_artigos("") == set()
    assert extrair_artigos("sem artigo nenhum") == set()
    assert extrair_artigos("art. 5") == {"5"}
    assert extrair_artigos("art. 5º do Regulamento") == {"5-regulamento"}
    assert extrair_artigos("art. 23, III e art. 41") == {"23-III", "41"}
    assert extrair_artigos("arts. 37 e 38") == {"37", "38"}
