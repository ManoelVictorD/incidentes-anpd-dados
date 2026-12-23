# Runbook de operação: Incidentes ANPD Dados

Superfície: análise reproduzivel publicada como site estatico no GitHub Pages, com dataset versionado em `data/raw/`, build DuckDB e Polars (`scripts/build_dataset.py`, `scripts/analyze.py`) e notebook. Sem back-end, sem conta, sem dado pessoal e sem requisicao externa na pagina.

Este runbook é o procedimento de incidente deste projeto (ESP-20,
observabilidade e incidente), derivado do README, dos workflows, de
`docs/SLO.md`, de `docs/ROLLBACK.md` e da resposta a incidente do
próprio repositório. O objetivo de disponibilidade e o orçamento de
erro estão em `docs/SLO.md`. Canário A49: nunca acessar.

## Sintomas e primeiros sinais

- Demo fora do ar, relatório que não abre ou número divergente da fonte pública da ANPD.
- Serie nova da ANPD publicada sem entrar no dataset, ou fonte com data vencida.
- Erro no console ou gráfico sem rótulo acessivel.

## Onde olhar: logs, métricas e health

- Actions: `uptime.yml` de hora em hora, `pages.yml`, `ci.yml`, `fuzz.yml` e `mutação.yml`.
- Local: `python scripts/build_dataset.py` e `python scripts/analyze.py`, que repetem as agregacoes em DuckDB e Polars.
- Dado: `data/raw/` guarda a transcrição fiel da fonte; o gerado fica em `data/processed/`.
- Alerta nunca fecha por silêncio: só fecha com a recuperação
  verificada ao vivo, do mesmo jeito que quem usa veria.

## Diagnóstico passo a passo

1. Confira o número publicado contra a transcrição em `data/raw/` e a fonte citada com data.
2. Rode build e analyze local: divergência entre DuckDB e Polars isola erro de agregação.
3. Se a pagina não abre, compare o ultimo `pages.yml` verde com o HEAD publicado.
4. Registre HEAD, número, fonte e sintoma exato.

## Mitigação

- Número errado já publicado: corrija a transcrição ou a agregação, regenere, republica e registre no `CHANGELOG.md` o período afetado.
- Publicação quebrada: rollback para a última versão boa.
- Nunca ajuste total sem fonte pública citada com data.
- Contenha antes de corrigir a causa: serviço de pé com a última
  versão boa vale mais que diagnóstico rápido com o serviço fora.

## Rollback

O procedimento completo está em `docs/ROLLBACK.md`. Resumo de
incidente: identifique a última release ou tag boa, restaure o
artefato dela sem tocar dado de usuário, verifique a superfície ao
vivo e a suíte verde, e só entao investigue a versão quebrada fora
do ar. Rollback não é correção: a causa volta como item rastreado
com teste de regressão antes de republicar.

## Alerta por taxa de queima do orçamento de erro

O orçamento de erro mensal é o de `docs/SLO.md`. Taxa de queima de
14,4x em janela de 1 h com confirmação de 5 min é página imediata:
o orçamento do mês acaba em cerca de 2 dias nesse ritmo. Taxa de
6x em janela de 6 h com confirmação de 30 min é alerta no mesmo
dia: o orçamento acaba em cerca de 5 dias. Queima lenta abaixo
disso entra como item rastreado com dono e prazo, nunca como ruído
ignorado.

## Escalação

Mantenedor Manoel Victor Duarte. Dúvida de uso por issue com template; vulnerabilidade pelo `SECURITY.md`, relato privado.

## Pós-incidente

Registre linha do tempo, causa raiz, impacto e a correção com teste
de regressão que reprova sem ela. Atualize `CHANGELOG.md` quando o
comportamento publicado mudou e este runbook quando o procedimento
aprendido for diferente do escrito. Feche só com a recuperação
verificada ao vivo e a suíte verde no HEAD final.
