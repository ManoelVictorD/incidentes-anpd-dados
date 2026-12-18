# Contrato da API/MCP — Incidentes na ANPD — análise de dados (2021–2026)

Rotas/ferramentas detectadas no código: `/tmp`.

Regras do contrato (ESP-05): validação na borda, erro genérico sem
vazar interno, autenticação/autorização fail-closed onde há escrita,
rate limit e timeout em chamada externa, idempotência em escrita
repetível, request-id e log JSON sem PII, `/health` para liveness.
Mudança incompatível sobe a versão maior (SemVer) e entra no CHANGELOG.
Carga: `tests/carga.k6.js` (p95 < 500ms) quando há serviço HTTP.
