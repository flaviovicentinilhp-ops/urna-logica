# Direção C — Fio condutor

**Conceito.** Tudo o que o jogo mostra fica ligado por fios de 2 ou 3 px, e cada fio é um caminho real: o da campanha (Jogar → selos → Cofre) ou o de um estado no algoritmo (fila → árvore → mapa). Um fio cinza ainda não foi percorrido; em tinta, é o próximo trecho; em azul, é o algoritmo trabalhando agora. O "uau" é o fio que se desenha (`stroke-dashoffset`) levando o dado de um lugar a outro.

**Abertura** (`abertura.html`). Branco, tinta e cinzas; título de 220 px (`--t-heroi`), subtítulo e uma manchete. O selo aparece aqui em versão-herói: cinco anéis vazados de 40 px num fio que sai do botão Jogar e termina no cadeado do Cofre. O trecho até o primeiro selo pendente fica em tinta e o resto em `--linha`; quando um selo é ganho, o anel enche e o trecho em tinta avança até o próximo. Não há azul: nada de algoritmo acontece nessa tela. Menu do RF01 com os atalhos 1, 2, 3, 4 e 0 escritos ao lado; a nota explica por que a Fase 5 está travada.

**Resolver** (`resolver-s1-bfs.html`, passo 19 de 46). A árvore cresce da esquerda para a direita, uma coluna por profundidade, e as ondas da BFS viram colunas. A fila é um tubo com contas: entra pelo fim e sai pela frente. A ordem de visita é um fio com contas. O mapa S1 foi desenhado em dois losangos (A-B-D-C e C-E-F-D) para que o fio chegue a D pela esquerda sem cruzar aresta nenhuma. O fio azul do passo sai da frente da fila. Na junção ele se divide: um ramo vai ao nó atual da árvore e o outro ao vértice D, que acende. Azul só no algoritmo: visitado cheio, fila em contorno, atual claro com halo, a cadeia de pais e o fio do passo. Cores de dado: só AUT (vermilhão) e SEQ (verde), sempre com texto. Placar com 8, 5 e 4 em 128 px e 2 duplicados em 44 px. No rodapé, o fio de progresso (19/46) leva aos controles.

**Animação, evento por evento** (o JSON de `POST /api/resolver` é a única fonte):
- `descobrir {no, pai}`: o fio pai→filho se desenha em 0,6 s; o nó acende na coluna da profundidade; uma conta entra pelo fim da fila (FLIP); descobertos +1.
- `visitar {no}`: a conta da frente sai da fila; um traço curto corre pelo fio azul (é um `dasharray` curto com `dashoffset` animado) até a junção e se divide; o nó fica claro com halo e o vértice acende no mapa; entra uma conta na ordem de visita; visitados +1; a manchete muda (`aria-live`).
- `expandir {no}`: o nó atual passa a azul cheio e o fio do passo se apaga (opacity); expandidos +1.
- `duplicado {chave, de}`: o nó que já tem essa chave pisca em cinza e um toco tracejado sai de `de`; duplicados +1.
- `objetivo {no}`: a cadeia de pais acende em azul de 6 px na árvore e no mapa (A-B-D-F) e a ficha percorre a rota.
- O último quadro não vem do que a animação acumulou: vem da resposta (`arvore`, `ordem_visita`, `metricas`, `rota`), com 17, 11, 10 e 7 e a rota A-B-D-F. End e movimento reduzido mostram esse mesmo quadro. Em S3 os passos são agrupados.

**Modo projetor (P).** `.modo-projetor` no palco põe `--fio: 3px` e faz `--mut` valer `--ink-2`. Também esconde o que é `.secundario`: os rótulos de profundidade, a chave de leitura e a chave mono do nó. Ficam a manchete, o placar, o diagrama e os controles. A velocidade padrão vai para 0,75×.

**Regras técnicas cumpridas.** Palco de 1920 × 1080 escalado só com CSS (`tan(atan2(100vw, 1920px))`), área segura e 12 colunas. Nenhum `<style>`, atributo `style` ou `<script>`, nem biblioteca. Mono só na chave `(3,1,3,0,4)`. Texto de 20 px para cima; abaixo de 26 px, `--ink-2` no lugar de `--mut`. A entrada orquestrada só roda com `#movimento` na URL (o palco vira `:target`). Sem isso, a página abre no quadro final.

**O que é difícil sem biblioteca.**
- Posicionar: a largura de cada rótulo precisa ser medida (`getBBox`) antes de pôr nós e cotovelos. Aqui as medidas foram feitas uma vez e congeladas.
- Rotear fios sem cruzar nós nem rótulos: o roteamento é ortogonal, com cantos de 16 px, e o layout dos losangos foi escolhido para permitir isso.
- O JSON do cenário não tem coordenadas: o produto precisa de `x, y` por vértice (proposta para S1: A 1380,508; B 1240,628; C 1520,628; D 1380,748; E 1660,748; F 1520,868).
- Fazer um traço correr pelo fio sem `offset-path`, só com dashoffset.
- FLIP das contas da fila.
- Crescer para os 17 nós finais e para S3 (1 444 estados) com zoom e agrupamento.
- A captura sem cabeça com `--virtual-time-budget` parou a entrada no meio; por isso as capturas de teste devem usar a rota sem movimento.
