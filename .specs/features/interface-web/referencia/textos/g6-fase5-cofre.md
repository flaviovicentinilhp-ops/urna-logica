# Textos de tela do grupo g6-fase5-cofre (Fase 5, A Auditoria Final, e Cofre de Verificação)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento, do sistema comum ou do domínio e estão aqui só para rastrear. Telas:
`fase5-travada` (T), `fase5-inicial` (I), `fase5-lote-recusado` (R), `fase5-consistente` (C),
`cofre-fechado` (F) e `cofre-aberto` (A). Os motivos de recusa e os textos de selo e de Cofre são
literais do domínio (AD-008; plano `nucleo`, critérios 372, 401, 414 e 415): a tela nunca os
escreve por conta própria; eles vêm de `motivo`, `aviso`, `saidas[].motivo`, `cofre_motivo` e
`estado.relatorio` na resposta da API.

## Texto final do Cofre aberto

O domínio (T10 e T11) usa este texto, igual ao do plano `nucleo`, critério 414:

`Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente.`

A tela divide o texto nos dois-pontos: a manchete é o que vem antes ("Cofre de Verificação
aberto", 803 px a 68 px, uma linha) e o lede é o resto ("os cinco selos estão reunidos e a trilha é
consistente.", 34 px), mostrado com a inicial em maiúscula pelo CSS (`.trava-lede::first-letter`),
sem mudar o texto.

## Motivos dos itens ✓ do relatório (proposta; pede um AD)

O plano `nucleo` (critério 401, subitem) diz "item ✓ tem motivo vazio"; o design §10.5 ("cada item
com ✓/✗ e motivo") e a identidade §9.7 ("item a item, com ✓ ou ✗ e o motivo") pedem o motivo em
todo item. A tela `fase5-consistente` mostra os motivos abaixo, que o domínio monta com os próprios
dados da sessão (nada é escrito pela tela). Se o orquestrador ficar com o motivo vazio, a linha do
motivo some e o resto da tela não muda de lugar.

| Item (domínio, critério 401) | Motivo do item ✓ (proposta) | Como o domínio monta |
|---|---|---|
| lote aceito | Verídia-Centro, sem id repetido | `<lote>, sem id repetido` |
| lote na ordem de auditoria e conservado | 12 registros por zona, seção e horário | `<n> registros por zona, seção e horário` |
| evidências derivadas = 6 | E1 a E6, os registros DIVERGENTE | fixo |
| cadeia derivada pela regra | E2, E4, E1, E6: seções do mapa, por horário | `<cadeia com ", ">: seções do mapa, por horário` |
| confirmação de custódia | emitida nesta sessão para Verídia-Centro | `emitida nesta sessão para <lote>` |
| lista de custódia = cadeia | E2 ⇄ E4 ⇄ E1 ⇄ E6 | `<lista com " ⇄ ">` |
| rota | refeita pelas regras: 11 movimentos | `refeita pelas regras: <n> movimentos` |

## Textos por tela

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| T, I, R, C | Fase 5 · A Auditoria Final | sobretítulo da faixa | EP §9, título (ep.txt, linha 504), com o "·" das decisões do orquestrador §3 |
| F, A | Cofre de Verificação | sobretítulo da faixa | EP, glossário (ep.txt, linha 142) |
| T | 3 de 5 selos | contagem dos selos na faixa | sistema (g0); `selos [1, 2, 3]` |
| I, R, F | 4 de 5 selos | contagem dos selos na faixa; em F, também no mostrador do cadeado | sistema (g0); `selos [1, 2, 3, 4]` |
| C, A | 5 de 5 selos | contagem dos selos na faixa, com o cadeado aberto; em A, também no mostrador | sistema (g0); `selos [1, 2, 3, 4, 5]` |
| todas | Esc menu · ? ajuda · P projetor | comandos da faixa | sistema (g0) |
| T | falta: selo 4 | manchete: o `motivo` de `POST /api/fase/5/iniciar` | domínio (plano `nucleo`, critérios 415 e 418; plano `interface-web`, critérios 197, 213 e 227; T-F5-14) |
| I | Os quatro selos das fases anteriores foram recuperados. | manchete: 1ª frase do `aviso` de iniciar | plano `interface-web`, critério 198 (adaptação de "Todos os selos foram recuperados.", EP §9, ep.txt linha 506) |
| I | Agora é preciso reconstruir a trilha completa, conferir as evidências e demonstrar que o resultado do jogo decorre das regras e não de uma resposta pré-programada. | lede: o resto do `aviso` | EP §9, abertura (ep.txt, linhas 507 e 508), sem alteração |
| I, R, C | Lote · Ordenação · Custódia · Rota · Relatório | nomes das etapas do pipeline | identidade §9.7 |
| I, R | etapa atual | situação da etapa de `estado.etapa` | novo |
| C | fase concluída | situação da etapa ativa em ENCERRADA | literal do domínio "fase concluída" (AD-014), usado como situação |
| I, R | Escolha o lote a auditar. | instrução da etapa de lote | novo |
| I, R | Verídia-Centro · Verídia-Norte | botões, na ordem de `estado.lotes`, teclas 1 e 2 | domínio (design §10.2; plano `nucleo`, critério 371) |
| I, R | livre | situação da saída com `ok` | o mesmo das Fases 2 e 3 (g2 e g3) |
| I, R | id VR-0107 repetido | situação da saída SELECIONAR "Verídia-Norte"; em R, também o callout | domínio (design §10.2; plano `nucleo`, critério 372; T-F5-01) |
| I, R | aguardando o lote | ordenação pendente | novo |
| I, R | ordena o lote por zona, seção e horário | descrição da ordenação pendente | novo, com a regra de auditoria (EP §5.3; design §5.3) |
| I, R | aguardando a ordenação | custódia pendente | novo |
| I, R | leva as evidências pela fila, pela pilha e pela lista dupla | descrição da custódia pendente | novo, com o design §6.1 e §10.1 |
| I, R | aguardando a custódia | rota pendente | novo |
| I, R | mapa S3: 12 locais, 19 conexões e energia 14 | descrição da rota pendente, sobre a prévia do mapa | novo; números do design §10.4 |
| I, R | aguardando a rota | relatório pendente | novo |
| I, R | confere lote, ordenação, custódia e rota, item a item | descrição do relatório pendente | novo, com o design §10.5 |
| I, R, C | Desfazer U · Reiniciar R | controles do rodapé | sistema |
| I, R, C | Estado | sobretítulo do estado | sistema e Fase 1 (g1) |
| I, R | etapa lote · nenhum lote escolhido | estado da fase | novo formato do que `estado` mostra (plano `nucleo`, critério 413) |
| R | Um id repetido barra o lote. | manchete da recusa do lote | novo (design §10.2: o lote com id repetido é recusado inteiro) |
| R | BLOQUEADO | resultado | sistema (identidade §9.4) |
| R | Por que foi recusado | sobretítulo do callout | identidade §5 |
| R | A etapa continua no lote, sem lote escolhido. | corpo de apoio | novo, com o plano `nucleo`, critério 372 ("continuar na etapa de lote, sem lote escolhido") |
| C | Selo 5 recuperado: Auditoria | manchete | plano `interface-web`, critério 39 ("Selo <i> recuperado: <nome>"); nome do selo 5 no design §9 |
| C | OBJETIVO | resultado | sistema (identidade §9.4) |
| C | Cofre de Verificação aberto | anúncio do evento `cofre {aberto: true}` | o início do texto do Cofre (plano `nucleo`, critério 414) |
| C | A ficha chegou a F com a cadeia completa, e o relatório de encerramento conferiu a trilha item a item. | corpo de apoio | novo, com o design §10.4 e §10.5 |
| C | Verídia-Centro · 12 registros | etapa de lote feita | design §10.2 |
| C | Merge Sort · zona, seção, horário | etapa de ordenação feita | a ação ORDENAR da rota; o rótulo do critério da Fase 1 (g1) |
| C | VR-0109 … VR-0108, com zona/seção e os rótulos E1 a E6 | vetor ordenado | design §10.2 e §10.3; ordem refeita no rascunho do grupo e conferida no oráculo |
| C | E1…E6: DIVERGENTE | legenda do vetor | novo, com o design §10.3 |
| C | Lista · Arquivo · fila e pilha vazias | etapa de custódia feita | Fase 2 (g2); "fila e pilha vazias" junta os literais "fila vazia" e "pilha vazia" do domínio |
| C | A-C-E-C-J-I-J-K-L-G-D-F | trilha escrita | design §10.4; plano `interface-web`, critério 230 |
| C | 11 movimentos · energia 3 de 14 | rota | design §10.4 (11 movimentos, E0 = 14); energia 3 = 14 − 11 |
| C | pistas AUT e SEQ | rota | design §7.2 e §10.4 (pistas em D e em E) |
| C | cadeia E2 E4 E1 E6 · local J I K L | cadeia e locais | design §10.3; plano `interface-web`, critério 230 |
| C | chave (5,3,123,4,3) | chave de estado, o único texto mono | rascunho do grupo pela codificação do design §7.4, conferida no oráculo |
| C | os 7 nomes de item e os motivos | relatório | nomes: domínio (plano `nucleo`, critério 401); motivos: proposta acima |
| C | consistente | veredito | domínio (plano `nucleo`, critério 401) |
| C | os 7 itens conferem | nota do veredito | novo |
| C | etapa encerrada · lote Verídia-Centro · relatório consistente | estado da fase | novo formato (plano `nucleo`, critério 413) |
| F | falta: selo 5 | manchete: o `cofre_motivo` | domínio (plano `nucleo`, critérios 414 e 415; plano `interface-web`, critérios 205, 218 e 231) |
| F | Um selo por fase. O Cofre de Verificação só abre com os cinco. | lede | o mesmo texto da abertura (g0) |
| A | Cofre de Verificação aberto | manchete: o texto do Cofre até os dois-pontos | domínio (plano `nucleo`, critério 414) |
| A | os cinco selos estão reunidos e a trilha é consistente. | lede: o resto do texto do Cofre, com a inicial em maiúscula pelo CSS | domínio (plano `nucleo`, critério 414); capturas-28, linha 26 |
| T | BLOQUEADO: falta: selo 4 | região aria-live | novo, no formato da identidade §10 |
| I | Fase 5. Os quatro selos das fases anteriores foram recuperados. Etapa atual: lote. | região aria-live | novo |
| R | BLOQUEADO: id VR-0107 repetido | região aria-live | identidade §10 |
| C | OBJETIVO. Selo 5 recuperado: Auditoria. Cofre de Verificação aberto. | região aria-live | novo |
| F | Cofre de Verificação fechado: falta: selo 5 | região aria-live | novo |
| A | Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente. | região aria-live | domínio (plano `nucleo`, critério 414) |
