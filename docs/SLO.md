# SLO e recuperação — Incidentes na ANPD — análise de dados (2021–2026)

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Encerramento gracioso (ESP-10, A187 em 28/12/2026)

Decisão fundamentada de ausência: este repo é pipeline de dados de execução curta e site estático, sem back-end nem processo residente. Números
próprios conferidos nesta passada: 0 processos servidor de longa duração,
0 conexões aceitas para drenar, 6 arquivos em src/ e
14 workflows. Sem processo residente não há SIGTERM para
tratar nem conexão em andamento para concluir, por isso handler seria
código morto. Gatilho de revisão: ao nascer servidor, daemon, worker ou
transporte residente, o encerramento gracioso com parada de aceite,
drenagem e prazo declarado entra no mesmo commit que cria o processo,
com teste executável do sinal.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Só se chama uma pessoa com urgência, ação possível e impacto visível
presentes ao mesmo tempo. Para este painel, isso significa: total de
comunicados, multa ou decisão da ANPD publicado errado a ponto de
alguém citar o número em peça, notícia ou defesa; fonte oficial que
muda e o painel continua exibindo a versão velha como se fosse a
vigente; ou quebra que expõe dado que não deveria estar público. Os
três casos pedem correção imediata de quem mantém a base. Já atraso
de atualização sem erro no ar, captura visual oscilando e aviso de
dependência sem exploração conhecida entram na fila normal de
revisão, porque chamado sem decisão possível só desgasta quem atende.
