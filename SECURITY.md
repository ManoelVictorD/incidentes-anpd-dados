# Política de segurança — incidentes-anpd-dados

## Sobre este repositório

Análise pública e reproduzível de dados públicos da ANPD. Não há back-end,
não há conta de usuário, não há dado pessoal, não há segredo e não há
pagamento. O site publicado (GitHub Pages) é 100% estático, sem analytics,
sem cookies e sem nenhuma requisição externa.

## Como reportar uma vulnerabilidade

**Não abra issue pública com detalhes da falha.** Use o reporte privado
de vulnerabilidades do GitHub:

https://github.com/ManoelVictorD/incidentes-anpd-dados/security/advisories/new

Ou escreva para o mantenedor pelo canal do repositório
(https://github.com/ManoelVictorD/incidentes-anpd-dados).

Prazo de resposta: até 7 dias para o primeiro retorno; correção de falha
crítica em até 24h após a confirmação. O reporte é tratado em privado até
a correção estar publicada.

## O que o projeto faz com dados

- **Dados analisados:** só dados públicos (ANPD e análises que a citam),
  transcritos em `data/raw/` com fonte citada e data de acesso.
- **Dados coletados do visitante:** nenhum. O dashboard não usa analytics,
  não define cookies e não faz requisição externa.
- **Dados pessoais:** nenhum — as decisões sancionadoras citam agentes
  (órgãos e empresas) já publicados pela própria ANPD; não há dado de
  pessoa física além de nomes de agentes públicos já divulgados.

## Controles de segurança

- Gitleaks com histórico completo + trava A51 (a config nunca anula a
  detecção) e TruffleHog com verificação de validade, em CI.
- Auditoria de dependências (`pip-audit`) bloqueante e CodeQL
  (security-extended) com envio de SARIF.
- Dependency review em PRs, actions fixadas por SHA + `actions.lock`,
  auditoria de workflows com zizmor e Socket.dev.
- ZAP DAST semanal contra o site publicado.
- Dependabot alerts + security updates, secret scanning + push protection
  e reporte privado de vulnerabilidades habilitados no repositório.
- CSP via `<meta>` no site (sem `frame-ancestors`, que só vale por
  header) + frame-buster em JavaScript.
- Console do navegador totalmente silencioso (zero mensagens) — verificado
  por leitura real do console.

## Escopo

Vulnerabilidades em escopo: o código deste repositório (`src/`, `scripts/`,
`docs/`, workflows de CI) e o site publicado. Fora de escopo: o conteúdo
dos dados da ANPD (a correção é atualizar a fonte citada, não o dado) e
serviços de terceiros (GitHub, ANPD).
