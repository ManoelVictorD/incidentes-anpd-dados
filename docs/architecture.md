# Arquitetura — incidentes-anpd-dados

Análise de dados pública e reproduzível dos avisos de incidente e das
decisões sancionadoras da ANPD (2021–2026). Stack enxuta (regra 2026: 3–4
ferramentas bem escolhidas): **DuckDB + Polars + Jupyter + GitHub Pages**.

## Camadas (medallion)

```
data/raw/                     Bronze — transcrições fiéis das fontes, versionadas
  comunicados_anuais.csv      série anual (2021–2026, 2026 parcial jan–set)
  comunicados_periodo_2026.csv  comparativo jan–set 2025 vs 2026
  decisoes_sancionadoras.csv  as 11 decisões de 1ª instância
  medidas_preventivas.csv     6 medidas preventivas contra plataformas
  requerimentos_titulares.csv requerimentos de titulares e denúncias
  a_verificar.csv             números sem fonte + divergências (NÃO é fato)
  fontes.csv                  registro de fontes com URL e data de acesso
  manifest.json               linhas por arquivo + regras do dataset

data/processed/               Silver/Gold — gerados pelo build (determinístico)
  incidentes.duckdb           tabelas + views (crescimento, sanções por artigo)
  metricas.json               métricas que alimentam relatório e dashboard
  serie_anual.csv / decisoes_sancionadoras.csv   séries ordenadas

src/incidentes_anpd_dados/    código da análise (testado)
  validate.py                 contrato dos dados brutos (falha fechada)
  build.py                    Bronze → Silver → Gold
  metrics.py                  métricas (nunca digitadas, sempre calculadas)
  charts.py                   gráficos SVG puros (sem CDN, sem JS)
  report.py                   relatório HTML (zero <script>)

scripts/                      orquestração (cada um roda sozinho)
  build_dataset.py            valida + constrói DuckDB + métricas
  analyze.py                  mesmas agregações em DuckDB e Polars, comparadas
  render_report.py            report/index.html
  render_dashboard.py         docs/data.js (dados do dashboard)
  make_notebook.py            gera o notebook (fonte única de verdade)

notebooks/                    análise executável (nbconvert --execute)
report/index.html             relatório HTML (zero script, CSP via meta)
docs/                         dashboard publicado no GitHub Pages
  index.html + styles.css + app.js + data.js   (zero dependência externa)
  metodologia.html / fontes.html              (páginas do site)
  .well-known/security.txt    (RFC 9116)
```

## Fluxo de dados

```
fontes públicas (ANPD, Futture.ai)
  → data/raw/*.csv (+ manifest.json)
  → validate.py (contrato; falha fechada)
  → DuckDB (Silver) + Polars (cross-check)
  → metricas.json (Gold)
  → report/index.html + docs/data.js + notebook executado
  → GitHub Pages (docs/)
```

## Decisões

- **Nada inventado:** número sem fonte pública vai para `a_verificar.csv`
  e não entra em gráfico, tabela ou texto. O "971 em 2026" do briefing
  não foi localizado em fonte pública e está registrado como a verificar.
- **Divergência registrada, nunca ajustada:** a soma da série (1.967)
  diverge em 3 do total declarado (1.964); 2022 tem duas variantes
  (275 vs 287). O projeto mostra a divergência como achado.
- **Dois motores:** DuckDB (SQL) e Polars calculam as mesmas agregações;
  `analyze.py` falha se discordarem.
- **Zero dependência externa no site:** gráficos em SVG gerados em
  Python (relatório) ou em JS puro (dashboard); nenhuma biblioteca de
  CDN — sem SRI para gerenciar e sem requisição que possa vazar.
- **Determinístico:** o build gera os mesmos arquivos byte a byte; o CI
  reconstrói tudo e compara o `metricas.json` commitado com o recalculado.
- **Identidade visual própria:** ardósia-escura `#111827` + magenta
  `#BE185D` + azul `#0369A1`. Nunca a paleta da Armadaine.

## Segurança

Ver `THREAT-MODEL.md` e `SECURITY.md`. Resumo: repositório de dados
públicos, sem back-end, sem dado de usuário, sem segredo; CI com
Gitleaks (histórico completo + trava A51), TruffleHog com verificação de
validade, pip-audit, CodeQL (security-extended), dependency review,
zizmor, actions.lock, Socket.dev e ZAP DAST contra o Pages.
