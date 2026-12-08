# nucleo - checks

Build: `python3 -m compileall -q -x '/(outputs|EP|contexto-urna|\.claude|\.git|\.specs|docs)/' .`
Run suite: `python3 -m unittest -v`
Plan: `.specs/features/nucleo/plan.md`

## Intent

461 checks in 30 slices · 0 one-way doors · 0 open

Um check por critério: Cn prova o critério n. A afirmação é o texto do próprio critério
(com os exemplos), copiado por script, sem paráfrase (AD-021).

## Checks

### S1 - T00 - a suíte roda com o teste estrutural da regra de dependência (P1)

**C1** - WHEN `python3 -m unittest tests.test_estrutura` roda THEN o teste SHALL achar `__init__.py` em `urna_logica/`, `estruturas/`, `algoritmos/`, `dominio/`, `interface/`, `interface/web/`, `relatorios/`, `dados/` e `tests/` (tasks §2 T00, design §2, RNF-01). (AC 1)
Proof: run suite | test_c001 (tests.test_estrutura.TestEstrutura.test_c001) ... ok

**C2** - WHEN o teste estrutural lê com `ast` os `import` de cada `.py` de `urna_logica/` THEN SHALL reprovar toda importação que suba de camada na ordem `estruturas` < `algoritmos` < `dominio` < `relatorios` < `interface` < `__main__`: cada módulo importa só da própria camada e das de baixo (RNF-02, design §2, design §1 P1). · Caso forte: com o texto `from urna_logica.dominio import mapa` atribuído a `estruturas/fila.py`, o verificador dá 1 violação, citando o arquivo e o módulo. · Com o mesmo texto atribuído a `interface/cli.py`, dá 0. (AC 2)
Proof: run suite | test_c002 (tests.test_estrutura.TestEstrutura.test_c002) ... ok

**C3** - WHEN o teste estrutural confere o nome de primeiro nível de cada importação THEN SHALL aceitar só os de `sys.stdlib_module_names` e `urna_logica`, e SHALL achar zero importações de `collections.deque`, `heapq` e `bisect` em `urna_logica/` (RNF-06, REQ-GER-10, tasks §0 regras 1 e 2). · `import numpy` → 1 violação; `from collections import deque` → 1 violação; `import json` → 0. (AC 3)
Proof: run suite | test_c003 (tests.test_estrutura.TestEstrutura.test_c003) ... ok

**C4** - WHEN `python3 -m unittest` roda na raiz do repositório THEN SHALL sair com código 0 e o resumo "OK", com ao menos 1 teste rodado. No Python 3.14 uma suíte vazia sai com 5 (tasks §2 T00, RNF-04). (AC 4)
Proof: run suite | test_c004 (tests.test_estrutura.TestEstrutura.test_c004) ... ok

**C5** - WHEN `python3 -m urna_logica --ajuda` roda THEN SHALL imprimir uma linha que começa com "uso: python3 -m urna_logica" e sair com 0 (RNF-03, design §11.4). (AC 5)
Proof: run suite | test_c005 (tests.test_estrutura.TestEstrutura.test_c005) ... ok

**C6** - IF o primeiro argumento de `python3 -m urna_logica` é desconhecido (`xyz`) THEN o programa SHALL escrever "comando desconhecido: xyz" no stderr e sair com 2 (RNF-03, design §11.4, porta P20). (AC 6)
Proof: run suite | test_c006 (tests.test_estrutura.TestEstrutura.test_c006) ... ok

**C7** - WHEN a fatia fecha THEN `docs/notas/T00.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar uma linha no formato do §14.4 (tasks §0 regras 4 e 5, REQ-IAG-01, REQ-IAG-02, RF12). · A seção da nota traz a regra de dependência, por que só a biblioteca padrão e onde está o teste estrutural. · A linha do registro traz ferramenta e data, objetivo, trecho aproveitado, alterações e como foi validado. (AC 7)
Proof: run suite | test_c007 (tests.test_estrutura.TestEstrutura.test_c007) ... ok

### S2 - T01 - Fila, Pilha e ListaDupla próprias passam em T-FIL, T-PIL e T-LIS, com erros próprios (P1)

**C8** - WHEN uma `Fila()` é criada THEN a `Fila` SHALL responder `vazia()` = `True` e `tamanho()` = 0 (T-FIL-01; REQ-F2-01; REQ-TST-04 "vazia") (AC 8)
Proof: run suite | test_c008 (tests.test_fila.TestFila.test_c008) ... ok

**C9** - IF `desenfileirar()` ou `frente()` é chamado numa fila vazia THEN a `Fila` SHALL lançar `ErroEstruturaVazia` e ficar como estava, com `vazia()` = `True`, `tamanho()` = 0 e `inicio` = `fim` = `None`, e um `enfileirar(1)` seguinte deixa `frente()` = 1 (T-FIL-01; REQ-TST-04 "dequeue vazio"; REQ-F2-12; RNF-03; design §4.1) (AC 9)
Proof: run suite | test_c009 (tests.test_fila.TestFila.test_c009) ... ok

**C10** - WHEN `enfileirar(1)` é chamado numa fila nova THEN `frente()` SHALL devolver 1 sem remover (`tamanho()` = 1), o `desenfileirar()` seguinte SHALL devolver 1 e `vazia()` SHALL passar a `True` (T-FIL-02; REQ-TST-04 "um elemento") (AC 10)
Proof: run suite | test_c010 (tests.test_fila.TestFila.test_c010) ... ok

**C11** - WHEN 1, 2, 3, 4, 5 são enfileirados e depois desenfileirados THEN `tamanho()` SHALL valer 1, 2, 3, 4, 5 depois de cada `enfileirar`, e os cinco `desenfileirar()` SHALL devolver 1, 2, 3, 4, 5, com `tamanho()` 4, 3, 2, 1, 0 (T-FIL-03; REQ-F2-05; REQ-TST-04 "múltiplos enqueue/dequeue", "ordem FIFO") (AC 11)
Proof: run suite | test_c011 (tests.test_fila.TestFila.test_c011) ... ok

**C12** - WHEN `enfileirar(1)`, `enfileirar(2)`, `desenfileirar()`, `enfileirar(3)`, `desenfileirar()`, `desenfileirar()` são aplicados THEN os três `desenfileirar()` SHALL devolver 1, 2, 3, a fila SHALL ficar com `vazia()` = `True` e `inicio` = `fim` = `None`, e um `enfileirar(4)` seguinte SHALL deixar `frente()` = 4 com `tamanho()` 1 (T-FIL-04; design §4.1) · caso forte: a fila que não zera `fim` ao esvaziar pendura o 4 num nó velho e o perde. (AC 12)
Proof: run suite | test_c012 (tests.test_fila.TestFila.test_c012) ... ok

**C13** - WHEN `c = f.copia()` é feita numa fila 1, 2, 3 e `c` recebe `desenfileirar()` e `enfileirar(9)` THEN `f.iterar()` SHALL continuar 1, 2, 3 com `tamanho()` 3, `c.iterar()` SHALL dar 2, 3, 9, e um `f.enfileirar(7)` depois SHALL deixar `c.iterar()` em 2, 3, 9 (T-FIL-05) (AC 13)
Proof: run suite | test_c013 (tests.test_fila.TestFila.test_c013) ... ok

**C14** - WHEN `devolver_frente(1)` é chamado numa fila 2, 3 THEN os três `desenfileirar()` seguintes SHALL devolver 1, 2, 3 (T-FIL-06; DEC-05; AMB-05; design §6.2) · caso forte: devolver ao fim dá 2, 3, 1, o mesmo erro que T-F2-10 pega na Fase 2. (AC 14)
Proof: run suite | test_c014 (tests.test_fila.TestFila.test_c014) ... ok

**C15** - WHEN `devolver_frente(9)` é chamado numa fila vazia THEN `frente()` SHALL devolver 9 com `tamanho()` 1, `inicio is fim` e `fim.proximo is None`, e um `enfileirar(10)` seguinte SHALL fazer dois `desenfileirar()` devolverem 9 e 10 (T-FIL-06; design §4.1) · caso forte: pôr só `inicio` e esquecer `fim` faz o `enfileirar(10)` perder o 9. (AC 15)
Proof: run suite | test_c015 (tests.test_fila.TestFila.test_c015) ... ok

**C16** - WHEN `iterar()` percorre uma fila 1, 2, 3 THEN a `Fila` SHALL produzir 1, 2, 3, da frente para o fim, e manter `tamanho()` 3 (design §4.1 e §6.3; tasks §3) (AC 16)
Proof: run suite | test_c016 (tests.test_fila.TestFila.test_c016) ... ok

**C17** - WHILE a fila guarda n elementos, a `Fila` SHALL manter `inicio` = `None` ⇔ `fim` = `None` ⇔ n = 0, `fim.proximo` = `None` e exatamente n nós no encadeamento de `inicio` até `fim`, conferido depois de cada operação de T-FIL-03, T-FIL-04 e T-FIL-06 (design §4.1; design §1 P5) (AC 17)
Proof: run suite | test_c017 (tests.test_fila.TestFila.test_c017) ... ok

**C18** - IF `desempilhar()` ou `topo()` é chamado numa pilha nova THEN a `Pilha` SHALL lançar `ErroEstruturaVazia` e continuar com `vazia()` = `True` e `tamanho()` 0, e um `empilhar(1)` seguinte deixa `topo()` = 1 (T-PIL-01; REQ-TST-03 "vazia", "pop vazio"; REQ-F2-12; RNF-03) (AC 18)
Proof: run suite | test_c018 (tests.test_pilha.TestPilha.test_c018) ... ok

**C19** - WHEN `empilhar(7)` é chamado numa pilha nova THEN `topo()` SHALL devolver 7, o `desempilhar()` seguinte SHALL devolver 7 e `vazia()` SHALL passar a `True` (T-PIL-02; REQ-F2-02; REQ-TST-03 "um elemento") · caso forte: um atributo de instância chamado `topo` esconde o método `topo()` e a chamada quebra com `TypeError`. (AC 19)
Proof: run suite | test_c019 (tests.test_pilha.TestPilha.test_c019) ... ok

**C20** - WHEN 1, 2, 3, 4, 5 são empilhados THEN duas chamadas seguidas a `topo()` SHALL devolver 5 com `tamanho()` 5 nas duas, e cinco `desempilhar()` SHALL devolver 5, 4, 3, 2, 1 (T-PIL-03; REQ-F2-05; REQ-TST-03 "múltiplos push/pop", "topo") (AC 20)
Proof: run suite | test_c020 (tests.test_pilha.TestPilha.test_c020) ... ok

**C21** - WHEN `iterar()` percorre uma pilha com 1, 2, 3 empilhados THEN a `Pilha` SHALL produzir 3, 2, 1 (topo → base) sem remover, e um `desempilhar()` em `c = p.copia()` SHALL deixar `p.topo()` = 3 com `p.tamanho()` 3 (design §4.2; tasks §3) (AC 21)
Proof: run suite | test_c021 (tests.test_pilha.TestPilha.test_c021) ... ok

**C22** - WHEN 1000 elementos são empilhados THEN a `Pilha` SHALL aceitar todos, com `tamanho()` 1000 e sem erro, porque a capacidade 3 é regra da Fase 2 e não da estrutura (design §4.2 e §6.1) (AC 22)
Proof: run suite | test_c022 (tests.test_pilha.TestPilha.test_c022) ... ok

**C23** - WHEN uma lista vazia recebe `inserir_fim(2)`, `inserir_inicio(1)`, `inserir_fim(4)` e `inserir_apos(buscar(2), 3)` THEN `iterar()` SHALL dar 1, 2, 3, 4, `iterar_reverso()` 4, 3, 2, 1, `tamanho()` 4, `primeiro()` 1 e `ultimo()` 4 (T-LIS-01; REQ-F2-03; REQ-TST-05 "inserção e remoção no início/meio/fim") · `inserir_apos(buscar(4), 5)` → `ultimo()` = 5 e `iterar_reverso()` começa por 5; caso forte: inserir depois do último sem mover o fim deixa `ultimo()` em 4. (AC 23)
Proof: run suite | test_c023 (tests.test_lista_dupla.TestListaDupla.test_c023) ... ok

**C24** - WHEN uma lista 1, 2, 3, 4, 5 recebe `remover_inicio()`, `remover_no(buscar(3))` e `remover_fim()` THEN as remoções SHALL devolver 1, 3 e 5, `tamanho()` SHALL valer 4, 3, 2 depois de cada uma, e a lista SHALL ficar 2, 4 (`iterar_reverso()` 4, 2) com `primeiro()` 2 e `ultimo()` 4 (T-LIS-02; REQ-TST-05 "inserção e remoção no início/meio/fim"; REQ-F2-13 "remoção do início/fim") (AC 24)
Proof: run suite | test_c024 (tests.test_lista_dupla.TestListaDupla.test_c024) ... ok

**C25** - IF `remover_inicio()` ou `remover_fim()` é chamado numa lista vazia THEN a `ListaDupla` SHALL lançar `ErroEstruturaVazia` e continuar utilizável: um `inserir_fim(1)` seguinte dá `iterar()` = 1 e `tamanho()` 1 (T-LIS-03; REQ-TST-05 "lista vazia"; REQ-F2-12; RNF-03) (AC 25)
Proof: run suite | test_c025 (tests.test_lista_dupla.TestListaDupla.test_c025) ... ok

**C26** - IF `buscar(x)` é chamado numa lista vazia, ou `buscar(9)` numa lista 1, 2, 3, THEN a `ListaDupla` SHALL devolver `None`, e numa lista nova `primeiro()` e `ultimo()` SHALL também devolver `None` (T-LIS-03; T-LIS-04; REQ-TST-05 "busca", "elemento inexistente") (AC 26)
Proof: run suite | test_c026 (tests.test_lista_dupla.TestListaDupla.test_c026) ... ok

**C27** - IF `remover_no(n)` ou `inserir_apos(n, x)` recebe um nó `n` de outra lista, ou um nó já removido, THEN a `ListaDupla` SHALL lançar `ErroNoInvalido` e as duas listas SHALL manter ordem e tamanho (T-LIS-04; AD-002) · `l` = 1, 2, 3 e `m` = 1, 2: `l.remover_no(m.buscar(2))` → `ErroNoInvalido`, `l` continua 1, 2, 3 e `m` continua 1, 2 (caso forte: remover pelo valor tiraria o 2 de `l`); `n = l.buscar(2)` e `l.remover_no(n)` duas vezes → a segunda lança `ErroNoInvalido` e `tamanho()` fica 2. (AC 27)
Proof: run suite | test_c027 (tests.test_lista_dupla.TestListaDupla.test_c027) ... ok

**C28** - WHEN uma lista com só o 7 recebe `remover_inicio()` THEN a `ListaDupla` SHALL devolver 7 e ficar com `primeiro()` = `ultimo()` = `None` e `tamanho()` 0, e o mesmo SHALL valer para `remover_fim()` noutra lista com só o 7 (T-LIS-05; REQ-F2-13 "um elemento") (AC 28)
Proof: run suite | test_c028 (tests.test_lista_dupla.TestListaDupla.test_c028) ... ok

**C29** - WHEN `n = l.inserir_fim(5)` é chamado numa lista 4 THEN `inserir_fim` SHALL devolver o nó criado, `l.inserir_apos(n, 6)` SHALL deixar 4, 5, 6 e `l.remover_no(n)` SHALL devolver 5 e deixar 4, 6 (design §4.3; AD-002) · `inserir_inicio(x)` e `inserir_apos(no, x)` também devolvem o nó criado; `primeiro()`, `ultimo()` e as remoções devolvem o elemento, nunca o nó. (AC 29)
Proof: run suite | test_c029 (tests.test_lista_dupla.TestListaDupla.test_c029) ... ok

**C30** - WHEN `c = l.copia()` é feita numa lista 1, 2, 3 e `c` recebe `remover_fim()` THEN `l.iterar()` SHALL continuar 1, 2, 3 e `l.iterar_reverso()` 3, 2, 1 (tasks §3, `copia`) (AC 30)
Proof: run suite | test_c030 (tests.test_lista_dupla.TestListaDupla.test_c030) ... ok

**C31** - WHEN `ErroEstruturaVazia` e `ErroNoInvalido` são importadas de `urna_logica.estruturas.erros` THEN as duas SHALL ser subclasses de `Exception`, nenhuma subclasse da outra nem de `IndexError`, `KeyError` ou `ValueError`, e cada uma SHALL ter docstring que nomeia as operações que a lançam (tasks §2, entrega de T01; design §4.1 "erro próprio e documentado"; T-LIS-04; RNF-01) (AC 31)
Proof: run suite | test_c031 (tests.test_estruturas.TestEstruturas.test_c031) ... ok

**C32** - WHEN, para cada semente 1…20, 200 operações sorteadas só com `Random(semente).random()` são aplicadas a uma `Fila`, a uma `Pilha` e a uma `ListaDupla` e, em paralelo, a um modelo com `list` escrito no teste THEN, depois de cada operação, o valor devolvido, `iterar()` e `tamanho()` (e `iterar_reverso()` na lista) SHALL coincidir com o modelo, e `desenfileirar`, `frente`, `desempilhar`, `topo`, `remover_inicio` e `remover_fim` SHALL lançar `ErroEstruturaVazia` exatamente quando o modelo está vazio (REQ-TST-03; REQ-TST-04; REQ-TST-05; DEC-21; RNF-04; propriedade própria do plano, fora de tasks.md) · operações sorteadas: `enfileirar`, `desenfileirar`, `frente`, `devolver_frente`; `empilhar`, `desempilhar`, `topo`; `inserir_inicio`, `inserir_fim`, `inserir_apos(buscar(x), y)`, `remover_inicio`, `remover_fim`, `remover_no(buscar(x))`, sempre com valores novos. (AC 32)
Proof: run suite | test_c032 (tests.test_estruturas.TestEstruturas.test_c032) ... ok

**C33** - WHEN o teste varre com `ast` os módulos de `urna_logica/estruturas/` e de `urna_logica/algoritmos/` (este, a partir da fatia em que existir) THEN nenhum módulo dos dois pacotes SHALL usar `deque` como atributo (`collections.deque`) nem importar `queue`; a camada e as importações de `deque`, `heapq` e `bisect` ficam com o teste estrutural de T00 (critérios 2 e 3) (REQ-F2-04; RF05; design §1 P5 e §2; tasks §0 regra 2) · caso forte: `import collections` seguido de `collections.deque()` em `algoritmos/busca.py` reprova, embora o teste estrutural de T00 não pegue esse uso, porque o módulo importado é só `collections`. (AC 33)
Proof: run suite | test_c033 (tests.test_estruturas.TestEstruturas.test_c033) ... ok

**C34** - WHEN `python3 -m unittest -v` roda ao fim de cada fatia de T01 e T05 THEN cada estrutura SHALL ter testes no próprio módulo (`tests.test_fila`, `tests.test_pilha`, `tests.test_lista_dupla`; nas fatias de T05, `tests.test_avl`, `tests.test_arvore_busca` e `tests.test_visitados`), cada um com ao menos 1 teste listado como `ok`; o código de saída e o resumo `OK` da suíte inteira ficam com o critério 4 (ep §13, Etapa 5; tasks §0 regra 4; CLAUDE.md, "Testes") (AC 34)
Proof: run suite | test_c034 (tests.test_estruturas.TestEstruturas.test_c034) ... ok

**C35** - WHEN esta fatia termina THEN `docs/notas/T01.md` SHALL ter a seção "Para explicar na apresentação" com por que a lista é dupla (`remover_fim`, `inserir_inicio` e `inserir_fim` em O(1); na simples, `remover_fim` custa O(n) porque exige o predecessor; sentinelas sem caso especial de lista vazia), o custo de cada operação das três estruturas (design §12) e onde está o código, e `docs/uso_iag.md` SHALL ganhar a linha de T01, numerada e com as cinco colunas do EP §14.4 (ep §6.2; REQ-F2-06; REQ-IAG-01; tasks §0 regras 4 e 5; CLAUDE.md) (AC 35)
Proof: run suite | test_c035 (tests.test_estruturas.TestEstruturas.test_c035) ... ok

### S3 - T13 - `python3 -m unittest tests.test_uso_iag` confere o registro de IAG e as notas de tarefa (P1)

**C36** - WHEN `tests/test_uso_iag.py` lê `docs/uso_iag.md` THEN a tabela SHALL ter as colunas "#", "Ferramenta e data", "Objetivo do prompt", "Trecho/ideia aproveitada", "Alterações feitas por você" e "Como foi validado", nessa ordem, e pelo menos 5 linhas de dados. (REQ-IAG-01; RF12; AMB-07; DEC-07; ep §14.4) · hoje o arquivo tem 3 linhas de dados; com as de T00, T01 e desta fatia passa de 5; caso forte: uma linha com 5 células em vez de 6 → o teste falha. (AC 36)
Proof: run suite | test_c036 (tests.test_uso_iag.TestUsoIag.test_c036) ... ok

**C37** - WHEN a tabela de `docs/uso_iag.md` é lida THEN a linha 1 SHALL citar "Codex, 06/12/2026" e `contexto-urna/`, e a linha 2 SHALL citar "Claude Code, 06/12/2026" e `outputs/contexto-final/`. (DEC-07; REQ-IAG-01; design §11.3) (AC 37)
Proof: run suite | test_c037 (tests.test_uso_iag.TestUsoIag.test_c037) ... ok

**C38** - WHEN uma fatia da tarefa T* é integrada THEN `docs/uso_iag.md` SHALL ter ao menos uma linha que cita T* e `docs/notas/T*.md` SHALL existir com a seção "## Para explicar na apresentação" e os itens "- Ideia:", "- Complexidade:" e "- Onde está:". (REQ-IAG-02; RF12; tasks §0 regras 4 e 5; CLAUDE.md) · o teste percorre `docs/notas/T*.md`: uma nota sem a seção, sem um dos três itens ou sem linha que a cite em `docs/uso_iag.md` falha; as notas de T00 e T01 passam ao formato nesta fatia. (AC 38)
Proof: run suite | test_c038 (tests.test_uso_iag.TestUsoIag.test_c038) ... ok

### S4 - T02 - S0 e S1 carregam e o replay recusa as rotas-armadilha com o texto exato (P1)

**C39** - WHEN `carregar_cenario("s0")` roda THEN SHALL devolver um mapa com estes valores (T-S0-01, DEC-23): · os vértices A, B, D e F; · as arestas A–B, B–D e B–F; · as portas `['AUT@BF']`; · o estado inicial `(A, ∅, ∅, 0, 4)`, com a chave `(0,0,0,0,4)`. (AC 39)
Proof: run suite | test_c039 (tests.test_mapa.TestMapa.test_c039) ... ok

**C40** - WHEN `carregar_cenario("s1")` roda THEN SHALL devolver um mapa com estes valores (T-S1-01, REQ-F3-02, REQ-GER-01, design §7.2): · A Central de Auditoria, B Arquivo Norte, C Arquivo Sul, D Unidade Leste (pista `AUT`), E Unidade Oeste (pista `SEQ`) e F Centro de Validação; · as arestas A–B, A–C, B–D, C–D, C–E, D–F e E–F; · as portas `['AUT@DF', 'AUT@EF']`; · o estado inicial `(A, ∅, ∅, 0, 6)`, com a chave `(0,0,0,0,6)`. (AC 40)
Proof: run suite | test_c040 (tests.test_mapa.TestMapa.test_c040) ... ok

**C41** - WHEN `carregar_cenario` recebe um id (`"s1"`), um caminho ou um dicionário THEN SHALL montar o mesmo mapa pelas três vias; o dicionário segue o formato da porta P7. O argumento opcional `energia_inicial` SHALL sobrepor o valor do arquivo (porta P8, T-S0-04, T-S1-07, T-S1-12). · `carregar_cenario("s1", energia_inicial=2)` → estado inicial `(A, ∅, ∅, 0, 2)`. · `energia_inicial=-1` → `ErroCenario("energia inicial inválida: -1")`. (AC 41)
Proof: run suite | test_c041 (tests.test_mapa.TestMapa.test_c041) ... ok

**C42** - IF o cenário é inválido THEN `carregar_cenario` SHALL lançar `ErroCenario`, com uma mensagem que cita o defeito, e não devolver mapa (T-GRA-01, T-GRA-02, REQ-TST-06, RNF-03, design §3.1). · A–B duas vezes, ou A–B e B–A → "aresta repetida: A-B". · A–A → "laço no vértice A". · Porta em A–D sem a aresta → "porta em aresta inexistente: A-D". · Aresta, porta, `requisitos_entrada`, `inicio` ou `destino` com Z, que não está em `vertices` → "id desconhecido: Z". · Dois vértices A → "vértice repetido: A". · Sem `destino` → "campo obrigatório ausente: destino". (AC 42)
Proof: run suite | test_c042 (tests.test_mapa.TestMapa.test_c042) ... ok

**C43** - WHEN `cenario_s0.json` e `cenario_s1.json` são lidos THEN cada vértice SHALL ter `x` e `y` inteiros, dentro da caixa 0 0 1200 800 e iguais aos de `.specs/features/interface-web/referencia/coordenadas/s0.json` e `coordenadas/s1.json` (formato `{"A": [x, y], ...}`). O mesmo cenário sem esses campos SHALL dar os mesmos estados e as mesmas chaves (AD-010, DEC-25). · S0: A (100, 300), B (600, 300), D (600, 500) e F (1100, 300); um vértice com `x` 1300 → `ErroCenario("coordenada fora da caixa: A")`. (AC 43)
Proof: run suite | test_c043 (tests.test_mapa.TestMapa.test_c043) ... ok

**C44** - WHEN o mapa é montado THEN SHALL ser um grafo não dirigido em lista de adjacência, com os vizinhos em ordem crescente de id (REQ-F3-01, REQ-F3-04, RF06, DEC-09, AMB-09, design §7.1). · S1: `vizinhos(A)` = [B, C]; `vizinhos(C)` = [A, D, E]; `vizinhos(F)` = [D, E]. (AC 44)
Proof: run suite | test_c044 (tests.test_mapa.TestMapa.test_c044) ... ok

**C45** - WHEN `requisitos_entrada[v] = p` THEN a carga SHALL criar uma porta de requisito `p` em toda aresta incidente a `v`. O id é `<p>@<u><v>`, com os dois ids em ordem crescente (design §3.1, R3, DEC-01). · S1 `{F: AUT}` → `AUT@DF` e `AUT@EF`. · Caso forte: com a porta só em D–F, o critério 60 passaria a aceitar A-C-E-F. (AC 45)
Proof: run suite | test_c045 (tests.test_mapa.TestMapa.test_c045) ... ok

**C46** - WHEN `chave(s)` é calculada THEN SHALL ser a tupla `(indice(pos), mascara(P), mascara(L), k, e)` (REQ-F4-02, design §7.4, D15). · `indice` é a posição de `pos` na lista ordenada de vértices. · Cada máscara põe o bit 2^i no i-ésimo item em ordem crescente: o valor de pista, em P, e o id de porta, em L. · Caso forte: S0 `(D,{AUT},{AUT@BF},0,2)` → `(2,1,1,0,2)`. D tem índice 2, não 3. · S1 `(E,{SEQ},∅,0,2)` → `(4,2,0,0,2)`; S1 `(D,{AUT},{AUT@DF,AUT@EF},0,4)` → `(3,1,3,0,4)`. (AC 46)
Proof: run suite | test_c046 (tests.test_mapa.TestMapa.test_c046) ... ok

**C47** - WHEN `estado_da_chave(c)` recebe a chave de um estado THEN SHALL devolver esse mesmo estado (I4, design §7.4, REQ-F4-02). · S1 `(3,1,3,0,4)` → `(D,{AUT},{AUT@DF,AUT@EF},0,4)`; S0 `(2,1,1,0,2)` → `(D,{AUT},{AUT@BF},0,2)`. (AC 47)
Proof: run suite | test_c047 (tests.test_mapa.TestMapa.test_c047) ... ok

**C48** - WHEN `MOVER(B)` e depois `MOVER(D)` são jogados no estado inicial de S1 THEN `validar` SHALL aceitar os dois. `aplicar` SHALL produzir `(B, ∅, ∅, 0, 5)` e depois `(D,{AUT},{AUT@DF,AUT@EF},0,4)`: na chegada, a pista entra em P e as portas entram em L (T-S1-02, R2, REQ-F3-09, REQ-F3-10, REQ-TST-09). (AC 48)
Proof: run suite | test_c048 (tests.test_mapa.TestMapa.test_c048) ... ok

**C49** - IF `MOVER(F)` é pedido em A de S1 THEN `validar` SHALL devolver `(False, "sem conexão")`. O mesmo SHALL valer para `MOVER(Z)`, com um id fora do cenário. Uma ação `{"tipo": "PULAR"}` SHALL dar `(False, "ação desconhecida: PULAR")`. Nenhum dos três casos SHALL lançar exceção (T-S1-03, RNF-03, design §3.2, REQ-TST-09). (AC 49)
Proof: run suite | test_c049 (tests.test_mapa.TestMapa.test_c049) ... ok

**C50** - IF a pista está atrás da porta que a exige THEN `validar(inicial, MOVER(B))` SHALL devolver `(False, "porta AUT@AB fechada (requer AUT)")`, e o estado SHALL continuar `(A, ∅, ∅, 0, 3)`. R1 olha só o estado de origem (T-MAP-01, R1, AD-008). · Cenário em memória: aresta A–B, pista `AUT` em B, `requisitos_entrada {B: AUT}`, destino B e `E0 = 3`. (AC 50)
Proof: run suite | test_c050 (tests.test_mapa.TestMapa.test_c050) ... ok

**C51** - IF S1 começa com `E0 = 1` THEN `MOVER(B)` SHALL ser aceito, dando `(B, ∅, ∅, 0, 0)`. Em seguida, `MOVER(D)`, numa aresta sem porta, SHALL ser recusado com "energia insuficiente", e o estado SHALL continuar `(B, ∅, ∅, 0, 0)`: cada movimento custa 1 de energia, o recurso opcional que o EP sugere (T-MAP-02, R6, REQ-TST-09, DEC-08, AMB-08, SUG-07). · `validar_rota` com A-B-D e `E0 = 1` → `(False, 2, "energia insuficiente", (B,∅,∅,0,0))`. · O histórico intacto da `SessaoManual` nessa mesma recusa é conferido em T04 (critério 104). (AC 51)
Proof: run suite | test_c051 (tests.test_mapa.TestMapa.test_c051) ... ok

**C52** - IF a aresta tem porta fechada e falta energia ao mesmo tempo THEN `validar` SHALL relatar a porta. A conferência segue a ordem conexão, porta, energia (design §7.3 R1, REQ-TST-09). · S0 com `E0 = 3`, depois de A-B-A-B (estado `(B, ∅, ∅, 0, 0)`): `MOVER(F)` → "porta AUT@BF fechada (requer AUT)". (AC 52)
Proof: run suite | test_c052 (tests.test_mapa.TestMapa.test_c052) ... ok

**C53** - WHEN o jogador chega a E em S1 por A-C-E THEN o estado SHALL ser `(E,{SEQ},∅,0,4)`: `SEQ` entra em P e nenhuma porta abre, porque S1 não tem G (T-S1-08, DEC-01, AMB-01). (AC 53)
Proof: run suite | test_c053 (tests.test_mapa.TestMapa.test_c053) ... ok

**C54** - WHEN o vértice inicial tem pista THEN `estado_inicial` SHALL já trazer a pista em P e as portas que ela libera em L (R2, "também vale para o vértice inicial", REQ-F3-10). · Cenário em memória: aresta A–B, pista `AUT` em A, `requisitos_entrada {B: AUT}`, destino B, `E0 = 3`. Estado inicial: `(A,{AUT},{AUT@AB},0,3)`, e `MOVER(B)` é aceito. (AC 54)
Proof: run suite | test_c054 (tests.test_mapa.TestMapa.test_c054) ... ok

**C55** - WHEN o jogador chega a um vértice com mecanismo THEN L SHALL ganhar toda porta cujo requisito é esse mecanismo (R2, R5, DEC-03, AMB-03). · Cenário em memória: arestas A–B e A–H, porta `PAINEL` em A–B, mecanismo `PAINEL` em H, destino B, `E0 = 4`. · No estado inicial, `MOVER(B)` → "porta PAINEL@AB fechada (requer PAINEL)". · Depois de A-H-A, `MOVER(B)` é aceito, com `PAINEL@AB` em L e P vazio. (AC 55)
Proof: run suite | test_c055 (tests.test_mapa.TestMapa.test_c055) ... ok

**C56** - WHEN o jogador chega a `locais_cadeia[cadeia[k]]` com `k < len(cadeia)` THEN `k` SHALL subir 1; chegar a outro local da cadeia fora da vez SHALL deixar `k` igual (R2, design §10.4, REQ-F5-01). · Cenário em memória: arestas A–B, A–C e B–C; `cadeia ['E1','E2']`; `locais_cadeia {E1: B, E2: C}`; destino C; `E0 = 4`. · A-C → `k` 0 (C fora da vez); A-C-B → `k` 1; A-C-B-C → `k` 2, e o estado é objetivo. (AC 56)
Proof: run suite | test_c056 (tests.test_mapa.TestMapa.test_c056) ... ok

**C57** - WHEN `objetivo(s)` é consultado THEN SHALL valer só quando `pos = destino`, `requisitos_objetivo ⊆ P` e `k = len(cadeia)` (R7, REQ-GER-04). · S1 `(F,{AUT},{AUT@DF,AUT@EF},0,3)` → verdadeiro. · Cenário em memória: aresta A–F, `requisitos_objetivo [SEQ]` e nenhuma pista. Chegar a F → falso. (AC 57)
Proof: run suite | test_c057 (tests.test_mapa.TestMapa.test_c057) ... ok

**C58** - WHEN `aplicar(s, a)` roda THEN SHALL devolver `(novo_estado, registro)`, com `registro` igual a `s` e `s` intacto, e `desfazer(novo_estado, registro)` SHALL devolver `s`. Atribuir a um campo de `EstadoMapa` SHALL lançar `AttributeError` (design §1 P2, DEC-05, AMB-05, design §3.2). (AC 58)
Proof: run suite | test_c058 (tests.test_mapa.TestMapa.test_c058) ... ok

**C59** - WHEN `acoes_candidatas(s)` é pedida THEN SHALL devolver `{"tipo": "MOVER", "destino": v}` para cada vizinho de `pos`, em ordem crescente. `sucessores(fase, s)`, em `algoritmos/busca.py`, SHALL devolver só os pares `(acao, estado)` que `validar` aceita, na mesma ordem (design §3.2, design §1 P1, T-MAP-03). · S1 em A → candidatas B e C. · Sucessores: S0 `(B,∅,∅,0,3)` → A e D; S1 `(E,{SEQ},∅,0,4)` → só C; estado inicial do critério 50 → nenhum. (AC 59)
Proof: run suite | test_c059 (tests.test_mapa.TestMapa.test_c059) ... ok

**C60** - WHEN `validar_rota(fase, rota)` roda, com a rota em texto (`"A-B-F"`) ou em lista, THEN SHALL devolver `(ok, movimento, motivo, estado_final)` (T-S0-02, T-S1-04…07, REQ-F3-11 (a), REQ-F3-12). · Os movimentos são contados a partir de 1. · `estado_final` é o último estado alcançado. · S0 A-B-F → `(False, 2, "porta AUT@BF fechada (requer AUT)", (B,∅,∅,0,3))`. · S1 A-C-E-F → `(False, 3, "porta AUT@EF fechada (requer AUT)", (E,{SEQ},∅,0,4))`. · S1 A-B-D-F, A-C-D-F e A-B-D-B-D-F (5 movimentos) → `ok` verdadeiro, com `movimento` e `motivo` `None`. · S1 A-B → `(False, None, "rota termina fora do objetivo", (B,∅,∅,0,5))`. · S1 com `E0 = 2`, A-B-D-F → `(False, 3, "energia insuficiente", …)`. (AC 60)
Proof: run suite | test_c060 (tests.test_mapa.TestMapa.test_c060) ... ok

**C61** - IF a rota não começa em `inicio` THEN `validar_rota` SHALL recusar no movimento 0, com "rota não começa em A" (porta P13, R7, REQ-F3-12). · S0 B-D → `(False, 0, "rota não começa em A", …)`. (AC 61)
Proof: run suite | test_c061 (tests.test_mapa.TestMapa.test_c061) ... ok

**C62** - IF a rota continua depois do objetivo THEN `validar_rota` SHALL recusar no movimento seguinte ao que atingiu o objetivo, com "fase concluída" (porta P13, R7, AD-014, REQ-F3-12). · S1 A-B-D-F-D → `(False, 4, "fase concluída", …)`. (AC 62)
Proof: run suite | test_c062 (tests.test_mapa.TestMapa.test_c062) ... ok

**C63** - WHEN `validar_rota` recebe `exigir_objetivo=False` THEN SHALL aceitar uma rota válida que termina fora do objetivo (porta P13, R7, REQ-F3-12). · S1 A-B com `exigir_objetivo=False` → `(True, None, None, (B,∅,∅,0,5))`. (AC 63)
Proof: run suite | test_c063 (tests.test_mapa.TestMapa.test_c063) ... ok

**C64** - WHEN `aplicar(s, a, ao_evento=f)` aceita um movimento THEN `f` SHALL receber os eventos nesta ordem (AD-005, design §11.5, DEC-25): · primeiro `andar {de, para, energia}`; · depois `pista {id}`, só se a pista é nova; · depois `mecanismo {id}`, só se abriu porta; · depois um `porta {id}` por porta nova, em ordem crescente; · por último `cadeia {evidencia, k}`, se `k` subiu. · `desfazer(…, ao_evento=f)` SHALL emitir só um `andar` inverso. Refazer os eventos sobre o estado anterior SHALL dar o estado novo. · S1, `(B,∅,∅,0,5)` com `MOVER(D)` → `andar {de: B, para: D, energia: 4}`, `pista {id: AUT}`, `porta {id: AUT@DF}`, `porta {id: AUT@EF}`. · Voltar a D depois → só `andar`. · `desfazer` de B→D → `andar {de: D, para: B, energia: 5}`. · Sem observador, o estado produzido é o mesmo. (AC 64)
Proof: run suite | test_c064 (tests.test_mapa.TestMapa.test_c064) ... ok

**C65** - WHEN `rotulo(s)` e `formatar_chave(c)` são chamados THEN SHALL devolver o texto dos testes e das telas (porta P15, REQ-F3-09, REQ-F4-02): · o rótulo tem a forma `(pos,P[,L=…][,k<k>],e<e>)`; · `L=` só aparece quando L tem ao menos uma porta aberta por mecanismo e, então, lista todas as portas de L em ordem crescente; · `k` só aparece quando o cenário tem cadeia; · a chave sai sem espaços. · S1 `(D,{AUT},{AUT@DF,AUT@EF},0,4)` → "(D,{AUT},e4)"; estado inicial de S1 → "(A,∅,e6)". · Cenário do critério 55 depois de A-H → "(H,∅,L={PAINEL@AB},e3)". · S2 depois de A-H-A-B-D-B-A-H → "(H,{AUT},L={AUT@DF,AUT@FH,PAINEL@BD},e1)". · Cenário do critério 56 depois de A-C-B → "(B,∅,k1,e2)". · `formatar_chave((2,1,1,0,2))` → "(2,1,1,0,2)". (AC 65)
Proof: run suite | test_c065 (tests.test_mapa.TestMapa.test_c065) ... ok

**C66** - WHEN `validar` ou `validar_rota` recusa THEN o motivo SHALL ser `MENSAGENS[chave].format(...)`, com o catálogo de `dominio/mapa.py` (D18, AD-008, ep.txt §7, REQ-GER-04, RF11). · `MENSAGENS["abertura"]` SHALL ser igual, caractere a caractere, ao texto das linhas 357–360 de `ep.txt`. · Nesse texto, as quebras de linha do PDF dentro de uma frase viram espaço; são 3 frases. · Um teste percorre as recusas dos critérios 49–52 e 60–61 e confere que cada motivo sai de um modelo do catálogo. (AC 66)
Proof: run suite | test_c066 (tests.test_mapa.TestMapa.test_c066) ... ok

**C67** - WHEN o teste estático varre `dominio/mapa.py` e `algoritmos/busca.py` THEN SHALL achar zero ocorrências de `sorted(`, `.sort(`, `set(`, `frozenset(` e de literal ou compreensão de conjunto. A ordem vem da inserção ordenada, e as pistas e portas do estado são tuplas em ordem crescente (CLAUDE.md, tasks §0 regra 2, DEC-21). (AC 67)
Proof: run suite | test_c067 (tests.test_mapa.TestMapa.test_c067) ... ok

**C68** - WHEN a fatia fecha THEN `docs/notas/T02.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F3-01, REQ-F3-04, REQ-F3-11, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz: · o grafo não dirigido e por quê (DEC-09); · a lista de adjacência, com memória O(V+E) e vizinhos em O(grau); · as regras R1–R7; · a prova de que toda rota aceita passa por D antes de F; · a chave e as invariantes I1–I4; · onde cada coisa está no código. (AC 68)
Proof: run suite | test_c068 (tests.test_mapa.TestMapa.test_c068) ... ok

### S5 - T03 - `resolver` mostra BFS e DFS de S0 e S1 no terminal (P1)

**C69** - WHEN a BFS roda pelo `ProblemaGrafo` em G5, de A até E THEN a ordem de visita SHALL ser A, B, C, D, E e o caminho, A-C-E. G5 tem as arestas A–B, A–C, B–C, B–D e C–E e o vértice isolado Z (T-GRA-03, REQ-TST-07). (AC 69)
Proof: run suite | test_c069 (tests.test_busca.TestBusca.test_c069) ... ok

**C70** - WHEN a DFS recursiva percorre G5 a partir de A, com destino Z THEN a ordem de visita SHALL ser A, B, C, E, D, com os pais B←A, C←B, E←C e D←B. Com destino E, o caminho SHALL ser A-B-C-E (T-GRA-04). (AC 70)
Proof: run suite | test_c070 (tests.test_busca.TestBusca.test_c070) ... ok

**C71** - WHEN a `dfs_iterativa` passa pelas conferências do critério 70 THEN SHALL ser aprovada; ela usa a `Pilha` própria, marca ao desempilhar, empilha os sucessores em ordem reversa e tira o pai da entrada desempilhada (T-GRA-05, AD-007). (AC 71)
Proof: run suite | test_c071 (tests.test_busca.TestBusca.test_c071) ... ok

**C72** - IF a versão que marca ao empilhar, escrita no teste, passa pelas conferências do critério 70 THEN o teste SHALL reprová-la, porque ela visita A, B, D, C, E (T-GRA-05, AD-007). (AC 72)
Proof: run suite | test_c072 (tests.test_busca.TestBusca.test_c072) ... ok

**C73** - IF o destino é Z, isolado em G5 THEN BFS e DFS SHALL devolver `sucesso` falso depois de 5 visitas (A…E), sem laço infinito apesar do ciclo A-B-C (T-GRA-06, REQ-TST-06). (AC 73)
Proof: run suite | test_c073 (tests.test_busca.TestBusca.test_c073) ... ok

**C74** - WHEN a BFS roda de A até F no grafo ponderado de T-GRA-07 THEN SHALL devolver A-B-F, com 2 arestas e custo 11, enquanto A-C-D-F custa 3. As arestas são A–B(1), B–F(10), A–C(1), C–D(1) e D–F(1) (T-GRA-07, REQ-F3-08, DEC-08, AMB-08). (AC 74)
Proof: run suite | test_c074 (tests.test_busca.TestBusca.test_c074) ... ok

**C75** - WHEN BFS e DFS rodam no diamante dirigido A→B, A→C, B→D, C→D, com destino Z THEN a BFS SHALL visitar A, B, C, D e a DFS, A, B, D, C. Nas duas, D SHALL ser descoberto uma só vez, com pai B, e SHALL haver 1 duplicado. Com destino D, o caminho SHALL ser A-B-D (T-GRA-08). (AC 75)
Proof: run suite | test_c075 (tests.test_busca.TestBusca.test_c075) ... ok

**C76** - WHEN a BFS exata roda em S0 (`E0 = 4`) THEN SHALL devolver A-B-D-B-F (T-S0-03, DEC-23), com: · descobertos 10, visitados 10, expandidos 9, duplicados 1; · `max_fronteira` 4; · ordem de visita `(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)`. (AC 76)
Proof: run suite | test_c076 (tests.test_busca.TestBusca.test_c076) ... ok

**C77** - WHEN a DFS recursiva exata roda em S0 THEN SHALL devolver A-B-D-B-F (T-S0-03), com: · 10/10/9/1; · `prof_max` 4; · ordem de visita `(A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0) (D,{AUT},e2) (B,{AUT},e1) (A,{AUT},e0) (F,{AUT},e0)`, que é `A4 B3 A2 B1 A0 D0(AUT) D2(AUT) B1(AUT) A0(AUT) F0(AUT)`. (AC 77)
Proof: run suite | test_c077 (tests.test_busca.TestBusca.test_c077) ... ok

**C78** - IF S0 começa com `E0 = 3` THEN BFS e DFS SHALL devolver `sucesso` falso, cada uma com 6 descobertos, 6 visitados e 0 duplicados (T-S0-04). (AC 78)
Proof: run suite | test_c078 (tests.test_busca.TestBusca.test_c078) ... ok

**C79** - IF a BFS marca visitados só pela posição THEN SHALL devolver `sucesso` falso em S0 com `E0 = 4` e ainda devolver A-B-D-F em S1 (T-S0-05, DEC-23). · Essa versão é um adaptador de `Fase` escrito no teste, com `chave(s) = indice(pos)`. · O resultado prova que S0 discrimina esse erro e S1 não. (AC 79)
Proof: run suite | test_c079 (tests.test_busca.TestBusca.test_c079) ... ok

**C80** - WHEN a BFS exata roda em S1 (`E0 = 6`) THEN SHALL devolver A-B-D-F (T-S1-09, DEC-11, AMB-11, RF07, RF10, REQ-F3-06), com: · descobertos 17, visitados 11, expandidos 10, duplicados 7; · `max_fronteira` 7; · ordem de visita `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)`; · `fronteira_final` com os 6 descobertos não visitados, na ordem da fila. · `fronteira_final`: `(C,{SEQ},e3) (A,∅,e2) (D,{AUT},e2) (E,{SEQ},e2) (A,{AUT},e2) (E,{AUT,SEQ},e2)`. (AC 80)
Proof: run suite | test_c080 (tests.test_busca.TestBusca.test_c080) ... ok

**C81** - WHEN a DFS recursiva exata roda em S1 THEN SHALL devolver A-B-A-B-D-F, com 5 movimentos (T-S1-10), e com: · 16/16/15/5; · `prof_max` 6; · ordem de visita começando por `(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0)`. (AC 81)
Proof: run suite | test_c081 (tests.test_busca.TestBusca.test_c081) ... ok

**C82** - WHEN a DFS iterativa roda em S0 e S1 THEN SHALL devolver a mesma rota e a mesma `ordem_visita` da recursiva (critérios 77 e 81). Seu `max_fronteira` SHALL ser o maior tamanho da pilha (AD-007, design §7.6, §7.8, REQ-F3-05). (AC 82)
Proof: run suite | test_c082 (tests.test_busca.TestBusca.test_c082) ... ok

**C83** - WHEN a força bruta sem visitados, escrita no teste, enumera S1 até 6 movimentos THEN SHALL achar 13 rotas, encerrando cada uma no primeiro alcance do objetivo, com as mínimas A-B-D-F e A-C-D-F. A BFS SHALL devolver uma delas, com 3 movimentos (T-S1-11). · Caso forte: sem encerrar no objetivo, a contagem dá 17, e o teste com 13 reprova essa força bruta. (AC 83)
Proof: run suite | test_c083 (tests.test_busca.TestBusca.test_c083) ... ok

**C84** - WHEN BFS, DFS recursiva e DFS iterativa rodam em S1 com `E0` de 3 a 8 THEN `validar_rota` SHALL aceitar cada rota devolvida, e com `E0 = 3` a DFS SHALL devolver A-B-D-F (T-S1-12, T-S1-07, REQ-F3-12). (AC 84)
Proof: run suite | test_c084 (tests.test_busca.TestBusca.test_c084) ... ok

**C85** - IF S1 é resolvido com `E0 = 2` THEN BFS, DFS recursiva e DFS iterativa SHALL devolver `sucesso` falso (T-S1-12, T-S1-07, REQ-F3-12). (AC 85)
Proof: run suite | test_c085 (tests.test_busca.TestBusca.test_c085) ... ok

**C86** - IF o cenário do critério 50 é resolvido THEN BFS, DFS recursiva e DFS iterativa SHALL devolver `sucesso` falso, com 1 visitado (T-MAP-01). (AC 86)
Proof: run suite | test_c086 (tests.test_busca.TestBusca.test_c086) ... ok

**C87** - WHEN qualquer busca roda THEN SHALL (DEC-18, design §7.5, §7.6): · testar o objetivo ao retirar o estado da fila (BFS) ou ao entrar na chamada (DFS); · marcar o estado no índice na descoberta; · registrar como ordem de visita a ordem dos testes de objetivo. · Caso forte: a BFS com teste na descoberta, escrita no teste, dá 11 descobertos em S1 e reprova o critério 80. (AC 87)
Proof: run suite | test_c087 (tests.test_busca.TestBusca.test_c087) ... ok

**C88** - WHEN a BFS ou a DFS iterativa guarda a fronteira THEN SHALL usar a `Fila` ou a `Pilha` de `estruturas/`. Toda decisão de "já visto" SHALL passar pelo `Visitados` recebido (REQ-F3-05, RNF-02, tasks §0 regra 2). · Com um `VisitadosLista` espião, a BFS exata de S1 o consulta uma vez para cada um dos 23 sucessores gerados: 16 novos e 7 duplicados. · O teste estático do critério 67 vale também para `algoritmos/visitados.py`. (AC 88)
Proof: run suite | test_c088 (tests.test_busca.TestBusca.test_c088) ... ok

**C89** - WHEN `bfs`, `dfs` ou `dfs_iterativa` termina THEN o resultado SHALL trazer os campos abaixo. As três recebem `(fase, politica="exata", visitados=None, ao_evento=None)` (tasks §3, design §7.5, RF07, portas P17 e P19): · `sucesso`; · `rota`: `ListaDupla` de estados, montada com `inserir_inicio` seguindo os pais; · `acoes` e `metricas`; · `ordem_visita` e `ordem_descoberta`: listas de chaves; · `arvore`: lista de `NoBusca` indexada por `id`; · `fronteira_final`. (AC 89)
Proof: run suite | test_c089 (tests.test_busca.TestBusca.test_c089) ... ok

**C90** - WHEN uma busca termina THEN `metricas` SHALL trazer os 12 nomes do tasks §3 (RF10, REQ-MET-01, DEC-11, design §7.8): · `prof_max` SHALL ser `None` na BFS, e `max_fronteira`, `None` na DFS recursiva; · `altura_avl`, `rotacoes` e `rotacoes_primitivas` SHALL vir de `visitados.metricas_indice()`; com `VisitadosLista`, são 0, `{LL: 0, RR: 0, LR: 0, RL: 0}` e 0; · `tempo_ms` SHALL ser um número ≥ 0. · BFS exata: S0 tem `comprimento` 4 e `energia_gasta` 4; S1, 3 e 3. Sem solução, os dois são `None`. (AC 90)
Proof: run suite | test_c090 (tests.test_busca.TestBusca.test_c090) ... ok

**C91** - WHEN `medir(busca, fase, r=5, relogio=...)` roda THEN SHALL devolver a mediana dos r tempos, em ms, calculada sem `sorted` (design §7.8, REQ-F3-07). · Relógio falso com durações de 5, 1, 9, 3 e 7 ms → 5.0. (AC 91)
Proof: run suite | test_c091 (tests.test_busca.TestBusca.test_c091) ... ok

**C92** - WHEN a busca descobre um estado THEN `arvore` SHALL ganhar um `NoBusca(id, chave, chave_pai, pai, acao, profundidade, ordem_descoberta, ordem_visita, estado)` (design §3.1, §7.7, REQ-F5-09): · `id` começa em 0, na ordem de descoberta; · `ordem_descoberta = id + 1`; · `ordem_visita` começa em 1, ou é `None` para estado não visitado; · uma chave repetida SHALL conservar o primeiro pai. · BFS exata de S1: o nó 4 tem chave `(3,1,3,0,4)`, `pai` 1, ação `MOVER D`, profundidade 2 e `ordem_visita` 5. · BFS exata de S0: o pai de `(D,{AUT},e0)` é `(B,∅,e1)`, não `(B,{AUT},e1)`. (AC 92)
Proof: run suite | test_c092 (tests.test_busca.TestBusca.test_c092) ... ok

**C93** - WHEN a árvore da BFS exata de S0 é impressa THEN SHALL sair em pré-ordem, um nó por linha, com 2 espaços por nível, em 10 linhas. A contagem por nível SHALL ser 1, 1, 2, 2, 4 (design §7.7 (a)(b), REQ-F5-09). · As linhas, em ordem: `(A,∅,e4)`, `  (B,∅,e3)`, `    (A,∅,e2)`, `      (B,∅,e1)`, `        (A,∅,e0)`, `        (D,{AUT},e0)`, `    (D,{AUT},e2)`, `      (B,{AUT},e1)`, `        (A,{AUT},e0)`, `        (F,{AUT},e0)`. (AC 93)
Proof: run suite | test_c093 (tests.test_busca.TestBusca.test_c093) ... ok

**C94** - WHEN `arvore_sem_visitados(fase, profundidade)` conta os nós por nível THEN SHALL tratar os estados-objetivo como folhas e dar (design §7.7 (c), REQ-F5-10): · 1, 1, 2, 2, 5 em S0, até a profundidade 4; · 1, 2, 5, 11, 23, 52, 105 em S1, até a profundidade 6. · Caso forte: as folhas-objetivo de S1 são 2 no nível 3 e 11 no nível 5, que são as 13 rotas do critério 83. Expandindo os objetivos, o nível 6 daria 151. (AC 94)
Proof: run suite | test_c094 (tests.test_busca.TestBusca.test_c094) ... ok

**C95** - WHEN `alcancaveis(fase, expandir_objetivo=True)` roda THEN SHALL devolver os estados alcançáveis na ordem de descoberta e o número de configurações `(pos, P, L, k)` (design §7.4, D16, REQ-F5-06): · S0: 10 estados e 6 configurações; · S1: 37 estados e 18 configurações. · Nos 37 estados de S1, I1–I4 SHALL valer. As 37 chaves SHALL ser distintas e desfeitas por `estado_da_chave`, e os 37 rótulos SHALL ser distintos. (AC 95)
Proof: run suite | test_c095 (tests.test_busca.TestBusca.test_c095) ... ok

**C96** - WHEN a busca recebe `ao_evento` THEN SHALL emitir primeiro `descobrir {no: 0, pai: None, acao: None, chave, profundidade: 0}`. Depois, por nó visitado (AD-005, design §11.5, DEC-25): · `visitar {no}`; · em seguida, `objetivo {no}`, ou `expandir {no}` com um `descobrir` ou um `duplicado {chave, de}` por sucessor. · O número de eventos de cada tipo SHALL ser igual à métrica correspondente. Os `visitar` SHALL seguir `ordem_visita`, e os `pai` SHALL refazer `arvore`. Sem observador, o resultado SHALL ser o mesmo. · BFS exata de S1: 17 `descobrir`, 11 `visitar`, 10 `expandir`, 7 `duplicado` e 1 `objetivo`. · Depois dos 19 primeiros eventos: 8 descobertos, 5 visitados, 4 expandidos e 2 duplicados. (AC 96)
Proof: run suite | test_c096 (tests.test_busca.TestBusca.test_c096) ... ok

**C97** - WHEN o código da DFS recursiva é lido THEN SHALL trazer os comentários "caso-base: sucesso", "chamada recursiva", "propaga o sucesso" e "caso-base: falha". Um teste com `inspect.getsource` os procura (REQ-F5-08, design §7.6). (AC 97)
Proof: run suite | test_c097 (tests.test_busca.TestBusca.test_c097) ... ok

**C98** - WHEN `Visitados` é usado THEN SHALL oferecer (tasks §3, D14, RF08, DEC-04): · `contem(chave) -> bool`; · `adicionar(chave, no) -> bool`, que devolve `False` e mantém o primeiro nó quando a chave já está; · `dominado(chave) -> bool`; · `tamanho()`, `obter(chave)` e `metricas_indice()`. · `VisitadosLista` SHALL implementá-los com busca linear. · Depois de `adicionar((3,1,0,0,6), n1)`, `dominado` dá: `(3,1,0,0,5)` → verdadeiro; `(3,1,0,0,6)` → verdadeiro; `(3,1,0,0,7)` → falso; `(3,2,0,0,0)` → falso. · `adicionar((3,1,0,0,6), n2)` → falso, e `obter((3,1,0,0,6))` continua `n1`. (AC 98)
Proof: run suite | test_c098 (tests.test_busca.TestBusca.test_c098) ... ok

**C99** - WHEN o usuário roda `python3 -m urna_logica resolver s0 bfs` THEN a saída SHALL conter "rota: A-B-D-B-F", a ordem de visita do critério 76 e "descobertos 10", "visitados 10", "expandidos 9" e "duplicados 1". O processo SHALL sair com 0 (tasks §1, design §7.9, DEC-06). · `resolver s1 bfs` → "rota: A-B-D-F", "descobertos 17", "visitados 11", "expandidos 10", "duplicados 7" e "max_fronteira 7". · `resolver s1 dfs` → "rota: A-B-A-B-D-F", 16/16/15/5 e "prof_max 6". · `resolver s1 dfs_iterativa` → "rota: A-B-A-B-D-F". · `--arvore` acrescenta, em S0, as 10 linhas do critério 93 e "nós por nível: 1 1 2 2 4". (AC 99)
Proof: run suite | test_c099 (tests.test_busca.TestBusca.test_c099) ... ok

**C100** - IF `resolver` recebe cenário, algoritmo ou política fora dos aceitos THEN SHALL escrever a mensagem no stderr e sair com 2; o mesmo vale quando faltam argumentos (RNF-03): · "cenário desconhecido: s9 (aceitos: s0, s1)" em S5; a lista dos aceitos segue a ordem fixa s0, s1, s2, s3, custodia e traz só os cenários cujo arquivo já existe em `dados/`, e o teste monta a lista esperada pela mesma regra, para continuar valendo quando S18, S21 e S26 acrescentam `custodia`, `s2` e `s3`; · "algoritmo desconhecido: xyz (aceitos: bfs, dfs, dfs_iterativa)"; · "política desconhecida: abc (aceitas: exata)"; · o uso, quando faltam argumentos. · Para um resultado sem solução (T-S0-04), o texto que `resolver` imprime SHALL trazer "rota: sem solução". (AC 100)
Proof: run suite | test_c100 (tests.test_busca.TestBusca.test_c100) ... ok

**C101** - WHEN a fatia fecha THEN `docs/notas/T03.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F3-07, REQ-F3-08, REQ-GER-07, REQ-F5-08, REQ-F5-10, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz: · BFS × DFS em S0 e S1: ordem, visitados e tempo; · as condições (i)–(iv) em que a BFS dá o menor número de arestas, e o contraexemplo de T-GRA-07; · por que a BFS foi escolhida para o desafio do mapa; · o caso-base e o retorno da DFS; · o crescimento da árvore sem visitados, e por que a busca para na primeira solução; · onde está cada função. (AC 101)
Proof: run suite | test_c101 (tests.test_busca.TestBusca.test_c101) ... ok

### S6 - T04 - S0 e S1 jogáveis no terminal, com desfazer e selos em memória (P1)

**C102** - WHEN `Progresso()` é criado THEN `selos` SHALL ser `[]`, e `conceder(i)` SHALL devolver `True` e inserir `i` em ordem crescente na primeira vez e devolver `False` nas seguintes (AD-006, REQ-GER-11, REQ-GER-12). · `conceder(3)` → `True` e `[3]`; `conceder(1)` → `[1, 3]`. · `conceder(3)` de novo → `False`, e os selos continuam `[1, 3]`. (AC 102)
Proof: run suite | test_c102 (tests.test_sessao.TestSessao.test_c102) ... ok

**C103** - IF `conceder(i)` recebe `i` fora de 1–5 THEN o `Progresso` SHALL lançar `ValueError` (AD-006, REQ-GER-11). · `conceder(6)` e `conceder(0)` → `ValueError`. (AC 103)
Proof: run suite | test_c103 (tests.test_sessao.TestSessao.test_c103) ... ok

**C104** - IF o jogador tenta uma jogada inválida THEN `SessaoManual.jogar` SHALL devolver `Resposta("BLOQUEADO", motivo, None)` e deixar estado, histórico e trilha como estavam (T-SES-01, RF11, REQ-GER-04, REQ-TST-09). · S0 depois de B (`(B,∅,∅,0,3)`): `MOVER(F)` → BLOQUEADO "porta AUT@BF fechada (requer AUT)", com 1 registro no histórico e a trilha [B]. · Cenário do critério 50: `MOVER(B)` → BLOQUEADO, com o histórico vazio. · S1 com `E0 = 1`: B é aceito; D → BLOQUEADO "energia insuficiente", com o estado `(A,∅,∅,0,1)` no histórico. (AC 104)
Proof: run suite | test_c104 (tests.test_sessao.TestSessao.test_c104) ... ok

**C105** - WHEN o jogador faz três movimentos aceitos e depois três `desfazer` THEN a sessão SHALL voltar ao estado inicial, com histórico e trilha vazios. Cada `desfazer` SHALL tirar o último passo da trilha com `remover_fim` (T-SES-02, REQ-GER-06, DEC-05). · S1: B, A, C e três `desfazer` → `(A, ∅, ∅, 0, 6)`. `remover_fim` devolve C, depois A, depois B. (AC 105)
Proof: run suite | test_c105 (tests.test_sessao.TestSessao.test_c105) ... ok

**C106** - IF o jogador pede `desfazer` com o histórico vazio THEN a sessão SHALL devolver `Resposta("BLOQUEADO", "nada a desfazer", None)`, sem lançar exceção e sem mudar nada (T-SES-03, RNF-03). (AC 106)
Proof: run suite | test_c106 (tests.test_sessao.TestSessao.test_c106) ... ok

**C107** - WHEN o jogador pede `reiniciar` THEN a sessão SHALL voltar ao estado inicial da fase, com histórico e trilha vazios, sem tocar outras sessões nem os selos (T-SES-04, REQ-GER-05, RF02). · Montagem: um `Progresso` com selos [1, 2], uma sessão de S0 com B e D e outra sessão de S1 com B. · `reiniciar` na primeira → `(A, ∅, ∅, 0, 4)`. · A sessão de S1 continua em `(B, ∅, ∅, 0, 5)`, e os selos continuam [1, 2]. (AC 107)
Proof: run suite | test_c107 (tests.test_sessao.TestSessao.test_c107) ... ok

**C108** - WHEN o jogador chega a F com `AUT` em S1 (B, D, F) THEN `jogar` SHALL devolver `Resposta("OBJETIVO", None, None)`, e `concluida` SHALL ficar verdadeira (T-SES-05, REQ-GER-04, R7). (AC 108)
Proof: run suite | test_c108 (tests.test_sessao.TestSessao.test_c108) ... ok

**C109** - WHILE a fase está concluída, WHEN o jogador tenta mover ou `desfazer` THEN a sessão SHALL devolver BLOQUEADO "fase concluída", sem mudar estado, histórico nem trilha. `reiniciar` e `estado` SHALL continuar valendo, e nenhum selo SHALL ser retirado (T-SES-05, AD-014). (AC 109)
Proof: run suite | test_c109 (tests.test_sessao.TestSessao.test_c109) ... ok

**C110** - WHEN a sessão é criada THEN `historico` SHALL ser uma `Pilha` cujo registro, no mapa, é o estado anterior. `trilha` SHALL ser uma `ListaDupla` com o destino de cada movimento aceito, sem o vértice inicial (REQ-GER-06, DEC-05, design §3.2). (AC 110)
Proof: run suite | test_c110 (tests.test_sessao.TestSessao.test_c110) ... ok

**C111** - IF `aplicar` da fase devolve o registro `None` para uma jogada aceita THEN `SessaoManual.jogar` SHALL devolver ACEITO sem empilhar nada, com `historico.tamanho()` igual ao de antes (design §3.2, §5.7, DEC-05, AD-002) · Fase de teste, escrita no teste, com a ação `{"tipo": "MARCAR"}` aceita e `aplicar` devolvendo `(estado, None)`: `jogar(MARCAR)` → ACEITO e `historico.tamanho()` 0; o `desfazer` seguinte → BLOQUEADO "nada a desfazer". · Caso forte: uma sessão que empilha `None` faz o `desfazer` seguinte chamar `fase.desfazer(s, None)`, e o teste pega a chamada. · A Fase 1 (S13) devolve `None` nas escolhas, em `VALIDAR` e em `COMPARAR_ALGORITMOS`, e conta com esta regra. (AC 111)
Proof: run suite | test_c111 (tests.test_sessao.TestSessao.test_c111) ... ok

**C112** - WHEN `saidas()` é pedida THEN SHALL devolver `(acao, ok, motivo)` para cada ação candidata, na ordem de `acoes_candidatas`, com `ok` e `motivo` vindos de `validar`. Com a fase concluída, cada saída SHALL ser `(acao, False, "fase concluída")` (RF02, design §11.2, §11.4). · S0 em `(B,∅,∅,0,3)` → A livre, D livre, F `(False, "porta AUT@BF fechada (requer AUT)")`. (AC 112)
Proof: run suite | test_c112 (tests.test_sessao.TestSessao.test_c112) ... ok

**C113** - WHEN `jogar` devolve OBJETIVO THEN a sessão SHALL chamar `fase.selo(sessao)` (AD-006, REQ-GER-12, design §9): · se vier um número e houver `Progresso`, SHALL chamar `conceder`; · SHALL emitir `selo {i}` só quando o selo é novo; · no mapa, `selo` SHALL devolver `None` em S0 e S1. · S1 até F → os selos continuam `[]`, e não sai evento `selo`. (AC 113)
Proof: run suite | test_c113 (tests.test_sessao.TestSessao.test_c113) ... ok

**C114** - WHEN `jogar`, `desfazer` ou `reiniciar` roda THEN a sessão SHALL chamar `ao_registrar(acao, resultado)`, se ele existir. Para os dois comandos, a ação é `{"tipo": "DESFAZER"}` ou `{"tipo": "REINICIAR"}`. A sessão SHALL também passar o `ao_evento` de `jogar` e de `desfazer` para `aplicar` e `desfazer` da fase (AD-005, AD-006, REQ-GER-06, DEC-25). · S1 com B, `desfazer` e `reiniciar` → 3 chamadas: (`MOVER B`, ACEITO), (`DESFAZER`, ACEITO) e (`REINICIAR`, ACEITO). (AC 114)
Proof: run suite | test_c114 (tests.test_sessao.TestSessao.test_c114) ... ok

**C115** - WHEN a sessão manual percorre o fecho jogável THEN as jogadas que ela aceita SHALL ser as de `sucessores`, com os mesmos estados. Nos estados-objetivo, toda jogada SHALL receber "fase concluída" (T-INT-01, REQ-TST-10, design §1 P1, D16). · O fecho jogável são os estados alcançados jogando desde o início, sem expandir estados-objetivo. · Em cada estado, a sessão testa todas as ações candidatas e um `MOVER` para cada vértice do cenário. · S0: 10 estados; S1: 37 estados. O S2 entra no critério 334. (AC 115)
Proof: run suite | test_c115 (tests.test_sessao.TestSessao.test_c115) ... ok

**C116** - WHEN `python3 -m urna_logica --texto` lê o roteiro do teste THEN a saída SHALL mostrar, nesta ordem, ACEITO, "BLOQUEADO: porta AUT@BF fechada (requer AUT)", ACEITO, ACEITO e OBJETIVO, e o processo SHALL sair com 0; o roteiro, pela entrada padrão, é `3`, `s0`, `B`, `F`, `D`, `B`, `F`, `voltar`, `0` (tasks §1, RF02, RF11, REQ-GER-09). · A jogada aceita o id do vértice em qualquer caixa (`b`) e também `mover B`. · Os comandos da fase são `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`. · `pular` → "comando desconhecido: pular". · Opção `9` no menu → "opção inválida: escolha 3 ou 0" (a mensagem lista as opções que o menu tiver, em ordem crescente, e o teste a monta pela mesma regra, para continuar valendo quando S14, S19 e S24 acrescentam as opções 1, 2 e 4). (AC 116)
Proof: run suite | test_c116 (tests.test_sessao.TestSessao.test_c116) ... ok

**C117** - IF a entrada padrão acaba (EOF) com `python3 -m urna_logica --texto` aberto THEN o processo SHALL sair com 0 (tasks §1, RF02, RF11, REQ-GER-09). (AC 117)
Proof: run suite | test_c117 (tests.test_sessao.TestSessao.test_c117) ... ok

**C118** - WHEN `interface/telas.py` desenha a tela da Fase 3 THEN SHALL mostrar (design §11.2, RF02, REQ-GER-09): · o sobretítulo "FASE 3 · O MAPA DAS SEÇÕES"; · os selos `[1 ][2 ][3 ][4 ][5 ]`, com ✓ nos ganhos; · o desenho ASCII do cenário; · posição, pistas, portas liberadas e energia ("3 de 4"); · a trilha a partir do inicial (`A → B`); · as saídas, com o motivo das fechadas ("F: porta AUT@BF fechada (requer AUT)"); · o resultado da última jogada. · Ao entrar na fase, a tela mostra a abertura de `MENSAGENS["abertura"]`. · `ajuda` mostra os comandos e os textos de recusa de `MENSAGENS`, de `mapa.py` e de `sessao.py`. (AC 118)
Proof: run suite | test_c118 (tests.test_sessao.TestSessao.test_c118) ... ok

**C119** - WHEN o teste estático varre os quatro módulos da sessão e da CLI THEN SHALL achar zero `sorted(`, `.sort(`, `set(`, `frozenset(` e literal ou compreensão de conjunto. Os módulos são `dominio/sessao.py`, `dominio/progresso.py`, `interface/cli.py` e `interface/telas.py` (CLAUDE.md, tasks §0 regra 2, RNF-02). (AC 119)
Proof: run suite | test_c119 (tests.test_sessao.TestSessao.test_c119) ... ok

**C120** - WHEN a fatia fecha THEN `docs/notas/T04.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-GER-06, REQ-TST-10, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz: · a pilha do desfazer, com O(1) por operação (DEC-05); · a trilha na `ListaDupla` e o `remover_fim`; · por que o modo manual e o solver usam as mesmas regras (T-INT-01); · onde está cada parte. (AC 120)
Proof: run suite | test_c120 (tests.test_sessao.TestSessao.test_c120) ... ok

### S7 - T05 - a AVL de `[10,20,30,40,50,25]` gira RR(10), RR(30), RL(20), termina em `30(20(10,25),40(—,50))` e entrega cada passo ao observador (P1)

**C121** - WHEN uma `AVL()` é criada THEN a `AVL` SHALL ter `altura()` 0, `tamanho()` 0, `em_ordem()` `[]`, `teto(1)` `None`, `desenhar()` `''`, `rotacoes` `{'LL': 0, 'RR': 0, 'LR': 0, 'RL': 0}` e `rotacoes_primitivas` 0 (design §4.4 "nulo = 0"; DEC-22; AD-002) · caso forte: `rotacoes` sem as quatro chaves desde o início dá `KeyError` quando T-S1-13 lê `RL`. (AC 121)
Proof: run suite | test_c121 (tests.test_avl.TestAvl.test_c121) ... ok

**C122** - WHEN 30, 20, 10 são inseridos THEN a `AVL` SHALL fazer 1 rotação LL na chave 30 (evento `rotacao` com `no` 30) e ficar com raiz 20, `em_ordem()` `[10, 20, 30]`, `altura()` 2, `rotacoes` `{'LL': 1, 'RR': 0, 'LR': 0, 'RL': 0}` e `rotacoes_primitivas` 1 (T-AVL-01; REQ-F4-04 "simples à direita"; DEC-22) (AC 122)
Proof: run suite | test_c122 (tests.test_avl.TestAvl.test_c122) ... ok

**C123** - WHEN 10, 20, 30 são inseridos THEN a `AVL` SHALL fazer 1 rotação RR na chave 10 e ficar com raiz 20, `altura()` 2, `rotacoes` `{'LL': 0, 'RR': 1, 'LR': 0, 'RL': 0}` e `rotacoes_primitivas` 1 (T-AVL-02; REQ-F4-04 "simples à esquerda"; DEC-22) (AC 123)
Proof: run suite | test_c123 (tests.test_avl.TestAvl.test_c123) ... ok

**C124** - WHEN 30, 10, 20 são inseridos THEN a `AVL` SHALL fazer a rotação dupla LR na chave 30 e ficar com raiz 20, `altura()` 2, `rotacoes` `{'LL': 0, 'RR': 0, 'LR': 1, 'RL': 0}` e `rotacoes_primitivas` 2 (T-AVL-03; REQ-F4-04 "duplas"; DEC-22) (AC 124)
Proof: run suite | test_c124 (tests.test_avl.TestAvl.test_c124) ... ok

**C125** - WHEN 10, 30, 20 são inseridos THEN a `AVL` SHALL fazer a rotação dupla RL na chave 10 e ficar com raiz 20, `altura()` 2, `rotacoes` `{'LL': 0, 'RR': 0, 'LR': 0, 'RL': 1}` e `rotacoes_primitivas` 2 (T-AVL-04; REQ-F4-04; DEC-22) (AC 125)
Proof: run suite | test_c125 (tests.test_avl.TestAvl.test_c125) ... ok

**C126** - WHEN 10, 20, 30, 40, 50, 25 são inseridos THEN a `AVL` SHALL fazer RR na chave 10, RR na chave 30 e RL na chave 20, nesta ordem, e terminar com a forma `30(20(10,25),40(—,50))`, `altura()` 3, `tamanho()` 6, `rotacoes` `{'LL': 0, 'RR': 2, 'LR': 0, 'RL': 1}` e `rotacoes_primitivas` 4 (T-AVL-05; REQ-F4-04; DEC-22) (AC 126)
Proof: run suite | test_c126 (tests.test_avl.TestAvl.test_c126) ... ok

**C127** - WHEN `desenhar()` é chamado na árvore de T-AVL-05 THEN o texto SHALL trazer um nó por linha, em pré-ordem, com 4 espaços por nível, cada nó como `chave (h H, fb F)` e `—` na vaga vazia que tem irmão (T-AVL-05 "`desenhar()` mostra h e fb de cada nó"; REQ-F4-05; design §4.4; AD-002) · texto exato: `'30 (h 3, fb 0)\n    20 (h 2, fb 0)\n        10 (h 1, fb 0)\n        25 (h 1, fb 0)\n    40 (h 2, fb −1)\n        —\n        50 (h 1, fb 0)'`; fb positivo com `+` e negativo com `−` (U+2212), como em T-AVL-03/04 e T-F4-09. (AC 127)
Proof: run suite | test_c127 (tests.test_avl.TestAvl.test_c127) ... ok

**C128** - WHEN `desenhar(nos)` recebe o retrato do `desbalanceado` da RL na chave 20 de T-AVL-05 THEN o texto SHALL mostrar a árvore antes da rotação, no mesmo formato de `desenhar()` (ep §8.3; REQ-F4-05; REQ-F4-09; AD-005) · texto exato: `'20 (h 4, fb −2)\n    10 (h 1, fb 0)\n    40 (h 3, fb +1)\n        30 (h 2, fb +1)\n            25 (h 1, fb 0)\n            —\n        50 (h 1, fb 0)'`. (AC 128)
Proof: run suite | test_c128 (tests.test_avl.TestAvl.test_c128) ... ok

**C129** - WHEN `buscar(25)` é chamado na árvore de T-AVL-05, com cada chave inserida com um valor próprio, THEN a `AVL` SHALL devolver `(valor de 25, 3)`, contando como passos os nós comparados 30, 20 e 25 (T-AVL-06; REQ-F4-03; REQ-TST-08 "busca existente/inexistente") · caso forte: contar arestas dá 2. (AC 129)
Proof: run suite | test_c129 (tests.test_avl.TestAvl.test_c129) ... ok

**C130** - IF `buscar(35)` é chamado na mesma árvore THEN a `AVL` SHALL devolver `(None, 2)`, depois de comparar 30 e 40 (T-AVL-06; REQ-F4-03; REQ-TST-08 "busca existente/inexistente") (AC 130)
Proof: run suite | test_c130 (tests.test_avl.TestAvl.test_c130) ... ok

**C131** - WHEN `teto` é consultado na mesma árvore THEN a `AVL` SHALL devolver `teto(35)` = 40, `teto(25)` = 25, `teto(5)` = 10 e `teto(51)` = `None` (T-AVL-06; design §4.4 "menor chave ≥ dada") · caso forte: um `teto` estritamente maior acerta 35 e 51 e erra 25. (AC 131)
Proof: run suite | test_c131 (tests.test_avl.TestAvl.test_c131) ... ok

**C132** - IF a chave 25 é inserida de novo, com outro valor, THEN `inserir` SHALL devolver `False`, e `tamanho()` 6, `altura()` 3, `rotacoes` `{'LL': 0, 'RR': 2, 'LR': 0, 'RL': 1}`, `rotacoes_primitivas` 4 e o valor de `buscar(25)` SHALL continuar os de antes (T-AVL-07; REQ-TST-08 "chave duplicada"; design §4.4) (AC 132)
Proof: run suite | test_c132 (tests.test_avl.TestAvl.test_c132) ... ok

**C133** - WHEN a chave 7 é inserida com valor `None` THEN `contem(7)` SHALL ser `True`, `contem(8)` `False` e `buscar(7)` SHALL devolver `(None, 1)` (design §7.6, que guarda chave sem valor; AD-002) · caso forte: `contem` deduzido do valor de `buscar` responde `False` para o 7. (AC 133)
Proof: run suite | test_c133 (tests.test_avl.TestAvl.test_c133) ... ok

**C134** - WHEN `(3,1,0,0,4)` e `(3,0,0,0,4)` são inseridas THEN as duas inserções SHALL devolver `True` e `tamanho()` SHALL ser 2, porque são a mesma posição 3 com máscaras de pista diferentes (T-AVL-10; REQ-F4-02; REQ-TST-08 "mesma posição com pistas diferentes") (AC 134)
Proof: run suite | test_c134 (tests.test_avl.TestAvl.test_c134) ... ok

**C135** - IF `(3,1,0,0,4)` é inserida de novo THEN `inserir` SHALL devolver `False` e `tamanho()` SHALL continuar 2 (T-AVL-10; REQ-TST-08 "chave duplicada") (AC 135)
Proof: run suite | test_c135 (tests.test_avl.TestAvl.test_c135) ... ok

**C136** - WHEN `(3,1,0,0,6)` também é inserida THEN `teto((3,1,0,0,5))` SHALL devolver `(3,1,0,0,6)` (T-AVL-10; design §8.2) (AC 136)
Proof: run suite | test_c136 (tests.test_avl.TestAvl.test_c136) ... ok

**C137** - WHEN uma `AVL(ao_evento=f)` recebe 10, 20 e 30 THEN `f` SHALL receber, nesta ordem, eventos dos tipos `inserir`, `arvore`, `inserir`, `arvore`, `inserir`, `desbalanceado`, `rotacao`, `arvore`, cada um um `dict` com o tipo em `t`, e o `inserir` do 10 SHALL trazer `caminho` `[]` (design §11.5; tasks §3, Eventos; AD-005) (AC 137)
Proof: run suite | test_c137 (tests.test_avl.TestAvl.test_c137) ... ok

**C138** - WHEN uma `AVL(ao_evento=f)` recebe 10, 20, 30, 40, 50, 25 THEN `f` SHALL receber três `rotacao`, `{t: 'rotacao', caso: 'RR', no: 10}`, `{t: 'rotacao', caso: 'RR', no: 30}` e `{t: 'rotacao', caso: 'RL', no: 20}`, nesta ordem, cada uma logo depois de um `desbalanceado` no mesmo nó com `fb` −2, e o `inserir` da chave 25 SHALL trazer `caminho` `[20, 40, 30]` (T-AVL-05; design §11.5; AD-005; espelho de T-WEB-04) (AC 138)
Proof: run suite | test_c138 (tests.test_avl.TestAvl.test_c138) ... ok

**C139** - IF a chave 20 é inserida de novo numa `AVL(ao_evento=f)` com 10, 20, 30 THEN `f` SHALL receber só `{t: 'inserir', chave: 20, caminho: [20]}` e `{t: 'repetida', chave: 20}`, sem `arvore` (T-AVL-07; design §11.5; AD-005) (AC 139)
Proof: run suite | test_c139 (tests.test_avl.TestAvl.test_c139) ... ok

**C140** - WHEN 10, 20, 30 são inseridos THEN `retrato()` e o `nos` do último `arvore` SHALL ser `[{chave: 20, h: 2, fb: 0, esq: 10, dir: 30}, {chave: 10, h: 1, fb: 0, esq: None, dir: None}, {chave: 30, h: 1, fb: 0, esq: None, dir: None}]` (design §11.5; AD-005; AD-002) (AC 140)
Proof: run suite | test_c140 (tests.test_avl.TestAvl.test_c140) ... ok

**C141** - WHEN 30, 10, 20 são inseridos com observador THEN o `nos` do `desbalanceado` na chave 30 SHALL dar fb(30) = +2 e fb(10) = −1 (T-AVL-03; REQ-F4-05; AD-005) (AC 141)
Proof: run suite | test_c141 (tests.test_avl.TestAvl.test_c141) ... ok

**C142** - WHEN 10, 30, 20 são inseridos com observador THEN o `nos` do `desbalanceado` na chave 10 SHALL dar fb(10) = −2 e fb(30) = +1 (T-AVL-04; REQ-F4-05; AD-005) (AC 142)
Proof: run suite | test_c142 (tests.test_avl.TestAvl.test_c142) ... ok

**C143** - WHEN 50 entra numa `AVL(ao_evento=f)` que já tem 10, 20, 30, 40 THEN o `nos` do `desbalanceado` na chave 30 SHALL dar h e fb pela forma da árvore naquele instante: 20 (h 4, fb −2), 10 (h 1, fb 0), 30 (h 3, fb −2), 40 (h 2, fb −1), 50 (h 1, fb 0) (REQ-F4-05; AD-005; AD-002) · caso forte: ler a altura guardada dá h 3 para a raiz 20, que ainda não foi recalculada. (AC 143)
Proof: run suite | test_c143 (tests.test_avl.TestAvl.test_c143) ... ok

**C144** - WHEN as inserções de T-AVL-03 e de T-AVL-05 rodam sem observador THEN `rotacoes`, `rotacoes_primitivas`, `altura()`, `tamanho()` e `em_ordem()` SHALL ser idênticos aos da execução com observador (DEC-25; design §11.5) (AC 144)
Proof: run suite | test_c144 (tests.test_avl.TestAvl.test_c144) ... ok

**C145** - WHEN uma `AVL(ao_evento=f)` recebe 10, 20, 30, 40, 50, 25 THEN o número de `rotacao` de cada caso SHALL ser igual a `rotacoes`, `rotacoes_primitivas` SHALL valer LL + RR + 2 × (LR + RL) = 4, e cada nó do `nos` de todo `arvore` SHALL ter |fb| ≤ 1 e h = 1 + maior h dos filhos (design §11.5; DEC-22; espelho de T-WEB-04) (AC 145)
Proof: run suite | test_c145 (tests.test_avl.TestAvl.test_c145) ... ok

**C146** - WHEN esta fatia termina THEN `docs/notas/T05.md` SHALL ter a seção "Para explicar na apresentação" com as convenções (nulo 0, folha 1, fb = altura(esq) − altura(dir), caso nomeado pelo caminho da inserção, dupla = 2 primitivas), os desenhos antes e depois da RL na chave 20 de T-AVL-05 (saídas de `desenhar(nos)` e de `desenhar()`), `buscar(25)` com 3 passos e `buscar(35)` sem achar em 2, e onde está o código, e `docs/uso_iag.md` SHALL ganhar a linha da fatia, numerada e com as cinco colunas do EP §14.4 (REQ-F4-05; REQ-F4-09; ep §8.1 e §8.3; REQ-IAG-01; tasks §0 regras 4 e 5) (AC 146)
Proof: run suite | test_c146 (tests.test_avl.TestAvl.test_c146) ... ok

### S8 - T05 - 150 árvores aleatórias passam em `verificar_invariantes`, 0…9999 crescente dá altura 14 e três árvores corrompidas são acusadas (P1)

**C147** - WHEN, para cada semente 1…50 e n ∈ {10, 100, 1000}, uma permutação de 0…n−1 feita no teste por Fisher–Yates só com `Random(semente).random()` é inserida THEN `verificar_invariantes()` SHALL devolver `(True, …)`, `em_ordem()` SHALL ser 0…n−1, `tamanho()` n e `altura()` SHALL ficar ≤ 1,4405·log₂(n+2) − 0,3277, isto é ≤ 4, ≤ 9 e ≤ 14 (T-AVL-08; REQ-F4-07; DEC-21; RNF-04) (AC 147)
Proof: run suite | test_c147 (tests.test_arvore_busca.TestArvoreBusca.test_c147) ... ok

**C148** - WHEN 0…9999 são inseridos em ordem crescente THEN `altura()` SHALL ser 14 e `tamanho()` 10000 (T-AVL-09; REQ-F4-07; design §4.4) (AC 148)
Proof: run suite | test_c148 (tests.test_arvore_busca.TestArvoreBusca.test_c148) ... ok

**C149** - IF a raiz da árvore de 10, 20, 30 recebe à mão `altura` 5 THEN `verificar_invariantes()` SHALL devolver `(False, msg)`, com `msg` citando `A2` e a chave 20 (design §4.4, A2; AD-002) (AC 149)
Proof: run suite | test_c149 (tests.test_arvore_busca.TestArvoreBusca.test_c149) ... ok

**C150** - IF a árvore `20(10,30)` recebe à mão o 25 como filho direito de 10, com as alturas recalculadas (10 com h 2, 20 com h 3), THEN `verificar_invariantes()` SHALL devolver `(False, msg)`, com `msg` citando `A1` e a chave 25 (design §4.4, A1; AD-002) · caso forte: conferir só pai e filho aprova essa árvore (10 < 20, 25 > 10, 30 > 20). (AC 150)
Proof: run suite | test_c150 (tests.test_arvore_busca.TestArvoreBusca.test_c150) ... ok

**C151** - IF a cadeia 1 → 2 → 3, cada um filho direito do anterior, é montada à mão com as alturas verdadeiras (3, 2, 1) THEN `verificar_invariantes()` SHALL devolver `(False, msg)`, com `msg` citando `A3` e a chave 1 (design §4.4, A3; AD-002) (AC 151)
Proof: run suite | test_c151 (tests.test_arvore_busca.TestArvoreBusca.test_c151) ... ok

**C152** - WHEN uma `AVL(ao_evento=f)` recebe 10, 20, 30, 40, 50, 25 e, depois, as permutações de T-AVL-08 com n = 100 e sementes 1…5 THEN, a cada `arvore` recebido, `verificar_invariantes()` da mesma árvore SHALL devolver `(True, …)` (espelho de T-WEB-04; design §11.5; AD-005) (AC 152)
Proof: run suite | test_c152 (tests.test_arvore_busca.TestArvoreBusca.test_c152) ... ok

**C153** - WHEN 10, 20, 30, 40, 50, 25 entram numa `ArvoreBusca` THEN `altura()` SHALL ser 5 (a `AVL` com as mesmas chaves fica com 3) e um segundo `inserir(25)` SHALL devolver `False` sem mudar a altura (design §4.4; AD-002) · 0…999 em ordem crescente → `altura()` 1000, sem `RecursionError` (a `AVL` fica com 10); caso forte: a inserção recursiva passa do limite de recursão do Python, que é 1000. (AC 153)
Proof: run suite | test_c153 (tests.test_arvore_busca.TestArvoreBusca.test_c153) ... ok

**C154** - WHEN esta fatia termina THEN `docs/notas/T05.md` SHALL ganhar, em "Para explicar na apresentação", busca e inserção em O(h) com h ≤ 1,4405·log₂(n+2) − 0,3277, as alturas máximas observadas em T-AVL-08 para n = 10, 100 e 1000, a altura 14 de T-AVL-09 e o contraste com a `ArvoreBusca` (0…999 crescente: 1000 contra 10), e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-07; ep §8.1 e §15.1; REQ-IAG-01; tasks §0 regras 4 e 5) (AC 154)
Proof: run suite | test_c154 (tests.test_arvore_busca.TestArvoreBusca.test_c154) ... ok

### S9 - T06 - O arquivo da Fase 1 carrega 12 registros e recusa dados inválidos (P1)

**C155** - WHEN um `Registro` é criado THEN SHALL ter exatamente os seis campos de texto `id_registro`, `zona`, `secao`, `opcao`, `timestamp` e `status`, nessa ordem (REQ-F1-01, REQ-F1-02, DEC-16, AMB-16) · `Registro("VR-0081", "03", "014", "OPC-2", "18:42:10", "PENDENTE")` → `zona` "03" e `secao` "014"; o código de opção é `OPC-2`, nunca um número de dois algarismos (AC 155)
Proof: run suite | test_c155 (tests.test_registros.TestRegistros.test_c155) ... ok

**C156** - IF um código atribui valor a um campo de um `Registro` THEN o sistema SHALL lançar `AttributeError` e o campo SHALL manter o valor anterior (REQ-F1-02; design §3.1: `Registro` imutável) · `r.zona = "01"` em VR-0081 → `AttributeError`; `r.zona` continua "03" (AC 156)
Proof: run suite | test_c156 (tests.test_registros.TestRegistros.test_c156) ... ok

**C157** - WHEN `carregar_registros` lê `urna_logica/dados/registros_fase1.csv` THEN SHALL devolver uma `list` com 12 `Registro` na ordem das linhas e com ids distintos (T-REGV-01, REQ-F1-03, RF03) · a ordem é a ordem do arquivo; caso forte: o 7º registro é VR-0061 `02 014 OPC-1 18:05:00 PENDENTE` (AC 157)
Proof: run suite | test_c157 (tests.test_registros.TestRegistros.test_c157) ... ok

**C158** - IF o arquivo repete um `id_registro` THEN `carregar_registros` SHALL lançar `ErroCarga` com o texto `id <id> repetido`, citando o id cuja segunda ocorrência vem primeiro, sem devolver vetor parcial, e um vetor carregado antes SHALL continuar o mesmo objeto, com os mesmos 12 registros na mesma ordem (T-REGV-02, T-F5-01, REQ-TST-01, REQ-F1-01) · o arquivo da Fase 1 com uma 13ª linha `VR-0081,…` → "id VR-0081 repetido"; caso forte: ids na ordem VR-0001, VR-0002, VR-0002, VR-0001 → "id VR-0002 repetido" (AC 158)
Proof: run suite | test_c158 (tests.test_registros.TestRegistros.test_c158) ... ok

**C159** - WHEN o arquivo tem 0 bytes ou só o cabeçalho THEN `carregar_registros` SHALL devolver `[]` (T-REGV-03, REQ-TST-01, RNF-03) · 0 bytes → `[]`; só `id_registro,zona,secao,opcao,timestamp,status` → `[]` (AC 159)
Proof: run suite | test_c159 (tests.test_registros.TestRegistros.test_c159) ... ok

**C160** - WHEN o arquivo tem o cabeçalho e uma única linha válida THEN `carregar_registros` SHALL devolver uma lista com 1 `Registro` (REQ-TST-01) · `VR-0081,03,014,OPC-2,18:42:10,PENDENTE` → uma lista só com VR-0081 (AC 160)
Proof: run suite | test_c160 (tests.test_registros.TestRegistros.test_c160) ... ok

**C161** - IF um campo de uma linha foge do formato THEN `carregar_registros` SHALL recusar a carga inteira, sem devolver vetor parcial, com `ErroCarga` e o texto `linha <n>: campo <campo> "<valor>" inválido (esperado: <formato>)`, para a primeira linha inválida, contando o cabeçalho como linha 1, com os formatos `id_registro` "VR- seguido de 4 algarismos", `zona` "2 algarismos", `secao` "3 algarismos", `opcao` "OPC-1 a OPC-5", `timestamp` "HH:MM:SS de 00:00:00 a 23:59:59" e `status` "PENDENTE, CONFERIDO ou DIVERGENTE" (T-REGV-04, REQ-F1-01, DEC-16, AMB-16, RNF-03) · `status` X na linha 2 → `linha 2: campo status "X" inválido (esperado: PENDENTE, CONFERIDO ou DIVERGENTE)`; `timestamp` 25:00:00, `zona` 3 (sem zero à esquerda), `secao` 14 e `opcao` 24 (o exemplo do EP §5.1) → recusados; caso forte: `timestamp` 23:59:59 → aceito e 24:00:00 → recusado (AC 161)
Proof: run suite | test_c161 (tests.test_registros.TestRegistros.test_c161) ... ok

**C162** - IF uma linha não tem 6 campos THEN `carregar_registros` SHALL recusar a carga com `ErroCarga` e o texto `linha <n>: esperados 6 campos, encontrados <k>`, e uma linha vazia SHALL ser ignorada (T-REGV-04, REQ-TST-01, RNF-03) · linha 3 com 5 campos → `linha 3: esperados 6 campos, encontrados 5`; o arquivo da Fase 1 com uma linha vazia no fim → 12 registros (AC 162)
Proof: run suite | test_c162 (tests.test_registros.TestRegistros.test_c162) ... ok

**C163** - IF o cabeçalho difere de `id_registro,zona,secao,opcao,timestamp,status` THEN `carregar_registros` SHALL recusar a carga com `ErroCarga` e o texto `cabeçalho esperado: id_registro,zona,secao,opcao,timestamp,status` (T-REGV-04, RF03, REQ-F1-01) · cabeçalho `id,zona,secao,opcao,timestamp,status` (o da tabela do design §5.1) → recusado (AC 163)
Proof: run suite | test_c163 (tests.test_registros.TestRegistros.test_c163) ... ok

**C164** - WHEN `validar_linhas` recebe linhas já lidas de outro arquivo, cada uma com o seu número de linha THEN SHALL devolver a `list` de `Registro` ou lançar `ErroCarga` com os mesmos textos da carga e a numeração recebida (DEC-14, T-F5-01, REQ-TST-01) · `[(14, ["VR-0107", …]), (15, ["VR-0107", …])]` → "id VR-0107 repetido"; `[(9, ["VR-0101", "1", "011", "OPC-1", "17:00:00", "PENDENTE"])]` → `linha 9: campo zona "1" inválido (esperado: 2 algarismos)` (AC 164)
Proof: run suite | test_c164 (tests.test_registros.TestRegistros.test_c164) ... ok

### S10 - T06 - Embaralhamento e gerador: a mesma semente dá a mesma ordem (P1)

**C165** - WHEN `embaralhar(v, 2026)` roda com `v` na ordem do arquivo THEN SHALL deixar `v`, o mesmo objeto, que também devolve, na ordem VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007 (T-REGV-05, REQ-F1-04, REQ-GER-08) · outra cópia da ordem do arquivo com 2026 → a mesma ordem; com 2027 → VR-0045, VR-0038, VR-0014, VR-0026, … [conferido]; caso forte: embaralhar de novo, com 2026, a lista já embaralhada → VR-0045, VR-0033, VR-0019, VR-0038, … [conferido], e não a ordem de T-REGV-05 (AC 165)
Proof: run suite | test_c165 (tests.test_embaralhamento.TestEmbaralhamento.test_c165) ... ok

**C166** - WHEN `gerar_registros(n, seed)` roda THEN SHALL devolver n registros com ids `VR-0001` em diante, consumindo 7 sorteios de `random()` por registro, na ordem zona, seção, hora, minuto, segundo, opção e situação, com as fórmulas do design §5.1 (T-REGV-06, REQ-F1-04, RF03, DEC-21) · `gerar_registros(3, 1)` → `VR-0001 01 014 OPC-3 18:15:20 CONFERIDO`, `VR-0002 03 031 OPC-4 17:50:20 PENDENTE`, `VR-0003 02 023 OPC-1 17:56:50 PENDENTE`; `gerar_registros(0, 5)` → `[]` (AC 166)
Proof: run suite | test_c166 (tests.test_embaralhamento.TestEmbaralhamento.test_c166) ... ok

**C167** - WHERE o gerador vem de `fabrica_rng` e só oferece `random()`, com qualquer outro método lançando erro, `embaralhar` e `gerar_registros` SHALL terminar e dar o mesmo resultado que `random.Random` com a mesma semente (T-REGV-06, DEC-21, REQ-GER-08, RNF-04) · `embaralhar(cópia da ordem do arquivo, 1, fabrica_rng=SoRandom)` e `gerar_registros(50, 1, fabrica_rng=SoRandom)` → iguais aos de `random.Random(1)` (AC 167)
Proof: run suite | test_c167 (tests.test_embaralhamento.TestEmbaralhamento.test_c167) ... ok

**C168** - WHEN a suíte varre o texto-fonte e os `import` de `dominio/registro.py` e `algoritmos/embaralhamento.py` THEN SHALL achar só módulos da biblioteca padrão (e nenhum `urna_logica.dominio` em `embaralhamento.py`) e 0 ocorrências de `sorted(`, `.sort(`, `shuffle`, `choice`, `sample`, `randrange`, `randint`, `heapq`, `bisect` e `deque` (DEC-21, RNF-02; CLAUDE.md, "Estruturas próprias"; tasks §0, regras 2 e 6) · um teste lê o texto-fonte e os `import` dos dois arquivos → 0 ocorrências (AC 168)
Proof: run suite | test_c168 (tests.test_embaralhamento.TestEmbaralhamento.test_c168) ... ok

### S11 - T06 - Bubble, Merge e Quick ordenam o vetor no lugar, com C e M exatos e eventos que refazem o resultado (P1)

**C169** - WHEN `ordenar(v, criterio, algoritmo, contadores)` roda com `algoritmo` em `bubble`, `merge` ou `quick` THEN SHALL reordenar a própria lista `v`, de modo que `primeiro_erro(v, criterio)` seja `None` e `conservado(original, v)` seja verdadeiro (T-ORD-01, T-REGV-03, REQ-F1-03, REQ-F1-05, REQ-F1-06, RF04, REQ-TST-02) · nos três: vazio, 1 elemento, já ordenado, inverso, todas as zonas "01" com `("zona",)` e os 12 registros com `("zona",)` (zonas repetidas); `id(v)` igual antes e depois (AC 169)
Proof: run suite | test_c169 (tests.test_ordenacao.TestOrdenacao.test_c169) ... ok

**C170** - WHEN os três algoritmos ordenam `gerar_registros(n, s)` pela chave total, para cada semente s de 1 a 200 com n = s mod 40 THEN os três vetores SHALL ser iguais, registro a registro, ao de uma ordenação por inserção escrita no teste (T-ORD-02, DEC-10, AMB-10, REQ-TST-02) · n = 0 nas sementes 40, 80, 120, 160 e 200; n = 39 na semente 39 (AC 170)
Proof: run suite | test_c170 (tests.test_ordenacao.TestOrdenacao.test_c170) ... ok

**C171** - WHEN `conservado(original, v)` roda THEN SHALL responder verdadeiro se e somente se os dois vetores têm os mesmos ids com as mesmas repetições, conferidos ordenando as duas listas de ids com o `merge_sort` do projeto e comparando posição a posição (T-ORD-01, T-REGV-03, REQ-F1-06) · permutação dos 12 → verdadeiro; `conservado([], [])` → verdadeiro; VR-0007 duplicado no lugar de VR-0090 (12 itens) → falso; 13 itens → falso (AC 171)
Proof: run suite | test_c171 (tests.test_ordenacao.TestOrdenacao.test_c171) ... ok

**C172** - WHEN `primeiro_erro(v, criterio)` roda THEN SHALL devolver o menor `i` com `comparar(v[i], v[i+1]) > 0` pelo critério, ou `None` se não houver (T-ORD-11, T-REGV-03, REQ-F1-09) · os quatro registros de T-ORD-11 antes de ordenar → 0 (VR-0004 antes de VR-0003); a ordem de T-REGV-05 pela regra de auditoria → 1 (VR-0014 antes de VR-0061) [conferido]; vazio e 1 elemento → `None` (AC 172)
Proof: run suite | test_c172 (tests.test_ordenacao.TestOrdenacao.test_c172) ... ok

**C173** - WHEN a ordem de T-REGV-05 é ordenada pela regra de auditoria THEN Bubble, Merge e Quick SHALL produzir a ordem de T-ORD-03 com C e M iguais a 63 e 99 (Bubble), 27 e 88 (Merge) e 54 e 95 (Quick) (T-ORD-03, T-ORD-09, REQ-F1-07, REQ-F1-08, DEC-19, DEC-20) (AC 173)
Proof: run suite | test_c173 (tests.test_ordenacao.TestOrdenacao.test_c173) ... ok

**C174** - WHEN Bubble, Merge ou Quick ordena THEN os contadores SHALL somar 1 comparação por chamada a `comparar` e 1 movimentação por atribuição de registro a uma posição do vetor, a uma posição do auxiliar ou a uma temporária: troca = 3, `trocar(v, i, i)` = 0, cópia do pivô = 1 e, no Merge, cada cópia para o auxiliar e cada escrita de volta = 1 (T-ORD-12, T-REGV-03, DEC-19, REQ-MET-01) · `[2,1]` → Bubble C 1, M 3; Merge C 1, M 4; Quick C 2, M 4; cinco chaves iguais → Bubble C 4, M 0; Quick C 5, M 1; Merge C 7, M 24; vazio e 1 elemento → C 0 e M 0 nos três; caso forte: `[1,2]` → Quick C 2, M 1 [conferido] (contar a troca de uma posição consigo mesma daria M 4) (AC 174)
Proof: run suite | test_c174 (tests.test_ordenacao.TestOrdenacao.test_c174) ... ok

**C175** - WHEN o Bubble ordena 100 chaves distintas THEN SHALL contar C 99 e M 0 na entrada já ordenada e C 4 950 e M 14 850 na inversa (T-ORD-09, DEC-19) (AC 175)
Proof: run suite | test_c175 (tests.test_ordenacao.TestOrdenacao.test_c175) ... ok

**C176** - WHEN o Merge ordena n registros THEN M SHALL depender só de n: 1 344 (n = 100), 19 952 (n = 1 000) e 43 904 (n = 2 000), igual na entrada aleatória, na ordenada e na inversa (T-ORD-09, DEC-19) · n = 10 → 68; n = 20 → 176; n = 5 000 → 123 616 [conferido] (AC 176)
Proof: run suite | test_c176 (tests.test_ordenacao.TestOrdenacao.test_c176) ... ok

**C177** - WHEN o Quick ordena `embaralhar(gerar_registros(5000, 3), 3)` pela chave `("zona",)` THEN SHALL terminar sem `RecursionError`, com C 10 057 e M 15 171 (T-ORD-10, DEC-20) · o Merge, na mesma entrada → C 48 469 e M 123 616 (AC 177)
Proof: run suite | test_c177 (tests.test_ordenacao.TestOrdenacao.test_c177) ... ok

**C178** - WHEN VR-0004 (02, 001, 08:00:00), VR-0003 (01, 002, 08:00:00), VR-0002 (01, 001, 09:00:00) e VR-0001 (01, 001, 08:00:00) são ordenados pela regra de auditoria THEN os três algoritmos SHALL produzir VR-0001, VR-0002, VR-0003, VR-0004 (T-ORD-11) (AC 178)
Proof: run suite | test_c178 (tests.test_ordenacao.TestOrdenacao.test_c178) ... ok

**C179** - WHEN VR-0005 (01, 001, 08:00:00) entra no fim desses quatro e os três algoritmos ordenam pela chave total THEN SHALL produzir VR-0001, VR-0005, VR-0002, VR-0003, VR-0004, com a conservação conferida por id (T-ORD-11, DEC-10, AMB-10) (AC 179)
Proof: run suite | test_c179 (tests.test_ordenacao.TestOrdenacao.test_c179) ... ok

**C180** - WHILE o critério é parcial, WHEN a suíte compara os resultados dos três algoritmos THEN SHALL comparar a sequência de chaves do critério, e não a de ids (T-ORD-11, DEC-10, AMB-10) · os cinco registros, com VR-0005 no fim, pela regra de auditoria: Bubble e Merge → VR-0001 antes de VR-0005; Quick → VR-0005 antes de VR-0001 [conferido]; as três sequências de chaves são iguais (AC 180)
Proof: run suite | test_c180 (tests.test_ordenacao.TestOrdenacao.test_c180) ... ok

**C181** - IF `ordenar` recebe um algoritmo fora de `bubble`, `merge` e `quick` THEN SHALL lançar `ValueError` com "algoritmo desconhecido: <nome>", sem mexer em `v` nem nos contadores (REQ-F1-05, RNF-03) · `ordenar(v, ("zona",), "heap", c)` → `ValueError`; `v` e `c` iguais (AC 181)
Proof: run suite | test_c181 (tests.test_ordenacao.TestOrdenacao.test_c181) ... ok

**C182** - WHERE um observador `ao_evento` é passado, WHEN a ordem de T-REGV-05 é ordenada pela regra de auditoria THEN o algoritmo SHALL emitir um `comparar {a, b}` por comparação e um `mover {de, para}` por movimentação: 63 e 99 no Bubble, 27 e 88 no Merge e 54 e 95 no Quick (T-WEB-02, DEC-25, AD-005) · o Bubble compara `v[j]` com `v[j+1]`; o Merge, `aux[i]` com `aux[j]`; o Quick, `v[i]` com `pivo` (AC 182)
Proof: run suite | test_c182 (tests.test_ordenacao.TestOrdenacao.test_c182) ... ok

**C183** - WHEN os `mover` emitidos são refeitos, em ordem, sobre o vetor inicial, com as células `v[i]`, `aux[i]`, `tmp` e `pivo` THEN o resultado SHALL ser igual ao vetor final do algoritmo (T-WEB-02, DEC-25, AD-005) · a cópia do pivô é `v[(lo+hi) div 2] → pivo`; uma troca é `v[i] → tmp`, `v[j] → v[i]`, `tmp → v[j]`; o Merge copia `v[k] → aux[k]` e escreve `aux[i] → v[k]`; nos três, a partir da ordem de T-REGV-05 → a ordem de T-ORD-03 [conferido] (AC 183)
Proof: run suite | test_c183 (tests.test_ordenacao.TestOrdenacao.test_c183) ... ok

**C184** - WHEN a mesma ordenação roda sem observador THEN contadores e vetor final SHALL ser idênticos aos da execução com observador (T-WEB-02, DEC-25) (AC 184)
Proof: run suite | test_c184 (tests.test_ordenacao.TestOrdenacao.test_c184) ... ok

**C185** - WHEN `merge_sort(v, comparar)` recebe uma lista qualquer e um comparador THEN SHALL ordená-la no lugar e de forma estável, contando C e M pela DEC-19 quando recebe `contadores` (REQ-F5-11) · `["VR-0090", "VR-0007", "VR-0081"]` → `["VR-0007", "VR-0081", "VR-0090"]`; linhas com tempos 2,0 (a), 0,5 (b) e 2,0 (c) ordenadas por tempo → b, a, c (AC 185)
Proof: run suite | test_c185 (tests.test_ordenacao.TestOrdenacao.test_c185) ... ok

**C186** - WHEN a varredura de fonte passa a incluir `algoritmos/ordenacao.py` THEN SHALL achar só imports da biblioteca padrão, nenhum de `urna_logica.dominio`, `interface` ou `relatorios`, e 0 ocorrências dos nomes proibidos da varredura de `registro.py` e `embaralhamento.py` (`sorted(`, `.sort(`, `shuffle`, `choice`, `sample`, `randrange`, `randint`, `heapq`, `bisect`, `deque`) (RNF-02, REQ-F1-05; CLAUDE.md; tasks §0, regra 2) · a mesma varredura passa a incluir este arquivo → 0 ocorrências (AC 186)
Proof: run suite | test_c186 (tests.test_ordenacao.TestOrdenacao.test_c186) ... ok

### S12 - T06 - O enigma: só o critério composto ou passadas com algoritmo estável dão a ordem de auditoria (P1)

**C187** - WHEN a ordem de T-REGV-05 é ordenada com Merge só por `("zona",)` THEN `primeiro_erro(v, REGRA_AUDITORIA)` SHALL ser 5 e `diagnosticar(v)` SHALL devolver `{"posicao": 5, "antes": "VR-0061", "depois": "VR-0033", "campo": "secao", "mensagem": "VR-0061 (02/014) antes de VR-0033 (02/009): seção"}`; e, entre os critérios do enigma (este, os critérios 189 a 192 e a regra de auditoria do critério 173), só a chave composta `zona, secao, timestamp` e as passadas `timestamp`, `secao` e `zona` com Bubble ou Merge SHALL dar `primeiro_erro` nulo (T-ORD-04, T-ORD-06, REQ-F1-08, REQ-F1-09, SUG-02) · o vetor fica VR-0072, VR-0052, VR-0090, VR-0007, VR-0026, VR-0061, VR-0033, VR-0038, VR-0014, VR-0019, VR-0081, VR-0045, com C 29 e M 88 [conferido; é o placar da captura `fase1-erro-zona`] · o enigma da chave composta (SUG-02): `zona, secao, timestamp` com Bubble, Merge ou Quick → `None`, na ordem de T-ORD-03 (critério 173); as passadas `timestamp`, `secao` e `zona` com Bubble ou Merge → `None` (critério 190); as mesmas passadas com Quick → 5 (critério 191); Merge com `secao`, `timestamp`, `zona, secao`, `zona, timestamp` e `timestamp, secao, zona` → 1, 1, 4, 1 e 2 (critério 189); as passadas na ordem `zona`, `secao`, `timestamp` com Merge → 2 (critério 192) (AC 187)
Proof: run suite | test_c187 (tests.test_enigma.TestEnigma.test_c187) ... ok

**C188** - WHEN `diagnosticar(v)` acha o primeiro par fora da regra de auditoria THEN `mensagem` SHALL seguir `<id_a> (<valores>) antes de <id_b> (<valores>): <rótulo>`, com os valores de `zona`, `secao` e `timestamp` até o campo que quebrou a ordem, separados por `/`, e o rótulo `zona`, `seção` ou `horário`, e `campo` SHALL ser o identificador sem acento (T-ORD-04, T-REGV-03, REQ-F1-09, REQ-F1-08) · a ordem de T-REGV-05 → posição 1, campo `zona`, "VR-0014 (03) antes de VR-0061 (02): zona" [conferido]; Merge por `("zona", "secao")` → posição 4, campo `timestamp`, "VR-0026 (02/009/18:30:00) antes de VR-0033 (02/009/17:15:00): horário" [conferido]; a ordem de T-ORD-03 → `None`; `diagnosticar([])` → `None` (AC 188)
Proof: run suite | test_c188 (tests.test_enigma.TestEnigma.test_c188) ... ok

**C189** - WHEN a ordem de T-REGV-05 é ordenada com Merge por cada critério abaixo THEN `primeiro_erro` pela regra de auditoria SHALL ser: `secao` → 1, `timestamp` → 1, `zona, secao` → 4, `zona, timestamp` → 1 e `timestamp, secao, zona` → 2 (T-ORD-05, REQ-F1-08) · caso forte: o Quick dá `zona` → 0, `secao` → 2 e `zona, secao` → 0 [conferido]; por isso o teste fixa o Merge (AC 189)
Proof: run suite | test_c189 (tests.test_enigma.TestEnigma.test_c189) ... ok

**C190** - WHEN a ordem de T-REGV-05 recebe as passadas `timestamp`, depois `secao`, depois `zona`, cada uma sobre o vetor atual, com Bubble ou com Merge THEN `primeiro_erro` pela regra de auditoria SHALL ser `None` (T-ORD-06, REQ-F1-08) (AC 190)
Proof: run suite | test_c190 (tests.test_enigma.TestEnigma.test_c190) ... ok

**C191** - WHEN as mesmas passadas usam o Quick THEN `primeiro_erro` pela regra de auditoria SHALL ser 5, com VR-0061 antes de VR-0033 (T-ORD-07, DEC-20, REQ-F1-08) (AC 191)
Proof: run suite | test_c191 (tests.test_enigma.TestEnigma.test_c191) ... ok

**C192** - WHEN as passadas vêm na ordem `zona`, `secao`, `timestamp` com Merge THEN `primeiro_erro` pela regra de auditoria SHALL ser 2 (T-ORD-07, REQ-F1-08) · o par é "VR-0014 (03) antes de VR-0038 (02): zona" [conferido] (AC 192)
Proof: run suite | test_c192 (tests.test_enigma.TestEnigma.test_c192) ... ok

**C193** - WHEN, para cada semente s de 1 a 200, `gerar_registros(16, s)`, sem embaralhar, recebe as passadas `timestamp`, `secao`, `zona` THEN a regra de auditoria SHALL falhar nas 200 sementes com o Quick e em nenhuma com Bubble ou com Merge (T-ORD-07, REQ-F1-08) (AC 193)
Proof: run suite | test_c193 (tests.test_enigma.TestEnigma.test_c193) ... ok

**C194** - WHEN registros com a mesma chave e ids em ordem conhecida são ordenados THEN Bubble e Merge SHALL manter a ordem relativa deles (T-ORD-08) · VR-0004 (zona 02), VR-0002 (01), VR-0003 (02), VR-0001 (01) por `("zona",)` → VR-0002, VR-0001, VR-0004, VR-0003; caso forte: o Quick e a ordenação pela chave total dão VR-0001, VR-0002, VR-0003, VR-0004 [conferido] (AC 194)
Proof: run suite | test_c194 (tests.test_enigma.TestEnigma.test_c194) ... ok

**C195** - WHEN a varredura de fonte passa a incluir `dominio/fase1.py`, que nasce nesta fatia com `diagnosticar` THEN SHALL achar 0 imports de `interface` e de `relatorios` e 0 ocorrências dos nomes proibidos do critério 186 (RNF-02; CLAUDE.md, "Regra de jogo só em `urna_logica/dominio/`") (AC 195)
Proof: run suite | test_c195 (tests.test_enigma.TestEnigma.test_c195) ... ok

### S13 - T06 - Fase 1 no contrato `Fase`: escolher, ordenar, validar, reembaralhar e desfazer pelas regras do domínio (P1)

**C196** - WHEN `estado_inicial()` da Fase 1 roda THEN SHALL devolver o estado com `vetor` na ordem de T-REGV-05 (12 registros), `seed` 2026, `criterio` e `algoritmo` nulos, `ultima_ordenacao` e `ultima_comparacao` nulas e `concluida` falso (T-REGV-05, REQ-F1-04, REQ-F1-09, REQ-GER-08) · caso forte: depois de `REEMBARALHAR(2027)`, um novo `estado_inicial()` → de novo a ordem de T-REGV-05 e `seed` 2026 (AC 196)
Proof: run suite | test_c196 (tests.test_fase1.TestFase1.test_c196) ... ok

**C197** - WHEN `acoes_candidatas(s)` roda THEN SHALL devolver `ORDENAR`, `VALIDAR` e `COMPARAR_ALGORITMOS`, nessa ordem (REQ-GER-04; design §3.2) · no estado inicial, `validar` dá `(False, "escolha o critério antes de ordenar")`, `(False, "VR-0014 (03) antes de VR-0061 (02): zona")` e `(False, "escolha o critério antes de comparar")` (AC 197)
Proof: run suite | test_c197 (tests.test_fase1.TestFase1.test_c197) ... ok

**C198** - WHEN `ESCOLHER_CRITERIO` recebe de 1 a 4 campos distintos entre `id_registro`, `zona`, `secao`, `opcao`, `timestamp` e `status` THEN `aplicar` SHALL guardar a tupla, na ordem dada, como `criterio` (REQ-F1-05) · `["zona", "secao", "timestamp"]` → `("zona", "secao", "timestamp")`; `["timestamp"]` → `("timestamp",)` (AC 198)
Proof: run suite | test_c198 (tests.test_fase1.TestFase1.test_c198) ... ok

**C199** - IF `ESCOLHER_CRITERIO` recebe uma lista inválida THEN `validar` SHALL devolver falso com o primeiro problema, conferindo nesta ordem: lista vazia, mais de 4 campos e, da esquerda para a direita, campo desconhecido ou repetido; o estado SHALL ficar igual (REQ-GER-04, REQ-F1-05, RNF-03) · `[]` → "critério vazio"; 5 campos → "critério com mais de 4 campos"; `["zonas"]` → "campo desconhecido: zonas"; `["zona", "zona"]` → "campo repetido: zona"; caso forte: `["zona", "zonas", "zona"]` → "campo desconhecido: zonas" (AC 199)
Proof: run suite | test_c199 (tests.test_fase1.TestFase1.test_c199) ... ok

**C200** - WHEN `ESCOLHER_ALGORITMO` recebe `bubble`, `merge` ou `quick` THEN `aplicar` SHALL guardá-lo como `algoritmo` (REQ-F1-05, RF04) (AC 200)
Proof: run suite | test_c200 (tests.test_fase1.TestFase1.test_c200) ... ok

**C201** - IF `ESCOLHER_ALGORITMO` recebe outro nome THEN `validar` SHALL devolver falso com "algoritmo desconhecido: <nome> (use bubble, merge ou quick)" (REQ-F1-05, REQ-GER-04, RNF-03) · `heap` → "algoritmo desconhecido: heap (use bubble, merge ou quick)"; caso forte: `Merge` → recusado (os nomes são minúsculos) (AC 201)
Proof: run suite | test_c201 (tests.test_fase1.TestFase1.test_c201) ... ok

**C202** - IF `ORDENAR` chega sem critério ou sem algoritmo, ou `COMPARAR_ALGORITMOS` chega sem critério THEN `validar` SHALL devolver falso com "escolha o critério antes de ordenar", "escolha o algoritmo antes de ordenar" ou "escolha o critério antes de comparar" (REQ-GER-04) · caso forte: `ORDENAR` sem nenhum dos dois → "escolha o critério antes de ordenar"; `COMPARAR_ALGORITMOS` com critério e sem algoritmo → aceito (AC 202)
Proof: run suite | test_c202 (tests.test_fase1.TestFase1.test_c202) ... ok

**C203** - WHEN `ORDENAR` é aplicado THEN a Fase 1 SHALL ordenar o vetor atual, e não o embaralhado de origem, com o algoritmo e o critério atuais, guardar em `ultima_ordenacao` as comparações, as movimentações e o tempo em ms e devolver como `RegistroDesfazer` o vetor, a semente e a `ultima_ordenacao` de antes (REQ-F1-07, REQ-F1-09, DEC-05) · no início, `merge` com `zona, secao, timestamp` → ordem de T-ORD-03, C 27 e M 88; no início, `bubble` com três `ORDENAR` (`timestamp`, depois `secao`, depois `zona`) → ordem de T-ORD-03 [conferido] (AC 203)
Proof: run suite | test_c203 (tests.test_fase1.TestFase1.test_c203) ... ok

**C204** - WHEN `VALIDAR` é aplicado com o vetor na regra de auditoria e conservado THEN o estado SHALL passar a `concluida` verdadeiro e `objetivo(s)` SHALL ser verdadeiro (REQ-F1-09, REQ-GER-12, REQ-GER-04, DEC-02, AMB-02) · caso forte: `merge`, `zona, secao, timestamp` e `ORDENAR` → vetor na ordem de T-ORD-03 e `objetivo` ainda falso; depois `VALIDAR` → `objetivo` verdadeiro (só o `VALIDAR` conclui) (AC 204)
Proof: run suite | test_c204 (tests.test_fase1.TestFase1.test_c204) ... ok

**C205** - IF `VALIDAR` encontra o vetor fora da regra de auditoria THEN `validar` SHALL devolver falso com `diagnosticar(v)["mensagem"]` e o estado SHALL ficar igual (REQ-F1-09, REQ-GER-04) · depois de `merge` com `zona` → "VR-0061 (02/014) antes de VR-0033 (02/009): seção" (AC 205)
Proof: run suite | test_c205 (tests.test_fase1.TestFase1.test_c205) ... ok

**C206** - IF o vetor perdeu ou duplicou registros THEN `VALIDAR` SHALL ser recusado com "registros perdidos ou duplicados: <ids>", com os ids de contagem diferente em ordem crescente, antes de olhar a ordem (REQ-F1-06, REQ-GER-04) · estado montado no teste com VR-0007 no lugar de VR-0090 → "registros perdidos ou duplicados: VR-0007, VR-0090" (AC 206)
Proof: run suite | test_c206 (tests.test_fase1.TestFase1.test_c206) ... ok

**C207** - WHEN `VALIDAR` é conferido THEN a Fase 1 SHALL usar a regra de auditoria, nunca o critério escolhido pelo jogador (REQ-F1-08, REQ-GER-04; design §5.3) · `merge` com `zona`: `ORDENAR` aceito e `primeiro_erro(v, ("zona",))` = `None`, mas `VALIDAR` recusado (AC 207)
Proof: run suite | test_c207 (tests.test_fase1.TestFase1.test_c207) ... ok

**C208** - WHEN as passadas `timestamp`, `secao` e `zona` são feitas por três `ORDENAR` com o Quick THEN `VALIDAR` SHALL ser recusado com "VR-0061 (02/014) antes de VR-0033 (02/009): seção" (REQ-F1-08, DEC-17, AMB-17; design §5.5) · caso forte: as mesmas passadas com Merge → `VALIDAR` conclui a fase (AC 208)
Proof: run suite | test_c208 (tests.test_fase1.TestFase1.test_c208) ... ok

**C209** - WHEN `REEMBARALHAR` recebe uma semente inteira s ≥ 0 THEN `aplicar` SHALL trocar o vetor pelo `embaralhar` de uma cópia da ordem do arquivo com s, guardar `seed` = s e devolver o vetor, a semente e a `ultima_ordenacao` de antes como `RegistroDesfazer` (REQ-F1-04, REQ-GER-08) · `REEMBARALHAR(2026)` depois de qualquer `ORDENAR` → ordem de T-REGV-05; caso forte: `REEMBARALHAR(2026)` duas vezes seguidas → ordem de T-REGV-05 nas duas; `REEMBARALHAR(0)` → aceito (AC 209)
Proof: run suite | test_c209 (tests.test_fase1.TestFase1.test_c209) ... ok

**C210** - IF a semente de `REEMBARALHAR` não é um inteiro maior ou igual a 0 THEN `validar` SHALL recusar com "semente deve ser um inteiro maior ou igual a 0" (REQ-GER-04, RNF-03) · `"abc"`, `-1` e `2.5` → recusados (AC 210)
Proof: run suite | test_c210 (tests.test_fase1.TestFase1.test_c210) ... ok

**C211** - WHEN `desfazer(s, registro)` recebe o registro de um `ORDENAR` ou de um `REEMBARALHAR` THEN SHALL devolver o vetor, a semente e a `ultima_ordenacao` de antes da ação, com `criterio` e `algoritmo` como estão (REQ-GER-06, DEC-05) · `ORDENAR` (merge, `zona`) e `desfazer` → ordem de T-REGV-05; `REEMBARALHAR(2027)` e `desfazer` → ordem de T-REGV-05 e `seed` 2026 (AC 211)
Proof: run suite | test_c211 (tests.test_fase1.TestFase1.test_c211) ... ok

**C212** - WHEN `ESCOLHER_CRITERIO`, `ESCOLHER_ALGORITMO`, `COMPARAR_ALGORITMOS` ou `VALIDAR` é aplicado THEN `aplicar` SHALL devolver `None` como `RegistroDesfazer`, de modo que só `ORDENAR` e `REEMBARALHAR` entrem no histórico (REQ-GER-06) (AC 212)
Proof: run suite | test_c212 (tests.test_fase1.TestFase1.test_c212) ... ok

**C213** - WHEN `COMPARAR_ALGORITMOS` é aplicado THEN SHALL rodar Bubble, Merge e Quick sobre cópias do vetor atual, com o critério atual, e guardar em `ultima_comparacao`, nessa ordem, algoritmo, comparações, movimentações e tempo em ms, sem mudar `vetor` nem `ultima_ordenacao` (REQ-F1-07, RF04) · no início, com `zona, secao, timestamp` → comparações 63, 27 e 54 e movimentações 99, 88 e 95 (o placar da captura `fase1-comparar`) (AC 213)
Proof: run suite | test_c213 (tests.test_fase1.TestFase1.test_c213) ... ok

**C214** - WHEN `ORDENAR`, `REEMBARALHAR` ou o desfazer de um deles muda o vetor THEN `ultima_comparacao` SHALL voltar a nula (REQ-F1-07, REQ-F1-09) · `COMPARAR_ALGORITMOS` e depois `ORDENAR` → `ultima_comparacao` nula (AC 214)
Proof: run suite | test_c214 (tests.test_fase1.TestFase1.test_c214) ... ok

**C215** - WHILE `concluida` é verdadeiro, WHEN chega qualquer ação da Fase 1 THEN `validar` SHALL recusar com "fase concluída" (AD-014, T-SES-05) · `ORDENAR`, `VALIDAR`, `REEMBARALHAR(1)`, `ESCOLHER_CRITERIO`, `ESCOLHER_ALGORITMO` e `COMPARAR_ALGORITMOS` → "fase concluída" (AC 215)
Proof: run suite | test_c215 (tests.test_fase1.TestFase1.test_c215) ... ok

**C216** - IF `validar` recebe uma ação de tipo desconhecido THEN SHALL devolver `(False, "ação desconhecida: <tipo>")` sem lançar exceção (REQ-GER-04, RNF-03; design §3.2) · `{"tipo": "PULAR"}` → "ação desconhecida: PULAR" (AC 216)
Proof: run suite | test_c216 (tests.test_fase1.TestFase1.test_c216) ... ok

**C217** - WHERE um observador é passado em `aplicar(s, a, ao_evento)`, WHEN `ORDENAR` roda THEN a Fase 1 SHALL emitir os `comparar` e `mover` do algoritmo, e refazer os `mover` sobre o vetor anterior SHALL dar o vetor do estado novo (T-WEB-02, DEC-25, AD-005) · no início, `merge` com `zona, secao, timestamp` → 27 `comparar` e 88 `mover` (AC 217)
Proof: run suite | test_c217 (tests.test_fase1.TestFase1.test_c217) ... ok

**C218** - WHERE um observador é passado, WHEN `COMPARAR_ALGORITMOS` roda THEN a Fase 1 SHALL emitir os eventos das três ordenações, primeiro os do Bubble, depois os do Merge e por fim os do Quick, cada evento com `raia` igual a `bubble`, `merge` ou `quick` (DEC-25, AD-005) · no início, com `zona, secao, timestamp` → 63, 27 e 54 `comparar` e 99, 88 e 95 `mover` por raia (AC 218)
Proof: run suite | test_c218 (tests.test_fase1.TestFase1.test_c218) ... ok

**C219** - WHEN `validar` devolve um `motivo`, ou a Fase 1 mostra a abertura ou o sucesso THEN o texto SHALL sair de `MENSAGENS`, em `dominio/fase1.py`: todo `motivo` casa com um modelo desse catálogo (REQ-GER-04, REQ-GER-09) · cada recusa desta fatia casa com um modelo; o sucesso é "Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado." (AC 219)
Proof: run suite | test_c219 (tests.test_fase1.TestFase1.test_c219) ... ok

**C220** - IF o arquivo de `Fase1(caminho)` não carrega THEN `Fase1(caminho).estado_inicial()` SHALL lançar o `ErroCarga` da carga, com o mesmo texto (RF03, RNF-03) · `caminho` = arquivo temporário que repete VR-0081 → `ErroCarga` "id VR-0081 repetido" (AC 220)
Proof: run suite | test_c220 (tests.test_fase1.TestFase1.test_c220) ... ok

### S14 - T06 - Fase 1 jogável no terminal: do arquivo embaralhado ao Selo 1, com feedback, desfazer e reiniciar (P1)

**C221** - WHEN o jogador abre `python3 -m urna_logica --texto` THEN o menu mínimo SHALL oferecer a opção `1`, "Fase 1 — O Arquivo Embaralhado" (REQ-F1-09, REQ-GER-09) (AC 221)
Proof: run suite | test_c221 (tests.test_texto_fase1.TestTextoFase1.test_c221) ... ok

**C222** - WHEN a Fase 1 abre na tela de texto THEN a tela SHALL mostrar a mensagem de abertura do EP §5 (ep.txt, linhas 217 a 219, que começa com "Alerta: o arquivo de registros chegou fora de ordem."), os 12 registros na ordem de T-REGV-05 numerados de 1 a 12 com os seis campos, "semente: 2026" e critério e algoritmo como "nenhum", com o histórico vazio (REQ-F1-09, REQ-F1-04, T-SES-03) · logo na abertura, `desfazer` → "nada a desfazer" (AC 222)
Proof: run suite | test_c222 (tests.test_texto_fase1.TestTextoFase1.test_c222) ... ok

**C223** - WHEN o jogador digita `criterio <campos separados por vírgula>`, `algoritmo <nome>`, `ordenar`, `validar`, `comparar` ou `reembaralhar <semente>` THEN a tela SHALL mandar à `SessaoManual` a ação correspondente e mostrar ACEITO, BLOQUEADO com o `motivo` do domínio, ou OBJETIVO (RF11, RF04, REQ-F1-05) · `criterio zona, secao ,timestamp` → critério `zona, secao, timestamp` (espaços em volta ignorados); `algoritmo heap` → BLOQUEADO "algoritmo desconhecido: heap (use bubble, merge ou quick)" (AC 223)
Proof: run suite | test_c223 (tests.test_texto_fase1.TestTextoFase1.test_c223) ... ok

**C224** - WHEN `ordenar` é aceito THEN a tela SHALL mostrar a lista resultante numerada de 1 a 12, "comparações: <C>", "movimentações: <M>" e o tempo em ms (REQ-F1-09, REQ-F1-07) · `algoritmo merge`, `criterio zona,secao,timestamp` e `ordenar` → ordem de T-ORD-03, "comparações: 27" e "movimentações: 88" (AC 224)
Proof: run suite | test_c224 (tests.test_texto_fase1.TestTextoFase1.test_c224) ... ok

**C225** - WHEN `validar` é recusado por ordem THEN a tela SHALL mostrar BLOQUEADO, o motivo e uma marca nas duas linhas do par, que nenhuma outra linha leva (REQ-F1-09, REQ-GER-04) · `algoritmo merge`, `criterio zona`, `ordenar` ("comparações: 29", "movimentações: 88" [conferido]) e `validar` → BLOQUEADO "VR-0061 (02/014) antes de VR-0033 (02/009): seção", com as linhas 6 (VR-0061) e 7 (VR-0033) marcadas (AC 225)
Proof: run suite | test_c225 (tests.test_texto_fase1.TestTextoFase1.test_c225) ... ok

**C226** - WHEN `validar` conclui a fase THEN a tela SHALL mostrar OBJETIVO e "Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado.", e o `Progresso` ligado à sessão SHALL ter `selos` = [1] (REQ-GER-12, REQ-F1-09, DEC-02, AMB-02, AD-006) · roteiro: `algoritmo merge`, `criterio zona`, `ordenar`, `validar` (BLOQUEADO), `desfazer`, `criterio zona,secao,timestamp`, `ordenar` (27 e 88) e `validar` → OBJETIVO e `selos` [1]; caso forte: o mesmo roteiro sem o último `validar` → `selos` [] (AC 226)
Proof: run suite | test_c226 (tests.test_texto_fase1.TestTextoFase1.test_c226) ... ok

**C227** - WHEN o jogador digita `desfazer` THEN a sessão SHALL desfazer o último `ORDENAR` ou `REEMBARALHAR` e a tela SHALL mostrar o vetor de antes, com as escolhas e as comparações fora do histórico (REQ-GER-06, DEC-05) · com `algoritmo merge` e `criterio zona`: `ordenar`, `ordenar`, `desfazer`, `desfazer` → ordem de T-REGV-05; caso forte: `algoritmo merge`, `criterio zona`, `ordenar`, `criterio secao` e `desfazer` → ordem de T-REGV-05, com o critério `secao` (AC 227)
Proof: run suite | test_c227 (tests.test_texto_fase1.TestTextoFase1.test_c227) ... ok

**C228** - IF o histórico está vazio THEN `desfazer` SHALL mostrar "nada a desfazer" sem mudar nada (T-SES-03, REQ-GER-06) · só `criterio zona`, `algoritmo merge` e `desfazer` → "nada a desfazer" (AC 228)
Proof: run suite | test_c228 (tests.test_texto_fase1.TestTextoFase1.test_c228) ... ok

**C229** - WHEN o jogador digita `reiniciar` THEN a Fase 1 SHALL voltar à ordem de T-REGV-05, com semente 2026, sem critério, sem algoritmo e com o histórico vazio, e os selos de todas as fases, o 1 inclusive, SHALL continuar como estavam (REQ-GER-05, RF02, DEC-15, AMB-15, AD-014) · `reembaralhar 2027` e `reiniciar` → ordem de T-REGV-05 e "semente: 2026"; depois do OBJETIVO, `reiniciar` → `selos` continua [1] (AC 229)
Proof: run suite | test_c229 (tests.test_texto_fase1.TestTextoFase1.test_c229) ... ok

**C230** - WHILE a Fase 1 está concluída, WHEN o jogador digita `criterio`, `algoritmo`, `ordenar`, `validar`, `comparar`, `reembaralhar` ou `desfazer` THEN a tela SHALL mostrar BLOQUEADO "fase concluída", e `reiniciar`, `estado`, `ajuda` e `voltar` SHALL continuar valendo (AD-014, T-SES-05) (AC 230)
Proof: run suite | test_c230 (tests.test_texto_fase1.TestTextoFase1.test_c230) ... ok

**C231** - WHEN o jogador digita `estado` THEN a tela SHALL mostrar o vetor numerado de 1 a 12, a semente, o critério, o algoritmo e a última ordenação (C, M e tempo, ou "nenhuma"), sem mudar nada (RF02) (AC 231)
Proof: run suite | test_c231 (tests.test_texto_fase1.TestTextoFase1.test_c231) ... ok

**C232** - WHEN o jogador digita `comparar` com um critério escolhido THEN a tela SHALL mostrar comparações e movimentações de Bubble, Merge e Quick (RF04, REQ-F1-07) · `criterio zona,secao,timestamp` e `comparar` → Bubble 63 e 99, Merge 27 e 88, Quick 54 e 95 (AC 232)
Proof: run suite | test_c232 (tests.test_texto_fase1.TestTextoFase1.test_c232) ... ok

**C233** - WHEN o jogador digita `reembaralhar 2027` THEN a tela SHALL mostrar o vetor novo e "semente: 2027" (REQ-F1-04, REQ-GER-08) · `reembaralhar 2027` → VR-0045, VR-0038, VR-0014, … [conferido]; `reembaralhar abc` → BLOQUEADO "semente deve ser um inteiro maior ou igual a 0" (AC 233)
Proof: run suite | test_c233 (tests.test_texto_fase1.TestTextoFase1.test_c233) ... ok

**C234** - WHEN o jogador digita `ajuda` THEN a tela SHALL listar os comandos `criterio`, `algoritmo`, `ordenar`, `validar`, `comparar`, `reembaralhar`, `desfazer`, `reiniciar`, `estado` e `voltar` e os seis campos aceitos no critério (REQ-GER-09; design §11.2) (AC 234)
Proof: run suite | test_c234 (tests.test_texto_fase1.TestTextoFase1.test_c234) ... ok

**C235** - WHEN o jogador digita `voltar` e escolhe a Fase 1 de novo THEN o estado SHALL ser o mesmo de antes de sair (RF02; design §11.2) · `algoritmo merge`, `criterio zona`, `ordenar`, `voltar` e Fase 1 → o vetor ordenado por `zona`, com critério `zona` e algoritmo `merge` (AC 235)
Proof: run suite | test_c235 (tests.test_texto_fase1.TestTextoFase1.test_c235) ... ok

**C236** - IF o arquivo de registros não carrega THEN a tela SHALL mostrar o motivo da carga, sem traceback, e voltar ao menu (RF03, RNF-03) · a tela recebe `Fase1(caminho)` com um arquivo temporário que repete VR-0081 → "id VR-0081 repetido" e o menu de novo (AC 236)
Proof: run suite | test_c236 (tests.test_texto_fase1.TestTextoFase1.test_c236) ... ok

### S15 - T06 - Medições: `python3 -m urna_logica benchmark` grava tempos, C e M por tamanho em `docs/relatorio/benchmark.json` (P1)

**C237** - WHEN o usuário roda `python3 -m urna_logica benchmark` THEN o sistema SHALL medir Bubble, Merge e Quick com n = 100, 1 000, 2 000 e 5 000 nas entradas `aleatoria`, `ordenada`, `inversa` e `poucos_valores`, gravar as 48 linhas em `docs/relatorio/benchmark.json`, imprimir o ambiente e a tabela em Markdown e sair com código 0 (T-BEN-01, REQ-F1-07, REQ-MET-01, AD-016) (AC 237)
Proof: run suite | test_c237 (tests.test_benchmark.TestBenchmark.test_c237) ... ok

**C238** - WHEN as entradas são montadas THEN `aleatoria` SHALL ser `embaralhar(gerar_registros(n, 3), 3)` pela chave total, `ordenada` essa entrada já ordenada pela chave total com o `merge_sort` do projeto, `inversa` a ordenada de trás para frente e `poucos_valores` a aleatória pela chave `("zona",)` (T-ORD-10, REQ-F1-07, DEC-21) · caso forte: Quick, n = 5 000, `poucos_valores` → C 10 057 e M 15 171; Merge → C 48 469 e M 123 616 (os números de T-ORD-10) (AC 238)
Proof: run suite | test_c238 (tests.test_benchmark.TestBenchmark.test_c238) ... ok

**C239** - WHEN uma combinação é medida THEN SHALL rodar r repetições, cada uma sobre uma cópia nova da entrada, cronometrar com `time.perf_counter` só a chamada de ordenação e registrar a mediana em ms, com r = 5 (ou o valor de `--repeticoes`), menos no Bubble com n > 2 000, que usa r = 1 (T-BEN-01, REQ-MET-01) · relógio falso com durações de 3, 1 e 6 ms (r = 3) → mediana 3 ms; 2, 4, 6 e 8 ms (r = 4) → 5 ms; espiões mostram geração, embaralhamento e cópia fora do intervalo do relógio (AC 239)
Proof: run suite | test_c239 (tests.test_benchmark.TestBenchmark.test_c239) ... ok

**C240** - WHEN `benchmark.json` é gravado THEN SHALL ter `ambiente` com `cpu`, `so` e `python` (igual a `platform.python_version()`) e `linhas` com `algoritmo`, `n`, `entrada`, `repeticoes`, `tempo_ms`, `comparacoes` e `movimentacoes`, em ordem crescente de `tempo_ms` pelo `merge_sort` do projeto, com empate na ordem de geração (T-BEN-01, REQ-F5-11, REQ-MET-01) (AC 240)
Proof: run suite | test_c240 (tests.test_benchmark.TestBenchmark.test_c240) ... ok

**C241** - WHEN as linhas são conferidas THEN o Bubble SHALL ter C = n − 1 e M = 0 em `ordenada` e C = n(n − 1)/2 e M = 3n(n − 1)/2 em `inversa`, e o Merge SHALL ter o mesmo M nas quatro entradas de cada n (T-ORD-09, DEC-19) · com `--tamanhos 10,20 --repeticoes 3` → 24 linhas; Bubble `ordenada` 9 e 0, 19 e 0; `inversa` 45 e 135, 190 e 570; Merge M 68 e 176 [conferido] (AC 241)
Proof: run suite | test_c241 (tests.test_benchmark.TestBenchmark.test_c241) ... ok

**C242** - WHERE `--tamanhos`, `--repeticoes` ou `--saida` são dados, o comando SHALL usá-los no lugar de `100,1000,2000,5000`, `5` e `docs/relatorio/benchmark.json` (REQ-MET-01) · `--tamanhos 10,20 --repeticoes 3 --saida <pasta temporária>/b.json` → 24 linhas nesse arquivo e nada novo em `docs/relatorio/` (AC 242)
Proof: run suite | test_c242 (tests.test_benchmark.TestBenchmark.test_c242) ... ok

**C243** - IF um valor de opção é inválido THEN o comando SHALL imprimir "valor inválido para --<opção>: <valor>" e sair com código 2 sem gravar nada (RNF-03) · `--tamanhos abc` → "valor inválido para --tamanhos: abc"; `--repeticoes 0` → "valor inválido para --repeticoes: 0" (AC 243)
Proof: run suite | test_c243 (tests.test_benchmark.TestBenchmark.test_c243) ... ok

**C244** - IF a medição é interrompida ou o arquivo não pode ser gravado THEN o comando SHALL deixar o `benchmark.json` anterior intacto, imprimir "benchmark interrompido: nada gravado" ou "não foi possível gravar <caminho>: <erro>" e sair com código 1 (RNF-03, REQ-MET-01) · `KeyboardInterrupt` simulado na 3ª medição → o arquivo anterior com os mesmos bytes e código 1 (AC 244)
Proof: run suite | test_c244 (tests.test_benchmark.TestBenchmark.test_c244) ... ok

**C245** - WHEN a varredura de fonte passa a incluir `relatorios/benchmark.py` THEN SHALL achar 0 ocorrências dos nomes proibidos do critério 186, de `statistics` e de `time.time(` (REQ-F5-11, REQ-MET-01; CLAUDE.md) (AC 245)
Proof: run suite | test_c245 (tests.test_benchmark.TestBenchmark.test_c245) ... ok

**C246** - WHEN a última fatia de T06 fecha THEN `docs/notas/T06.md` SHALL ter a seção "Para explicar na apresentação" com a ideia, o invariante, a complexidade (design §12) e o arquivo de Bubble, Merge, Quick e do embaralhamento de Fisher–Yates, mais a resposta do enigma (critério `zona, secao, timestamp`, ou passadas só com algoritmo estável), e `docs/uso_iag.md` SHALL ter a linha de T06 com as seis colunas do EP §14.4 (REQ-IAG-01, REQ-IAG-02, RF12, DEC-07, AMB-07, DEC-17, AMB-17; tasks §0, regras 4 e 5) (AC 246)
Proof: run suite | test_c246 (tests.test_benchmark.TestBenchmark.test_c246) ... ok

### S16 - T07 - a custódia carrega o JSON, recusa com o motivo da regra e reconhece a vitória, no domínio (P1)

**C247** - WHEN a Fase 2 é carregada de `urna_logica/dados/custodia_fase2.json` THEN `estado_inicial()` SHALL ter a fila E1, E2, E3, E4, E5, E6 com E1 na frente, a pilha temporária vazia com capacidade 3, a lista de custódia e o arquivo vazios e a esperada E2 (REQ-F2-09; SUG-03; AMB-17/DEC-17; design §6.1) · o arquivo padrão é `{"id": "custodia-fase2", "nome": "A sequência de custódia", "evidencias": ["E1", "E2", "E3", "E4", "E5", "E6"], "alvo": ["E2", "E4", "E1", "E6"], "capacidade": 3}` (AC 247)
Proof: run suite | test_c247 (tests.test_custodia.TestCustodia.test_c247) ... ok

**C248** - WHEN a varredura de texto lê `urna_logica/dominio/fase2.py` THEN ela SHALL NOT achar nenhum literal de string de `"E1"` a `"E6"`, com aspas simples ou duplas: evidências, alvo e capacidade vêm só do JSON (REQ-F2-10; RNF-02; design §1 P3) (AC 248)
Proof: run suite | test_c248 (tests.test_custodia.TestCustodia.test_c248) ... ok

**C249** - IF o JSON da custódia não tem um dos campos `id`, `evidencias`, `alvo` e `capacidade`, ou tem lista de evidências vazia, evidência repetida, alvo com item repetido, alvo com item fora das evidências ou capacidade que não é inteiro maior ou igual a 1, THEN a carga SHALL recusar o arquivo com o texto do primeiro caso, conferindo nesta ordem: campos, evidências, alvo e capacidade; e a Fase 2 SHALL NOT começar (RNF-03; REQ-F2-12; design §3.1, validação na carga) · sem `"alvo"` → "campo ausente: alvo"; `"evidencias": []` → "evidências vazias"; `"evidencias": ["E1", "E3", "E3"]` → "evidência repetida: E3" · `"alvo": ["E2", "E2"]` → "alvo com item repetido: E2"; `"alvo": ["E2", "E9"]` → "alvo cita evidência inexistente: E9"; `"capacidade": 0` → "capacidade inválida: 0" (AC 249)
Proof: run suite | test_c249 (tests.test_custodia.TestCustodia.test_c249) ... ok

**C250** - WHEN `validar` recebe ACEITAR, ARQUIVAR e RETIRAR no estado inicial THEN SHALL devolver, sem lançar erro, `(False, "E1 não é a próxima da cadeia (esperada: E2)")`, `(False, "E1 pertence à cadeia; não pode ser arquivada")` e `(False, "pilha vazia")` (T-F2-01; REQ-F2-12; REQ-F2-13, estrutura vazia; design §6.1) · modelos: "<frente> não é a próxima da cadeia (esperada: <esperada>)" e "<frente> pertence à cadeia; não pode ser arquivada"; T-F2-01 cita só o começo do segundo, e o teste confere o texto inteiro do design (AC 250)
Proof: run suite | test_c250 (tests.test_custodia.TestCustodia.test_c250) ... ok

**C251** - IF `validar` recusa uma transferência THEN fila, pilha, lista e arquivo SHALL ficar idênticos, em ordem e conteúdo, aos de antes da chamada (T-F2-01; T-F2-11; REQ-F2-12; design §1 P2) · caso forte: os 88 pares (estado, ação recusada) dos 32 estados alcançáveis com capacidade 3, isto é, 32 × 4 − 40 [derivado] (AC 251)
Proof: run suite | test_c251 (tests.test_custodia.TestCustodia.test_c251) ... ok

**C252** - WHEN a pilha é [E1, E2, E3], depois de GUARDAR, GUARDAR, GUARDAR, e chega GUARDAR THEN `validar` SHALL recusar com "pilha temporária cheia (capacidade 3)" (T-F2-05; REQ-F2-13, vários elementos) (AC 252)
Proof: run suite | test_c252 (tests.test_custodia.TestCustodia.test_c252) ... ok

**C253** - IF o topo da pilha não é a esperada THEN `validar` SHALL recusar RETIRAR com "topo <topo> não é a esperada (<esperada>)" (T-F2-04; T-WEB-05, caso da Fase 2; design §6.1) · GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) → pilha [E1, E3] e esperada E4; RETIRAR → "topo E3 não é a esperada (E4)"; ACEITAR(E4) e GUARDAR(E4) continuam válidas (AC 253)
Proof: run suite | test_c253 (tests.test_custodia.TestCustodia.test_c253) ... ok

**C254** - IF a fila está vazia THEN `validar` SHALL recusar ACEITAR, GUARDAR e ARQUIVAR com "fila vazia", sem erro e antes de conferir qualquer outra condição (REQ-F2-12; REQ-F2-13, estrutura vazia; ep §6.4) · caso forte: GUARDAR(E1), ACEITAR(E2), GUARDAR(E3), ACEITAR(E4), ARQUIVAR(E5), GUARDAR(E6) → fila vazia e pilha [E1, E3, E6]; GUARDAR → "fila vazia", e não "pilha temporária cheia (capacidade 3)" (AC 254)
Proof: run suite | test_c254 (tests.test_custodia.TestCustodia.test_c254) ... ok

**C255** - IF a lista de custódia já está completa (esperada nula) THEN `validar` SHALL recusar ACEITAR e RETIRAR com "cadeia completa: <item> não entra na custódia" (REQ-F2-12; AMB-17/DEC-17) · GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), RETIRAR(E1), GUARDAR(E5), ACEITAR(E6) → lista completa, fila vazia e pilha [E5]; RETIRAR → "cadeia completa: E5 não entra na custódia"; ACEITAR → "fila vazia" · alvo `["E4", "E2"]`: ARQUIVAR, GUARDAR, ARQUIVAR, ACEITAR, RETIRAR → fila [E5, E6]; ACEITAR → "cadeia completa: E5 não entra na custódia" (AC 255)
Proof: run suite | test_c255 (tests.test_custodia.TestCustodia.test_c255) ... ok

**C256** - WHEN as funções de regra são chamadas direto, com estruturas montadas no teste, THEN cada uma SHALL devolver `(bool, mensagem)` com as assinaturas `pode_aceitar(fila, lista, alvo)`, `pode_guardar(fila, pilha, capacidade)`, `pode_retirar(pilha, lista, alvo)` e `pode_arquivar(fila, alvo)`, conferindo nesta ordem: origem vazia, item já na custódia, cadeia completa, regra da esperada ou do alvo (REQ-F2-11; ep §6.3; design §6.1; AD-018) · `pode_guardar(fila com E4 na frente, pilha [E1, E2, E3], 3)` → `(False, "pilha temporária cheia (capacidade 3)")`; `pode_retirar(pilha vazia, lista vazia, alvo padrão)` → `(False, "pilha vazia")`; `pode_aceitar(fila com E2 na frente, lista vazia, alvo padrão)` → `(True, "")` · guarda de duplicata, com `ListaDupla.buscar`: `pode_aceitar(fila com E4 na frente, lista [E4], alvo padrão)` → `(False, "E4 já está na custódia")`; caso forte: `pode_retirar(pilha [E2], lista [E2, E4, E1, E6], alvo padrão)` → `(False, "E2 já está na custódia")`, e não "cadeia completa" · caso forte da AD-018: `pode_guardar(fila vazia, pilha [E1], 3)` → `(False, "fila vazia")`; uma função que não recebe a fila daria `(True, "")`, porque a pilha tem vaga (AC 256)
Proof: run suite | test_c256 (tests.test_custodia.TestCustodia.test_c256) ... ok

**C257** - IF `validar` recebe uma ação cujo tipo não é uma das quatro transferências THEN SHALL devolver `(False, "ação desconhecida: <tipo>")`, sem lançar erro e sem mudar nada (design §3.2, "nunca lança erro por jogada inválida"; RNF-03) · tipo PULAR → "ação desconhecida: PULAR" (AC 257)
Proof: run suite | test_c257 (tests.test_custodia.TestCustodia.test_c257) ... ok

**C258** - WHEN `acoes_candidatas(s)` é chamada em qualquer estado THEN SHALL devolver as quatro transferências e só elas, nesta ordem: ACEITAR, GUARDAR, ARQUIVAR, RETIRAR (REQ-F2-05; AMB-05/DEC-05; design §1 P4; D22) · no estado inicial devolve as quatro, embora só GUARDAR passe em `validar` (AC 258)
Proof: run suite | test_c258 (tests.test_custodia.TestCustodia.test_c258) ... ok

**C259** - WHEN uma transferência passa em `validar` e `aplicar(s, a)` roda THEN exatamente um item SHALL sair pela ponta de saída da origem e entrar pela ponta de entrada do destino, e `aplicar` SHALL devolver o próprio `s`, alterado, e o registro `(acao, item, origem, destino)` (REQ-F2-07; AMB-05/DEC-05; design §6.1 e §6.2) · GUARDAR no início → pilha [E1], fila E2…E6 e registro `("GUARDAR", "E1", "fila", "pilha")` · depois de GUARDAR: ACEITAR → lista [E2] por `inserir_fim`, fila E3…E6 e registro `("ACEITAR", "E2", "fila", "lista")`; em seguida ARQUIVAR → arquivo [E3] e registro `("ARQUIVAR", "E3", "fila", "arquivo")` · depois de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR: RETIRAR → lista E2 ⇄ E4 ⇄ E1, pilha vazia e registro `("RETIRAR", "E1", "pilha", "lista")` (AC 259)
Proof: run suite | test_c259 (tests.test_custodia.TestCustodia.test_c259) ... ok

**C260** - IF `aplicar` recebe uma ação que `validar` recusa THEN SHALL lançar um erro cujo texto é o motivo de `validar` e deixar fila, pilha, lista e arquivo como estavam (design §1 P2; REQ-F2-12) · `aplicar(ARQUIVAR)` no estado inicial → erro "E1 pertence à cadeia; não pode ser arquivada"; a fila continua E1…E6 (AC 260)
Proof: run suite | test_c260 (tests.test_custodia.TestCustodia.test_c260) ... ok

**C261** - WHEN GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, ARQUIVAR, RETIRAR, ACEITAR são aplicadas desde o estado inicial THEN `objetivo(s)` SHALL ser verdadeiro, com a lista E2 ⇄ E4 ⇄ E1 ⇄ E6, o arquivo E3, E5 e a fila e a pilha vazias (T-F2-02; REQ-GER-04; design §6.1 e §9) · um elemento (REQ-F2-13): o 6º passo retira de uma pilha [E1], que fica vazia, e o 7º desenfileira de uma fila [E6], que fica vazia (AC 261)
Proof: run suite | test_c261 (tests.test_custodia.TestCustodia.test_c261) ... ok

**C262** - WHEN a solução que troca ARQUIVAR(E5) e RETIRAR(E1) de lugar (GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, ACEITAR) é aplicada THEN `objetivo(s)` SHALL ser verdadeiro, com a mesma lista e o mesmo arquivo (T-F2-03) (AC 262)
Proof: run suite | test_c262 (tests.test_custodia.TestCustodia.test_c262) ... ok

**C263** - IF a lista difere do alvo, ou a fila ou a pilha não está vazia, THEN `objetivo(s)` SHALL ser falso (design §9; REQ-GER-04) · caso forte: GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, GUARDAR, ACEITAR → lista completa E2 ⇄ E4 ⇄ E1 ⇄ E6 com a pilha [E5] → falso; estado inicial → falso (AC 263)
Proof: run suite | test_c263 (tests.test_custodia.TestCustodia.test_c263) ... ok

**C264** - WHEN `objetivo(s)` é verdadeiro THEN `s.confirmacao()` SHALL devolver `(id_lote, evidencias, alvo, lista_final)` em tuplas, e antes da vitória SHALL devolver `None` (tasks §3, contrato Custódia; comparacao.md, linha 10) · fase avulsa: `("custodia-fase2", ("E1", "E2", "E3", "E4", "E5", "E6"), ("E2", "E4", "E1", "E6"), ("E2", "E4", "E1", "E6"))` · custódia construída com `id_lote="Verídia-Centro"` e as mesmas evidências e alvo → a confirmação traz `"Verídia-Centro"`, que é o uso de T10 (AC 264)
Proof: run suite | test_c264 (tests.test_custodia.TestCustodia.test_c264) ... ok

**C265** - WHEN o alvo do JSON é trocado por `["E4", "E2"]`, sem mudar código, THEN as regras SHALL seguir o novo alvo (T-F2-09; REQ-F2-10) · caso forte: ARQUIVAR no estado inicial é aceita (E1 vai ao arquivo); com o alvo padrão ela é recusada · ACEITAR no estado inicial → "E1 não é a próxima da cadeia (esperada: E4)" · ARQUIVAR, GUARDAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, ARQUIVAR → `objetivo` verdadeiro, lista E4 ⇄ E2 e arquivo E1, E3, E5, E6 (AC 265)
Proof: run suite | test_c265 (tests.test_custodia.TestCustodia.test_c265) ... ok

**C266** - WHEN `sem_jogadas(s)` é chamada THEN SHALL devolver verdadeiro se e só se nenhuma das quatro transferências passa em `validar` e `objetivo(s)` é falso (design §6.1; D12) · GUARDAR, GUARDAR, GUARDAR → verdadeiro (pilha [E1, E2, E3], fila [E4, E5, E6]); GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5), GUARDAR(E6) → verdadeiro (pilha [E1, E6], fila vazia) · GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) → falso, porque ACEITAR(E4) vale; estado de vitória → falso; entre os 32 estados alcançáveis, 9 dão verdadeiro (T-F2-08) (AC 266)
Proof: run suite | test_c266 (tests.test_custodia.TestCustodia.test_c266) ... ok

**C267** - WHEN a custódia é montada THEN a fila SHALL ser uma `Fila`, a pilha temporária uma `Pilha` e a lista de custódia e o arquivo duas `ListaDupla`, todas de `urna_logica/estruturas/`, e a varredura de `urna_logica/dominio/fase2.py` SHALL NOT achar `deque`, `heapq`, `bisect` nem `set(` (REQ-F2-01…04; RF05; REQ-COB-01; design §1 P5; tasks §0, regra 2) (AC 267)
Proof: run suite | test_c267 (tests.test_custodia.TestCustodia.test_c267) ... ok

**C268** - WHEN a Fase 2 devolve um texto de recusa, de aviso, de resposta da dica ou de erro de carga THEN o texto SHALL sair do catálogo `MENSAGENS` de `urna_logica/dominio/fase2.py`, que SHALL ter estes modelos caractere a caractere, além do título "Fase 2 — A Central de Triagem" e das três frases da abertura (D18; design §11.1, Instruções "geradas dos mesmos textos de recusa") · recusas: "<item> não é a próxima da cadeia (esperada: <esperada>)", "pilha temporária cheia (capacidade <capacidade>)", "topo <topo> não é a esperada (<esperada>)", "pilha vazia", "fila vazia", "<item> pertence à cadeia; não pode ser arquivada", "cadeia completa: <item> não entra na custódia", "<item> já está na custódia", "ação desconhecida: <tipo>" · avisos e respostas: "sem jogadas: desfaça ou reinicie", "há solução", "sem saída", "esperada: nenhuma (cadeia completa)", "política de dominância não vale para a custódia: o estado não tem energia" · carga: "campo ausente: <campo>", "evidências vazias", "evidência repetida: <id>", "alvo com item repetido: <id>", "alvo cita evidência inexistente: <id>", "capacidade inválida: <valor>" · "nada a desfazer" e "fase concluída" são textos da `SessaoManual` (T04, critério 106 e 109) e não entram neste catálogo (AC 268)
Proof: run suite | test_c268 (tests.test_custodia.TestCustodia.test_c268) ... ok

### S17 - T07 - o desfazer da custódia é a operação inversa, com contadores e eventos `transferir` (P1)

**C269** - WHEN `desfazer(s, registro)` recebe o registro da transferência mais recente THEN SHALL tirar o item pela ponta em que ele entrou (`remover_fim` na lista ou no arquivo, `desempilhar` na pilha) e devolvê-lo à origem (`devolver_frente` na fila, `empilhar` na pilha) (AMB-05/DEC-05; REQ-F2-05; REQ-GER-06; design §6.2) · caso forte (T-F2-12): depois de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, o 1º desfazer → fila [E5, E6] e arquivo [E3]; o 2º → pilha [E1] e custódia [E2, E4]: o RETIRAR desfeito volta à pilha, não à fila, e sai do fim da custódia [E2, E4, E1], não do início (AC 269)
Proof: run suite | test_c269 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c269) ... ok

**C270** - WHEN GUARDAR(E1) é aplicada e desfeita THEN a fila SHALL ser exatamente E1, E2, E3, E4, E5, E6, com E1 na frente (T-F2-10) · devolver ao fim daria E2, E3, E4, E5, E6, E1, e o teste reprova (AC 270)
Proof: run suite | test_c270 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c270) ... ok

**C271** - WHEN GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3) são aplicadas e desfeitas na ordem inversa THEN fila, pilha, lista e arquivo SHALL voltar exatamente aos do estado inicial, os dois primeiros desfazer SHALL usar `remover_fim` (no arquivo, depois na custódia) e os três SHALL usar `devolver_frente` (T-F2-06; REQ-F2-13, remoção do fim) · contadores no fim: `insercoes_lista` 2, `remocoes_lista` 2, `devolucoes_frente` 3 (AC 271)
Proof: run suite | test_c271 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c271) ... ok

**C272** - WHEN a partida GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, desfazer, desfazer, RETIRAR, ARQUIVAR, ACEITAR é jogada desde o estado inicial THEN `objetivo(s)` SHALL ser verdadeiro, com `insercoes_lista` = 8, `remocoes_lista` = 2 e `devolucoes_frente` = 1 (T-F2-12; REQ-F2-03, remoção na lista dentro da Fase 2; ep §10; design §1 P6) · `insercoes_lista` e `remocoes_lista` somam a custódia e o arquivo; os três contadores valem 0 em `estado_inicial()` (AC 272)
Proof: run suite | test_c272 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c272) ... ok

**C273** - WHEN cada um dos 40 pares (estado, ação válida) dos 32 estados alcançáveis com capacidade 3 é aplicado e logo desfeito com o registro devolvido THEN fila, pilha, lista e arquivo SHALL voltar a ser exatamente os de antes, em ordem e conteúdo (T-F2-11; REQ-F2-12; design §6.2 [oráculo]) · os contadores ficam fora da comparação, porque só crescem (AC 273)
Proof: run suite | test_c273 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c273) ... ok

**C274** - WHEN a varredura de texto lê `urna_logica/dominio/fase2.py` THEN SHALL achar uma única chamada a `devolver_frente`, dentro do desfazer, porque nas jogadas a fila só sai pela frente (AMB-05/DEC-05, "A fila continua FIFO nos comandos do jogador"; REQ-F2-05) · em toda partida sem desfazer, os itens saem da fila na ordem E1, E2, …, E6 (AC 274)
Proof: run suite | test_c274 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c274) ... ok

**C275** - WHERE um observador `ao_evento` é passado, WHEN uma transferência é aplicada THEN o domínio SHALL emitir exatamente um evento `transferir` com `item`, `de`, `para`, `frente`, `sai` e `entra` (DEC-25; AD-005; design §11.5) · GUARDAR(E1) → `{"t": "transferir", "item": "E1", "de": "fila", "para": "pilha", "frente": false, "sai": "frente", "entra": "topo"}` · ACEITAR → `"de": "fila", "para": "lista", "sai": "frente", "entra": "fim"`; ARQUIVAR → `"para": "arquivo", "entra": "fim"`; RETIRAR(E1) → `"de": "pilha", "para": "lista", "sai": "topo", "entra": "fim"` · a solução de T-F2-02 emite 7 `transferir`, um por jogada: E1 fila→pilha, E2 fila→lista, E3 fila→arquivo, E4 fila→lista, E5 fila→arquivo, E1 pilha→lista, E6 fila→lista, todos com `frente` falso (T-WEB-06, parte do domínio) (AC 275)
Proof: run suite | test_c275 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c275) ... ok

**C276** - WHERE um observador é passado, WHEN `desfazer` reverte uma transferência THEN o domínio SHALL emitir um `transferir` no sentido inverso, com `frente` verdadeiro só quando usa `devolver_frente` (AD-005; design §11.5; T-WEB-06) · desfazer GUARDAR(E1) → `{"t": "transferir", "item": "E1", "de": "pilha", "para": "fila", "frente": true, "sai": "topo", "entra": "frente"}`; desfazer RETIRAR(E1) → `"de": "lista", "para": "pilha", "frente": false, "sai": "fim", "entra": "topo"` · os três desfazer de GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3) emitem, nesta ordem, E3 arquivo→fila, E2 lista→fila e E1 pilha→fila, os três com `frente` verdadeiro (T-F2-06) (AC 276)
Proof: run suite | test_c276 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c276) ... ok

**C277** - WHEN os `transferir` emitidos desde o estado inicial são refeitos sobre ele, tirando `item` de `de` pela ponta `sai` e pondo-o em `para` pela ponta `entra`, THEN fila, pilha, lista e arquivo SHALL ser iguais aos do domínio depois de cada jogada e de cada desfazer, e o item tirado SHALL ser sempre o que está naquela ponta (T-WEB-06; DEC-25; AD-005) · vale para a partida de T-F2-02 e para a de T-F2-12, que tem dois desfazer (AC 277)
Proof: run suite | test_c277 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c277) ... ok

**C278** - IF nenhum observador é passado THEN estruturas, registros e contadores SHALL ser idênticos aos da mesma partida com observador (design §11.5; tasks §3, Eventos; DEC-25) · a partida de T-F2-12 termina, com e sem observador, nas mesmas estruturas e nos contadores 8, 2 e 1 (AC 278)
Proof: run suite | test_c278 (tests.test_custodia_desfazer.TestCustodiaDesfazer.test_c278) ... ok

### S18 - T07 - a dica e o solver da custódia respondem com as mesmas regras do jogo (P1)

**C279** - WHEN `chave(s)` é chamada THEN SHALL devolver `(i, tupla da pilha da base ao topo, j)`, com `i` = itens já desenfileirados e `j` = tamanho da lista, sem o arquivo nem o histórico (design §6.1 [oráculo]; tasks §3, Visitados) · estado inicial → `(0, (), 0)`; depois de GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) → `(3, ("E1", "E3"), 1)` · a chave determina fila, pilha, lista e arquivo: os 32 estados alcançáveis têm 32 chaves diferentes (AC 279)
Proof: run suite | test_c279 (tests.test_custodia_solver.TestCustodiaSolver.test_c279) ... ok

**C280** - WHEN `dica(s)` é chamada depois de GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) THEN SHALL devolver `(False, "sem saída")` (T-F2-04; AMB-06/DEC-06; design §6.1) · essa armadilha não é "sem jogadas": ACEITAR(E4) ainda vale e o jogo continua (AC 280)
Proof: run suite | test_c280 (tests.test_custodia_solver.TestCustodiaSolver.test_c280) ... ok

**C281** - WHEN o jogador desfaz GUARDAR(E3), ficando com a pilha [E1], e `dica(s)` é chamada THEN SHALL devolver `(True, "há solução")` (T-F2-04) · estado inicial → `(True, "há solução")`; estado de vitória → `(True, "há solução")`; lista completa com a pilha [E5] → `(False, "sem saída")` (AC 281)
Proof: run suite | test_c281 (tests.test_custodia_solver.TestCustodiaSolver.test_c281) ... ok

**C282** - WHEN `dica(s)` roda THEN fila, pilha, lista, arquivo e contadores SHALL ficar iguais e nenhum `transferir` SHALL chegar ao observador do jogo (design §6.1, busca sobre a cópia `(i, pilha, j)` que "não entra no histórico"; design §1 P2) (AC 282)
Proof: run suite | test_c282 (tests.test_custodia_solver.TestCustodiaSolver.test_c282) ... ok

**C283** - WHEN a análise do espaço roda a partir do estado inicial com capacidade 3 THEN SHALL dar 32 estados alcançáveis, 7 ações na solução mínima, 2 soluções mínimas, 9 estados sem ação válida e 18 estados sem saída (T-F2-08; design §6.1 [oráculo]) · "sem ação válida" = nenhuma das quatro transferências passa em `validar` e o estado não é vitória; "sem saída" = a vitória é inalcançável dali, contando os 9 · custódia construída com capacidade 1 → 12, 7, 2, 1, 2; com 2 → 22, 7, 2, 4, 8; com 6 → 45, 7, 2, 13, 31 [oráculo] · alvo `["E4", "E2"]` com capacidade 3 → 57, 7, 3, 18, 44 [derivado] (AC 283)
Proof: run suite | test_c283 (tests.test_custodia_solver.TestCustodiaSolver.test_c283) ... ok

**C284** - WHEN a BFS de T03 roda sobre a custódia de `custodia_fase2.json` THEN SHALL devolver a rota GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5), RETIRAR(E1), ACEITAR(E6), com 32 descobertos, 29 visitados, 28 expandidos, 7 duplicados e `max_fronteira` 9 [derivado] (T-F2-08; DEC-18; design §1 P4; D22) · com a ordem da tabela do design (ACEITAR, GUARDAR, RETIRAR, ARQUIVAR) a rota seria a de T-F2-03, com 32/31/30/8: a ordem de `acoes_candidatas` decide qual das 2 soluções mínimas sai (AC 284)
Proof: run suite | test_c284 (tests.test_custodia_solver.TestCustodiaSolver.test_c284) ... ok

**C285** - WHEN a DFS recursiva de T03 roda sobre a mesma custódia THEN SHALL devolver a mesma rota de 7 ações, com 18 descobertos, 18 visitados, 17 expandidos, 2 duplicados e `prof_max` 7 [derivado], e a DFS iterativa SHALL visitar os mesmos 18 estados na mesma ordem (design §7.6 e §11.1; DEC-18; AD-007) (AC 285)
Proof: run suite | test_c285 (tests.test_custodia_solver.TestCustodiaSolver.test_c285) ... ok

**C286** - WHEN cada um dos 32 estados alcançáveis é montado THEN o conjunto de transferências que passam em `validar` SHALL ser igual ao conjunto de ações dos sucessores que a busca gera nesse estado, e a busca SHALL NOT emitir `transferir` (design §1 P1; REQ-TST-10; análogo de T-INT-01 e T-MAP-03) · 40 pares válidos ao todo; no estado inicial, só GUARDAR (AC 286)
Proof: run suite | test_c286 (tests.test_custodia_solver.TestCustodiaSolver.test_c286) ... ok

**C287** - WHEN o usuário roda `python3 -m urna_logica resolver custodia bfs` THEN a saída SHALL conter a rota GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5), RETIRAR(E1), ACEITAR(E6), descobertos 32, visitados 29, expandidos 28, duplicados 7, `max_fronteira` 9 e a análise "estados alcançáveis 32", "ações na solução mínima 7", "soluções mínimas 2", "estados sem ação válida 9" e "estados sem saída 18" (T-F2-08; design §11.1; REQ-MET-01) · `resolver custodia dfs` → a mesma rota, descobertos 18, visitados 18, expandidos 17, duplicados 2, `prof_max` 7 e a mesma análise (AC 287)
Proof: run suite | test_c287 (tests.test_custodia_solver.TestCustodiaSolver.test_c287) ... ok

**C288** - IF `resolver custodia` recebe `--politica dominancia` THEN o comando SHALL recusar com "política de dominância não vale para a custódia: o estado não tem energia", sem rodar a busca, e sair com código 2, com a mensagem no stderr (AMB-04/DEC-04; design §11.1; RNF-03) (AC 288)
Proof: run suite | test_c288 (tests.test_custodia_solver.TestCustodiaSolver.test_c288) ... ok

### S19 - T07 - a Fase 2 é jogável no terminal, com desfazer, reiniciar, dica e Selo 2 (P1)

**C289** - WHEN o jogador abre `python3 -m urna_logica --texto`, escolhe a opção `2` do menu mínimo, "Fase 2 — A Central de Triagem", THEN a tela SHALL mostrar as três frases da "Mensagem de abertura" do ep §6, caractere a caractere como nas linhas 291 a 293 de `outputs/oraculo/ep.txt`, e logo depois o estado inicial (ep §6; REQ-GER-02; REQ-GER-11; RF02) (AC 289)
Proof: run suite | test_c289 (tests.test_fase2.TestFase2.test_c289) ... ok

**C290** - WHILE o jogador está na Fase 2 da tela de texto, WHEN ele digita um comando THEN a tela SHALL aceitar `consultar`, `aceitar`, `guardar`, `retirar`, `arquivar`, `dica`, `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`, sem diferenciar maiúsculas, e `ajuda` SHALL listar esses 11 comandos, uma linha para cada (design §11.2; RF11; REQ-GER-09) · `GUARDAR` e `guardar` fazem a mesma jogada (AC 290)
Proof: run suite | test_c290 (tests.test_fase2.TestFase2.test_c290) ... ok

**C291** - IF a sessão da Fase 2 recebe uma transferência que `validar` recusa THEN a tela SHALL mostrar BLOQUEADO e o motivo literal do domínio, e estruturas e histórico SHALL ficar iguais (T-F2-01; RF11; REQ-F2-12, "informar por que"; ep §6.4) · `aceitar` no início → BLOQUEADO e "E1 não é a próxima da cadeia (esperada: E2)"; `guardar`, `aceitar`, `guardar`, `retirar` → BLOQUEADO e "topo E3 não é a esperada (E4)", o caso da Fase 2 de T-WEB-05 (AC 291)
Proof: run suite | test_c291 (tests.test_fase2.TestFase2.test_c291) ... ok

**C292** - WHEN a sessão aceita uma transferência THEN SHALL empilhar na sua `Pilha` de histórico o registro devolvido por `aplicar`, e o `desfazer` da sessão SHALL desempilhá-lo e entregá-lo ao `desfazer` da Fase 2, sem outro histórico na custódia (REQ-GER-06; AMB-05/DEC-05; design §3.2) · depois de GUARDAR, ACEITAR, ARQUIVAR o histórico tem 3 registros, o do topo `("ARQUIVAR", "E3", "fila", "arquivo")`; depois de três `desfazer` ele fica vazio e o estado volta ao inicial (T-F2-06) (AC 292)
Proof: run suite | test_c292 (tests.test_fase2.TestFase2.test_c292) ... ok

**C293** - WHEN a enumeração de T-F2-11 passa pela sessão, com `jogar` e `desfazer` em cada um dos 40 pares válidos e `jogar` em cada um dos 88 recusados, THEN fila, pilha, lista, arquivo e histórico SHALL voltar aos de antes em todos os pares (T-F2-11; T-F2-01; REQ-F2-12) Nos 2 pares que vencem a fase, o desfazer é recusado (AD-025). (AC 293)
Proof: run suite | test_c293 (tests.test_fase2.TestFase2.test_c293) ... ok

**C294** - IF o histórico está vazio THEN `desfazer` SHALL responder "nada a desfazer", sem erro e sem mudar nada (T-F2-06; T-WEB-05; T-SES-03; REQ-F2-12; REQ-F2-13, estrutura vazia) · no estado inicial; e no segundo `desfazer` de `guardar`, `desfazer`, `desfazer` (AC 294)
Proof: run suite | test_c294 (tests.test_fase2.TestFase2.test_c294) ... ok

**C295** - WHEN a sessão aceita a 7ª jogada de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, ARQUIVAR, RETIRAR, ACEITAR THEN SHALL devolver OBJETIVO e conceder o Selo 2, e a tela SHALL mostrar as estruturas finais: lista E2 ⇄ E4 ⇄ E1 ⇄ E6, arquivo E3, E5, fila e pilha vazias (T-F2-02; T-F2-03; REQ-GER-12; DEC-02; design §6.1 e §9; AD-006) · selos [1, 3] antes → [1, 2, 3] depois; a solução de T-F2-03 também dá OBJETIVO e o Selo 2 (AC 295)
Proof: run suite | test_c295 (tests.test_fase2.TestFase2.test_c295) ... ok

**C296** - WHILE a Fase 2 está concluída, WHEN o jogador tenta uma transferência ou `desfazer` THEN a sessão SHALL recusar com "fase concluída", sem mudar estado, histórico, selos nem confirmação (AD-014; T-SES-05) · `reiniciar`, `estado`, `consultar`, `dica`, `ajuda` e `voltar` continuam valendo (AC 296)
Proof: run suite | test_c296 (tests.test_fase2.TestFase2.test_c296) ... ok

**C297** - WHEN o jogador usa `reiniciar` no meio da fase THEN a sessão SHALL voltar ao estado inicial, com histórico vazio e contadores em 0, sem tocar nos selos das outras fases (T-F2-07; REQ-GER-05; RF02; T-SES-04; DEC-15) · selos [1, 3], `guardar`, `aceitar`, `reiniciar` → fila E1…E6, pilha, lista e arquivo vazios, histórico vazio e selos [1, 3] (AC 297)
Proof: run suite | test_c297 (tests.test_fase2.TestFase2.test_c297) ... ok

**C298** - WHEN o jogador usa `reiniciar` depois da vitória THEN o Selo 2 SHALL continuar em `selos`, a fase SHALL voltar ao estado inicial em andamento e `confirmacao()` SHALL voltar a `None` até a próxima vitória (AD-014; DEC-15) (AC 298)
Proof: run suite | test_c298 (tests.test_fase2.TestFase2.test_c298) ... ok

**C299** - IF a vitória vem da dica, do Resolver ou de uma custódia jogada fora da sessão da Fase 2, como a da Fase 5, THEN nenhum selo SHALL ser concedido, e `urna_logica/dominio/fase2.py` SHALL NOT importar o Progresso (REQ-GER-12; AMB-06/DEC-06; análogo de T-INT-02) · com selos [1], rodar a dica e a BFS da custódia e aplicar a solução de T-F2-02 direto por `aplicar` → selos continua [1] (AC 299)
Proof: run suite | test_c299 (tests.test_fase2.TestFase2.test_c299) ... ok

**C300** - WHEN uma transferência aceita deixa a custódia sem transferência válida e sem vitória THEN `jogar` SHALL devolver ACEITO com o aviso "sem jogadas: desfaça ou reinicie", e a tela SHALL mostrá-lo depois das estruturas (design §6.1; D12) · `guardar`, `guardar`, `guardar` → o aviso aparece; `guardar`, `aceitar`, `guardar` → não aparece, porque ACEITAR(E4) vale (T-F2-04) (AC 300)
Proof: run suite | test_c300 (tests.test_fase2.TestFase2.test_c300) ... ok

**C301** - WHEN uma transferência é aceita ou desfeita, a fase é reiniciada ou o jogador usa `estado` THEN a tela de texto SHALL mostrar a fila no formato `frente → [E4 E5 E6] ← fim`, a pilha com um item por linha do topo para a base, "topo" no primeiro e a capacidade 3, a lista no formato `E2 ⇄ E4` com início e fim marcados por `primeiro` e `ultimo`, o arquivo na ordem de entrada, a esperada e as 5 ações mais recentes, da mais antiga para a mais recente (REQ-F2-08; REQ-F2-03, percurso; design §6.3) · depois de GUARDAR, ACEITAR, ARQUIVAR: `frente → [E4 E5 E6] ← fim`, pilha só com E1, marcado como topo, lista E2 (início e fim), arquivo E3, "esperada: E4" e o histórico GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3) · caso forte, com 6 registros no histórico: depois de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR aparecem só ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), RETIRAR(E1), ARQUIVAR(E5) · vazias: fila `frente → [] ← fim`, pilha "vazia", lista "vazia", arquivo "vazio"; lista completa: "esperada: nenhuma (cadeia completa)" (AC 301)
Proof: run suite | test_c301 (tests.test_fase2.TestFase2.test_c301) ... ok

**C302** - WHEN o jogador usa `consultar` THEN a tela SHALL mostrar a frente da fila, o topo da pilha, a custódia, o arquivo e a esperada, sem mudar nada, sem entrar no histórico e nunca como BLOQUEADO (design §6.1; ep §6.3, consultar o próximo item da fila; RF02) · no início: frente E1, topo "pilha vazia" e esperada E2; com a fila vazia, "fila vazia" no lugar da frente (AC 302)
Proof: run suite | test_c302 (tests.test_fase2.TestFase2.test_c302) ... ok

**C303** - WHEN o jogador usa `dica` THEN a tela SHALL mostrar o texto de `dica(s)`, "há solução" ou "sem saída", e nada SHALL entrar no histórico (T-F2-04; D12; AMB-06/DEC-06) · `guardar`, `aceitar`, `guardar`, `dica` → "sem saída"; depois `desfazer`, `dica` → "há solução" (AC 303)
Proof: run suite | test_c303 (tests.test_fase2.TestFase2.test_c303) ... ok

**C304** - WHEN a rota devolvida pela BFS da custódia é jogada pela sessão manual desde o estado inicial THEN cada jogada SHALL voltar ACEITO e a última SHALL voltar OBJETIVO (análogo de T-S1-12; design §1 P1; REQ-TST-10) (AC 304)
Proof: run suite | test_c304 (tests.test_fase2.TestFase2.test_c304) ... ok

**C305** - WHEN a partida de T-F2-12 é jogada pela sessão, com a tela de texto depois de cada passo, THEN a Fase 2 (domínio e tela) SHALL chamar da `ListaDupla`, ao menos uma vez cada, `inserir_fim`, `remover_fim`, `buscar`, `iterar`, `primeiro` e `ultimo` (REQ-F2-03; ep §6.2 e §10; REQ-COB-01) · conferido com um espião nos métodos da `ListaDupla`; `remover_fim` aparece nos 2 desfazer (AC 305)
Proof: run suite | test_c305 (tests.test_fase2.TestFase2.test_c305) ... ok

**C306** - WHEN T07 fecha THEN `docs/notas/T07.md` SHALL ter a seção "Para explicar na apresentação", com a ideia do desfazer por operação inversa, por que a lista é dupla, o custo O(1) de cada transferência e de cada desfazer e os arquivos e funções onde está o código, e `docs/uso_iag.md` SHALL ter a linha de T07 no formato do EP §14.4 (tasks §0, regras 4 e 5; REQ-F2-06; REQ-IAG-01; REQ-IAG-02; CLAUDE.md) (AC 306)
Proof: run suite | test_c306 (tests.test_fase2.TestFase2.test_c306) ... ok

**C307** - WHEN T07 fecha THEN `tests/test_fase2.py` SHALL ter ao menos um teste de cada caso do ep §6.4 no nível da fase, e `python3 -m unittest` SHALL passar inteiro (REQ-F2-13; ep §6.4) · vazia: "pilha vazia", "fila vazia" e "nada a desfazer"; um elemento: o 6º e o 7º passo da solução; vários: pilha cheia e topo errado; remoção do início (`desenfileirar`) e do fim (`remover_fim` no desfazer); tentativas inválidas: as recusas desta fase (AC 307)
Proof: run suite | test_c307 (tests.test_fase2.TestFase2.test_c307) ... ok

### S20 - T05 (integração de B) - `resolver s1 bfs` mostra a AVL dos visitados com 17 chaves, altura 5, LL 1, RR 4, LR 1, RL 0 e 7 primitivas, sem mudar rota nem contagens (P1)

**C308** - WHEN `adicionar(c, no1)` de uma `VisitadosAVL`, importada de `urna_logica.algoritmos.visitados`, recebe uma chave nova THEN a `VisitadosAVL` SHALL devolver `True`, `contem(c)` SHALL passar a `True` e `tamanho()` SHALL crescer 1 (tasks §3, Visitados; design §8.1; AD-002) (AC 308)
Proof: run suite | test_c308 (tests.test_visitados.TestVisitados.test_c308) ... ok

**C309** - IF `adicionar(c, no2)` repete uma chave já guardada com `no1` THEN a `VisitadosAVL` SHALL devolver `False`, manter `tamanho()` e continuar com o primeiro pai, `obter(c) is no1` (design §8.1 "uma chave repetida conserva o primeiro pai"; design §3.1; AD-002) (AC 309)
Proof: run suite | test_c309 (tests.test_visitados.TestVisitados.test_c309) ... ok

**C310** - WHEN só `(3,1,0,0,6)` foi adicionada THEN `dominado((3,1,0,0,5))` SHALL ser `True` e `dominado((3,1,0,0,6))` também `True`, porque energia igual conta como ≥ (T-AVL-10 "→ dominado"; design §8.2; DEC-04; AMB-04) (AC 310)
Proof: run suite | test_c310 (tests.test_visitados.TestVisitados.test_c310) ... ok

**C311** - IF a chave guardada com a mesma configuração tem menos energia, ou o `teto` da consulta é de outra configuração, THEN `dominado` SHALL ser `False`: só `(3,1,0,0,4)` guardada → `dominado((3,1,0,0,5))` = `False`; `(3,1,0,0,6)` e `(3,2,0,0,0)` guardadas → `dominado((3,1,0,0,7))` = `False` (design §8.2; DEC-04) · caso forte: `teto(c) is not None` erra o segundo caso (o teto é `(3,2,0,0,0)`); comparar só a configuração, sem a energia, erra o primeiro. (AC 311)
Proof: run suite | test_c311 (tests.test_visitados.TestVisitados.test_c311) ... ok

**C312** - WHEN as 17 chaves descobertas pela BFS de S1 são adicionadas, na mesma ordem, a uma `VisitadosLista` e a uma `VisitadosAVL` THEN, para cada uma das 37 chaves do fecho de S1 com E0 = 6 (montado no teste com `sucessores`), `contem` e `dominado` SHALL responder igual nas duas (tasks §3, Visitados; design §7.4; propriedade própria do plano, fora de tasks.md) (AC 312)
Proof: run suite | test_c312 (tests.test_visitados.TestVisitados.test_c312) ... ok

**C313** - WHEN a BFS exata roda em S0 (E0 = 4) com uma `VisitadosAVL(ao_evento=f)` THEN a BFS SHALL devolver A-B-D-B-F com 10/10/9/1, `max_fronteira` 4 e a ordem de visita de T-S0-03, e a AVL SHALL terminar com 10 chaves, altura 4, LL 0, RR 1, LR 1, RL 0 e 3 primitivas, com `f` recebendo `rotacao` RR na chave `(0,0,0,0,4)` e depois LR na chave `(2,1,1,0,2)` (T-S0-07; T-S0-03; DEC-22; AD-005; espelho de T-WEB-04) (AC 313)
Proof: run suite | test_c313 (tests.test_visitados.TestVisitados.test_c313) ... ok

**C314** - WHEN as chaves de `ordem_descoberta` entram, na mesma ordem, numa `ArvoreBusca` THEN `altura()` SHALL ser 5 para a BFS de S0, 7 para a BFS de S1 e 6 para a DFS de S1 (T-S0-07; design §8.4) (AC 314)
Proof: run suite | test_c314 (tests.test_visitados.TestVisitados.test_c314) ... ok

**C315** - WHEN a BFS exata roda em S1 (E0 = 6) com `VisitadosAVL` THEN a BFS SHALL devolver A-B-D-F com 17/11/10/7, `max_fronteira` 7 e a ordem de visita de T-S1-09, e a AVL SHALL terminar com 17 chaves (os descobertos), altura 5, LL 1, RR 4, LR 1, RL 0 e 7 primitivas (T-S1-13; T-S1-09; RF09; REQ-F4-01; REQ-F4-06; DEC-11; AMB-11; DEC-18) · caso forte: contar as chaves da AVL como visitados dá 17, não 11 (tasks §5). (AC 315)
Proof: run suite | test_c315 (tests.test_visitados.TestVisitados.test_c315) ... ok

**C316** - WHEN a DFS recursiva roda em S1 (E0 = 6) com `VisitadosAVL` THEN a DFS SHALL devolver A-B-A-B-D-F com 16/16/15/5, `prof_max` 6 e a ordem começando `A6 B5 A4 B3 A2 B1 A0 D0(AUT)`, e a AVL SHALL terminar com 16 chaves, altura 5, LL 2, RR 2, LR 0, RL 3 e 10 primitivas (T-S1-13; T-S1-10; DEC-22) (AC 316)
Proof: run suite | test_c316 (tests.test_visitados.TestVisitados.test_c316) ... ok

**C317** - WHEN uma busca termina com `VisitadosAVL` THEN `metricas` SHALL trazer `altura_avl`, `rotacoes` e `rotacoes_primitivas` iguais aos de `metricas_indice()`, que na BFS de S1 são 5, `{'LL': 1, 'RR': 4, 'LR': 1, 'RL': 0}` e 7 (tasks §3, Métricas; design §7.8; REQ-MET-01; ep §15.1) (AC 317)
Proof: run suite | test_c317 (tests.test_visitados.TestVisitados.test_c317) ... ok

**C318** - WHEN a BFS roda em S1 sem que o chamador escolha os visitados THEN `metricas` SHALL trazer `altura_avl` 5 e `rotacoes_primitivas` 7, porque `VisitadosAVL` é o padrão do solver (RF09; tasks §1; AD-002) (AC 318)
Proof: run suite | test_c318 (tests.test_visitados.TestVisitados.test_c318) ... ok

**C319** - WHEN `python3 -m urna_logica resolver s1 bfs` roda THEN a saída SHALL trazer, além da rota A-B-D-F, da ordem de visita e de 17/11/10/7, a linha `AVL dos visitados: 17 chaves, altura 5, rotações LL 1, RR 4, LR 1, RL 0 (7 primitivas)` (RF09; REQ-MET-01; ep §15.1; tasks §1; AD-002) · `resolver s0 bfs` → `AVL dos visitados: 10 chaves, altura 4, rotações LL 0, RR 1, LR 1, RL 0 (3 primitivas)`; `resolver s1 dfs` → `AVL dos visitados: 16 chaves, altura 5, rotações LL 2, RR 2, LR 0, RL 3 (10 primitivas)`. (AC 319)
Proof: run suite | test_c319 (tests.test_visitados.TestVisitados.test_c319) ... ok

**C320** - WHEN esta fatia termina THEN `docs/notas/T05.md` SHALL ganhar, em "Para explicar na apresentação", a aplicação escolhida (estados visitados do solver, design §8.1) com as três razões do design §4.4 (pior caso O(log n); ordem, que dá `teto` e a dominância; determinismo, sem colisões), como os repetidos ficam sem expandir (BFS de S1: 17 chaves, 7 duplicados, 10 expandidos), os números de S0 e S1 (altura 4 contra 5 sem balanceamento; 5 contra 7) e onde está `VisitadosAVL`, e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-01; REQ-F4-06; RF09; ep §8.1; REQ-IAG-01; tasks §0 regras 4 e 5) (AC 320)
Proof: run suite | test_c320 (tests.test_visitados.TestVisitados.test_c320) ... ok

### S21 - T08 - S2 resolvido pelo solver, com mecanismo e alcançáveis (P1)

**C321** - WHEN `carregar_cenario("s2")` roda THEN SHALL devolver (design §7.2, DEC-01, DEC-03, REQ-GER-01, AD-010): · os vértices A Central de Auditoria, B Arquivo Norte, C Arquivo Sul, D Unidade Leste (pista `AUT`), E Unidade Oeste (pista `SEQ`), F Centro de Validação (destino), G Arquivo Oeste e H Sala de Controle (mecanismo `PAINEL`); · a porta `PAINEL` em B–D, `requisitos_entrada {F: AUT, G: SEQ}` e `E0 = 8`; · `x` e `y` inteiros, na caixa 0 0 1200 800, iguais aos de `.specs/features/interface-web/referencia/coordenadas/s2.json`; se esse arquivo ainda não existir quando a fatia começar, a fatia o cria no formato `{"A": [x, y], ...}` (o dono das coordenadas é quem desenha o cenário primeiro); · as portas `AUT@DF`, `AUT@FH`, `PAINEL@BD`, `SEQ@CG`, `SEQ@DG` e `SEQ@EG`, nos bits 1, 2, 4, 8, 16 e 32. (AC 321)
Proof: run suite | test_c321 (tests.test_mapa_s2.TestMapaS2.test_c321) ... ok

**C322** - WHEN o grafo de S2 é examinado THEN SHALL ter 8 vértices, 10 arestas, A com grau 3 e exatamente os caminhos simples A-H-F, A-B-D-F, A-C-G-D-F e A-C-E-G-D-F de A até F (T-S2-01, REQ-F3-03). (AC 322)
Proof: run suite | test_c322 (tests.test_mapa_s2.TestMapaS2.test_c322) ... ok

**C323** - WHEN o jogador vai de A para H em S2 THEN o estado SHALL ser `(H, ∅, {PAINEL@BD}, 0, 7)`, com a chave `(7,0,4,0,7)`. Os eventos SHALL ser `andar {de: A, para: H, energia: 7}`, `mecanismo {id: PAINEL}` e `porta {id: PAINEL@BD}` (R5, DEC-03, AMB-03, AD-005). (AC 323)
Proof: run suite | test_c323 (tests.test_mapa_s2.TestMapaS2.test_c323) ... ok

**C324** - WHEN a BFS roda no grafo puro de S2 THEN SHALL devolver A-H-F. O grafo puro é o mesmo grafo pelo `ProblemaGrafo`, sem portas nem pistas. Em S2, `validar_rota(A-H-F)` SHALL recusar no movimento 2 com "porta AUT@FH fechada (requer AUT)" (T-S2-02, REQ-F3-11 (c)). (AC 324)
Proof: run suite | test_c324 (tests.test_mapa_s2.TestMapaS2.test_c324) ... ok

**C325** - WHEN `validar_rota` roda em S2 THEN SHALL (T-S2-03, T-S2-04, T-S2-05, REQ-F3-11 (b), REQ-F3-12): · recusar A-C-G-D-F no movimento 2, com "porta SEQ@CG fechada (requer SEQ)"; · recusar A-B-D-F no movimento 2, com "porta PAINEL@BD fechada (requer PAINEL)"; · aceitar A-C-E-G-D-F e A-H-A-B-D-F, com 5 movimentos cada. (AC 325)
Proof: run suite | test_c325 (tests.test_mapa_s2.TestMapaS2.test_c325) ... ok

**C326** - WHEN as buscas exatas rodam em S2 com `E0 = 8` THEN SHALL devolver (T-S2-06, REQ-GER-07, AD-007): · BFS: A-C-E-G-D-F, com 55/36/35/21 e `max_fronteira` 20; · DFS recursiva: A-B-A-C-E-C-G-D-F, com 37/37/36/12 e `prof_max` 8; · DFS iterativa: a mesma rota e a mesma ordem da recursiva. (AC 326)
Proof: run suite | test_c326 (tests.test_mapa_s2.TestMapaS2.test_c326) ... ok

**C327** - WHEN `alcancaveis` roda em S2 com `E0` igual a 5, 6, 8 e 10 THEN SHALL dar 41, 63, 130 e 201 estados e 22, 29, 39 e 39 configurações. Com `expandir_objetivo=False`, SHALL dar 41, 61, 122 e 188 estados (T-S2-08, D16). (AC 327)
Proof: run suite | test_c327 (tests.test_mapa_s2.TestMapaS2.test_c327) ... ok

**C328** - IF S2 começa com `E0 = 4` THEN BFS e DFS SHALL devolver `sucesso` falso (T-S2-09). (AC 328)
Proof: run suite | test_c328 (tests.test_mapa_s2.TestMapaS2.test_c328) ... ok

**C329** - WHEN os 130 estados alcançáveis de S2 com `E0 = 8` são percorridos THEN cada um SHALL passar nas conferências abaixo (T-S2-10, T-MAP-03, I1–I4): · I1–I4 valem; · `estado_da_chave` desfaz a chave; · os 130 rótulos são distintos; · as jogadas recusadas em T-S2-02…04 faltam em `sucessores`. · `(H,∅,{PAINEL@BD},0,7)` → só A; `(C,∅,∅,0,7)` → A e E; `(B,∅,∅,0,7)` → só A. (AC 329)
Proof: run suite | test_c329 (tests.test_mapa_s2.TestMapaS2.test_c329) ... ok

**C330** - WHEN a BFS exata e a DFS exata de S2 usam `VisitadosAVL` THEN a AVL SHALL terminar assim (T-S2-11, DEC-22, REQ-F4-05): · BFS: 55 chaves, altura 7, LL 8, RR 3, LR 7, RL 6 (37 primitivas), e altura 13 sem balanceamento; · DFS: 37 chaves, altura 6, LL 4, RR 5, LR 1, RL 6 (23 primitivas), e altura 9 sem balanceamento. (AC 330)
Proof: run suite | test_c330 (tests.test_mapa_s2.TestMapaS2.test_c330) ... ok

**C331** - WHEN o usuário roda `python3 -m urna_logica resolver s2 bfs` THEN a saída SHALL conter "rota: A-C-E-G-D-F", "descobertos 55", "visitados 36", "expandidos 35", "duplicados 21", "max_fronteira 20" e a métrica `altura_avl` 7 (design §7.7 (a), §7.9, REQ-F3-06). · `resolver s2 dfs` → "rota: A-B-A-C-E-C-G-D-F" e "prof_max 8". · `resolver s2 bfs --arvore` → 40 linhas de nós, "árvore cortada: 40 de 55 nós" e "nós por nível: 1 3 3 7 9 18 14". · Cenário desconhecido → "cenário desconhecido: s9 (aceitos: s0, s1, s2, custodia)", pela regra do critério 100. (AC 331)
Proof: run suite | test_c331 (tests.test_mapa_s2.TestMapaS2.test_c331) ... ok

**C332** - WHEN a fatia fecha THEN `docs/notas/T08.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F3-03, REQ-F3-12, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz: · o mapa final e os dois cenários de teste do §7.5; · o mecanismo, e por que `portas` entra na chave (DEC-03); · os alcançáveis; · onde está cada parte. (AC 332)
Proof: run suite | test_c332 (tests.test_mapa_s2.TestMapaS2.test_c332) ... ok

### S22 - T08 - S2 jogável no terminal e selo 3 pela partida manual (P1)

**C333** - WHEN o jogador escolhe `s2` na Fase 3 de `--texto` THEN a sessão SHALL começar em `(A, ∅, ∅, 0, 8)`. Estas jogadas SHALL voltar BLOQUEADO (tasks §6, T-S2-02…04, REQ-F3-10): · F depois de A-H, com "porta AUT@FH fechada (requer AUT)"; · D depois de A-B, com "porta PAINEL@BD fechada (requer PAINEL)"; · G depois de A-C, com "porta SEQ@CG fechada (requer SEQ)". · O menu da Fase 3 passa a aceitar `s0`, `s1` e `s2`. (AC 333)
Proof: run suite | test_c333 (tests.test_texto_fase3.TestTextoFase3.test_c333) ... ok

**C334** - WHEN o teste do critério 115 roda com S2 (`E0 = 8`) THEN o fecho jogável SHALL ter 122 estados. Em todos, as jogadas aceitas pela sessão SHALL ser as de `sucessores` (T-INT-01, REQ-TST-10, D16). (AC 334)
Proof: run suite | test_c334 (tests.test_texto_fase3.TestTextoFase3.test_c334) ... ok

**C335** - WHEN a partida manual de S2 chega a F por A-H-A-B-D-F THEN a sessão SHALL conceder o selo 3 (T-INT-02, REQ-GER-12, design §9): · `jogar` devolve OBJETIVO; · `validar_rota` aceita a trilha; · `selo` devolve 3, e os selos passam a [3]; · a sessão emite `selo {i: 3}`. · Caso forte: com `validar_rota` trocado no teste por uma versão que recusa, a mesma partida chega a OBJETIVO sem selo. (AC 335)
Proof: run suite | test_c335 (tests.test_texto_fase3.TestTextoFase3.test_c335) ... ok

**C336** - WHEN a BFS resolve S2 THEN a rota A-C-E-G-D-F SHALL passar em `validar_rota`. Nem a busca nem `resolver s2 …` SHALL conceder selo: um `Progresso` espião não recebe nenhuma chamada a `conceder` (T-INT-02, DEC-15). (AC 336)
Proof: run suite | test_c336 (tests.test_texto_fase3.TestTextoFase3.test_c336) ... ok

**C337** - WHEN o jogador chega a F de novo em S2, depois de `reiniciar` THEN `conceder(3)` SHALL devolver `False`, nenhum evento `selo` SHALL sair e os selos SHALL continuar [3]. Chegar ao objetivo de S0 ou de S1 SHALL não conceder selo (design §9, AD-014, REQ-GER-12). (AC 337)
Proof: run suite | test_c337 (tests.test_texto_fase3.TestTextoFase3.test_c337) ... ok

**C338** - WHEN a fatia fecha THEN `docs/notas/T08.md` SHALL explicar por que o selo 3 refaz a rota com `validar_rota` em vez de confiar na sessão, e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-GER-12, REQ-IAG-01, RF12). (AC 338)
Proof: run suite | test_c338 (tests.test_texto_fase3.TestTextoFase3.test_c338) ... ok

### S23 - T08 - dominância no solver e aviso JÁ EXPLORADO na partida (P1)

**C339** - WHERE a política é `dominancia`, WHEN um sucessor `s'` é gerado THEN a busca SHALL descartá-lo se `visitados.dominado(chave(s'))` (design §8.2, DEC-04, AMB-04): · isso acontece quando já existe chave com a mesma configuração `(pos, P, L, k)` e energia ≥ `e(s')`; · na `VisitadosAVL`, a consulta usa `teto` e compara o prefixo. · Com um `Visitados` espião, a política exata nunca chama `dominado`, e a dominância o chama uma vez por sucessor gerado. (AC 339)
Proof: run suite | test_c339 (tests.test_dominancia.TestDominancia.test_c339) ... ok

**C340** - WHEN BFS e DFS com dominância rodam THEN SHALL devolver (T-S0-06, T-S1-14, T-S2-07): · S0: BFS A-B-D-B-F, 6/6/5/2, `max_fronteira` 2; DFS A-B-D-B-F, 6/6/5/2. · S1: BFS A-B-D-F, 11/8/7/6, `max_fronteira` 4; DFS A-B-D-C-E-F, 13/13/12/8. · S2: BFS A-C-E-G-D-F, 23/17/16/11, `max_fronteira` 8; DFS A-C-E-C-G-D-F, 17/17/16/9. (AC 340)
Proof: run suite | test_c340 (tests.test_dominancia.TestDominancia.test_c340) ... ok

**C341** - WHEN o usuário roda `resolver s2 bfs --politica dominancia` THEN a saída SHALL conter "rota: A-C-E-G-D-F", "descobertos 23", "visitados 17", "expandidos 16", "duplicados 11" e "max_fronteira 8" (design §11.1, T-S2-07). (AC 341)
Proof: run suite | test_c341 (tests.test_dominancia.TestDominancia.test_c341) ... ok

**C342** - IF a política `dominancia` é pedida com `dfs_iterativa` THEN `resolver` SHALL escrever "a DFS iterativa só aceita a política exata" no stderr e sair com 2 (design §11.1, T-S2-07, AD-007, porta P20). (AC 342)
Proof: run suite | test_c342 (tests.test_dominancia.TestDominancia.test_c342) ... ok

**C343** - WHEN o jogador faz B e depois A na sessão de S2 THEN as duas jogadas SHALL voltar ACEITO: a primeira sem aviso e a segunda com `aviso` "JÁ EXPLORADO". A configuração `(A, ∅, ∅, 0)` já foi ocupada com energia 8 ≥ 6. A CLI SHALL mostrar "ACEITO · JÁ EXPLORADO" (T-F4-05, DEC-04, AMB-04, REQ-F3-10). · S1, B e A → o mesmo aviso no A. · S0, B, D, B → nenhum aviso, porque B com `AUT` é uma configuração nova. (AC 343)
Proof: run suite | test_c343 (tests.test_dominancia.TestDominancia.test_c343) ... ok

**C344** - WHEN a sessão decide o aviso THEN SHALL comparar o estado novo com uma `VisitadosAVL` de todo estado ocupado desde o último `reiniciar`, inclusive o inicial, antes de inserir o novo. `desfazer` SHALL não apagar nada dessa memória, e `reiniciar` SHALL zerá-la (D17, RF09, REQ-F4-01). · S2 com C, `desfazer`, B, A, C → aviso no A e no último C. · Depois de `reiniciar`, B → sem aviso. (AC 344)
Proof: run suite | test_c344 (tests.test_dominancia.TestDominancia.test_c344) ... ok

**C345** - WHERE a fase tem `dominancia_manual` falso, como a Fase 4, a sessão SHALL nunca dar o aviso "JÁ EXPLORADO"; o mapa tem `dominancia_manual` verdadeiro em todos os cenários (DEC-04). (AC 345)
Proof: run suite | test_c345 (tests.test_dominancia.TestDominancia.test_c345) ... ok

**C346** - IF a DFS marca visitados só por `(pos, P, L, k)` THEN SHALL devolver `sucesso` falso no grafo A–B, A–C, B–C, C–F, com início A, destino F e `E0 = 2`. Essa DFS é um adaptador escrito no teste. No mesmo grafo, a DFS com chave completa, a DFS com dominância e a BFS SHALL devolver A-C-F (T-F4-06, DEC-04). (AC 346)
Proof: run suite | test_c346 (tests.test_dominancia.TestDominancia.test_c346) ... ok

**C347** - WHEN o teste de T-F4-11 gera 400 mapas THEN as cinco buscas SHALL concordar, em cada mapa, sobre existir solução: BFS exata, BFS com dominância, DFS recursiva exata, DFS recursiva com dominância e DFS iterativa (T-F4-11 (a), REQ-GER-08): · um único `Random(12345)` gera os 400 mapas; · o gerador segue o pseudo-código do design §8.2, com avaliação em curto-circuito; · cada mapa é montado como dicionário e carregado por `carregar_cenario`. (AC 347)
Proof: run suite | test_c347 (tests.test_dominancia.TestDominancia.test_c347) ... ok

**C348** - WHEN um desses mapas tem solução THEN as buscas SHALL cumprir (T-F4-11 (b)–(e)): · BFS exata e BFS com dominância devolvem rotas do mesmo comprimento, igual ao mínimo da força bruta quando `E0 ≤ 8`; · toda rota das cinco buscas passa em `validar_rota`. · IF nenhuma busca acha solução THEN a força bruta SHALL também não achar. Nos 400 mapas, a DFS iterativa SHALL repetir a ordem de visita e a rota da recursiva. (AC 348)
Proof: run suite | test_c348 (tests.test_dominancia.TestDominancia.test_c348) ... ok

**C349** - WHEN o gerador segue o pseudo-código THEN os totais SHALL ser 313 mapas com solução, 245 conferidos pela força bruta e 11 dos 313 perdidos pela DFS com chave sem energia. Dois processos, com `PYTHONHASHSEED` 0 e 1, SHALL dar os mesmos totais (T-F4-11, DEC-21, RNF-04). (AC 349)
Proof: run suite | test_c349 (tests.test_dominancia.TestDominancia.test_c349) ... ok

**C350** - WHEN a fatia fecha THEN `docs/notas/T08.md` SHALL ter o lema de dominância, por que a energia precisa estar na chave (T-F4-06) e o custo O(log n) do `teto`. `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-07, REQ-IAG-01, REQ-IAG-02, RF12). (AC 350)
Proof: run suite | test_c350 (tests.test_dominancia.TestDominancia.test_c350) ... ok

### S24 - T09 - Fase 4 jogável: pares de estados, rotações e selo 4 (P1)

**C351** - WHEN `dados/fase4_quiz.json` é carregado THEN SHALL trazer os pares p1…p6, na forma `{id, cenario, rota_a, rota_b, pergunta_f}`, e as sequências `[30,20,10]`, `[10,20,30]`, `[30,10,20]`, `[10,30,20]` e `{"busca": "bfs", "cenario": "s0"}`, sem resposta nenhuma (DEC-12, AMB-12, DEC-17, design §1 P3, porta P45). · p1, s1: A-B-A-C-E × A-B-D-C-E, com pergunta de F. · p2, s2: A-H-A-H-A-H-A-H × A-H-A-B-D-B-A-H, com pergunta de F. · p3, s2: A-B-A × A-H-A. · p4, s1: A-B-D × A-C-D. · p5, s1: A-B-D-C-E-C × A-C-E-C-D-C. · p6, s2: A-B-A-C-E-C × A-C-E-C. (AC 351)
Proof: run suite | test_c351 (tests.test_fase4.TestFase4.test_c351) ... ok

**C352** - IF uma rota de `dados/fase4_quiz.json` é inválida THEN a carga SHALL lançar `ErroCenario` citando o par, o campo, o movimento e o motivo (DEC-12, AMB-12, porta P45). · Com a rota_b de p1 trocada por A-C-E-F → "par p1: rota_b inválida no movimento 3: porta AUT@EF fechada (requer AUT)". (AC 352)
Proof: run suite | test_c352 (tests.test_fase4.TestFase4.test_c352) ... ok

**C353** - WHEN um par é avaliado THEN os dois estados SHALL sair de `validar_rota(..., exigir_objetivo=False)`. A fase SHALL calcular as duas chaves, os componentes que diferem (`difere`, com índices a partir de 0) e os destinos de `sucessores` de cada estado (T-F4-01…04, REQ-F4-08, REQ-F3-09, DEC-13, AMB-13). · p1: chaves `(4,2,0,0,2)` × `(4,3,3,0,2)`; `difere` [1, 2]; destinos [C] × [C, F]. · p2: chaves `(7,0,4,0,1)` × `(7,1,7,0,1)`; `difere` [1, 2]; destinos [A] × [A, F]. · p3: chaves `(0,0,0,0,6)` × `(0,0,4,0,6)`; `difere` [2]; destinos [B, C, H] nos dois. · p4: chave `(3,1,3,0,4)` nos dois; `difere` []; destinos [B, C, F]. · p5: chave `(2,3,3,0,1)` nos dois; `difere` []; destinos [A, D, E]. · p6: chaves `(2,2,56,0,3)` × `(2,2,56,0,5)`; `difere` [4]; destinos [A, E, G] nos dois. (AC 353)
Proof: run suite | test_c353 (tests.test_fase4.TestFase4.test_c353) ... ok

**C354** - WHEN a BFS exata de S1 gera `(D,{AUT},e4)` pela segunda vez, a partir de C THEN SHALL contá-lo como duplicado, com `duplicado {chave: (3,1,3,0,4), de: 2}`, e expandi-lo uma vez só (T-F4-03, REQ-F4-06, RF08). (AC 354)
Proof: run suite | test_c354 (tests.test_fase4.TestFase4.test_c354) ... ok

**C355** - WHEN a Fase 4 começa THEN o estado SHALL estar na Parte A, "O estado que parece igual" (o enigma do ep.txt §8.2), no par 1 de 6: `(E,{SEQ},e2)` pela rota A-B-A-C-E e `(E,{AUT,SEQ},e2)` pela rota A-B-D-C-E, com a pergunta "mesma chave?" e as chaves ocultas. A resposta certa SHALL ser `RESPONDER_CHAVE {resposta: "diferente"}`: as chaves são `(4,2,0,0,2)` e `(4,3,3,0,2)`, e as saídas, [C] e [C, F]. A tela SHALL mostrar o sobretítulo "FASE 4 · O COFRE DOS ESTADOS" e a abertura, com as linhas 457–460 do ep.txt (T-F4-01, T-F4-08, DEC-12, AMB-12, SUG-04, ep.txt §8). (AC 355)
Proof: run suite | test_c355 (tests.test_fase4.TestFase4.test_c355) ... ok

**C356** - WHEN o jogador responde certo THEN `jogar` SHALL devolver ACEITO e revelar as chaves, `difere` e os movimentos. Nos pares com `pergunta_f`, a pergunta seguinte SHALL ser "qual permite entrar em F?", e a resposta certa é o estado com `AUT` (T-F4-08, DEC-12, D19). · p1: `RESPONDER_CHAVE {resposta: "diferente"}` → ACEITO; `RESPONDER_F {estado: 2}` → ACEITO. (AC 356)
Proof: run suite | test_c356 (tests.test_fase4.TestFase4.test_c356) ... ok

**C357** - IF o jogador responde errado THEN `jogar` SHALL devolver BLOQUEADO, com as duas chaves e os movimentos de cada estado, sem mudar o estado nem o histórico. A próxima resposta certa SHALL contar o par como acertado (T-F4-08, REQ-GER-04, design §8.4). · p1, `mesma` → "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]". · p4, `diferente` → "iguais: (3,1,3,0,4) × (3,1,3,0,4); saídas [B, C, F] × [B, C, F]". · p1, `RESPONDER_F {estado: 1}` → "só o estado 2 entra em F: saídas [C] × [C, F]". (AC 357)
Proof: run suite | test_c357 (tests.test_fase4.TestFase4.test_c357) ... ok

**C358** - WHEN as respostas certas são calculadas THEN SHALL vir só de `chave` e de `sucessores`, no domínio. `saidas()` da Fase 4 SHALL listar as respostas possíveis com `ok` e `motivo` `None`, sem revelar a certa (design §1 P3, DEC-25). · Caso forte: num arquivo de teste com a rota_a e a rota_b de p1 trocadas, a resposta certa de F passa a ser o estado 1. (AC 358)
Proof: run suite | test_c358 (tests.test_fase4.TestFase4.test_c358) ... ok

**C359** - IF a ação não cabe no momento THEN `jogar` SHALL devolver BLOQUEADO com uma destas mensagens (D19, REQ-GER-04, RNF-03): · `PROXIMO_PAR` antes de terminar o par → "responda o par atual primeiro". · `PROXIMO_PAR` depois de p6 → "não há mais pares". · `RESPONDER_F` antes da resposta da chave → "responda a pergunta atual: mesma chave?". · resposta a um par já terminado → "par já respondido: peça o próximo par". · ação da Parte B com a Parte A aberta, e o inverso → "abra a Parte B" e "abra a Parte A". · `INSERIR_PROXIMA` com rotação pendente → "identifique a rotação: LL, RR, LR ou RL". · identificação sem rotação pendente → "nenhuma rotação pendente". · `INSERIR_PROXIMA` depois da última sequência → "todas as sequências já foram inseridas". (AC 359)
Proof: run suite | test_c359 (tests.test_fase4.TestFase4.test_c359) ... ok

**C360** - WHEN `ESCOLHER_PARTE {parte: "B"}` e depois `INSERIR_PROXIMA` são jogados THEN a fase SHALL inserir a próxima chave da sequência atual numa AVL. No fim de uma sequência, a fase SHALL começar a seguinte com a árvore vazia (design §4.4, §8.4, REQ-F4-04, AD-015). · `[30,20,10]` dá LL em 30; `[10,20,30]`, RR em 10; `[30,10,20]`, LR em 30; `[10,30,20]`, RL em 10. · As quatro terminam com raiz 20 e altura 2. (AC 360)
Proof: run suite | test_c360 (tests.test_fase4.TestFase4.test_c360) ... ok

**C361** - WHEN uma inserção desbalanceia a árvore THEN a fase SHALL guardar `pendente {no, fb, nos}`, o retrato da árvore antes da rotação, com `h` e `fb` de cada nó, e SHALL aceitar só `IDENTIFICAR_ROTACAO` até a resposta certa (design §8.4, REQ-F4-05, AD-005). · `[10,30,20]` antes da rotação: 10 com h 3 e fb −2; 30 com h 2 e fb +1; 20 com h 1 e fb 0. (AC 361)
Proof: run suite | test_c361 (tests.test_fase4.TestFase4.test_c361) ... ok

**C362** - IF o jogador responde LL em `[10,30,20]` THEN `jogar` SHALL devolver BLOQUEADO com "fb(10) = −2 e fb(30) = +1 → caso RL". A resposta RL SHALL ser aceita e emitir `rotacao {caso: RL, no: 10}` e `arvore {nos}` (T-F4-09). (AC 362)
Proof: run suite | test_c362 (tests.test_fase4.TestFase4.test_c362) ... ok

**C363** - WHEN a quinta sequência insere as chaves da BFS exata de S0 THEN SHALL haver 11 tentativas, na ordem dos eventos `descobrir` e `duplicado`: um RR em `(0,0,0,0,4)` na 6ª e um LR em `(2,1,1,0,2)` na 8ª. O jogo SHALL pedir a identificação de cada um (T-F4-12, T-S0-07). · Recusa no RR: "fb((0,0,0,0,4)) = −2 e fb((1,0,0,0,3)) = −1 → caso RR". · Recusa no LR: "fb((2,1,1,0,2)) = +2 e fb((1,1,1,0,1)) = −1 → caso LR". (AC 363)
Proof: run suite | test_c363 (tests.test_fase4.TestFase4.test_c363) ... ok

**C364** - WHEN a 10ª tentativa da quinta sequência insere `(2,1,1,0,0)`, já na árvore, THEN `jogar` SHALL devolver ACEITO com o aviso "estado já registrado — não será expandido". A árvore SHALL ficar como estava, e o evento `repetida {chave}` SHALL sair (design §8.4, REQ-F4-06, REQ-TST-08). (AC 364)
Proof: run suite | test_c364 (tests.test_fase4.TestFase4.test_c364) ... ok

**C365** - WHEN a Parte A está toda certa e cada caso (LL, RR, LR e RL) teve um acerto THEN `jogar` SHALL devolver OBJETIVO, e o selo 4 SHALL ser concedido, qualquer que seja a ordem das partes (T-F4-08, AD-015, REQ-GER-12). · Caso forte: 5 pares certos e os quatro casos → sem selo. · 6 pares certos e só LL, RR e LR → sem selo. · Parte B inteira antes da Parte A → o selo sai no último par. (AC 365)
Proof: run suite | test_c365 (tests.test_fase4.TestFase4.test_c365) ... ok

**C366** - WHEN o jogador pede `desfazer` na Fase 4 THEN a sessão SHALL voltar ao estado anterior, inclusive a árvore da Parte B, com o mesmo retrato `nos`. `reiniciar` SHALL voltar ao par 1 e à primeira sequência, sem tocar os selos. Depois do OBJETIVO, valem as regras do critério 109 (REQ-GER-05, REQ-GER-06, DEC-05, AD-014). · Depois da 3ª inserção de `[30,20,10]`, com a rotação pendente, `desfazer` → árvore com 30 e 20, sem pendência. (AC 366)
Proof: run suite | test_c366 (tests.test_fase4.TestFase4.test_c366) ... ok

**C367** - WHEN o jogador pede `relatorio` THEN a Fase 4 SHALL mostrar, para `[10,20,30,40,50,25]` (T-F4-10, REQ-F4-09, REQ-F4-03, REQ-F4-05): · as rotações RR em 10, RR em 30 e RL em 20, cada uma com `h` e `fb` de cada nó antes e depois; · a árvore final `30(20(10,25),40(—,50))`, com altura 3; · `buscar(25)` achado em 3 passos e `buscar(35)` não achado depois de 2 passos; · os 7 duplicados não expandidos da BFS exata de S1. · Caso forte: no "antes" do RR em 30, os nós 30 e 20 aparecem com fb −2, e o relatório nomeia 30, o nó desbalanceado mais baixo. (AC 367)
Proof: run suite | test_c367 (tests.test_fase4.TestFase4.test_c367) ... ok

**C368** - WHEN o usuário escolhe `4` no menu de `--texto` THEN a Fase 4 SHALL aceitar estes comandos e mostrar a árvore com `h` e `fb` de cada nó (design §11.2, REQ-GER-09, REQ-F4-05): · `parte a` e `parte b`; · `mesma`, `diferente`, `qual 1` e `qual 2`; · `proximo`, `inserir`, `ll`, `rr`, `lr`, `rl` e `relatorio`; · os comandos da fase. · O script `4`, `mesma`, `diferente`, `qual 2` → BLOQUEADO "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]", ACEITO e ACEITO. · Opção `9` → "opção inválida: escolha 1, 2, 3, 4 ou 0", pela regra do critério 116. (AC 368)
Proof: run suite | test_c368 (tests.test_fase4.TestFase4.test_c368) ... ok

**C369** - WHEN o teste estático varre `dominio/fase4.py` THEN SHALL achar zero `sorted(`, `.sort(`, `set(`, `frozenset(` e literal ou compreensão de conjunto. Todo texto mostrado pela fase SHALL vir de `fase4.MENSAGENS` (D18, CLAUDE.md, RNF-02). (AC 369)
Proof: run suite | test_c369 (tests.test_fase4.TestFase4.test_c369) ... ok

**C370** - WHEN a fatia fecha THEN `docs/notas/T09.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-01, REQ-F4-07, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz: · a aplicação da AVL e por quê; · a complexidade de busca e inserção em função da altura: O(h), com h ≤ 1,44 log₂(n+2); · as quatro rotações; · a chave que separa estados que parecem iguais; · onde está cada parte. (AC 370)
Proof: run suite | test_c370 (tests.test_fase4.TestFase4.test_c370) ... ok

### S25 - T10 - o lote "Verídia-Centro" vira E1…E6 e a cadeia [E2, E4, E1, E6], e "Verídia-Norte" é recusado (P1)

**C371** - WHEN a Fase 5 lê `urna_logica/dados/lotes_fase5.csv` THEN SHALL oferecer exatamente os lotes "Verídia-Centro" e "Verídia-Norte", nessa ordem, a do arquivo, com o cabeçalho `lote,id_registro,zona,secao,opcao,timestamp,status` e `opcao` só de `OPC-1` a `OPC-5`. (DEC-14; AMB-14; DEC-16; REQ-IAG-02; design §10.2) · "Verídia-Centro": as 12 linhas da tabela do design §10.2, na ordem dela, com `opcao` em ciclo de `OPC-1` a `OPC-5`; "Verídia-Norte": as mesmas 12 mais a 13ª, `VR-0107,02,021,OPC-2,17:50:00,PENDENTE`, para a recusa vir do id e não de uma linha idêntica. (AC 371)
Proof: run suite | test_c371 (tests.test_lote.TestLote.test_c371) ... ok

**C372** - IF o jogador seleciona o lote "Verídia-Norte" THEN a Fase 5 SHALL responder BLOQUEADO com "id VR-0107 repetido" e continuar na etapa de lote, sem lote escolhido. (T-F5-01; DEC-14; REQ-GER-04) · lote "Verídia-Sul", que não está no arquivo → BLOQUEADO com "lote desconhecido: Verídia-Sul". (AC 372)
Proof: run suite | test_c372 (tests.test_lote.TestLote.test_c372) ... ok

**C373** - WHEN o jogador seleciona "Verídia-Centro" THEN a Fase 5 SHALL aceitar o lote com 12 registros, na ordem do arquivo, e passar à etapa de ordenação. (DEC-14; REQ-F5-01; design §10.1) (AC 373)
Proof: run suite | test_c373 (tests.test_lote.TestLote.test_c373) ... ok

**C374** - WHEN o lote "Verídia-Centro" é ordenado pela regra de auditoria `zona, secao, timestamp` com Bubble, Merge ou Quick THEN a etapa SHALL aceitar (`primeiro_erro` nulo e `conservado` verdadeiro) e as evidências E1…E6 SHALL ser VR-0107, VR-0112, VR-0103, VR-0110, VR-0101 e VR-0105. (T-F5-02; REQ-F5-01; REQ-F5-11; design §10.3) · ordem pela chave total [derivado]: VR-0109, VR-0107, VR-0112, VR-0102, VR-0103, VR-0111, VR-0110, VR-0101, VR-0106, VR-0104, VR-0105, VR-0108; o único empate total, VR-0101 com VR-0106, não muda rótulo porque VR-0106 é PENDENTE. (AC 374)
Proof: run suite | test_c374 (tests.test_lote.TestLote.test_c374) ... ok

**C375** - IF o jogador ordena o lote com um critério diferente da regra de auditoria THEN a etapa SHALL responder BLOQUEADO com o texto do primeiro erro, no formato da Fase 1, e continuar na ordenação. (design §5.3; REQ-F5-01; REQ-GER-04) · Merge ou Bubble com `zona` → `primeiro_erro` 2 e "VR-0103 (01/013) antes de VR-0109 (01/011): seção" [derivado]; caso forte, `zona, secao` → `primeiro_erro` 0 e "VR-0107 (01/011/17:41:30) antes de VR-0109 (01/011/17:12:00): horário" [derivado]. (AC 375)
Proof: run suite | test_c375 (tests.test_lote.TestLote.test_c375) ... ok

**C376** - WHEN a ordenação do lote é aceita THEN a Fase 5 SHALL derivar a cadeia [E2, E4, E1, E6], os locais [J, I, K, L] e as arquivadas E3 e E5, tomando as evidências com seção hospedada no mapa (011 → K, 012 → J, 021 → I, 031 → L) e ordenando-as com o `merge_sort` do projeto por `(timestamp, id_registro)`. (T-F5-03; REQ-F5-03; REQ-F5-11; design §10.3) (AC 376)
Proof: run suite | test_c376 (tests.test_lote.TestLote.test_c376) ... ok

**C377** - IF um lote de teste troca os horários de VR-0107 e VR-0112 THEN a cadeia derivada SHALL ser [E1, E4, E2, E6], com locais [K, I, J, L] [derivado]. (REQ-F5-03; design §10.3) · prova que a cadeia não está escrita no código: o T-F5-03 sozinho passa com [E2, E4, E1, E6] fixo. (AC 377)
Proof: run suite | test_c377 (tests.test_lote.TestLote.test_c377) ... ok

**C378** - IF um lote de teste põe VR-0110 (E4) às 17:05:00, o mesmo horário de VR-0112 (E2) THEN a cadeia derivada SHALL ser [E4, E2, E1, E6], com locais [I, J, K, L], porque o desempate é por `id_registro` (VR-0110 antes de VR-0112) [derivado]. (REQ-F5-11; design §10.3) · desempate pelo rótulo E daria [E2, E4, E1, E6]: o caso separa as duas leituras. (AC 378)
Proof: run suite | test_c378 (tests.test_lote.TestLote.test_c378) ... ok

**C379** - IF um lote de teste traz dois registros DIVERGENTE com a mesma `zona`, `secao` e `timestamp`, VR-0002 antes de VR-0001 no arquivo THEN os rótulos SHALL seguir a chave total, E1 = VR-0001 e E2 = VR-0002, com Bubble, Merge e Quick. (REQ-F5-11; design §10.3, "chave total") · o T-F5-02 não pega esse erro: o único empate total do lote real envolve um registro PENDENTE. (AC 379)
Proof: run suite | test_c379 (tests.test_lote.TestLote.test_c379) ... ok

### S26 - T10 - `python3 -m urna_logica resolver s3 bfs` imprime A-C-E-C-J-I-J-K-L-G-D-F com 1 444/1 146/1 145/2 020 (P1)

**C380** - WHEN S3 é montado com o lote "Verídia-Centro" THEN o cenário SHALL ter 12 vértices, 19 arestas, E0 = 14, `requisitos_objetivo` [AUT], cadeia [E2, E4, E1, E6] e locais {E2: J, E4: I, E1: K, E6: L}, vindos da derivação, enquanto `urna_logica/dados/cenario_s3.json` SHALL gravar `"cadeia": []` e `"locais_cadeia": {}`. (REQ-F5-01; REQ-F5-03; REQ-IAG-02; design §10.4; AD-009) · vértices novos: I "Escola Aurora" (seção 021), J "Escola Brisa" (012), K "Ginásio Cedro" (011) e L "Biblioteca Duna" (031), nomes fictícios; arestas novas A–I, B–I, I–J, C–J, J–K, E–K, K–L, G–L (porta SEQ) e H–L; cada vértice com `x` e `y` na caixa 0 0 1200 800, iguais aos de `.specs/features/interface-web/referencia/coordenadas/s3.json`, que a fatia cria no formato `{"A": [x, y], ...}` se ainda não existir (AD-010). (AC 380)
Proof: run suite | test_c380 (tests.test_resolver_s3.TestResolverS3.test_c380) ... ok

**C381** - WHEN `python3 -m urna_logica resolver s3 bfs` roda THEN o sistema SHALL imprimir a rota A-C-E-C-J-I-J-K-L-G-D-F, 11 movimentos, energia gasta 11, descobertos 1 444, visitados 1 146, expandidos 1 145, duplicados 2 020, max_fronteira 320 e `tempo_ms`, e sair com código 0 [oráculo]. (T-F5-04; RF10; REQ-F5-04) (AC 381)
Proof: run suite | test_c381 (tests.test_resolver_s3.TestResolverS3.test_c381) ... ok

**C382** - WHEN `python3 -m urna_logica resolver s3 dfs` roda THEN o sistema SHALL imprimir A-B-A-B-I-J-I-A-C-E-K-L-G-D-F, 14 movimentos, energia gasta 14, descobertos 985, visitados 985, expandidos 984, duplicados 1 238, prof_max 14 e `tempo_ms` [oráculo]. (T-F5-04; REQ-F5-08; RF10) (AC 382)
Proof: run suite | test_c382 (tests.test_resolver_s3.TestResolverS3.test_c382) ... ok

**C383** - WHERE a política é dominância, WHEN S3 é resolvido THEN a BFS SHALL devolver A-C-E-C-J-I-J-K-L-G-D-F com 271/242/241/463 e max_fronteira 47, e a DFS SHALL devolver A-B-I-J-C-A-I-A-C-E-K-L-G-D-F com 331/331/330/351 [oráculo]. (T-F5-15; REQ-F5-06) (AC 383)
Proof: run suite | test_c383 (tests.test_resolver_s3.TestResolverS3.test_c383) ... ok

**C384** - WHEN os estados alcançáveis de S3 com E0 = 14 são enumerados THEN SHALL haver 2 074 chaves e 304 configurações [oráculo]. (T-F5-15; REQ-F5-06) (AC 384)
Proof: run suite | test_c384 (tests.test_resolver_s3.TestResolverS3.test_c384) ... ok

**C385** - WHEN as quatro rotas que o solver devolve em S3 (BFS e DFS, exata e dominância) passam por `validar_rota` THEN as quatro SHALL ser aceitas, com 11, 14, 11 e 14 movimentos. (REQ-F5-03; REQ-TST-10; design §10.4) · pega o solver que acha "uma rota" sem respeitar a cadeia (tasks §5, "verificar só 'achou uma rota'"). (AC 385)
Proof: run suite | test_c385 (tests.test_resolver_s3.TestResolverS3.test_c385) ... ok

**C386** - WHEN `validar_rota` roda em S3 com A-I-J-I-J-K-L-H-A-B-D-F THEN SHALL aceitar a rota, com 11 movimentos. (T-F5-05) (AC 386)
Proof: run suite | test_c386 (tests.test_resolver_s3.TestResolverS3.test_c386) ... ok

**C387** - IF `validar_rota` roda em S3 com A-I-J-K-L THEN SHALL recusar com "rota termina fora do objetivo"; com A-I-J-I-J-K-L-H-F, SHALL recusar no movimento 8 com "porta AUT@FH fechada (requer AUT)". (T-F5-06; AD-008) (AC 387)
Proof: run suite | test_c387 (tests.test_resolver_s3.TestResolverS3.test_c387) ... ok

**C388** - WHEN, numa `SessaoManual` sobre S3, a ficha entra em F com AUT e k < 4 THEN o movimento SHALL ser ACEITO, a fase SHALL continuar e o `aviso` SHALL ser "cadeia incompleta: faltam " seguido de `cadeia[k:]`, separada por ", ". (T-F5-07; design §10.4) · A-H-A-B-D-F (k = 0) → "cadeia incompleta: faltam E2, E4, E1, E6"; A-C-J-I-A-H-A-B-D-F (k = 2) → "cadeia incompleta: faltam E1, E6" [derivado]; caso forte, A-H-A-B-D-F-D-F → o último movimento sai ACEITO com "JÁ EXPLORADO; cadeia incompleta: faltam E2, E4, E1, E6" [derivado]. (AC 388)
Proof: run suite | test_c388 (tests.test_resolver_s3.TestResolverS3.test_c388) ... ok

**C389** - WHERE a sessão tem observador, WHEN a ficha chega ao local de `cadeia[k]` THEN o mapa SHALL emitir `{"t": "cadeia", "evidencia": <rótulo>, "k": <k novo>}` depois de `andar` e de `pista`, `mecanismo` e `porta`, se houver, e um local visitado fora da vez SHALL NOT emitir `cadeia`. (AD-005; design §10.4; design §11.5) · A-C-J → em J, `{"t": "cadeia", "evidencia": "E2", "k": 1}`; A-I → nenhum `cadeia`, porque a vez é de E2. (AC 389)
Proof: run suite | test_c389 (tests.test_resolver_s3.TestResolverS3.test_c389) ... ok

**C390** - WHEN a árvore de S3 sem controle de visitados é gerada até a profundidade 9 THEN os níveis 0…9 SHALL ter 1, 4, 10, 32, 91, 279, 828, 2 537, 7 691 e 23 740 nós [oráculo]. (T-F4-07; REQ-F5-10; design §7.7; AD-009) (AC 390)
Proof: run suite | test_c390 (tests.test_resolver_s3.TestResolverS3.test_c390) ... ok

**C391** - WHEN `python3 -m urna_logica resolver s3 bfs --arvore` roda THEN o sistema SHALL imprimir a contagem de nós por profundidade, no lugar do texto indentado: 1, 4, 7, 16, 29, 53, 81, 117, 158, 203, 238, 269 e 268 nas profundidades 0…12, soma 1 444 [derivado; a soma é do oráculo]. (REQ-F5-09; design §7.7 (b)) · com `dfs`: 1, 1, 1, 1, 2, 6, 11, 22, 38, 60, 90, 128, 169, 213 e 242 nas profundidades 0…14, soma 985 [derivado]. (AC 391)
Proof: run suite | test_c391 (tests.test_resolver_s3.TestResolverS3.test_c391) ... ok

**C392** - WHEN a BFS exata resolve S3 THEN a impressão SHALL mostrar a contagem de visitados (1 146) e os 20 primeiros estados da ordem de visita, cujas posições começam por A, B, C, H e I, e o resultado SHALL guardar a ordem completa [derivado: as 5 primeiras posições]. (RF07; RF10; design §7.5) (AC 392)
Proof: run suite | test_c392 (tests.test_resolver_s3.TestResolverS3.test_c392) ... ok

**C393** - IF S3 começa com E0 = 10 THEN BFS e DFS SHALL devolver SEM_SOLUCAO (`sucesso` falso); com E0 = 11, BFS e DFS SHALL devolver A-C-E-C-J-I-J-K-L-G-D-F [derivado]. (REQ-F5-04; REQ-GER-07; design §10.4) · a rota mínima tem 11 movimentos: com 10 falta energia para ela; um solver que ignore a energia acharia rota com E0 = 10. (AC 393)
Proof: run suite | test_c393 (tests.test_resolver_s3.TestResolverS3.test_c393) ... ok

**C394** - WHEN cada um dos 2 074 estados do fecho jogável de S3 (a partir de A, com E0 = 14) é reproduzido na `SessaoManual` THEN as ações aceitas, testando `MOVER(v)` para os 12 vértices, SHALL ser as mesmas de `sucessores` [derivado: 2 074]. (T-INT-01 estendido a S3; REQ-TST-10; REQ-F5-03) (AC 394)
Proof: run suite | test_c394 (tests.test_resolver_s3.TestResolverS3.test_c394) ... ok

**C395** - WHEN S3 é montado com o lote de horários de VR-0107 e VR-0112 trocados THEN a BFS SHALL devolver A-C-E-K-J-I-J-K-L-G-D-F (11 movimentos) e `validar_rota` SHALL recusar A-C-E-C-J-I-J-K-L-G-D-F com "rota termina fora do objetivo" (k = 1); com o lote de VR-0110 às 17:05:00, a BFS SHALL devolver A-I-J-C-E-K-L-G-D-F (9 movimentos) [derivado]. (REQ-F5-03; design §10.3) (AC 395)
Proof: run suite | test_c395 (tests.test_resolver_s3.TestResolverS3.test_c395) ... ok

**C396** - WHEN `python3 -m urna_logica resolver s3 bfs` e `python3 -m urna_logica resolver s3 dfs` rodam, cada um num processo novo, THEN cada processo SHALL sair com código 0 em menos de 5 s de relógio, medidos pelo teste com `time.perf_counter` em volta do subprocesso, e o `tempo_ms` impresso SHALL ficar abaixo de 1 000. (RNF-05; T-F5-04; REQ-MET-01; design §10.4) · o design §10.4 dá menos de 0,1 s por busca no oráculo; os 5 s cobrem a partida do interpretador, as três execuções da mediana (porta P19) e uma máquina mais lenta, e os tempos medidos vão para as limitações do relatório técnico (T14). (AC 396)
Proof: run suite | test_c396 (tests.test_resolver_s3.TestResolverS3.test_c396) ... ok

### S27 - T10 - a Fase 5 jogada no domínio dá "consistente", o selo 5 e o Cofre aberto (P1)

**C397** - WHEN a sessão da Fase 5 começa THEN o `estado` SHALL ter `etapa` "LOTE", `lotes` ["Verídia-Centro", "Verídia-Norte"], `lote`, `ordenacao`, `evidencias`, `cadeia`, `locais`, `custodia`, `rota` e `relatorio` nulos, `historico` vazio e `concluida` falso. (REQ-F5-01; RF02; design §10.1) (AC 397)
Proof: run suite | test_c397 (tests.test_fase5.TestFase5.test_c397) ... ok

**C398** - IF a sessão recebe uma ação que não é da etapa atual THEN SHALL responder BLOQUEADO com "ação fora da etapa: <tipo> (etapa atual: <etapa>)" e não mudar o estado. (RNF-03; REQ-GER-04; design §10.1) · `MOVER` C na etapa de lote → "ação fora da etapa: MOVER (etapa atual: lote)"; `ORDENAR` na custódia → "ação fora da etapa: ORDENAR (etapa atual: custódia)". (AC 398)
Proof: run suite | test_c398 (tests.test_fase5.TestFase5.test_c398) ... ok

**C399** - WHEN a etapa de custódia começa THEN a fila SHALL ter E1…E6 na ordem de auditoria, o alvo SHALL ser [E2, E4, E1, E6], a pilha SHALL ter capacidade 3 e um `ACEITAR` logo de início SHALL ser recusado com "E1 não é a próxima da cadeia (esperada: E2)". (REQ-F5-01; T-F2-01; T-F2-09; design §10.1) (AC 399)
Proof: run suite | test_c399 (tests.test_fase5.TestFase5.test_c399) ... ok

**C400** - WHEN a custódia termina com a lista igual ao alvo e a fila e a pilha vazias THEN a própria sessão da Fase 5 SHALL emitir a confirmação ("Verídia-Centro", ("E1", "E2", "E3", "E4", "E5", "E6"), ("E2", "E4", "E1", "E6"), ("E2", "E4", "E1", "E6")) e passar à etapa de rota em S3, com a ficha em A e energia 14. (REQ-F5-01; design §10.5; tasks §3 Custódia) (AC 400)
Proof: run suite | test_c400 (tests.test_fase5.TestFase5.test_c400) ... ok

**C401** - WHEN, a partir de `selos` [1, 2, 3, 4], a sessão recebe `SELECIONAR` "Verídia-Centro"; `ORDENAR` merge com `zona, secao, timestamp`; `GUARDAR`, `ACEITAR`, `ARQUIVAR`, `ACEITAR`, `ARQUIVAR`, `RETIRAR`, `ACEITAR`; e `MOVER` C, E, C, J, I, J, K, L, G, D, F THEN o último movimento SHALL dar OBJETIVO, o relatório SHALL ser "consistente" com os 7 itens ✓ e `selos` SHALL ficar [1, 2, 3, 4, 5]. (T-INT-03; T-F5-08; REQ-F5-01; REQ-F5-02; REQ-F5-07; REQ-GER-12) (AC 401)
Proof: run suite | test_c401 (tests.test_fase5.TestFase5.test_c401) ... ok

**C402** - WHEN o relatório de encerramento é emitido THEN `conferir` SHALL devolver 7 itens, nesta ordem, cada um com ✓ ou ✗ e motivo: "lote aceito", "lote na ordem de auditoria e conservado", "evidências derivadas = 6", "cadeia derivada pela regra", "confirmação de custódia", "lista de custódia = cadeia" e "rota"; o veredito SHALL ser "consistente" se e somente se os 7 são ✓, e "inconsistente" nos demais casos. (REQ-F5-02; design §10.5) · item ✓ tem motivo vazio; o item "rota" refaz a rota com `validar_rota` e a cadeia derivada (D antes de F, G só com SEQ, locais na ordem, energia ≥ 0). (AC 402)
Proof: run suite | test_c402 (tests.test_fase5.TestFase5.test_c402) ... ok

**C403** - IF a confirmação traz o id "Verídia-Norte" THEN o item "confirmação de custódia" SHALL ser ✗ com "confirmação de outro lote: Verídia-Norte (esperado: Verídia-Centro)", o relatório SHALL ser "inconsistente" e o selo 5 SHALL ficar pendente, mesmo com a rota A-C-E-C-J-I-J-K-L-G-D-F. (T-F5-11; REQ-F5-02) (AC 403)
Proof: run suite | test_c403 (tests.test_fase5.TestFase5.test_c403) ... ok

**C404** - IF a lista de custódia da confirmação é [E2, E4, E1] THEN o item "lista de custódia = cadeia" SHALL ser ✗ com "lista de custódia ≠ cadeia: falta E6" e o selo 5 SHALL ficar pendente. (T-F5-12; REQ-F5-02) (AC 404)
Proof: run suite | test_c404 (tests.test_fase5.TestFase5.test_c404) ... ok

**C405** - IF a rota conferida é A-C-E-C-J-I-J-K-L-H-F THEN o replay SHALL recusar no movimento 10 com "porta AUT@FH fechada (requer AUT)", o item "rota" SHALL ser ✗ com "movimento 10: porta AUT@FH fechada (requer AUT)" e o selo 5 SHALL ficar pendente. (T-F5-13; REQ-F5-02; AD-008) (AC 405)
Proof: run suite | test_c405 (tests.test_fase5.TestFase5.test_c405) ... ok

**C406** - IF o lote, o vetor, as evidências ou a cadeia entregues a `conferir` não batem com a derivação THEN o item correspondente SHALL ser ✗ com o motivo e o relatório SHALL ser "inconsistente". (REQ-F5-02; design §10.5) · lote "Verídia-Norte" → "lote aceito" ✗ com "id VR-0107 repetido"; vetor ordenado só por `zona` (Merge) → "lote na ordem de auditoria e conservado" ✗ com "VR-0103 (01/013) antes de VR-0109 (01/011): seção"; vetor sem VR-0108 → o mesmo item ✗ com "vetor não conserva o lote"; lote com VR-0105 CONFERIDO → "evidências derivadas = 6" ✗ com "evidências derivadas: 5 (esperado: 6)"; cadeia [E2, E4, E6, E1] → "cadeia derivada pela regra" ✗ com "cadeia E2, E4, E6, E1 ≠ derivada E2, E4, E1, E6". (AC 406)
Proof: run suite | test_c406 (tests.test_fase5.TestFase5.test_c406) ... ok

**C407** - WHEN o relatório é emitido depois da rota A-C-E-C-J-I-J-K-L-G-D-F THEN `relatorios/relatorio_final.py` SHALL mostrar a rota do jogador com 11 movimentos e energia gasta 11; a BFS exata em S3 com 11 movimentos, 1 444/1 146/1 145, `tempo_ms` (mediana de r = 3), altura da AVL 13 (26 sem balanceamento, pela `ArvoreBusca` de T05, design §4.4) e rotações LL 474, RR 66, LR 161 e RL 104 (1 070 primitivas); e a DFS exata com 14 movimentos, 985/985/984, `tempo_ms`, altura 12 e LL 49, RR 247, LR 104 e RL 119 (742 primitivas) [oráculo]. (REQ-F5-04; RF10; REQ-MET-01; design §10.5 e §8.4) (AC 407)
Proof: run suite | test_c407 (tests.test_fase5.TestFase5.test_c407) ... ok

**C408** - WHEN o relatório é emitido THEN a tabela BFS × DFS SHALL ter 8 linhas, que entram na ordem (S2, S3) × (BFS, DFS) × (exata, dominância) e saem ordenadas pelo `merge_sort` do projeto por `expandidos` crescente: S2 BFS dominância 16, S2 DFS dominância 16, S2 BFS exata 35, S2 DFS exata 36, S3 BFS dominância 241, S3 DFS dominância 330, S3 DFS exata 984 e S3 BFS exata 1 145 [oráculo nos números]. (T-F5-10; REQ-F5-05; REQ-F5-11) · caso forte: o empate 16/16 fica na ordem de entrada, BFS antes de DFS; uma ordenação instável ou por nome pode trocar as duas linhas. (AC 408)
Proof: run suite | test_c408 (tests.test_fase5.TestFase5.test_c408) ... ok

**C409** - WHEN o relatório é "consistente" THEN a sessão SHALL conceder o selo 5 uma única vez e, com observador, emitir `{"t": "selo", "i": 5}` depois dos eventos do último movimento e `{"t": "cofre", "aberto": true}` logo em seguida. (T-F5-08; DEC-02; REQ-GER-12; AD-005) (AC 409)
Proof: run suite | test_c409 (tests.test_fase5.TestFase5.test_c409) ... ok

**C410** - IF o relatório é "inconsistente" THEN `selos` SHALL continuar [1, 2, 3, 4] e nem `selo` nem `cofre` SHALL ser emitido. (T-F5-11; T-F5-12; T-F5-13; DEC-02) (AC 410)
Proof: run suite | test_c410 (tests.test_fase5.TestFase5.test_c410) ... ok

**C411** - WHILE a Fase 5 está encerrada, WHEN o jogador tenta qualquer ação ou `desfazer` THEN a sessão SHALL recusar com "fase concluída", e o estado, o relatório e o selo 5 SHALL continuar iguais. (AD-014; T-SES-05) (AC 411)
Proof: run suite | test_c411 (tests.test_fase5.TestFase5.test_c411) ... ok

**C412** - WHEN o jogador usa `reiniciar` na Fase 5 THEN a sessão SHALL voltar à etapa de lote, sem lote escolhido e com histórico vazio, e `selos` SHALL continuar igual, inclusive o 5, se já ganho. (REQ-GER-05; RF02; AD-014; design §9) (AC 412)
Proof: run suite | test_c412 (tests.test_fase5.TestFase5.test_c412) ... ok

**C413** - WHEN o jogador usa `desfazer` na custódia ou na rota THEN a sessão SHALL desfazer só a última ação da etapa atual (operação inversa na custódia, estado anterior na rota) e, sem ação na etapa, SHALL responder "nada a desfazer", sem voltar à etapa anterior. (REQ-GER-06; DEC-05; T-SES-03) · logo depois do `ACEITAR` que vence a custódia, a etapa já é a rota: `desfazer` → "nada a desfazer"; na rota, C, E e `desfazer` → ficha em C, energia 13. (AC 413)
Proof: run suite | test_c413 (tests.test_fase5.TestFase5.test_c413) ... ok

**C414** - WHEN o jogador usa `estado` na Fase 5 THEN a sessão SHALL mostrar a etapa atual e, na rota, também posição, pistas, portas liberadas, energia e as evidências da cadeia já alcançadas e as que faltam. (RF02; design §11.2) · na rota, depois de C e J: posição J, energia 12, alcançada E2, faltam E4, E1, E6. (AC 414)
Proof: run suite | test_c414 (tests.test_fase5.TestFase5.test_c414) ... ok

**C415** - WHEN o Cofre de Verificação é consultado THEN `cofre_aberto()` SHALL ser verdadeiro só com `selos` [1, 2, 3, 4, 5], com o texto "Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente.", e fechado o texto SHALL listar os selos que faltam. (T-F5-09; REQ-GER-11; DEC-15; ep §2.2) · [1, 2, 3, 4] → "falta: selo 5"; [] → "faltam: selos 1, 2, 3, 4, 5". (AC 415)
Proof: run suite | test_c415 (tests.test_fase5.TestFase5.test_c415) ... ok

**C416** - WHEN os selos que faltam são escritos THEN o texto SHALL ser "falta: selo <n>" com um só e "faltam: selos " seguido dos números em ordem crescente, separados por ", ", com dois ou mais. (T-F5-09; T-F5-14; design §9) · Cofre com [2, 4] → "faltam: selos 1, 3, 5"; Fase 5 com [1, 2] → "faltam: selos 3, 4". (AC 416)
Proof: run suite | test_c416 (tests.test_fase5.TestFase5.test_c416) ... ok

**C417** - WHEN T10 termina THEN `docs/notas/T10.md` SHALL explicar, em "Para explicar na apresentação": a cadeia vem dos dados (filtro DIVERGENTE e Merge Sort por `(timestamp, id_registro)`), entra no estado como k e multiplica o espaço por até o tamanho da cadeia + 1 = 5; o relatório pega lote, custódia e rota adulterados; e por que o solver para na primeira solução (a BFS testa o objetivo ao desenfileirar, DEC-18). (REQ-F5-06; REQ-F5-10; REQ-IAG-02) (AC 417)
Proof: run suite | test_c417 (tests.test_fase5.TestFase5.test_c417) ... ok

### S28 - T11 - selos [1, 2, 3, 4] salvos em `demo` liberam a Fase 5 em outro processo (P1)

**C418** - WHEN um `Progresso` novo é criado THEN `selos` SHALL ser [], `fase5_liberada()` e `cofre_aberto()` SHALL ser falsos e o log SHALL ser uma `ListaDupla` vazia. (DEC-15; AD-006; tasks §3 Progresso; design §4.3) (AC 418)
Proof: run suite | test_c418 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c418) ... ok

**C419** - WHEN `fase5_liberada()` é consultado THEN SHALL ser verdadeiro com os selos 1 a 4 e, sem eles, falso, com o motivo dos faltantes. (T-F5-14; DEC-02; DEC-15) · [1, 2, 3] → "falta: selo 4"; [1, 2] → "faltam: selos 3, 4"; [] → "faltam: selos 1, 2, 3, 4"; [1, 2, 3, 4] → liberada. (AC 419)
Proof: run suite | test_c419 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c419) ... ok

**C420** - IF `conceder(5)` é chamado sem os selos 1 a 4 THEN o `Progresso` SHALL recusar e manter `selos`. (DEC-02) · [1, 2, 3] → continua [1, 2, 3]; [1, 2, 3, 4] → [1, 2, 3, 4, 5]. (AC 420)
Proof: run suite | test_c420 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c420) ... ok

**C421** - WHEN `NOMES_SELOS` de `dominio/progresso.py` é lido THEN SHALL ser "Arquivo", "Custódia", "Rota", "Estados" e "Auditoria", na ordem dos selos 1 a 5. (REQ-GER-11; design §9) (AC 421)
Proof: run suite | test_c421 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c421) ... ok

**C422** - WHEN uma ação é jogada em qualquer fase, aceita ou recusada, ou `desfazer` ou `reiniciar` é usado THEN o log SHALL ganhar no fim a entrada `(fase, acao, resultado, instante)`, com `resultado` ACEITO, BLOQUEADO ou OBJETIVO, `acao` em texto (o tipo seguido dos parâmetros) e `instante` em ISO 8601 local com segundos. (REQ-GER-06; design §9; ep §3) · depois do `ACEITAR` recusado de T-F2-01, a última entrada é (2, "ACEITAR", "BLOQUEADO", …); `MOVER` C na Fase 5 → (5, "MOVER C", "ACEITO", …); `REEMBARALHAR` com semente 2027 na Fase 1 → (1, "REEMBARALHAR 2027", "ACEITO", …), o que guarda a semente (design §5.2); `desfazer` entra como "DESFAZER". (AC 422)
Proof: run suite | test_c422 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c422) ... ok

**C423** - WHERE a `SessaoFase5` recebe `ao_registrar`, WHEN `jogar`, `desfazer` ou `reiniciar` termina THEN ela SHALL chamar `ao_registrar(acao, resultado)` uma vez, como a `SessaoManual` faz desde T04 (critério 114), e a interface SHALL ligar o gancho das duas sessões a `progresso.registrar`; sem o parâmetro, a `SessaoFase5` SHALL se comportar como antes, com os critérios de S27 verdes. (REQ-GER-06; AD-006; design §9) (AC 423)
Proof: run suite | test_c423 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c423) ... ok

**C424** - WHEN o progresso com `selos` [1, 2, 3, 4] é salvo com o nome `demo` e carregado num processo novo THEN `selos` SHALL ser [1, 2, 3, 4], o log SHALL ter as mesmas entradas e `fase5_liberada()` SHALL ser verdadeiro. (T-MEN-02; DEC-15; design §14 item 6) · arquivo `progresso/demo.json`, UTF-8, indentação 2: `{"versao": 1, "selos": [1, 2, 3, 4], "log": […]}`; a pasta `progresso/` é criada se não existe; salvar de novo sobrescreve. (AC 424)
Proof: run suite | test_c424 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c424) ... ok

**C425** - IF `progresso/demo.json` está corrompido THEN `carregar` SHALL recusar com "progresso não carregado: progresso/demo.json está corrompido (<motivo>)" e deixar `selos` e o log atuais idênticos. (T-MEN-02; RNF-03; design §1 P2) · `{` → motivo "JSON inválido"; também corrompidos: chave a mais ou a menos, `versao` 2, `selos` [1, 6], [2, 1], [3, 3] ou [5], entrada de log sem uma das 4 chaves; arquivo inexistente → "progresso não carregado: progresso/demo.json não existe". (AC 425)
Proof: run suite | test_c425 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c425) ... ok

**C426** - IF o nome do progresso não casa com `^[a-z0-9-]{1,32}$` THEN `salvar` e `carregar` SHALL recusar com "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen", sem abrir nem criar arquivo. (RNF-03; design §11.4) · recusados: `../x`, `a/b`, `Demo`, `..`, nome vazio, 33 caracteres, `ação` e `demo.json`; aceitos: `demo`, `partida-1`, `a` e 32 caracteres. (AC 426)
Proof: run suite | test_c426 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c426) ... ok

**C427** - WHEN o progresso é salvo ou carregado sem erro THEN a mensagem SHALL ser "progresso salvo em progresso/demo.json" ou "progresso carregado de progresso/demo.json: selos 1, 2, 3, 4". (T-MEN-02; design §14 item 6) · carregar um arquivo com `selos` [] → "progresso carregado de progresso/x.json: nenhum selo". (AC 427)
Proof: run suite | test_c427 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c427) ... ok

**C428** - WHEN qualquer fase é reiniciada THEN os selos de todas as fases SHALL continuar iguais, inclusive o da própria fase, e só carregar outro arquivo SHALL trocar o conjunto. (REQ-GER-05; T-SES-04; T-F2-07; design §9) · selo 3 ganho em S2 e `reiniciar` na Fase 3 → `selos` continua com o 3. (AC 428)
Proof: run suite | test_c428 (tests.test_progresso_arquivo.TestProgressoArquivo.test_c428) ... ok

### S29 - T11 - `python3 -m urna_logica --texto` abre o menu do RF01 e joga a campanha até o Cofre (P1)

**C429** - WHEN `python3 -m urna_logica --texto` inicia THEN o sistema SHALL mostrar o menu com as linhas `1 Jogar`, `2 Resolver`, `3 Instruções`, `4 Resultados` e `0 Sair`, nessa ordem. (RF01; T-MEN-01; design §11.1) (AC 429)
Proof: run suite | test_c429 (tests.test_menu_texto.TestMenuTexto.test_c429) ... ok

**C430** - IF a opção digitada no menu inicial não é 1, 2, 3, 4 nem 0 THEN o sistema SHALL mostrar "opção inválida: escolha 1, 2, 3, 4 ou 0" e o menu de novo, sem sair. (T-MEN-01; RNF-03) · `9`, `x` e linha vazia → a mensagem e o menu; nos submenus, a mensagem lista as opções do próprio submenu. (AC 430)
Proof: run suite | test_c430 (tests.test_menu_texto.TestMenuTexto.test_c430) ... ok

**C431** - IF a entrada padrão termina (EOF) em qualquer menu ou fase THEN o sistema SHALL encerrar sem traceback e com código de saída 0. (RNF-03; T-INT-03) (AC 431)
Proof: run suite | test_c431 (tests.test_menu_texto.TestMenuTexto.test_c431) ... ok

**C432** - WHEN o jogador escolhe `0` no menu inicial THEN o sistema SHALL encerrar com código 0. (RF01) (AC 432)
Proof: run suite | test_c432 (tests.test_menu_texto.TestMenuTexto.test_c432) ... ok

**C433** - WHEN o jogador escolhe `1 Jogar` THEN o sistema SHALL mostrar o cabeçalho de selos no formato `[1✓][2 ][3 ][4 ][5 ]`, as fases `1` "O Arquivo Embaralhado", `2` "A Central de Triagem", `3` "O Mapa das Seções", `4` "O Cofre dos Estados" e `5` "A Auditoria Final", e `6 Cofre de Verificação`, `s salvar progresso`, `c carregar progresso` e `0 voltar`. (REQ-GER-02; REQ-GER-03; REQ-GER-11; RF01; design §11.1 e §11.2) · com [1, 2, 3] → `[1✓][2✓][3✓][4 ][5 ]`. (AC 433)
Proof: run suite | test_c433 (tests.test_menu_texto.TestMenuTexto.test_c433) ... ok

**C434** - WHILE `selos` é [], WHEN o jogador escolhe `4` no menu Jogar THEN a Fase 4 SHALL abrir, e o mesmo SHALL valer para 1, 2 e 3, em qualquer ordem. (DEC-15; AMB-15; REQ-ENT-01) (AC 434)
Proof: run suite | test_c434 (tests.test_menu_texto.TestMenuTexto.test_c434) ... ok

**C435** - WHILE `selos` é [1, 2, 3], WHEN o jogador abre o menu Jogar THEN a linha da Fase 5 SHALL mostrar a fase travada com "falta: selo 4", e escolher `5` SHALL recusar com "falta: selo 4" sem abrir a fase. (T-F5-14; DEC-02; DEC-15) (AC 435)
Proof: run suite | test_c435 (tests.test_menu_texto.TestMenuTexto.test_c435) ... ok

**C436** - WHEN `selos` é [1, 2, 3, 4] e o jogador escolhe `5` THEN a Fase 5 SHALL abrir com "Os quatro selos das fases anteriores foram recuperados." seguida da segunda frase da mensagem de abertura do §9 do EP (`outputs/oraculo/ep.txt`, linhas 507–508), sem mudança. (T-F5-14; DEC-02; AMB-02) (AC 436)
Proof: run suite | test_c436 (tests.test_menu_texto.TestMenuTexto.test_c436) ... ok

**C437** - WHILE a Fase 5 está aberta na interface textual, a tela SHALL mostrar o cabeçalho de selos, as etapas `lote → ordenação → custódia → rota → relatório` com a atual marcada e, conforme a etapa, os lotes, o vetor, as evidências com a cadeia e os locais, as quatro estruturas da custódia, a posição, energia, trilha e saídas em S3, ou os 7 itens com o veredito, as métricas e a tabela BFS × DFS. (REQ-GER-02; REQ-F5-02; REQ-F5-04; design §11.2) (AC 437)
Proof: run suite | test_c437 (tests.test_menu_texto.TestMenuTexto.test_c437) ... ok

**C438** - WHILE a Fase 5 está aberta na interface textual, ela SHALL aceitar, sem diferenciar maiúsculas, `lote <número ou nome>`, `ordenar <algoritmo> <campos separados por vírgula>`, `aceitar`, `guardar`, `retirar`, `arquivar`, `<vértice>` ou `mover <vértice>`, `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`, e levar cada um à ação de mesmo nome da sessão. (REQ-F5-01; RF11; design §11.2) · `lote 2` → "id VR-0107 repetido"; `ordenar merge zona` → "VR-0103 (01/013) antes de VR-0109 (01/011): seção"; `pular` → "comando desconhecido: pular (use ajuda)". (AC 438)
Proof: run suite | test_c438 (tests.test_menu_texto.TestMenuTexto.test_c438) ... ok

**C439** - WHEN o script de T-INT-03 é lido da entrada padrão (`1`, `c`, `demo`, `5`, `lote 1`, `ordenar merge zona,secao,timestamp`, `guardar`, `aceitar`, `arquivar`, `aceitar`, `arquivar`, `retirar`, `aceitar`, `C`, `E`, `C`, `J`, `I`, `J`, `K`, `L`, `G`, `D`, `F`), com `progresso/demo.json` em [1, 2, 3, 4] THEN a saída SHALL conter "consistente", os 7 itens com ✓ e o cabeçalho `[1✓][2✓][3✓][4✓][5✓]`, e o processo SHALL sair com código 0 no fim da entrada. (T-INT-03; REQ-F5-07; T-MEN-02) (AC 439)
Proof: run suite | test_c439 (tests.test_menu_texto.TestMenuTexto.test_c439) ... ok

**C440** - WHEN o jogador escolhe `6 Cofre de Verificação` THEN o sistema SHALL mostrar, com `selos` [1, 2, 3, 4, 5], "Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente."; com [1, 2, 3, 4], o Cofre fechado e "falta: selo 5". (T-F5-09; REQ-GER-11; DEC-15) (AC 440)
Proof: run suite | test_c440 (tests.test_menu_texto.TestMenuTexto.test_c440) ... ok

**C441** - WHEN o jogador salva com `s` e o nome `demo`, com `selos` [1, 2, 3, 4], e num processo novo carrega com `c` e `demo` THEN o menu Jogar SHALL mostrar `[1✓][2✓][3✓][4✓][5 ]` e a Fase 5 aberta. (T-MEN-02; DEC-15; design §14 item 6) · carregar `quebrado` com o conteúdo `{` → "progresso não carregado: progresso/quebrado.json está corrompido (JSON inválido)" e o cabeçalho continua igual. (AC 441)
Proof: run suite | test_c441 (tests.test_menu_texto.TestMenuTexto.test_c441) ... ok

**C442** - WHEN um progresso é carregado pelo menu Jogar THEN a interface SHALL manter as sessões em andamento das fases 1 a 4 e descartar a da Fase 5 se `fase5_liberada()` deixar de valer. (DEC-15; design §1 P2) · Fase 5 aberta com [1, 2, 3, 4] e carregar um arquivo com [1, 2] → a linha da Fase 5 mostra "faltam: selos 3, 4". (AC 442)
Proof: run suite | test_c442 (tests.test_menu_texto.TestMenuTexto.test_c442) ... ok

**C443** - WHEN o jogador usa `voltar` numa fase e depois entra nela de novo THEN o estado SHALL ser o mesmo de antes de sair. (RF02; design §11.2) · Fase 2 com `guardar`, `aceitar`, `voltar` e `2` → fila E3, E4, E5, E6, pilha [E1], lista [E2]. (AC 443)
Proof: run suite | test_c443 (tests.test_menu_texto.TestMenuTexto.test_c443) ... ok

**C444** - WHEN o jogador escolhe `2 Resolver` THEN o sistema SHALL oferecer os cenários S0, S1, S2, S3 e custódia, os algoritmos BFS, DFS e DFS iterativa, a política exata ou dominância e "mostrar árvore", e imprimir rota, métricas e `tempo_ms` (mediana de r = 3) da escolha. (RF10; DEC-06; AMB-06; design §11.1) · custódia com BFS → solução mínima de 7 ações e 32 estados alcançáveis (T-F2-08). (AC 444)
Proof: run suite | test_c444 (tests.test_menu_texto.TestMenuTexto.test_c444) ... ok

**C445** - WHILE `selos` é [], WHEN o jogador usa `2 Resolver` com S3 e BFS exata THEN o sistema SHALL imprimir a rota A-C-E-C-J-I-J-K-L-G-D-F com 1 444/1 146/1 145/2 020, e `selos` SHALL continuar []. (T-F5-14; T-F5-04; DEC-15; REQ-GER-12) (AC 445)
Proof: run suite | test_c445 (tests.test_menu_texto.TestMenuTexto.test_c445) ... ok

**C446** - WHEN `README.md` é lido THEN SHALL trazer os comandos `python3 -m urna_logica`, `python3 -m urna_logica --texto`, `python3 -m urna_logica resolver s1 bfs`, `python3 -m urna_logica benchmark` e `python3 -m unittest`, cada um com uma linha do que faz. (REQ-ENT-01; ep §16) (AC 446)
Proof: run suite | test_c446 (tests.test_menu_texto.TestMenuTexto.test_c446) ... ok

**C447** - WHEN o jogador abre `1 Jogar` em `python3 -m urna_logica --texto` THEN o menu SHALL listar as fases na ordem da narrativa, de 1 a 5, com os títulos "O Arquivo Embaralhado", "A Central de Triagem", "O Mapa das Seções", "O Cofre dos Estados" e "A Auditoria Final", e essa ordem SHALL NOT ser imposta: as Fases 1 a 4 abrem em qualquer ordem, e a 5, só com os selos 1 a 4. (RF01; SUG-01; DEC-15; AMB-15; design §11.1) · com `selos` [], o roteiro `1`, `4`, `voltar`, `2`, `voltar`, `1`, `voltar`, `5` abre as Fases 4, 2 e 1, nessa ordem, sem recusa, e o `5` mostra "faltam: selos 1, 2, 3, 4" sem abrir a Fase 5; os critérios 433, 434 e 435 conferem o menu e cada fase sozinha. (AC 447)
Proof: run suite | test_c447 (tests.test_menu_texto.TestMenuTexto.test_c447) ... ok

### S30 - T11 - Instruções com os textos de recusa do domínio e Resultados ordenados por Merge Sort (P1)

**C448** - WHEN o jogador escolhe `3 Instruções` e a fase n (1 a 5) THEN o sistema SHALL mostrar o título, o objetivo, os comandos, a condição do selo n (tabela do design §9) e cada regra com o seu texto de recusa, vindos de `instrucoes(n)`, que lê o catálogo `MENSAGENS` da própria fase. (REQ-GER-04; REQ-ENT-01; design §11.1) · Fase 3: "sem conexão", "porta AUT@BF fechada (requer AUT)", "energia insuficiente", "nada a desfazer", "fase concluída" e o aviso "JÁ EXPLORADO"; Fase 2: "E1 não é a próxima da cadeia (esperada: E2)", "pilha temporária cheia (capacidade 3)", "topo E3 não é a esperada (E4)", "pilha vazia" e "nada a desfazer"; Fase 5: "id VR-0107 repetido", "cadeia incompleta: faltam E1, E6" e as etapas lote → ordenação → custódia → rota → relatório. (AC 448)
Proof: run suite | test_c448 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c448) ... ok

**C449** - WHEN se enumeram as recusas de todos os estados alcançáveis da Fase 2 (32, com capacidade 3) e de S0, S1 e S2, testando todas as ações candidatas THEN todo motivo emitido SHALL casar com um modelo das regras de `instrucoes(n)` da fase. (REQ-GER-04; design §11.1) (AC 449)
Proof: run suite | test_c449 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c449) ... ok

**C450** - WHEN o jogador usa `ajuda` na fase n THEN o sistema SHALL mostrar o mesmo texto de `3 Instruções` para a fase n. (REQ-GER-04; design §11.2) (AC 450)
Proof: run suite | test_c450 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c450) ... ok

**C451** - WHEN `instrucoes(n)` é pedido THEN SHALL trazer `exemplo` com `cenario` e `acoes`, com ao menos uma ação recusada cujo texto está nas regras da fase, e a interface SHALL rodar o exemplo numa sessão temporária, deixando a sessão do jogador igual. (REQ-GER-04; REQ-ENT-01; design §11.1) · Fase 3: S0 com B, F, D, B, F → F recusado com "porta AUT@BF fechada (requer AUT)" e, no fim, OBJETIVO; Fase 5: `SELECIONAR` "Verídia-Norte" → "id VR-0107 repetido". (AC 451)
Proof: run suite | test_c451 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c451) ... ok

**C452** - WHEN o jogador escolhe `4 Resultados` THEN o sistema SHALL oferecer Execuções, Benchmarks, Comparação BFS × DFS, Relatório final e Uso de IAG. (RF12; DEC-07; design §11.1) (AC 452)
Proof: run suite | test_c452 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c452) ... ok

**C453** - WHEN, no mesmo processo, o Resolver roda S1 DFS, S1 BFS e S0 BFS (política exata) e o jogador abre Resultados → Execuções THEN a lista SHALL vir ordenada pelo `merge_sort` do projeto por `expandidos` crescente: S0 BFS 9, S1 BFS 10, S1 DFS 15. (REQ-F5-11; tasks §2 T11; T-S0-03; T-S1-09; T-S1-10) · caso forte: S0 BFS rodada duas vezes → as duas linhas de 9 ficam na ordem de execução; sem execução → "nenhuma execução neste processo: use 2 Resolver". (AC 453)
Proof: run suite | test_c453 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c453) ... ok

**C454** - WHEN o jogador abre Resultados → Benchmarks THEN o sistema SHALL mostrar o ambiente e, por linha, algoritmo, n, tipo de entrada, r, mediana do tempo em ms, comparações e movimentações, lidos de `docs/relatorio/benchmark.json` na ordem do arquivo. (REQ-MET-01; T-BEN-01; AD-016) (AC 454)
Proof: run suite | test_c454 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c454) ... ok

**C455** - IF `docs/relatorio/benchmark.json` não existe THEN Resultados → Benchmarks SHALL mostrar "benchmark ainda não rodado: use python3 -m urna_logica benchmark", sem traceback. (RNF-03; AD-016) (AC 455)
Proof: run suite | test_c455 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c455) ... ok

**C456** - WHEN o jogador abre Resultados → Comparação BFS × DFS THEN o sistema SHALL mostrar, calculadas na hora, as 8 linhas da tabela do relatório, na mesma ordem, de S2 BFS dominância 16 a S3 BFS exata 1 145. (T-F5-10; REQ-F5-05; REQ-F5-11; AD-016) (AC 456)
Proof: run suite | test_c456 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c456) ... ok

**C457** - WHEN o jogador abre Resultados → Relatório final antes de encerrar a Fase 5 no processo THEN o sistema SHALL mostrar "relatório de encerramento ainda não emitido: conclua a Fase 5"; depois do encerramento, SHALL mostrar o último relatório emitido, com os 7 itens, as métricas e a tabela BFS × DFS. (REQ-F5-02; design §11.1) (AC 457)
Proof: run suite | test_c457 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c457) ... ok

**C458** - WHEN o jogador abre Resultados → Uso de IAG THEN o sistema SHALL exibir o conteúdo de `docs/uso_iag.md`, com o cabeçalho "Ferramenta e data", "Objetivo do prompt", "Trecho/ideia aproveitada", "Alterações feitas por você" e "Como foi validado". (RF12; DEC-07; AMB-07; design §11.3) (AC 458)
Proof: run suite | test_c458 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c458) ... ok

**C459** - IF `docs/uso_iag.md` não existe THEN Resultados → Uso de IAG SHALL mostrar "docs/uso_iag.md não encontrado", sem traceback. (RNF-03; RF12) (AC 459)
Proof: run suite | test_c459 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c459) ... ok

**C460** - WHEN o teste estático varre `dominio/fase5.py`, `dominio/instrucoes.py` e `relatorios/relatorio_final.py` (`dominio/progresso.py` e `interface/cli.py` já estão no teste do critério 119) THEN SHALL achar zero ocorrências de `sorted(` e `.sort(`, porque toda ordem que o jogo e o relatório mostram vem do `merge_sort` do projeto. (REQ-F5-11; tasks §0 regra 2; CLAUDE.md) (AC 460)
Proof: run suite | test_c460 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c460) ... ok

**C461** - WHEN T11 termina THEN `docs/notas/T11.md` SHALL explicar, em "Para explicar na apresentação": a trava da Fase 5 decidida no domínio; o progresso salvo em JSON e validado inteiro antes de trocar o estado, sem assinatura contra edição manual; e os Resultados ordenados com Merge Sort, estável e O(n log n). (REQ-IAG-02; DEC-15) (AC 461)
Proof: run suite | test_c461 (tests.test_instrucoes_resultados.TestInstrucoesResultados.test_c461) ... ok

## Coverage

| Set (size) | Member -> proof | Unproven |
| --- | --- | --- |
| estruturas próprias (4) | `Fila` C8 · `Pilha` C18 · `ListaDupla` C23 · `AVL` C121 | - |
| ordenações (3) | Bubble C175 · Merge C176 · Quick C177 | - |
| rotações da AVL (4) | LL C122 · RR C123 · LR C124 · RL C125 | - |
| cenários do mapa (4) | S0 C39 · S1 C40 · S2 C321 · S3 C381 | - |
| selos (5) | Fase 1 C226 · Fase 2 C295 · Fase 3 C335 · Fase 4 C365 · Fase 5 C401 | - |

## Swept

- validation: C51
- failure modes: C9
- idempotency: C58
- authorization: n/a - jogo local de um jogador, sem contas nem rede
- concurrency: n/a - processo único, sem threads nem escrita concorrente
- data lifecycle: C119
- dependency failure: n/a - só biblioteca padrão, sem chamada externa
- state transitions: C62
- observability: C64

## Handoff

**Settled mid-build:** C293 nos 2 pares vencedores confere a recusa (AD-025); menu do RF01 no lugar do mínimo em C116, C221, C289, C355 e C368 (AD-028)
**Dispatched:** 07/12 17h55: um agente Sonnet escreve o relatório, o roteiro, o guia e a ficha do T12
**Boundary:** C1-C461 closed at 33c732b
**Abandoned:** none
**Walked:** none
