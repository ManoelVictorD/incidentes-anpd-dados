"""Testes do dashboard publicado (docs/ — baseline A6/A7/A39)."""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_sem_requisicao_externa(dashboard_html):
    # Nenhum recurso carregado de fora (script/link/img): links <a> para o
    # GitHub são navegação, não recurso — e são https (A6).
    assert "http://" not in dashboard_html
    assert 'src="http' not in dashboard_html
    assert "src='http" not in dashboard_html
    assert 'href="http://' not in dashboard_html
    assert "cdn" not in dashboard_html.lower()
    assert "frame-ancestors" not in dashboard_html


def test_dashboard_csp_e_frame_buster(dashboard_html):
    assert 'http-equiv="Content-Security-Policy"' in dashboard_html
    assert "default-src 'none'" in dashboard_html
    assert "unsafe-inline" not in dashboard_html
    app_js = (REPO_ROOT / "docs" / "app.js").read_text(encoding="utf-8")
    assert "window.top !== window.self" in app_js  # frame-buster em arquivo externo (A7/A39)
    scripts = re.findall(r"<script[^>]*>", dashboard_html, flags=re.IGNORECASE)
    assert len(scripts) == 2  # data.js + app.js, ambos locais
    assert not any("src=\"http" in s for s in scripts)
    assert not any("src='http" in s for s in scripts)


def test_dashboard_data_js_confere_com_metricas():
    dados_js = (REPO_ROOT / "docs" / "data.js").read_text(encoding="utf-8")
    payload = dados_js.split("window.INCIDENTES_ANPD =", 1)[1].strip().rstrip(";")
    dados = json.loads(payload)
    metricas = json.loads(
        (REPO_ROOT / "data" / "processed" / "metricas.json").read_text(encoding="utf-8")
    )
    for chave in [
        "total_anos_fechados_2021_2025",
        "total_serie_com_parcial_2026",
        "crescimento_jan_set_2026_pct",
        "decisoes_total",
        "multas_total_brl",
    ]:
        assert dados[chave] == metricas[chave], chave
    assert len(dados["decisoes"]) == 11
    assert len(dados["serie_anual"]) == 6
    assert len(dados["a_verificar"]) == 10


def test_dashboard_sem_console_log():
    app_js = (REPO_ROOT / "docs" / "app.js").read_text(encoding="utf-8")
    assert "console." not in app_js
    assert "console." not in (REPO_ROOT / "docs" / "index.html").read_text(encoding="utf-8")


def test_security_txt_existe():
    txt = (REPO_ROOT / "docs" / ".well-known" / "security.txt").read_text(encoding="utf-8")
    assert "Contact:" in txt
    assert "Expires:" in txt
    assert "github.com/ManoelVictorD/incidentes-anpd-dados" in txt


def test_grade_kpi_seis_itens_alinhados():
    # Regressao 16/12/2026 (AUD-02): 6 KPIs em grade auto-fit quebravam
    # 5+1, com o sexto fora da grade. Grade fixa 3x2 (2 colunas no
    # tablet/mobile) mantem todos alinhados.
    from pathlib import Path as _P
    css = (_P(__file__).resolve().parents[1] / "docs/styles.css").read_text(encoding="utf-8")
    assert "grid-template-columns:repeat(3,1fr)" in css
    assert "auto-fit" not in css.split(".kpis{")[1].split("}")[0]


def test_percentuais_e_data_em_pt_br():
    from pathlib import Path as _P
    js = (_P(__file__).resolve().parents[1] / "docs/app.js").read_text(encoding="utf-8")
    assert "function pct(" in js and "function dataBr(" in js
    assert 'D.crescimento_2021_2025_pct + "%"' not in js
