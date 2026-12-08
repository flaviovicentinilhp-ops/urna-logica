# Textos de tela do grupo g3 (Fase 3, S0 e S1)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento, do sistema ou do domínio e estão aqui só para rastrear. Telas: `fase3-s1-inicial`
(captura 9), `fase3-s1-bd` (captura 10) e `fase3-s0-recusa` (captura 11). Os números saem de
`tasks.md`, do `design.md` §7.2 a §7.4 e do plano (critérios 51, 53, 54 e 63); o que não está escrito
neles foi recalculado num rascunho do grupo e conferido com o oráculo (ver o comentário de cada HTML).

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Fase 3 · O Mapa das Seções | sobretítulo da faixa (o CSS põe em versal) | EP §7, título (ep.txt, linha 356); critério 84 |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | mapa: | rótulo das abas de mapa | novo, no padrão de "visitados:" do sistema |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | S0 · S1 · S2 | abas de mapa | `design.md` §7.2 (ids dos cenários); critérios 82 e 171 |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | 0 de 5 selos | contagem dos selos | sistema (`textos/g0-sistema.md`) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Esc menu · ? ajuda · P projetor | comandos da faixa | sistema; identidade §10 |
| fase3-s1-inicial | Reconstrua a rota sem se perder no mapa. | manchete | EP §7, mensagem de abertura (ep.txt, linha 361) |
| fase3-s1-inicial | Há caminhos alternativos, conexões interrompidas e passagens que dependem de pistas já coletadas. | lede | EP §7, mensagem de abertura (ep.txt, linhas 359 e 360) |
| fase3-s1-inicial | Regra | sobretítulo do callout | identidade §5 ("REGRA") |
| fase3-s1-inicial | A rota final precisa passar por um ponto de autenticação, a pista AUT, antes do Centro de Validação. | texto do callout | EP §7.5 (ep.txt, linha 448); "a pista AUT" é novo, para ligar a frase ao rótulo do mapa (`design.md` §7.2: D é o ponto de autenticação) |
| fase3-s1-bd | A pista AUT abriu as portas de F. | manchete | novo, narra os eventos `pista` e `porta` da resposta (critério 63) |
| fase3-s1-bd | ACEITO | resultado da jogada | domínio (`design.md` §7.3); critério 85 |
| fase3-s1-bd | A ficha foi de B para D, coletou a pista AUT e liberou as portas AUT@DF e AUT@EF. | narração da jogada | novo, montada dos eventos `andar`, `pista` e `porta` (critério 63) |
| fase3-s0-recusa | F só abre com a pista AUT. | manchete | novo, com o requisito de entrada de F (`design.md` §7.2 e §7.3, R3) |
| fase3-s0-recusa | BLOQUEADO | resultado da jogada, sozinho na linha | domínio (`design.md` §7.3); critério 86 |
| fase3-s0-recusa | Por que foi recusado | sobretítulo do callout | identidade §5 ("POR QUE FOI RECUSADO") |
| fase3-s0-recusa | porta AUT@BF fechada (requer AUT) | motivo da recusa, texto do callout "Por que foi recusado" | domínio, literal de `validar` (AD-008; critérios 53 e 80) |
| fase3-s0-recusa | A ficha continua em B, com 3 de energia: jogada recusada não gasta energia nem entra no histórico. | narração da recusa | novo, com o critério 53 (estado igual antes e depois) |
| fase3-s1-bd, fase3-s0-recusa | Últimas ações | sobretítulo do histórico | identidade §4 ("últimas ações") |
| fase3-s1-bd | B → D · A → B | ações do histórico, do topo para a base | `estado.historico` (L26; critério 85) |
| fase3-s0-recusa | A → B | ação do histórico (a recusa não entra) | `estado.historico` (L26; critério 53) |
| fase3-s1-bd, fase3-s0-recusa | ← topo | ponteiro da pilha de desfazer | enxerto da B (ponteiros de estrutura do sistema) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Saídas de A · Saídas de D · Saídas de B | sobretítulo das saídas | novo, com `design.md` §11.2 e identidade §9.4 |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Central de Auditoria · Arquivo Norte · Arquivo Sul · Unidade Leste · Unidade Oeste · Centro de Validação | nomes dos locais (saídas e mapa) | EP §7.1 (REQ-F3-02; `nome` dos vértices, plano P8); S0 usa os mesmos nomes para os mesmos ids |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | livre | situação de uma saída com `ok: true` | novo |
| fase3-s0-recusa | porta AUT@BF fechada (requer AUT) | situação da saída F, com o cadeado | domínio (L16; critérios 54 e 74) |
| fase3-s1-inicial, fase3-s1-bd | S1 · protótipo do PDF | legenda do mapa | `design.md` §7.2 (nome do cenário S1) |
| fase3-s0-recusa | S0 · mapa mínimo de teste | legenda do mapa | `design.md` §7.2 (nome do cenário S0) |
| fase3-s1-inicial, fase3-s1-bd | 6 locais e 7 conexões | nota da legenda | novo, com os números do `design.md` §7.2 (REQ-F3-02) |
| fase3-s0-recusa | 4 locais e 3 conexões | nota da legenda | novo, com os números do `design.md` §7.2 e de T-S0-01 |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | início · destino | papéis de A e F no mapa (ícones casa e alvo) | sistema (`textos/g0-sistema.md`); critério 72 |
| fase3-s1-inicial, fase3-s1-bd | pista AUT · pista SEQ | papéis de D e E no mapa | sistema (`textos/g0-sistema.md`) |
| fase3-s0-recusa | pista AUT | papel de D no mapa | sistema (`textos/g0-sistema.md`) |
| fase3-s1-inicial, fase3-s1-bd | AUT@DF · AUT@EF | ids das portas no mapa | domínio (cenário S1) |
| fase3-s0-recusa | AUT@BF | id da porta no mapa, em `--recusa` com o ícone recusa (porta da jogada recusada) | domínio (cenário S0; T-S0-01) |
| fase3-s0-recusa | marca de recusa na porta AUT@BF (contorno --recusa e ícone recusa) | mapa | identidade §6 (carmim = recusa) |
| fase3-s1-bd | AUT | pista que a ficha carrega, com a chave em `--dado-1` | domínio (id da pista; critério 76) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Energia | sobretítulo | novo, com a identidade §9.4 (energia em segmentos) |
| fase3-s1-inicial · fase3-s1-bd · fase3-s0-recusa | 6 de 6 · 4 de 6 · 3 de 4 | energia (44 px) e energia inicial | `estado.energia` e `energia_inicial` (T-S1-01, critério 63, critério 53; `design.md` §7.2) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | cada movimento gasta 1 | nota da energia | novo, com `design.md` §7.3 (R6: `w = 1` em toda aresta) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Trilha | sobretítulo | novo, com a identidade §9.4 |
| fase3-s1-inicial · fase3-s1-bd · fase3-s0-recusa | A · A → B → D · A → B | trilha escrita | `cenario.inicio` seguido de `estado.trilha` (critérios 83 e 85) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Estado | sobretítulo do estado decodificado | sistema (`.decodificado`) |
| fase3-s1-inicial | (A,∅,e6) · chave (0,0,0,0,6) | estado e chave | T-S1-01; critérios 51 e 84 |
| fase3-s1-bd | (D,{AUT},e4) · chave (3,1,3,0,4) | estado e chave | T-S1-02; critérios 63 e 85 |
| fase3-s0-recusa | (B,∅,e3) · chave (1,0,0,0,3) | estado e chave | estado de T-WEB-05 e do critério 53; chave calculada pelo `design.md` §7.4 no rascunho do grupo e conferida no oráculo |
| fase3-s1-inicial | posição A · pistas ∅ · nenhuma porta liberada · cadeia 0 · energia 6 | linha decodificada | novo, no formato do enxerto da B (AD-011) |
| fase3-s1-bd | posição D · pistas {AUT} · portas AUT@DF e AUT@EF liberadas · cadeia 0 · energia 4 | linha decodificada | enxerto da B (AD-011), sem mudança |
| fase3-s0-recusa | posição B · pistas ∅ · nenhuma porta liberada · cadeia 0 · energia 3 | linha decodificada | novo, no formato do enxerto da B (AD-011) |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Desfazer U · Reiniciar R | controles do rodapé | identidade §10; critério 81 |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | mover: a letra do local, ou as setas e Enter numa saída | nota do rodapé | novo, com a identidade §10 e o critério 73 |
| fase3-s1-bd | ACEITO | região `aria-live` (não aparece) | critério 80 |
| fase3-s0-recusa | BLOQUEADO: porta AUT@BF fechada (requer AUT) | região `aria-live` (não aparece) | critério 80; identidade §10 |
| fase3-s1-inicial, fase3-s1-bd, fase3-s0-recusa | Mapa S1, 6 locais e 7 conexões. A ficha está em … | `aria-label` do mapa (não aparece) | novo, descreve o mesmo estado da tela |
| fase3-s0-recusa | A passagem de B para F foi recusada: porta AUT@BF fechada (requer AUT). | fim do `aria-label` do mapa (não aparece) | novo, com o motivo literal de `validar` (AD-008) |
