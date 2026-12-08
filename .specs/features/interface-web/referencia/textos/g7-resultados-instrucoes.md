# Textos de tela do grupo g7 (Resultados e Instruções da Fase 3)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento, do sistema ou do domínio e estão aqui só para rastrear. Telas: `resultados`
(captura 27) e `instrucoes-3` (captura 28). Os textos de `instrucoes(3)` (objetivo, comandos, selo e
regras) são propostas para o catálogo do domínio (plano `nucleo`, porta P54); os literais de recusa
e o aviso vêm do domínio sem mudança (porta P11; AD-008; AD-014). Os números estão no comentário de
cada HTML, com a origem.

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| resultados | Resultados | sobretítulo da faixa | menu do RF01 (`design.md` §11.1, item 4) |
| instrucoes-3 | Instruções | sobretítulo da faixa | menu do RF01 (`design.md` §11.1, item 3) |
| resultados, instrucoes-3 | 0 de 5 selos | contagem dos selos | sistema (`textos/g0-sistema.md`) |
| resultados, instrucoes-3 | Selos: 0 de 5. Cofre fechado. | rótulo para leitor de tela dos selos | sistema (`textos/g0-sistema.md`) |
| resultados | Esc menu · ? ajuda · P projetor | comandos da faixa | sistema; identidade §10 |
| instrucoes-3 | Esc menu · P projetor | comandos da faixa; sem "? ajuda", porque esta já é a tela de ajuda (como a abertura, que é o menu, não traz "Esc menu") | sistema; identidade §10 |
| resultados | A dominância poda sem perder a rota. | manchete | novo, com o lema de dominância do `design.md` §8.2 (a poda preserva a completude e a BFS continua ótima) e as rotas do §7.9 e do §10.4 |
| resultados | Na S3, a BFS com dominância expande 241 estados, não 1 145, e acha a mesma rota de 11 movimentos. | lede | novo, com os números do `design.md` §10.4 |
| resultados | Políticas de visitados | sobretítulo das definições | `design.md` §8.2 (título) |
| resultados | exata · dominância | termos das definições e rótulos das barras | `design.md` §8.2 e §11.1; abas do Resolver (sistema) |
| resultados | descarta o estado cuja chave já está na AVL | definição da política exata | `design.md` §8.2 (EXATA), reescrita |
| resultados | descarta o estado se posição, pistas, portas e cadeia já foram vistas com energia igual ou maior | definição da dominância | `design.md` §8.2 (DOMINÂNCIA), com os nomes da linha decodificada do estado (Fase 3, grupo g3) |
| resultados | BFS × DFS em S2 e S3 | sobretítulo das barras | novo, com a identidade §9.9 e o REQ-F5-05 |
| resultados | estados expandidos, na ordem do Merge Sort do domínio | nota das barras | identidade §5 e §9.9 |
| resultados | S2 · S3 · BFS · DFS · exata · dominância | rótulos diretos das barras (cenário, busca, política) | campos de `bfs_dfs` (critério 236) |
| resultados | 16 · 16 · 35 · 36 · 241 · 330 · 984 · 1 145 | valores na ponta das barras | `bfs_dfs.expandidos` (critério 236; `design.md` §7.9 e §10.4) |
| resultados | Ordenação | sobretítulo das contagens | novo |
| resultados | C comparações · M movimentações | nota das contagens | novo, com a contagem de Ziviani (DEC-19) |
| resultados | aleatória · ordenada · inversa · poucos valores | abas da entrada | plano `nucleo`, critério 238 (as quatro entradas do benchmark), com acento |
| resultados | n = 100 · n = 1 000 · n = 2 000 · n = 5 000 | cabeçalho dos tamanhos | plano `nucleo`, critério 238 |
| resultados | Bubble · Merge · Quick | algoritmo de cada grupo de linhas | `design.md` §5.4 |
| resultados | C · M | medida de cada linha | DEC-19 |
| resultados | Comparações (C) e movimentações (M) de Bubble Sort, Merge Sort e Quick Sort com a entrada aleatória, por número de registros | legenda da tabela para leitor de tela | novo |
| resultados | Uso de IA generativa | sobretítulo do registro de IA | `docs/uso_iag.md` (título "Registro de uso de IA generativa (IAG)"); `design.md` §11.3 |
| resultados | docs/uso_iag.md · trecho aproveitado e alterações estão no arquivo | nota do registro de IA | novo |
| resultados | # · Ferramenta e data · Objetivo do prompt · Como foi validado | cabeçalho da tabela de IA | `docs/uso_iag.md` (colunas do EP §14.4), 4 das 6 |
| resultados | as 3 linhas da tabela (ferramenta e data, objetivo, validação) | dados, sem os acentos graves do Markdown | `docs/uso_iag.md` em 06/12/2026 (`uso_iag.linhas`, critério 239) |
| instrucoes-3 | Fase 1 · Fase 2 · Fase 3 · Fase 4 · Fase 5 | abas das fases | novo, com o critério 245 (abas de 1 a 5) |
| instrucoes-3 | O Mapa das Seções | manchete (`titulo`) | EP §7, título (ep.txt, linha 356) |
| instrucoes-3 | Leve a ficha de A até F sem esgotar a energia; F só abre com a pista AUT. | lede (`objetivo`) | novo, com o `design.md` §7.2 e §7.3 (R3 e R6) e o EP §7.5; vale para S0, S1 e S2 |
| instrucoes-3 | Selo 3 | sobretítulo do selo da fase | `design.md` §9 |
| instrucoes-3 | Rota · grafo com portas | nome e estrutura do selo (`selo`) | `design.md` §9; estrutura do sistema (`textos/g0-sistema.md`) |
| instrucoes-3 | chegue a F no mapa S2 jogando à mão | condição do selo | `design.md` §9 (selo 3: "chegar a F em S2 no modo manual") |
| instrucoes-3 | Comandos | sobretítulo dos comandos | novo, com o campo `comandos` (porta P54) |
| instrucoes-3 | A–H · move a ficha para o local | comando (`comandos`) | plano `interface-web`, L24 (letra do vértice) |
| instrucoes-3 | ↑ ↓ Enter · escolhe uma saída e move | comando (`comandos`) | plano `interface-web`, L24 (setas e Enter); frase do rodapé da Fase 3 (grupo g3) |
| instrucoes-3 | U · desfaz a última jogada aceita | comando (`comandos`) | plano `interface-web`, L24; identidade §10 |
| instrucoes-3 | R · reinicia o mapa; R de novo confirma | comando (`comandos`) | plano `interface-web`, L24 |
| instrucoes-3 | Regras | sobretítulo das regras | novo |
| instrucoes-3 | com a resposta que o jogo mostra | nota das regras | novo |
| instrucoes-3 | Só se anda por uma conexão do mapa. | regra (`regras[0].regra`) | novo, com o `design.md` §7.3 (R1) |
| instrucoes-3 | Uma porta só abre com a pista que ela pede. | regra (`regras[1].regra`) | novo, com o `design.md` §7.3 (R3) |
| instrucoes-3 | Cada movimento gasta 1 de energia. | regra (`regras[2].regra`) | novo, com o `design.md` §7.3 (R6) |
| instrucoes-3 | U desfaz a última jogada aceita, se houver uma. | regra (`regras[3].regra`) | novo, com o plano `nucleo` (porta P13: `desfazer`) |
| instrucoes-3 | Ao chegar a F, a fase termina; R reinicia. | regra (`regras[4].regra`) | novo, com o AD-014 |
| instrucoes-3 | Voltar a um local com as mesmas pistas e portas de antes é aceito, com aviso. | regra (`regras[5].regra`) | novo, com o DEC-04 (aviso por dominância; na Fase 3 a energia só cai) |
| instrucoes-3 | sem conexão · porta AUT@BF fechada (requer AUT) · energia insuficiente · nada a desfazer · fase concluída | exemplo de cada regra: o motivo da recusa | domínio, `MENSAGENS` (porta P11; AD-008; AD-014), sem mudança |
| instrucoes-3 | JÁ EXPLORADO | exemplo da última regra: o aviso | domínio, `MENSAGENS["ja_explorado"]` (porta P11) |
| instrucoes-3 | BLOQUEADO · ACEITO · OBJETIVO | resultado de cada regra e de cada jogada | domínio (`design.md` §7.3; porta P13) |
| instrucoes-3 | Exemplo em S0 | sobretítulo do exemplo | novo, com a identidade §9.10 e o critério 234 |
| instrucoes-3 | último quadro das jogadas B, F, D, B e F | nota do exemplo | `exemplo.acoes` (critério 234) |
| instrucoes-3 | início · destino · pista AUT | papéis de A, F e D no mapa | sistema (`textos/g0-sistema.md`) |
| instrucoes-3 | AUT@BF | id da porta no mapa | domínio (cenário S0; T-S0-01) |
| instrucoes-3 | AUT | pista que a ficha carrega, com a chave em `--dado-1` | domínio (id da pista); como na Fase 3 (grupo g4) |
| instrucoes-3 | Mapa S0 no último quadro do exemplo: … a porta AUT@BF, entre B e F, está liberada. | rótulo do mapa para leitor de tela | novo |
| instrucoes-3 | Energia · 0 de 4 | energia no último quadro | sobretítulo da Fase 3 (grupo g3); `estado.energia` e E0 = 4 (`design.md` §7.2) |
| instrucoes-3 | 1 A → B · 2 B → F · 3 B → D · 4 D → B · 5 B → F | jogadas do exemplo, com a origem e o destino | `exemplo.acoes` e `exemplo.respostas` (critério 234) |
| instrucoes-3 | (B,∅,e3) · (B,∅,e3) · (D,{AUT},e2) · (B,{AUT},e1) · (F,{AUT},e0) | estado depois de cada resposta | `exemplo.respostas[i].estado`; calculados no rascunho do grupo e conferidos no oráculo |
| instrucoes-3 | porta AUT@BF fechada (requer AUT) | motivo da jogada 2 | domínio (AD-008; critério 234) |
| instrucoes-3 | coletou a pista AUT e liberou a porta AUT@BF | eventos da jogada 3 (`pista` e `porta`) | novo, no padrão da narração da Fase 3 (grupo g3) |
| instrucoes-3 | Jogadas do exemplo, com a resposta e o estado depois de cada uma | rótulo da lista para leitor de tela | novo |
| instrucoes-3 | Trilha · A → B → D → B → F | trilha no último quadro | sobretítulo da Fase 3 (grupo g3); `cenario.inicio` seguido de `estado.trilha` |
| instrucoes-3 | Reproduzir do início · Avançar · Pular para o fim · Velocidade · 0,5× · 1× · 2× · 4× | controles do rodapé | sistema (`resolver-s1-bfs.html`) |
| instrucoes-3 | jogada 5 de 5 | contador do exemplo | novo, no padrão "passo 46 de 46" do sistema |
| instrucoes-3 | Exemplo em S0, jogada 5 de 5: B → F, OBJETIVO. | região `aria-live` | novo |
