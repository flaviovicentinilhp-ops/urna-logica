# Roteiro da demonstração em sala (9 a 10 minutos)

Uma partida manual no navegador (Fase 3, mapa S2), o solver na mesma fase e um passeio rápido pelas
outras estruturas. Se o navegador falhar, o plano B faz o mesmo no terminal. Os textos em **Diga**
são sugestões: use as suas palavras.

## Antes da aula (uns 5 minutos)

1. Feche janelas antigas do jogo, abra um terminal na pasta do projeto e rode os testes uma vez
   (635, cerca de 1 min 15 s):

   ```sh
   python3 -m unittest
   ```

2. Gere o progresso com os selos 1 a 4, que o passo 7 vai carregar. O comando joga as quatro fases
   pela entrada padrão, com as mesmas regras do jogo, e salva em `progresso/aula.json` (pasta
   ignorada pelo git):

   ```sh
   printf '%s\n' 1 1 'criterio zona,secao,timestamp' 'algoritmo merge' ordenar validar voltar \
     2 guardar aceitar arquivar aceitar arquivar retirar aceitar voltar \
     3 s2 H A B D F voltar \
     4 diferente 'qual 2' proximo diferente 'qual 2' proximo diferente proximo mesma proximo \
     mesma proximo diferente 'parte b' inserir inserir inserir ll inserir inserir inserir rr \
     inserir inserir inserir lr inserir inserir inserir rl voltar s aula 0 0 \
     | python3 -m urna_logica --texto > /dev/null
   ```

3. Suba o jogo e deixe o navegador em tela cheia:

   ```sh
   python3 -m urna_logica
   ```

   Se o navegador não abrir sozinho, use o endereço que o terminal mostrar. `P` liga o modo projetor
   (letras maiores; as explicações menores somem).
4. Confira a carga uma vez (`1`, `L`, digite `aula`, `Enter`: "4 de 5 selos"). Depois encerre com
   `Esc`, `0` e suba o jogo de novo, para a aula começar sem selos.
5. Deixe um segundo terminal aberto na pasta, para o plano B.

## Roteiro

Em qualquer tela, `Esc` volta ao menu. A partida de cada fase fica guardada enquanto o jogo está
aberto.

### 1. Abertura (0:00 a 0:30)

**Diga:** "É uma auditoria de uma eleição inventada. Cada uma das cinco fases usa de verdade um
tópico da disciplina, e quem joga e o solver obedecem às mesmas regras. Fila, pilha, lista dupla e
AVL são do projeto; só uso a biblioteca padrão. O navegador só desenha o que o Python devolve."

### 2. Partida manual: o mapa final (0:30 a 3:00)

Tecle `3` (Instruções) e `3` (Fase 3), leia o objetivo em voz alta e volte com `Esc`. Depois `1`
(Jogar), `3` e clique na aba `S2`.

| Tecle | O que aparece | Diga |
| --- | --- | --- |
| `H` | o mecanismo PAINEL abre a porta `PAINEL@BD` | "A Sala de Controle aciona o painel. A porta aberta faz parte do estado." |
| `F` | `BLOQUEADO`: `porta AUT@FH fechada (requer AUT)` | "A-H-F é o caminho mais curto do desenho, mas a regra recusa e diz o motivo, sem mudar nada." |
| `U` | volta para A | "O histórico é uma pilha de estados anteriores." |
| `B` | aceito | |
| `D` | `BLOQUEADO`: `porta PAINEL@BD fechada` | "Desfiz o painel junto: o estado voltou inteiro." |
| `A` | `ACEITO` com `JÁ EXPLORADO` | "Mesmo lugar, mesmas pistas e portas, com menos energia: estado dominado." |
| `C` | aceito | |
| `G` | `BLOQUEADO`: `porta SEQ@CG fechada` | "O Arquivo Oeste só recebe quem traz a pista de sequência." |
| `E` | coleta `SEQ` | |
| `G` `D` | `D` coleta `AUT` | "A trilha é uma lista duplamente ligada." |
| `F` | `OBJETIVO` e Selo 3 | "Antes do selo, o jogo refaz a trilha inteira com as mesmas regras." |

Se errar uma tecla, `U` desfaz; `R` duas vezes reinicia.

### 3. O solver (3:00 a 5:00)

`Esc`, `2` (Resolver), `2` (S1). Pause com `Espaço` e avance com `→` algumas vezes: apontam-se a
fila e a árvore de busca crescendo.

**Diga:** "Cada nó é um estado, não um lugar. A BFS tira da frente da fila; a tela só reproduz os
eventos que a busca emitiu no Python."

Depois `Esc`, `2`, `L` (lado a lado), `3` (S2) e `End`.

**Diga:** "A BFS acha A-C-E-G-D-F, 5 movimentos, descobrindo 55 estados e visitando 36. A DFS
descobre menos (37), mas devolve 8 movimentos: ela desce pelo primeiro vizinho até a energia acabar.
Como todo movimento custa 1, a rota mais curta é a que gasta menos energia."

Por fim `Esc`, `2`, `L`, `4` (S3), `End`; clique em `dominância` e `End` outra vez.

**Diga:** "No mapa da auditoria a diferença cresce: 11 movimentos contra 14. Com dominância, a BFS
cai de 1444 para 271 estados descobertos e continua achando os 11."

### 4. Fila, pilha e lista: a custódia (5:00 a 6:00)

`Esc`, `1`, `2`.

| Tecle | O que aparece | Diga |
| --- | --- | --- |
| `A` | `E1 não é a próxima da cadeia (esperada: E2)` | "Só a próxima da cadeia entra na lista de custódia." |
| `G` | E1 vai para a pilha | "Da fila só sai a frente (FIFO)." |
| `A` | E2 na custódia | |
| `G` | E3 em cima da E1 | "Agora enterrei a E1: da pilha só sai o topo (LIFO)." |
| `H` | "Sem saída." | "A dica é uma BFS a partir deste estado, nos 32 estados possíveis." |
| `U` | E3 volta à frente da fila | "Desfazer é a operação inversa e devolve à frente, senão a ordem de chegada se perde." |

### 5. Ordenações: o enigma do arquivo (6:00 a 7:00)

`Esc`, `1`, `1`.

1. Clique em `zona` e em `Merge`; `O`, `End`, `V`: a auditoria aponta o primeiro par errado.
2. `U`. Clique em `montar…`, nos rótulos `zona`, `seção` e `horário`, e `Enter`.
3. `C`, `End`: os três algoritmos lado a lado.
4. `O`, `End`, `V`: Selo 1.

**Diga:** "Ordenar só pela zona não basta. O critério composto resolve com qualquer algoritmo.
Comparar mostra, para o mesmo vetor, comparações e movimentações: Bubble 63 e 99, Merge 27 e 88,
Quick 54 e 95. Três passadas do campo menos para o mais importante também resolveriam, mas só com
algoritmo estável; o Quick não é."

### 6. AVL e estados que parecem iguais (7:00 a 8:00)

`Esc`, `1`, `4`. Tecle `N` (chaves diferentes), `2` (só o estado 2 entra em F), `B` (Parte B), `I`
três vezes e `1` (LL).

**Diga:** "Mesmo lugar e mesma energia, mas pistas diferentes: são estados diferentes. Na Parte B a
árvore desbalanceia e o jogador diz o caso antes de ela girar. A AVL é a mesma que guarda os estados
visitados do solver."

### 7. Auditoria final (8:00 a 8:50)

`Esc`, `1`, `L`, digite `aula`, `Enter`, depois `5`. Tecle `2` (lote recusado), `1`, `3` e `O`.

**Diga:** "A Fase 5 só abre com os quatro selos. O lote Norte repete um identificador e é recusado
inteiro. A cadeia sai dos próprios dados: os registros divergentes, em ordem de horário. Não há
resposta escrita no código, e no fim um relatório refaz tudo antes de abrir o Cofre."

Para mostrar até o fim (cerca de 1 minuto): `G A Q A T Q A`, depois a rota `C E C J I J K L G D F` e
`C` para abrir o Cofre.

### 8. Resultados e fechamento (8:50 a 9:30)

`Esc`, `4`.

**Diga:** "As tabelas são ordenadas com o Merge Sort do projeto. Com 5 000 registros o Bubble faz
12,5 milhões de comparações e o Merge, 55 mil; no relatório isso são uns 6 s contra 33 ms. O código
tem 635 testes, e o uso de IA está registrado."

Encerre com `Esc` e `0`.

## Plano B: no terminal

Se o navegador falhar, rode `python3 -m urna_logica --texto`: as regras são as mesmas. Os comandos
se digitam com `Enter`.

- **Mapa (bloco 2):** `1`, `3`, `s2`, depois `H`, `F`, `desfazer`, `B`, `D`, `A`, `C`, `G`, `E`, `G`,
  `D`, `F` e `voltar`.
- **Solver (bloco 3), no segundo terminal:**

  ```sh
  python3 -m urna_logica resolver s1 bfs --arvore
  python3 -m urna_logica resolver s2 bfs
  python3 -m urna_logica resolver s2 dfs
  python3 -m urna_logica resolver s3 bfs
  python3 -m urna_logica resolver s3 dfs
  python3 -m urna_logica resolver s3 bfs --politica dominancia
  ```

- **Custódia:** `2`, `aceitar`, `guardar`, `aceitar`, `guardar`, `dica`, `desfazer`, `voltar`.
- **Ordenações:** `1`, `algoritmo merge`, `criterio zona`, `ordenar`, `validar`, `desfazer`,
  `criterio zona,secao,timestamp`, `comparar`, `ordenar`, `validar`, `voltar`. O `comparar` vem antes
  do `validar` de propósito: depois do objetivo a fase recusa ações.
- **AVL:** `4`, `diferente`, `qual 2`, `parte b`, `inserir` três vezes, `ll`, `relatorio`, `voltar`.
  O relatório mostra a sequência 10, 20, 30, 40, 50, 25 antes e depois, com RR, RR e RL.
- **Auditoria:** `c`, `aula`, `5`, `lote 2`, `lote 1`, `voltar`, `0`.
- **Resultados:** `4`, `3` (BFS × DFS), `2` (benchmarks), `0`, `0`.

Outros imprevistos:

- **Faltou tempo:** pule os blocos 6 e 7; o solver (bloco 3) e a partida (bloco 2) são o obrigatório.
- **Pergunta sobre o código:** `docs/guia_de_estudo.md` diz o arquivo e a função de cada resposta.
