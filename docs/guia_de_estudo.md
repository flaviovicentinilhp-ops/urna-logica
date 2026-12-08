# Guia de estudo: o que saber explicar

Curto de propósito. Leia a resposta, abra o arquivo, ache a função e explique com as suas palavras.
Os caminhos partem de `urna_logica/`. Depois, jogue as cinco fases uma vez e rode
`python3 -m urna_logica resolver s1 bfs --arvore`.

## As seis perguntas mais prováveis

### 1. Por que a chave do estado tem pistas, portas e energia?

Porque cada uma muda o que dá para fazer depois. Chave: `(índice da posição, máscara das pistas,
máscara das portas, k, energia)`.

- Pistas: em S1, `(E,{SEQ},e2)` e `(E,{AUT,SEQ},e2)`: mesmo lugar e energia, só o segundo entra em F
  (chaves `(4,2,0,0,2)` e `(4,3,3,0,2)`; é o primeiro par da Fase 4).
- Portas: em S2, o painel de H abre B-D sem dar pista. Chegar a A por A-B-A ou por A-H-A dá as mesmas
  pistas e energia, mas só pelo segundo se atravessa B-D.
- Energia: no grafo A-B, A-C, B-C, C-F com energia 2, uma DFS que marca sem a energia chega a C por
  A-B-C (sem energia), recusa C vindo de A e diz que não há solução. Com a energia, acha A-C-F.
- `k`: quantos locais da cadeia da Fase 5 já foram visitados em ordem.

Onde: `dominio/mapa.py`, `Mapa.chave` e `Mapa.estado_da_chave` (a chave se desfaz no estado),
`Mapa._chegar` (pista, mecanismo, portas e `k`) e `Mapa.validar` (energia). O teste do exemplo está
em `tests/test_dominancia.py` (`SEM_ENERGIA_PERDE`).

### 2. Como a AVL escolhe LL, RR, LR ou RL, e quanto custa?

Na volta da recursão da inserção, cada ancestral recalcula a altura e o fator
`fb = h(esquerda) − h(direita)`. Se `fb` é +2 ou −2, compara-se a chave inserida com a do filho do
lado pesado:

| Condição | Caso | Ação |
| --- | --- | --- |
| `fb = +2` e chave < filho esquerdo | LL | gira o nó à direita |
| `fb = −2` e chave > filho direito | RR | gira o nó à esquerda |
| `fb = +2` e chave > filho esquerdo | LR | gira o filho à esquerda, depois o nó à direita |
| `fb = −2` e chave < filho direito | RL | gira o filho à direita, depois o nó à esquerda |

Custo: cada rotação troca poucos ponteiros, O(1); há no máximo uma (simples ou dupla) por inserção;
busca e inserção são O(h), e o balanceamento mantém `h ≤ 1,44·log₂(n+2)`, ou seja, O(log n). Dupla
conta como 2 rotações primitivas.

Onde: `estruturas/avl.py`, `AVL._inserir`, `AVL._rebalancear`, `_rot_dir`, `_rot_esq`, `_fator`.
Para treinar: `10, 20, 30, 40, 50, 25` dá RR em 10, RR em 30 e RL em 20, e a Fase 4 (`relatorio`)
mostra antes e depois.

### 3. Por que a BFS acha 11 movimentos em S3 e a DFS 14? Onde se marca visitado?

- A BFS usa uma fila: examina todos os estados a 1 movimento, depois a 2, e assim por diante. Como
  todo movimento custa 1, o primeiro objetivo retirado da fila tem o menor número de movimentos: 11.
- A DFS segue o primeiro vizinho (ordem alfabética) até a energia acabar e só então volta. Ela
  devolve a primeira solução que encontra descendo: 14, toda a energia (`prof_max 14`).
- As duas marcam o estado **na descoberta** e testam o objetivo ao **retirar da fila** (BFS) ou ao
  **entrar na chamada** (DFS). "Visitado" é o estado testado.
- Condições para a BFS ser mínima: custo igual, fila FIFO, marcar na descoberta, testar na saída.
  Com pesos não vale: A-B(1), B-F(10), A-C(1), C-D(1), D-F(1) faz a BFS devolver A-B-F (custo 11)
  quando A-C-D-F custa 3; seria Dijkstra.

Onde: `algoritmos/busca.py`, `_Registro.descobrir` (é ali que se marca: `visitados.adicionar`),
`_Registro.ja_visto`, `_Registro.visitar` (testa o objetivo), `bfs`, `dfs` (função interna
`explorar`, com os casos-base de sucesso e de falha), `dfs_iterativa` (marca ao desempilhar e
empilha em ordem reversa) e `sucessores`.

### 4. Quais ordenações são estáveis, como se contam as operações e onde está a recursão?

- Estáveis: **Bubble** (só troca se o da esquerda for estritamente maior) e **Merge** (no empate
  pega o da metade esquerda). **Quick não é** (troca elementos distantes).
- Contagem: 1 comparação por chamada ao comparador; 1 movimentação por atribuição de registro (vetor,
  auxiliar ou temporária). Troca = 3, trocar consigo mesmo = 0, copiar o pivô = 1.
- Recursão: `_merge_sort` (caso-base: um elemento ou nenhum) e `_quick_sort` (recorre na ponta menor
  e repete o laço na maior, então a pilha é O(log n)).
- Custos: Bubble O(n²), O(n) se já ordenado; Merge Θ(n log n) e memória O(n); Quick O(n log n)
  esperado, O(n²) no pior, Θ(n) com chaves iguais (partição em três faixas, pivô do meio).
- Por que o enigma usa isso: três passadas `timestamp`, `secao`, `zona` resolvem com Bubble e Merge e
  falham com Quick (em 200 lotes de teste, nos 200).

Onde: `algoritmos/ordenacao.py`, `_Passos` (contagem), `bubble_sort`, `_merge_sort` e `_intercalar`,
`_quick_sort`, `comparador`; teste: `tests/test_enigma.py`.

### 5. Como o desfazer da Fase 2 devolve a evidência à frente da fila?

`aplicar` devolve o registro `(ação, item, origem, destino)`. `desfazer` faz o caminho de volta: tira
o item pela ponta em que entrou (`remover_fim` na custódia ou no arquivo, `desempilhar` na pilha) e o
devolve à origem: à pilha com `empilhar`, ou à **frente** da fila com `devolver_frente`, que só
existe para isso. Pôr no fim quebraria a ordem de chegada. Tudo em O(1). É operação inversa, e não
cópia do estado anterior, para a lista fazer remoções de verdade (o enunciado pede).

Onde: `dominio/fase2.py`, `Fase2.aplicar` e `Fase2.desfazer`; `estruturas/fila.py`,
`Fila.devolver_frente`; `estruturas/lista_dupla.py`, `ListaDupla.remover_fim`.

### 6. Como a Fase 5 prova que não há resposta pronta?

- As evidências são os registros `DIVERGENTE` do lote, rotulados na ordem da chave total.
- A cadeia são as que têm a seção hospedada num local de S3, ordenadas por (horário, id) com o Merge
  Sort: E2, E4, E1, E6, nos locais J, I, K, L.
- `dados/cenario_s3.json` grava `cadeia` **vazia**; quem a coloca é a derivação.
- O relatório de encerramento (7 itens) **deriva tudo de novo** do lote e refaz a rota com
  `validar_rota`; lote, custódia ou rota adulterados derrubam o item e o Selo 5.
- Um teste troca os horários de dois registros e a cadeia muda junto.

Onde: `dominio/fase5.py`, `derivar_evidencias`, `derivar_cadeia`, `montar_s3`, `conferir`,
`SessaoFase5._encerrar`; teste: `tests/test_lote.py` (`test_c377`).

## O resto, em uma linha cada

| Pergunta | Resposta | Onde |
| --- | --- | --- |
| Por que a lista é dupla? | `remover_fim` em O(1) (desfazer) e `inserir_inicio` (remontar a rota); na simples, remover o fim é O(n). Sentinelas tiram o caso de lista vazia. | `estruturas/lista_dupla.py` |
| Onde a fila e a pilha aparecem? | Fila: custódia e BFS. Pilha: custódia, desfazer de todas as fases, DFS iterativa. | `estruturas/fila.py`, `pilha.py` |
| Por que o grafo é não dirigido e em lista de adjacência? | O enigma exige voltar para pegar pista; é esparso e a busca só pede vizinhos. | `dominio/mapa.py`, `Mapa.vizinhos` |
| O caminho mais curto do desenho vale? | Não: em S2, A-H-F tem 2 arestas, mas `validar_rota` recusa no movimento 2 com "porta AUT@FH fechada (requer AUT)"; A-B-D-F e A-C-G-D-F também caem; só A-C-E-G-D-F e A-H-A-B-D-F valem (5 movimentos). | `dominio/mapa.py`, `Mapa.validar` e `validar_rota`; `tests/test_mapa_s2.py` (`test_c324`, `test_c325`) |
| Como o solver não trapaceia? | Os sucessores saem de `validar` e `aplicar`, as mesmas do modo manual; um teste confere estado por estado. | `algoritmos/busca.py`, `sucessores`; `tests/test_sessao.py` (`test_c115`) |
| Como o navegador fica sem regra de jogo? | A API chama o mesmo `validar` e `aplicar` e devolve o `estado` e os `eventos` do passo; o JavaScript só desenha o primeiro e anima os segundos. | `interface/web/api.py` (`_envelope`) e `eventos.py` |
| Por que AVL e não tabela de dispersão? | Pior caso O(log n) garantido, ordenada (responde à dominância pelo `teto`) e determinística. | `algoritmos/visitados.py`, `VisitadosAVL` |
| O que é dominância e por que não perde solução? | Mesma configuração com energia ≥ permite tudo o que a de energia menor permite (a energia só entra em `e ≥ 1`). | `VisitadosAVL.dominado`; `estruturas/avl.py`, `teto` |
| Onde o aviso `JÁ EXPLORADO` aparece? | Na partida manual, quando o novo estado é dominado por um já ocupado. | `dominio/sessao.py`, `SessaoManual._explorar` |
| O que a dica da Fase 2 faz? | BFS a partir do estado atual: 32 estados, 18 sem saída. | `dominio/fase2.py`, `Fase2.dica`; `algoritmos/busca.py`, `analisar_espaco` |
| Como o embaralhamento é reproduzível? | Fisher–Yates com semente, usando só `random()`. | `algoritmos/embaralhamento.py`, `embaralhar` |
| Quando a Fase 5 abre? | Com os selos 1 a 4; o 5 abre o Cofre. | `dominio/progresso.py`, `Progresso.fase5_liberada` e `cofre_aberto` |

## Números para ter na ponta da língua

| Item | Valor |
| --- | --- |
| Testes | 635, todos passando |
| S2: BFS e DFS (exata) | 5 e 8 movimentos; 55 e 37 estados descobertos |
| S3: BFS e DFS (exata) | 11 e 14 movimentos; 1444 e 985 descobertos |
| S3: BFS com dominância | 271 descobertos |
| AVL em S3 (BFS) | altura 13 contra 26 sem balanceamento |
| Fase 1, ordem de auditoria | Bubble 63/99, Merge 27/88, Quick 54/95 (comparações/movimentações) |
| 5 000 aleatórios | Bubble 5,7 s, Merge 33 ms, Quick 37 ms |

## Duas armadilhas na hora de responder

- Não diga que a BFS acha o **caminho de menor custo** em geral: ela acha o de menos arestas; coincide
  com o menor custo aqui porque todo movimento custa 1.
- Não diga que o Quick é O(n log n) sempre: é o esperado; o pior caso é O(n²).
