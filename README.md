# Incidentes na ANPD — análise de dados (2021–2026)

**A ANPD recebeu 423 comunicados de incidente de segurança só de janeiro a setembro de 2026 — contra 321 no mesmo período de 2025 (+31,8%) — e já superou o total de 2025 em nove meses. Não há análise pública e reproduzível desses números. Esta é ela.**

Análise em **DuckDB + Polars** dos avisos de incidente da ANPD (por ano) e das **11 decisões sancionadoras** publicadas (jul/2023–out/2026), com dataset versionado, notebook Jupyter reproduzível, relatório em HTML e dashboard interativo — tudo em pt-BR, tudo com fonte pública citada com data.

- 🌐 **Dashboard:** https://manoelvictord.github.io/incidentes-anpd-dados/
- 📄 **Relatório:** [report/index.html](report/index.html)
- 📓 **Notebook:** [notebooks/analise-incidentes-anpd.ipynb](notebooks/analise-incidentes-anpd.ipynb)
- 🗃️ **Dataset:** [data/raw/](data/raw/) (CSVs versionados + manifesto)

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## Em resumo

| Indicador | Valor |
|---|---|
| Comunicados em anos fechados (2021–2025) | 1.544 |
| Crescimento 2021 → 2025 (186 → 395) | +112,37% (CAGR 20,73% a.a.) |
| Comunicados em 2026 (jan–set, parcial) | 423 (+31,8% vs jan–set 2025) |
| Processos sancionadores decididos | 11 (9 órgãos públicos, 2 empresas) |
| Multas aplicadas | 2 — R$ 153.784.071,33 no total |
| Artigo mais sancionado | art. 48 (comunicar o incidente) — 6 de 10 decisões com sanção |

## A regra deste projeto

**Nenhum número sem fonte pública citada com data.** Cada linha dos CSVs
tem um `fonte_id` registrado em `data/raw/fontes.csv`. Número sem fonte vai
para `data/raw/a_verificar.csv` e **não é usado como fato** — em nenhum
gráfico, tabela ou texto.

Isso importa porque os números circulam desencontrados. Dois exemplos que
este projeto documenta em vez de esconder:

- **O "971 em 2026" não foi verificado.** O número "971 avisos de incidente
  em 2026" não foi localizado em nenhuma fonte pública até 11/12/2026. O
  parcial verificado é **423 (janeiro a setembro de 2026)**. Não usamos 971
  como fato em lugar nenhum.
- **A soma não fecha em 3.** A soma da série anual (1.967) é três
  comunicados maior que o total declarado no Balanço 6 anos da ANPD
  (1.964). O projeto **não** ajusta os números para fechar a conta: a
  divergência é registrada como achado de qualidade de dados, com as
  variantes por ano (2022: 275 ou 287; 2024: 336 ou 333; 2025: 395 ou 362).

## Fontes

| Fonte | Publicação | O que veio dela |
|---|---|---|
| ANPD, Balanço 6 anos | 05/11/2026 | 1.964 comunicações desde 2021; 423 jan–set 2026; 395 em 2025 |
| ANPD, 3º Relatório de Ciclo de Monitoramento | 12/2025 | Série anual 2021–2024 e 1º sem. 2025 |
| Futture.ai, "LGPD, 5 anos de sanções" | 18/11/2026 | As 11 decisões, as 2 multas, as 6 medidas preventivas |

Registro completo com URLs e datas de acesso: [data/raw/fontes.csv](data/raw/fontes.csv) e [docs/fontes.html](docs/fontes.html).

## Como reproduzir

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python scripts/build_dataset.py     # valida + DuckDB + métricas
python scripts/analyze.py           # mesmas agregações em DuckDB e Polars, comparadas
python scripts/render_report.py     # report/index.html
python scripts/render_dashboard.py  # docs/data.js
python scripts/make_notebook.py     # gera o notebook
jupyter nbconvert --to notebook --execute notebooks/analise-incidentes-anpd.ipynb

pytest                              # testes (validação, métricas, build, notebook, relatório, dashboard)
```

Requisitos: Python 3.12. O build é determinístico — rodar duas vezes gera
os mesmos arquivos; o CI reconstrói tudo e compara o `metricas.json`
commitado com o recalculado.

## Estrutura

```
data/raw/            Bronze — transcrições fiéis das fontes, versionadas
data/processed/      Silver/Gold — DuckDB + métricas (gerados pelo build)
src/                 validate, build, metrics, charts (SVG puro), report
scripts/             build_dataset, analyze, render_report, render_dashboard, make_notebook
notebooks/           análise executável (execução limpa do zero)
report/              relatório HTML (zero <script>)
docs/                dashboard no GitHub Pages (zero dependência externa)
```

Metodologia completa: [docs/metodologia.html](docs/metodologia.html) ·
Arquitetura: [docs/architecture.md](docs/architecture.md).

## O que este projeto NÃO faz

- Não inventa dado: série mensal de 2026, comunicados por setor e por tipo
  com valores anuais não foram publicados — estão em `a_verificar.csv`.
- Não é parecer jurídico: conteúdo educativo sobre dados públicos.
- Não coleta dado de usuário: o site é 100% estático, sem analytics, sem
  cookies, sem requisição externa.

## Segurança

Repositório de dados públicos, sem back-end e sem segredo. CI com Gitleaks
(histórico completo + trava A51), TruffleHog com verificação de validade,
pip-audit, CodeQL (security-extended), dependency review, zizmor,
actions.lock, Socket.dev e ZAP DAST contra o Pages. Ver [SECURITY.md](SECURITY.md)
e [THREAT-MODEL.md](THREAT-MODEL.md).
- **Canary token (A49):** tripwire de detecção — https://canarytokens.com/images/tags/about/xmjx45tzvdmcp6fj0ufia127x/payments.js — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento do mantenedor.

## Licença

MIT — ver [LICENSE](LICENSE).


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
