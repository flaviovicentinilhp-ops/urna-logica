# Textos de tela do grupo g4-s2-resolver (Fase 3 em S2 e Resolver lado a lado)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas. Os outros vêm
de um documento, do sistema, do grupo g3 ou do domínio e estão aqui só para rastrear.

Telas:
- `fase3-s2-inicial` (capturas-28, linha 12);
- `fase3-s2-ja-explorado` (linha 13);
- `fase3-s2-objetivo` (linha 14);
- `resolver-s1-lado-a-lado` (linha 17).

Os números saem de:
- `design.md` §7.2 a §7.4, §7.8 e §11.5;
- `tasks.md` T-S1-09, T-S1-10, T-S2-01 e T-S2-05;
- plano, critérios 87, 112, 117, 164 e 173 a 176.

O que não está escrito neles foi recalculado num rascunho do grupo e conferido com o oráculo. O
comentário de cada HTML dá a origem.

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Fase 3 · O Mapa das Seções | sobretítulo da faixa (o CSS põe em versal) | EP §7, título; o mesmo do g3 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | mapa: | rótulo das abas de mapa | g3 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | S0 · S1 · S2 | abas de mapa, S2 marcada e sublinhada | `design.md` §7.2 (ids dos cenários); g3 |
| fase3-s2-inicial, fase3-s2-ja-explorado | 0 de 5 selos | contagem dos selos | sistema (`textos/g0-sistema.md`) |
| fase3-s2-inicial, fase3-s2-ja-explorado | Selos: 0 de 5. Cofre fechado. | `aria-label` dos selos (não aparece) | sistema |
| fase3-s2-objetivo | 1 de 5 selos | contagem dos selos, com o ponto 3 cheio | novo, no molde do sistema; critério 176 |
| fase3-s2-objetivo | Selos: 1 de 5, o selo 3. Cofre fechado. | `aria-label` dos selos (não aparece) | novo, no molde do sistema |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Esc menu · ? ajuda · P projetor | comandos da faixa | sistema; identidade §10 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Manchete, resultado, últimas ações e saídas | `aria-label` da coluna lateral (não aparece) | g3 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Mapa S2, energia, trilha e estado | `aria-label` do palco (não aparece) | g3, com S2 no lugar de S1 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Ações da fase | `aria-label` do rodapé (não aparece) | g3 |
| fase3-s2-inicial | Reconstrua a rota sem se perder no mapa. | manchete | EP §7, mensagem de abertura (ep.txt, linha 361); a mesma do g3 em S1 |
| fase3-s2-inicial | Há caminhos alternativos, conexões interrompidas e passagens que dependem de pistas já coletadas. | lede | EP §7, mensagem de abertura (ep.txt, linhas 359 e 360) |
| fase3-s2-inicial | Regra | sobretítulo do callout | identidade §5 ("REGRA") |
| fase3-s2-inicial | Cada porta pede o que vem antes do @: AUT@DF, a pista AUT; SEQ@CG, a pista SEQ; PAINEL@BD, o mecanismo PAINEL de H. | texto do callout | novo. O id lido pelo requisito vem do motivo "porta <id> fechada (requer <Y>)" (AD-008). Os requisitos vêm do `design.md` §7.2 e §7.3 (R2 a R5) |
| fase3-s2-inicial, fase3-s2-ja-explorado | Saídas de A | sobretítulo das saídas | g3 |
| fase3-s2-objetivo | Saídas de F | sobretítulo das saídas | g3 |
| fase3-s2-inicial, fase3-s2-ja-explorado | B Arquivo Norte · C Arquivo Sul · H Sala de Controle | saídas de A (letra na tecla e nome do local) | `design.md` §7.2 (vértices de S2); critério 174 |
| fase3-s2-objetivo | D Unidade Leste · H Sala de Controle | saídas de F (letra na tecla e nome do local) | `design.md` §7.2 (vértices de S2) |
| fase3-s2-inicial, fase3-s2-ja-explorado | livre | situação de uma saída com `ok: true` | g3 |
| fase3-s2-objetivo | fase concluída | situação das saídas de F, com o cadeado: depois do OBJETIVO toda jogada é recusada | domínio, literal de `validar` (AD-014; critério 57) |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | S2 · mapa final da Fase 3 | legenda do mapa | `design.md` §7.2 (nome do cenário S2) |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | 8 locais e 10 conexões | nota da legenda | novo, no molde do g3; números do `design.md` §7.2 e de T-S2-01 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | início · destino | papéis de A e F no mapa (ícones casa e alvo) | sistema |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | pista AUT · pista SEQ | papéis de D e E no mapa | sistema |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | mecanismo PAINEL | papel de H no mapa. A engrenagem fica em tinta porque o mecanismo não agiu (critério 172) | novo, com o `design.md` §7.2 (H: o mecanismo PAINEL libera a porta B–D) |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | AUT@DF · AUT@FH · PAINEL@BD · SEQ@CG · SEQ@DG · SEQ@EG | ids das portas no mapa | domínio (cenário S2; `design.md` §7.2 e §7.4); critério 174 |
| fase3-s2-objetivo | AUT · SEQ | pistas que a ficha carrega, com a chave em `--dado-1` e `--dado-2` | domínio (ids das pistas); critério 176 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Energia | sobretítulo | g3 |
| fase3-s2-inicial | 8 de 8 | energia (44 px) e energia inicial | `estado.energia` e `energia_inicial`. E0 = 8 vem do `design.md` §7.2 (critério 174) |
| fase3-s2-ja-explorado | 6 de 8 | energia (44 px) e energia inicial | critério 164 |
| fase3-s2-objetivo | 3 de 8 | energia (44 px) e energia inicial | 8 − 5 movimentos (T-S2-05; critério 176) |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | cada movimento gasta 1 | nota da energia | g3 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Trilha | sobretítulo | g3 |
| fase3-s2-inicial | A | trilha escrita | `cenario.inicio` seguido de `estado.trilha` (critério 174) |
| fase3-s2-ja-explorado | A → B → A | trilha escrita | `cenario.inicio` seguido de `estado.trilha` (critério 175) |
| fase3-s2-objetivo | A → C → E → G → D → F | trilha escrita | `cenario.inicio` seguido de `estado.trilha` (critério 176) |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Estado | sobretítulo do estado decodificado | sistema (`.decodificado`) |
| fase3-s2-inicial | (A,∅,e8) · chave (0,0,0,0,8) | estado e chave | chave calculada pelo `design.md` §7.4 no rascunho do grupo e conferida no oráculo |
| fase3-s2-ja-explorado | (A,∅,e6) · chave (0,0,0,0,6) | estado e chave | chave calculada pelo `design.md` §7.4 no rascunho do grupo e conferida no oráculo |
| fase3-s2-objetivo | (F,{AUT,SEQ},e3) · chave (5,3,59,0,3) | estado e chave | idem. P = 3 é AUT + SEQ. L = 59 é 1 + 2 + 8 + 16 + 32: AUT@DF, AUT@FH, SEQ@CG, SEQ@DG e SEQ@EG |
| fase3-s2-inicial | posição A · pistas ∅ · nenhuma porta liberada · cadeia 0 · energia 8 | linha decodificada | g3, no formato do enxerto da B (AD-011) |
| fase3-s2-ja-explorado | posição A · pistas ∅ · nenhuma porta liberada · cadeia 0 · energia 6 | linha decodificada | g3, no formato do enxerto da B (AD-011) |
| fase3-s2-objetivo | posição F · pistas {AUT,SEQ} · portas AUT@DF, AUT@FH, SEQ@CG, SEQ@DG e SEQ@EG liberadas · cadeia 0 · energia 3 | linha decodificada | novo, no formato do enxerto da B (AD-011) |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | Desfazer U · Reiniciar R | controles do rodapé | identidade §10; critério 81 |
| fase3-s2-inicial, fase3-s2-ja-explorado, fase3-s2-objetivo | mover: a letra do local, ou as setas e Enter numa saída | nota do rodapé | g3 |
| fase3-s2-inicial | Mapa S2, 8 locais e 10 conexões. D, Unidade Leste, tem a pista AUT; E, Unidade Oeste, tem a pista SEQ; H, Sala de Controle, tem o mecanismo PAINEL. A é o início e F, Centro de Validação, é o destino. A ficha está em A com 8 de energia. Seis portas fechadas: PAINEL@BD entre B e D; SEQ@CG, SEQ@DG e SEQ@EG na entrada de G; AUT@DF e AUT@FH na entrada de F. | `aria-label` do mapa (não aparece) | novo, descreve o mesmo estado da tela |
| fase3-s2-inicial | (vazia) | região `aria-live` (não aparece). Vazia porque ainda não houve jogada | critério 80 |
| fase3-s2-ja-explorado | Voltar a A não trouxe nada novo. | manchete | novo. Molde: "Voltar a <pos> não trouxe nada novo.", montado de `estado.pos` quando o `aviso` é "JÁ EXPLORADO" |
| fase3-s2-ja-explorado | ACEITO | resultado da jogada (ícone check) | domínio (`design.md` §7.3); critério 164 |
| fase3-s2-ja-explorado | JÁ EXPLORADO | aviso da jogada (ícone ja-explorado) | domínio, literal de `aviso` (DEC-04); critérios 164 e 175 |
| fase3-s2-ja-explorado | A ficha voltou de B para A. A jogada vale, mas esta configuração já foi vista com energia maior ou igual. | narração da jogada | novo, com DEC-04. A configuração é a mesma posição, pistas, portas e cadeia |
| fase3-s2-ja-explorado, fase3-s2-objetivo | Últimas ações | sobretítulo do histórico | identidade §4; g3 |
| fase3-s2-ja-explorado | B → A · A → B | ações do histórico, do topo para a base | `estado.historico` (L26) |
| fase3-s2-objetivo | D → F · G → D · E → G · C → E · A → C | ações do histórico, do topo para a base | `estado.historico` (L26) |
| fase3-s2-ja-explorado, fase3-s2-objetivo | ← topo | ponteiro da pilha de desfazer | enxerto da B; g3 |
| fase3-s2-ja-explorado | Mapa S2, 8 locais e 10 conexões. (…) A ficha está em A, com 6 de energia; a trilha foi A, B, A. As seis portas continuam fechadas. | `aria-label` do mapa (não aparece) | novo, descreve o mesmo estado da tela |
| fase3-s2-ja-explorado | ACEITO: JÁ EXPLORADO | região `aria-live` (não aparece) | critério 80 ("<resultado>: <motivo ou aviso>") |
| fase3-s2-objetivo | Rota concluída: A → C → E → G → D → F | manchete | critério 173 (`design.md` §9) |
| fase3-s2-objetivo | OBJETIVO | resultado da jogada (ícone alvo) | domínio (`design.md` §7.3); critério 176 |
| fase3-s2-objetivo | Selo 3 recuperado: Rota | anúncio do selo (ícone escudo) | critérios 39 e 173 |
| fase3-s2-objetivo | SEQ, coletada em E, abriu a entrada de G; AUT, coletada em D, abriu a de F. | narração da rota | novo, com os eventos `pista` e `porta` da trilha e o `design.md` §7.3 (R3 e R4) |
| fase3-s2-objetivo | Mapa S2, 8 locais e 10 conexões. (…) A ficha está em F, o destino, com as pistas AUT e SEQ e 3 de energia; a trilha foi A, C, E, G, D, F. Portas abertas: AUT@DF, AUT@FH, SEQ@CG, SEQ@DG e SEQ@EG; PAINEL@BD continua fechada. | `aria-label` do mapa (não aparece) | novo, descreve o mesmo estado da tela |
| fase3-s2-objetivo | OBJETIVO | região `aria-live` (não aparece) | critério 80 |
| resolver-s1-lado-a-lado | Resolver · Cenário S1 | sobretítulo da faixa | sistema; critério 97 |
| resolver-s1-lado-a-lado | BFS · DFS | abas da busca, as duas marcadas e sublinhadas (`aria-multiselectable`) | sistema; `algoritmo=bfs,dfs` do critério 96 |
| resolver-s1-lado-a-lado | Busca | `aria-label` das abas da busca (não aparece) | sistema |
| resolver-s1-lado-a-lado | visitados: · exata · dominância | rótulo e abas da política, exata marcada | sistema |
| resolver-s1-lado-a-lado | 0 de 5 selos · Selos: 0 de 5. Cofre fechado. · Esc menu · ? ajuda · P projetor | selos e comandos da faixa | sistema |
| resolver-s1-lado-a-lado | A BFS achou A-B-D-F; a DFS, A-B-A-B-D-F. | manchete | novo. Segue o molde do critério 109 para as duas buscas, sem os visitados, que cada coluna mostra. Rotas de T-S1-09 e T-S1-10 |
| resolver-s1-lado-a-lado | fila: entra pelo fim, sai pela frente | estrutura da BFS, no alto da coluna | enxerto da B (sistema) |
| resolver-s1-lado-a-lado | pilha de chamadas: entra e sai pelo topo | estrutura da DFS, no alto da coluna | novo, no molde do texto da fila |
| resolver-s1-lado-a-lado | 7 fronteira máxima | número da fila (44 px) | métrica `max_fronteira` (DEC-11). 7 vem de T-S1-09 e do `design.md` §7.8 |
| resolver-s1-lado-a-lado | 6 profundidade máxima | número da pilha (44 px) | métrica `prof_max` (DEC-11). 6 vem de T-S1-10 e do critério 117 |
| resolver-s1-lado-a-lado | AUT@DF · AUT@EF · início · destino · pista AUT · pista SEQ | rótulos do mapa de S1, nas duas colunas | sistema |
| resolver-s1-lado-a-lado | rota A-B-D-F · 3 movimentos | rota da BFS embaixo do mapa | novo; 3 vem do `design.md` §7.8 |
| resolver-s1-lado-a-lado | rota A-B-A-B-D-F · 5 movimentos | rota da DFS embaixo do mapa | novo; 5 vem de T-S1-10 e do `design.md` §7.8 |
| resolver-s1-lado-a-lado | descobertos · visitados · expandidos · duplicados | legendas do placar (44 px), nas duas colunas | sistema |
| resolver-s1-lado-a-lado | 17 · 11 · 10 · 7 | placar da BFS (44 px) | T-S1-09; critérios 112 e 117 |
| resolver-s1-lado-a-lado | 16 · 16 · 15 · 5 | placar da DFS (44 px) | T-S1-10; critérios 112 e 117 |
| resolver-s1-lado-a-lado | Árvore de busca | sobretítulo da árvore, nas duas colunas | sistema (direção A) |
| resolver-s1-lado-a-lado | uma coluna por profundidade, de 0 a 4; no nó, posição e pistas | nota da árvore da BFS | novo |
| resolver-s1-lado-a-lado | uma coluna por profundidade, de 0 a 6; no nó, posição e pistas | nota da árvore da DFS | novo |
| resolver-s1-lado-a-lado | 0 · 1 · 2 · 3 · 4 e 0 · 1 · 2 · 3 · 4 · 5 · 6 | cabeça das colunas das árvores (profundidade) | novo e curto, pela largura da coluna. O sistema escreve "profundidade 0 … profundidade 4" |
| resolver-s1-lado-a-lado | A · B · C · D{AUT} · E{SEQ} · B{AUT} · C{AUT} · F{AUT} · C{SEQ} · A{AUT} · E{AUT,SEQ} | rótulos curtos dos nós (posição e pistas) | rótulo do estado (`design.md` §7.4) sem a energia, que a chave de leitura dá. Estados do traço de S1 (T-S1-09 e T-S1-10) |
| resolver-s1-lado-a-lado | visitado · ficou na fila ao parar | chave de leitura da árvore da BFS (ponto cheio e anel azul vazado) | novo, com T-S1-09: os 6 descobertos não visitados ficam na fila ao parar |
| resolver-s1-lado-a-lado | visitado: todos os descobertos | chave de leitura da árvore da DFS | novo, com T-S1-10 (16 descobertos e 16 visitados) |
| resolver-s1-lado-a-lado | energia = 6 − profundidade | chave de leitura das duas árvores | novo. E0 = 6 vem do `design.md` §7.2 e o custo `w = 1` da regra R6 |
| resolver-s1-lado-a-lado | passo 46 de 46 | contador de passos da BFS | sistema; 46 eventos no critério 87 |
| resolver-s1-lado-a-lado | passo 53 de 53 | contador de passos da DFS | novo. 53 = 16 + 16 + 15 + 5 + 1 eventos (`design.md` §11.5), contados no traço do rascunho e conferidos no oráculo |
| resolver-s1-lado-a-lado | eventos da API · resultado final | selo de execução (ponto vazado), nas duas colunas | sistema; critério 113 |
| resolver-s1-lado-a-lado | Reproduzir do início (Espaço) · Avançar (→) · Pular para o fim (End) | controles do rodapé. Avançar e Pular para o fim ficam desativados no último quadro | sistema; critério 100 |
| resolver-s1-lado-a-lado | Velocidade · 0,5× · 1× · 2× · 4× | velocidade da reprodução, com 1× marcado | sistema; critério 100 |
| resolver-s1-lado-a-lado | Mapa do cenário S1: A, B, C, D e E visitados; F estado atual. Portas AUT@DF e AUT@EF liberadas na chave do estado atual. Rota da BFS: A-B-D-F, com a ficha em F. | `aria-label` do mapa da BFS (não aparece) | sistema, com os visitados juntos numa lista |
| resolver-s1-lado-a-lado | Mapa do cenário S1: A, B, C, D e E visitados; F estado atual. Portas AUT@DF e AUT@EF liberadas na chave do estado atual. Rota da DFS: A-B-A-B-D-F, com a ficha em F. | `aria-label` do mapa da DFS (não aparece) | novo, no molde do sistema |
| resolver-s1-lado-a-lado | Árvore de busca da BFS com 17 estados em 5 profundidades, de 0 a 4; 11 visitados, 6 ficaram na fila. A rota desce por (A,∅,e6), (B,∅,e5), (D,{AUT},e4), (F,{AUT},e3). | `aria-label` da árvore da BFS (não aparece) | novo, no molde do sistema |
| resolver-s1-lado-a-lado | Árvore de busca da DFS com 16 estados em 7 profundidades, de 0 a 6; 16 visitados. A rota desce por (A,∅,e6), (B,∅,e5), (A,∅,e4), (B,∅,e3), (D,{AUT},e2), (F,{AUT},e1). | `aria-label` da árvore da DFS (não aparece) | novo, no molde do sistema |
| resolver-s1-lado-a-lado | Fim da BFS em 46 passos: rota A-B-D-F; 17 descobertos, 11 visitados, 10 expandidos, 7 duplicados. Fim da DFS em 53 passos: rota A-B-A-B-D-F; 16 descobertos, 16 visitados, 15 expandidos, 5 duplicados. | região `aria-live` (não aparece) | a frase da BFS é a do sistema (critério 114); a da DFS é nova, no mesmo molde |
