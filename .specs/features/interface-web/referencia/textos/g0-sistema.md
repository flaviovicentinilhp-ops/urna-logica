# Textos de tela do grupo do sistema (g0)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento ou do domínio e estão aqui só para rastrear. Os textos de recusa não aparecem
nestas três telas. Os números saem do traço da BFS de S1 (conferido com o oráculo) e de `tasks.md`.

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| abertura | Verídia, 2042 · Comissão Independente de Verificação | sobretítulo da faixa | novo, com nomes do EP §2 (ep.txt, linhas 92 e 97) |
| abertura | Urna Lógica | título (220 px) | EP, título (ep.txt, linha 10) |
| abertura | O Enigma da Eleição de Verídia | subtítulo | EP, título (ep.txt, linha 10) |
| abertura | Arquivo · Custódia · Rota · Estados · Auditoria | nomes dos selos | `design.md` §9 |
| abertura | três ordenações | estrutura do selo Arquivo | novo (enxerto da B) |
| abertura | fila, pilha e lista | estrutura do selo Custódia | novo (enxerto da B) |
| abertura | grafo com portas | estrutura do selo Rota | novo (enxerto da B) |
| abertura | árvore AVL | estrutura do selo Estados | novo (enxerto da B) |
| abertura | as fases juntas | estrutura do selo Auditoria | novo (enxerto da B) |
| abertura | Cofre | item do cadeado | novo, do "Cofre de Verificação" do EP |
| abertura, resolver-s1-bfs-passo19, resolver-s1-bfs | 0 de 5 selos | contagem dos selos | novo |
| abertura | Um selo por fase. O Cofre de Verificação só abre com os cinco. | frase sob os selos | novo, com `design.md` §9 |
| abertura | Cinco selos. Um cofre. Nenhum palpite. | manchete | identidade §9.1 |
| abertura | Menu | cabeça do sumário | novo |
| abertura | Tecla | cabeça da coluna de atalhos | novo |
| abertura | Jogar · Resolver · Instruções · Resultados · Sair | itens do menu, teclas 1, 2, 3, 4 e 0 | RF01, `design.md` §11.1 |
| abertura | As cinco fases; a quinta abre com quatro selos. | apoio de Jogar | novo, com `design.md` §9 e §11.1 (direção A) |
| abertura | BFS e DFS nos cenários do jogo, passo a passo. | apoio de Resolver | novo, com `design.md` §11.1 (direção A) |
| abertura | As regras de cada fase e os motivos de recusa. | apoio de Instruções | novo, com `design.md` §11.1 (direção A) |
| abertura | Execuções, comparações e o uso de IA. | apoio de Resultados | novo, com `design.md` §11.1 |
| abertura | Encerra o servidor local. | apoio de Sair | novo (direção A) |
| abertura | Verídia, seus locais, registros e candidatos são fictícios. | nota do rodapé | EP, aviso (ep.txt, linha 48), encurtado |
| abertura | Selos: 0 de 5. O Cofre de Verificação está fechado. | rótulo para leitor de tela dos selos | novo |
| abertura | Urna Lógica. Nenhum selo ainda; o Cofre de Verificação está fechado. | região `aria-live` | novo |
| abertura, resolver-s1-bfs-passo19, resolver-s1-bfs | ajuda · projetor | comandos da faixa (teclas ? e P) | identidade §10 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | menu | comando da faixa (tecla Esc) | novo |
| resolver-s1-bfs-passo19, resolver-s1-bfs | Resolver · Cenário S1 | sobretítulo da faixa | novo |
| resolver-s1-bfs-passo19, resolver-s1-bfs | BFS · DFS | abas da busca | `design.md` §11.1 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | visitados: | rótulo das abas da política | novo (direção A) |
| resolver-s1-bfs-passo19, resolver-s1-bfs | exata · dominância | abas da política | `design.md` §11.1 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | Selos: 0 de 5. Cofre fechado. | rótulo para leitor de tela dos selos | novo |
| resolver-s1-bfs-passo19 | A BFS visita uma profundidade por vez. | manchete | novo, rodada 2: troca "A fila não pula nível." (direção A) pela palavra que a tela usa, "profundidade" (colunas da árvore), a pedido do juiz de design; "de cada vez" virou "por vez" para caber em 2 linhas de 696 px (com "de cada vez" eram 3) |
| resolver-s1-bfs-passo19 | Sai da frente da fila (D,{AUT},e4), o 5º visitado. | lede | novo, adaptado da direção A; rodada 2: encurtada para 1 linha (antes: "… : o 5º visitado e o primeiro com a pista AUT."), porque a manchete passou a ter 2 linhas e o placar não pode descer |
| resolver-s1-bfs | A BFS achou A-B-D-F visitando 11 estados | manchete | identidade §5, capturas-28 linha 15 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | descobertos · visitados · expandidos · duplicados | legendas do placar | métricas de `design.md` e `tasks.md` (T-S1-09) |
| resolver-s1-bfs-passo19 | 5 de 8 estados descobertos foram visitados | frase da grade de pontos | novo, no molde da identidade §5 |
| resolver-s1-bfs | 11 de 17 estados descobertos foram visitados | frase da grade de pontos | identidade §5, AD-017 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | início · destino | papéis de A e F no mapa (ícones casa e alvo) | novo, com a identidade §7 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | pista AUT · pista SEQ | pistas de D e E no mapa | novo, com os ids do domínio |
| resolver-s1-bfs-passo19, resolver-s1-bfs | AUT@DF · AUT@EF | ids das portas no mapa | domínio (cenário S1) |
| resolver-s1-bfs-passo19 | Passo 19 · visitar | sobretítulo do passo decodificado | novo (enxerto da B); "visitar" é o tipo do evento |
| resolver-s1-bfs | Passo 46 · objetivo | sobretítulo do passo decodificado | novo; "objetivo" é o tipo do evento |
| resolver-s1-bfs-passo19 | (D,{AUT},e4) · chave (3,1,3,0,4) | estado atual e chave | domínio (rótulo e chave do estado) |
| resolver-s1-bfs | (F,{AUT},e3) · chave (5,1,3,0,3) | estado atual e chave | domínio (rótulo e chave do estado) |
| resolver-s1-bfs-passo19 | posição D · pistas {AUT} · portas AUT@DF e AUT@EF liberadas · cadeia 0 · energia 4 | chave lida parte por parte | enxerto da B (texto do pedido); rodada 2: a linha só quebra entre as partes, em 3 linhas |
| resolver-s1-bfs | posição F · pistas {AUT} · portas AUT@DF e AUT@EF liberadas · cadeia 0 · energia 3 | chave lida parte por parte | novo, no molde do anterior; rodada 2: a linha só quebra entre as partes, em 3 linhas |
| resolver-s1-bfs-passo19 | filho de (B,∅,e5), por B → D | pai e aresta do estado atual | novo (enxerto da B) |
| resolver-s1-bfs | filho de (D,{AUT},e4), por D → F | pai e aresta do estado atual | novo (enxerto da B) |
| resolver-s1-bfs-passo19 | próximo passo: expandir (D,{AUT},e4) | o evento seguinte | enxerto da B |
| resolver-s1-bfs | objetivo: F é o destino, fim da busca | fecho do passo decodificado (ícone alvo) | novo |
| resolver-s1-bfs-passo19, resolver-s1-bfs | profundidade 0 … profundidade 4 | colunas da árvore | direção A |
| resolver-s1-bfs-passo19, resolver-s1-bfs | Árvore de busca | sobretítulo da árvore | direção A |
| resolver-s1-bfs-passo19, resolver-s1-bfs | cada nó é um estado: (posição, pistas, energia) | nota da árvore | enxerto da C |
| resolver-s1-bfs-passo19, resolver-s1-bfs | visitados, na ordem; embaixo, o passo em que cada um entrou na fila | colchete da ordem de visita | novo (enxerto da B) |
| resolver-s1-bfs-passo19, resolver-s1-bfs | fila: entra pelo fim, sai pela frente | colchete da fila | enxerto da B |
| resolver-s1-bfs-passo19, resolver-s1-bfs | frente → · ← fim | ponteiros da fila | identidade §9.3 |
| resolver-s1-bfs-passo19 | (A,∅,e4) e (D,{AUT},e4) já estavam na AVL | os duplicados descartados | direção A |
| resolver-s1-bfs | já estavam na AVL e não entraram na fila | o que é um duplicado | novo |
| resolver-s1-bfs-passo19 | passo 19 de 46 | contador de passos | novo (direções A e B) |
| resolver-s1-bfs | passo 46 de 46 | contador de passos | novo |
| resolver-s1-bfs-passo19 | eventos da API · pausado | selo de execução (ponto cheio) | direção A |
| resolver-s1-bfs | eventos da API · resultado final | selo de execução (ponto vazado) | novo, com a identidade §5 |
| resolver-s1-bfs-passo19 | Reproduzir | botão principal (tecla Espaço) | identidade §10 |
| resolver-s1-bfs | Reproduzir do início | botão principal no último quadro (tecla Espaço) | novo |
| resolver-s1-bfs-passo19, resolver-s1-bfs | Avançar · Pular para o fim | botões secundários (teclas → e End) | identidade §7 e §10 |
| resolver-s1-bfs-passo19, resolver-s1-bfs | Velocidade · 0,5× · 1× · 2× · 4× | velocidade da reprodução | direção A |
| resolver-s1-bfs-passo19 | Passo 19 de 46: visitar (D,{AUT},e4). 8 descobertos, 5 visitados, 4 expandidos, 2 duplicados. | região `aria-live` | novo |
| resolver-s1-bfs | Fim da BFS em 46 passos: rota A-B-D-F; 17 descobertos, 11 visitados, 10 expandidos, 7 duplicados. | região `aria-live` | novo |
