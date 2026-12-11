"""Testes do relatório HTML (baseline A6/A7/A39)."""
from __future__ import annotations

import re


def test_relatorio_sem_script_e_sem_http(report_html):
    assert "<script" not in report_html.lower()
    assert "http://" not in report_html
    assert "frame-ancestors" not in report_html


def test_relatorio_tem_csp_meta(report_html):
    assert 'http-equiv="Content-Security-Policy"' in report_html
    assert "default-src 'none'" in report_html


def test_relatorio_traz_os_numeros_chave(report_html):
    assert "1.544" in report_html  # total anos fechados formatado pt-BR
    assert "423" in report_html
    assert "153.784.071,33" in report_html or "R$ 153.784.071,33" in report_html
    assert "Telekall" in report_html
    assert "ByteDance" in report_html
    assert "971" in report_html  # só na seção "o que NÃO afirma"
    assert "a verificar" in report_html.lower()


def test_relatorio_sem_link_quebrado_interno(report_html):
    hrefs = re.findall(r'href="([^"]+)"', report_html)
    relativos = [h for h in hrefs if not h.startswith(("https://", "#", "mailto:"))]
    assert relativos, "relatório sem links relativos — esperado ao menos fontes/metodologia"
    for href in relativos:
        assert ".." in href or href.endswith(".html"), href


def test_relatorio_escapa_payload_xss(metricas):
    """Teste adversário (A21): payload injetado num texto do dataset tem que
    sair escapado no HTML — nunca como tag executável."""
    from incidentes_anpd_dados.report import gerar_relatorio

    payload = '<script>alert(1)</script><img src=x onerror=alert(2)>'
    m = dict(metricas)
    m["avisos"] = [payload]
    saida = gerar_relatorio(m)
    assert payload not in saida
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in saida
    assert "&lt;img src=x onerror=alert(2)&gt;" in saida
    assert "<script" not in saida.lower()
