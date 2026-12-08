# Direção A — Manchete e palco

**Conceito.** A tela é uma página editorial. A manchete-conclusão abre a leitura no alto à esquerda, um único palco de 8 colunas mostra o que o algoritmo faz e os números grandes ficam soltos no branco. A coluna lateral (4 colunas, à esquerda, para a manchete ser lida primeiro) é só texto: manchete, lede e placar. O impacto vem só da escala do tipo e do branco.

## Como cada tela aplica a identidade
- **Abertura** (`abertura.html`). Datelinha versal "Verídia, 2042", título de 176 px e subtítulo de 44 px. O visual principal são os cinco selos vazados em escala de palco (56 px, um por fase, com nome), seguidos do cadeado do Cofre. Abaixo, a manchete "Cinco selos. Um cofre. Nenhum palpite.". À direita, o menu do RF01 como sumário: nome de 56 px, uma linha de apoio e a tecla (1, 2, 3, 4, 0) na margem, como número de página. Não há azul: aqui nenhum algoritmo trabalha. O foco do teclado nasce em Jogar (`autofocus`).
- **Resolver S1, BFS, passo 19 de 46** (`resolver-s1-bfs.html`).
  - Faixa: sobretítulo, abas sublinhadas (BFS | DFS; visitados: exata | dominância), selos 0 de 5 e comandos com tecla.
  - Coluna lateral: manchete "A fila não pula nível.", lede com o nó atual e o pai, e a chave (3,1,3,0,4) no único mono da tela. Placar 8 · 5 · 4 a 128 px; "2 duplicados" a 44 px, com os dois estados repetidos.
  - Palco: o mapa S1 em cima. A rota A-B-D-F fica numa linha só, para acender reta no fim.
  - Embaixo, a árvore em colunas de profundidade: cada coluna é uma onda. Na vertical, os nós seguem a ordem de descoberta, então os elos nunca se cruzam.
  - No pé, os 8 descobertos numa só sequência: os 5 primeiros são os visitados, na ordem, e os 3 últimos são a fila. Na BFS, a fila é literalmente o fim da ordem de descoberta.
- Gramática única: visitado = disco cheio `--algoritmo-tinta`; fila = anel azul vazado; atual = `--algoritmo-claro` com contorno azul; não descoberto = anel cinza tracejado. Pista = ícone `chave` próprio na cor de dado + texto. Porta = `cadeado` + ids. Números do replay dos eventos 1–19 de `traco_s1.json`, conferidos com o pedido.

## Animação (só eventos da API; a vaga de cada nó vem uma vez de `arvore`)
- `descobrir`: o nó surge na vaga e o elo do pai se desenha (`stroke-dashoffset`, 0,6 s). O estado entra no fim da fila (FLIP) e "descobertos" conta. No mapa, o vértice passa de tracejado a anel azul.
- `visitar`: o primeiro da fila cruza o colchete para o fim dos visitados (FLIP) e a marca enche. A caixa clara muda de nó na árvore e no mapa, e manchete e lede trocam. O sublinhado azul anda quando a onda muda.
- `expandir`: "expandidos" conta. `duplicado`: o nó que já tinha a chave pisca cinza por 0,3 s e "duplicados" conta.
- `objetivo`: o caminho até a raiz acende com 6 px azuis na árvore, e A-B-D-F acende no mapa. A ficha (`pessoa`, tinta com halo) percorre a rota e o selo de execução fica vazado.
- Último quadro, desenhado da resposta e não da animação: 17 nós, 11 visitados, 6 na fila, placar 17 · 11 · 10 e 7 duplicados, manchete "A BFS achou A-B-D-F visitando 11 estados". End e o movimento reduzido mostram esse mesmo quadro.

## Modo projetor (tecla P)
Fios de 2 px passam a 3 px (elos, colchetes e faixa) e as arestas a 4 px. `--mut` vira `--ink-2`. A coluna lateral fica só com manchete e placar: saem o lede, a chave e o detalhe dos duplicados. A sequência visitados | fila continua no palco. A velocidade padrão passa a 0,75×.

## O que é difícil sem biblioteca
- Ancorar cada elo no fim do rótulo: o JS mede com `getBBox` depois que a fonte carrega. Aqui usei larguras medidas no Chrome com a SF; com Segoe ou Arial elas mudam.
- FLIP entre grupos (fila → visitados) quando a sequência quebra em duas linhas (no fim da S1 são 17 estados). Agrupar passos na S3, que tem milhares de eventos.
- Escala do palco só com CSS (`tan(atan2(100vw, 1920px))`). Navegador antigo fica em escala 1; o produto pode trocar por JS.

## Achados para o plano
- `tokens.css`: 12 × 120 + 11 × 24 = 1 704 px, não 1 728 (o comentário do token daria 122 px). Aqui a grade encosta à esquerda e sobram 24 px à direita, dentro da área segura.
- A identidade §3 e §5 pedem `--mut` em sobretítulo, nota e selo de execução (20 a 22 px), mas §2 e §10 só admitem `--mut` a partir de 26 px. Usei `--ink-2` abaixo de 26 px.
- Os selos da abertura estão em escala de palco (56 px); o componente de 16 px fica na faixa das outras telas.
- Chrome headless: `--dump-dom` vê 1920 × 993 e `--screenshot` vê 1920 × 1080 (conferido com uma página de teste).
- Ícones novos, desenho próprio com a origem no SVG: `reproduzir`, `pausar`, `fim`, `chave`.
- (D,{AUT},e4) tem chave (3,1,3,0,4): L = 3, as duas portas já liberadas (I1). Os cadeados ficam fechados, como o pedido manda, porque o mapa mostra o cenário. O plano precisa decidir se, no Resolver, o cadeado abre com o nó atual.
- Aba DFS (não desenhada): no traço, a DFS descobre, visita e expande em seguida (recursiva), então a pilha de chamadas é o caminho da raiz ao nó atual. A faixa com colchete só vale na BFS. A profundidade chega a 6, e 7 colunas de 226 px não cabem nos 1 128 px do palco: na DFS a árvore desce em linhas.
