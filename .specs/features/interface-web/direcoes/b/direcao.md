# Direção B · Instrumento de prova

**Conceito.** A tela é um instrumento de medida: o avaliador pausa em qualquer passo e conta. Cada
estado aparece uma vez em cada vista (ponto no mapa, nó na árvore, cartão na fita), e as vistas somam
o número do placar. A Fila é a peça visível: cartões entre `frente →` e `← fim`.

## Como cada tela aplica a identidade
- **Grade e cor.** Palco de 1920 × 1080, área segura de 96/72 px, 12 colunas de 120 px, calha de
  24 px; áreas separadas só por fios de 2 px, sem caixa cinza. Azul só no que o algoritmo marca;
  pistas em `--dado-1` (AUT) e `--dado-2` (SEQ), com chave e texto; mono só na chave da AVL.
- **Abertura.** Título em escala de herói, subtítulo e manchete. O medidor leva os cinco selos vazados
  por um trilho até o cadeado do Cofre e lê "0 de 5". O menu do RF01 é um seletor: a tecla (1–4 e 0)
  escrita ao lado, linhas separadas por fio, Jogar em tinta cheia e com foco visível.
- **Resolver, BFS em S1, passo 19 de 46.** Mapa, árvore e "agora" (região `aria-live`) no meio; a
  fita embaixo; controles e placar no rodapé, com três números grandes e o quarto menor.
- **Uma codificação nas quatro vistas**, sempre com forma ou texto junto da cor: cheio = visitado,
  vazado de borda azul = na fila, azul-claro com "ATUAL" = passo atual. Sob cada cartão, o passo em
  que o estado entrou (1, 4, 5, 8, 9 | 14, 17, 18) cresce para a direita: é a prova da manchete.
- Nada abaixo de 20 px; `--mut` só a partir de 26 px (o apoio menor usa `--ink-2`).

## Animação: a tela reproduz os `eventos` da resposta
- `descobrir`: o cartão entra pelo fim da Fila; o nó surge no lugar final (layout da `arvore` inteira,
  nada se move depois) e o ramo se desenha por `stroke-dashoffset`; ponto vazado no vértice.
- `visitar`: o cartão da frente vai para "atual" com FLIP e a Fila anda; o atual anterior escurece e
  entra na ordem de visita; o destaque troca no mapa e na árvore.
- `expandir` muda só o texto do "agora". `duplicado`: o ponto do estado já conhecido pisca e nada
  entra na Fila. Em cada evento o número correspondente do placar conta junto.
- `objetivo`: a rota A-B-D-F se desenha em azul de 6 px; manchete "A BFS achou A-B-D-F visitando 11
  estados."; placar 17, 11, 10 e o 7 menor; selo vazado. Esse último quadro sai de `rota`, `metricas`,
  `ordem_visita`, `arvore` e `na_fila_ao_parar`; End e movimento reduzido mostram a mesma tela.

## Projetor, limites e notas
- **Modo projetor (P).** Só CSS, pela classe `.projetor` no palco: `--mut` vira `--ink-2`, fios de
  3 px, a coluna "agora" fica com o título e a frase do passo, e a velocidade padrão vira 0,75×.
- **Difícil sem biblioteca.** Medir texto para cartões e nós; arrumar a árvore (com os 17 nós de S1
  os vizinhos se sobrepõem: o quadro final pede nós compactos); FLIP a 4× com pausa; contagens em
  `requestAnimationFrame`; fitas longas (fim de S1: 11 visitados e 6 na fila; S3 agrupa passos).
- **Notas.** A fórmula no comentário de `--coluna` dá 122 px; usei 120, como o token e o pedido, e a
  grade de 1704 px fica centrada. O traço não traz coordenadas do mapa: as de S1 vêm do desenho. O
  mapa mostra as portas do cenário fechadas; a liberação é do estado e aparece no "agora".
