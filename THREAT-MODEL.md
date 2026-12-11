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

## Exceções

Nenhuma. Nenhum item obrigatório está em NÃO PASSA.
