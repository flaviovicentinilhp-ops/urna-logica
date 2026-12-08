# Tarefas e testes — EP Urna Lógica (síntese final)

> Ordem de implementação, dependências, entregas entre agentes e catálogo de testes com resultados
> esperados. Regras e números de referência: `design.md` (marcados **[oráculo]**, conferidos por
> enumeração independente; scripts em `outputs/oraculo/`). Requisitos: `requirements.md`. Origem
> de cada mudança em relação às duas análises: `comparacao.md`. Interface web (DEC-24…27):
> `design.md` §11.4–11.6 e `identidade-visual.md`.

## 0. Regras de trabalho para os agentes implementadores

1. Python ≥ 3.10, só biblioteca padrão; testes com `unittest` (`python -m unittest`).
2. Nenhuma estrutura exigida pode ser trocada por biblioteca (`deque`, `heapq`, `bisect`, `set`
   como conjunto de visitados etc.). `dict`/`list` nativos só como armazenamento interno ou para
   dados de cenário.
3. Toda regra de jogo vive em `dominio/` e é exposta como `validar`/`aplicar`/`desfazer`; interface
   e solver só chamam essas funções (design §1 P1, §3.2).
4. Cada tarefa termina com: testes verdes, nenhum teste anterior quebrado, e uma nota curta
   (`docs/notas/<tarefa>.md`) com decisões e desvios. Desvio de número [oráculo] exige explicar
   qual detalhe do design foi tratado de outro jeito.
5. Registrar o uso de IAG da tarefa em `docs/uso_iag.md` (REQ-IAG-01).
6. Reprodutibilidade (DEC-21): sorteios só com `random()`; nunca sortear a partir de `set` ou
   `dict` sem ordenar antes; vizinhos e ações candidatas em ordem fixa.
7. Ao comparar com o oráculo, conferir primeiro a rota e o conjunto de estados alcançáveis; depois
   as contagens (design §14, item 1). Os scripts de `outputs/oraculo/` recalculam esses números,
   mas usam `deque`, `dict` e `set` nativos: servem para conferir, não como modelo de código
   (regra 2).
8. A interface web (DEC-24…27) só desenha o `estado` e anima os `eventos` que a API devolve:
   nenhuma regra, estrutura, contagem ou ordenação em JavaScript. Sem build, sem dependências,
   sem CDN e sem fonte baixada; tokens e ícones vêm de `outputs/identidade/` e as regras visuais,
   de `identidade-visual.md`. Tela nenhuma é aprovada com a suíte do núcleo vermelha.

## 1. Primeiro recorte recomendado — Incremento 1: "S0 e S1 de ponta a ponta"

**Objetivo:** validar o fluxo da Etapa 4 do roteiro (§13, p. 13–14) no menor pedaço que já
exercita o núcleo do EP: estado completo, regras únicas, modo manual com feedback e desfazer, BFS
com fila própria e DFS recursiva. Começa pelo mapa mínimo S0 (ideia da análise anterior), que
exige voltar a B depois de D e reprova a marcação de visitados só por vértice; segue para o
protótipo S1 do PDF.

| Inclui | Fica para depois |
|---|---|
| `Fila` (com `devolver_frente`), `Pilha`, `ListaDupla` com testes | AVL (visitados ficam atrás de uma interface; implementação provisória `VisitadosLista`, busca linear) |
| Cenários S0 e S1 em JSON + carga validada | S2, S3, mecanismo, cadeia (código já aceita, cenário ainda não usa) |
| `EstadoMapa`, `chave`, `validar_mov`, `aplicar`, `sucessores`, `objetivo`, `validar_rota` | Política de dominância e feedback "JÁ EXPLORADO" (precisam de `teto` da AVL) |
| BFS (teste ao retirar) e DFS recursiva, com métricas, ordem de visita e árvore de busca | Fases 1, 2, 4, 5 e menu completo |
| Sessão manual em texto: mover, desfazer, reiniciar, estado | Progresso salvo, selos |

**Pronto quando:** T-FIL-*, T-PIL-*, T-LIS-*, T-GRA-01…06, T-GRA-08, T-MAP-01…03, T-S0-01…05,
T-S1-01…12, T-SES-01…05 e T-INT-01 passam; uma pessoa joga S0 e S1 até F pelo terminal;
`python -m urna_logica resolver s0 bfs` imprime a rota A-B-D-B-F, a ordem de visita e
10/10/9/1 (descobertos/visitados/expandidos/duplicados); `resolver s1 bfs` imprime A-B-D-F e
17/11/10/7 (design §7.9).

Por que este recorte: é a parte de que as Fases 3, 4 e 5 dependem; ele expõe cedo os erros mais
caros (regra duplicada entre manual e solver, estado incompleto, marcação de visitados no lugar
errado, contagem de "visitados" confundida com "descobertos") e tem oráculo pequeno o bastante
para conferir à mão (10 estados em S0, 11 visitas em S1).

**Incremento 2 — a primeira fatia web:** com o Incremento 1 pronto e a casca de T16, S0 e S1 no
navegador. A pessoa joga S0 e S1 pela web, com feedback e desfazer, e `Resolver` mostra a BFS de
S1 animada pelos eventos: ondas, árvore e placar 17/11/10/7. Pronto quando T-WEB-01, T-WEB-03,
T-WEB-05, T-WEB-09 e T-WEB-10 passam e as capturas das telas de S1 são aprovadas (T-WEB-11).

## 2. Plano de incrementos e dependências

```
T00 esqueleto ─▶ T01 estruturas lineares ─┬─▶ T02 mapa S0+S1 ─▶ T03 busca ─▶ T04 sessão+CLI S0/S1  (= Incremento 1)
                                          ├─▶ T05 AVL ───────────────┐
                                          ├─▶ T06 Fase 1 (ordenação) │
                                          └─▶ T07 Fase 2 (custódia)  │
T03 + T05 ─▶ T08 Fase 3 completa (S2, dominância, "já explorado") ◀──┘
T05 + T08 ─▶ T09 Fase 4 (quiz + rotações)
T06 + T07 + T08 ─▶ T10 Fase 5 (lotes, derivação, S3, relatório, selo 5)
T04..T10 ─▶ T11 menu RF01, selos, progresso salvo, Resultados, Instruções
T00 ─▶ T16 casca web (tokens, componentes, menu, selos, modo projetor; dados de exemplo no formato da API)
T04 ─▶ T15 servidor local + API + eventos (S0/S1 primeiro; cresce com cada fase)
T15 + T16 + tarefa de domínio da fase ─▶ T17 tela animada da fase (Fase 3 com S0/S1 = Incremento 2)
T11 + T17 ─▶ T18 jogabilidade web por agente, só com as Instruções ─▶ T12 teste com pessoa externa
T13 registro de IAG (contínuo)        T14 relatório técnico + roteiro de demonstração (fim)
```

Paralelizável depois de T01 (agentes diferentes, arquivos diferentes): {T02→T03→T04}, {T05},
{T06}, {T07}. Integração em T08 e T10. T16 roda em paralelo desde T00 (só
`interface/web/static/`); cada tela de T17 espera só T15, T16 e a tarefa de domínio da fase.

| Tarefa | Entrega | Depende de | Testes de aceite | Requisitos |
|---|---|---|---|---|
| T00 | pastas da §2 do design, `__main__`, runner de testes, `dados/` | — | `python -m unittest` roda vazio | RNF-01/02 |
| T01 | `fila.py` (com `devolver_frente`), `pilha.py`, `lista_dupla.py`, `ErroEstruturaVazia` | T00 | T-FIL-*, T-PIL-*, T-LIS-* | REQ-F2-01…05, REQ-TST-03…05 |
| T02 | `mapa.py` (cenário, estado, chave, regras R1–R7), `cenario_s0.json`, `cenario_s1.json`, `validar_rota` | T01 | T-GRA-01/02, T-MAP-01…03, T-S0-01/02, T-S1-01…08 | REQ-F3-01…04, 09…11 |
| T03 | `busca.py`: BFS (teste ao retirar), DFS recursiva, DFS iterativa (opcional), `Visitados` (interface + `VisitadosLista`), `NoBusca`, métricas, ordem de visita e de descoberta, impressão da árvore; algoritmos genéricos sobre o contrato `Fase`, com adaptador `ProblemaGrafo` (estado = vértice; aceita arcos dirigidos só para teste) | T02 | T-GRA-03…08, T-S0-03…05, T-S1-09…12 | REQ-F3-05…08, REQ-F5-08/09 |
| T04 | `SessaoManual` (desfazer com pilha de estados anteriores), CLI mínima de S0 e S1 | T03 | T-SES-01…05, T-INT-01 | REQ-GER-04…06, RF02, RF11 |
| T05 | `avl.py` com `inserir`, `buscar`, `teto`, `em_ordem`, `verificar_invariantes`, `desenhar`, contadores por caso e primitivos; `VisitadosAVL` | T01 | T-AVL-*, T-S0-07, T-S1-13 | REQ-F4-01…07, RF09 |
| T06 | `registro.py`, `embaralhamento.py`, `ordenacao.py`, `fase1.py`, `registros_fase1.csv`, `gerar_registros`, benchmark | T01 | T-REGV-*, T-ORD-*, T-BEN-* | REQ-F1-*, RF03, RF04 |
| T07 | `fase2.py` (regras do design §6.1, desfazer por operação inversa §6.2), `custodia_fase2.json`, telas; solver opcional | T01 (T03 p/ solver) | T-F2-* | REQ-F2-06…13 |
| T08 | `cenario_s2.json`, mecanismo, dominância, feedback JÁ EXPLORADO, trilha com `ListaDupla`, selo 3 | T03, T05 | T-S0-06, T-S1-14, T-S2-*, T-F4-05…07, T-F4-11, T-INT-02 | REQ-F3-03, 10, 12; RF06…08 |
| T09 | `fase4.py`, `fase4_quiz.json`, telas da AVL | T05, T08 | T-F4-01…04, 08…10, 12 | REQ-F4-02…09 |
| T10 | `fase5.py`, `lotes_fase5.csv`, `cenario_s3.json`, confirmação de custódia, relatório de encerramento, Cofre | T06, T07, T08 | T-F5-*, T-INT-03 | REQ-F5-*, RF10 |
| T11 | menu RF01, `progresso.py` (selos, trava da Fase 5, salvar/carregar), Instruções, Resultados (execuções ordenadas por Merge Sort) | T04…T10 | T-MEN-*, T-F5-14 | RF01, RF02, REQ-F5-11 |
| T12 | teste com pessoa que não programou o jogo, na interface web, sem explicação oral; ajustes de texto | T11, T18 | roteiro da §6 | REQ-GER-09, Etapa 12 |
| T13 | `docs/uso_iag.md` (≥ 5 interações; primeiras entradas: as duas análises que geraram este contexto) + exibição em Resultados | contínuo | revisão | RF12, REQ-IAG-* |
| T14 | relatório técnico (10 seções de §16.1) e roteiro de demonstração | T12 | checklist §19 | REQ-ENT-01 |
| T15 | `interface/web/servidor.py`, `api.py` e `eventos.py`; observador `ao_evento` em ordenação, busca, AVL, custódia e mapa; rotas de S0 e S1 primeiro, depois as das outras fases | T04 (e, para as rotas de cada fase, a tarefa de domínio dela) | T-WEB-01…10 | DEC-24, DEC-25, REQ-TST-10 |
| T16 | casca web: `index.html`, `tokens.css`, ícones, palco escalado, componentes (manchete, placar, selos, botões, abas, callout), menu RF01, modo projetor e rotas reproduzíveis; dados de exemplo no formato da API até T15 existir | T00 | T-WEB-10…12 | DEC-26, RF01, REQ-GER-09 |
| T17 | as telas animadas de cada fase e as de Resolver, Resultados, Instruções e Cofre (`identidade-visual.md`, seção 9) | T15, T16 e a tarefa de domínio da tela (T04, T06…T11) | T-WEB-11, T-WEB-12; testes da fase pela API | DEC-27, REQ-GER-02, REQ-F2-08, REQ-F3-06, REQ-F5-09 |
| T18 | jogabilidade: um agente que não leu o código joga cada fase pela web só com a tela de Instruções e registra onde travou; ajustes de texto | T11, T17 | relatório de jogabilidade; T-WEB-11 sem regressão | REQ-GER-04, REQ-GER-09 |

## 3. Entregas entre agentes e contratos

Uma entrega só é aceita com os testes de aceite da tarefa verdes **no repositório do consumidor**
(o consumidor roda a suíte inteira antes de integrar) e com a nota da regra 4.

| Contrato | Assinatura mínima | Produtor → consumidores |
|---|---|---|
| Estruturas lineares | `Fila: enfileirar, desenfileirar, frente, vazia, tamanho, iterar, copia` e a operação interna `devolver_frente` (só para o desfazer da Fase 2); `Pilha: empilhar, desempilhar, topo, vazia, tamanho, iterar, copia`; `ListaDupla: inserir_inicio, inserir_fim, inserir_apos, remover_inicio, remover_fim, remover_no, buscar, primeiro, ultimo, iterar, iterar_reverso, tamanho, copia` | T01 → todos |
| AVL | `inserir(chave, valor) -> bool`, `buscar(chave) -> (valor ou None, passos)`, `teto(chave)`, `em_ordem()`, `altura()`, `verificar_invariantes() -> (bool, str)`, `desenhar() -> str`, `rotacoes: dict` (LL, RR, LR, RL), `rotacoes_primitivas: int` (dupla = 2) | T05 → T03 (via `Visitados`), T08, T09 |
| Visitados | `contem(chave) -> bool`, `adicionar(chave, no) -> bool`, `dominado(chave) -> bool`, `tamanho()`; trocar `VisitadosLista` por `VisitadosAVL` não muda rota nem contagem (T-S1-13) | T03 define; T05 implementa `VisitadosAVL` |
| Fase | `estado_inicial, acoes_candidatas, validar, aplicar -> (estado, registro_desfazer), desfazer(estado, registro), objetivo, chave` (design §3.2) | T02/T06/T07/T09/T10 → T03, T04, T11 |
| Cenário de mapa (JSON) | `{id, nome, vertices:[{id,nome,descricao,pista?,mecanismo?}], arestas:[[u,v]], portas:[{aresta:[u,v], requisito}], requisitos_entrada:{v:pista}, inicio, destino, energia_inicial, requisitos_objetivo:[], cadeia:[], locais_cadeia:{}}` | T02 define; T08/T10 usam |
| Resultado da busca | `{sucesso, rota: ListaDupla, acoes, metricas, ordem_visita, ordem_descoberta, arvore: [NoBusca]}` | T03 → T04, T08, T10, T11 |
| Métricas | busca: `descobertos, visitados, expandidos, duplicados, max_fronteira, prof_max, comprimento, energia_gasta, tempo_ms, altura_avl, rotacoes, rotacoes_primitivas`; ordenação: `comparacoes, movimentacoes` (definições do design §5.4 e §7.8) | T03/T05/T06 → T11, T14 |
| Ordenação | `ordenar(v, criterio, algoritmo, contadores)`, `primeiro_erro(v, criterio)`, `conservado(original, v)`, `merge_sort` reutilizável para tabelas e relatórios | T06 → T10, T11 |
| Custódia | regras parametrizadas pelo alvo (sem sequência fixa; T-F2-09); `confirmacao() -> (id_lote, evidencias, alvo, lista_final)` | T07 → T10 |
| Progresso | `selos`, `conceder(i)`, `fase5_liberada()` (selos 1–4), `cofre_aberto()` (selos 1–5), `salvar(caminho)`, `carregar(caminho)` | T11 → T04…T10 |
| API web (JSON) | rotas e corpos do design §11.4; resposta `{ok, motivo, resultado, aviso, estado, saidas, eventos, selos}`; recusa do domínio volta 200 com `ok: false` | T15 → T16, T17, T18 |
| Eventos | `ao_evento(evento)` opcional nos algoritmos, estruturas e fases; tipos e invariantes do design §11.5; sem observador, os mesmos contadores e resultados | T02, T03, T05, T06, T07 → T15 → T17 |

## 4. Catálogo de testes

Formato: **ID — entrada → resultado esperado**. (+) positivo, (−) negativo, (I) integração,
(P) propriedade sobre muitas entradas geradas com semente fixa, (V) verificação com roteiro
sobre capturas e uso (§4.12). Números com contagem seguem as
definições do design §5.4 e §7.8.

### 4.1 Fila, Pilha, Lista (T01)

- T-FIL-01 (−) fila nova: `vazia()` = verdadeiro; `desenfileirar()` e `frente()` lançam `ErroEstruturaVazia`; estado continua consistente.
- T-FIL-02 (+) `enfileirar(1)`; `frente()` = 1; `desenfileirar()` = 1; `vazia()` = verdadeiro.
- T-FIL-03 (+) enfileirar 1…5, desenfileirar tudo → 1,2,3,4,5 (FIFO); `tamanho` acompanha.
- T-FIL-04 (+) intercalar: enf 1, enf 2, desenf → 1, enf 3, desenf → 2, desenf → 3, vazia; reusar a fila depois de esvaziar.
- T-FIL-05 (+) `copia()` independente: alterar a cópia não altera o original.
- T-FIL-06 (+) `devolver_frente`: fila [2, 3] → `devolver_frente(1)` → desenfileirar dá 1, 2, 3; em fila vazia, `devolver_frente(9)` deixa `frente()` = 9, tamanho 1 e o invariante `inicio = fim` válido; enfileirar 10 depois dá 9, 10.
- T-PIL-01 (−) pilha nova: `desempilhar()`/`topo()` lançam `ErroEstruturaVazia`.
- T-PIL-02 (+) um elemento: empilhar 7, topo 7, desempilhar 7, vazia.
- T-PIL-03 (+) empilhar 1…5 → desempilhar 5,4,3,2,1 (LIFO); `topo` não remove.
- T-LIS-01 (+) inserir no início, no fim e após um nó do meio → `iterar` = ordem esperada; `iterar_reverso` = inversa.
- T-LIS-02 (+) remover início, meio e fim → ordem e `tamanho` corretos; `primeiro`/`ultimo` atualizados.
- T-LIS-03 (−) remover de lista vazia → `ErroEstruturaVazia`; `buscar` em vazia → nulo.
- T-LIS-04 (−) `buscar(x)` inexistente → nulo; `remover_no` de nó de outra lista → erro.
- T-LIS-05 (+) lista com 1 elemento: remover_inicio e remover_fim deixam `primeiro = ultimo = nulo`.

### 4.2 AVL (T05)

- T-AVL-01 (+) `[30,20,10]` → 1 rotação LL na chave 30; raiz 20; `em_ordem` = 10,20,30; altura 2; primitivas 1.
- T-AVL-02 (+) `[10,20,30]` → 1 rotação RR na chave 10; raiz 20; altura 2; primitivas 1.
- T-AVL-03 (+) `[30,10,20]` → rotação dupla LR na chave 30 (fb(30) = +2, fb(10) = −1); raiz 20; altura 2; primitivas 2.
- T-AVL-04 (+) `[10,30,20]` → rotação dupla RL na chave 10 (fb(10) = −2, fb(30) = +1); raiz 20; altura 2; primitivas 2.
- T-AVL-05 (+) `[10,20,30,40,50,25]` → RR(10), RR(30), RL(20); raiz 30; árvore `30(20(10,25),40(—,50))`; altura 3; primitivas 4; `desenhar()` mostra h e fb de cada nó.
- T-AVL-06 (+) `buscar(25)` encontra em 3 passos; (−) `buscar(35)` não encontra após 2 passos; `teto(35)` = 40; `teto(51)` = nulo.
- T-AVL-07 (−) inserir 25 de novo → retorna falso; tamanho continua 6; nenhuma rotação; valor associado inalterado.
- T-AVL-08 (+) propriedade: para seeds 1…50, inserir permutação aleatória de 0…n−1 (n ∈ {10, 100, 1000}) → `verificar_invariantes()` ok, `em_ordem` = 0…n−1, altura ≤ 1,4405·log₂(n+2) − 0,3277.
- T-AVL-09 (+) inserir 0…9999 em ordem crescente → altura 14.
- T-AVL-10 (+) chaves-tupla: `(3,1,0,0,4)` e `(3,0,0,0,4)` são distintas (ambas inseridas); `(3,1,0,0,4)` repetida → falso; com `(3,1,0,0,6)` inserida, `teto((3,1,0,0,5))` = `(3,1,0,0,6)` → dominado.

### 4.3 Registros e ordenação (T06)

- T-REGV-01 (+) carregar `registros_fase1.csv` → 12 registros no vetor, ids únicos.
- T-REGV-02 (−) arquivo com id repetido → carga recusada com mensagem citando o id; vetor não é parcialmente alterado.
- T-REGV-03 (−) arquivo vazio → vetor vazio; ordenar e validar não falham; `primeiro_erro` = nulo.
- T-REGV-04 (−) campo inválido (`status = "X"`, hora `25:00:00`, zona sem zero à esquerda) → linha recusada com motivo.
- T-REGV-05 (+) `embaralhar(registros, 2026)` → `VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007`; repetir dá o mesmo; seed 2027 dá outra ordem.
- T-REGV-06 (+) só `random()` (DEC-21): com um gerador falso que oferece apenas `random()` (qualquer outro método lança erro), `embaralhar` e `gerar_registros` funcionam; `gerar_registros(3, 1)` com o `Random` real → `VR-0001 01 014 OPC-3 18:15:20 CONFERIDO`, `VR-0002 03 031 OPC-4 17:50:20 PENDENTE`, `VR-0003 02 023 OPC-1 17:56:50 PENDENTE`.
- T-ORD-01 (+) para cada algoritmo: vazio, 1 elemento, já ordenado, inverso, todos iguais, repetidos → resultado ordenado e conservado.
- T-ORD-02 (+) **diferencial**: para seeds 1…200 e n = seed mod 40, os três algoritmos com chave total devolvem vetores **idênticos** a uma referência independente (ordenar por inserção simples, escrita no teste).
- T-ORD-03 (+) chave de auditoria nos 12 registros (seed 2026) → Bubble, Merge e Quick: `primeiro_erro` = nulo; ordem final VR-0072, VR-0052, VR-0090, VR-0007, VR-0033, VR-0026, VR-0038, VR-0061, VR-0014, VR-0019, VR-0045, VR-0081.
- T-ORD-04 (−) mesma entrada, critério só `zona` (Merge) → `primeiro_erro` = 5; mensagem cita VR-0061 (02/014) antes de VR-0033 (02/009) e o campo `secao`.
- T-ORD-05 (−) critérios `secao` → 1; `timestamp` → 1; `zona,secao` → 4; `zona,timestamp` → 1; `timestamp,secao,zona` → 2.
- T-ORD-06 (+) passadas `timestamp → secao → zona` com Bubble e com Merge → sucesso (estabilidade).
- T-ORD-07 (−) passadas `timestamp → secao → zona` com Quick (pivô central) → `primeiro_erro` = 5 (VR-0061 antes de VR-0033); passadas na ordem errada `zona → secao → timestamp` com Merge → 2. Teste robusto: em 200 sementes (1…200, n = 16, `gerar_registros`) as passadas com Quick falham em 200 e com Bubble/Merge em 0 [oráculo].
- T-ORD-08 (+) estabilidade direta: registros com mesma chave e ids em ordem conhecida → Bubble e Merge preservam a ordem relativa.
- T-ORD-09 (+) contadores exatos (DEC-19): Bubble em entrada ordenada (n = 100) → C = 99, M = 0; inversa com chaves distintas → C = 4 950, M = 14 850; Merge → M = 1 344 (n = 100), 19 952 (n = 1 000), 43 904 (n = 2 000) para qualquer entrada; 12 registros com a chave de auditoria (seed 2026): Bubble C = 63, M = 99; Merge C = 27, M = 88; Quick C = 54, M = 95.
- T-ORD-10 (+) Quick com chave `zona` sobre `embaralhar(gerar_registros(5000, 3), 3)` termina sem estourar recursão: C = 10 057, M = 15 171; Merge na mesma entrada: C = 48 469, M = 123 616.
- T-ORD-11 (+) casos manuais da análise anterior (ids no formato do jogo): `VR-0004(02,001,08:00:00)`, `VR-0003(01,002,08:00:00)`, `VR-0002(01,001,09:00:00)`, `VR-0001(01,001,08:00:00)` → antes de ordenar `primeiro_erro` = 0 (par VR-0004, VR-0003); depois, ordem de auditoria VR-0001, VR-0002, VR-0003, VR-0004 nos três algoritmos. Acrescentar `VR-0005(01,001,08:00:00)`: com a chave de auditoria VR-0001/VR-0005 empatam e podem sair em qualquer ordem (o teste aceita as duas); com a chave total, VR-0001 antes de VR-0005; conservação conferida por id.
- T-ORD-12 (+) contagens pequenas (DEC-19): `[2,1]` → Bubble C = 1, M = 3; Merge C = 1, M = 4; Quick C = 2, M = 4 (cópia do pivô + uma troca). Cinco chaves iguais → Bubble C = 4, M = 0; Quick C = 5, M = 1; Merge C = 7, M = 24. Um elemento e vetor vazio → 0 e 0 nos três.
- T-BEN-01 (+) benchmark registra ambiente, n, r, mediana de tempo, C e M; tabela final ordenada por tempo com Merge Sort.

### 4.4 Fase 2 — custódia (T07)

- T-F2-01 (−) estado inicial: `ACEITAR` → recusado "E1 não é a próxima da cadeia (esperada: E2)"; `ARQUIVAR` → "E1 pertence à cadeia"; `RETIRAR` → "pilha vazia". Estruturas e histórico idênticos antes/depois.
- T-F2-02 (+) solução `GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, ARQUIVAR, RETIRAR, ACEITAR` → lista E2 ⇄ E4 ⇄ E1 ⇄ E6, arquivo E3, E5, fila e pilha vazias, Selo 2.
- T-F2-03 (+) solução alternativa trocando `ARQUIVAR(E5)` e `RETIRAR(E1)` (traço de referência da análise anterior) → também vence.
- T-F2-04 (−) armadilha: `GUARDAR(E1), ACEITAR(E2), GUARDAR(E3)` → pilha [E1, E3]; `RETIRAR` recusado "topo E3 não é a esperada (E4)"; o jogo continua, mas a dica (BFS) responde "sem saída"; `DESFAZER` volta para pilha [E1] e a dica responde "há solução".
- T-F2-05 (−) com pilha [E1, E2, E3] → `GUARDAR` recusado "pilha temporária cheia (capacidade 3)".
- T-F2-06 (+) `DESFAZER` três vezes após `GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3)` → estado inicial exato (fila E1…E6; pilha, lista, arquivo e histórico vazios); os dois primeiros desfazer usam `remover_fim` (arquivo, depois custódia) e os três usam `devolver_frente`; `DESFAZER` com histórico vazio → "nada a desfazer" sem erro.
- T-F2-07 (+) `REINICIAR` no meio → estado inicial; selos de outras fases intactos.
- T-F2-08 (+) solver opcional (BFS, C = 3): 32 estados alcançáveis, solução mínima com 7 ações, 2 soluções mínimas, 9 estados sem ação válida, 18 sem saída.
- T-F2-09 (−) alvo trocado no JSON (ex.: `[E4, E2]`) → regras continuam funcionando com o novo alvo (prova de que não há sequência fixa no código).
- T-F2-10 (−) `GUARDAR(E1)` e `DESFAZER` → fila exatamente E1, E2, E3, E4, E5, E6 (pega a implementação que devolve ao **fim** da fila; caso da análise anterior).
- T-F2-11 (P) por enumeração dos estados alcançáveis (C = 3): em cada um dos 40 pares (estado, ação válida), aplicar e desfazer reproduz fila, pilha, lista, arquivo e histórico; toda ação recusada deixa tudo intacto, inclusive o histórico.
- T-F2-12 (+) partida com desfazer: `GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR` → `DESFAZER` (fila [E5, E6], arquivo [E3]) → `DESFAZER` (pilha [E1], custódia [E2, E4]) → `RETIRAR, ARQUIVAR, ACEITAR` → vitória; contadores: 8 inserções e 2 remoções nas listas (custódia e arquivo), 1 devolução à frente da fila.

### 4.5 Grafo, BFS e DFS em grafos pequenos (T02, T03)

Grafo **G5**: arestas A–B, A–C, B–C, B–D, C–E; vértice isolado Z; vizinhos em ordem alfabética.

- T-GRA-01 (−) carregar cenário com aresta repetida (A–B duas vezes) ou laço (A–A) → recusado com mensagem.
- T-GRA-02 (−) porta em aresta inexistente → recusado.
- T-GRA-03 (+) BFS em G5 a partir de A, destino E → ordem de visita A, B, C, D, E; caminho A-C-E.
- T-GRA-04 (+) DFS recursiva em G5 → ordem A, B, C, E, D; caminho até E = A-B-C-E; pais B←A, C←B, E←C, D←B.
- T-GRA-05 (−) **detector de DFS errada**: uma DFS iterativa que marca ao empilhar visita A, B, D, C, E — o teste T-GRA-04 aplicado à DFS iterativa deve falhar nessa versão e passar na que marca ao desempilhar.
- T-GRA-06 (−) destino Z (isolado) → BFS e DFS devolvem SEM_SOLUCAO após visitar A…E; nenhum laço infinito apesar do ciclo A-B-C.
- T-GRA-07 (−) grafo ponderado A–B(1), B–F(10), A–C(1), C–D(1), D–F(1): BFS devolve A-B-F (2 arestas, custo 11) enquanto A-C-D-F custa 3 → documenta que BFS não minimiza custo com pesos.
- T-GRA-08 (+) diamante dirigido (análise anterior) pelo `ProblemaGrafo`: arcos A→B, A→C, B→D, C→D (B antes de C), destino isolado Z → BFS visita A, B, C, D; DFS visita A, B, D, C; D é descoberto uma vez, com pai B, e há 1 duplicado; com destino D, caminho A-B-D.

### 4.6 Motor do mapa e S0 (T02, T03, T05, T08)

- T-MAP-01 (−) pista atrás da porta que a exige: arestas A–B; pista de B = `AUT`; entrada em B exige `AUT`; E0 = 3 → `MOVER(B)` recusado "porta AUT@AB fechada (requer AUT)"; estado `(A, ∅, ∅, 0, 3)` e histórico intactos; BFS e DFS → SEM_SOLUCAO (R1 valida só com o estado de origem).
- T-MAP-02 (−) S1 com E0 = 1: `MOVER(B)` aceito → `(B, ∅, ∅, 0, 0)`; `MOVER(D)` (aresta livre) recusado "energia insuficiente"; o histórico mantém A→B.
- T-MAP-03 (−) toda recusa de T-S0-02, T-S1-04, T-S2-02…04 e T-MAP-01 também falta em `sucessores` do estado correspondente (a recusa vem do motor e do gerador de sucessores, que é derivado dele).
- T-S0-01 (+) carga de S0: 4 vértices, 3 arestas, portas `['AUT@BF']`; estado inicial `(A, ∅, ∅, 0, 4)`, chave `(0,0,0,0,4)`.
- T-S0-02 (−) `validar_rota(A-B-F)` → recusada no movimento 2: "porta AUT@BF fechada (requer AUT)".
- T-S0-03 (+) E0 = 4, política exata: BFS e DFS → A-B-D-B-F (4 mov.). BFS: 10/10/9/1 (descobertos/visitados/expandidos/duplicados), max_fronteira 4, ordem de visita `(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)`. DFS: 10/10/9/1, prof_max 4, ordem `A4 B3 A2 B1 A0 D0(AUT) D2(AUT) B1(AUT) A0(AUT) F0(AUT)`.
- T-S0-04 (−) E0 = 3 → BFS e DFS SEM_SOLUCAO, cada uma com 6 descobertos, 6 visitados, 0 duplicados.
- T-S0-05 (−) **detector de marcação por vértice**: BFS com visitados só pela posição (versão errada, escrita no teste) → SEM_SOLUCAO em S0 com E0 = 4 (descarta a segunda visita a B); em S1 a mesma versão errada ainda devolve A-B-D-F, por isso S1 não discrimina esse erro.
- T-S0-06 (+) dominância: BFS e DFS → A-B-D-B-F com 6/6/5/2; max_fronteira da BFS 2.
- T-S0-07 (+) AVL alimentada pela BFS exata: 10 chaves, altura 4, rotações RR 1 (na chave `(0,0,0,0,4)`) e LR 1 (na chave `(2,1,1,0,2)`), 3 primitivas; árvore sem balanceamento com a mesma ordem: altura 5.

### 4.7 Protótipo S1 (T02, T03, T05, T08)

- T-S1-01 (+) estado inicial `(A, ∅, ∅, k=0, e=6)`, chave `(0,0,0,0,6)`.
- T-S1-02 (+) `MOVER(B)` → `(B, ∅, ∅, 0, 5)`; `MOVER(D)` → `(D,{AUT},{AUT@DF,AUT@EF},0,4)` (pista coletada, portas liberadas).
- T-S1-03 (−) `MOVER(F)` a partir de A → "sem conexão".
- T-S1-04 (−) `validar_rota(A-C-E-F)` → recusada no movimento 3: "porta AUT@EF fechada (requer AUT)".
- T-S1-05 (+) `validar_rota(A-B-D-F)` e `validar_rota(A-C-D-F)` → aceitas; `A-B-D-B-D-F` também (5 mov.).
- T-S1-06 (−) `validar_rota(A-B)` → "rota termina fora do objetivo".
- T-S1-07 (−) E0 = 2: `validar_rota(A-B-D-F)` → "energia insuficiente" no movimento 3; BFS e DFS → SEM_SOLUCAO.
- T-S1-08 (+) chegada em E coleta `SEQ` sem liberar porta (S1 não tem G).
- T-S1-09 (+) BFS: rota A-B-D-F; ordem de visita `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)`; descobertos 17, visitados 11, expandidos 10, duplicados 7, max_fronteira 7 (os 6 descobertos não visitados ficam na fila ao parar).
- T-S1-10 (+) DFS recursiva: rota A-B-A-B-D-F (5 mov.); descobertos 16, visitados 16, expandidos 15, duplicados 5, prof_max 6; ordem começa `A6 B5 A4 B3 A2 B1 A0 D0(AUT)`.
- T-S1-11 (+) força bruta sem visitados até 6 movimentos (escrita no teste) → 13 rotas válidas; mínimas A-B-D-F e A-C-D-F; a BFS devolve uma delas e com o mesmo comprimento.
- T-S1-12 (+) toda rota devolvida por BFS/DFS passa em `validar_rota` (soundness), em S1 com E0 ∈ {3,…,8}; com E0 = 3 a DFS também devolve A-B-D-F.
- T-S1-13 (I) com `VisitadosAVL` no lugar de `VisitadosLista`: mesmas rotas e contagens de T-S1-09/10; AVL final da BFS com 17 chaves, altura 5, rotações LL 1, RR 4, LR 1, RL 0 (7 primitivas); da DFS com 16 chaves, altura 5, LL 2, RR 2, LR 0, RL 3 (10 primitivas).
- T-S1-14 (+) dominância: BFS A-B-D-F com 11/8/7/6 e max_fronteira 4; DFS A-B-D-C-E-F com 13/13/12/8.

### 4.8 Mapa final S2 (T08)

- T-S2-01 (+) cenário tem 8 vértices, 10 arestas, ≥1 vértice de grau ≥ 3 (bifurcação) e ≥ 2 caminhos simples A→F (AHF, ABDF, ACGDF, ACEGDF).
- T-S2-02 (−) BFS no grafo puro → A-H-F; `validar_rota(A-H-F)` → recusada no mov. 2 (porta `AUT@FH`).
- T-S2-03 (−) `validar_rota(A-C-G-D-F)` → recusada no mov. 2 (porta `SEQ@CG`) — cenário de teste 1 de §7.5.
- T-S2-04 (−) `validar_rota(A-B-D-F)` → recusada no mov. 2 (porta `PAINEL@BD`) — cenário de teste 2.
- T-S2-05 (+) `validar_rota(A-C-E-G-D-F)` e `validar_rota(A-H-A-B-D-F)` → aceitas (5 mov.).
- T-S2-06 (+) E0 = 8, política exata: BFS A-C-E-G-D-F com 55/36/35/21 e max_fronteira 20; DFS A-B-A-C-E-C-G-D-F com 37/37/36/12 e prof_max 8 [descobertos/visitados/expandidos/duplicados].
- T-S2-07 (+) dominância: BFS A-C-E-G-D-F com 23/17/16/11 e max_fronteira 8; DFS A-C-E-C-G-D-F com 17/17/16/9.
- T-S2-08 (+) estados alcançáveis: E0 = 5, 6, 8, 10 → 41, 63, 130, 201 chaves; 22, 29, 39, 39 configurações.
- T-S2-09 (−) E0 = 4 → SEM_SOLUCAO (mínimo é 5).
- T-S2-10 (+) invariantes I1–I4 (design §7.4) valem em todos os estados alcançáveis com E0 = 8.
- T-S2-11 (+) AVL da BFS exata: 55 chaves, altura 7, LL 8, RR 3, LR 7, RL 6 (37 primitivas), sem balanceamento 13; da DFS exata: 37 chaves, altura 6, LL 4, RR 5, LR 1, RL 6 (23 primitivas), sem balanceamento 9.

### 4.9 Estados e Fase 4 (T08, T09)

- T-F4-01 (+) S1: `(E,{SEQ},e2)` e `(E,{AUT,SEQ},e2)` → chaves diferentes; sucessores `[C]` × `[C,F]`.
- T-F4-02 (+) S2: `(H,∅,L={PAINEL@BD},e1)` × `(H,{AUT},L={AUT@DF,AUT@FH,PAINEL@BD},e1)` → chaves diferentes; sucessores `[A]` × `[A,F]`.
- T-F4-03 (+) S1: `(D,{AUT},e4)` por A-B-D e por A-C-D → mesma chave; na BFS o segundo conta como duplicado e não é expandido.
- T-F4-04 (+) coletar `AUT` e `SEQ` em ordens diferentes até a mesma posição e energia → mesma chave.
- T-F4-05 (+) manual em S2: A→B→A → feedback "JÁ EXPLORADO" (mesma configuração vista com energia 8 > 6), movimento aceito.
- T-F4-06 (−) **chave sem energia quebra a DFS**: grafo A–B, A–C, B–C, C–F, início A, destino F, E0 = 2. DFS com visitados só por `(pos,P,L,k)` → SEM_SOLUCAO; DFS com chave completa, DFS com dominância e BFS → A-C-F.
- T-F4-07 (+) sem controle de visitados, a árvore de S3 tem 1, 4, 10, 32, 91, 279, 828, 2 537, 7 691, 23 740 nós nos níveis 0…9.
- T-F4-08 (+) quiz: para cada par, "mesma chave?" e, nos pares do enunciado, "qual permite entrar em F?"; respostas corretas (com as rotações de T-F4-09/12) geram selo 4; resposta errada mostra as duas chaves e os movimentos válidos.
- T-F4-09 (+) identificação de rotação: em `[10,30,20]` a resposta certa é RL; resposta LL é recusada com "fb(10) = −2 e fb(30) = +1 → caso RL".
- T-F4-10 (+) relatório da Fase 4 lista altura e fb de cada nó antes e depois da rotação.
- T-F4-11 (P) **propriedades das políticas de visitados** em 400 mapas do gerador do design §8.2 (`Random(12345)`): (a) BFS exata, BFS com dominância, DFS recursiva exata, DFS recursiva com dominância e DFS iterativa concordam sobre existir solução; (b) BFS exata e BFS com dominância devolvem rotas de mesmo comprimento, igual ao mínimo da força bruta quando E0 ≤ 8; (c) toda rota devolvida passa em `validar_rota`; (d) DFS iterativa (marca ao desempilhar, empilha ao contrário) devolve a mesma ordem e a mesma rota que a recursiva; (e) sem solução, a força bruta também não acha rota. [oráculo] 313 mapas com solução, 245 conferidos por força bruta, DFS com chave sem energia falhou em 11 dos 313; (d) vale nos 400. Rodar o teste em dois processos com `PYTHONHASHSEED` 0 e 1 → mesmos totais. Com outro gerador as propriedades (a)–(e) continuam obrigatórias; só os totais mudam.
- T-F4-12 (+) Parte B com as chaves da BFS de S0 (ordem de descoberta): 2 desbalanceamentos, o primeiro RR e o segundo LR (T-S0-07); o jogo pede a identificação de cada um.

### 4.10 Fase 5 (T10, T11)

- T-F5-01 (−) selecionar lote "Verídia-Norte" → recusado: "id VR-0107 repetido".
- T-F5-02 (+) lote "Verídia-Centro" ordenado pela chave de auditoria → evidências E1…E6 = VR-0107, VR-0112, VR-0103, VR-0110, VR-0101, VR-0105.
- T-F5-03 (+) cadeia derivada = `[E2, E4, E1, E6]`, locais `[J, I, K, L]`, arquivadas E3, E5.
- T-F5-04 (+) S3 com E0 = 14, política exata: BFS A-C-E-C-J-I-J-K-L-G-D-F (11 mov.) com 1 444/1 146/1 145/2 020 e max_fronteira 320; DFS A-B-A-B-I-J-I-A-C-E-K-L-G-D-F (14 mov.) com 985/985/984/1 238 e prof_max 14.
- T-F5-05 (+) `validar_rota(A-I-J-I-J-K-L-H-A-B-D-F)` → aceita (11 mov.).
- T-F5-06 (−) `validar_rota(A-I-J-K-L)` → "rota termina fora do objetivo"; `A-I-J-I-J-K-L-H-F` → recusada no mov. 8 (porta `AUT@FH`).
- T-F5-07 (−) entrar em F com AUT e `k < 4` → aceito, sem encerrar, mensagem "cadeia incompleta: faltam …".
- T-F5-08 (+) relatório de encerramento: todos os itens ✓ ⇒ "consistente" e Selo 5.
- T-F5-09 (+) Cofre: com selos 1–5 abre; com 4 selos lista o faltante.
- T-F5-10 (+) tabela BFS × DFS de S2 e S3 ordenada por `expandidos` (Merge Sort) — REQ-F5-11.
- T-F5-11 (−) confirmação de custódia com o id de outro lote (trocado depois da Fase 2) → item "confirmação de custódia" ✗ com o motivo; relatório "inconsistente"; selo 5 pendente, mesmo com a rota correta (caso da análise anterior).
- T-F5-12 (−) custódia sem E6 → item "lista de custódia = cadeia" ✗ ("lista de custódia ≠ cadeia: falta E6"); selo 5 pendente.
- T-F5-13 (−) rota com um movimento alterado, `A-C-E-C-J-I-J-K-L-H-F` → replay recusa no mov. 10 ("porta AUT@FH fechada (requer AUT)"); item "rota" ✗; selo 5 pendente.
- T-F5-14 (+) trava (DEC-02/15): com selos {1, 2, 3} o menu mostra a Fase 5 travada e "falta: selo 4"; com {1, 2, 3, 4} ela abre com "Os quatro selos das fases anteriores foram recuperados"; `Resolver` em S3 funciona sem nenhum selo.
- T-F5-15 (+) S3 com dominância: BFS A-C-E-C-J-I-J-K-L-G-D-F com 271/242/241/463 e max_fronteira 47; DFS A-B-I-J-C-A-I-A-C-E-K-L-G-D-F com 331/331/330/351; S3 tem 2 074 chaves e 304 configurações alcançáveis com E0 = 14.

### 4.11 Sessão manual, menu e integração (T04, T08, T10, T11)

- T-SES-01 (−) jogada inválida (porta fechada) → BLOQUEADO com motivo; estado e histórico inalterados.
- T-SES-02 (+) três movimentos + três `desfazer` → estado inicial e trilha vazia (`remover_fim` na `ListaDupla`).
- T-SES-03 (−) `desfazer` sem histórico → "nada a desfazer".
- T-SES-04 (+) `reiniciar` → estado inicial da fase; progresso das outras fases preservado.
- T-SES-05 (+) chegar a F com AUT em S1 → OBJETIVO; novas ações recusadas ("fase concluída").
- T-INT-01 (I) **mesmas regras**: para todo estado alcançável de S0, S1 e S2, o conjunto de ações aceitas pela sessão manual (testando todas as candidatas) = conjunto de ações de `sucessores`.
- T-INT-02 (I) jogar S2 manualmente pela rota A-H-A-B-D-F e resolver com BFS: ambas passam em `validar_rota`; selo 3 só pela partida manual.
- T-INT-03 (I) Fase 5 completa por script de comandos (lote → ordenação → custódia → rota) → relatório "consistente".
- T-MEN-01 (+) menu mostra Jogar, Resolver, Instruções, Resultados, Sair; opção inválida → mensagem e menu de novo.
- T-MEN-02 (+) progresso: salvar com selos {1, 2, 3, 4}, carregar em nova sessão → Fase 5 liberada; arquivo corrompido → recusado com mensagem e progresso atual intacto.

### 4.12 Interface web, API e eventos (T15–T18)

Rodam com `unittest`: o teste sobe o servidor numa thread, na porta 0 (o sistema escolhe a porta),
e conversa com ele por `http.client`. (V) é verificação com roteiro, feita por agente ou pessoa
sobre capturas e uso, com o resultado registrado.

- T-WEB-01 (I) **mesmas regras pela API**: para todo estado alcançável de S0, S1 e S2, reproduzido pela API a partir do início, as ações aceitas por `POST /api/fase/3/acao` (cada candidata testada e desfeita) = as ações de `sucessores` (espelho de T-INT-01); `saidas` traz o mesmo conjunto, com o motivo de cada recusa; em cada jogada aceita, refazer `andar`, `pista`, `porta` e `mecanismo` sobre o estado anterior dá o `estado` da resposta.
- T-WEB-02 (+) **eventos de ordenação**: 12 registros com a chave de auditoria (seed 2026) → `comparar` e `mover` = 63 e 99 (Bubble), 27 e 88 (Merge), 54 e 95 (Quick), iguais aos contadores de T-ORD-09; refazer os `mover` sobre o vetor inicial (com `aux`, `tmp` e `pivo`) dá o vetor final; sem observador, contadores e vetor idênticos; `eventos` com 17 registros → `ok: false` e "animação limitada a 16 registros".
- T-WEB-03 (+) **eventos de busca**: S0 com BFS exata → 10 `descobrir`, 10 `visitar`, 9 `expandir`, 1 `duplicado`; S1 com BFS exata → 17, 11, 10 e 7; os `visitar` saem na ordem de visita de T-S0-03 e de T-S1-09; os `pai` dos `descobrir` reconstroem a `arvore` da resposta; S1 com DFS recursiva → 16 `descobrir` e 16 `visitar`, na ordem de T-S1-10.
- T-WEB-04 (+) **eventos da AVL**: chaves da BFS de S0 na ordem de descoberta → `rotacao` RR na chave `(0,0,0,0,4)` e LR na chave `(2,1,1,0,2)`, 3 primitivas (T-S0-07); chaves da BFS de S1 → LL 1, RR 4, LR 1, RL 0 e 7 primitivas (T-S1-13); `[10,20,30,40,50,25]` → RR(10), RR(30), RL(20) (T-AVL-05); todo retrato `arvore` passa em `verificar_invariantes`.
- T-WEB-05 (−) **recusa pela API**: S0 em `(B, ∅, ∅, 0, 3)`, `MOVER(F)` → `ok: false`, `resultado` BLOQUEADO e `motivo` "porta AUT@BF fechada (requer AUT)", com `GET /api/estado` igual antes e depois; Fase 2 depois de `GUARDAR(E1), ACEITAR(E2), GUARDAR(E3)`, `RETIRAR` → "topo E3 não é a esperada (E4)"; `desfazer` sem histórico → "nada a desfazer".
- T-WEB-06 (+) **eventos da custódia**: a solução de T-F2-02 pela API gera 7 `transferir`; os três `desfazer` de T-F2-06 geram as transferências inversas, todas com `frente` verdadeiro; refazer os eventos sobre o estado inicial dá o `estado` de cada resposta.
- T-WEB-07 (+) **progresso e trava pela API**: com selos {1, 2, 3}, `POST /api/fase/5/iniciar` → `ok: false` e "falta: selo 4"; com {1, 2, 3, 4} abre com "Os quatro selos das fases anteriores foram recuperados"; `POST /api/resolver` em S3 funciona sem selos (T-F5-14); salvar e carregar com o nome `demo` devolve os mesmos selos; arquivo corrompido → recusado, selos atuais intactos (T-MEN-02); nome com `/` ou `..` → recusado.
- T-WEB-08 (I) **Fase 5 completa pela API** (lote → ordenação → custódia → rota) → relatório "consistente" e evento `selo` com `i` = 5; com os cinco selos, `cofre_aberto` verdadeiro; com quatro, a resposta lista o selo que falta (T-INT-03, T-F5-09).
- T-WEB-09 (−) **servidor**: escuta só em `127.0.0.1`; rota desconhecida → 404, JSON malformado → 400, método errado → 405, `POST` sem `application/json` → 415 e `Host` de outro nome → 403, todos com `{"ok": false, "motivo": ...}`; `/static/../dominio/mapa.py` → 404; a varredura dos `import` de `urna_logica/` só encontra a biblioteca padrão e o próprio pacote.
- T-WEB-10 (−) **front autocontido**: nenhum arquivo de `static/` cita `http://` ou `https://`, nem carrega script, estilo ou fonte de fora; toda página traz o cabeçalho CSP do design §11.4; `static/` cabe em 1,5 MB; `static/icones/LICENSE-lucide.txt` existe.
- T-WEB-11 (V) **capturas**: abertura, cada fase no estado inicial e num estado de referência, Resolver S1 com a BFS no fim, Cofre aberto e Resultados, capturados a 1920 × 1080 pelas rotas reproduzíveis com `movimento=0` → cada `<captura>.running.png` é julgada igual à captura aprovada pelo sub-agente de telas e passa nas perguntas de conferência de `identidade-visual.md` (seção 11).
- T-WEB-12 (V) **uso e projetor**: só com o teclado, ir do menu ao fim da Fase 3 em S1 e desfazer uma jogada; o foco aparece em todo controle; cada feedback é anunciado na região `aria-live`; com movimento reduzido e com "pular para o fim", o último quadro é igual ao da animação completa; em modo projetor, a 1920 × 1080 e a 1280 × 720, nenhum texto abaixo de 20 px no palco, nada fora da área segura e nenhuma barra de rolagem.

## 5. Testes que podem dar falsa impressão de corretude (evitar)

| Armadilha | Por que engana | Teste que discrimina |
|---|---|---|
| Ordenar só dados com chaves distintas | não revela instabilidade | T-ORD-06/07/08 |
| Comparar os três algoritmos só com chave parcial | Quick pode empatar diferente e o teste "falhar certo" ou ser afrouxado | T-ORD-02 com chave total |
| Testar só "está ordenado" | não pega perda/duplicação de registros | T-ORD-01 (conservação) |
| Conferir contagens só em vetores grandes | convenção de movimentação errada (troca = 2, troca consigo mesma contada) se dilui | T-ORD-12 |
| BFS/DFS testadas só em árvore ou em grafo onde as ordens coincidem | marcação de visitados errada passa despercebida (em S1 a DFS iterativa errada e a certa coincidem) | G5 e diamante: T-GRA-03/04/05/08 |
| Mapa de teste em que a rota não repete vértice | marcar visitados só pela posição passa (S1 ainda acha A-B-D-F) | T-S0-05 |
| Contar como "visitados" os estados descobertos | RF10 recebe outro número (S1: 17 em vez de 11) | T-S1-09 |
| Verificar só "achou uma rota" | rota inválida devolvida pelo solver passaria | T-S1-12 (`validar_rota` em toda saída) |
| Testar portas só pela recusa manual | o gerador de sucessores pode ter regra própria | T-MAP-03, T-INT-01 |
| AVL testada só com inserções crescentes | exercita só RR | T-AVL-01…05, 08 |
| AVL testada só pelo `em_ordem` | ordem certa com fb errado passa | `verificar_invariantes` (T-AVL-08) |
| Chave de estado testada só com estados diferentes | não prova que equivalentes colidem | T-F4-03/04 |
| Solver testado só com energia folgada | não revela chave sem energia | T-F4-06, T-S1-07, T-S2-09 |
| Solver testado só nos cenários do jogo | poucos mapas não exercitam combinações de portas, pistas e energia | T-F4-11 (propriedades em 400 mapas aleatórios) |
| Sortear de `set`/`dict` ou com `choice`/`shuffle` | resultados mudam entre processos ou versões do Python | T-REGV-06, T-F4-11 com duas sementes de hash |
| Fase 2 testada só pela solução conhecida | sequência fixa embutida passaria | T-F2-04, T-F2-08, T-F2-09 |
| Desfazer da Fase 2 testado só com `ACEITAR` | devolver ao fim da fila passa quando a fila tem um item | T-F2-10, T-F2-11 |
| Relatório final testado só no caminho feliz | inconsistência entre lote, custódia e rota passaria | T-F5-11…13 |
| Medir tempo uma vez | ruído domina | T-BEN-01 (mediana, ambiente) |
| Animação que calcula o próprio estado | a tela parece certa e diverge do domínio sem nenhum teste falhar | T-WEB-02, T-WEB-03, T-WEB-06 (refazer eventos) e T-WEB-12 (último quadro = estado da API) |
| API testada só no caminho feliz | uma recusa pela web poderia alterar estado ou histórico | T-WEB-05, T-WEB-01 |

## 6. Demonstração e teste com pessoa externa (T12)

Roteiro mínimo (≈ 10 min): menu → Instruções da Fase 3 → jogar S2 errando de propósito (A-H-F
bloqueado; A-B-D bloqueado; A-C-G bloqueado) → desfazer → concluir pela rota da BFS ou do
mecanismo → Resolver S2 com BFS e DFS lado a lado (ordem, árvore, métricas) → Fase 4 parte A →
carregar o progresso salvo de uma partida real com os selos 1–4 e mostrar a abertura da Fase 5 →
Resultados. A pessoa externa recebe só a tela de Instruções; registrar onde travou e o tempo de
cada fase. Na interface web, em modo projetor (tecla P); se algo travar, as rotas reproduzíveis
(`identidade-visual.md`, seção 4) levam direto a cada momento. Antes da pessoa externa, T18 faz o
mesmo percurso com um agente que não leu o código.

## 7. Bônus candidatos (depois de tudo verde)

A visualização animada da fila, da pilha, da lista, da AVL e da árvore de busca saiu desta lista:
entrou no escopo pela DEC-27 (T15 a T17). Continuam candidatos: geração procedural de mapas com
seed + verificador de solução (reusa BFS e o gerador de T-F4-11);
níveis de dificuldade (S0 → S1 → S2 → S3); heurística A* com distância em arestas, comparada a
BFS/DFS; editor de fases em JSON validado pela carga; fila de prioridade para alertas.
