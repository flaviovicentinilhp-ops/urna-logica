# Identidade visual e experiência — EP Urna Lógica (interface web)

> Guia das decisões DEC-24 a DEC-27 (`requirements.md`, seção 10.2). Como a interface conversa com
> o domínio (API, eventos, execução): `design.md`, seções 11.4 a 11.6. Testes da interface:
> `tasks.md`, seção 4.12 (T-WEB-*). Valores prontos: `outputs/identidade/tokens.css`. Ícones:
> `outputs/identidade/icones/`, com a licença em `LICENSE-lucide.txt`.
> Pedido do usuário (06/12/2026): o jogo deve dar uma experiência "uau" e reaproveitar o que der da
> identidade da apresentação de referência (fundo branco, fontes, ícones).

## 0. De onde vem e o que se reaproveita

Fontes lidas, só para consulta: uma referência visual externa a este projeto
(omitida na cópia de entrega).

Essas capturas são **inspiração**, não obrigam ninguém. As capturas que obrigam serão as da direção
visual aprovada no plano da interface (ver a seção 11).

| Reaproveitado | Não reaproveitado |
|---|---|
| tokens de moldura (branco, tinta, cinzas frios), escala tipográfica, área segura e grade | nomes, logotipos, produtos, textos e números da apresentação |
| raio de 8 px, regras de movimento e curvas | a paleta de dez cores ligadas a produtos (ficam três cores, com outros papéis) |
| componentes: manchete-conclusão, placar, selo de ponto, botão tinta, abas sublinhadas, callout de tinta, diagrama de fios | a nuvem 3D e as bibliotecas d3, gsap e three (aqui não há biblioteca: DEC-24) |
| método da paleta: contraste, simulação de daltonismo e projetor lavado | o tema escuro do adendo |
| 15 ícones de traço derivados do Lucide (licença ISC, com aviso MIT para os derivados do Feather) | ícones de categorias de compra |

O guia termina em perguntas de conferência (seção 11). Quem constrói uma tela responde a elas antes
de pedir julgamento.

## 1. A tese em quatro linhas

- Branco puro, tinta quase preta e cinzas frios. Nada de creme e nada de tema escuro.
- **Se há azul na tela, é o algoritmo trabalhando**: comparação em curso, fronteira da BFS,
  mergulho da DFS, rotação da AVL, rota do solver. O jogador é tinta com halo branco. O que já
  passou é cinza.
- O "uau" vem da escala (número grande), do movimento que conta o que o algoritmo faz e da cor nos
  dados. Não vem de enfeite na moldura.
- Toda animação reproduz os eventos que o domínio emitiu e termina no estado que a API devolveu
  (DEC-25). A tela é bonita e, ao mesmo tempo, é prova: um avaliador pode pausar e contar.

## 2. Tokens

Valores em `outputs/identidade/tokens.css`, que é a fonte. Contraste medido contra o branco; a
coluna "projetor" soma 20% de luz ambiente no RGB linear.

| Token | Valor | Contraste | Projetor | Uso |
|---|---|---|---|---|
| `--bg` | `#ffffff` | | | fundo de todas as telas |
| `--ink` | `#1d1d1f` | 16,8:1 | 4,0:1 | texto principal, números grandes, o jogador |
| `--ink-2` | `#3a3a3c` | 11,3:1 | 3,7:1 | texto de apoio em qualquer tamanho |
| `--mut` | `#5c5c61` | 6,6:1 | 3,1:1 | texto de apoio só com 26 px ou mais |
| `--mut-2` | `#8e8e93` | 3,3:1 | 2,2:1 | nunca texto: marcas, trilha percorrida, estado já visto |
| `--neutro` | `#aeaeb2` | 2,2:1 | 1,8:1 | barras e nós neutros |
| `--linha` | `#c7c7cc` | 1,7:1 | 1,5:1 | fio de 2 px, que ainda aparece no projetor |
| `--linha-suave` | `#e8e8ed` | | | grade opcional; assume que some |
| `--bg-suave` | `#f5f5f7` | | | só textura; não separa nada no projetor |
| `--algoritmo` | `#0066cc` | 5,6:1 | 2,9:1 | o algoritmo trabalhando |
| `--algoritmo-tinta` | `#004a99` | 8,6:1 | 3,4:1 | texto azul; nó já visitado |
| `--algoritmo-claro` | `#b3cdef` | 1,6:1 | 1,4:1 | só preenchimento sob texto em tinta (10,3:1): passo atual |
| `--recusa` | `#bf1e49` | 6,0:1 | 3,0:1 | recusa, erro, DIVERGENTE; sempre com ícone e texto |
| `--dado-1` | `#d55e00` | 3,9:1 | 2,5:1 | zona 01; pista `AUT`. Marca, nunca texto |
| `--dado-2` | `#047156` | 6,0:1 | 3,0:1 | zona 02; pista `SEQ` |
| `--dado-3` | `#65497f` | 7,5:1 | 3,3:1 | zona 03; mecanismo `PAINEL` |

Espaço: passos de 8 px (`--e1` a `--e7`), raio de 8 px, fio de 2 px e fio de destaque de 3 px.
Movimento: 0,3 s, 0,6 s, 1 s e 1,4 s, com três curvas (seção 8).

## 3. Tipografia

- **Pilha:** `-apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica
  Neue", "Segoe UI Variable Display", "Segoe UI", Arial, sans-serif`. É a fonte do sistema: nada
  é baixado e o jogo funciona sem internet. No Mac sai a SF; no Windows da professora, a Segoe UI.
- **Assinatura:** peso 650 nos títulos e 700 nos números grandes; tracking negativo nos tamanhos
  grandes; `text-wrap: balance` em títulos; `font-variant-numeric: tabular-nums` em todo número
  que anima ou se alinha.
- **Sem itálico.** Ênfase por peso ou pela troca entre `--ink` e `--mut`.
- **Mono** só para a chave de estado, como `(3,1,0,0,4)`, e para o JSON do painel de detalhes.
  Ids como `VR-0026` e `E4` ficam na fonte normal, com algarismos tabulares.

Escala no palco de 1920 × 1080 (seção 4). É menor que a da apresentação porque uma tela de jogo
mostra mais coisas que um slide.

| Papel | px | Peso, tracking, entrelinha | No jogo |
|---|---|---|---|
| Número-herói | 220 | 700, −0,045em, 0,9 | um por tela, no fecho de fase ("11 visitados") |
| Placar | 128 | 700, −0,035em, 1 | até 3 números (C, M, tempo; descobertos, visitados, expandidos) |
| Manchete-conclusão | 68 | 700, −0,025em, 1,05 | o que a tela prova, até 2 linhas |
| Título de painel | 44 | 650, −0,015em, 1,15 | "Fila", "Pilha", "Árvore de busca" |
| Lede | 34 | 400 `--ink-2`, 1,3 | contexto da fase |
| Corpo | 28 (mínimo 24) | 400, 1,35, até 60 caracteres por linha | instruções, motivos |
| Rótulo direto | 24 | 600 | nome de vértice, id de registro, valor na ponta da barra |
| Nota e eixo | 22 (mínimo 20) | 400 `--mut` | unidades, legenda curta |
| Sobretítulo | 20 | 600, versal, +0,08em, `--mut` | "FASE 3 · O MAPA DAS SEÇÕES" |

## 4. Palco e composição

- **Palco fixo** de 1920 × 1080, escalado por `transform: scale(...)` para caber na janela,
  centralizado, sem rolagem; a sobra fica branca. Assim a tela é a mesma no notebook, no projetor
  e na captura de teste.
- **Área segura** de 96 px nas laterais e 72 px em cima e embaixo; **12 colunas** de 120 px com
  calha de 24 px.
- **Tela de fase:**
  - faixa superior com sobretítulo da fase, título, os cinco selos e os comandos;
  - palco principal com 8 colunas e o visual da estrutura;
  - coluna lateral com 4 colunas: manchete do momento, feedback, estado e últimas ações;
  - rodapé com os controles de passo quando há animação.
- **Densidade:** uma manchete, um visual principal e até 3 números grandes por tela.
- **Rotas reproduzíveis**, por exemplo `#/fase/3?cenario=s1&jogadas=B,D&movimento=0`. A tela pede à
  API cada jogada, na ordem. Serve para a demonstração em sala, para as capturas e para os testes.
  A tela nunca calcula estado por conta própria.

## 5. Componentes

| Componente | Como é | Onde no jogo |
|---|---|---|
| Manchete-conclusão | frase de 68 px solta no branco, sem caixa, até 2 linhas | topo da coluna lateral: "A BFS achou A-B-D-F visitando 11 estados" |
| Placar | 1 a 3 números de 128 px sem caixa, separados por espaço ou fio de 2 px; legenda em frase; conta até o valor junto com os eventos | Fase 1 (C e M), Resolver, fecho de fase |
| Selos | cinco pontos de 16 px, vazados quando pendentes e cheios em tinta quando ganhos, seguidos do ícone `cadeado` do Cofre; o ponto enche em 0,6 s e a manchete anuncia | faixa superior de todas as telas; Fase 5 travada mostra "falta: selo 4" |
| Botão | cheio em tinta com texto branco (ação principal) ou só texto (secundária); raio 8; altura mínima de 56 px; atalho escrito ao lado ("U desfazer") | ações das fases, menu |
| Abas sublinhadas | fio de 3 px em tinta sob a aba ativa; sem caixa | BFS ou DFS; exata ou dominância; partes A e B da Fase 4 |
| Callout de tinta | fio esquerdo de 6 px `--ink`, texto de 28 a 32 px, sobretítulo versal | "POR QUE FOI RECUSADO" e "REGRA"; usar pouco |
| Cartão de registro ou evidência | branco, fio de 2 px `--linha`, raio 8, ícone `documento`, id em 28 px e campos em 24 px; faixa esquerda de 6 px na cor da zona | Fases 1, 2 e 5 |
| Diagrama de fios | caixas com contorno de 2 px `--linha`, setas de 3 px `--mut` que se desenham; destaque com contorno de 3 px em tinta, ou azul quando é o algoritmo | lista dupla (⇄), pipeline da Fase 5 |
| Grade de pontos 10 × 10 | proporção em pontos cheios e vazados | "11 de 17 estados descobertos foram visitados" |
| Barras ordenadas | barras de 48 a 56 px, valor na ponta em 700, rótulo direto à esquerda, sem legenda; reordenam com FLIP | Resultados: BFS × DFS por `expandidos`, na ordem do Merge Sort do domínio |
| Selo de execução | ponto de 10 px com texto de 20 px `--mut`, sem borda e sem pílula: cheio e pulsando enquanto a animação roda; vazado quando mostra o resultado final | Resolver e comparação de algoritmos |

## 6. Cor

- **Papéis fixos:** azul = o algoritmo; tinta com halo = o jogador; cinza = contexto e histórico;
  carmim = recusa.
- **Cores de dado:** no máximo três por tela (`--dado-1` a `--dado-3`), cada uma com rótulo direto.
  - Na Fase 1 marcam as zonas 01, 02 e 03.
  - No mapa marcam a pista `AUT`, a pista `SEQ` e o mecanismo `PAINEL`.
  - Na Fase 5 só a etapa ativa usa cor; as outras mostram as zonas e as pistas em texto.
- **Cor nunca é a única pista.** Toda cor anda com ícone, texto ou forma. O vermilhão, com 3,9:1,
  é marca e nunca texto.
- **Origem das cores.** As três cores de dado e a de recusa vêm da paleta testada na apresentação
  de referência (contraste, três simulações de daltonismo, projetor). Entre elas não há nenhum dos
  pares fracos daquele teste. Sob tritanopia, que é rara, o vermilhão se aproxima do carmim; por
  isso a recusa sempre tem ícone e texto.
- **Busca no mapa.**
  - Fronteira: contorno azul vazado.
  - Visitado: azul cheio (`--algoritmo-tinta`).
  - Duplicado: piscada cinza.
  - Rota final: azul com 6 px de traço.
  Não há outra cor para a busca.
- **AVL:**
  - Nó comparado: contorno azul.
  - Nó com |fb| = 2: contorno carmim com o valor de fb escrito.
  - Nós em rotação: azul.

## 7. Ícones

Traço de 24 × 24, linha de 2 px, pontas e junções redondas, sem preenchimento e cor
`currentColor`. Arquivos em `outputs/identidade/icones/`. Copie a pasta inteira, com
`LICENSE-lucide.txt`, para `static/icones/`.

| Arquivo | Significado no jogo |
|---|---|
| `cadeado.svg` | porta fechada no mapa; fase travada; Cofre fechado |
| `engrenagem.svg` | mecanismo `PAINEL` (Sala de Controle) |
| `documento.svg` | registro (Fase 1) e evidência (Fase 2) |
| `casa.svg` | início: Central de Auditoria (A) |
| `alvo.svg` | destino: Centro de Validação (F) |
| `pessoa.svg` | o jogador (ficha no mapa) |
| `grafico.svg` | ordenação, comparação de algoritmos, Resultados |
| `check.svg` | conferido; item ✓ do relatório de encerramento |
| `escudo.svg` | selo |
| `relogio.svg` | tempo medido |
| `estorno.svg` | desfazer |
| `seta.svg` | avançar; próximo passo |
| `ajuste.svg` | controles da animação (velocidade) |
| `banco.svg` | arquivo de evidências (E3, E5) |
| `commit.svg` | passo da trilha; estado na ordem de visita |

Para criar um ícone novo (chave da pista, fila, pilha), desenhe na mesma grade, com o mesmo traço,
um desenho próprio, e registre a origem num comentário do SVG. Não copie traçados de outro
conjunto.

## 8. Movimento

1. **Tempos.** Nada abaixo de 0,3 s. Revelações entre 0,6 e 1,4 s. Entradas usam
   `--curva-entra`, saídas `--curva-sai` e trocas de lugar `--curva-troca`.
2. **Uma entrada orquestrada por tela:** manchete, depois o visual, depois os números, com 70 ms
   entre os itens. Ao trocar de tela, a anterior sai em 0,3 s.
3. **A animação é a reprodução dos `eventos` da resposta da API** (DEC-25).
   - O último quadro é desenhado do `estado` da resposta, e não do que a animação acumulou.
   - "Pular para o fim" e o movimento reduzido mostram a mesma tela.
4. **Controles** em toda animação de algoritmo:
   - reproduzir ou pausar (Espaço);
   - avançar um passo (→);
   - velocidade de 0,5×, 1×, 2× ou 4×;
   - pular para o fim (End);
   - contador "passo 37 de 120".
5. **Movimento reduzido.** Com `prefers-reduced-motion: reduce`, ou com `movimento=0` na rota, o
   estado troca sem deslocamento e as contagens aparecem prontas.
6. **Sem biblioteca:**
   - Web Animations API;
   - FLIP (medir, inverter, animar) nas reordenações;
   - `stroke-dashoffset` para fios e setas;
   - `requestAnimationFrame` nas contagens.
   Anime só `transform`, `opacity` e `stroke-dashoffset`.
7. **Execuções grandes**, como S3 com 1 444 descobertas, agrupam passos e oferecem "pular para o
   fim". A página nunca trava.

## 9. Momentos "uau" por tela

Cada momento diz o que se move, que eventos o movem e qual é o último quadro. Os números citados
são os de `tasks.md` e de `design.md`. A tela nunca os calcula: ela os recebe da API.

1. **Abertura.**
   - O título se monta.
   - Aparecem os cinco pontos vazados e o cadeado do Cofre.
   - Manchete: "Cinco selos. Um cofre. Nenhum palpite."
   - Menu do RF01: Jogar, Resolver, Instruções, Resultados, Sair, com atalhos 1 a 4 e 0.
   - Com progresso salvo, os pontos ganhos enchem um a um.
2. **Fase 1, o arquivo embaralhado.**
   - Doze cartões de registro, com a faixa da zona.
   - Em "Ordenar":
     - a cada `comparar`, os dois cartões ganham contorno azul;
     - a cada `mover`, o cartão desliza com FLIP;
     - o placar C e M conta junto;
     - as zonas se juntam em blocos de cor.
   - Em "Validar", se o critério estiver errado:
     - o par do primeiro erro fica carmim;
     - o callout explica o campo que quebrou a ordem: "VR-0061 (02/014) antes de VR-0033 (02/009): seção".
   - **Comparar algoritmos:** três raias lado a lado reproduzem os eventos de Bubble, Merge e Quick
     ao mesmo tempo. Último quadro com o placar:
     - comparações 63, 27 e 54;
     - movimentações 99, 88 e 95.
3. **Fase 2, a central de triagem.** As estruturas aparecem lado a lado:
   - a fila na horizontal, com "frente →" e "← fim";
   - a pilha na vertical, com três vagas e o topo marcado;
   - a lista dupla com setas ⇄ que se desenham, e início e fim marcados;
   - o arquivo, com o ícone `banco`.
   As ações se animam assim:
   - a cada `transferir`, o cartão viaja em arco entre as estruturas;
   - desfazer refaz o arco ao contrário e mostra a operação usada (`remover_fim`, `devolver_frente`);
   - numa recusa, o cartão balança por 0,3 s e o callout diz a regra;
   - a dica "há saída?" responde na manchete, pela BFS do domínio.
4. **Fase 3, o mapa jogado à mão.**
   - Mapa em SVG, com as coordenadas que vêm do JSON do cenário.
   - Cadeados nas arestas com porta; o cadeado se abre quando a pista é coletada.
   - A ficha do jogador anda pela aresta, a energia se esvazia em segmentos e a trilha se desenha atrás.
   - Cada jogada mostra ACEITO, BLOQUEADO ou JÁ EXPLORADO, com ícone e texto.
   - As saídas aparecem com a situação de cada uma: "D (porta PAINEL fechada)".
5. **Resolver, BFS e DFS.**
   - A BFS avança em ondas por profundidade.
   - A DFS mergulha e volta, com a pilha de chamadas ao lado.
   - A árvore de busca cresce nó a nó no painel, ligando cada `descobrir` ao `pai`.
   - A ordem de visita se escreve como uma sequência.
   - O placar mostra descobertos, visitados, expandidos e duplicados.
   - No fim, a rota acende em azul e a ficha a percorre.
   - Lado a lado, no mesmo cenário: S1 BFS com 17/11/10/7 e DFS com 16/16/15/5.
6. **Fase 4, o cofre dos estados.**
   - **Parte A:**
     - dois cartões de estado "que parecem iguais";
     - depois da resposta, as chaves aparecem e o componente que difere acende;
     - os movimentos válidos de cada estado se desenham num mapa pequeno.
   - **Parte B:**
     - a chave desce pela AVL pelo caminho das comparações, e alturas e fb se atualizam;
     - o nó desbalanceado pulsa e o jogador escolhe LL, RR, LR ou RL;
     - a rotação acontece com FLIP dos nós e as arestas se redesenham.
7. **Fase 5, a auditoria final.**
   - Um pipeline de cinco etapas em linha: lote, ordenação, custódia, rota e relatório. Cada etapa
     usa a peça da sua fase em tamanho compacto.
   - O relatório de encerramento aparece item a item, com ✓ ou ✗ e o motivo.
   - "Consistente" enche o quinto ponto.
8. **Cofre.**
   - Com os cinco selos, os pontos viajam até o cadeado, a alça sobe e a manchete final aparece.
   - Sem eles, a tela lista os selos que faltam.
9. **Resultados.**
   - Barras BFS × DFS de S2 e S3 por `expandidos`, reordenadas com FLIP na ordem do Merge Sort.
   - Contagens C e M por tamanho de entrada.
   - O registro de uso de IA (`docs/uso_iag.md`).
10. **Instruções.**
    - Por fase, com os mesmos textos de recusa do domínio.
    - Um exemplo animado curto, feito com uma rota reproduzível.

## 10. Acessibilidade e projetor

- **Contraste:** texto com pelo menos 4,5:1 (`--mut` só a partir de 26 px) e marcas gráficas com
  pelo menos 3:1.
- **Foco visível:** contorno de 3 px em tinta, afastado 3 px.
- **Teclado em tudo:**
  - menu: 1 a 4 e 0;
  - mover: setas ou a letra do vértice;
  - U desfaz e R reinicia;
  - Espaço reproduz ou pausa; → avança um passo; End pula para o fim;
  - P liga o modo projetor; ? abre a ajuda.
- **Leitor de tela:** uma região `aria-live="polite"` anuncia cada feedback, por exemplo
  "BLOQUEADO: porta AUT@BF fechada (requer AUT)".
- **Modo projetor** (tecla P):
  - fios de 3 px;
  - `--mut` vira `--ink-2`;
  - a coluna lateral fica só com a manchete e o placar;
  - velocidade padrão de 0,75×.
- **Tema:** `color-scheme: light` fixo; o tema escuro do sistema não muda a tela.

## 11. Como verificar

- **Captura**, com o servidor rodando:

  ```bash
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars --window-size=1920,1080 --virtual-time-budget=8000 --screenshot=tela.png "http://127.0.0.1:8765/#/fase/3?cenario=s1&jogadas=B,D&movimento=0"
  ```

- **Fluxo:**
  1. O plano da interface gera três direções visuais como HTML estático. Cada direção desenha
     estados reais, com os números dos documentos.
  2. Juízes escolhem uma direção e o usuário aprova. As telas dela viram as capturas que obrigam,
     em `.specs/features/interface-web/captures/`.
  3. Cada tela construída gera `<captura>.running.png`, do mesmo tamanho, pela mesma rota
     reproduzível.
  4. O sub-agente de telas da tlc-implement compara a tela com a captura.
  5. Um juiz de design responde às perguntas abaixo.
- **Perguntas de conferência.** Cada "sim" é defeito.
  1. Há azul que não é o algoritmo trabalhando?
  2. Algum texto tem menos de 20 px no palco de 1920?
  3. Alguma informação depende só da cor?
  4. Há itálico, rótulo em mono fora da chave de estado, pílula, creme, emoji, gradiente ou sombra
     pesada?
  5. Há mais de três cores de dado na tela, mais de uma manchete ou mais de três números grandes?
  6. O último quadro difere do estado que a API devolveu?
  7. Falta foco visível em algum controle?
  8. Algum elemento sai da área segura?
  9. A tela se entende sem a explicação oral (§3, p. 3: clareza é obrigatória)?
- **Prioridade.** A interface não compensa algoritmo errado (§17, p. 19). Tela nenhuma é aprovada
  com teste do núcleo vermelho.

## 12. Padrões a evitar

- Fundo creme ou outro tom quente na moldura.
- Tema escuro herdado do sistema.
- Itálico em títulos.
- Numeração "01, 02, 03" na tela.
- Rótulos em mono.
- Botões em pílula.
- As fontes Inter, Roboto e Space Grotesk.
- Gradiente roxo, vidro fosco e sombra pesada.
- Emoji.
- Azul como decoração.
- Caixas cinza-claras para separar áreas: somem no projetor.
- Fio de 1 px.
- Legenda no lugar de rótulo direto.
- Texto abaixo de 20 px no palco.
- Bibliotecas de JavaScript e CDN (DEC-24).
- Marca, nome ou logotipo de terceiros.

## 13. Fonte em outros sistemas

A pilha do sistema cobre Mac (SF), Windows (Segoe UI) e Linux (Helvetica ou Arial). Embutir uma
fonte livre (licença OFL), servida de `static/`, é decisão do plano e se registra como AD-NNN. Nunca
Inter, Roboto ou Space Grotesk. A tela tem de continuar legível com Arial.
