# Tarefas e testes — EP Urna Lógica (análise independente)

> Etapa 1 (análise cega). Ordem de implementação, dependências, contratos entre agentes e
> catálogo de testes com resultados esperados. Regras e números de referência: `design.md`
> (marcados **[oráculo]**, conferidos por enumeração independente). Requisitos: `requirements.md`.

## 0. Regras de trabalho para os agentes implementadores

1. Python ≥ 3.10, só biblioteca padrão; testes com `unittest` (`python -m unittest`).
2. Nenhuma estrutura exigida pode ser trocada por biblioteca (`deque`, `heapq`, `bisect`, `set`
   como conjunto de visitados etc.). `dict`/`list` nativos só como armazenamento interno ou para
   dados de cenário.
3. Toda regra de jogo vive em `dominio/` e é exposta como `validar`/`aplicar`; interface e solver
   só chamam essas funções (design §1 P1, §3.2).
4. Cada tarefa termina com: testes verdes, nenhum teste anterior quebrado, e uma nota curta
   (`docs/notas/<tarefa>.md`) com decisões e desvios. Desvio de número [oráculo] exige explicar
   qual detalhe do design foi tratado de outro jeito.
5. Registrar o uso de IAG da tarefa em `docs/uso_iag.md` (REQ-IAG-01).

## 1. Primeiro recorte recomendado — Incremento 1: "protótipo S1 de ponta a ponta"

**Objetivo:** validar o fluxo completo pedido na Etapa 4 do roteiro (§13, p. 13–14) no menor
pedaço que já exercita o núcleo do EP: estado completo, regras únicas, modo manual com
feedback, desfazer com pilha, BFS com fila própria e DFS recursiva — todos sobre o mapa do PDF.

| Inclui | Fica para depois |
|---|---|
| `Fila`, `Pilha`, `ListaDupla` com testes | AVL (visitados ficam atrás de uma interface; implementação provisória `VisitadosLista`, busca linear) |
| Cenário S1 em JSON + carga validada | S2, S3, mecanismo, cadeia (código já aceita, cenário ainda não usa) |
| `EstadoMapa`, `chave`, `validar_mov`, `aplicar`, `sucessores`, `objetivo`, `validar_rota` | Política de dominância |
| BFS e DFS recursiva com métricas e árvore de busca | Fases 1, 2, 4, 5 e menu completo |
| Sessão manual em texto: mover, desfazer, reiniciar, estado | Feedback "JÁ EXPLORADO" (precisa de `teto` da AVL) |

**Pronto quando:** T-FIL-*, T-PIL-*, T-LIS-*, T-GRA-01…06, T-S1-01…12, T-SES-01…05 e
T-INT-01 passam; uma pessoa joga S1 até F pelo terminal; `python -m urna_logica resolver s1 bfs`
imprime a rota A-B-D-F, a ordem de descoberta e as métricas da tabela §7.9 do design.

Por que este recorte: é a parte de que as Fases 3, 4 e 5 dependem; ele expõe cedo os erros mais
caros (regra duplicada entre manual e solver, estado incompleto, marcação de visitados no lugar
errado) e tem oráculo pequeno o bastante para conferir à mão (11 estados na BFS).

## 2. Plano de incrementos e dependências

```
T00 esqueleto ─▶ T01 estruturas lineares ─┬─▶ T02 mapa S1 ─▶ T03 busca ─▶ T04 sessão+CLI S1  (= Incremento 1)
                                          ├─▶ T05 AVL ───────────────┐
                                          ├─▶ T06 Fase 1 (ordenação) │
                                          └─▶ T07 Fase 2 (custódia)  │
T03 + T05 ─▶ T08 Fase 3 completa (S2, dominância, "já explorado") ◀──┘
T05 + T08 ─▶ T09 Fase 4 (quiz + rotações)
T06 + T07 + T08 ─▶ T10 Fase 5 (lotes, derivação, S3, relatório, selo 5)
T04..T10 ─▶ T11 menu RF01, selos, Resultados, Instruções ─▶ T12 teste com pessoa externa
T13 registro de IAG (contínuo)        T14 relatório técnico + roteiro de demonstração (fim)
```

Paralelizável depois de T01 (agentes diferentes, arquivos diferentes): {T02→T03→T04}, {T05},
{T06}, {T07}. Integração em T08 e T10.

| Tarefa | Entrega | Depende de | Testes de aceite | Requisitos |
|---|---|---|---|---|
| T00 | pastas da §2 do design, `__main__`, runner de testes, `dados/` | — | `python -m unittest` roda vazio | RNF-01/02 |
| T01 | `fila.py`, `pilha.py`, `lista_dupla.py`, `ErroEstruturaVazia` | T00 | T-FIL-*, T-PIL-*, T-LIS-* | REQ-F2-01…05, REQ-TST-03…05 |
| T02 | `mapa.py` (cenário, estado, chave, regras R1–R7), `cenario_s1.json`, `validar_rota` | T01 | T-GRA-01/02, T-S1-01…08 | REQ-F3-01…04, 09…11 |
| T03 | `busca.py`: BFS, DFS recursiva, DFS iterativa (opcional), `Visitados` (interface + `VisitadosLista`), `NoBusca`, métricas, impressão da árvore; algoritmos genéricos sobre o contrato `Fase`, com adaptador `ProblemaGrafo` (estado = vértice) para os testes em grafo puro | T02 | T-GRA-03…07, T-S1-09…12 | REQ-F3-05…08, REQ-F5-08/09 |
| T04 | `SessaoManual`, CLI mínima do S1 | T03 | T-SES-01…05, T-INT-01 | REQ-GER-04…06, RF02, RF11 |
| T05 | `avl.py` com `inserir`, `buscar`, `teto`, `em_ordem`, `verificar_invariantes`, `desenhar`, contadores; `VisitadosAVL` | T01 | T-AVL-*, T-S1-13 | REQ-F4-01…07, RF09 |
| T06 | `registro.py`, `embaralhamento.py`, `ordenacao.py`, `fase1.py`, `registros_fase1.csv`, benchmark | T01 | T-REGV-*, T-ORD-*, T-BEN-* | REQ-F1-*, RF03, RF04 |
| T07 | `fase2.py` (regras P2-A), `custodia_fase2.json`, telas; solver opcional | T01 (T03 p/ solver) | T-F2-* | REQ-F2-06…13 |
| T08 | `cenario_s2.json`, mecanismo, dominância, feedback JÁ EXPLORADO, trilha com `ListaDupla`, selo 3 | T03, T05 | T-S2-*, T-F4-05…07, T-F4-11, T-INT-02 | REQ-F3-03, 10, 12; RF06…08 |
| T09 | `fase4.py`, `fase4_quiz.json`, telas da AVL | T05, T08 | T-F4-01…04, 08…10 | REQ-F4-02…09 |
| T10 | `fase5.py`, `lotes_fase5.csv`, `cenario_s3.json`, relatório de encerramento, Cofre | T06, T07, T08 | T-F5-*, T-INT-03 | REQ-F5-*, RF10 |
| T11 | menu RF01, `progresso.py`, Instruções, Resultados (execuções ordenadas por Merge Sort) | T04…T10 | T-MEN-* | RF01, RF02, REQ-F5-11 |
| T12 | teste com pessoa que não programou o jogo, sem explicação oral; ajustes de texto | T11 | roteiro da §6 | REQ-GER-09, Etapa 12 |
| T13 | `docs/uso_iag.md` (≥ 5 interações) + exibição em Resultados | contínuo | revisão | RF12, REQ-IAG-* |
| T14 | relatório técnico (10 seções de §16.1) e roteiro de demonstração | T12 | checklist §19 | REQ-ENT-01 |

## 3. Contratos entre agentes

| Contrato | Assinatura mínima | Produtor → consumidores |
|---|---|---|
| Estruturas lineares | `Fila: enfileirar, desenfileirar, frente, vazia, tamanho, iterar, copia`; `Pilha: empilhar, desempilhar, topo, vazia, tamanho, iterar, copia`; `ListaDupla: inserir_inicio, inserir_fim, inserir_apos, remover_inicio, remover_fim, remover_no, buscar, primeiro, ultimo, iterar, iterar_reverso, tamanho, copia` | T01 → todos |
| AVL | `inserir(chave, valor) -> bool`, `buscar(chave) -> (valor ou None, passos)`, `teto(chave)`, `em_ordem()`, `altura()`, `verificar_invariantes() -> (bool, str)`, `desenhar() -> str`, `rotacoes: dict` | T05 → T03 (via `Visitados`), T08, T09 |
| Visitados | `contem(chave) -> bool`, `adicionar(chave, no) -> bool`, `dominado(chave) -> bool`, `tamanho()` | T03 define; T05 implementa `VisitadosAVL` |
| Fase | `estado_inicial, acoes_candidatas, validar, aplicar, objetivo, chave` (design §3.2) | T02/T06/T07/T09/T10 → T03, T04, T11 |
| Cenário de mapa (JSON) | `{id, nome, vertices:[{id,nome,descricao,pista?,mecanismo?}], arestas:[[u,v]], portas:[{aresta:[u,v], requisito}], requisitos_entrada:{v:pista}, inicio, destino, energia_inicial, requisitos_objetivo:[], cadeia:[], locais_cadeia:{}}` | T02 define; T08/T10 usam |
| Resultado da busca | `{rota: ListaDupla, acoes, sucesso, metricas, arvore: [NoBusca]}` | T03 → T04, T08, T10, T11 |
| Métricas | campos e definições do design §5.4 e §7.8 | T03/T06 → T11, T14 |

## 4. Catálogo de testes

Formato: **ID — entrada → resultado esperado**. (+) positivo, (−) negativo, (I) integração, (P) propriedade sobre muitas entradas geradas com semente fixa.

### 4.1 Fila, Pilha, Lista (T01)

- T-FIL-01 (−) fila nova: `vazia()` = verdadeiro; `desenfileirar()` e `frente()` lançam `ErroEstruturaVazia`; estado continua consistente.
- T-FIL-02 (+) `enfileirar(1)`; `frente()` = 1; `desenfileirar()` = 1; `vazia()` = verdadeiro.
- T-FIL-03 (+) enfileirar 1…5, desenfileirar tudo → 1,2,3,4,5 (FIFO); `tamanho` acompanha.
- T-FIL-04 (+) intercalar: enf 1, enf 2, desenf → 1, enf 3, desenf → 2, desenf → 3, vazia.
- T-FIL-05 (+) `copia()` independente: alterar a cópia não altera o original.
- T-PIL-01 (−) pilha nova: `desempilhar()`/`topo()` lançam `ErroEstruturaVazia`.
- T-PIL-02 (+) um elemento: empilhar 7, topo 7, desempilhar 7, vazia.
- T-PIL-03 (+) empilhar 1…5 → desempilhar 5,4,3,2,1 (LIFO); `topo` não remove.
- T-LIS-01 (+) inserir no início, no fim e após um nó do meio → `iterar` = ordem esperada; `iterar_reverso` = inversa.
- T-LIS-02 (+) remover início, meio e fim → ordem e `tamanho` corretos; `primeiro`/`ultimo` atualizados.
- T-LIS-03 (−) remover de lista vazia → `ErroEstruturaVazia`; `buscar` em vazia → nulo.
- T-LIS-04 (−) `buscar(x)` inexistente → nulo; `remover_no` de nó de outra lista → erro.
- T-LIS-05 (+) lista com 1 elemento: remover_inicio e remover_fim deixam `primeiro = ultimo = nulo`.

### 4.2 AVL (T05)

- T-AVL-01 (+) `[30,20,10]` → 1 rotação LL na chave 30; raiz 20; `em_ordem` = 10,20,30; altura 2.
- T-AVL-02 (+) `[10,20,30]` → 1 rotação RR na chave 10; raiz 20; altura 2.
- T-AVL-03 (+) `[30,10,20]` → rotação dupla LR na chave 30 (fb(30) = +2, fb(10) = −1); raiz 20; altura 2.
- T-AVL-04 (+) `[10,30,20]` → rotação dupla RL na chave 10 (fb(10) = −2, fb(30) = +1); raiz 20; altura 2.
- T-AVL-05 (+) `[10,20,30,40,50,25]` → RR(10), RR(30), RL(20); raiz 30; árvore `30(20(10,25),40(—,50))`; altura 3; `desenhar()` mostra h e fb de cada nó.
- T-AVL-06 (+) `buscar(25)` encontra em 3 passos; (−) `buscar(35)` não encontra após 2 passos; `teto(35)` = 40; `teto(51)` = nulo.
- T-AVL-07 (−) inserir 25 de novo → retorna falso; tamanho continua 6; nenhuma rotação.
- T-AVL-08 (+) propriedade: para seeds 1…50, inserir permutação aleatória de 0…n−1 (n ∈ {10, 100, 1000}) → `verificar_invariantes()` ok, `em_ordem` = 0…n−1, altura ≤ 1,4405·log₂(n+2) − 0,3277.
- T-AVL-09 (+) inserir 0…9999 em ordem crescente → altura 14.
- T-AVL-10 (+) chaves-tupla: `(3,1,0,0,4)` e `(3,0,0,0,4)` são distintas (ambas inseridas); `(3,1,0,0,4)` repetida → falso; com `(3,1,0,0,6)` inserida, `teto((3,1,0,0,5))` = `(3,1,0,0,6)` → dominado.

### 4.3 Registros e ordenação (T06)

- T-REGV-01 (+) carregar `registros_fase1.csv` → 12 registros no vetor, ids únicos.
- T-REGV-02 (−) arquivo com id repetido → carga recusada com mensagem citando o id; vetor não é parcialmente alterado.
- T-REGV-03 (−) arquivo vazio → vetor vazio; ordenar e validar não falham; `primeiro_erro` = nulo.
- T-REGV-04 (−) campo inválido (`status = "X"`, hora `25:00:00`) → linha recusada com motivo.
- T-REGV-05 (+) `embaralhar(registros, 2026)` → `VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007`; repetir dá o mesmo; seed 2027 dá outra ordem.
- T-ORD-01 (+) para cada algoritmo: vazio, 1 elemento, já ordenado, inverso, todos iguais, repetidos → resultado ordenado e conservado.
- T-ORD-02 (+) **diferencial**: para seeds 1…200 e n = seed mod 40, os três algoritmos com chave total devolvem vetores **idênticos** a uma referência independente (ordenar por inserção simples, escrita no teste).
- T-ORD-03 (+) chave de auditoria nos 12 registros (seed 2026) → Bubble, Merge e Quick: `primeiro_erro` = nulo; ordem final VR-0072, VR-0052, VR-0090, VR-0007, VR-0033, VR-0026, VR-0038, VR-0061, VR-0014, VR-0019, VR-0045, VR-0081.
- T-ORD-04 (−) mesma entrada, critério só `zona` (Merge) → `primeiro_erro` = 5; mensagem cita VR-0061 (02/014) antes de VR-0033 (02/009) e o campo `secao`.
- T-ORD-05 (−) critérios `zona,secao` → 4; `zona,timestamp` → 1; `timestamp,secao,zona` → 2.
- T-ORD-06 (+) passadas `timestamp → secao → zona` com Bubble e com Merge → sucesso (estabilidade).
- T-ORD-07 (−) passadas `timestamp → secao → zona` com Quick → `primeiro_erro` = 2; teste robusto: "existe ≥1 seed em 1…200 em que Quick falha e nenhuma em que Merge/Bubble falhem" [oráculo: Quick falhou nas 200].
- T-ORD-08 (+) estabilidade direta: registros com mesma chave e ids em ordem conhecida → Bubble e Merge preservam a ordem relativa.
- T-ORD-09 (+) contadores exatos: Bubble em entrada ordenada (n = 100) → C = 99, M = 0; inversa com chaves distintas → C = 4 950, M = 14 850; Merge n = 100 → M = 1 344 para qualquer entrada.
- T-ORD-10 (+) Quick com chave `zona` e n = 5 000 termina sem estourar recursão.
- T-BEN-01 (+) benchmark registra ambiente, n, r, mediana de tempo, C e M; tabela final ordenada por tempo com Merge Sort.

### 4.4 Fase 2 — custódia (T07)

- T-F2-01 (−) estado inicial: `ACEITAR` → recusado "E1 não é a próxima da cadeia (esperada: E2)"; `ARQUIVAR` → "E1 pertence à cadeia"; `RETIRAR` → "pilha vazia". Estruturas idênticas antes/depois.
- T-F2-02 (+) solução `GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, ARQUIVAR, RETIRAR, ACEITAR` → lista E2 ⇄ E4 ⇄ E1 ⇄ E6, arquivo E3, E5, fila e pilha vazias, Selo 2.
- T-F2-03 (+) solução alternativa trocando `ARQUIVAR(E5)` e `RETIRAR(E1)` → também vence.
- T-F2-04 (−) armadilha: `GUARDAR(E1), ACEITAR(E2), GUARDAR(E3)` → jogo continua, mas a dica (BFS) responde "sem saída"; `DESFAZER` volta para pilha [E1] e a dica responde "há solução".
- T-F2-05 (−) com pilha [E1, E2, E3] → `GUARDAR` recusado "pilha temporária cheia (capacidade 3)".
- T-F2-06 (+) `DESFAZER` três vezes após três ações → estado inicial exato (fila, pilha, lista, arquivo); `DESFAZER` com histórico vazio → "nada a desfazer" sem erro.
- T-F2-07 (+) `REINICIAR` no meio → estado inicial; selos de outras fases intactos.
- T-F2-08 (+) solver opcional (BFS, C = 3): 32 estados alcançáveis, solução mínima com 7 ações, 2 soluções mínimas, 9 estados sem ação válida, 18 sem saída.
- T-F2-09 (−) alvo trocado no JSON (ex.: `[E4, E2]`) → regras continuam funcionando com o novo alvo (prova de que não há sequência fixa no código).

### 4.5 Grafo, BFS e DFS em grafos pequenos (T02, T03)

Grafo **G5**: arestas A–B, A–C, B–C, B–D, C–E; vértice isolado Z; vizinhos em ordem alfabética.

- T-GRA-01 (−) carregar cenário com aresta repetida (A–B duas vezes) ou laço (A–A) → recusado com mensagem.
- T-GRA-02 (−) porta em aresta inexistente → recusado.
- T-GRA-03 (+) BFS em G5 a partir de A → ordem A, B, C, D, E; caminho até E = A-C-E.
- T-GRA-04 (+) DFS recursiva em G5 → ordem A, B, C, E, D; caminho até E = A-B-C-E; pais B←A, C←B, E←C, D←B.
- T-GRA-05 (−) **detector de DFS errada**: uma DFS iterativa que marca ao empilhar visita A, B, D, C, E — o teste T-GRA-04 aplicado à DFS iterativa deve falhar nessa versão e passar na que marca ao desempilhar.
- T-GRA-06 (−) destino Z (isolado) → BFS e DFS devolvem SEM_SOLUCAO após visitar A…E; nenhum laço infinito apesar do ciclo A-B-C.
- T-GRA-07 (−) grafo ponderado A–B(1), B–F(10), A–C(1), C–D(1), D–F(1): BFS devolve A-B-F (2 arestas, custo 11) enquanto A-C-D-F custa 3 → documenta que BFS não minimiza custo com pesos.

### 4.6 Protótipo S1 (T02, T03, T05)

- T-S1-01 (+) estado inicial `(A, ∅, ∅, k=0, e=6)`, chave `(0,0,0,0,6)`.
- T-S1-02 (+) `MOVER(B)` → `(B, ∅, ∅, 0, 5)`; `MOVER(D)` → `(D,{AUT},{AUT@DF,AUT@EF},0,4)` (pista coletada, portas liberadas).
- T-S1-03 (−) `MOVER(F)` a partir de A → "sem conexão".
- T-S1-04 (−) `validar_rota(A-C-E-F)` → recusada no movimento 3: "porta AUT@EF fechada (requer AUT)".
- T-S1-05 (+) `validar_rota(A-B-D-F)` e `validar_rota(A-C-D-F)` → aceitas; `A-B-D-B-D-F` também (5 mov.).
- T-S1-06 (−) `validar_rota(A-B)` → "rota termina fora do objetivo".
- T-S1-07 (−) E0 = 2: `validar_rota(A-B-D-F)` → "energia insuficiente" no movimento 3; BFS e DFS → SEM_SOLUCAO.
- T-S1-08 (+) chegada em E coleta `SEQ` sem liberar porta (S1 não tem G).
- T-S1-09 (+) BFS: rota A-B-D-F; ordem de descoberta `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)`; descobertos 11, expandidos 5, duplicados 2, max_fronteira 5.
- T-S1-10 (+) DFS recursiva: rota A-B-A-B-D-F (5 mov.); descobertos 16, expandidos 15, duplicados 5, prof_max 6; ordem começa `A6 B5 A4 B3 A2 B1 A0 D0(AUT)`.
- T-S1-11 (+) força bruta sem visitados até 6 movimentos (escrita no teste) → 13 rotas válidas; mínimas A-B-D-F e A-C-D-F; a BFS devolve uma delas e com o mesmo comprimento.
- T-S1-12 (+) toda rota devolvida por BFS/DFS passa em `validar_rota` (soundness), em S1 com E0 ∈ {3,…,8}.
- T-S1-13 (I) com `VisitadosAVL` no lugar de `VisitadosLista`: mesmas rotas e contagens de T-S1-09/10; AVL final da BFS com 11 chaves, altura 4, rotações LL 1, RR 3, LR 1, RL 0.

### 4.7 Mapa final S2 (T08)

- T-S2-01 (+) cenário tem 8 vértices, 10 arestas, ≥1 vértice de grau ≥ 3 (bifurcação) e ≥ 2 caminhos simples A→F (AHF, ABDF, ACGDF, ACEGDF).
- T-S2-02 (−) BFS no grafo puro → A-H-F; `validar_rota(A-H-F)` → recusada no mov. 2 (porta `AUT@FH`).
- T-S2-03 (−) `validar_rota(A-C-G-D-F)` → recusada no mov. 2 (porta `SEQ@CG`) — cenário de teste 1 de §7.5.
- T-S2-04 (−) `validar_rota(A-B-D-F)` → recusada no mov. 2 (porta `PAINEL@BD`) — cenário de teste 2.
- T-S2-05 (+) `validar_rota(A-C-E-G-D-F)` e `validar_rota(A-H-A-B-D-F)` → aceitas (5 mov.).
- T-S2-06 (+) E0 = 8, política exata: BFS A-C-E-G-D-F (36/21/12); DFS A-B-A-C-E-C-G-D-F (37/36/12) [descobertos/expandidos/duplicados].
- T-S2-07 (+) dominância: BFS A-C-E-G-D-F (17/12/10); DFS A-C-E-C-G-D-F (17/16/9).
- T-S2-08 (+) estados alcançáveis: E0 = 5, 6, 8, 10 → 41, 63, 130, 201 chaves; 22, 29, 39, 39 configurações.
- T-S2-09 (−) E0 = 4 → SEM_SOLUCAO (mínimo é 5).
- T-S2-10 (+) invariantes I1–I4 (design §7.4) valem em todos os estados alcançáveis com E0 = 8.

### 4.8 Estados e Fase 4 (T08, T09)

- T-F4-01 (+) S1: `(E,{SEQ},e2)` e `(E,{AUT,SEQ},e2)` → chaves diferentes; sucessores `[C]` × `[C,F]`.
- T-F4-02 (+) S2: `(H,∅,e1)` × `(H,{AUT},e1)` → chaves diferentes; sucessores `[A]` × `[A,F]`.
- T-F4-03 (+) S1: `(D,{AUT},e4)` por A-B-D e por A-C-D → mesma chave; na BFS o segundo conta como duplicado e não é expandido.
- T-F4-04 (+) coletar `AUT` e `SEQ` em ordens diferentes até a mesma posição e energia → mesma chave.
- T-F4-05 (+) manual em S2: A→B→A → feedback "JÁ EXPLORADO" (mesma configuração vista com energia 8 > 6), movimento aceito.
- T-F4-06 (−) **chave sem energia quebra a DFS**: grafo A–B, A–C, B–C, C–F, início A, destino F, E0 = 2. DFS com visitados só por `(pos,P,L,k)` → SEM_SOLUCAO; DFS com chave completa, DFS com dominância e BFS → A-C-F.
- T-F4-07 (+) sem controle de visitados, a árvore de S3 tem 1, 4, 10, 32, 91, 279, 828, 2 537, 7 691, 23 740 nós nos níveis 0…9.
- T-F4-08 (+) quiz: respostas corretas geram selo 4; resposta errada mostra as duas chaves e os movimentos válidos.
- T-F4-09 (+) identificação de rotação: em `[10,30,20]` a resposta certa é RL; resposta LL é recusada com "fb(10) = −2 e fb(30) = +1 → caso RL".
- T-F4-10 (+) relatório da Fase 4 lista altura e fb de cada nó antes e depois da rotação.
- T-F4-11 (P) **propriedades das políticas de visitados** em 400 mapas aleatórios (gerador de design §8.2, semente 12345): (a) BFS exata, BFS com dominância, DFS recursiva exata, DFS recursiva com dominância e DFS iterativa concordam sobre existir solução; (b) BFS exata e BFS com dominância devolvem rotas de mesmo comprimento, igual ao mínimo da força bruta quando E0 ≤ 8; (c) toda rota devolvida passa em `validar_rota`; (d) DFS iterativa (marca ao desempilhar, empilha ao contrário) devolve a mesma rota que a recursiva; (e) sem solução, a força bruta também não acha rota. [oráculo, gerador da análise] 307 mapas com solução, 231 conferidos por força bruta, e a DFS com chave sem energia falhou em 15 dos 307 — o contraexemplo de T-F4-06 não é caso isolado.

### 4.9 Fase 5 (T10)

- T-F5-01 (−) selecionar lote "Verídia-Norte" → recusado: "id VR-0107 repetido".
- T-F5-02 (+) lote "Verídia-Centro" ordenado pela chave de auditoria → evidências E1…E6 = VR-0107, VR-0112, VR-0103, VR-0110, VR-0101, VR-0105.
- T-F5-03 (+) cadeia derivada = `[E2, E4, E1, E6]`, locais `[J, I, K, L]`, arquivadas E3, E5.
- T-F5-04 (+) S3 com E0 = 14: BFS A-C-E-C-J-I-J-K-L-G-D-F (11 mov.; 1 146 descobertos; 867 expandidos); DFS (exata) A-B-A-B-I-J-I-A-C-E-K-L-G-D-F (14 mov.; 985 descobertos).
- T-F5-05 (+) `validar_rota(A-I-J-I-J-K-L-H-A-B-D-F)` → aceita (11 mov.).
- T-F5-06 (−) `validar_rota(A-I-J-K-L)` → "rota termina fora do objetivo"; `A-I-J-I-J-K-L-H-F` → recusada no mov. 8 (porta `AUT@FH`).
- T-F5-07 (−) entrar em F com AUT e `k < 4` → aceito, sem encerrar, mensagem "cadeia incompleta: faltam …".
- T-F5-08 (+) relatório de encerramento: todos os itens ✓ ⇒ "consistente" e Selo 5; com a custódia incompleta ⇒ "inconsistente: lista de custódia ≠ cadeia".
- T-F5-09 (+) Cofre: com selos 1–5 abre; com 4 selos lista o faltante.
- T-F5-10 (+) tabela BFS × DFS de S2 e S3 ordenada por `expandidos` (Merge Sort) — REQ-F5-11.

### 4.10 Sessão manual e integração (T04, T08, T10, T11)

- T-SES-01 (−) jogada inválida (porta fechada) → BLOQUEADO com motivo; estado e histórico inalterados.
- T-SES-02 (+) três movimentos + três `desfazer` → estado inicial e trilha vazia (`remover_fim` na `ListaDupla`).
- T-SES-03 (−) `desfazer` sem histórico → "nada a desfazer".
- T-SES-04 (+) `reiniciar` → estado inicial da fase; progresso das outras fases preservado.
- T-SES-05 (+) chegar a F com AUT em S1 → OBJETIVO; novas ações recusadas ("fase concluída").
- T-INT-01 (I) **mesmas regras**: para todo estado alcançável de S1, o conjunto de ações aceitas pela sessão manual (testando todas as candidatas) = conjunto de ações de `sucessores`.
- T-INT-02 (I) jogar S2 manualmente pela rota A-H-A-B-D-F e resolver com BFS: ambas passam em `validar_rota`; selo 3 só pela partida manual.
- T-INT-03 (I) Fase 5 completa por script de comandos (lote → ordenação → custódia → rota) → relatório "consistente".
- T-MEN-01 (+) menu mostra Jogar, Resolver, Instruções, Resultados, Sair; opção inválida → mensagem e menu de novo.

## 5. Testes que podem dar falsa impressão de corretude (evitar)

| Armadilha | Por que engana | Teste que discrimina |
|---|---|---|
| Ordenar só dados com chaves distintas | não revela instabilidade | T-ORD-06/07/08 |
| Comparar os três algoritmos só com chave parcial | Quick pode empatar diferente e o teste "falhar certo" ou ser afrouxado | T-ORD-02 com chave total |
| Testar só "está ordenado" | não pega perda/duplicação de registros | T-ORD-01 (conservação) |
| BFS/DFS testadas só em árvore ou em grafo onde as ordens coincidem | marcação de visitados errada passa despercebida (em S1 a DFS iterativa errada e a certa coincidem) | G5: T-GRA-03/04/05 |
| Verificar só "achou uma rota" | rota inválida devolvida pelo solver passaria | T-S1-12 (`validar_rota` em toda saída) |
| AVL testada só com inserções crescentes | exercita só RR | T-AVL-01…05, 08 |
| AVL testada só pelo `em_ordem` | ordem certa com fb errado passa | `verificar_invariantes` (T-AVL-08) |
| Chave de estado testada só com estados diferentes | não prova que equivalentes colidem | T-F4-03/04 |
| Solver testado só com energia folgada | não revela chave sem energia | T-F4-06, T-S1-07, T-S2-09 |
| Solver testado só nos três cenários do jogo | poucos mapas não exercitam combinações de portas, pistas e energia | T-F4-11 (propriedades em 400 mapas aleatórios) |
| Fase 2 testada só pela solução conhecida | sequência fixa embutida passaria | T-F2-04, T-F2-08, T-F2-09 |
| Medir tempo uma vez | ruído domina | T-BEN-01 (mediana, ambiente) |

## 6. Demonstração e teste com pessoa externa (T12)

Roteiro mínimo (≈ 10 min): menu → Instruções da Fase 3 → jogar S2 errando de propósito (A-H-F
bloqueado; A-B-D bloqueado; A-C-G bloqueado) → desfazer → concluir pela rota da BFS ou do
mecanismo → Resolver S2 com BFS e DFS lado a lado (ordem, árvore, métricas) → Fase 4 parte A →
Resultados. A pessoa externa recebe só a tela de Instruções; registrar onde travou e o tempo de
cada fase.

## 7. Bônus candidatos (depois de tudo verde)

Geração procedural de mapas com seed + verificador de solução (reusa BFS); níveis de
dificuldade (S1 → S2 → S3); heurística A* com distância em arestas, comparada a BFS/DFS;
editor de fases em JSON validado pela carga; fila de prioridade para alertas.
