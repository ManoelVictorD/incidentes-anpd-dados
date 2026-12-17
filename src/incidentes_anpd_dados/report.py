"""Geração do relatório HTML (report/index.html).

Regras de segurança do artefato (baseline A7/A39):
- CSP via <meta http-equiv> — SEM frame-ancestors (só vale por header);
  o frame-buster em JS compensa no Pages.
- Zero <script>: nenhum JavaScript no relatório (o frame-buster vive só no
  dashboard publicado em docs/, onde o framing é uma ameaça real).
- Todo texto vindo dos CSVs passa por html.escape.
- Nenhuma URL http:// fora localhost.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from .charts import (
    ARDOSIA,
    AZUL,
    MAGENTA,
    grafico_barras,
    grafico_barras_horizontais,
    grafico_donut,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PROCESSED = REPO_ROOT / "data" / "processed"
RAW = REPO_ROOT / "data" / "raw"

CSP = (
    "default-src 'none'; "
    "style-src 'unsafe-inline'; img-src 'self' data:; "
    "font-src 'self'; base-uri 'none'; form-action 'none'"
)

CSS = """
:root{--ardosia:#111827;--magenta:#BE185D;--azul:#0369A1;--cinza:#6B7280;--borda:#E5E7EB;--fundo:#F9FAFB}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:var(--ardosia);background:var(--fundo);line-height:1.6}
header{background:var(--ardosia);color:#fff;padding:2.5rem 1.5rem}
header .wrap,main{max-width:960px;margin:0 auto}
header h1{margin:0 0 .4rem;font-size:2rem;line-height:1.2}
header h1 span{color:#F9A8D4}
header p{margin:.2rem 0;color:#D1D5DB}
.kicker{color:#7DD3FC !important;text-transform:uppercase;letter-spacing:.12em;font-size:.8rem;font-weight:700}
main{padding:2rem 1.5rem 4rem}
section{background:#fff;border:1px solid var(--borda);border-radius:12px;padding:1.5rem;margin-bottom:1.5rem}
h2{margin-top:0;color:var(--ardosia);border-bottom:3px solid var(--magenta);padding-bottom:.4rem}
h3{color:var(--azul)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem;margin:1rem 0}
.kpi{border:1px solid var(--borda);border-left:5px solid var(--magenta);border-radius:8px;padding:1rem;background:#fff}
.kpi.azul{border-left-color:var(--azul)}
.kpi .n{font-size:1.9rem;font-weight:800;line-height:1.1}
.kpi .l{font-size:.85rem;color:var(--cinza)}
table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{text-align:left;padding:.5rem .6rem;border-bottom:1px solid var(--borda);vertical-align:top}
th{background:var(--ardosia);color:#fff}
tr:nth-child(even) td{background:#F9FAFB}
.aviso{background:#FFF7ED;border:1px solid #FDBA74;border-left:5px solid #EA580C;border-radius:8px;padding:1rem}
.aviso h3{color:#9A3412;margin-top:0}
code{background:#F3F4F6;padding:.1rem .35rem;border-radius:4px}
footer{max-width:960px;margin:0 auto;padding:0 1.5rem 3rem;color:var(--cinza);font-size:.85rem}
a{color:var(--azul)}
.muted{color:var(--cinza);font-size:.9rem}
"""

def _esc(texto) -> str:
    return html.escape(str(texto), quote=True)


def _brl(valor: float) -> str:
    return (
        "R$ "
        + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )


def _fmt_int(valor: int) -> str:
    return f"{valor:,}".replace(",", ".")


def gerar_relatorio(metricas: dict) -> str:
    serie = metricas["serie_anual"]
    grafico_serie = grafico_barras(
        serie, titulo="Comunicados de incidente recebidos pela ANPD, por ano"
    )
    artigos = [
        {"artigo": a["artigo"], "decisoes": a["decisoes"]}
        for a in metricas["artigos_mais_sancionados"]
    ]
    grafico_artigos = grafico_barras_horizontais(
        artigos, "artigo", "decisoes", titulo="Artigos mais sancionados (10 decisões com sanção)"
    )
    donut = grafico_donut(
        [
            ("Órgãos públicos", metricas["decisoes_publicas"], MAGENTA),
            ("Empresas privadas", metricas["decisoes_privadas"], AZUL),
        ],
        titulo="Decisões por tipo de agente",
    )

    import csv as _csv

    with open(RAW / "decisoes_sancionadoras.csv", encoding="utf-8", newline="") as fh:
        linhas_decisoes = list(_csv.DictReader(fh))
    with open(RAW / "medidas_preventivas.csv", encoding="utf-8", newline="") as fh:
        linhas_medidas = list(_csv.DictReader(fh))
    with open(RAW / "a_verificar.csv", encoding="utf-8", newline="") as fh:
        linhas_verificar = list(_csv.DictReader(fh))

    linhas_tabela = "".join(
        f"<tr><td>{_esc(d['agente'])}</td><td>{_esc(d['data_decisao'])}</td>"
        f"<td>{_esc(d['tipo_agente'])}</td><td>{_esc(d['infracoes'])}</td>"
        f"<td>{_esc(d['sancao'])}</td>"
        f"<td>{_brl(float(d['multa_brl'])) if float(d['multa_brl']) > 0 else '—'}</td></tr>"
        for d in linhas_decisoes
    )
    linhas_medidas_html = "".join(
        f"<tr><td>{_esc(m['alvo'])}</td><td>{_esc(m['data_medida'])}</td>"
        f"<td>{_esc(m['medida'])}</td></tr>"
        for m in linhas_medidas
    )
    linhas_av = "".join(
        f"<tr><td>{_esc(v['item'])}</td><td>{_esc(v['alegacao'])}</td>"
        f"<td>{_esc(v['status'])}</td><td>{_esc(v['observacao'])}</td></tr>"
        for v in linhas_verificar
    )
    avisos = "".join(f"<li>{_esc(a)}</li>" for a in metricas["avisos"])

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="description" content="Análise reproduzível dos avisos de incidente e das decisões sancionadoras da ANPD (2021–2026). Dataset versionado, notebook executável e metodologia aberta.">
<title>Incidentes na ANPD — análise de dados (2021–2026)</title>
<style>{CSS}</style>
</head>
<body>
<header><div class="wrap">
<p class="kicker">Análise de dados · LGPD · ANPD</p>
<h1>Incidentes na ANPD: <span>o que os números mostram — e o que ainda não mostram</span></h1>
<p>Comunicados de incidente de segurança e decisões sancionadoras da Autoridade Nacional de Proteção de Dados, de 2021 a setembro de 2026. Análise reproduzível em DuckDB + Polars, com dataset versionado e fontes citadas com data.</p>
<p class="muted">Dataset v{metricas['versao_dataset']} · gerado em {metricas['gerado_em']} · Todos os números têm fonte pública — ver <a href="../docs/fontes.html" style="color:#7DD3FC">fontes</a> e <a href="../docs/metodologia.html" style="color:#7DD3FC">metodologia</a>.</p>
</div></header>
<main>
<section><h2>Em resumo</h2>
<div class="kpis">
<div class="kpi"><div class="n">{_fmt_int(metricas['total_anos_fechados_2021_2025'])}</div><div class="l">comunicados em anos fechados (2021–2025)</div></div>
<div class="kpi azul"><div class="n">+{metricas['crescimento_2021_2025_pct']}%</div><div class="l">crescimento de 2021 (186) a 2025 (395)</div></div>
<div class="kpi"><div class="n">{metricas['comunicados_2026_parcial']}</div><div class="l">comunicados em 2026 (jan–set, parcial)</div></div>
<div class="kpi azul"><div class="n">+{metricas['crescimento_jan_set_2026_pct']}%</div><div class="l">jan–set 2026 vs jan–set 2025 (321 → 423)</div></div>
<div class="kpi"><div class="n">{metricas['decisoes_total']}</div><div class="l">processos sancionadores decididos</div></div>
<div class="kpi azul"><div class="n">{_brl(metricas['multas_total_brl'])}</div><div class="l">em multas aplicadas (2 multas)</div></div>
</div>
<p><strong>A leitura central:</strong> os comunicados mais que dobraram em quatro anos (CAGR de {metricas['cagr_2021_2025_pct']}% ao ano, 2021–2025) e 2026 já superou o total de 2025 em apenas nove meses. Ao mesmo tempo, a sanção segue rara e concentrada: 11 decisões em cinco anos, 9 contra órgãos públicos, e o artigo mais sancionado é o art. 48 — comunicar o incidente em até 3 dias úteis (6 de 10 decisões com sanção). Comunicar é dever e exposição ao mesmo tempo: a comunicação abre a porta para a ANPD olhar segurança, RIPD e encarregado.</p>
</section>
<section><h2>Comunicados de incidente por ano</h2>
{grafico_serie}
<p class="muted">* 2026 é parcial (janeiro a setembro). Fonte: ANPD, 3º Relatório de Ciclo de Monitoramento (12/2025) e Balanço ANPD 6 anos (05/11/2026).</p>
</section>
<section><h2>As 11 decisões sancionadoras</h2>
{donut}
<table><thead><tr><th>Agente</th><th>Decisão</th><th>Tipo</th><th>Infrações reconhecidas</th><th>Sanção</th><th>Multa</th></tr></thead><tbody>{linhas_tabela}</tbody></table>
<p><strong>{metricas['decisoes_nascidas_de_incidente']} das {metricas['decisoes_total']} decisões nasceram de um incidente de segurança.</strong> Órgãos públicos não podem ser multados (LGPD, art. 52, § 3º): para eles, a sanção mais dura é a publicização, aplicada ao INSS (60 dias) e a Feira de Santana (6 meses). Nenhum processo sancionador foi concluído em 2025; o tempo médio dos concluídos em 2024 chegou a 609 dias (valor publicado).</p>
<h3>Artigos mais sancionados</h3>
{grafico_artigos}
</section>
<section><h2>Medidas preventivas contra plataformas</h2>
<table><thead><tr><th>Alvo</th><th>Data</th><th>Medida</th></tr></thead><tbody>{linhas_medidas_html}</tbody></table>
<p class="muted">Os processos de fundo dessas medidas seguem abertos. Três temas se repetem: IA treinada com dados de usuários, biometria e crianças e adolescentes.</p>
</section>
<section><h2>Requerimentos de titulares</h2>
<p>Os requerimentos de titulares e denúncias cresceram dez vezes em dois anos: de 496 no 1º semestre de 2023 para 4.956 no 1º semestre de 2025. Em 2025 foram {_fmt_int(metricas['requerimentos_2025_total'])} no total; de janeiro a agosto de 2026, {_fmt_int(metricas['requerimentos_2026_jan_ago'])} (+28,45% sobre o mesmo período de 2025, segundo o Balanço 6 anos).</p>
</section>
<section><div class="aviso"><h3>O que este relatório NÃO afirma</h3>
<ul>{avisos}</ul>
<table><thead><tr><th>Item</th><th>Alegação</th><th>Status</th><th>Observação</th></tr></thead><tbody>{linhas_av}</tbody></table>
</div></section>
<section><h2>Como reproduzir</h2>
<p><code>python scripts/build_dataset.py</code> valida os CSVs, constrói o DuckDB e recalcula <code>data/processed/metricas.json</code>. <code>python scripts/analyze.py</code> roda as mesmas agregações em Polars e em DuckDB e compara os dois motores. O notebook <code>notebooks/analise-incidentes-anpd.ipynb</code> executa do zero com <code>jupyter nbconvert --to notebook --execute</code>. Os testes (<code>pytest</code>) conferem cada número publicado contra o dado bruto.</p>
</section>
</main>
<footer><p>incidentes-anpd-dados · Análise de dados pública e reproduzível · Licença MIT · Dados: ANPD e análises que a citam (ver data/raw/fontes.csv) · Conteúdo educativo, não é parecer jurídico.</p></footer>
</body>
</html>
"""


def salvar_relatorio(metricas: dict) -> Path:
    destino = REPO_ROOT / "report" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(gerar_relatorio(metricas), encoding="utf-8")
    return destino
