# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/incidentes-anpd-dados/`).

## Onda 1 — erro grosseiro corrigido em 2026-12-16

Erro: 6º KPI (R$ 153.784.071,33) fora da grade (5+1), percentuais com ponto decimal, data ISO crua e overflow mobile (+17px)
Correção: grade fixa 3x2 (2 colunas tablet/mobile), número longo com quebra segura, percentuais e data em pt-BR, tabela com rolagem própria no mobile
Regressão: tests/test_dashboard.py::test_grade_kpi_seis_itens_alinhados e test_percentuais_e_data_em_pt_br

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `9428af5` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 04) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (dashboard navy de incidentes com barras azuis/rosa) na folha de contato 04; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 15 elementos interativos, foco de teclado em BUTTON:Incidentes, overflow 0px, erros de console 0; tablet: HTTP 200, 15 elementos interativos, foco de teclado em BUTTON:Incidentes, overflow 0px, erros de console 0; mobile: HTTP 200, 15 elementos interativos, foco de teclado em BUTTON:Incidentes, overflow 0px, erros de console 0. Captura pós-correção: screenshot depois desktop/tablet/mobile arquivado e olhado (lote 1). |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Onda G4 2026-12-19 — classes novas (wf-codeql-linguagens, gh-workflows-ativos)

- Causa/correcao: workflow CI estava disabled_manually e foi reativado via API (PUT actions/workflows/<id>/enable) antes deste push; matriz CodeQL javascript-typescript+python no job codeql do ci.yml (category por linguagem, build-mode none, security-extended, sem autobuild).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

- Correcao alerta novo 2026-12-19: js/log-injection em scripts/console-check.mjs sanitizado (quebras de linha removidas antes do log).

## Onda H3 2026-12-19 — fechamento de auditoria

- Causa/correcao: alerta CodeQL #3 js/log-injection aberto no HEAD `bc32ab5` (analise no proprio HEAD): a sanitizacao anterior trocava CR/LF por espaco com classe de caracteres, forma nao reconhecida como sanitizadora. Agora CR/LF sao apagados com replace /\n|\r/g por vazio como ultima operacao antes do log (e U+2028/U+2029 removidos), sem supressao.
- Verificacao: diff conferido arquivo a arquivo, sintaxe/teste local do arquivo alterado e CI no HEAD resultante acompanhado ate concluir; estado real do alerta conferido apos a analise CodeQL no novo HEAD (alerta de Scorecard, quando houver, e classe separada).
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.
- Regressao nomeada atualizada para a forma canonica da correcao (teste afirmava o literal antigo); alerta confirmado fixed apos a analise no HEAD da correcao e CI acompanhado no HEAD final.

## Auditoria especializada 2026-12-21 — link do relatório 404 nas Pages

Detector F95 de asset/link ao vivo achou `../report/index.html` respondendo
404 nas Pages: o artefato publicado é `docs/` e o relatório vivia só em
`report/` na raiz. Correção: relatório publicado também em `docs/report/`
(conteúdo idêntico, conferido por regressão) e link relativo
`report/index.html`. Regressão:
`tests/test_regressao_link_relatorio_pages_2026_12_21.py`.

- AUD-01 design/personalidade: PASSA, folha de contato 2026-12-21 olhada, semelhança máxima 0,794 com chuvas-mg-dados, abaixo de 0,80, composição distinta no olho.
- AUD-02 layout visual: PASSA, captura ao vivo 10 larguras sem overflow nem sobreposição; link quebrado corrigido e re-verificado.
- AUD-03 UX/navegação: PASSA, foco de teclado e navegação conferidos na captura 2026-12-21.
- AUD-04 acessibilidade/performance: PASSA, axe sem critical/serious nos 3 tamanhos, CLS dentro do orçamento na captura.
- AUD-05 front-end/console: PASSA, console sem erro real na captura ao vivo.
- AUD-06 back-end/segurança: PASSA, base mecânica 04:40 de 2026-12-21 sem falha neste repo.
- AUD-07 full-stack/contratos: PASSA, base mecânica 04:40 de 2026-12-21 sem falha neste repo.
- AUD-08 arsenal/referências: PASSA, elo referência-decisão-evidência em docs/DESIGN.md mantido.
- AUD-09 cético independente: PASSA, re-verificação do link ao vivo após a correção na passada de 2026-12-21.
