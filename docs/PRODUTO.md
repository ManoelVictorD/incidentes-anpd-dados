# Produto: Incidentes na ANPD: análise de dados (2021 a 2026)



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): consultas e citações da análise reproduzível de incidentes da ANPD com fonte e data, definição registrada sem telemetria coletada hoje.

Oportunidades a partir da dor real:
- não há análise pública e reproduzível dos comunicados de incidente da ANPD
- número sem fonte como o 971 em 2026 circula como fato
- soma da série anual diverge do total declarado e ninguém documenta
- empresa não sabe qual artigo mais gera sanção para priorizar prevenção

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| análise em DuckDB e Polars com dataset versionado, notebook, relatório e dashboard dos mesmos números | adotada | reprodutibilidade é o produto |
| planilha solta com totais copiados de notícias | descartada | sem fonte por linha, vira o problema que critica |
| raspagem contínua do site da ANPD | adiada | fonte oficial publica em balanços e relatórios, não em fluxo estável |
| previsão de incidentes do próximo ano por modelo | descartada | série curta e parcial não sustenta previsão honesta |

Hipótese: registrar divergência em vez de ajustar número aumenta a confiança de quem cita. Teste de suposição: leitor confere a soma que não fecha em 3 e decide citar com a ressalva; limiar hipotético de citar a divergência junto ao total. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado e sem coeficiente inventado. Regra: funcionalidade Obrigatória incompleta reprova o lançamento; Indiferente e Reversa só permanecem com a justificativa registrada na tabela.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| nenhum número sem fonte pública citada com data | Obrigatória | regra central do projeto |
| número não verificado em a_verificar e fora do uso como fato | Obrigatória | 971 não pode virar manchete por esta via |
| dataset versionado com fonte_id por linha | Unidimensional | rastreabilidade cresce com a granularidade da fonte |
| notebook reproduzível que chega aos mesmos números | Unidimensional | reproduzir sem divergir é o valor científico |
| dashboard interativo e relatório em HTML | Atrativa | mesma análise para quem não roda código |
| achado de qualidade de dados documentado sem ajustar a conta | Atrativa | honestidade que vira diferencial |
| DuckDB e Polars como motor | Indiferente | invisível para o leitor; justificado por reprodutibilidade e custo zero |
| série parcial de 2026 rotulada como parcial | Indiferente | detalhe de leitura; mantido para não comparar ano fechado com parcial |
| ajustar a série para fechar com o total declarado | Reversa | fabricaria concordância; proibido pela regra do projeto |
| ranking de empresas mais sancionadas sem contexto da decisão | Reversa | exporia sem o mérito e distorceria a leitura; fora do escopo |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| exportação de citação por indicador com fonte e data de acesso | 8 | 1 | 8,00 |
| atualização programada a cada novo balanço da ANPD com diff da série | 10 | 2 | 5,00 |
| checagem automática de link de fonte quebrado | 5 | 1 | 5,00 |
| página por artigo sancionado com decisões ligadas | 7 | 2 | 3,50 |
| comparativo entre comunicados e decisões sancionadoras no tempo | 6 | 3 | 2,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas e a resposta de cada uma:

- Causa: parcial de 2026 é citado como ano fechado e infla o crescimento. Resposta: mitigação: rótulo de parcial em todo gráfico e tabela; dono: mantenedor.
- Causa: fonte secundária resume decisão com erro e o dataset herda o erro. Resposta: sinal precoce: fonte_id permite auditar linha a linha; mitigação: conferir decisão oficial quando houver divergência; dono: mantenedor.
- Causa: divergência de 3 é lida como erro do projeto e não da fonte. Resposta: mitigação: variantes por ano documentadas como achado; dono: mantenedor.
- Causa: dashboard e notebook divergem após nova carga de dados. Resposta: mitigação: mesmos arquivos de dados alimentam os dois; dono: mantenedor.
- Causa: multa total é lida como valor efetivamente pago. Resposta: mitigação: distinguir multa aplicada de arrecadada onde o dado existir; dono: mantenedor.
