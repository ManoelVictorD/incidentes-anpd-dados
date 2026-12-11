# Modelo de ameaças — incidentes-anpd-dados

Categoria do projeto (baseline, seção 3): **site estático / dashboard sem
dados de usuário**. Vale a seção 1 (A1–A51) + adaptações da seção 3. Não há
back-end, login, banco, upload, pagamento ou dado pessoal — a seção 2 (B1–B32)
não se aplica, exceto onde indicado.

## Ativos

| Ativo | Valor | Onde vive |
|---|---|---|
| Dataset versionado (`data/raw/`) | Alto — é o produto; se for adulterado, a análise mente | GitHub (público) |
| `metricas.json` + relatório + dashboard | Alto — o que o público lê | GitHub + Pages |
| Notebook executado | Médio — prova de reprodutibilidade | GitHub |
| Reputação do autor (autoridade em Cybersecurity) | Alto — dado errado publicado destrói credibilidade | Público |

## Ameaças e controles

| Ameaça | Controle | Baseline |
|---|---|---|
| Segredo commitado por engano | Gitleaks (histórico completo, bloqueante) + TruffleHog com verificação de validade + secret scanning + push protection + pre-commit | A1, A5, A42, A45 |
| Gitleaks que não detecta nada (config que anula a detecção) | `.gitleaks.toml` com `[extend] useDefault = true` + passo de validação no workflow que reprova o CI se a config não estender o padrão | A51 |
| Dependência vulnerável ou maliciosa | `pip-audit` bloqueante + Dependabot alerts/security updates + Socket.dev (comportamento) + checagem de lockfile contra versões comprometidas conhecidas (A36) | A2, A4, A36, A47 |
| Dependência vulnerável entrando por PR | Dependency review (falha em HIGH) | A16 |
| Código com falha (injeção, XSS, path traversal) | CodeQL security-extended com SARIF + Semgrep via CodeQL; validação de entrada em todo caminho de arquivo (nenhum caminho vem de entrada externa) | A3, A9, A19 |
| Action de CI comprometida (tag movida) | Todas as actions fixadas por SHA + `actions.lock` verificado em CI + zizmor | A17, A34 |
| Texto não confiável chegando a shell/agente no CI | Nenhum workflow passa `github.event.*` para `run:`; `persist-credentials: false` em todos os checkouts; sem `pull_request_target` | A34 |
| Site publicado com falha (headers, erro que vaza info) | ZAP DAST semanal contra o Pages (falha em HIGH); CSP via meta; zero dependência externa (sem CDN, sem SRI a gerenciar) | A7, A43 |
| Framing do site (clickjacking) | Frame-buster em `docs/app.js` (o Pages não permite header; `frame-ancestors` nunca vai para a meta — geraria mensagem no console e falsa proteção) | A7, A39 |
| Dado errado publicado (o maior risco deste projeto) | Validação de contrato antes do cálculo; cross-check DuckDB × Polars; testes conferem cada número publicado contra o dado bruto; `a_verificar.csv` separa o não-verificável; divergências registradas, nunca ajustadas | A10, A22, regra 23 |
| Dado bruto adulterado no repo | Dataset versionado em Git (histórico imutável); CI reconstrói `metricas.json` e compara com o commitado; fontes com URL e data de acesso em `fontes.csv` | A22 |
| Conta do operador tomada (push malicioso) | Passkey/WebAuthn na conta GitHub do operador; branch protection no `main` exigindo CI verde (sem exigência de PR); revisão de atividade | A15, A40 |

## Itens N/A com motivo (seção 3)

- **B1–B13 (auth, RLS, criptografia de dados, rate limiting, pagamentos):**
  não há login, banco, dado de usuário, API própria ou pagamento.
- **A20 (timeout/limite de payload):** não há servidor próprio.
- **A24 (container):** não há Docker.
- **A29 (PWA):** não é PWA.
- **A33 (descompactação):** o projeto não extrai arquivos compactados.
- **A37 (gate de RLS):** não há Supabase.
- **A46 (fuzzing):** o projeto não processa entrada não confiável — os
  únicos arquivos lidos são os CSVs versionados do próprio repo, validados
  por contrato antes do uso. Parser de CSV com schema fixo + validação de
  tipos; entrada fora do contrato para o build, nunca é interpretada.
- **A48 (modelos de ML):** não há modelo.
- **B14–B32:** sem banco Supabase — não se aplicam.

## Itens P2 registrados

- **A18 (Scorecard):** workflow `scorecard.yml` ativo, semanal.
- **A25 (SBOM):** job `sbom` no CI gera CycloneDX das dependências e
  publica como artefato. Sem artefato de release — não há build
  reproduzível de binário a verificar.
- **A26 (plano de resposta):** ver `SECURITY.md` (canal, prazos, contenção).
- **A27 (domínio):** não há domínio próprio neste projeto (Pages).
- **A28 (monitoramento):** alertas do GitHub (Dependabot, code scanning,
  secret scanning) + CI semanal agendado (TruffleHog, ZAP, Scorecard).
- **A49 (canary):** URL canary do tipo credencial é proibida (tripa o
  Gitleaks); canary de URL não foi plantada porque o repo é de dados
  públicos — o risco de sondagem silenciosa é baixo e o monitoramento
  é feito pelos alertas do GitHub. Registrado como decisão, não como gap.
- **A50 (security.txt):** `docs/.well-known/security.txt` (RFC 9116)
  publicado junto com o dashboard.

## Mapa OWASP Top 10:2025 (A30)

Auditoria mapeada à lista vigente (web). A lista de API (OWASP API Security
Top 10:2023) não se aplica — não há API neste projeto.

| OWASP 2025 | Aplicabilidade | Controle neste projeto |
|---|---|---|
| A01 Broken Access Control | N/A — sem login, sem dado de usuário; o único acesso é o push, protegido por branch protection + CI verde | A15, A40 |
| A02 Security Misconfiguration | CSP via meta (sem `unsafe-inline`/`unsafe-eval`, sem `frame-ancestors`); zero dependência externa; sem `http://` | A6, A7, A39 |
| A03 Software Supply Chain Failures | Actions por SHA + `actions.lock` + zizmor; `pip-audit`; Dependabot; Socket.dev; SBOM CycloneDX | A2, A4, A17, A25, A34, A36, A47 |
| A04 Cryptographic Failures | Só HTTPS; nenhum segredo no código; nenhum dado sensível armazenado | A1, A6 |
| A05 Injection | Sem entrada de usuário; SQL fixo no DuckDB; todo texto de CSV é escapado antes de renderizar (`html.escape` no relatório; `esc()` no dashboard) | A3, A5, A9, A19 |
| A06 Insecure Design | Modelo de ameaças (este documento); dado não-verificável separado em `a_verificar.csv`; divergências registradas, nunca ajustadas | A10, A22 |
| A07 Authentication Failures | N/A — sem autenticação de usuário; conta do operador com passkey/WebAuthn | A40 |
| A08 Software or Data Integrity Failures | Dataset versionado em Git; CI reconstrói `metricas.json` e compara com o commitado; notebook executado do zero | A8, A22 |
| A09 Security Logging and Alerting Failures | Alertas do GitHub (Dependabot, code scanning, secret scanning) + CI semanal agendado | A4, A28 |
| A10 Mishandling of Exceptional Conditions | Nunca falha aberto: validação de contrato reprova o build (exit ≠ 0); divergência DuckDB × Polars reprova o build; `diff` de `metricas.json` reprova o CI — nunca se publica dado parcial | A10, A22 |

## Teste adversário (A21) — 11/12/2026

Vetores tentados antes do deploy público, com o resultado de cada um:

| Vetor | Resultado |
|---|---|
| XSS via valor de CSV renderizado no relatório HTML | Bloqueado — todo texto passa por `html.escape` (`report.py`); teste `test_report.py` injeta `<script>` no dado e confirma o escape |
| XSS via valor de CSV renderizado no dashboard (`innerHTML`) | Bloqueado — toda string interpolada passa por `esc()` (`docs/app.js`); KPIs usam `textContent`; verificado por leitura do código em 11/12/2026 |
| `<SCRIPT>` em maiúsculas contornando o teste de "sem script" | Bloqueado — o teste usa regex com `re.IGNORECASE` (correção que fechou o alerta CodeQL `py/bad-tag-filter` em 11/12/2026) |
| Framing/clickjacking do dashboard | Bloqueado — frame-buster na primeira linha de `docs/app.js`; `frame-ancestors` nunca na meta CSP |
| DAST contra o site ao vivo (OWASP ZAP baseline) | 0 FAIL-NEW, 10 WARN-NEW, 58 PASS (run 48724510490, 11/12/2026); os 10 avisos são headers que o GitHub Pages não permite configurar (HSTS, anti-clickjacking, X-Content-Type-Options, Permissions-Policy, COEP) — compensados por CSP via meta + frame-buster, registrados em A7 |
| Injeção de SQL no DuckDB | N/A — nenhuma entrada externa chega ao SQL; as queries são fixas e o cross-check DuckDB × Polars reprovaria divergência |
| Path traversal em caminho de arquivo | N/A — nenhum caminho vem de entrada externa; scripts leem só caminhos fixos dentro do repo |
| Texto não confiável no CI (issue/PR → shell/agente) | Bloqueado — nenhum workflow passa `github.event.*` para `run:`; `persist-credentials: false` em todos os checkouts; sem `pull_request_target` |
| Supply-chain (tag movida, action comprometida) | Bloqueado — actions por SHA + `actions.lock` verificado em CI + zizmor verde |
| Dado bruto adulterado no repo | Detectado — CI reconstrói `metricas.json` e compara com o commitado (`diff` reprova); histórico Git imutável |

Nenhum vetor burlado. Nenhuma correção pendente deste teste.

## Exceções

Nenhuma. Nenhum item obrigatório está em NÃO PASSA.
