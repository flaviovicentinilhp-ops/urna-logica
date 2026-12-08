# Núcleo do jogo (T00–T11 e T13)

**Approved**: 2026-12-06 - user: "mensagem omitida na cópia de entrega"

> Construa com a **tlc-implement**. Cada critério vira uma verificação com prova; nada sob as
> perguntas abertas se decide durante a construção.

## Problem

Hoje o repositório só tem documentos: o enunciado em `EP/`, as análises em `outputs/`, os planos em
`.specs/` e `docs/uso_iag.md` com três linhas de dados. Não há jogo, solver nem teste. O EP pede um jogo de
cinco fases, cada uma com um selo, em que o jogador mexe com as estruturas e os algoritmos da
disciplina (vetor de registros, fila, pilha, lista ligada, grafo de estados, AVL, BFS, DFS, Bubble,
Merge e Quick Sort) e um solver resolve os mesmos cenários com as mesmas regras do modo manual
(§1.1; §13, Etapa 11). O projeto se comprometeu a usar só a biblioteca padrão (REQ-GER-10, RNF-06,
DEC-24), e as estruturas exigidas têm de ser próprias: `deque`, `heapq`, `bisect` e `set` como
conjunto de visitados não valem (tasks §0, regra 2).

Quem paga é o aluno. No §17, quatro critérios valem 20 pontos cada um (corretude funcional e
jogabilidade; estruturas de dados; algoritmos; grafo, estados e AVL) e testes e análise técnica valem
15; o mesmo §17 avisa que "uma interface visual sofisticada não compensa algoritmos incorretos", e o
§14 diz que o aluno é "responsável por compreender, integrar, testar e justificar tudo o que
entregar". Sem o núcleo, a professora não tem o que jogar, o relatório técnico (T14) não tem números e
a interface do plano `interface-web` não tem domínio para desenhar. O EP não traz outra evidência além
desses trechos.

Quando isto estiver pronto, `python3 -m unittest` sai com 0; `python3 -m urna_logica --texto` joga as
cinco fases no terminal, do arquivo embaralhado ao Cofre aberto, com feedback, desfazer, reiniciar e
selos salvos e carregados; `python3 -m urna_logica resolver s1 bfs` imprime a rota A-B-D-F com 17
estados descobertos, 11 visitados, 10 expandidos e 7 duplicados e a AVL dos visitados com altura 5;
`python3 -m urna_logica benchmark` grava `docs/relatorio/benchmark.json`; e cada tarefa deixa a nota
"Para explicar na apresentação" e a linha do registro de IAG, para o aluno defender o que entrega
(REQ-IAG-02).

## Shape

Reaproveita um só contrato `Fase` (design §3.2) e um só motor para o jogo manual e para o solver: os
sucessores que a busca expande vêm de `validar` e `aplicar`, as mesmas funções que a `SessaoManual`
chama a cada jogada, e as mesmas `Fila`, `Pilha`, `ListaDupla` e `AVL` servem às fases, à busca, ao
desfazer e ao relatório (design §1 P1; T-INT-01). As regras que mudam um resultado (validar, aplicar,
desfazer, ordenar, buscar, marcar visitados, contar, conceder selo e montar mensagens) rodam em
`urna_logica/dominio/`, `urna_logica/algoritmos/` e `urna_logica/estruturas/`, que
`python3 -m unittest` alcança sem terminal nem servidor; `urna_logica/interface/` só traduz comandos
em ações e desenha telas de texto, e `urna_logica/relatorios/` só mede e exibe.

1. `python3 -m urna_logica` com `--ajuda`, `--texto`, `resolver …` ou `benchmark …` entra em `urna_logica/__main__.py` (new), que passa os argumentos a `urna_logica/interface/cli.py` (door 20); argumento desconhecido sai no stderr com código 2.
2. `urna_logica/interface/cli.py` (door 20) lê o menu e os comandos da entrada padrão e transforma cada comando numa ação (porta P12); `urna_logica/interface/telas.py` (new) desenha as telas de texto a partir de `estado`, saídas e `Resposta`; nenhuma regra mora nos dois.
3. carga, tudo ou nada: `urna_logica/dominio/mapa.py` (door 8) lê `urna_logica/dados/cenario_s0.json`, `cenario_s1.json` e `cenario_s2.json` (door 7) e `urna_logica/dados/cenario_s3.json` (door 48); `urna_logica/dominio/registro.py` (door 28) lê `urna_logica/dados/registros_fase1.csv` (door 26) e `urna_logica/dados/lotes_fase5.csv` (door 47); a Fase 2 lê `urna_logica/dados/custodia_fase2.json` (door 40) e a Fase 4, `urna_logica/dados/fase4_quiz.json` (door 45).
4. `urna_logica/dominio/sessao.py` (door 13): `SessaoManual.jogar` chama `validar` da fase; a recusa volta BLOQUEADO com o texto de `MENSAGENS` (porta P11), e estado, histórico e trilha ficam como estavam.
5. aceita: `aplicar(s, a, ao_evento)` devolve o estado novo e o registro e emite os eventos da porta P14; a sessão empilha o registro não nulo numa `Pilha` de `urna_logica/estruturas/pilha.py` (door 1), guarda a trilha do mapa numa `ListaDupla` de `urna_logica/estruturas/lista_dupla.py` (door 1) e chama `ao_registrar(acao, resultado)` (porta P22).
6. Fase 1: `urna_logica/dominio/fase1.py` (door 33) ordena com `urna_logica/algoritmos/ordenacao.py` (door 30), reembaralha com `urna_logica/algoritmos/embaralhamento.py` (door 29) e explica o primeiro par fora de ordem com `diagnosticar` (porta P34).
7. Fase 2: `urna_logica/dominio/fase2.py` (door 38) move evidências entre a `Fila` de `urna_logica/estruturas/fila.py` (door 1), a `Pilha` e a `ListaDupla`, emite `transferir` (porta P42) e responde a dica com a BFS sobre as mesmas regras (porta P44); o `ErroEstruturaVazia` de `urna_logica/estruturas/erros.py` (door 3) só aparece por defeito.
8. Fase 3: `urna_logica/dominio/mapa.py` (door 8) aplica `MOVER` pelas regras R1–R7 (energia, pistas, portas e mecanismo) sobre o `EstadoMapa` imutável (porta P10); em S3, emite `cadeia` e o aviso de cadeia incompleta (porta P51).
9. Fase 4: `urna_logica/dominio/fase4.py` (door 46) refaz as rotas do quiz com `validar_rota`, pega os movimentos de `sucessores` e insere as chaves numa `AVL` de `urna_logica/estruturas/avl.py` (door 24), que entrega `inserir`, `desbalanceado`, `rotacao`, `arvore` e `repetida` (porta P25).
10. Fase 5: `urna_logica/dominio/fase5.py` (door 49) seleciona o lote, ordena com a ordenação de T06, monta a custódia de T07 com o alvo derivado (porta P41), joga S3 pela sessão de mapa e confere os sete itens com `conferir` (porta P50).
11. OBJETIVO: a sessão pede `fase.selo(sessao)` e chama `conceder(i)` de `urna_logica/dominio/progresso.py` (door 21); selo novo emite `selo {i}`; com os cinco selos, `cofre_aberto()` é verdadeiro e a Fase 5 emite `cofre`.
12. `desfazer` e `reiniciar`: a sessão desempilha o registro e chama `fase.desfazer` (na Fase 2, a operação inversa da porta P37); `reiniciar` volta a `estado_inicial()` com os selos intactos; depois do OBJETIVO, jogadas e `desfazer` voltam "fase concluída" (AD-014).
13. `resolver <cenário> <algoritmo>`: `urna_logica/algoritmos/busca.py` (door 19) roda BFS, DFS ou DFS iterativa sobre `sucessores` (`validar` e `aplicar`), com a `Fila` ou a `Pilha` como fronteira e `urna_logica/algoritmos/visitados.py` (door 18) pela chave da porta P9; a partir de S20 o padrão é a `VisitadosAVL`, sobre a `AVL`; devolve o resultado da porta P17.
14. `urna_logica/estruturas/arvore_busca.py` (new) recebe `ordem_descoberta` e dá a altura sem balanceamento (BFS de S0: 5; BFS de S1: 7; BFS de S3: 26), para comparar com a altura da AVL.
15. `benchmark`: `urna_logica/relatorios/benchmark.py` (new) gera, embaralha e mede Bubble, Merge e Quick e grava `docs/relatorio/benchmark.json` (door 36) só no fim.
16. Resultados e Instruções: `urna_logica/relatorios/relatorio_final.py` (new) roda BFS e DFS em S2 e S3 com `medir` (r = 3) e ordena a tabela com `merge_sort`; `urna_logica/dominio/instrucoes.py` (door 54) monta `instrucoes(n)` com os textos de `MENSAGENS`.
17. salvar e carregar: `urna_logica/dominio/progresso.py` (door 21) grava e lê `progresso/` (door 53), um arquivo `<nome>.json` por nome, com `versao` 1, selos e log; qualquer desvio é "corrompido", e nada muda.
18. out: stdout para telas, `resolver` e relatórios; stderr com código 2 para erro de uso; `progresso/<nome>.json` e `docs/relatorio/benchmark.json` em disco; o domínio inteiro fica pronto para a API do plano `interface-web` (T15), que só o converte em JSON.

```mermaid
flowchart LR
    MAIN["1 · __main__.py · new"]
    CLI["1 e 2 · cli.py · door 20"]
    TELAS["2 · telas.py · new"]
    MAPA["3 e 8 · mapa.py · door 8"]
    CEN["3 · cenario_s0.json, cenario_s1.json e cenario_s2.json · door 7 · cenario_s3.json · door 48"]
    REG["3 · registro.py · door 28"]
    CSV["3 · registros_fase1.csv · door 26 · lotes_fase5.csv · door 47"]
    CUSJ["3 · custodia_fase2.json · door 40"]
    QUIZ["3 · fase4_quiz.json · door 45"]
    SES["4, 5, 11 e 12 · sessao.py · door 13"]
    LIN["5 e 7 · fila.py, pilha.py e lista_dupla.py · door 1"]
    ERR["7 · erros.py · door 3"]
    F1["6 · fase1.py · door 33"]
    ORD["6 · ordenacao.py · door 30"]
    EMB["6 · embaralhamento.py · door 29"]
    F2["7 · fase2.py · door 38"]
    F4["9 · fase4.py · door 46"]
    AVL["9 e 13 · avl.py · door 24"]
    F5["10 · fase5.py · door 49"]
    PRO["11 e 17 · progresso.py · door 21"]
    BUS["13 · busca.py · door 19"]
    VIS["13 · visitados.py · door 18"]
    ARV["14 · arvore_busca.py · new"]
    BEN["15 · benchmark.py · new"]
    BJSON["15 · benchmark.json · door 36"]
    REL["16 · relatorio_final.py · new"]
    INS["16 · instrucoes.py · door 54"]
    PJSON["17 · progresso/ · door 53"]
    OUT["18 · out: stdout, stderr e arquivos"]
    MAIN -->|"1 argumentos"| CLI
    CLI -->|"2 telas de texto"| TELAS
    CLI -->|"3 carga do cenário"| MAPA
    MAPA -->|"3 lê"| CEN
    REG -->|"3 lê"| CSV
    F2 -->|"3 lê"| CUSJ
    F4 -->|"3 lê"| QUIZ
    CLI -->|"4 ação"| SES
    SES -->|"4 validar, 5 aplicar"| F1
    SES -->|"4 validar, 5 aplicar"| F2
    SES -->|"4 validar, 5 aplicar, 8 mover"| MAPA
    SES -->|"4 validar, 5 aplicar"| F4
    SES -->|"5 histórico e trilha"| LIN
    F1 -->|"6 carga"| REG
    F1 -->|"6 ordenar"| ORD
    F1 -->|"6 reembaralhar"| EMB
    F2 -->|"7 transferências"| LIN
    LIN -->|"7 só por defeito"| ERR
    F4 -->|"9 rotas do quiz"| MAPA
    F4 -->|"9 inserir chaves"| AVL
    CLI -->|"10 Fase 5"| F5
    F5 -->|"10 lote"| REG
    F5 -->|"10 ordenação"| ORD
    F5 -->|"10 custódia"| F2
    F5 -->|"10 rota em S3"| SES
    SES -->|"11 conceder selo"| PRO
    CLI -->|"13 resolver"| BUS
    BUS -->|"13 sucessores pelas regras"| MAPA
    BUS -->|"13 fronteira"| LIN
    BUS -->|"13 chave e dominância"| VIS
    VIS -->|"13 índice a partir de S20"| AVL
    BUS -->|"14 ordem_descoberta"| ARV
    CLI -->|"15 benchmark"| BEN
    BEN -->|"15 mede"| ORD
    BEN -->|"15 grava"| BJSON
    CLI -->|"16 Resultados"| REL
    REL -->|"16 BFS e DFS"| BUS
    REL -->|"16 lê"| BJSON
    CLI -->|"16 Instruções"| INS
    PRO -->|"17 salva e carrega"| PJSON
    CLI -->|"18 saída"| OUT
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| repository | hoje só há documentos (`CLAUDE.md`, `.gitignore`, `.specs/`, `docs/uso_iag.md` com 3 linhas de dados, `docs/notas/` vazia, `EP/`, `contexto-urna/` e `outputs/`) e nenhum código; o plano cria o pacote `urna_logica/` (`estruturas/`, `algoritmos/`, `dominio/`, `relatorios/`, `interface/`, `interface/web/` vazio para T15 e `dados/`), `tests/` e `README.md` |
| domain | visitados do solver: de T03 até a integração (S20) o padrão é a `VisitadosLista`, provisória (tasks §1); depois, a `VisitadosAVL` (porta P18). Quem ramifica nele: BFS e DFS de `busca.py`, `resolver`, a dominância e o "JÁ EXPLORADO" de T08. Rotas e contagens não mudam (T-S1-13); `metricas` passa a trazer altura e rotações com valor, antes zeros |
| domain | `Progresso` nasce mínimo em T04 (`selos`, `conceder`); T10 acrescenta o Cofre e os faltantes; T11, log, trava, `conceder(5)` recusado sem os selos 1 a 4, `NOMES_SELOS`, salvar e carregar, sem mudar os nomes de T04 (porta P21). Quem ramifica nele: T06 a T09 (selos 1 a 4), a Fase 5 (selo 5), a CLI e, no plano `interface-web`, a API |
| domain | `SessaoManual` nasce em T04 com `ao_registrar=None` e empilha só registro não nulo (critério 111), regra de que a Fase 1 depende; em T11 a `SessaoFase5` ganha o mesmo gancho, e a interface liga os dois a `progresso.registrar` (critérios 114 e 423) |
| domain | o "histórico" que o design §6.1 lista entre as estruturas da Fase 2 passa a ser a `Pilha` de registros da `SessaoManual`. Quem ramifica nele: a sessão, a custódia dentro da Fase 5 e o `estado` que a API lê |
| domain | `pode_guardar(pilha, C)` do design §6.1 passa a `pode_guardar(fila, pilha, capacidade)` (AD-018). Quem lê: os testes de T07 e as Instruções de T11 |
| domain | o cenário ganha `x` e `y` por vértice (AD-010) e, em T10, `secao` opcional; `aplicar` do mapa emite `cadeia`, e a sessão de mapa dá o aviso de cadeia incompleta (R7) |
| domain | T10 cria a custódia de T07 com o id do lote, as evidências e o alvo derivados (T-F2-09 já exige a parametrização) e reaproveita sem mudança o validador de carga e o `merge_sort` de T06 |
| domain | cada produtor emite os seus eventos desde a tarefa dona (portas P14, P25, P32, P42 e P52; AD-005); T15 só os converte em JSON |
| stored data | nascem os arquivos de `urna_logica/dados/` (portas P7, P26, P40, P45, P47 e P48), `docs/relatorio/benchmark.json` (porta P36) e `progresso/<nome>.json` (porta P53), já coberto por `progresso/` no `.gitignore`; nada a migrar |
| stored data | `cenario_s0.json` e `cenario_s1.json` copiam `x` e `y` de `.specs/features/interface-web/referencia/coordenadas/s0.json` e `s1.json`, que existem; `s2.json` e `s3.json` ainda não existem, e S21 e S26 os criam se faltarem |
| readers | o menu mínimo de `--texto` (T04) é trocado pelo menu do RF01 em T11; T14 lê os números, `benchmark.json` e as notas; T15 e T17 leem o domínio, os eventos, `benchmark.json` e `progresso/` (Out of scope: plano `interface-web` e T14) |
| `docs/uso_iag.md` | as 3 linhas de dados ficam; cada tarefa de T00 a T11 e T13 ganha ao menos uma linha no formato do EP §14.4 (critério 38) |
| `docs/notas/` | ganha `T00.md` a `T11.md` e `T13.md`, cada uma com "Para explicar na apresentação" |
| `.specs/STATE.md`, `CLAUDE.md` e `.gitignore` | nada muda na construção; o AD-018 (`pode_guardar`) e o AD-019 (abas de critério da web) já estão em `.specs/STATE.md` |
| `outputs/`, `EP/` e `contexto-urna/` | nada: são só leitura; os textos de abertura das fases são copiados do ep.txt para `MENSAGENS`, e os testes guardam o texto esperado sem ler `outputs/` |

```mermaid
erDiagram
    CENARIO ||--|{ VERTICE : "tem"
    CENARIO ||--|{ ARESTA : "tem"
    ARESTA ||--o{ PORTA : "leva"
    CENARIO ||--o{ ESTADO_MAPA : "gera pelas regras R1 a R7"
    ESTADO_MAPA ||--|| CHAVE : "codifica"
    BUSCA ||--|{ NO_BUSCA : "monta a árvore"
    NO_BUSCA }o--|| CHAVE : "guarda"
    BUSCA ||--|| VISITADOS : "consulta e marca"
    VISITADOS ||--o| AVL : "indexa a partir de S20"
    ARQUIVO_REGISTROS ||--|{ REGISTRO : "linhas da Fase 1"
    ARQUIVO_LOTES ||--|{ LOTE : "contém"
    LOTE ||--|{ REGISTRO : "tem"
    REGISTRO ||--o| EVIDENCIA : "DIVERGENTE vira"
    EVIDENCIA }o--o| VERTICE : "seção hospedada em S3"
    CUSTODIA_JSON ||--|| CUSTODIA : "monta"
    CUSTODIA ||--o| CONFIRMACAO : "emite na vitória"
    QUIZ ||--|{ PAR : "tem"
    PAR }o--|| CENARIO : "usa"
    SESSAO ||--o{ REGISTRO_DESFAZER : "empilha"
    SESSAO }o--|| PROGRESSO : "concede selos"
    PROGRESSO ||--o{ ENTRADA_LOG : "registra"
    PROGRESSO ||--o| ARQUIVO_PROGRESSO : "salva e carrega"
    SESSAO_FASE5 ||--o| CONFERENCIA : "emite"
    CONFERENCIA ||--|{ ITEM_CONFERENCIA : "sete itens"
    BENCHMARK_JSON ||--|{ LINHA_BENCHMARK : "linhas"
```

New: tudo, porque o repositório só tem documentos. Em arquivo: os quatro cenários, os dois CSV, a
custódia, o quiz, `docs/relatorio/benchmark.json` e `progresso/<nome>.json`; o resto vive em memória.
One-way constraints: `id_registro` único e cabeçalho fixo nos dois CSV (door 26, door 28 e door 47);
os campos obrigatórios da custódia (door 40); vértices com `x` e `y` inteiros na caixa 0 0 1200 800
(door 7); `cadeia` [] e `locais_cadeia` {} gravados em `cenario_s3.json` (door 48); `versao` 1 e nome
`^[a-z0-9-]{1,32}$` no arquivo de progresso (door 53); a energia como último campo da chave (door 9).

Sessão de uma fase (AD-014; a Fase 2 tem o estado sem jogadas):

```mermaid
stateDiagram-v2
    [*] --> EmJogo : abrir a fase, estado_inicial
    EmJogo --> EmJogo : jogada aceita ou recusada, desfazer, consultar, dica
    EmJogo --> SemJogadas : jogada aceita que não deixa jogada válida, só na Fase 2
    SemJogadas --> SemJogadas : jogada recusada
    SemJogadas --> EmJogo : desfazer ou reiniciar
    EmJogo --> Objetivo : jogada que atinge o objetivo, selo concedido se for novo
    Objetivo --> Objetivo : jogada ou desfazer recusados com fase concluída
    Objetivo --> EmJogo : reiniciar, o selo fica
```

Etapas da Fase 5 (porta P49):

```mermaid
stateDiagram-v2
    [*] --> LOTE
    LOTE --> LOTE : SELECIONAR Verídia-Norte, id repetido
    LOTE --> ORDENACAO : SELECIONAR Verídia-Centro
    ORDENACAO --> ORDENACAO : ORDENAR fora da regra, primeiro erro
    ORDENACAO --> CUSTODIA : ORDENAR pela regra de auditoria
    CUSTODIA --> ROTA : lista igual ao alvo, fila e pilha vazias
    ROTA --> ROTA : MOVER aceito ou recusado, F com cadeia incompleta
    ROTA --> ENCERRADA : F com AUT e k igual a 4, relatório emitido, selo 5 e Cofre
    ENCERRADA --> ENCERRADA : ação ou desfazer recusados, fase concluída
    ORDENACAO --> LOTE : reiniciar
    CUSTODIA --> LOTE : reiniciar
    ROTA --> LOTE : reiniciar
    ENCERRADA --> LOTE : reiniciar, o selo fica
```

## Surface

None - nothing consumed outside over HTTP: este plano não abre rota; a API é do plano
`interface-web`. O que ele expõe é a linha de comando da porta P20: `python3 -m urna_logica --ajuda`
(S1); `python3 -m urna_logica resolver <cenário> <algoritmo> [--politica exata/dominancia] [--arvore]`
(S5, S18, S20, S21, S23 e S26); `python3 -m urna_logica --texto` (S6, S14, S19, S22, S24 e S29); e
`python3 -m urna_logica benchmark [--tamanhos] [--repeticoes] [--saida]` (S15). A saída vai ao stdout,
e o erro de uso, ao stderr, com código 2; o `benchmark` sai com 1 quando é interrompido ou não consegue
gravar, sem tocar no arquivo anterior (porta P36).

## Landing

A porta n do caminho em Shape é a linha Pn desta tabela, e os critérios citam a porta como Pn. As
portas que passam do núcleo (lidas pelo plano `interface-web`, por T14 ou pelos testes de outras
tarefas) citam o AD que as fixa.

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| P1 - Nomes e assinaturas das lineares (tasks §3; AD-002), usados de T02 a T17 | `urna_logica/estruturas/fila.py`: `Fila` com `enfileirar(x)`, `desenfileirar() -> x`, `frente() -> x`, `vazia() -> bool`, `tamanho() -> int`, `iterar()` (frente → fim), `copia() -> Fila` e `devolver_frente(x)`; `inicio`, `fim` e `no.proximo` legíveis (T-FIL-06). `pilha.py`: `Pilha` com `empilhar(x)`, `desempilhar() -> x`, `topo() -> x`, `vazia()`, `tamanho()`, `iterar()` (topo → base) e `copia()`, sem capacidade. `lista_dupla.py`: `ListaDupla` com `inserir_inicio`, `inserir_fim`, `inserir_apos`, `remover_inicio`, `remover_fim`, `remover_no`, `buscar`, `primeiro`, `ultimo`, `iterar`, `iterar_reverso`, `tamanho` e `copia` (tasks §3) | nomes em inglês (`enqueue`, `push`) ou protocolos do Python (`append`, `pop`, `__len__`): T02 a T17 chamam esses nomes, renomear depois toca todos eles, e o CLAUDE.md pede identificadores em português sem acento |
| P2 - Estrutura vazia (design §4.1) | `desenfileirar`, `frente`, `desempilhar`, `topo`, `remover_inicio` e `remover_fim` lançam `ErroEstruturaVazia`; `primeiro`, `ultimo` e `buscar` devolvem `None`; a regra de jogo testa `vazia()` antes (design §4.1) | devolver `None` nas remoções: é ambíguo quando o elemento guardado é `None` e esconde a falha que REQ-F2-12 manda explicar |
| P3 - Erros próprios (design §4.1) | `urna_logica/estruturas/erros.py` com `class ErroEstruturaVazia(Exception)` e `class ErroNoInvalido(Exception)`, cada uma com docstring | `IndexError` e `ValueError` do Python: o `except` de uma regra de jogo pegaria também um defeito de programação, e o design §4.1 pede "erro próprio e documentado" |
| P4 - Devolução à frente (DEC-05; design §4.1) | `Fila.devolver_frente(x) -> None`, O(1), sem `_` no nome porque T-FIL-06 e a Fase 2 a chamam de fora da classe; continua operação interna do jogo (design §4.1, tasks §3): só o desfazer da Fase 2 a usa (DEC-05), e nenhuma ação do jogador a expõe | desfazer da Fase 2 pelo estado anterior (design §13: perde a remoção na lista e na pilha dentro da Fase 2, que o EP §10 cobra); reenfileirar no fim (T-FIL-06 e T-F2-10 reprovam) |
| P5 - Nó como alça da lista (tasks §3) | `buscar(x)` devolve o primeiro nó com `x` a partir do início, ou `None`; `inserir_inicio(x)`, `inserir_fim(x)` e `inserir_apos(no, x)` devolvem o nó criado; `remover_no(no)`, `remover_inicio()` e `remover_fim()` devolvem o elemento; `primeiro()` e `ultimo()` devolvem o elemento ou `None`; nó de outra lista ou já removido lança `ErroNoInvalido` (cada nó guarda a lista dona) | remoção por índice (O(n), e o índice muda a cada remoção) ou por valor (ambígua com elementos repetidos e com o mesmo valor em duas listas) |
| P6 - Nota de tarefa (tasks §0 regra 4; REQ-IAG-02) | `docs/notas/<tarefa>.md` com a seção `## Para explicar na apresentação` e os itens `- Ideia:`, `- Complexidade:` e `- Onde está:` | nota livre: o teste não tem o que conferir, e a defesa que o REQ-IAG-02 pede fica sem roteiro |
| P7 - Cenário de mapa em JSON (DEC-01, DEC-03, DEC-08, DEC-09; AD-010), lido pelo plano `interface-web` | `urna_logica/dados/cenario_s0.json`, `cenario_s1.json`, `cenario_s2.json` e `cenario_s3.json`: `{"id": "s1", "nome": "...", "vertices": [{"id": "A", "nome": "Central de Auditoria", "descricao": "...", "pista": "AUT" (opcional), "mecanismo": "PAINEL" (opcional), "secao": "021" (opcional, T10), "x": <int>, "y": <int>}], "arestas": [["A", "B"]], "portas": [{"aresta": ["B", "D"], "requisito": "PAINEL"}], "requisitos_entrada": {"F": "AUT"}, "inicio": "A", "destino": "F", "energia_inicial": 6, "requisitos_objetivo": [], "cadeia": [], "locais_cadeia": {}}`. `x` e `y` são inteiros na caixa 0 0 1200 800, iguais aos de `.specs/features/interface-web/referencia/coordenadas/<cenário>.json`, e o domínio os ignora (AD-010) | arcos dirigidos (DEC-09: depois de A→B, o F fica inalcançável com qualquer energia); portas derivadas só das pistas (DEC-03: `portas` ficaria redundante na chave, e o mecanismo não existiria); peso por aresta (DEC-08: custo unitário, com pesos só no `ProblemaGrafo`); coordenadas calculadas pela tela (AD-010, DEC-25) |
| P8 - Carga e erro do cenário | `carregar_cenario(fonte, energia_inicial=None) -> Mapa`, com `fonte` = id (`"s1"`), caminho ou dicionário; `ErroCenario(Exception)` com as mensagens "aresta repetida: A-B", "laço no vértice A", "porta em aresta inexistente: A-D", "id desconhecido: Z", "vértice repetido: A", "campo obrigatório ausente: destino" e "energia inicial inválida: -1" | carga só por id (o gerador de T-F4-11 e os grafos de T-MAP-01 e T-F4-06 não são arquivos); `ValueError` genérico ou `None` (o teste não separaria cenário ruim de defeito; RNF-03) |
| P9 - Chave do estado e dominância (D15; DEC-04; T-F4-06; AD-002), lida pela árvore do Resolver | tupla `(indice(pos), mascara(P), mascara(L), k, e)`. `indice` é a posição na lista ordenada de vértices. O bit 2^i vai para o i-ésimo valor de pista (P) ou id de porta (L), em ordem crescente. A energia fica por último `dominado(c)` é verdadeiro quando `t = teto(c)` não é `None` e `t[:-1] == c[:-1]`. | chave sem energia (T-F4-06; perde a solução em 11 de 313 mapas); índice pela letra (D = 3 em S0 quebra T-S0-07); primeiro id no bit mais alto (quebra T-S1-13 e T-S2-11); chave em texto ou `frozenset` (sem ordem total para `teto`); energia fora do fim (`teto` não acharia a mesma configuração com mais energia) |
| P10 - Estado do mapa (DEC-05; DEC-21; AD-002), decodificado pela API | `EstadoMapa(pos, pistas, portas, k, energia)`, imutável (atribuir lança `AttributeError`); `pistas` e `portas` são tuplas em ordem crescente de id | `set` ou `frozenset` (a ordem de iteração muda com `PYTHONHASHSEED`, DEC-21, e o CLAUDE.md proíbe `set` nos visitados); estado mutável (o desfazer por estado anterior deixaria de ser correto por construção, DEC-05) |
| P11 - Ids de porta e catálogo de mensagens do mapa, da sessão e da Fase 4 (D18; AD-008; AD-002), lidos pelas Instruções e pela API | O id é `<requisito>@<u><v>`, com u < v. `MENSAGENS: dict[str, str]` fica em `dominio/mapa.py`, `dominio/sessao.py` e `dominio/fase4.py`, e o motivo é `MENSAGENS[chave].format(...)`. Em `mapa.py`: `sem_conexao` "sem conexão", `porta_fechada` "porta {porta} fechada (requer {requisito})", `energia_insuficiente` "energia insuficiente", `rota_fora_objetivo` "rota termina fora do objetivo", `rota_inicio` "rota não começa em {inicio}", `acao_desconhecida` "ação desconhecida: {tipo}" e `abertura`. Em `sessao.py`: `nada_a_desfazer` "nada a desfazer", `fase_concluida` "fase concluída" e `ja_explorado` "JÁ EXPLORADO" | "porta X fechada: requer Y", do design §7.3 (AD-008: cinco tarefas e o oráculo usam a outra forma); f-strings soltas dentro de `validar` (as Instruções de T11 teriam de copiar o texto à mão e divergiriam sem teste falhar, D18) |
| P12 - Ação (D19; AD-002), o corpo das ações da API | dicionário com `tipo` em maiúsculas: `{"tipo": "MOVER", "destino": "B"}`. Na Fase 4: `{"tipo": "ESCOLHER_PARTE", "parte": "A"}`, `{"tipo": "RESPONDER_CHAVE", "resposta": "mesma"}`, `{"tipo": "RESPONDER_F", "estado": 2}`, `{"tipo": "PROXIMO_PAR"}`, `{"tipo": "INSERIR_PROXIMA"}` e `{"tipo": "IDENTIFICAR_ROTACAO", "caso": "RL"}`. Registros: `{"tipo": "DESFAZER"}` e `{"tipo": "REINICIAR"}` | classes ou tuplas próprias (a API do design §11.4 recebe esse dicionário e teria de traduzir); texto `"B"` (a CLI teria um vocabulário diferente do da API) |
| P13 - Contrato de fase e sessão (design §3.2; AD-002, AD-005, AD-014), usado pela CLI e pela API | `Fase`: `estado_inicial()`, `acoes_candidatas(s)`, `validar(s, a) -> (ok, motivo)`, `aplicar(s, a, ao_evento=None) -> (estado, registro)`, `desfazer(s, registro, ao_evento=None)`, `objetivo(s)`, `chave(s)`, `selo(sessao) -> int ou None` e os atributos `dominancia_manual` e `respostas_ocultas`. `sucessores(fase, s)` fica em `algoritmos/busca.py`. `validar_rota(fase, rota, exigir_objetivo=True) -> (ok, movimento, motivo, estado_final)` fica em `dominio/mapa.py`. `SessaoManual(fase, progresso=None, ao_registrar=None)` tem `jogar(acao, ao_evento=None)`, `desfazer(ao_evento=None)` e `reiniciar()`, que devolvem `Resposta(resultado, motivo, aviso)` com `resultado` em ACEITO, BLOQUEADO ou OBJETIVO. Tem também `estado`, `historico` (`Pilha`), `trilha` (`ListaDupla`), `concluida` e `saidas() -> [(acao, ok, motivo)]` `jogar` empilha o registro de `aplicar` só quando ele não é `None`. | solver com regra própria (contra o princípio P1 do design §1; T-INT-01 o pegaria); desfazer por operação inversa no mapa (design §13); selo decidido pela CLI ou pela API (seriam duas regras divergentes) |
| P14 - Eventos do mapa, da busca e da sessão (design §11.5; AD-005), convertidos em JSON por T15 | Mapa, nesta ordem: `andar {de, para, energia}`, `pista {id}`, `mecanismo {id}`, `porta {id}`, `cadeia {evidencia, k}`; o desfazer emite um `andar` inverso. Busca: `descobrir {no, pai, acao, chave, profundidade}`, `visitar {no}`, `objetivo {no}`, `expandir {no}`, `duplicado {chave, de}`. Sessão: `selo {i}`. Fase 4: os eventos da AVL, na forma da porta P25 | a tela recalcular o estado (DEC-25); o retrato antes da rotação como evento `arvore` (reprova T-WEB-04) |
| P15 - Rótulo e chave em texto (AD-002), mostrados nas telas | `Mapa.rotulo(s)` → `(D,{AUT},e4)`, `(H,∅,L={PAINEL@BD},e7)`, `(H,{AUT},L={AUT@DF,AUT@FH,PAINEL@BD},e1)`, `(B,∅,k1,e2)`; `L=` só aparece com porta aberta por mecanismo e lista todo o L; `formatar_chave(c)` → `(2,1,1,0,2)` | rótulo montado na tela (regra fora de `dominio/`); L sempre visível (os textos de tasks.md, como `(D,{AUT},e4)`, não o mostram) |
| P16 - Semântica da busca (DEC-18; AMB-11) | DEC-18 (BFS testa o objetivo ao retirar; DFS, ao entrar; as duas marcam na descoberta; ordem de visita = ordem dos testes) e as definições do design §7.8. `prof_max` é `None` na BFS, e `max_fronteira`, `None` na DFS recursiva. `comprimento` e `energia_gasta` são `None` sem solução | teste na descoberta (S1 teria 11 descobertos); "visitados" igual a descobertos (AMB-11: o RF10 mostraria 17, não 11) |
| P17 - Resultado da busca (tasks §3; AD-002), lido pela API e pelo relatório | `{sucesso, rota: ListaDupla de EstadoMapa, acoes: [acao], metricas: {12 nomes do tasks §3}, ordem_visita: [chave], ordem_descoberta: [chave], arvore: [NoBusca], fronteira_final: [chave]}`, com `NoBusca(id, chave, chave_pai, pai, acao, profundidade, ordem_descoberta, ordem_visita, estado)` | só a rota (não atende RF07 nem RF10); árvore só com `chave_pai` (a API de T15 teria de reindexar para dar `pai`) |
| P18 - Lugar e contrato dos visitados (D14; AD-002) | `urna_logica/algoritmos/visitados.py` com `Visitados` (`contem(chave) -> bool`, `adicionar(chave, no) -> bool`, `dominado(chave) -> bool`, `tamanho() -> int`, `obter(chave) -> NoBusca ou None` e `metricas_indice() -> {altura_avl, rotacoes, rotacoes_primitivas}`), `VisitadosLista` (T03, busca linear) e `VisitadosAVL(ao_evento=None)` (T05), que repassa o observador à `AVL`; padrão do solver: `VisitadosAVL`, a partir de S20; `estruturas/avl.py` não conhece estados | `VisitadosAVL` dentro de `estruturas/avl.py` (a estrutura passaria a importar `algoritmos/` ou a saber o formato da chave, contra o design §2); a interface dentro de `busca.py` (T03 e T05 editariam o mesmo arquivo em paralelo, D14); `set` ou `dict` como visitados, ou ao lado da AVL para `obter` (tasks §0 regra 2; fora da AVL que RF09 exige) |
| P19 - Funções da busca (tasks §3; AD-005, AD-007) | `bfs(fase, politica="exata", visitados=None, ao_evento=None)`, `dfs(...)` e `dfs_iterativa(...)`; `alcancaveis(fase, expandir_objetivo=True)`; `arvore_sem_visitados(fase, profundidade)`; `medir(busca, fase, r=5, relogio=time.perf_counter_ns)`; `resolver`, o Resolver do menu e o relatório final chamam `medir` com r = 3. | `busca.py` importando `dominio` (fere a regra de dependência do design §2); política como classe própria (mais uma interface, sem consumidor) |
| P20 - Linha de comando (CLAUDE.md; AD-002, AD-016) | `python3 -m urna_logica resolver <cenário> <algoritmo> [--politica exata/dominancia] [--arvore]`, com cenário `s0`, `s1`, `s2`, `s3` ou `custodia` (ordem fixa; cada um aceito a partir da fatia que cria o arquivo) e algoritmo `bfs`, `dfs` ou `dfs_iterativa`; `python3 -m urna_logica --texto`; `python3 -m urna_logica benchmark` (porta P36); `--ajuda`. As métricas saem como `<nome> <valor>`; os erros vão ao stderr, com código 2 | um script por cenário (a forma já está publicada no CLAUDE.md); `dfs-iterativa` com hífen (a API usa `dfs_iterativa`) |
| P21 - Progresso: os nomes de T04 e a forma completa de T11 (AD-006) | `dominio/progresso.py`: T04 cria `Progresso()`, `selos` (lista crescente de int), `conceder(i) -> bool` e `ValueError` fora de 1–5; T10 acrescenta `cofre_aberto()`, `faltantes(necessarios) -> list[int]` e `texto_faltantes(lista) -> str`; T11 acrescenta `fase5_liberada()`, `registrar(fase, acao, resultado)`, `caminho_progresso(nome) -> (ok, caminho_ou_motivo)`, `salvar(caminho)`, `carregar(caminho)` e `NOMES_SELOS`, com o log em `ListaDupla`, sem mudar os nomes de T04 | esperar T11 (T-SES-04 e os selos 1 a 4 não teriam onde ficar); `set` de selos (não vai para JSON, não garante a ordem de exibição e o CLAUDE.md proíbe `set` como conjunto); cinco booleanos ("falta: selo 4" e a API pensam em números) |
| P22 - Gancho do log (AD-006) | `SessaoManual(fase, progresso=None, ao_registrar=None)`, desde T04, e `SessaoFase5`, desde T11, chamam `ao_registrar(acao, resultado)` em cada `jogar`, `desfazer` e `reiniciar`, com `{"tipo": "DESFAZER"}` e `{"tipo": "REINICIAR"}` nos dois comandos; a interface liga `ao_registrar` a `progresso.registrar(n, …)` | cada fase escrever no log: repetição em cinco módulos; CLI e API escreverem: duas implementações que divergem |
| P23 - Convenções numéricas da AVL (DEC-22) | nulo 0, folha 1; `fb = altura(esq) − altura(dir)`; caso nomeado pelo caminho da inserção a partir do nó desbalanceado (LL → `rot_dir`; RR → `rot_esq`; LR → `rot_esq` no filho e `rot_dir`; RL → `rot_dir` no filho e `rot_esq`); `rotacoes = {'LL': 0, 'RR': 0, 'LR': 0, 'RL': 0}` desde a criação; primitivas: simples 1, dupla 2 (DEC-22) | `fb = altura(dir) − altura(esq)` ou folha 0: muda os números marcados [oráculo] no design e em tasks.md (`[30,20,10]` teria altura 1) e a mensagem de T-F4-09; dupla contada como 1 primitiva, contra a DEC-22 |
| P24 - Contrato da AVL (tasks §3; AD-002) | `urna_logica/estruturas/avl.py`: `AVL(ao_evento=None)`; `inserir(chave, valor=None) -> bool` (`False` sem tocar valor, forma nem contadores; o padrão `None` atende a DFS do design §7.6, que insere só a chave); `buscar(chave) -> (valor ou None, passos)`, passos = nós comparados; `teto(chave)` = menor chave ≥ dada, ou `None`; `contem(chave) -> bool`; `tamanho() -> int`; `altura() -> int`; `em_ordem() -> list`; `retrato() -> list` (pré-ordem de `{chave, h, fb, esq, dir}`); `verificar_invariantes() -> (bool, str)`; `desenhar(nos=None) -> str`; `rotacoes: dict`; `rotacoes_primitivas: int`; `raiz` legível, com `chave`, `valor`, `esq`, `dir` e `altura` | sobrescrever na repetição (perde o primeiro pai, design §3.1); passos como arestas (`buscar(25)` daria 2, não 3); `teto` estritamente maior (`dominado(c)` erraria com `c` guardada); `contem` deduzido do valor (erra com valor `None`) |
| P25 - Eventos da AVL (AD-005), lidos pela Fase 4 e por T15 | por inserção: `{t: 'inserir', chave, caminho}`, depois, se houver rotação, `{t: 'desbalanceado', no, fb, nos}` e `{t: 'rotacao', caso, no}`, e por fim `{t: 'arvore', nos}`; chave repetida: `inserir` e `{t: 'repetida', chave}`, sem `arvore`; `no` = chave do nó; `caminho` = chaves comparadas da raiz para baixo; `nos` = pré-ordem de `{chave, h, fb, esq, dir}`, filhos pela chave ou `None`, h e fb pela forma no instante do evento (AD-005) | AVL sem observador em T05 (T15 reabriria `avl.py`, e os testes de T05 não veriam "rotação na chave X"); retrato antes da rotação como `arvore` (todo `arvore` tem de passar em `verificar_invariantes`, T-WEB-04) |
| P26 - `urna_logica/dados/registros_fase1.csv` (REQ-F1-01) | UTF-8, separador vírgula, cabeçalho `id_registro,zona,secao,opcao,timestamp,status` e as 12 linhas da tabela do design §5.1 na ordem do arquivo (VR-0081 primeiro, VR-0019 por último); T10 reaproveita o mesmo validador em `lotes_fase5.csv` | cabeçalho `id`, como a tabela do design §5.1: diverge do campo `id_registro` do EP §5.1 e de REQ-F1-01; linhas por id: quebram a ordem de T-REGV-05; JSON: o design §2 nomeia CSV |
| P27 - `Registro` e chaves em `dominio/registro.py` (AD-002), lidos pela Fase 5 e pela API | `Registro(id_registro, zona, secao, opcao, timestamp, status)` imutável, seis `str`; `REGRA_AUDITORIA = ("zona", "secao", "timestamp")`; `CHAVE_TOTAL = ("zona", "secao", "timestamp", "id_registro")` | as constantes em `algoritmos/ordenacao.py`: a regra de auditoria é regra de jogo, que o CLAUDE.md quer em `dominio/`, e T10 a usa para os rótulos E1…E6 |
| P28 - Carga e validação dos registros em `dominio/registro.py` (DEC-14) | `class ErroCarga(ValueError)`, com o texto em `str(erro)`; `carregar_registros(caminho) -> list[Registro]`; `validar_linhas(linhas) -> list[Registro]`, com `linhas = [(numero_da_linha, [6 textos na ordem do cabeçalho]), ...]`; tudo ou nada; textos `id <id> repetido`, `linha <n>: campo <campo> "<valor>" inválido (esperado: <formato>)`, `linha <n>: esperados 6 campos, encontrados <k>` e `cabeçalho esperado: id_registro,zona,secao,opcao,timestamp,status` | pular a linha ruim e carregar o resto: perde registro em silêncio (REQ-F1-06) e diverge do lote da Fase 5, recusado inteiro (DEC-14); citar a linha no id repetido ("linha 13: id repetido"): não bate com o literal de T-F5-01 ("id VR-0107 repetido") |
| P29 - Gerador e embaralhamento (DEC-21) | `gerar_registros(n, seed, zonas=3, secoes=4, fabrica_rng=random.Random)` em `dominio/registro.py`: 7 sorteios `int(u() * m)` por registro, na ordem z, s, hh, mm, ss, op, st, ids `VR-%04d` desde 1 (design §5.1); `embaralhar(v, seed, fabrica_rng=random.Random) -> v` em `algoritmos/embaralhamento.py`: o Fisher–Yates do design §5.2 no próprio `v`, que também é devolvido | `random.shuffle`, `randrange` ou `choice`: sem sequência garantida entre versões do Python (DEC-21); outra ordem de sorteios: muda todos os números [oráculo]; trocar o gerador por `mock.patch`: amarra o teste ao nome do módulo e é mais difícil de defender na apresentação |
| P30 - Contrato de ordenação em `algoritmos/ordenacao.py` (DEC-19, DEC-20; AD-005) | `bubble_sort(v, comparar, contadores=None, ao_evento=None)`, `merge_sort(...)` e `quick_sort(...)` devolvem `None` e ordenam no lugar (Merge com auxiliar alocado uma vez; Quick de 3 vias, pivô `v[(lo+hi) div 2]` e recursão na parte menor); `ordenar(v, criterio, algoritmo, contadores=None, ao_evento=None)`, com `criterio` = tupla de nomes de campo e `algoritmo` em `bubble`, `merge` ou `quick`; `comparador(criterio)` devolve `comparar(a, b)` em {-1, 0, 1} por `getattr`; `primeiro_erro(v, criterio)` devolve `int` ou `None`; `conservado(original, v) -> bool`; `Contadores` com `comparacoes` e `movimentacoes`, que acumulam (quem chama cria um por execução) | devolver vetor novo, como `sorted`: o "vetor" de REQ-F1-03 deixa de ser o mesmo objeto e o replay de T-WEB-02 perde a referência; `key=` no lugar do comparador: a DEC-19 conta chamadas a `comparar`; só um `merge_sort` genérico: T-ORD-12 usa `[2,1]` nos três algoritmos |
| P31 - Convenção de contagem (DEC-19) | comparação = 1 chamada a `comparar`; movimentação = toda atribuição de registro (vetor, auxiliar ou temporária); troca = 3; `trocar(v, i, i)` = 0; cópia do pivô = 1; no Merge, cópia para `aux` e escrita de volta = 1 cada | troca = 2 (só escritas no vetor, como na análise anterior): todos os números [oráculo] e as tabelas do relatório dependem da DEC-19 |
| P32 - Eventos de ordenação (AD-005), convertidos em JSON por T15 | `{"t": "comparar", "a": "v[3]", "b": "v[4]"}` (Bubble), `"aux[i]"` (Merge) e `"b": "pivo"` (Quick); `{"t": "mover", "de": "v[6]", "para": "pivo"}`; troca = `v[i]→tmp`, `v[j]→v[i]`, `tmp→v[j]`; Merge `v[k]→aux[k]` e `aux[i]→v[k]`, com o índice de `aux` igual ao de `v`; em `COMPARAR_ALGORITMOS`, o campo extra `"raia"` com `bubble`, `merge` ou `quick` | um evento `trocar` único: o número de `mover` deixa de ser M; retrato do vetor no evento: a tela passaria a carregar estado (DEC-25); `aux` com índice relativo ao trecho: o replay precisaria saber `lo` |
| P33 - Fase 1: ações, estado e desfazer em `dominio/fase1.py` (D13; AD-002), usados pela API | `Fase1(caminho=None)` (com `None`, o `dados/registros_fase1.csv` do pacote) implementa o contrato `Fase` do design §3.2, sem `chave`, com `acoes_candidatas(s)` = `ORDENAR`, `VALIDAR`, `COMPARAR_ALGORITMOS`; ações `{"tipo": "ESCOLHER_CRITERIO", "campos": [...]}`, `{"tipo": "ESCOLHER_ALGORITMO", "algoritmo": "merge"}`, `{"tipo": "ORDENAR"}`, `{"tipo": "VALIDAR"}`, `{"tipo": "REEMBARALHAR", "seed": 2027}` e `{"tipo": "COMPARAR_ALGORITMOS"}`; estado com `vetor`, `seed`, `criterio`, `algoritmo`, `ultima_ordenacao` (`comparacoes`, `movimentacoes`, `tempo_ms`), `ultima_comparacao` (lista de 3 com `algoritmo`, `comparacoes`, `movimentacoes`, `tempo_ms`) e `concluida`; `aplicar(s, a, ao_evento=None) -> (estado, registro)`, com o registro = ação, vetor, semente e `ultima_ordenacao` anteriores em `ORDENAR` e `REEMBARALHAR` e `None` nas demais; a `SessaoManual` de T04 empilha só registro não nulo e repassa `ao_evento` | critério e algoritmo só na tela: texto e web divergiriam e o navegador guardaria estado de jogo (DEC-25); desfazer por operação inversa: ordenar não tem inversa sem o vetor anterior; toda ação no histórico: um `desfazer` depois de uma escolha não voltaria o vetor, contra o design §5.7 ("volta ao vetor anterior") |
| P34 - Diagnóstico do primeiro erro em `dominio/fase1.py` (AD-002), lido por T15 | `diagnosticar(v)` devolve `None` ou `{"posicao": 5, "antes": "VR-0061", "depois": "VR-0033", "campo": "secao", "mensagem": "VR-0061 (02/014) antes de VR-0033 (02/009): seção"}`, sempre pela regra de auditoria; o `motivo` do `VALIDAR` recusado é a `mensagem`; a tela de texto marca o par com a `posicao`; T15 o converte no evento `fora_de_ordem` do plano `interface-web` | um evento emitido por `validar`: o contrato `validar(s, a) -> (ok, motivo)` não recebe observador e a `SessaoManual` não o repassaria; só o texto: a web teria de analisar o `motivo` para achar o par |
| P35 - Catálogo da Fase 1: `MENSAGENS` em `dominio/fase1.py` (D18; AD-002) | abertura (ep.txt, linhas 217 a 219, sem alteração); "Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado."; "{antes} ({valores_antes}) antes de {depois} ({valores_depois}): {rotulo}"; "registros perdidos ou duplicados: {ids}"; "critério vazio"; "critério com mais de 4 campos"; "campo desconhecido: {campo}"; "campo repetido: {campo}"; "algoritmo desconhecido: {nome} (use bubble, merge ou quick)"; "escolha o critério antes de ordenar"; "escolha o algoritmo antes de ordenar"; "escolha o critério antes de comparar"; "semente deve ser um inteiro maior ou igual a 0"; "fase concluída"; "ação desconhecida: {tipo}" | f-strings dentro de `validar`: Instruções (T11), API e CLI teriam de copiar os textos à mão e divergiriam (D18) |
| P36 - `docs/relatorio/benchmark.json` e o comando `benchmark` (AD-016), lidos por Resultados e por T14 | `{"ambiente": {"cpu": ..., "so": ..., "python": ...}, "linhas": [{"algoritmo": "merge", "n": 1000, "entrada": "aleatoria", "repeticoes": 5, "tempo_ms": ..., "comparacoes": ..., "movimentacoes": ...}, ...]}`, linhas em ordem crescente de `tempo_ms`; `python3 -m urna_logica benchmark [--tamanhos 100,1000,2000,5000] [--repeticoes 5] [--saida docs/relatorio/benchmark.json]`; grava só no fim; códigos 0, 1 (interrompido ou falha de gravação) e 2 (opção inválida) | medir na hora em `GET /api/resultados`: o Bubble leva 1,8 s com 2 000 registros nesta máquina [medido nesta escrita], cerca de 11 s com 5 000, e prenderia a API (AD-016); só Markdown no stdout: Resultados e o relatório teriam de analisar texto |
| P37 - Desfazer da Fase 2 por operação inversa (DEC-05) | registro `(acao, item, origem, destino)`, por exemplo `("GUARDAR", "E1", "fila", "pilha")`; `desfazer(s, registro)` tira o item do destino pela ponta em que entrou (`remover_fim` na lista e no arquivo, `desempilhar` na pilha) e o devolve à origem (`devolver_frente` na fila, `empilhar` na pilha) | guardar o estado anterior (análise independente): a lista nunca removeria na Fase 2, e o ep §10 pede remoção na lista dentro dela (comparacao.md, linha 7) |
| P38 - Estado mutável da Fase 2 dentro do contrato `Fase` | `aplicar(s, a) -> (s, registro)` muda as estruturas e devolve o mesmo `s`; `desfazer(s, registro) -> s`; a `SessaoManual` de T04 empilha o registro sem olhar dentro e o devolve a `desfazer` | uma sessão só da Fase 2, com histórico próprio: seriam dois mecanismos de desfazer, e a web guarda uma `SessaoManual` por fase (design §11.4); estado imutável copiado a cada jogada: perde a operação inversa da DEC-05 |
| P39 - Chave canônica da custódia, usada pela dica, pelo solver e por `Visitados` | `chave(s) = (i, tupla da pilha da base ao topo, j)`, com `i` = itens já desenfileirados e `j` = tamanho da lista; `(0, (), 0)` no início e `(3, ("E1", "E3"), 1)` depois de GUARDAR, ACEITAR, GUARDAR | chave com o arquivo, o histórico ou o retrato das quatro estruturas: repete o que `(i, pilha, j)` já determina, e com o histórico os números 32/9/18 de T-F2-08 deixam de valer; `set` como conjunto de visitados (tasks §0, regra 2) |
| P40 - `urna_logica/dados/custodia_fase2.json` | `{"id": "custodia-fase2", "nome": "A sequência de custódia", "evidencias": ["E1", "E2", "E3", "E4", "E5", "E6"], "alvo": ["E2", "E4", "E1", "E6"], "capacidade": 3}`; `id`, `evidencias`, `alvo` e `capacidade` obrigatórios | evidências, alvo ou capacidade no código: fere REQ-F2-10, o princípio P3 do design §1 e T-F2-09, e a tabela das capacidades 1, 2, 3 e 6 exigiria mudar código |
| P41 - Contrato Custódia → T10 | construção com os argumentos nomeados `evidencias`, `alvo`, `capacidade` e `id_lote`; o estado responde `confirmacao() -> (id_lote, evidencias, alvo, lista_final)` em tuplas, ou `None` antes da vitória; `dominio/fase2.py` não importa o Progresso | o comando `Confirmar` da análise anterior (comparacao.md, linha 10); T10 reescrever as regras; argumentos por posição (duas leituras independentes do design deram ordens diferentes) |
| P42 - Evento `transferir` (AD-005), consumido por T15 e T17 | `{"t": "transferir", "item": "E1", "de": "fila", "para": "pilha", "frente": false, "sai": "frente", "entra": "topo"}`; `de` e `para` ∈ `fila`, `pilha`, `lista`, `arquivo`; `sai` e `entra` ∈ `frente`, `fim`, `topo`; `frente` verdadeiro só quando `entra` é `frente` | a tela calcular o próprio estado (tasks §5); `sai` e `entra` com o nome da operação: quem refaz os eventos precisaria de uma tabela de operação por estrutura |
| P43 - Textos da Fase 2 (D18; AD-002), consumidos pela CLI, por T11 e por T15 | `MENSAGENS` em `dominio/fase2.py`, um modelo por texto (os do critério 268); `validar` devolve `(False, <modelo preenchido>)` na recusa e `(True, "")` quando aceita | um texto por interface; f-strings soltas em `validar`, que as Instruções teriam de copiar à mão e divergiriam sem teste falhar |
| P44 - Dica e aviso (D12; AD-002), consumidos pela API | `dica(s) -> (True, "há solução")` ou `(False, "sem saída")`; `sem_jogadas(s) -> bool`, com o aviso "sem jogadas: desfaça ou reinicie" no retorno de `jogar` | a dica como jogada da sessão: entraria no histórico, e o design §6.1 diz que não entra; o JavaScript calcular a dica (tasks §0, regra 8) |
| P45 - Quiz da Fase 4 (DEC-12, DEC-17; AD-002) | `urna_logica/dados/fase4_quiz.json`: `{"pares": [{"id": "p1", "cenario": "s1", "rota_a": "A-B-A-C-E", "rota_b": "A-B-D-C-E", "pergunta_f": true}, ...], "sequencias": [[30, 20, 10], [10, 20, 30], [30, 10, 20], [10, 30, 20], {"busca": "bfs", "cenario": "s0"}]}`, sem respostas | estados escritos à mão (podem violar I1–I4); respostas gravadas (seriam resposta pré-programada, contra o princípio P3 do design §1) |
| P46 - Fluxo da Fase 4 (D19; AD-015), seguido pelas abas da tela | as ações da porta P12. As Partes A e B podem ser jogadas em qualquer ordem. O objetivo é ter os 6 pares certos e um acerto de cada caso (AD-015). Com rotação pendente, só `IDENTIFICAR_ROTACAO` é aceita | Parte A obrigatória antes da B (as abas da identidade são livres, AD-015); comandos só em texto na CLI (a API teria outro vocabulário, D19) |
| P47 - Lotes da Fase 5 (DEC-14) | `urna_logica/dados/lotes_fase5.csv` com o cabeçalho `lote,id_registro,zona,secao,opcao,timestamp,status` (as colunas de `registros_fase1.csv` com `lote` na frente); 12 linhas de "Verídia-Centro" na ordem da tabela do design §10.2 e 13 de "Verídia-Norte" (as 12 mais `Verídia-Norte,VR-0107,02,021,OPC-2,17:50:00,PENDENTE`) | um arquivo por lote: o design §2 lista um só; JSON: o lote é uma tabela de registros como a da Fase 1, e o validador de T06 já a lê, com o texto `id <id> repetido` |
| P48 - Cenário S3 (AD-009, AD-010) | `urna_logica/dados/cenario_s3.json` no contrato da porta P7, com `x` e `y` (AD-010) e `"secao"` em I (`"021"`), J (`"012"`), K (`"011"`) e L (`"031"`); `"energia_inicial": 14`, `"requisitos_objetivo": ["AUT"]`, `"cadeia": []` e `"locais_cadeia": {}`; cadeia e locais vêm da derivação do lote, também em `resolver s3`, que usa "Verídia-Centro" | gravar `cadeia` e `locais_cadeia` no JSON: duas fontes para o mesmo fato, a rota deixa de depender do lote (`comparacao.md`, linha 17) e uma cadeia fixa passaria em T-F5-03; um arquivo só para a hospedagem: ela é propriedade do local, e o arquivo não está no design §2 |
| P49 - Ações e estado da Fase 5 (AD-002), usados pela API | ações `{"tipo": "SELECIONAR", "lote": "Verídia-Centro"}`, `{"tipo": "ORDENAR", "algoritmo": "merge", "criterio": ["zona", "secao", "timestamp"]}`, `{"tipo": "GUARDAR"}` (e `ACEITAR`, `RETIRAR`, `ARQUIVAR`) e `{"tipo": "MOVER", "destino": "C"}`; estado `{"etapa", "lotes", "lote", "ordenacao", "evidencias", "cadeia", "locais", "custodia", "rota", "relatorio", "historico", "concluida"}`, com `etapa` em LOTE, ORDENACAO, CUSTODIA, ROTA ou ENCERRADA | comandos só em texto na CLI: a API (T15) ganharia outro vocabulário; uma forma de estado por etapa: a tela teria de adivinhar qual chega |
| P50 - Conferência do relatório (AD-002), lida pela tela da Fase 5 | `dominio/fase5.py`: `conferir(lote, vetor, evidencias, cadeia, confirmacao, rota) -> Conferencia(itens=[(item, ok, motivo)] × 7, na ordem do design §10.5, consistente)`; `relatorios/relatorio_final.py` só monta a exibição | relatório como texto pronto: a web precisa dos itens; conferência em `relatorios/`: regra de jogo fora de `dominio/` (CLAUDE.md), e `dominio` não importa `relatorios` (design §2) |
| P51 - Aviso de cadeia incompleta (AD-002) | `resultado` "ACEITO" com `aviso` "cadeia incompleta: faltam E1, E6"; com a dominância, `aviso` "JÁ EXPLORADO; cadeia incompleta: faltam E1, E6" | `motivo`: é o campo das recusas, e o movimento foi aceito; um `resultado` novo: o contrato só tem ACEITO, BLOQUEADO e OBJETIVO |
| P52 - Eventos da Fase 5 (AD-005), convertidos em JSON por T15 | o `cadeia {evidencia, k}` da porta P14, como `{"t": "cadeia", "evidencia": "E2", "k": 1}`, depois de `andar`, `pista`, `mecanismo` e `porta`; `{"t": "selo", "i": 5}` depois dos eventos do movimento e `{"t": "cofre", "aberto": true}` logo em seguida | a tela recalcular k ou o selo: regra fora de `dominio/` (DEC-25); mandar o estado inteiro: a animação não saberia o que mudou |
| P53 - Arquivo de progresso (design §11.4; AD-006), lido também pela API | `progresso/<nome>.json` na pasta de trabalho, nome `^[a-z0-9-]{1,32}$`, UTF-8, indentação 2: `{"versao": 1, "selos": [1, 2, 3, 4], "log": [{"fase": 2, "acao": "GUARDAR", "resultado": "ACEITO", "instante": "2026-12-06T22:15:03"}]}`; qualquer desvio é "corrompido" e nada muda | `pickle`: executa código ao carregar e não se lê; gravar as sessões em andamento: prende o arquivo ao formato interno de cada fase, e o design §14 item 6 só pede retomar a campanha; caminho livre: o design §11.4 proíbe |
| P54 - Instruções em `dominio/instrucoes.py` (D18; AD-002), lidas pela CLI e pela API | `dominio/instrucoes.py`: `instrucoes(n) -> {"titulo", "objetivo", "comandos", "selo", "regras": [{"regra", "exemplo"}], "exemplo": {"cenario", "acoes"}}` e `texto_instrucoes(n) -> str`, lidos do `MENSAGENS` de cada `dominio/<fase>.py` | Instruções escritas na CLI ou no HTML: regra fora de `dominio/` e texto que diverge da recusa sem teste falhar; f-strings soltas em `validar`: as Instruções teriam de copiá-las à mão |

- Nada mais neste plano é difícil de desfazer: textos das telas de terminal, nomes internos, a forma
  da análise do espaço de estados e a ordem das fatias mudam num commit.

## Criteria

Numeração global (1, 2, 3…), sem recomeçar por fatia. Cada fatia é um commit com a suíte verde
(CLAUDE.md). Convenções de todos os critérios:

- C = comparações e M = movimentações, na contagem da DEC-19; posições em base 0.
- "regra de auditoria" = `REGRA_AUDITORIA` = `("zona", "secao", "timestamp")`; "chave total" =
  `CHAVE_TOTAL` = `("zona", "secao", "timestamp", "id_registro")`.
- "ordem do arquivo" = VR-0081, VR-0007, VR-0033, VR-0052, VR-0014, VR-0090, VR-0061, VR-0045,
  VR-0026, VR-0072, VR-0038, VR-0019 (design §5.1); "ordem de T-REGV-05" = VR-0026, VR-0014, VR-0061,
  VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007; "ordem de T-ORD-03"
  = VR-0072, VR-0052, VR-0090, VR-0007, VR-0033, VR-0026, VR-0038, VR-0061, VR-0014, VR-0019, VR-0045,
  VR-0081.
- [oráculo] marca um número do `design.md` ou do `tasks.md` que o oráculo confere; [derivado] e
  [conferido] marcam um número que os documentos não trazem, recalculado na escrita do plano por uma
  implementação própria, fora do repositório e já apagada: [derivado], das regras R1–R7,
  reproduzindo todos os números [oráculo] de S2 e S3; [conferido], do pseudocódigo do design §5,
  nunca do código do oráculo.
- Caminhos de módulo sem prefixo (`estruturas/`, `algoritmos/`, `dominio/`, `relatorios/`,
  `interface/`, `dados/`) ficam em `urna_logica/`; `docs/` e `tests/` ficam na raiz do repositório.
- Estado do mapa: `(pos,P,L,k,e)` = posição, pistas coletadas, portas abertas, evidências da cadeia
  já visitadas e energia; o rótulo em texto segue a porta P15. Quádruplas como 17/11/10/7 são
  descobertos/visitados/expandidos/duplicados.
- "porta Pn" cita a linha Pn de Landing; "critério N" cita o critério N deste plano; "design §1 Pn"
  cita o princípio Pn do design.
- Ondas (tasks §2; AD-004): onda A = S1 a S3, em sequência; onda B, depois de S2, em quatro trilhas
  paralelas: S4 a S6 (T02 → T03 → T04), S7 e S8 (T05), S9 a S15 (T06) e S16 a S19 (T07);
  integração B = S20; onda C = S21 a S23 (T08), depois S24 (T09) em paralelo com S25 a S27 (T10),
  e por fim S28 a S30 (T11). O Incremento 2 (W1 a W3 do plano `interface-web`) é construído em
  paralelo com S9 a S19 e integra no `main` depois de S6, S7, S8 e S20 e antes de S21 (tasks §1; o
  critério 120 do plano `interface-web`). T13 (nota e registro de IAG) entra em toda fatia, e
  cada fatia diz no início de quais depende.

### S1: T00 - a suíte roda com o teste estrutural da regra de dependência (P1)

Onda A, antes de T01: `python3 -m unittest` sai com 0 porque já tem o teste estrutural, e `python3 -m urna_logica --ajuda` imprime o uso.

**Acceptance Criteria**

1. WHEN `python3 -m unittest tests.test_estrutura` roda THEN o teste SHALL achar `__init__.py` em `urna_logica/`, `estruturas/`, `algoritmos/`, `dominio/`, `interface/`, `interface/web/`, `relatorios/`, `dados/` e `tests/` (tasks §2 T00, design §2, RNF-01).
2. WHEN o teste estrutural lê com `ast` os `import` de cada `.py` de `urna_logica/` THEN SHALL reprovar toda importação que suba de camada na ordem `estruturas` < `algoritmos` < `dominio` < `relatorios` < `interface` < `__main__`: cada módulo importa só da própria camada e das de baixo (RNF-02, design §2, design §1 P1).
   - Caso forte: com o texto `from urna_logica.dominio import mapa` atribuído a `estruturas/fila.py`, o verificador dá 1 violação, citando o arquivo e o módulo.
   - Com o mesmo texto atribuído a `interface/cli.py`, dá 0.
3. WHEN o teste estrutural confere o nome de primeiro nível de cada importação THEN SHALL aceitar só os de `sys.stdlib_module_names` e `urna_logica`, e SHALL achar zero importações de `collections.deque`, `heapq` e `bisect` em `urna_logica/` (RNF-06, REQ-GER-10, tasks §0 regras 1 e 2).
   - `import numpy` → 1 violação; `from collections import deque` → 1 violação; `import json` → 0.
4. WHEN `python3 -m unittest` roda na raiz do repositório THEN SHALL sair com código 0 e o resumo "OK", com ao menos 1 teste rodado. No Python 3.14 uma suíte vazia sai com 5 (tasks §2 T00, RNF-04).
5. WHEN `python3 -m urna_logica --ajuda` roda THEN SHALL imprimir uma linha que começa com "uso: python3 -m urna_logica" e sair com 0 (RNF-03, design §11.4).
6. IF o primeiro argumento de `python3 -m urna_logica` é desconhecido (`xyz`) THEN o programa SHALL escrever "comando desconhecido: xyz" no stderr e sair com 2 (RNF-03, design §11.4, porta P20).
7. WHEN a fatia fecha THEN `docs/notas/T00.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar uma linha no formato do §14.4 (tasks §0 regras 4 e 5, REQ-IAG-01, REQ-IAG-02, RF12).
   - A seção da nota traz a regra de dependência, por que só a biblioteca padrão e onde está o teste estrutural.
   - A linha do registro traz ferramenta e data, objetivo, trecho aproveitado, alterações e como foi validado.

### S2: T01 - Fila, Pilha e ListaDupla próprias passam em T-FIL, T-PIL e T-LIS, com erros próprios (P1)

Resultado (onda A, depois de T00): `python3 -m unittest tests.test_fila tests.test_pilha tests.test_lista_dupla -v` lista T-FIL-01…06, T-PIL-01…03 e T-LIS-01…05 como `ok`, a suíte inteira termina em `OK` com mais de zero testes, e `docs/notas/T01.md` explica por que a lista é dupla.

**Acceptance Criteria**

8. WHEN uma `Fila()` é criada THEN a `Fila` SHALL responder `vazia()` = `True` e `tamanho()` = 0 (T-FIL-01; REQ-F2-01; REQ-TST-04 "vazia")
9. IF `desenfileirar()` ou `frente()` é chamado numa fila vazia THEN a `Fila` SHALL lançar `ErroEstruturaVazia` e ficar como estava, com `vazia()` = `True`, `tamanho()` = 0 e `inicio` = `fim` = `None`, e um `enfileirar(1)` seguinte deixa `frente()` = 1 (T-FIL-01; REQ-TST-04 "dequeue vazio"; REQ-F2-12; RNF-03; design §4.1)
10. WHEN `enfileirar(1)` é chamado numa fila nova THEN `frente()` SHALL devolver 1 sem remover (`tamanho()` = 1), o `desenfileirar()` seguinte SHALL devolver 1 e `vazia()` SHALL passar a `True` (T-FIL-02; REQ-TST-04 "um elemento")
11. WHEN 1, 2, 3, 4, 5 são enfileirados e depois desenfileirados THEN `tamanho()` SHALL valer 1, 2, 3, 4, 5 depois de cada `enfileirar`, e os cinco `desenfileirar()` SHALL devolver 1, 2, 3, 4, 5, com `tamanho()` 4, 3, 2, 1, 0 (T-FIL-03; REQ-F2-05; REQ-TST-04 "múltiplos enqueue/dequeue", "ordem FIFO")
12. WHEN `enfileirar(1)`, `enfileirar(2)`, `desenfileirar()`, `enfileirar(3)`, `desenfileirar()`, `desenfileirar()` são aplicados THEN os três `desenfileirar()` SHALL devolver 1, 2, 3, a fila SHALL ficar com `vazia()` = `True` e `inicio` = `fim` = `None`, e um `enfileirar(4)` seguinte SHALL deixar `frente()` = 4 com `tamanho()` 1 (T-FIL-04; design §4.1)
    - caso forte: a fila que não zera `fim` ao esvaziar pendura o 4 num nó velho e o perde.
13. WHEN `c = f.copia()` é feita numa fila 1, 2, 3 e `c` recebe `desenfileirar()` e `enfileirar(9)` THEN `f.iterar()` SHALL continuar 1, 2, 3 com `tamanho()` 3, `c.iterar()` SHALL dar 2, 3, 9, e um `f.enfileirar(7)` depois SHALL deixar `c.iterar()` em 2, 3, 9 (T-FIL-05)
14. WHEN `devolver_frente(1)` é chamado numa fila 2, 3 THEN os três `desenfileirar()` seguintes SHALL devolver 1, 2, 3 (T-FIL-06; DEC-05; AMB-05; design §6.2)
    - caso forte: devolver ao fim dá 2, 3, 1, o mesmo erro que T-F2-10 pega na Fase 2.
15. WHEN `devolver_frente(9)` é chamado numa fila vazia THEN `frente()` SHALL devolver 9 com `tamanho()` 1, `inicio is fim` e `fim.proximo is None`, e um `enfileirar(10)` seguinte SHALL fazer dois `desenfileirar()` devolverem 9 e 10 (T-FIL-06; design §4.1)
    - caso forte: pôr só `inicio` e esquecer `fim` faz o `enfileirar(10)` perder o 9.
16. WHEN `iterar()` percorre uma fila 1, 2, 3 THEN a `Fila` SHALL produzir 1, 2, 3, da frente para o fim, e manter `tamanho()` 3 (design §4.1 e §6.3; tasks §3)
17. WHILE a fila guarda n elementos, a `Fila` SHALL manter `inicio` = `None` ⇔ `fim` = `None` ⇔ n = 0, `fim.proximo` = `None` e exatamente n nós no encadeamento de `inicio` até `fim`, conferido depois de cada operação de T-FIL-03, T-FIL-04 e T-FIL-06 (design §4.1; design §1 P5)
18. IF `desempilhar()` ou `topo()` é chamado numa pilha nova THEN a `Pilha` SHALL lançar `ErroEstruturaVazia` e continuar com `vazia()` = `True` e `tamanho()` 0, e um `empilhar(1)` seguinte deixa `topo()` = 1 (T-PIL-01; REQ-TST-03 "vazia", "pop vazio"; REQ-F2-12; RNF-03)
19. WHEN `empilhar(7)` é chamado numa pilha nova THEN `topo()` SHALL devolver 7, o `desempilhar()` seguinte SHALL devolver 7 e `vazia()` SHALL passar a `True` (T-PIL-02; REQ-F2-02; REQ-TST-03 "um elemento")
    - caso forte: um atributo de instância chamado `topo` esconde o método `topo()` e a chamada quebra com `TypeError`.
20. WHEN 1, 2, 3, 4, 5 são empilhados THEN duas chamadas seguidas a `topo()` SHALL devolver 5 com `tamanho()` 5 nas duas, e cinco `desempilhar()` SHALL devolver 5, 4, 3, 2, 1 (T-PIL-03; REQ-F2-05; REQ-TST-03 "múltiplos push/pop", "topo")
21. WHEN `iterar()` percorre uma pilha com 1, 2, 3 empilhados THEN a `Pilha` SHALL produzir 3, 2, 1 (topo → base) sem remover, e um `desempilhar()` em `c = p.copia()` SHALL deixar `p.topo()` = 3 com `p.tamanho()` 3 (design §4.2; tasks §3)
22. WHEN 1000 elementos são empilhados THEN a `Pilha` SHALL aceitar todos, com `tamanho()` 1000 e sem erro, porque a capacidade 3 é regra da Fase 2 e não da estrutura (design §4.2 e §6.1)
23. WHEN uma lista vazia recebe `inserir_fim(2)`, `inserir_inicio(1)`, `inserir_fim(4)` e `inserir_apos(buscar(2), 3)` THEN `iterar()` SHALL dar 1, 2, 3, 4, `iterar_reverso()` 4, 3, 2, 1, `tamanho()` 4, `primeiro()` 1 e `ultimo()` 4 (T-LIS-01; REQ-F2-03; REQ-TST-05 "inserção e remoção no início/meio/fim")
    - `inserir_apos(buscar(4), 5)` → `ultimo()` = 5 e `iterar_reverso()` começa por 5; caso forte: inserir depois do último sem mover o fim deixa `ultimo()` em 4.
24. WHEN uma lista 1, 2, 3, 4, 5 recebe `remover_inicio()`, `remover_no(buscar(3))` e `remover_fim()` THEN as remoções SHALL devolver 1, 3 e 5, `tamanho()` SHALL valer 4, 3, 2 depois de cada uma, e a lista SHALL ficar 2, 4 (`iterar_reverso()` 4, 2) com `primeiro()` 2 e `ultimo()` 4 (T-LIS-02; REQ-TST-05 "inserção e remoção no início/meio/fim"; REQ-F2-13 "remoção do início/fim")
25. IF `remover_inicio()` ou `remover_fim()` é chamado numa lista vazia THEN a `ListaDupla` SHALL lançar `ErroEstruturaVazia` e continuar utilizável: um `inserir_fim(1)` seguinte dá `iterar()` = 1 e `tamanho()` 1 (T-LIS-03; REQ-TST-05 "lista vazia"; REQ-F2-12; RNF-03)
26. IF `buscar(x)` é chamado numa lista vazia, ou `buscar(9)` numa lista 1, 2, 3, THEN a `ListaDupla` SHALL devolver `None`, e numa lista nova `primeiro()` e `ultimo()` SHALL também devolver `None` (T-LIS-03; T-LIS-04; REQ-TST-05 "busca", "elemento inexistente")
27. IF `remover_no(n)` ou `inserir_apos(n, x)` recebe um nó `n` de outra lista, ou um nó já removido, THEN a `ListaDupla` SHALL lançar `ErroNoInvalido` e as duas listas SHALL manter ordem e tamanho (T-LIS-04; AD-002)
    - `l` = 1, 2, 3 e `m` = 1, 2: `l.remover_no(m.buscar(2))` → `ErroNoInvalido`, `l` continua 1, 2, 3 e `m` continua 1, 2 (caso forte: remover pelo valor tiraria o 2 de `l`); `n = l.buscar(2)` e `l.remover_no(n)` duas vezes → a segunda lança `ErroNoInvalido` e `tamanho()` fica 2.
28. WHEN uma lista com só o 7 recebe `remover_inicio()` THEN a `ListaDupla` SHALL devolver 7 e ficar com `primeiro()` = `ultimo()` = `None` e `tamanho()` 0, e o mesmo SHALL valer para `remover_fim()` noutra lista com só o 7 (T-LIS-05; REQ-F2-13 "um elemento")
29. WHEN `n = l.inserir_fim(5)` é chamado numa lista 4 THEN `inserir_fim` SHALL devolver o nó criado, `l.inserir_apos(n, 6)` SHALL deixar 4, 5, 6 e `l.remover_no(n)` SHALL devolver 5 e deixar 4, 6 (design §4.3; AD-002)
    - `inserir_inicio(x)` e `inserir_apos(no, x)` também devolvem o nó criado; `primeiro()`, `ultimo()` e as remoções devolvem o elemento, nunca o nó.
30. WHEN `c = l.copia()` é feita numa lista 1, 2, 3 e `c` recebe `remover_fim()` THEN `l.iterar()` SHALL continuar 1, 2, 3 e `l.iterar_reverso()` 3, 2, 1 (tasks §3, `copia`)
31. WHEN `ErroEstruturaVazia` e `ErroNoInvalido` são importadas de `urna_logica.estruturas.erros` THEN as duas SHALL ser subclasses de `Exception`, nenhuma subclasse da outra nem de `IndexError`, `KeyError` ou `ValueError`, e cada uma SHALL ter docstring que nomeia as operações que a lançam (tasks §2, entrega de T01; design §4.1 "erro próprio e documentado"; T-LIS-04; RNF-01)
32. WHEN, para cada semente 1…20, 200 operações sorteadas só com `Random(semente).random()` são aplicadas a uma `Fila`, a uma `Pilha` e a uma `ListaDupla` e, em paralelo, a um modelo com `list` escrito no teste THEN, depois de cada operação, o valor devolvido, `iterar()` e `tamanho()` (e `iterar_reverso()` na lista) SHALL coincidir com o modelo, e `desenfileirar`, `frente`, `desempilhar`, `topo`, `remover_inicio` e `remover_fim` SHALL lançar `ErroEstruturaVazia` exatamente quando o modelo está vazio (REQ-TST-03; REQ-TST-04; REQ-TST-05; DEC-21; RNF-04; propriedade própria do plano, fora de tasks.md)
    - operações sorteadas: `enfileirar`, `desenfileirar`, `frente`, `devolver_frente`; `empilhar`, `desempilhar`, `topo`; `inserir_inicio`, `inserir_fim`, `inserir_apos(buscar(x), y)`, `remover_inicio`, `remover_fim`, `remover_no(buscar(x))`, sempre com valores novos.
33. WHEN o teste varre com `ast` os módulos de `urna_logica/estruturas/` e de `urna_logica/algoritmos/` (este, a partir da fatia em que existir) THEN nenhum módulo dos dois pacotes SHALL usar `deque` como atributo (`collections.deque`) nem importar `queue`; a camada e as importações de `deque`, `heapq` e `bisect` ficam com o teste estrutural de T00 (critérios 2 e 3) (REQ-F2-04; RF05; design §1 P5 e §2; tasks §0 regra 2)
    - caso forte: `import collections` seguido de `collections.deque()` em `algoritmos/busca.py` reprova, embora o teste estrutural de T00 não pegue esse uso, porque o módulo importado é só `collections`.
34. WHEN `python3 -m unittest -v` roda ao fim de cada fatia de T01 e T05 THEN cada estrutura SHALL ter testes no próprio módulo (`tests.test_fila`, `tests.test_pilha`, `tests.test_lista_dupla`; nas fatias de T05, `tests.test_avl`, `tests.test_arvore_busca` e `tests.test_visitados`), cada um com ao menos 1 teste listado como `ok`; o código de saída e o resumo `OK` da suíte inteira ficam com o critério 4 (ep §13, Etapa 5; tasks §0 regra 4; CLAUDE.md, "Testes")
35. WHEN esta fatia termina THEN `docs/notas/T01.md` SHALL ter a seção "Para explicar na apresentação" com por que a lista é dupla (`remover_fim`, `inserir_inicio` e `inserir_fim` em O(1); na simples, `remover_fim` custa O(n) porque exige o predecessor; sentinelas sem caso especial de lista vazia), o custo de cada operação das três estruturas (design §12) e onde está o código, e `docs/uso_iag.md` SHALL ganhar a linha de T01, numerada e com as cinco colunas do EP §14.4 (ep §6.2; REQ-F2-06; REQ-IAG-01; tasks §0 regras 4 e 5; CLAUDE.md)

### S3: T13 - `python3 -m unittest tests.test_uso_iag` confere o registro de IAG e as notas de tarefa (P1)

Um teste lê `docs/uso_iag.md` e `docs/notas/` e falha quando falta coluna, linha da tarefa ou a seção de apresentação; entra logo depois de T01 (Onda A), e daí em diante cada fatia acrescenta a sua linha e a sua nota.

**Acceptance Criteria**

36. WHEN `tests/test_uso_iag.py` lê `docs/uso_iag.md` THEN a tabela SHALL ter as colunas "#", "Ferramenta e data", "Objetivo do prompt", "Trecho/ideia aproveitada", "Alterações feitas por você" e "Como foi validado", nessa ordem, e pelo menos 5 linhas de dados. (REQ-IAG-01; RF12; AMB-07; DEC-07; ep §14.4)
    - hoje o arquivo tem 3 linhas de dados; com as de T00, T01 e desta fatia passa de 5; caso forte: uma linha com 5 células em vez de 6 → o teste falha.
37. WHEN a tabela de `docs/uso_iag.md` é lida THEN a linha 1 SHALL citar "Codex, 06/12/2026" e `contexto-urna/`, e a linha 2 SHALL citar "Claude Code, 06/12/2026" e `outputs/contexto-final/`. (DEC-07; REQ-IAG-01; design §11.3)
38. WHEN uma fatia da tarefa T* é integrada THEN `docs/uso_iag.md` SHALL ter ao menos uma linha que cita T* e `docs/notas/T*.md` SHALL existir com a seção "## Para explicar na apresentação" e os itens "- Ideia:", "- Complexidade:" e "- Onde está:". (REQ-IAG-02; RF12; tasks §0 regras 4 e 5; CLAUDE.md)
    - o teste percorre `docs/notas/T*.md`: uma nota sem a seção, sem um dos três itens ou sem linha que a cite em `docs/uso_iag.md` falha; as notas de T00 e T01 passam ao formato nesta fatia.

### S4: T02 - S0 e S1 carregam e o replay recusa as rotas-armadilha com o texto exato (P1)

Onda B, trilha 1, depois de T01 (S2): `python3 -m unittest` mostra S0 e S1 carregados de `dados/`, os estados e as chaves de T-S0-01 e T-S1-01/02 e as rotas-armadilha recusadas no movimento indicado, com o texto de `tasks.md`.

**Acceptance Criteria**

39. WHEN `carregar_cenario("s0")` roda THEN SHALL devolver um mapa com estes valores (T-S0-01, DEC-23):
    - os vértices A, B, D e F;
    - as arestas A–B, B–D e B–F;
    - as portas `['AUT@BF']`;
    - o estado inicial `(A, ∅, ∅, 0, 4)`, com a chave `(0,0,0,0,4)`.
40. WHEN `carregar_cenario("s1")` roda THEN SHALL devolver um mapa com estes valores (T-S1-01, REQ-F3-02, REQ-GER-01, design §7.2):
    - A Central de Auditoria, B Arquivo Norte, C Arquivo Sul, D Unidade Leste (pista `AUT`), E Unidade Oeste (pista `SEQ`) e F Centro de Validação;
    - as arestas A–B, A–C, B–D, C–D, C–E, D–F e E–F;
    - as portas `['AUT@DF', 'AUT@EF']`;
    - o estado inicial `(A, ∅, ∅, 0, 6)`, com a chave `(0,0,0,0,6)`.
41. WHEN `carregar_cenario` recebe um id (`"s1"`), um caminho ou um dicionário THEN SHALL montar o mesmo mapa pelas três vias; o dicionário segue o formato da porta P7. O argumento opcional `energia_inicial` SHALL sobrepor o valor do arquivo (porta P8, T-S0-04, T-S1-07, T-S1-12).
    - `carregar_cenario("s1", energia_inicial=2)` → estado inicial `(A, ∅, ∅, 0, 2)`.
    - `energia_inicial=-1` → `ErroCenario("energia inicial inválida: -1")`.
42. IF o cenário é inválido THEN `carregar_cenario` SHALL lançar `ErroCenario`, com uma mensagem que cita o defeito, e não devolver mapa (T-GRA-01, T-GRA-02, REQ-TST-06, RNF-03, design §3.1).
    - A–B duas vezes, ou A–B e B–A → "aresta repetida: A-B".
    - A–A → "laço no vértice A".
    - Porta em A–D sem a aresta → "porta em aresta inexistente: A-D".
    - Aresta, porta, `requisitos_entrada`, `inicio` ou `destino` com Z, que não está em `vertices` → "id desconhecido: Z".
    - Dois vértices A → "vértice repetido: A".
    - Sem `destino` → "campo obrigatório ausente: destino".
43. WHEN `cenario_s0.json` e `cenario_s1.json` são lidos THEN cada vértice SHALL ter `x` e `y` inteiros, dentro da caixa 0 0 1200 800 e iguais aos de `.specs/features/interface-web/referencia/coordenadas/s0.json` e `coordenadas/s1.json` (formato `{"A": [x, y], ...}`). O mesmo cenário sem esses campos SHALL dar os mesmos estados e as mesmas chaves (AD-010, DEC-25).
    - S0: A (100, 300), B (600, 300), D (600, 500) e F (1100, 300); um vértice com `x` 1300 → `ErroCenario("coordenada fora da caixa: A")`.
44. WHEN o mapa é montado THEN SHALL ser um grafo não dirigido em lista de adjacência, com os vizinhos em ordem crescente de id (REQ-F3-01, REQ-F3-04, RF06, DEC-09, AMB-09, design §7.1).
    - S1: `vizinhos(A)` = [B, C]; `vizinhos(C)` = [A, D, E]; `vizinhos(F)` = [D, E].
45. WHEN `requisitos_entrada[v] = p` THEN a carga SHALL criar uma porta de requisito `p` em toda aresta incidente a `v`. O id é `<p>@<u><v>`, com os dois ids em ordem crescente (design §3.1, R3, DEC-01).
    - S1 `{F: AUT}` → `AUT@DF` e `AUT@EF`.
    - Caso forte: com a porta só em D–F, o critério 60 passaria a aceitar A-C-E-F.
46. WHEN `chave(s)` é calculada THEN SHALL ser a tupla `(indice(pos), mascara(P), mascara(L), k, e)` (REQ-F4-02, design §7.4, D15).
    - `indice` é a posição de `pos` na lista ordenada de vértices.
    - Cada máscara põe o bit 2^i no i-ésimo item em ordem crescente: o valor de pista, em P, e o id de porta, em L.
    - Caso forte: S0 `(D,{AUT},{AUT@BF},0,2)` → `(2,1,1,0,2)`. D tem índice 2, não 3.
    - S1 `(E,{SEQ},∅,0,2)` → `(4,2,0,0,2)`; S1 `(D,{AUT},{AUT@DF,AUT@EF},0,4)` → `(3,1,3,0,4)`.
47. WHEN `estado_da_chave(c)` recebe a chave de um estado THEN SHALL devolver esse mesmo estado (I4, design §7.4, REQ-F4-02).
    - S1 `(3,1,3,0,4)` → `(D,{AUT},{AUT@DF,AUT@EF},0,4)`; S0 `(2,1,1,0,2)` → `(D,{AUT},{AUT@BF},0,2)`.
48. WHEN `MOVER(B)` e depois `MOVER(D)` são jogados no estado inicial de S1 THEN `validar` SHALL aceitar os dois. `aplicar` SHALL produzir `(B, ∅, ∅, 0, 5)` e depois `(D,{AUT},{AUT@DF,AUT@EF},0,4)`: na chegada, a pista entra em P e as portas entram em L (T-S1-02, R2, REQ-F3-09, REQ-F3-10, REQ-TST-09).
49. IF `MOVER(F)` é pedido em A de S1 THEN `validar` SHALL devolver `(False, "sem conexão")`. O mesmo SHALL valer para `MOVER(Z)`, com um id fora do cenário. Uma ação `{"tipo": "PULAR"}` SHALL dar `(False, "ação desconhecida: PULAR")`. Nenhum dos três casos SHALL lançar exceção (T-S1-03, RNF-03, design §3.2, REQ-TST-09).
50. IF a pista está atrás da porta que a exige THEN `validar(inicial, MOVER(B))` SHALL devolver `(False, "porta AUT@AB fechada (requer AUT)")`, e o estado SHALL continuar `(A, ∅, ∅, 0, 3)`. R1 olha só o estado de origem (T-MAP-01, R1, AD-008).
    - Cenário em memória: aresta A–B, pista `AUT` em B, `requisitos_entrada {B: AUT}`, destino B e `E0 = 3`.
51. IF S1 começa com `E0 = 1` THEN `MOVER(B)` SHALL ser aceito, dando `(B, ∅, ∅, 0, 0)`. Em seguida, `MOVER(D)`, numa aresta sem porta, SHALL ser recusado com "energia insuficiente", e o estado SHALL continuar `(B, ∅, ∅, 0, 0)`: cada movimento custa 1 de energia, o recurso opcional que o EP sugere (T-MAP-02, R6, REQ-TST-09, DEC-08, AMB-08, SUG-07).
    - `validar_rota` com A-B-D e `E0 = 1` → `(False, 2, "energia insuficiente", (B,∅,∅,0,0))`.
    - O histórico intacto da `SessaoManual` nessa mesma recusa é conferido em T04 (critério 104).
52. IF a aresta tem porta fechada e falta energia ao mesmo tempo THEN `validar` SHALL relatar a porta. A conferência segue a ordem conexão, porta, energia (design §7.3 R1, REQ-TST-09).
    - S0 com `E0 = 3`, depois de A-B-A-B (estado `(B, ∅, ∅, 0, 0)`): `MOVER(F)` → "porta AUT@BF fechada (requer AUT)".
53. WHEN o jogador chega a E em S1 por A-C-E THEN o estado SHALL ser `(E,{SEQ},∅,0,4)`: `SEQ` entra em P e nenhuma porta abre, porque S1 não tem G (T-S1-08, DEC-01, AMB-01).
54. WHEN o vértice inicial tem pista THEN `estado_inicial` SHALL já trazer a pista em P e as portas que ela libera em L (R2, "também vale para o vértice inicial", REQ-F3-10).
    - Cenário em memória: aresta A–B, pista `AUT` em A, `requisitos_entrada {B: AUT}`, destino B, `E0 = 3`. Estado inicial: `(A,{AUT},{AUT@AB},0,3)`, e `MOVER(B)` é aceito.
55. WHEN o jogador chega a um vértice com mecanismo THEN L SHALL ganhar toda porta cujo requisito é esse mecanismo (R2, R5, DEC-03, AMB-03).
    - Cenário em memória: arestas A–B e A–H, porta `PAINEL` em A–B, mecanismo `PAINEL` em H, destino B, `E0 = 4`.
    - No estado inicial, `MOVER(B)` → "porta PAINEL@AB fechada (requer PAINEL)".
    - Depois de A-H-A, `MOVER(B)` é aceito, com `PAINEL@AB` em L e P vazio.
56. WHEN o jogador chega a `locais_cadeia[cadeia[k]]` com `k < len(cadeia)` THEN `k` SHALL subir 1; chegar a outro local da cadeia fora da vez SHALL deixar `k` igual (R2, design §10.4, REQ-F5-01).
    - Cenário em memória: arestas A–B, A–C e B–C; `cadeia ['E1','E2']`; `locais_cadeia {E1: B, E2: C}`; destino C; `E0 = 4`.
    - A-C → `k` 0 (C fora da vez); A-C-B → `k` 1; A-C-B-C → `k` 2, e o estado é objetivo.
57. WHEN `objetivo(s)` é consultado THEN SHALL valer só quando `pos = destino`, `requisitos_objetivo ⊆ P` e `k = len(cadeia)` (R7, REQ-GER-04).
    - S1 `(F,{AUT},{AUT@DF,AUT@EF},0,3)` → verdadeiro.
    - Cenário em memória: aresta A–F, `requisitos_objetivo [SEQ]` e nenhuma pista. Chegar a F → falso.
58. WHEN `aplicar(s, a)` roda THEN SHALL devolver `(novo_estado, registro)`, com `registro` igual a `s` e `s` intacto, e `desfazer(novo_estado, registro)` SHALL devolver `s`. Atribuir a um campo de `EstadoMapa` SHALL lançar `AttributeError` (design §1 P2, DEC-05, AMB-05, design §3.2).
59. WHEN `acoes_candidatas(s)` é pedida THEN SHALL devolver `{"tipo": "MOVER", "destino": v}` para cada vizinho de `pos`, em ordem crescente. `sucessores(fase, s)`, em `algoritmos/busca.py`, SHALL devolver só os pares `(acao, estado)` que `validar` aceita, na mesma ordem (design §3.2, design §1 P1, T-MAP-03).
    - S1 em A → candidatas B e C.
    - Sucessores: S0 `(B,∅,∅,0,3)` → A e D; S1 `(E,{SEQ},∅,0,4)` → só C; estado inicial do critério 50 → nenhum.
60. WHEN `validar_rota(fase, rota)` roda, com a rota em texto (`"A-B-F"`) ou em lista, THEN SHALL devolver `(ok, movimento, motivo, estado_final)` (T-S0-02, T-S1-04…07, REQ-F3-11 (a), REQ-F3-12).
    - Os movimentos são contados a partir de 1.
    - `estado_final` é o último estado alcançado.
    - S0 A-B-F → `(False, 2, "porta AUT@BF fechada (requer AUT)", (B,∅,∅,0,3))`.
    - S1 A-C-E-F → `(False, 3, "porta AUT@EF fechada (requer AUT)", (E,{SEQ},∅,0,4))`.
    - S1 A-B-D-F, A-C-D-F e A-B-D-B-D-F (5 movimentos) → `ok` verdadeiro, com `movimento` e `motivo` `None`.
    - S1 A-B → `(False, None, "rota termina fora do objetivo", (B,∅,∅,0,5))`.
    - S1 com `E0 = 2`, A-B-D-F → `(False, 3, "energia insuficiente", …)`.
61. IF a rota não começa em `inicio` THEN `validar_rota` SHALL recusar no movimento 0, com "rota não começa em A" (porta P13, R7, REQ-F3-12).
    - S0 B-D → `(False, 0, "rota não começa em A", …)`.
62. IF a rota continua depois do objetivo THEN `validar_rota` SHALL recusar no movimento seguinte ao que atingiu o objetivo, com "fase concluída" (porta P13, R7, AD-014, REQ-F3-12).
    - S1 A-B-D-F-D → `(False, 4, "fase concluída", …)`.
63. WHEN `validar_rota` recebe `exigir_objetivo=False` THEN SHALL aceitar uma rota válida que termina fora do objetivo (porta P13, R7, REQ-F3-12).
    - S1 A-B com `exigir_objetivo=False` → `(True, None, None, (B,∅,∅,0,5))`.
64. WHEN `aplicar(s, a, ao_evento=f)` aceita um movimento THEN `f` SHALL receber os eventos nesta ordem (AD-005, design §11.5, DEC-25):
    - primeiro `andar {de, para, energia}`;
    - depois `pista {id}`, só se a pista é nova;
    - depois `mecanismo {id}`, só se abriu porta;
    - depois um `porta {id}` por porta nova, em ordem crescente;
    - por último `cadeia {evidencia, k}`, se `k` subiu.
    - `desfazer(…, ao_evento=f)` SHALL emitir só um `andar` inverso. Refazer os eventos sobre o estado anterior SHALL dar o estado novo.
    - S1, `(B,∅,∅,0,5)` com `MOVER(D)` → `andar {de: B, para: D, energia: 4}`, `pista {id: AUT}`, `porta {id: AUT@DF}`, `porta {id: AUT@EF}`.
    - Voltar a D depois → só `andar`.
    - `desfazer` de B→D → `andar {de: D, para: B, energia: 5}`.
    - Sem observador, o estado produzido é o mesmo.
65. WHEN `rotulo(s)` e `formatar_chave(c)` são chamados THEN SHALL devolver o texto dos testes e das telas (porta P15, REQ-F3-09, REQ-F4-02):
    - o rótulo tem a forma `(pos,P[,L=…][,k<k>],e<e>)`;
    - `L=` só aparece quando L tem ao menos uma porta aberta por mecanismo e, então, lista todas as portas de L em ordem crescente;
    - `k` só aparece quando o cenário tem cadeia;
    - a chave sai sem espaços.
    - S1 `(D,{AUT},{AUT@DF,AUT@EF},0,4)` → "(D,{AUT},e4)"; estado inicial de S1 → "(A,∅,e6)".
    - Cenário do critério 55 depois de A-H → "(H,∅,L={PAINEL@AB},e3)".
    - S2 depois de A-H-A-B-D-B-A-H → "(H,{AUT},L={AUT@DF,AUT@FH,PAINEL@BD},e1)".
    - Cenário do critério 56 depois de A-C-B → "(B,∅,k1,e2)".
    - `formatar_chave((2,1,1,0,2))` → "(2,1,1,0,2)".
66. WHEN `validar` ou `validar_rota` recusa THEN o motivo SHALL ser `MENSAGENS[chave].format(...)`, com o catálogo de `dominio/mapa.py` (D18, AD-008, ep.txt §7, REQ-GER-04, RF11).
    - `MENSAGENS["abertura"]` SHALL ser igual, caractere a caractere, ao texto das linhas 357–360 de `ep.txt`.
    - Nesse texto, as quebras de linha do PDF dentro de uma frase viram espaço; são 3 frases.
    - Um teste percorre as recusas dos critérios 49–52 e 60–61 e confere que cada motivo sai de um modelo do catálogo.
67. WHEN o teste estático varre `dominio/mapa.py` e `algoritmos/busca.py` THEN SHALL achar zero ocorrências de `sorted(`, `.sort(`, `set(`, `frozenset(` e de literal ou compreensão de conjunto. A ordem vem da inserção ordenada, e as pistas e portas do estado são tuplas em ordem crescente (CLAUDE.md, tasks §0 regra 2, DEC-21).
68. WHEN a fatia fecha THEN `docs/notas/T02.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F3-01, REQ-F3-04, REQ-F3-11, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz:
    - o grafo não dirigido e por quê (DEC-09);
    - a lista de adjacência, com memória O(V+E) e vizinhos em O(grau);
    - as regras R1–R7;
    - a prova de que toda rota aceita passa por D antes de F;
    - a chave e as invariantes I1–I4;
    - onde cada coisa está no código.

### S5: T03 - `resolver` mostra BFS e DFS de S0 e S1 no terminal (P1)

Onda B, trilha 1, depois de S4: `python3 -m urna_logica resolver s0 bfs` imprime A-B-D-B-F, a ordem de visita e 10/10/9/1; `resolver s1 bfs`, A-B-D-F e 17/11/10/7; `resolver s1 dfs`, A-B-A-B-D-F e 16/16/15/5.

**Acceptance Criteria**

69. WHEN a BFS roda pelo `ProblemaGrafo` em G5, de A até E THEN a ordem de visita SHALL ser A, B, C, D, E e o caminho, A-C-E. G5 tem as arestas A–B, A–C, B–C, B–D e C–E e o vértice isolado Z (T-GRA-03, REQ-TST-07).
70. WHEN a DFS recursiva percorre G5 a partir de A, com destino Z THEN a ordem de visita SHALL ser A, B, C, E, D, com os pais B←A, C←B, E←C e D←B. Com destino E, o caminho SHALL ser A-B-C-E (T-GRA-04).
71. WHEN a `dfs_iterativa` passa pelas conferências do critério 70 THEN SHALL ser aprovada; ela usa a `Pilha` própria, marca ao desempilhar, empilha os sucessores em ordem reversa e tira o pai da entrada desempilhada (T-GRA-05, AD-007).
72. IF a versão que marca ao empilhar, escrita no teste, passa pelas conferências do critério 70 THEN o teste SHALL reprová-la, porque ela visita A, B, D, C, E (T-GRA-05, AD-007).
73. IF o destino é Z, isolado em G5 THEN BFS e DFS SHALL devolver `sucesso` falso depois de 5 visitas (A…E), sem laço infinito apesar do ciclo A-B-C (T-GRA-06, REQ-TST-06).
74. WHEN a BFS roda de A até F no grafo ponderado de T-GRA-07 THEN SHALL devolver A-B-F, com 2 arestas e custo 11, enquanto A-C-D-F custa 3. As arestas são A–B(1), B–F(10), A–C(1), C–D(1) e D–F(1) (T-GRA-07, REQ-F3-08, DEC-08, AMB-08).
75. WHEN BFS e DFS rodam no diamante dirigido A→B, A→C, B→D, C→D, com destino Z THEN a BFS SHALL visitar A, B, C, D e a DFS, A, B, D, C. Nas duas, D SHALL ser descoberto uma só vez, com pai B, e SHALL haver 1 duplicado. Com destino D, o caminho SHALL ser A-B-D (T-GRA-08).
76. WHEN a BFS exata roda em S0 (`E0 = 4`) THEN SHALL devolver A-B-D-B-F (T-S0-03, DEC-23), com:
    - descobertos 10, visitados 10, expandidos 9, duplicados 1;
    - `max_fronteira` 4;
    - ordem de visita `(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)`.
77. WHEN a DFS recursiva exata roda em S0 THEN SHALL devolver A-B-D-B-F (T-S0-03), com:
    - 10/10/9/1;
    - `prof_max` 4;
    - ordem de visita `(A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0) (D,{AUT},e2) (B,{AUT},e1) (A,{AUT},e0) (F,{AUT},e0)`, que é `A4 B3 A2 B1 A0 D0(AUT) D2(AUT) B1(AUT) A0(AUT) F0(AUT)`.
78. IF S0 começa com `E0 = 3` THEN BFS e DFS SHALL devolver `sucesso` falso, cada uma com 6 descobertos, 6 visitados e 0 duplicados (T-S0-04).
79. IF a BFS marca visitados só pela posição THEN SHALL devolver `sucesso` falso em S0 com `E0 = 4` e ainda devolver A-B-D-F em S1 (T-S0-05, DEC-23).
    - Essa versão é um adaptador de `Fase` escrito no teste, com `chave(s) = indice(pos)`.
    - O resultado prova que S0 discrimina esse erro e S1 não.
80. WHEN a BFS exata roda em S1 (`E0 = 6`) THEN SHALL devolver A-B-D-F (T-S1-09, DEC-11, AMB-11, RF07, RF10, REQ-F3-06), com:
    - descobertos 17, visitados 11, expandidos 10, duplicados 7;
    - `max_fronteira` 7;
    - ordem de visita `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)`;
    - `fronteira_final` com os 6 descobertos não visitados, na ordem da fila.
    - `fronteira_final`: `(C,{SEQ},e3) (A,∅,e2) (D,{AUT},e2) (E,{SEQ},e2) (A,{AUT},e2) (E,{AUT,SEQ},e2)`.
81. WHEN a DFS recursiva exata roda em S1 THEN SHALL devolver A-B-A-B-D-F, com 5 movimentos (T-S1-10), e com:
    - 16/16/15/5;
    - `prof_max` 6;
    - ordem de visita começando por `(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0)`.
82. WHEN a DFS iterativa roda em S0 e S1 THEN SHALL devolver a mesma rota e a mesma `ordem_visita` da recursiva (critérios 77 e 81). Seu `max_fronteira` SHALL ser o maior tamanho da pilha (AD-007, design §7.6, §7.8, REQ-F3-05).
83. WHEN a força bruta sem visitados, escrita no teste, enumera S1 até 6 movimentos THEN SHALL achar 13 rotas, encerrando cada uma no primeiro alcance do objetivo, com as mínimas A-B-D-F e A-C-D-F. A BFS SHALL devolver uma delas, com 3 movimentos (T-S1-11).
    - Caso forte: sem encerrar no objetivo, a contagem dá 17, e o teste com 13 reprova essa força bruta.
84. WHEN BFS, DFS recursiva e DFS iterativa rodam em S1 com `E0` de 3 a 8 THEN `validar_rota` SHALL aceitar cada rota devolvida, e com `E0 = 3` a DFS SHALL devolver A-B-D-F (T-S1-12, T-S1-07, REQ-F3-12).
85. IF S1 é resolvido com `E0 = 2` THEN BFS, DFS recursiva e DFS iterativa SHALL devolver `sucesso` falso (T-S1-12, T-S1-07, REQ-F3-12).
86. IF o cenário do critério 50 é resolvido THEN BFS, DFS recursiva e DFS iterativa SHALL devolver `sucesso` falso, com 1 visitado (T-MAP-01).
87. WHEN qualquer busca roda THEN SHALL (DEC-18, design §7.5, §7.6):
    - testar o objetivo ao retirar o estado da fila (BFS) ou ao entrar na chamada (DFS);
    - marcar o estado no índice na descoberta;
    - registrar como ordem de visita a ordem dos testes de objetivo.
    - Caso forte: a BFS com teste na descoberta, escrita no teste, dá 11 descobertos em S1 e reprova o critério 80.
88. WHEN a BFS ou a DFS iterativa guarda a fronteira THEN SHALL usar a `Fila` ou a `Pilha` de `estruturas/`. Toda decisão de "já visto" SHALL passar pelo `Visitados` recebido (REQ-F3-05, RNF-02, tasks §0 regra 2).
    - Com um `VisitadosLista` espião, a BFS exata de S1 o consulta uma vez para cada um dos 23 sucessores gerados: 16 novos e 7 duplicados.
    - O teste estático do critério 67 vale também para `algoritmos/visitados.py`.
89. WHEN `bfs`, `dfs` ou `dfs_iterativa` termina THEN o resultado SHALL trazer os campos abaixo. As três recebem `(fase, politica="exata", visitados=None, ao_evento=None)` (tasks §3, design §7.5, RF07, portas P17 e P19):
    - `sucesso`;
    - `rota`: `ListaDupla` de estados, montada com `inserir_inicio` seguindo os pais;
    - `acoes` e `metricas`;
    - `ordem_visita` e `ordem_descoberta`: listas de chaves;
    - `arvore`: lista de `NoBusca` indexada por `id`;
    - `fronteira_final`.
90. WHEN uma busca termina THEN `metricas` SHALL trazer os 12 nomes do tasks §3 (RF10, REQ-MET-01, DEC-11, design §7.8):
    - `prof_max` SHALL ser `None` na BFS, e `max_fronteira`, `None` na DFS recursiva;
    - `altura_avl`, `rotacoes` e `rotacoes_primitivas` SHALL vir de `visitados.metricas_indice()`; com `VisitadosLista`, são 0, `{LL: 0, RR: 0, LR: 0, RL: 0}` e 0;
    - `tempo_ms` SHALL ser um número ≥ 0.
    - BFS exata: S0 tem `comprimento` 4 e `energia_gasta` 4; S1, 3 e 3. Sem solução, os dois são `None`.
91. WHEN `medir(busca, fase, r=5, relogio=...)` roda THEN SHALL devolver a mediana dos r tempos, em ms, calculada sem `sorted` (design §7.8, REQ-F3-07).
    - Relógio falso com durações de 5, 1, 9, 3 e 7 ms → 5.0.
92. WHEN a busca descobre um estado THEN `arvore` SHALL ganhar um `NoBusca(id, chave, chave_pai, pai, acao, profundidade, ordem_descoberta, ordem_visita, estado)` (design §3.1, §7.7, REQ-F5-09):
    - `id` começa em 0, na ordem de descoberta;
    - `ordem_descoberta = id + 1`;
    - `ordem_visita` começa em 1, ou é `None` para estado não visitado;
    - uma chave repetida SHALL conservar o primeiro pai.
    - BFS exata de S1: o nó 4 tem chave `(3,1,3,0,4)`, `pai` 1, ação `MOVER D`, profundidade 2 e `ordem_visita` 5.
    - BFS exata de S0: o pai de `(D,{AUT},e0)` é `(B,∅,e1)`, não `(B,{AUT},e1)`.
93. WHEN a árvore da BFS exata de S0 é impressa THEN SHALL sair em pré-ordem, um nó por linha, com 2 espaços por nível, em 10 linhas. A contagem por nível SHALL ser 1, 1, 2, 2, 4 (design §7.7 (a)(b), REQ-F5-09).
    - As linhas, em ordem: `(A,∅,e4)`, `  (B,∅,e3)`, `    (A,∅,e2)`, `      (B,∅,e1)`, `        (A,∅,e0)`, `        (D,{AUT},e0)`, `    (D,{AUT},e2)`, `      (B,{AUT},e1)`, `        (A,{AUT},e0)`, `        (F,{AUT},e0)`.
94. WHEN `arvore_sem_visitados(fase, profundidade)` conta os nós por nível THEN SHALL tratar os estados-objetivo como folhas e dar (design §7.7 (c), REQ-F5-10):
    - 1, 1, 2, 2, 5 em S0, até a profundidade 4;
    - 1, 2, 5, 11, 23, 52, 105 em S1, até a profundidade 6.
    - Caso forte: as folhas-objetivo de S1 são 2 no nível 3 e 11 no nível 5, que são as 13 rotas do critério 83. Expandindo os objetivos, o nível 6 daria 151.
95. WHEN `alcancaveis(fase, expandir_objetivo=True)` roda THEN SHALL devolver os estados alcançáveis na ordem de descoberta e o número de configurações `(pos, P, L, k)` (design §7.4, D16, REQ-F5-06):
    - S0: 10 estados e 6 configurações;
    - S1: 37 estados e 18 configurações.
    - Nos 37 estados de S1, I1–I4 SHALL valer. As 37 chaves SHALL ser distintas e desfeitas por `estado_da_chave`, e os 37 rótulos SHALL ser distintos.
96. WHEN a busca recebe `ao_evento` THEN SHALL emitir primeiro `descobrir {no: 0, pai: None, acao: None, chave, profundidade: 0}`. Depois, por nó visitado (AD-005, design §11.5, DEC-25):
    - `visitar {no}`;
    - em seguida, `objetivo {no}`, ou `expandir {no}` com um `descobrir` ou um `duplicado {chave, de}` por sucessor.
    - O número de eventos de cada tipo SHALL ser igual à métrica correspondente. Os `visitar` SHALL seguir `ordem_visita`, e os `pai` SHALL refazer `arvore`. Sem observador, o resultado SHALL ser o mesmo.
    - BFS exata de S1: 17 `descobrir`, 11 `visitar`, 10 `expandir`, 7 `duplicado` e 1 `objetivo`.
    - Depois dos 19 primeiros eventos: 8 descobertos, 5 visitados, 4 expandidos e 2 duplicados.
97. WHEN o código da DFS recursiva é lido THEN SHALL trazer os comentários "caso-base: sucesso", "chamada recursiva", "propaga o sucesso" e "caso-base: falha". Um teste com `inspect.getsource` os procura (REQ-F5-08, design §7.6).
98. WHEN `Visitados` é usado THEN SHALL oferecer (tasks §3, D14, RF08, DEC-04):
    - `contem(chave) -> bool`;
    - `adicionar(chave, no) -> bool`, que devolve `False` e mantém o primeiro nó quando a chave já está;
    - `dominado(chave) -> bool`;
    - `tamanho()`, `obter(chave)` e `metricas_indice()`.
    - `VisitadosLista` SHALL implementá-los com busca linear.
    - Depois de `adicionar((3,1,0,0,6), n1)`, `dominado` dá: `(3,1,0,0,5)` → verdadeiro; `(3,1,0,0,6)` → verdadeiro; `(3,1,0,0,7)` → falso; `(3,2,0,0,0)` → falso.
    - `adicionar((3,1,0,0,6), n2)` → falso, e `obter((3,1,0,0,6))` continua `n1`.
99. WHEN o usuário roda `python3 -m urna_logica resolver s0 bfs` THEN a saída SHALL conter "rota: A-B-D-B-F", a ordem de visita do critério 76 e "descobertos 10", "visitados 10", "expandidos 9" e "duplicados 1". O processo SHALL sair com 0 (tasks §1, design §7.9, DEC-06).
    - `resolver s1 bfs` → "rota: A-B-D-F", "descobertos 17", "visitados 11", "expandidos 10", "duplicados 7" e "max_fronteira 7".
    - `resolver s1 dfs` → "rota: A-B-A-B-D-F", 16/16/15/5 e "prof_max 6".
    - `resolver s1 dfs_iterativa` → "rota: A-B-A-B-D-F".
    - `--arvore` acrescenta, em S0, as 10 linhas do critério 93 e "nós por nível: 1 1 2 2 4".
100. IF `resolver` recebe cenário, algoritmo ou política fora dos aceitos THEN SHALL escrever a mensagem no stderr e sair com 2; o mesmo vale quando faltam argumentos (RNF-03):
     - "cenário desconhecido: s9 (aceitos: s0, s1)" em S5; a lista dos aceitos segue a ordem fixa s0, s1, s2, s3, custodia e traz só os cenários cujo arquivo já existe em `dados/`, e o teste monta a lista esperada pela mesma regra, para continuar valendo quando S18, S21 e S26 acrescentam `custodia`, `s2` e `s3`;
     - "algoritmo desconhecido: xyz (aceitos: bfs, dfs, dfs_iterativa)";
     - "política desconhecida: abc (aceitas: exata)";
     - o uso, quando faltam argumentos.
     - Para um resultado sem solução (T-S0-04), o texto que `resolver` imprime SHALL trazer "rota: sem solução".
101. WHEN a fatia fecha THEN `docs/notas/T03.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F3-07, REQ-F3-08, REQ-GER-07, REQ-F5-08, REQ-F5-10, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz:
     - BFS × DFS em S0 e S1: ordem, visitados e tempo;
     - as condições (i)–(iv) em que a BFS dá o menor número de arestas, e o contraexemplo de T-GRA-07;
     - por que a BFS foi escolhida para o desafio do mapa;
     - o caso-base e o retorno da DFS;
     - o crescimento da árvore sem visitados, e por que a busca para na primeira solução;
     - onde está cada função.

### S6: T04 - S0 e S1 jogáveis no terminal, com desfazer e selos em memória (P1)

Onda B, trilha 1, depois de S5; fecha o Incremento 1: em `python3 -m urna_logica --texto`, na Fase 3 com S0, o jogador joga B (ACEITO), F (BLOQUEADO, "porta AUT@BF fechada (requer AUT)"), D, B e F (OBJETIVO), usa `desfazer`, `reiniciar` e `estado`, e faz o mesmo em S1.

**Acceptance Criteria**

102. WHEN `Progresso()` é criado THEN `selos` SHALL ser `[]`, e `conceder(i)` SHALL devolver `True` e inserir `i` em ordem crescente na primeira vez e devolver `False` nas seguintes (AD-006, REQ-GER-11, REQ-GER-12).
     - `conceder(3)` → `True` e `[3]`; `conceder(1)` → `[1, 3]`.
     - `conceder(3)` de novo → `False`, e os selos continuam `[1, 3]`.
103. IF `conceder(i)` recebe `i` fora de 1–5 THEN o `Progresso` SHALL lançar `ValueError` (AD-006, REQ-GER-11).
     - `conceder(6)` e `conceder(0)` → `ValueError`.
104. IF o jogador tenta uma jogada inválida THEN `SessaoManual.jogar` SHALL devolver `Resposta("BLOQUEADO", motivo, None)` e deixar estado, histórico e trilha como estavam (T-SES-01, RF11, REQ-GER-04, REQ-TST-09).
     - S0 depois de B (`(B,∅,∅,0,3)`): `MOVER(F)` → BLOQUEADO "porta AUT@BF fechada (requer AUT)", com 1 registro no histórico e a trilha [B].
     - Cenário do critério 50: `MOVER(B)` → BLOQUEADO, com o histórico vazio.
     - S1 com `E0 = 1`: B é aceito; D → BLOQUEADO "energia insuficiente", com o estado `(A,∅,∅,0,1)` no histórico.
105. WHEN o jogador faz três movimentos aceitos e depois três `desfazer` THEN a sessão SHALL voltar ao estado inicial, com histórico e trilha vazios. Cada `desfazer` SHALL tirar o último passo da trilha com `remover_fim` (T-SES-02, REQ-GER-06, DEC-05).
     - S1: B, A, C e três `desfazer` → `(A, ∅, ∅, 0, 6)`. `remover_fim` devolve C, depois A, depois B.
106. IF o jogador pede `desfazer` com o histórico vazio THEN a sessão SHALL devolver `Resposta("BLOQUEADO", "nada a desfazer", None)`, sem lançar exceção e sem mudar nada (T-SES-03, RNF-03).
107. WHEN o jogador pede `reiniciar` THEN a sessão SHALL voltar ao estado inicial da fase, com histórico e trilha vazios, sem tocar outras sessões nem os selos (T-SES-04, REQ-GER-05, RF02).
     - Montagem: um `Progresso` com selos [1, 2], uma sessão de S0 com B e D e outra sessão de S1 com B.
     - `reiniciar` na primeira → `(A, ∅, ∅, 0, 4)`.
     - A sessão de S1 continua em `(B, ∅, ∅, 0, 5)`, e os selos continuam [1, 2].
108. WHEN o jogador chega a F com `AUT` em S1 (B, D, F) THEN `jogar` SHALL devolver `Resposta("OBJETIVO", None, None)`, e `concluida` SHALL ficar verdadeira (T-SES-05, REQ-GER-04, R7).
109. WHILE a fase está concluída, WHEN o jogador tenta mover ou `desfazer` THEN a sessão SHALL devolver BLOQUEADO "fase concluída", sem mudar estado, histórico nem trilha. `reiniciar` e `estado` SHALL continuar valendo, e nenhum selo SHALL ser retirado (T-SES-05, AD-014).
110. WHEN a sessão é criada THEN `historico` SHALL ser uma `Pilha` cujo registro, no mapa, é o estado anterior. `trilha` SHALL ser uma `ListaDupla` com o destino de cada movimento aceito, sem o vértice inicial (REQ-GER-06, DEC-05, design §3.2).
111. IF `aplicar` da fase devolve o registro `None` para uma jogada aceita THEN `SessaoManual.jogar` SHALL devolver ACEITO sem empilhar nada, com `historico.tamanho()` igual ao de antes (design §3.2, §5.7, DEC-05, AD-002)
     - Fase de teste, escrita no teste, com a ação `{"tipo": "MARCAR"}` aceita e `aplicar` devolvendo `(estado, None)`: `jogar(MARCAR)` → ACEITO e `historico.tamanho()` 0; o `desfazer` seguinte → BLOQUEADO "nada a desfazer".
     - Caso forte: uma sessão que empilha `None` faz o `desfazer` seguinte chamar `fase.desfazer(s, None)`, e o teste pega a chamada.
     - A Fase 1 (S13) devolve `None` nas escolhas, em `VALIDAR` e em `COMPARAR_ALGORITMOS`, e conta com esta regra.
112. WHEN `saidas()` é pedida THEN SHALL devolver `(acao, ok, motivo)` para cada ação candidata, na ordem de `acoes_candidatas`, com `ok` e `motivo` vindos de `validar`. Com a fase concluída, cada saída SHALL ser `(acao, False, "fase concluída")` (RF02, design §11.2, §11.4).
     - S0 em `(B,∅,∅,0,3)` → A livre, D livre, F `(False, "porta AUT@BF fechada (requer AUT)")`.
113. WHEN `jogar` devolve OBJETIVO THEN a sessão SHALL chamar `fase.selo(sessao)` (AD-006, REQ-GER-12, design §9):
     - se vier um número e houver `Progresso`, SHALL chamar `conceder`;
     - SHALL emitir `selo {i}` só quando o selo é novo;
     - no mapa, `selo` SHALL devolver `None` em S0 e S1.
     - S1 até F → os selos continuam `[]`, e não sai evento `selo`.
114. WHEN `jogar`, `desfazer` ou `reiniciar` roda THEN a sessão SHALL chamar `ao_registrar(acao, resultado)`, se ele existir. Para os dois comandos, a ação é `{"tipo": "DESFAZER"}` ou `{"tipo": "REINICIAR"}`. A sessão SHALL também passar o `ao_evento` de `jogar` e de `desfazer` para `aplicar` e `desfazer` da fase (AD-005, AD-006, REQ-GER-06, DEC-25).
     - S1 com B, `desfazer` e `reiniciar` → 3 chamadas: (`MOVER B`, ACEITO), (`DESFAZER`, ACEITO) e (`REINICIAR`, ACEITO).
115. WHEN a sessão manual percorre o fecho jogável THEN as jogadas que ela aceita SHALL ser as de `sucessores`, com os mesmos estados. Nos estados-objetivo, toda jogada SHALL receber "fase concluída" (T-INT-01, REQ-TST-10, design §1 P1, D16).
     - O fecho jogável são os estados alcançados jogando desde o início, sem expandir estados-objetivo.
     - Em cada estado, a sessão testa todas as ações candidatas e um `MOVER` para cada vértice do cenário.
     - S0: 10 estados; S1: 37 estados. O S2 entra no critério 334.
116. WHEN `python3 -m urna_logica --texto` lê o roteiro do teste THEN a saída SHALL mostrar, nesta ordem, ACEITO, "BLOQUEADO: porta AUT@BF fechada (requer AUT)", ACEITO, ACEITO e OBJETIVO, e o processo SHALL sair com 0; o roteiro, pela entrada padrão, é `3`, `s0`, `B`, `F`, `D`, `B`, `F`, `voltar`, `0` (tasks §1, RF02, RF11, REQ-GER-09).
     - A jogada aceita o id do vértice em qualquer caixa (`b`) e também `mover B`.
     - Os comandos da fase são `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`.
     - `pular` → "comando desconhecido: pular".
     - Opção `9` no menu → "opção inválida: escolha 3 ou 0" (a mensagem lista as opções que o menu tiver, em ordem crescente, e o teste a monta pela mesma regra, para continuar valendo quando S14, S19 e S24 acrescentam as opções 1, 2 e 4).
117. IF a entrada padrão acaba (EOF) com `python3 -m urna_logica --texto` aberto THEN o processo SHALL sair com 0 (tasks §1, RF02, RF11, REQ-GER-09).
118. WHEN `interface/telas.py` desenha a tela da Fase 3 THEN SHALL mostrar (design §11.2, RF02, REQ-GER-09):
     - o sobretítulo "FASE 3 · O MAPA DAS SEÇÕES";
     - os selos `[1 ][2 ][3 ][4 ][5 ]`, com ✓ nos ganhos;
     - o desenho ASCII do cenário;
     - posição, pistas, portas liberadas e energia ("3 de 4");
     - a trilha a partir do inicial (`A → B`);
     - as saídas, com o motivo das fechadas ("F: porta AUT@BF fechada (requer AUT)");
     - o resultado da última jogada.
     - Ao entrar na fase, a tela mostra a abertura de `MENSAGENS["abertura"]`.
     - `ajuda` mostra os comandos e os textos de recusa de `MENSAGENS`, de `mapa.py` e de `sessao.py`.
119. WHEN o teste estático varre os quatro módulos da sessão e da CLI THEN SHALL achar zero `sorted(`, `.sort(`, `set(`, `frozenset(` e literal ou compreensão de conjunto. Os módulos são `dominio/sessao.py`, `dominio/progresso.py`, `interface/cli.py` e `interface/telas.py` (CLAUDE.md, tasks §0 regra 2, RNF-02).
120. WHEN a fatia fecha THEN `docs/notas/T04.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-GER-06, REQ-TST-10, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz:
     - a pilha do desfazer, com O(1) por operação (DEC-05);
     - a trilha na `ListaDupla` e o `remover_fim`;
     - por que o modo manual e o solver usam as mesmas regras (T-INT-01);
     - onde está cada parte.

### S7: T05 - a AVL de `[10,20,30,40,50,25]` gira RR(10), RR(30), RL(20), termina em `30(20(10,25),40(—,50))` e entrega cada passo ao observador (P1)

Resultado (onda B, trilha 2, depois de T01; corre junto com T02 → T03, T06 e T07): `python3 -m unittest tests.test_avl -v` lista T-AVL-01…07 e a parte de árvore de T-AVL-10 como `ok`, e uma `AVL(ao_evento=f)` entrega a `f`, a cada rotação, o retrato da árvore antes dela e o caso na chave do nó.

**Acceptance Criteria**

121. WHEN uma `AVL()` é criada THEN a `AVL` SHALL ter `altura()` 0, `tamanho()` 0, `em_ordem()` `[]`, `teto(1)` `None`, `desenhar()` `''`, `rotacoes` `{'LL': 0, 'RR': 0, 'LR': 0, 'RL': 0}` e `rotacoes_primitivas` 0 (design §4.4 "nulo = 0"; DEC-22; AD-002)
     - caso forte: `rotacoes` sem as quatro chaves desde o início dá `KeyError` quando T-S1-13 lê `RL`.
122. WHEN 30, 20, 10 são inseridos THEN a `AVL` SHALL fazer 1 rotação LL na chave 30 (evento `rotacao` com `no` 30) e ficar com raiz 20, `em_ordem()` `[10, 20, 30]`, `altura()` 2, `rotacoes` `{'LL': 1, 'RR': 0, 'LR': 0, 'RL': 0}` e `rotacoes_primitivas` 1 (T-AVL-01; REQ-F4-04 "simples à direita"; DEC-22)
123. WHEN 10, 20, 30 são inseridos THEN a `AVL` SHALL fazer 1 rotação RR na chave 10 e ficar com raiz 20, `altura()` 2, `rotacoes` `{'LL': 0, 'RR': 1, 'LR': 0, 'RL': 0}` e `rotacoes_primitivas` 1 (T-AVL-02; REQ-F4-04 "simples à esquerda"; DEC-22)
124. WHEN 30, 10, 20 são inseridos THEN a `AVL` SHALL fazer a rotação dupla LR na chave 30 e ficar com raiz 20, `altura()` 2, `rotacoes` `{'LL': 0, 'RR': 0, 'LR': 1, 'RL': 0}` e `rotacoes_primitivas` 2 (T-AVL-03; REQ-F4-04 "duplas"; DEC-22)
125. WHEN 10, 30, 20 são inseridos THEN a `AVL` SHALL fazer a rotação dupla RL na chave 10 e ficar com raiz 20, `altura()` 2, `rotacoes` `{'LL': 0, 'RR': 0, 'LR': 0, 'RL': 1}` e `rotacoes_primitivas` 2 (T-AVL-04; REQ-F4-04; DEC-22)
126. WHEN 10, 20, 30, 40, 50, 25 são inseridos THEN a `AVL` SHALL fazer RR na chave 10, RR na chave 30 e RL na chave 20, nesta ordem, e terminar com a forma `30(20(10,25),40(—,50))`, `altura()` 3, `tamanho()` 6, `rotacoes` `{'LL': 0, 'RR': 2, 'LR': 0, 'RL': 1}` e `rotacoes_primitivas` 4 (T-AVL-05; REQ-F4-04; DEC-22)
127. WHEN `desenhar()` é chamado na árvore de T-AVL-05 THEN o texto SHALL trazer um nó por linha, em pré-ordem, com 4 espaços por nível, cada nó como `chave (h H, fb F)` e `—` na vaga vazia que tem irmão (T-AVL-05 "`desenhar()` mostra h e fb de cada nó"; REQ-F4-05; design §4.4; AD-002)
     - texto exato: `'30 (h 3, fb 0)\n    20 (h 2, fb 0)\n        10 (h 1, fb 0)\n        25 (h 1, fb 0)\n    40 (h 2, fb −1)\n        —\n        50 (h 1, fb 0)'`; fb positivo com `+` e negativo com `−` (U+2212), como em T-AVL-03/04 e T-F4-09.
128. WHEN `desenhar(nos)` recebe o retrato do `desbalanceado` da RL na chave 20 de T-AVL-05 THEN o texto SHALL mostrar a árvore antes da rotação, no mesmo formato de `desenhar()` (ep §8.3; REQ-F4-05; REQ-F4-09; AD-005)
     - texto exato: `'20 (h 4, fb −2)\n    10 (h 1, fb 0)\n    40 (h 3, fb +1)\n        30 (h 2, fb +1)\n            25 (h 1, fb 0)\n            —\n        50 (h 1, fb 0)'`.
129. WHEN `buscar(25)` é chamado na árvore de T-AVL-05, com cada chave inserida com um valor próprio, THEN a `AVL` SHALL devolver `(valor de 25, 3)`, contando como passos os nós comparados 30, 20 e 25 (T-AVL-06; REQ-F4-03; REQ-TST-08 "busca existente/inexistente")
     - caso forte: contar arestas dá 2.
130. IF `buscar(35)` é chamado na mesma árvore THEN a `AVL` SHALL devolver `(None, 2)`, depois de comparar 30 e 40 (T-AVL-06; REQ-F4-03; REQ-TST-08 "busca existente/inexistente")
131. WHEN `teto` é consultado na mesma árvore THEN a `AVL` SHALL devolver `teto(35)` = 40, `teto(25)` = 25, `teto(5)` = 10 e `teto(51)` = `None` (T-AVL-06; design §4.4 "menor chave ≥ dada")
     - caso forte: um `teto` estritamente maior acerta 35 e 51 e erra 25.
132. IF a chave 25 é inserida de novo, com outro valor, THEN `inserir` SHALL devolver `False`, e `tamanho()` 6, `altura()` 3, `rotacoes` `{'LL': 0, 'RR': 2, 'LR': 0, 'RL': 1}`, `rotacoes_primitivas` 4 e o valor de `buscar(25)` SHALL continuar os de antes (T-AVL-07; REQ-TST-08 "chave duplicada"; design §4.4)
133. WHEN a chave 7 é inserida com valor `None` THEN `contem(7)` SHALL ser `True`, `contem(8)` `False` e `buscar(7)` SHALL devolver `(None, 1)` (design §7.6, que guarda chave sem valor; AD-002)
     - caso forte: `contem` deduzido do valor de `buscar` responde `False` para o 7.
134. WHEN `(3,1,0,0,4)` e `(3,0,0,0,4)` são inseridas THEN as duas inserções SHALL devolver `True` e `tamanho()` SHALL ser 2, porque são a mesma posição 3 com máscaras de pista diferentes (T-AVL-10; REQ-F4-02; REQ-TST-08 "mesma posição com pistas diferentes")
135. IF `(3,1,0,0,4)` é inserida de novo THEN `inserir` SHALL devolver `False` e `tamanho()` SHALL continuar 2 (T-AVL-10; REQ-TST-08 "chave duplicada")
136. WHEN `(3,1,0,0,6)` também é inserida THEN `teto((3,1,0,0,5))` SHALL devolver `(3,1,0,0,6)` (T-AVL-10; design §8.2)
137. WHEN uma `AVL(ao_evento=f)` recebe 10, 20 e 30 THEN `f` SHALL receber, nesta ordem, eventos dos tipos `inserir`, `arvore`, `inserir`, `arvore`, `inserir`, `desbalanceado`, `rotacao`, `arvore`, cada um um `dict` com o tipo em `t`, e o `inserir` do 10 SHALL trazer `caminho` `[]` (design §11.5; tasks §3, Eventos; AD-005)
138. WHEN uma `AVL(ao_evento=f)` recebe 10, 20, 30, 40, 50, 25 THEN `f` SHALL receber três `rotacao`, `{t: 'rotacao', caso: 'RR', no: 10}`, `{t: 'rotacao', caso: 'RR', no: 30}` e `{t: 'rotacao', caso: 'RL', no: 20}`, nesta ordem, cada uma logo depois de um `desbalanceado` no mesmo nó com `fb` −2, e o `inserir` da chave 25 SHALL trazer `caminho` `[20, 40, 30]` (T-AVL-05; design §11.5; AD-005; espelho de T-WEB-04)
139. IF a chave 20 é inserida de novo numa `AVL(ao_evento=f)` com 10, 20, 30 THEN `f` SHALL receber só `{t: 'inserir', chave: 20, caminho: [20]}` e `{t: 'repetida', chave: 20}`, sem `arvore` (T-AVL-07; design §11.5; AD-005)
140. WHEN 10, 20, 30 são inseridos THEN `retrato()` e o `nos` do último `arvore` SHALL ser `[{chave: 20, h: 2, fb: 0, esq: 10, dir: 30}, {chave: 10, h: 1, fb: 0, esq: None, dir: None}, {chave: 30, h: 1, fb: 0, esq: None, dir: None}]` (design §11.5; AD-005; AD-002)
141. WHEN 30, 10, 20 são inseridos com observador THEN o `nos` do `desbalanceado` na chave 30 SHALL dar fb(30) = +2 e fb(10) = −1 (T-AVL-03; REQ-F4-05; AD-005)
142. WHEN 10, 30, 20 são inseridos com observador THEN o `nos` do `desbalanceado` na chave 10 SHALL dar fb(10) = −2 e fb(30) = +1 (T-AVL-04; REQ-F4-05; AD-005)
143. WHEN 50 entra numa `AVL(ao_evento=f)` que já tem 10, 20, 30, 40 THEN o `nos` do `desbalanceado` na chave 30 SHALL dar h e fb pela forma da árvore naquele instante: 20 (h 4, fb −2), 10 (h 1, fb 0), 30 (h 3, fb −2), 40 (h 2, fb −1), 50 (h 1, fb 0) (REQ-F4-05; AD-005; AD-002)
     - caso forte: ler a altura guardada dá h 3 para a raiz 20, que ainda não foi recalculada.
144. WHEN as inserções de T-AVL-03 e de T-AVL-05 rodam sem observador THEN `rotacoes`, `rotacoes_primitivas`, `altura()`, `tamanho()` e `em_ordem()` SHALL ser idênticos aos da execução com observador (DEC-25; design §11.5)
145. WHEN uma `AVL(ao_evento=f)` recebe 10, 20, 30, 40, 50, 25 THEN o número de `rotacao` de cada caso SHALL ser igual a `rotacoes`, `rotacoes_primitivas` SHALL valer LL + RR + 2 × (LR + RL) = 4, e cada nó do `nos` de todo `arvore` SHALL ter |fb| ≤ 1 e h = 1 + maior h dos filhos (design §11.5; DEC-22; espelho de T-WEB-04)
146. WHEN esta fatia termina THEN `docs/notas/T05.md` SHALL ter a seção "Para explicar na apresentação" com as convenções (nulo 0, folha 1, fb = altura(esq) − altura(dir), caso nomeado pelo caminho da inserção, dupla = 2 primitivas), os desenhos antes e depois da RL na chave 20 de T-AVL-05 (saídas de `desenhar(nos)` e de `desenhar()`), `buscar(25)` com 3 passos e `buscar(35)` sem achar em 2, e onde está o código, e `docs/uso_iag.md` SHALL ganhar a linha da fatia, numerada e com as cinco colunas do EP §14.4 (REQ-F4-05; REQ-F4-09; ep §8.1 e §8.3; REQ-IAG-01; tasks §0 regras 4 e 5)

### S8: T05 - 150 árvores aleatórias passam em `verificar_invariantes`, 0…9999 crescente dá altura 14 e três árvores corrompidas são acusadas (P1)

Resultado (onda B, trilha 2, depois de S7): `python3 -m unittest tests.test_avl tests.test_arvore_busca -v` lista T-AVL-08 (150 árvores), T-AVL-09 e os três casos negativos de `verificar_invariantes` como `ok`, e a `ArvoreBusca` mostra a altura que a AVL evita.

**Acceptance Criteria**

147. WHEN, para cada semente 1…50 e n ∈ {10, 100, 1000}, uma permutação de 0…n−1 feita no teste por Fisher–Yates só com `Random(semente).random()` é inserida THEN `verificar_invariantes()` SHALL devolver `(True, …)`, `em_ordem()` SHALL ser 0…n−1, `tamanho()` n e `altura()` SHALL ficar ≤ 1,4405·log₂(n+2) − 0,3277, isto é ≤ 4, ≤ 9 e ≤ 14 (T-AVL-08; REQ-F4-07; DEC-21; RNF-04)
148. WHEN 0…9999 são inseridos em ordem crescente THEN `altura()` SHALL ser 14 e `tamanho()` 10000 (T-AVL-09; REQ-F4-07; design §4.4)
149. IF a raiz da árvore de 10, 20, 30 recebe à mão `altura` 5 THEN `verificar_invariantes()` SHALL devolver `(False, msg)`, com `msg` citando `A2` e a chave 20 (design §4.4, A2; AD-002)
150. IF a árvore `20(10,30)` recebe à mão o 25 como filho direito de 10, com as alturas recalculadas (10 com h 2, 20 com h 3), THEN `verificar_invariantes()` SHALL devolver `(False, msg)`, com `msg` citando `A1` e a chave 25 (design §4.4, A1; AD-002)
     - caso forte: conferir só pai e filho aprova essa árvore (10 < 20, 25 > 10, 30 > 20).
151. IF a cadeia 1 → 2 → 3, cada um filho direito do anterior, é montada à mão com as alturas verdadeiras (3, 2, 1) THEN `verificar_invariantes()` SHALL devolver `(False, msg)`, com `msg` citando `A3` e a chave 1 (design §4.4, A3; AD-002)
152. WHEN uma `AVL(ao_evento=f)` recebe 10, 20, 30, 40, 50, 25 e, depois, as permutações de T-AVL-08 com n = 100 e sementes 1…5 THEN, a cada `arvore` recebido, `verificar_invariantes()` da mesma árvore SHALL devolver `(True, …)` (espelho de T-WEB-04; design §11.5; AD-005)
153. WHEN 10, 20, 30, 40, 50, 25 entram numa `ArvoreBusca` THEN `altura()` SHALL ser 5 (a `AVL` com as mesmas chaves fica com 3) e um segundo `inserir(25)` SHALL devolver `False` sem mudar a altura (design §4.4; AD-002)
     - 0…999 em ordem crescente → `altura()` 1000, sem `RecursionError` (a `AVL` fica com 10); caso forte: a inserção recursiva passa do limite de recursão do Python, que é 1000.
154. WHEN esta fatia termina THEN `docs/notas/T05.md` SHALL ganhar, em "Para explicar na apresentação", busca e inserção em O(h) com h ≤ 1,4405·log₂(n+2) − 0,3277, as alturas máximas observadas em T-AVL-08 para n = 10, 100 e 1000, a altura 14 de T-AVL-09 e o contraste com a `ArvoreBusca` (0…999 crescente: 1000 contra 10), e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-07; ep §8.1 e §15.1; REQ-IAG-01; tasks §0 regras 4 e 5)

### S9: T06 - O arquivo da Fase 1 carrega 12 registros e recusa dados inválidos (P1)

Onda B, trilha 3, depois de T01 (S2), em paralelo com T02 → T04, T05 e T07: `python3 -m unittest tests.test_registro` passa: `carregar_registros` devolve os 12 registros na ordem do arquivo e recusa a carga inteira, citando linha e motivo, quando algo está fora do formato.

**Acceptance Criteria**

155. WHEN um `Registro` é criado THEN SHALL ter exatamente os seis campos de texto `id_registro`, `zona`, `secao`, `opcao`, `timestamp` e `status`, nessa ordem (REQ-F1-01, REQ-F1-02, DEC-16, AMB-16)
     - `Registro("VR-0081", "03", "014", "OPC-2", "18:42:10", "PENDENTE")` → `zona` "03" e `secao` "014"; o código de opção é `OPC-2`, nunca um número de dois algarismos
156. IF um código atribui valor a um campo de um `Registro` THEN o sistema SHALL lançar `AttributeError` e o campo SHALL manter o valor anterior (REQ-F1-02; design §3.1: `Registro` imutável)
     - `r.zona = "01"` em VR-0081 → `AttributeError`; `r.zona` continua "03"
157. WHEN `carregar_registros` lê `urna_logica/dados/registros_fase1.csv` THEN SHALL devolver uma `list` com 12 `Registro` na ordem das linhas e com ids distintos (T-REGV-01, REQ-F1-03, RF03)
     - a ordem é a ordem do arquivo; caso forte: o 7º registro é VR-0061 `02 014 OPC-1 18:05:00 PENDENTE`
158. IF o arquivo repete um `id_registro` THEN `carregar_registros` SHALL lançar `ErroCarga` com o texto `id <id> repetido`, citando o id cuja segunda ocorrência vem primeiro, sem devolver vetor parcial, e um vetor carregado antes SHALL continuar o mesmo objeto, com os mesmos 12 registros na mesma ordem (T-REGV-02, T-F5-01, REQ-TST-01, REQ-F1-01)
     - o arquivo da Fase 1 com uma 13ª linha `VR-0081,…` → "id VR-0081 repetido"; caso forte: ids na ordem VR-0001, VR-0002, VR-0002, VR-0001 → "id VR-0002 repetido"
159. WHEN o arquivo tem 0 bytes ou só o cabeçalho THEN `carregar_registros` SHALL devolver `[]` (T-REGV-03, REQ-TST-01, RNF-03)
     - 0 bytes → `[]`; só `id_registro,zona,secao,opcao,timestamp,status` → `[]`
160. WHEN o arquivo tem o cabeçalho e uma única linha válida THEN `carregar_registros` SHALL devolver uma lista com 1 `Registro` (REQ-TST-01)
     - `VR-0081,03,014,OPC-2,18:42:10,PENDENTE` → uma lista só com VR-0081
161. IF um campo de uma linha foge do formato THEN `carregar_registros` SHALL recusar a carga inteira, sem devolver vetor parcial, com `ErroCarga` e o texto `linha <n>: campo <campo> "<valor>" inválido (esperado: <formato>)`, para a primeira linha inválida, contando o cabeçalho como linha 1, com os formatos `id_registro` "VR- seguido de 4 algarismos", `zona` "2 algarismos", `secao` "3 algarismos", `opcao` "OPC-1 a OPC-5", `timestamp` "HH:MM:SS de 00:00:00 a 23:59:59" e `status` "PENDENTE, CONFERIDO ou DIVERGENTE" (T-REGV-04, REQ-F1-01, DEC-16, AMB-16, RNF-03)
     - `status` X na linha 2 → `linha 2: campo status "X" inválido (esperado: PENDENTE, CONFERIDO ou DIVERGENTE)`; `timestamp` 25:00:00, `zona` 3 (sem zero à esquerda), `secao` 14 e `opcao` 24 (o exemplo do EP §5.1) → recusados; caso forte: `timestamp` 23:59:59 → aceito e 24:00:00 → recusado
162. IF uma linha não tem 6 campos THEN `carregar_registros` SHALL recusar a carga com `ErroCarga` e o texto `linha <n>: esperados 6 campos, encontrados <k>`, e uma linha vazia SHALL ser ignorada (T-REGV-04, REQ-TST-01, RNF-03)
     - linha 3 com 5 campos → `linha 3: esperados 6 campos, encontrados 5`; o arquivo da Fase 1 com uma linha vazia no fim → 12 registros
163. IF o cabeçalho difere de `id_registro,zona,secao,opcao,timestamp,status` THEN `carregar_registros` SHALL recusar a carga com `ErroCarga` e o texto `cabeçalho esperado: id_registro,zona,secao,opcao,timestamp,status` (T-REGV-04, RF03, REQ-F1-01)
     - cabeçalho `id,zona,secao,opcao,timestamp,status` (o da tabela do design §5.1) → recusado
164. WHEN `validar_linhas` recebe linhas já lidas de outro arquivo, cada uma com o seu número de linha THEN SHALL devolver a `list` de `Registro` ou lançar `ErroCarga` com os mesmos textos da carga e a numeração recebida (DEC-14, T-F5-01, REQ-TST-01)
     - `[(14, ["VR-0107", …]), (15, ["VR-0107", …])]` → "id VR-0107 repetido"; `[(9, ["VR-0101", "1", "011", "OPC-1", "17:00:00", "PENDENTE"])]` → `linha 9: campo zona "1" inválido (esperado: 2 algarismos)`

### S10: T06 - Embaralhamento e gerador: a mesma semente dá a mesma ordem (P1)

Depois de S9: `python3 -m unittest tests.test_embaralhamento` passa: `embaralhar` e `gerar_registros` reproduzem as ordens de referência consumindo só `random()`.

**Acceptance Criteria**

165. WHEN `embaralhar(v, 2026)` roda com `v` na ordem do arquivo THEN SHALL deixar `v`, o mesmo objeto, que também devolve, na ordem VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007 (T-REGV-05, REQ-F1-04, REQ-GER-08)
     - outra cópia da ordem do arquivo com 2026 → a mesma ordem; com 2027 → VR-0045, VR-0038, VR-0014, VR-0026, … [conferido]; caso forte: embaralhar de novo, com 2026, a lista já embaralhada → VR-0045, VR-0033, VR-0019, VR-0038, … [conferido], e não a ordem de T-REGV-05
166. WHEN `gerar_registros(n, seed)` roda THEN SHALL devolver n registros com ids `VR-0001` em diante, consumindo 7 sorteios de `random()` por registro, na ordem zona, seção, hora, minuto, segundo, opção e situação, com as fórmulas do design §5.1 (T-REGV-06, REQ-F1-04, RF03, DEC-21)
     - `gerar_registros(3, 1)` → `VR-0001 01 014 OPC-3 18:15:20 CONFERIDO`, `VR-0002 03 031 OPC-4 17:50:20 PENDENTE`, `VR-0003 02 023 OPC-1 17:56:50 PENDENTE`; `gerar_registros(0, 5)` → `[]`
167. WHERE o gerador vem de `fabrica_rng` e só oferece `random()`, com qualquer outro método lançando erro, `embaralhar` e `gerar_registros` SHALL terminar e dar o mesmo resultado que `random.Random` com a mesma semente (T-REGV-06, DEC-21, REQ-GER-08, RNF-04)
     - `embaralhar(cópia da ordem do arquivo, 1, fabrica_rng=SoRandom)` e `gerar_registros(50, 1, fabrica_rng=SoRandom)` → iguais aos de `random.Random(1)`
168. WHEN a suíte varre o texto-fonte e os `import` de `dominio/registro.py` e `algoritmos/embaralhamento.py` THEN SHALL achar só módulos da biblioteca padrão (e nenhum `urna_logica.dominio` em `embaralhamento.py`) e 0 ocorrências de `sorted(`, `.sort(`, `shuffle`, `choice`, `sample`, `randrange`, `randint`, `heapq`, `bisect` e `deque` (DEC-21, RNF-02; CLAUDE.md, "Estruturas próprias"; tasks §0, regras 2 e 6)
     - um teste lê o texto-fonte e os `import` dos dois arquivos → 0 ocorrências

### S11: T06 - Bubble, Merge e Quick ordenam o vetor no lugar, com C e M exatos e eventos que refazem o resultado (P1)

Depois de S10: `python3 -m unittest tests.test_ordenacao` passa: os três algoritmos levam a ordem de T-REGV-05 à ordem de T-ORD-03 com 63/99, 27/88 e 54/95, e os eventos `comparar`/`mover` refazem o vetor final.

**Acceptance Criteria**

169. WHEN `ordenar(v, criterio, algoritmo, contadores)` roda com `algoritmo` em `bubble`, `merge` ou `quick` THEN SHALL reordenar a própria lista `v`, de modo que `primeiro_erro(v, criterio)` seja `None` e `conservado(original, v)` seja verdadeiro (T-ORD-01, T-REGV-03, REQ-F1-03, REQ-F1-05, REQ-F1-06, RF04, REQ-TST-02)
     - nos três: vazio, 1 elemento, já ordenado, inverso, todas as zonas "01" com `("zona",)` e os 12 registros com `("zona",)` (zonas repetidas); `id(v)` igual antes e depois
170. WHEN os três algoritmos ordenam `gerar_registros(n, s)` pela chave total, para cada semente s de 1 a 200 com n = s mod 40 THEN os três vetores SHALL ser iguais, registro a registro, ao de uma ordenação por inserção escrita no teste (T-ORD-02, DEC-10, AMB-10, REQ-TST-02)
     - n = 0 nas sementes 40, 80, 120, 160 e 200; n = 39 na semente 39
171. WHEN `conservado(original, v)` roda THEN SHALL responder verdadeiro se e somente se os dois vetores têm os mesmos ids com as mesmas repetições, conferidos ordenando as duas listas de ids com o `merge_sort` do projeto e comparando posição a posição (T-ORD-01, T-REGV-03, REQ-F1-06)
     - permutação dos 12 → verdadeiro; `conservado([], [])` → verdadeiro; VR-0007 duplicado no lugar de VR-0090 (12 itens) → falso; 13 itens → falso
172. WHEN `primeiro_erro(v, criterio)` roda THEN SHALL devolver o menor `i` com `comparar(v[i], v[i+1]) > 0` pelo critério, ou `None` se não houver (T-ORD-11, T-REGV-03, REQ-F1-09)
     - os quatro registros de T-ORD-11 antes de ordenar → 0 (VR-0004 antes de VR-0003); a ordem de T-REGV-05 pela regra de auditoria → 1 (VR-0014 antes de VR-0061) [conferido]; vazio e 1 elemento → `None`
173. WHEN a ordem de T-REGV-05 é ordenada pela regra de auditoria THEN Bubble, Merge e Quick SHALL produzir a ordem de T-ORD-03 com C e M iguais a 63 e 99 (Bubble), 27 e 88 (Merge) e 54 e 95 (Quick) (T-ORD-03, T-ORD-09, REQ-F1-07, REQ-F1-08, DEC-19, DEC-20)
174. WHEN Bubble, Merge ou Quick ordena THEN os contadores SHALL somar 1 comparação por chamada a `comparar` e 1 movimentação por atribuição de registro a uma posição do vetor, a uma posição do auxiliar ou a uma temporária: troca = 3, `trocar(v, i, i)` = 0, cópia do pivô = 1 e, no Merge, cada cópia para o auxiliar e cada escrita de volta = 1 (T-ORD-12, T-REGV-03, DEC-19, REQ-MET-01)
     - `[2,1]` → Bubble C 1, M 3; Merge C 1, M 4; Quick C 2, M 4; cinco chaves iguais → Bubble C 4, M 0; Quick C 5, M 1; Merge C 7, M 24; vazio e 1 elemento → C 0 e M 0 nos três; caso forte: `[1,2]` → Quick C 2, M 1 [conferido] (contar a troca de uma posição consigo mesma daria M 4)
175. WHEN o Bubble ordena 100 chaves distintas THEN SHALL contar C 99 e M 0 na entrada já ordenada e C 4 950 e M 14 850 na inversa (T-ORD-09, DEC-19)
176. WHEN o Merge ordena n registros THEN M SHALL depender só de n: 1 344 (n = 100), 19 952 (n = 1 000) e 43 904 (n = 2 000), igual na entrada aleatória, na ordenada e na inversa (T-ORD-09, DEC-19)
     - n = 10 → 68; n = 20 → 176; n = 5 000 → 123 616 [conferido]
177. WHEN o Quick ordena `embaralhar(gerar_registros(5000, 3), 3)` pela chave `("zona",)` THEN SHALL terminar sem `RecursionError`, com C 10 057 e M 15 171 (T-ORD-10, DEC-20)
     - o Merge, na mesma entrada → C 48 469 e M 123 616
178. WHEN VR-0004 (02, 001, 08:00:00), VR-0003 (01, 002, 08:00:00), VR-0002 (01, 001, 09:00:00) e VR-0001 (01, 001, 08:00:00) são ordenados pela regra de auditoria THEN os três algoritmos SHALL produzir VR-0001, VR-0002, VR-0003, VR-0004 (T-ORD-11)
179. WHEN VR-0005 (01, 001, 08:00:00) entra no fim desses quatro e os três algoritmos ordenam pela chave total THEN SHALL produzir VR-0001, VR-0005, VR-0002, VR-0003, VR-0004, com a conservação conferida por id (T-ORD-11, DEC-10, AMB-10)
180. WHILE o critério é parcial, WHEN a suíte compara os resultados dos três algoritmos THEN SHALL comparar a sequência de chaves do critério, e não a de ids (T-ORD-11, DEC-10, AMB-10)
     - os cinco registros, com VR-0005 no fim, pela regra de auditoria: Bubble e Merge → VR-0001 antes de VR-0005; Quick → VR-0005 antes de VR-0001 [conferido]; as três sequências de chaves são iguais
181. IF `ordenar` recebe um algoritmo fora de `bubble`, `merge` e `quick` THEN SHALL lançar `ValueError` com "algoritmo desconhecido: <nome>", sem mexer em `v` nem nos contadores (REQ-F1-05, RNF-03)
     - `ordenar(v, ("zona",), "heap", c)` → `ValueError`; `v` e `c` iguais
182. WHERE um observador `ao_evento` é passado, WHEN a ordem de T-REGV-05 é ordenada pela regra de auditoria THEN o algoritmo SHALL emitir um `comparar {a, b}` por comparação e um `mover {de, para}` por movimentação: 63 e 99 no Bubble, 27 e 88 no Merge e 54 e 95 no Quick (T-WEB-02, DEC-25, AD-005)
     - o Bubble compara `v[j]` com `v[j+1]`; o Merge, `aux[i]` com `aux[j]`; o Quick, `v[i]` com `pivo`
183. WHEN os `mover` emitidos são refeitos, em ordem, sobre o vetor inicial, com as células `v[i]`, `aux[i]`, `tmp` e `pivo` THEN o resultado SHALL ser igual ao vetor final do algoritmo (T-WEB-02, DEC-25, AD-005)
     - a cópia do pivô é `v[(lo+hi) div 2] → pivo`; uma troca é `v[i] → tmp`, `v[j] → v[i]`, `tmp → v[j]`; o Merge copia `v[k] → aux[k]` e escreve `aux[i] → v[k]`; nos três, a partir da ordem de T-REGV-05 → a ordem de T-ORD-03 [conferido]
184. WHEN a mesma ordenação roda sem observador THEN contadores e vetor final SHALL ser idênticos aos da execução com observador (T-WEB-02, DEC-25)
185. WHEN `merge_sort(v, comparar)` recebe uma lista qualquer e um comparador THEN SHALL ordená-la no lugar e de forma estável, contando C e M pela DEC-19 quando recebe `contadores` (REQ-F5-11)
     - `["VR-0090", "VR-0007", "VR-0081"]` → `["VR-0007", "VR-0081", "VR-0090"]`; linhas com tempos 2,0 (a), 0,5 (b) e 2,0 (c) ordenadas por tempo → b, a, c
186. WHEN a varredura de fonte passa a incluir `algoritmos/ordenacao.py` THEN SHALL achar só imports da biblioteca padrão, nenhum de `urna_logica.dominio`, `interface` ou `relatorios`, e 0 ocorrências dos nomes proibidos da varredura de `registro.py` e `embaralhamento.py` (`sorted(`, `.sort(`, `shuffle`, `choice`, `sample`, `randrange`, `randint`, `heapq`, `bisect`, `deque`) (RNF-02, REQ-F1-05; CLAUDE.md; tasks §0, regra 2)
     - a mesma varredura passa a incluir este arquivo → 0 ocorrências

### S12: T06 - O enigma: só o critério composto ou passadas com algoritmo estável dão a ordem de auditoria (P1)

Depois de S11: `python3 -m unittest tests.test_ordenacao` cobre o enigma: `diagnosticar` aponta VR-0061 antes de VR-0033 pelo campo `secao`, e só Bubble e Merge acertam as passadas `timestamp → secao → zona`.

**Acceptance Criteria**

187. WHEN a ordem de T-REGV-05 é ordenada com Merge só por `("zona",)` THEN `primeiro_erro(v, REGRA_AUDITORIA)` SHALL ser 5 e `diagnosticar(v)` SHALL devolver `{"posicao": 5, "antes": "VR-0061", "depois": "VR-0033", "campo": "secao", "mensagem": "VR-0061 (02/014) antes de VR-0033 (02/009): seção"}`; e, entre os critérios do enigma (este, os critérios 189 a 192 e a regra de auditoria do critério 173), só a chave composta `zona, secao, timestamp` e as passadas `timestamp`, `secao` e `zona` com Bubble ou Merge SHALL dar `primeiro_erro` nulo (T-ORD-04, T-ORD-06, REQ-F1-08, REQ-F1-09, SUG-02)
     - o vetor fica VR-0072, VR-0052, VR-0090, VR-0007, VR-0026, VR-0061, VR-0033, VR-0038, VR-0014, VR-0019, VR-0081, VR-0045, com C 29 e M 88 [conferido; é o placar da captura `fase1-erro-zona`]
     - o enigma da chave composta (SUG-02): `zona, secao, timestamp` com Bubble, Merge ou Quick → `None`, na ordem de T-ORD-03 (critério 173); as passadas `timestamp`, `secao` e `zona` com Bubble ou Merge → `None` (critério 190); as mesmas passadas com Quick → 5 (critério 191); Merge com `secao`, `timestamp`, `zona, secao`, `zona, timestamp` e `timestamp, secao, zona` → 1, 1, 4, 1 e 2 (critério 189); as passadas na ordem `zona`, `secao`, `timestamp` com Merge → 2 (critério 192)
188. WHEN `diagnosticar(v)` acha o primeiro par fora da regra de auditoria THEN `mensagem` SHALL seguir `<id_a> (<valores>) antes de <id_b> (<valores>): <rótulo>`, com os valores de `zona`, `secao` e `timestamp` até o campo que quebrou a ordem, separados por `/`, e o rótulo `zona`, `seção` ou `horário`, e `campo` SHALL ser o identificador sem acento (T-ORD-04, T-REGV-03, REQ-F1-09, REQ-F1-08)
     - a ordem de T-REGV-05 → posição 1, campo `zona`, "VR-0014 (03) antes de VR-0061 (02): zona" [conferido]; Merge por `("zona", "secao")` → posição 4, campo `timestamp`, "VR-0026 (02/009/18:30:00) antes de VR-0033 (02/009/17:15:00): horário" [conferido]; a ordem de T-ORD-03 → `None`; `diagnosticar([])` → `None`
189. WHEN a ordem de T-REGV-05 é ordenada com Merge por cada critério abaixo THEN `primeiro_erro` pela regra de auditoria SHALL ser: `secao` → 1, `timestamp` → 1, `zona, secao` → 4, `zona, timestamp` → 1 e `timestamp, secao, zona` → 2 (T-ORD-05, REQ-F1-08)
     - caso forte: o Quick dá `zona` → 0, `secao` → 2 e `zona, secao` → 0 [conferido]; por isso o teste fixa o Merge
190. WHEN a ordem de T-REGV-05 recebe as passadas `timestamp`, depois `secao`, depois `zona`, cada uma sobre o vetor atual, com Bubble ou com Merge THEN `primeiro_erro` pela regra de auditoria SHALL ser `None` (T-ORD-06, REQ-F1-08)
191. WHEN as mesmas passadas usam o Quick THEN `primeiro_erro` pela regra de auditoria SHALL ser 5, com VR-0061 antes de VR-0033 (T-ORD-07, DEC-20, REQ-F1-08)
192. WHEN as passadas vêm na ordem `zona`, `secao`, `timestamp` com Merge THEN `primeiro_erro` pela regra de auditoria SHALL ser 2 (T-ORD-07, REQ-F1-08)
     - o par é "VR-0014 (03) antes de VR-0038 (02): zona" [conferido]
193. WHEN, para cada semente s de 1 a 200, `gerar_registros(16, s)`, sem embaralhar, recebe as passadas `timestamp`, `secao`, `zona` THEN a regra de auditoria SHALL falhar nas 200 sementes com o Quick e em nenhuma com Bubble ou com Merge (T-ORD-07, REQ-F1-08)
194. WHEN registros com a mesma chave e ids em ordem conhecida são ordenados THEN Bubble e Merge SHALL manter a ordem relativa deles (T-ORD-08)
     - VR-0004 (zona 02), VR-0002 (01), VR-0003 (02), VR-0001 (01) por `("zona",)` → VR-0002, VR-0001, VR-0004, VR-0003; caso forte: o Quick e a ordenação pela chave total dão VR-0001, VR-0002, VR-0003, VR-0004 [conferido]
195. WHEN a varredura de fonte passa a incluir `dominio/fase1.py`, que nasce nesta fatia com `diagnosticar` THEN SHALL achar 0 imports de `interface` e de `relatorios` e 0 ocorrências dos nomes proibidos do critério 186 (RNF-02; CLAUDE.md, "Regra de jogo só em `urna_logica/dominio/`")

### S13: T06 - Fase 1 no contrato `Fase`: escolher, ordenar, validar, reembaralhar e desfazer pelas regras do domínio (P1)

`python3 -m unittest tests.test_fase1` passa chamando só `estado_inicial`, `acoes_candidatas`, `validar`, `aplicar`, `desfazer` e `objetivo` de `dominio/fase1.py`, sem sessão nem interface; depois de S12, sem esperar T04.

**Acceptance Criteria**

196. WHEN `estado_inicial()` da Fase 1 roda THEN SHALL devolver o estado com `vetor` na ordem de T-REGV-05 (12 registros), `seed` 2026, `criterio` e `algoritmo` nulos, `ultima_ordenacao` e `ultima_comparacao` nulas e `concluida` falso (T-REGV-05, REQ-F1-04, REQ-F1-09, REQ-GER-08)
     - caso forte: depois de `REEMBARALHAR(2027)`, um novo `estado_inicial()` → de novo a ordem de T-REGV-05 e `seed` 2026
197. WHEN `acoes_candidatas(s)` roda THEN SHALL devolver `ORDENAR`, `VALIDAR` e `COMPARAR_ALGORITMOS`, nessa ordem (REQ-GER-04; design §3.2)
     - no estado inicial, `validar` dá `(False, "escolha o critério antes de ordenar")`, `(False, "VR-0014 (03) antes de VR-0061 (02): zona")` e `(False, "escolha o critério antes de comparar")`
198. WHEN `ESCOLHER_CRITERIO` recebe de 1 a 4 campos distintos entre `id_registro`, `zona`, `secao`, `opcao`, `timestamp` e `status` THEN `aplicar` SHALL guardar a tupla, na ordem dada, como `criterio` (REQ-F1-05)
     - `["zona", "secao", "timestamp"]` → `("zona", "secao", "timestamp")`; `["timestamp"]` → `("timestamp",)`
199. IF `ESCOLHER_CRITERIO` recebe uma lista inválida THEN `validar` SHALL devolver falso com o primeiro problema, conferindo nesta ordem: lista vazia, mais de 4 campos e, da esquerda para a direita, campo desconhecido ou repetido; o estado SHALL ficar igual (REQ-GER-04, REQ-F1-05, RNF-03)
     - `[]` → "critério vazio"; 5 campos → "critério com mais de 4 campos"; `["zonas"]` → "campo desconhecido: zonas"; `["zona", "zona"]` → "campo repetido: zona"; caso forte: `["zona", "zonas", "zona"]` → "campo desconhecido: zonas"
200. WHEN `ESCOLHER_ALGORITMO` recebe `bubble`, `merge` ou `quick` THEN `aplicar` SHALL guardá-lo como `algoritmo` (REQ-F1-05, RF04)
201. IF `ESCOLHER_ALGORITMO` recebe outro nome THEN `validar` SHALL devolver falso com "algoritmo desconhecido: <nome> (use bubble, merge ou quick)" (REQ-F1-05, REQ-GER-04, RNF-03)
     - `heap` → "algoritmo desconhecido: heap (use bubble, merge ou quick)"; caso forte: `Merge` → recusado (os nomes são minúsculos)
202. IF `ORDENAR` chega sem critério ou sem algoritmo, ou `COMPARAR_ALGORITMOS` chega sem critério THEN `validar` SHALL devolver falso com "escolha o critério antes de ordenar", "escolha o algoritmo antes de ordenar" ou "escolha o critério antes de comparar" (REQ-GER-04)
     - caso forte: `ORDENAR` sem nenhum dos dois → "escolha o critério antes de ordenar"; `COMPARAR_ALGORITMOS` com critério e sem algoritmo → aceito
203. WHEN `ORDENAR` é aplicado THEN a Fase 1 SHALL ordenar o vetor atual, e não o embaralhado de origem, com o algoritmo e o critério atuais, guardar em `ultima_ordenacao` as comparações, as movimentações e o tempo em ms e devolver como `RegistroDesfazer` o vetor, a semente e a `ultima_ordenacao` de antes (REQ-F1-07, REQ-F1-09, DEC-05)
     - no início, `merge` com `zona, secao, timestamp` → ordem de T-ORD-03, C 27 e M 88; no início, `bubble` com três `ORDENAR` (`timestamp`, depois `secao`, depois `zona`) → ordem de T-ORD-03 [conferido]
204. WHEN `VALIDAR` é aplicado com o vetor na regra de auditoria e conservado THEN o estado SHALL passar a `concluida` verdadeiro e `objetivo(s)` SHALL ser verdadeiro (REQ-F1-09, REQ-GER-12, REQ-GER-04, DEC-02, AMB-02)
     - caso forte: `merge`, `zona, secao, timestamp` e `ORDENAR` → vetor na ordem de T-ORD-03 e `objetivo` ainda falso; depois `VALIDAR` → `objetivo` verdadeiro (só o `VALIDAR` conclui)
205. IF `VALIDAR` encontra o vetor fora da regra de auditoria THEN `validar` SHALL devolver falso com `diagnosticar(v)["mensagem"]` e o estado SHALL ficar igual (REQ-F1-09, REQ-GER-04)
     - depois de `merge` com `zona` → "VR-0061 (02/014) antes de VR-0033 (02/009): seção"
206. IF o vetor perdeu ou duplicou registros THEN `VALIDAR` SHALL ser recusado com "registros perdidos ou duplicados: <ids>", com os ids de contagem diferente em ordem crescente, antes de olhar a ordem (REQ-F1-06, REQ-GER-04)
     - estado montado no teste com VR-0007 no lugar de VR-0090 → "registros perdidos ou duplicados: VR-0007, VR-0090"
207. WHEN `VALIDAR` é conferido THEN a Fase 1 SHALL usar a regra de auditoria, nunca o critério escolhido pelo jogador (REQ-F1-08, REQ-GER-04; design §5.3)
     - `merge` com `zona`: `ORDENAR` aceito e `primeiro_erro(v, ("zona",))` = `None`, mas `VALIDAR` recusado
208. WHEN as passadas `timestamp`, `secao` e `zona` são feitas por três `ORDENAR` com o Quick THEN `VALIDAR` SHALL ser recusado com "VR-0061 (02/014) antes de VR-0033 (02/009): seção" (REQ-F1-08, DEC-17, AMB-17; design §5.5)
     - caso forte: as mesmas passadas com Merge → `VALIDAR` conclui a fase
209. WHEN `REEMBARALHAR` recebe uma semente inteira s ≥ 0 THEN `aplicar` SHALL trocar o vetor pelo `embaralhar` de uma cópia da ordem do arquivo com s, guardar `seed` = s e devolver o vetor, a semente e a `ultima_ordenacao` de antes como `RegistroDesfazer` (REQ-F1-04, REQ-GER-08)
     - `REEMBARALHAR(2026)` depois de qualquer `ORDENAR` → ordem de T-REGV-05; caso forte: `REEMBARALHAR(2026)` duas vezes seguidas → ordem de T-REGV-05 nas duas; `REEMBARALHAR(0)` → aceito
210. IF a semente de `REEMBARALHAR` não é um inteiro maior ou igual a 0 THEN `validar` SHALL recusar com "semente deve ser um inteiro maior ou igual a 0" (REQ-GER-04, RNF-03)
     - `"abc"`, `-1` e `2.5` → recusados
211. WHEN `desfazer(s, registro)` recebe o registro de um `ORDENAR` ou de um `REEMBARALHAR` THEN SHALL devolver o vetor, a semente e a `ultima_ordenacao` de antes da ação, com `criterio` e `algoritmo` como estão (REQ-GER-06, DEC-05)
     - `ORDENAR` (merge, `zona`) e `desfazer` → ordem de T-REGV-05; `REEMBARALHAR(2027)` e `desfazer` → ordem de T-REGV-05 e `seed` 2026
212. WHEN `ESCOLHER_CRITERIO`, `ESCOLHER_ALGORITMO`, `COMPARAR_ALGORITMOS` ou `VALIDAR` é aplicado THEN `aplicar` SHALL devolver `None` como `RegistroDesfazer`, de modo que só `ORDENAR` e `REEMBARALHAR` entrem no histórico (REQ-GER-06)
213. WHEN `COMPARAR_ALGORITMOS` é aplicado THEN SHALL rodar Bubble, Merge e Quick sobre cópias do vetor atual, com o critério atual, e guardar em `ultima_comparacao`, nessa ordem, algoritmo, comparações, movimentações e tempo em ms, sem mudar `vetor` nem `ultima_ordenacao` (REQ-F1-07, RF04)
     - no início, com `zona, secao, timestamp` → comparações 63, 27 e 54 e movimentações 99, 88 e 95 (o placar da captura `fase1-comparar`)
214. WHEN `ORDENAR`, `REEMBARALHAR` ou o desfazer de um deles muda o vetor THEN `ultima_comparacao` SHALL voltar a nula (REQ-F1-07, REQ-F1-09)
     - `COMPARAR_ALGORITMOS` e depois `ORDENAR` → `ultima_comparacao` nula
215. WHILE `concluida` é verdadeiro, WHEN chega qualquer ação da Fase 1 THEN `validar` SHALL recusar com "fase concluída" (AD-014, T-SES-05)
     - `ORDENAR`, `VALIDAR`, `REEMBARALHAR(1)`, `ESCOLHER_CRITERIO`, `ESCOLHER_ALGORITMO` e `COMPARAR_ALGORITMOS` → "fase concluída"
216. IF `validar` recebe uma ação de tipo desconhecido THEN SHALL devolver `(False, "ação desconhecida: <tipo>")` sem lançar exceção (REQ-GER-04, RNF-03; design §3.2)
     - `{"tipo": "PULAR"}` → "ação desconhecida: PULAR"
217. WHERE um observador é passado em `aplicar(s, a, ao_evento)`, WHEN `ORDENAR` roda THEN a Fase 1 SHALL emitir os `comparar` e `mover` do algoritmo, e refazer os `mover` sobre o vetor anterior SHALL dar o vetor do estado novo (T-WEB-02, DEC-25, AD-005)
     - no início, `merge` com `zona, secao, timestamp` → 27 `comparar` e 88 `mover`
218. WHERE um observador é passado, WHEN `COMPARAR_ALGORITMOS` roda THEN a Fase 1 SHALL emitir os eventos das três ordenações, primeiro os do Bubble, depois os do Merge e por fim os do Quick, cada evento com `raia` igual a `bubble`, `merge` ou `quick` (DEC-25, AD-005)
     - no início, com `zona, secao, timestamp` → 63, 27 e 54 `comparar` e 99, 88 e 95 `mover` por raia
219. WHEN `validar` devolve um `motivo`, ou a Fase 1 mostra a abertura ou o sucesso THEN o texto SHALL sair de `MENSAGENS`, em `dominio/fase1.py`: todo `motivo` casa com um modelo desse catálogo (REQ-GER-04, REQ-GER-09)
     - cada recusa desta fatia casa com um modelo; o sucesso é "Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado."
220. IF o arquivo de `Fase1(caminho)` não carrega THEN `Fase1(caminho).estado_inicial()` SHALL lançar o `ErroCarga` da carga, com o mesmo texto (RF03, RNF-03)
     - `caminho` = arquivo temporário que repete VR-0081 → `ErroCarga` "id VR-0081 repetido"

### S14: T06 - Fase 1 jogável no terminal: do arquivo embaralhado ao Selo 1, com feedback, desfazer e reiniciar (P1)

Depois de S13 e com T04 (S6) no `main`, a Fase 1 entra no menu mínimo de `python3 -m urna_logica --texto` e um roteiro de comandos vai do BLOQUEADO pelo campo `secao` ao OBJETIVO com o Selo 1 no `Progresso`.

**Acceptance Criteria**

221. WHEN o jogador abre `python3 -m urna_logica --texto` THEN o menu mínimo SHALL oferecer a opção `1`, "Fase 1 — O Arquivo Embaralhado" (REQ-F1-09, REQ-GER-09)
222. WHEN a Fase 1 abre na tela de texto THEN a tela SHALL mostrar a mensagem de abertura do EP §5 (ep.txt, linhas 217 a 219, que começa com "Alerta: o arquivo de registros chegou fora de ordem."), os 12 registros na ordem de T-REGV-05 numerados de 1 a 12 com os seis campos, "semente: 2026" e critério e algoritmo como "nenhum", com o histórico vazio (REQ-F1-09, REQ-F1-04, T-SES-03)
     - logo na abertura, `desfazer` → "nada a desfazer"
223. WHEN o jogador digita `criterio <campos separados por vírgula>`, `algoritmo <nome>`, `ordenar`, `validar`, `comparar` ou `reembaralhar <semente>` THEN a tela SHALL mandar à `SessaoManual` a ação correspondente e mostrar ACEITO, BLOQUEADO com o `motivo` do domínio, ou OBJETIVO (RF11, RF04, REQ-F1-05)
     - `criterio zona, secao ,timestamp` → critério `zona, secao, timestamp` (espaços em volta ignorados); `algoritmo heap` → BLOQUEADO "algoritmo desconhecido: heap (use bubble, merge ou quick)"
224. WHEN `ordenar` é aceito THEN a tela SHALL mostrar a lista resultante numerada de 1 a 12, "comparações: <C>", "movimentações: <M>" e o tempo em ms (REQ-F1-09, REQ-F1-07)
     - `algoritmo merge`, `criterio zona,secao,timestamp` e `ordenar` → ordem de T-ORD-03, "comparações: 27" e "movimentações: 88"
225. WHEN `validar` é recusado por ordem THEN a tela SHALL mostrar BLOQUEADO, o motivo e uma marca nas duas linhas do par, que nenhuma outra linha leva (REQ-F1-09, REQ-GER-04)
     - `algoritmo merge`, `criterio zona`, `ordenar` ("comparações: 29", "movimentações: 88" [conferido]) e `validar` → BLOQUEADO "VR-0061 (02/014) antes de VR-0033 (02/009): seção", com as linhas 6 (VR-0061) e 7 (VR-0033) marcadas
226. WHEN `validar` conclui a fase THEN a tela SHALL mostrar OBJETIVO e "Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado.", e o `Progresso` ligado à sessão SHALL ter `selos` = [1] (REQ-GER-12, REQ-F1-09, DEC-02, AMB-02, AD-006)
     - roteiro: `algoritmo merge`, `criterio zona`, `ordenar`, `validar` (BLOQUEADO), `desfazer`, `criterio zona,secao,timestamp`, `ordenar` (27 e 88) e `validar` → OBJETIVO e `selos` [1]; caso forte: o mesmo roteiro sem o último `validar` → `selos` []
227. WHEN o jogador digita `desfazer` THEN a sessão SHALL desfazer o último `ORDENAR` ou `REEMBARALHAR` e a tela SHALL mostrar o vetor de antes, com as escolhas e as comparações fora do histórico (REQ-GER-06, DEC-05)
     - com `algoritmo merge` e `criterio zona`: `ordenar`, `ordenar`, `desfazer`, `desfazer` → ordem de T-REGV-05; caso forte: `algoritmo merge`, `criterio zona`, `ordenar`, `criterio secao` e `desfazer` → ordem de T-REGV-05, com o critério `secao`
228. IF o histórico está vazio THEN `desfazer` SHALL mostrar "nada a desfazer" sem mudar nada (T-SES-03, REQ-GER-06)
     - só `criterio zona`, `algoritmo merge` e `desfazer` → "nada a desfazer"
229. WHEN o jogador digita `reiniciar` THEN a Fase 1 SHALL voltar à ordem de T-REGV-05, com semente 2026, sem critério, sem algoritmo e com o histórico vazio, e os selos de todas as fases, o 1 inclusive, SHALL continuar como estavam (REQ-GER-05, RF02, DEC-15, AMB-15, AD-014)
     - `reembaralhar 2027` e `reiniciar` → ordem de T-REGV-05 e "semente: 2026"; depois do OBJETIVO, `reiniciar` → `selos` continua [1]
230. WHILE a Fase 1 está concluída, WHEN o jogador digita `criterio`, `algoritmo`, `ordenar`, `validar`, `comparar`, `reembaralhar` ou `desfazer` THEN a tela SHALL mostrar BLOQUEADO "fase concluída", e `reiniciar`, `estado`, `ajuda` e `voltar` SHALL continuar valendo (AD-014, T-SES-05)
231. WHEN o jogador digita `estado` THEN a tela SHALL mostrar o vetor numerado de 1 a 12, a semente, o critério, o algoritmo e a última ordenação (C, M e tempo, ou "nenhuma"), sem mudar nada (RF02)
232. WHEN o jogador digita `comparar` com um critério escolhido THEN a tela SHALL mostrar comparações e movimentações de Bubble, Merge e Quick (RF04, REQ-F1-07)
     - `criterio zona,secao,timestamp` e `comparar` → Bubble 63 e 99, Merge 27 e 88, Quick 54 e 95
233. WHEN o jogador digita `reembaralhar 2027` THEN a tela SHALL mostrar o vetor novo e "semente: 2027" (REQ-F1-04, REQ-GER-08)
     - `reembaralhar 2027` → VR-0045, VR-0038, VR-0014, … [conferido]; `reembaralhar abc` → BLOQUEADO "semente deve ser um inteiro maior ou igual a 0"
234. WHEN o jogador digita `ajuda` THEN a tela SHALL listar os comandos `criterio`, `algoritmo`, `ordenar`, `validar`, `comparar`, `reembaralhar`, `desfazer`, `reiniciar`, `estado` e `voltar` e os seis campos aceitos no critério (REQ-GER-09; design §11.2)
235. WHEN o jogador digita `voltar` e escolhe a Fase 1 de novo THEN o estado SHALL ser o mesmo de antes de sair (RF02; design §11.2)
     - `algoritmo merge`, `criterio zona`, `ordenar`, `voltar` e Fase 1 → o vetor ordenado por `zona`, com critério `zona` e algoritmo `merge`
236. IF o arquivo de registros não carrega THEN a tela SHALL mostrar o motivo da carga, sem traceback, e voltar ao menu (RF03, RNF-03)
     - a tela recebe `Fase1(caminho)` com um arquivo temporário que repete VR-0081 → "id VR-0081 repetido" e o menu de novo

### S15: T06 - Medições: `python3 -m urna_logica benchmark` grava tempos, C e M por tamanho em `docs/relatorio/benchmark.json` (P1)

Depois de S14, com o `interface/cli.py` de T04: o comando mede os três algoritmos em 4 tamanhos e 4 entradas, imprime o ambiente e a tabela e grava o JSON que Resultados (T11) e o relatório (T14) leem; o teste roda com tamanhos 10 e 20 numa pasta temporária.

**Acceptance Criteria**

237. WHEN o usuário roda `python3 -m urna_logica benchmark` THEN o sistema SHALL medir Bubble, Merge e Quick com n = 100, 1 000, 2 000 e 5 000 nas entradas `aleatoria`, `ordenada`, `inversa` e `poucos_valores`, gravar as 48 linhas em `docs/relatorio/benchmark.json`, imprimir o ambiente e a tabela em Markdown e sair com código 0 (T-BEN-01, REQ-F1-07, REQ-MET-01, AD-016)
238. WHEN as entradas são montadas THEN `aleatoria` SHALL ser `embaralhar(gerar_registros(n, 3), 3)` pela chave total, `ordenada` essa entrada já ordenada pela chave total com o `merge_sort` do projeto, `inversa` a ordenada de trás para frente e `poucos_valores` a aleatória pela chave `("zona",)` (T-ORD-10, REQ-F1-07, DEC-21)
     - caso forte: Quick, n = 5 000, `poucos_valores` → C 10 057 e M 15 171; Merge → C 48 469 e M 123 616 (os números de T-ORD-10)
239. WHEN uma combinação é medida THEN SHALL rodar r repetições, cada uma sobre uma cópia nova da entrada, cronometrar com `time.perf_counter` só a chamada de ordenação e registrar a mediana em ms, com r = 5 (ou o valor de `--repeticoes`), menos no Bubble com n > 2 000, que usa r = 1 (T-BEN-01, REQ-MET-01)
     - relógio falso com durações de 3, 1 e 6 ms (r = 3) → mediana 3 ms; 2, 4, 6 e 8 ms (r = 4) → 5 ms; espiões mostram geração, embaralhamento e cópia fora do intervalo do relógio
240. WHEN `benchmark.json` é gravado THEN SHALL ter `ambiente` com `cpu`, `so` e `python` (igual a `platform.python_version()`) e `linhas` com `algoritmo`, `n`, `entrada`, `repeticoes`, `tempo_ms`, `comparacoes` e `movimentacoes`, em ordem crescente de `tempo_ms` pelo `merge_sort` do projeto, com empate na ordem de geração (T-BEN-01, REQ-F5-11, REQ-MET-01)
241. WHEN as linhas são conferidas THEN o Bubble SHALL ter C = n − 1 e M = 0 em `ordenada` e C = n(n − 1)/2 e M = 3n(n − 1)/2 em `inversa`, e o Merge SHALL ter o mesmo M nas quatro entradas de cada n (T-ORD-09, DEC-19)
     - com `--tamanhos 10,20 --repeticoes 3` → 24 linhas; Bubble `ordenada` 9 e 0, 19 e 0; `inversa` 45 e 135, 190 e 570; Merge M 68 e 176 [conferido]
242. WHERE `--tamanhos`, `--repeticoes` ou `--saida` são dados, o comando SHALL usá-los no lugar de `100,1000,2000,5000`, `5` e `docs/relatorio/benchmark.json` (REQ-MET-01)
     - `--tamanhos 10,20 --repeticoes 3 --saida <pasta temporária>/b.json` → 24 linhas nesse arquivo e nada novo em `docs/relatorio/`
243. IF um valor de opção é inválido THEN o comando SHALL imprimir "valor inválido para --<opção>: <valor>" e sair com código 2 sem gravar nada (RNF-03)
     - `--tamanhos abc` → "valor inválido para --tamanhos: abc"; `--repeticoes 0` → "valor inválido para --repeticoes: 0"
244. IF a medição é interrompida ou o arquivo não pode ser gravado THEN o comando SHALL deixar o `benchmark.json` anterior intacto, imprimir "benchmark interrompido: nada gravado" ou "não foi possível gravar <caminho>: <erro>" e sair com código 1 (RNF-03, REQ-MET-01)
     - `KeyboardInterrupt` simulado na 3ª medição → o arquivo anterior com os mesmos bytes e código 1
245. WHEN a varredura de fonte passa a incluir `relatorios/benchmark.py` THEN SHALL achar 0 ocorrências dos nomes proibidos do critério 186, de `statistics` e de `time.time(` (REQ-F5-11, REQ-MET-01; CLAUDE.md)
246. WHEN a última fatia de T06 fecha THEN `docs/notas/T06.md` SHALL ter a seção "Para explicar na apresentação" com a ideia, o invariante, a complexidade (design §12) e o arquivo de Bubble, Merge, Quick e do embaralhamento de Fisher–Yates, mais a resposta do enigma (critério `zona, secao, timestamp`, ou passadas só com algoritmo estável), e `docs/uso_iag.md` SHALL ter a linha de T06 com as seis colunas do EP §14.4 (REQ-IAG-01, REQ-IAG-02, RF12, DEC-07, AMB-07, DEC-17, AMB-17; tasks §0, regras 4 e 5)

### S16: T07 - a custódia carrega o JSON, recusa com o motivo da regra e reconhece a vitória, no domínio (P1)

Resultado: `python3 -m unittest tests.test_fase2` joga a custódia pelo contrato `Fase`, sem sessão, e confere o estado inicial lido do JSON, cada recusa com o texto literal e as duas soluções de 7 jogadas. Entra logo depois de T01 (onda B, trilha 4), em paralelo com T02 a T04.

**Acceptance Criteria**

247. WHEN a Fase 2 é carregada de `urna_logica/dados/custodia_fase2.json` THEN `estado_inicial()` SHALL ter a fila E1, E2, E3, E4, E5, E6 com E1 na frente, a pilha temporária vazia com capacidade 3, a lista de custódia e o arquivo vazios e a esperada E2 (REQ-F2-09; SUG-03; AMB-17/DEC-17; design §6.1)
     - o arquivo padrão é `{"id": "custodia-fase2", "nome": "A sequência de custódia", "evidencias": ["E1", "E2", "E3", "E4", "E5", "E6"], "alvo": ["E2", "E4", "E1", "E6"], "capacidade": 3}`
248. WHEN a varredura de texto lê `urna_logica/dominio/fase2.py` THEN ela SHALL NOT achar nenhum literal de string de `"E1"` a `"E6"`, com aspas simples ou duplas: evidências, alvo e capacidade vêm só do JSON (REQ-F2-10; RNF-02; design §1 P3)
249. IF o JSON da custódia não tem um dos campos `id`, `evidencias`, `alvo` e `capacidade`, ou tem lista de evidências vazia, evidência repetida, alvo com item repetido, alvo com item fora das evidências ou capacidade que não é inteiro maior ou igual a 1, THEN a carga SHALL recusar o arquivo com o texto do primeiro caso, conferindo nesta ordem: campos, evidências, alvo e capacidade; e a Fase 2 SHALL NOT começar (RNF-03; REQ-F2-12; design §3.1, validação na carga)
     - sem `"alvo"` → "campo ausente: alvo"; `"evidencias": []` → "evidências vazias"; `"evidencias": ["E1", "E3", "E3"]` → "evidência repetida: E3"
     - `"alvo": ["E2", "E2"]` → "alvo com item repetido: E2"; `"alvo": ["E2", "E9"]` → "alvo cita evidência inexistente: E9"; `"capacidade": 0` → "capacidade inválida: 0"
250. WHEN `validar` recebe ACEITAR, ARQUIVAR e RETIRAR no estado inicial THEN SHALL devolver, sem lançar erro, `(False, "E1 não é a próxima da cadeia (esperada: E2)")`, `(False, "E1 pertence à cadeia; não pode ser arquivada")` e `(False, "pilha vazia")` (T-F2-01; REQ-F2-12; REQ-F2-13, estrutura vazia; design §6.1)
     - modelos: "<frente> não é a próxima da cadeia (esperada: <esperada>)" e "<frente> pertence à cadeia; não pode ser arquivada"; T-F2-01 cita só o começo do segundo, e o teste confere o texto inteiro do design
251. IF `validar` recusa uma transferência THEN fila, pilha, lista e arquivo SHALL ficar idênticos, em ordem e conteúdo, aos de antes da chamada (T-F2-01; T-F2-11; REQ-F2-12; design §1 P2)
     - caso forte: os 88 pares (estado, ação recusada) dos 32 estados alcançáveis com capacidade 3, isto é, 32 × 4 − 40 [derivado]
252. WHEN a pilha é [E1, E2, E3], depois de GUARDAR, GUARDAR, GUARDAR, e chega GUARDAR THEN `validar` SHALL recusar com "pilha temporária cheia (capacidade 3)" (T-F2-05; REQ-F2-13, vários elementos)
253. IF o topo da pilha não é a esperada THEN `validar` SHALL recusar RETIRAR com "topo <topo> não é a esperada (<esperada>)" (T-F2-04; T-WEB-05, caso da Fase 2; design §6.1)
     - GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) → pilha [E1, E3] e esperada E4; RETIRAR → "topo E3 não é a esperada (E4)"; ACEITAR(E4) e GUARDAR(E4) continuam válidas
254. IF a fila está vazia THEN `validar` SHALL recusar ACEITAR, GUARDAR e ARQUIVAR com "fila vazia", sem erro e antes de conferir qualquer outra condição (REQ-F2-12; REQ-F2-13, estrutura vazia; ep §6.4)
     - caso forte: GUARDAR(E1), ACEITAR(E2), GUARDAR(E3), ACEITAR(E4), ARQUIVAR(E5), GUARDAR(E6) → fila vazia e pilha [E1, E3, E6]; GUARDAR → "fila vazia", e não "pilha temporária cheia (capacidade 3)"
255. IF a lista de custódia já está completa (esperada nula) THEN `validar` SHALL recusar ACEITAR e RETIRAR com "cadeia completa: <item> não entra na custódia" (REQ-F2-12; AMB-17/DEC-17)
     - GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), RETIRAR(E1), GUARDAR(E5), ACEITAR(E6) → lista completa, fila vazia e pilha [E5]; RETIRAR → "cadeia completa: E5 não entra na custódia"; ACEITAR → "fila vazia"
     - alvo `["E4", "E2"]`: ARQUIVAR, GUARDAR, ARQUIVAR, ACEITAR, RETIRAR → fila [E5, E6]; ACEITAR → "cadeia completa: E5 não entra na custódia"
256. WHEN as funções de regra são chamadas direto, com estruturas montadas no teste, THEN cada uma SHALL devolver `(bool, mensagem)` com as assinaturas `pode_aceitar(fila, lista, alvo)`, `pode_guardar(fila, pilha, capacidade)`, `pode_retirar(pilha, lista, alvo)` e `pode_arquivar(fila, alvo)`, conferindo nesta ordem: origem vazia, item já na custódia, cadeia completa, regra da esperada ou do alvo (REQ-F2-11; ep §6.3; design §6.1; AD-018)
     - `pode_guardar(fila com E4 na frente, pilha [E1, E2, E3], 3)` → `(False, "pilha temporária cheia (capacidade 3)")`; `pode_retirar(pilha vazia, lista vazia, alvo padrão)` → `(False, "pilha vazia")`; `pode_aceitar(fila com E2 na frente, lista vazia, alvo padrão)` → `(True, "")`
     - guarda de duplicata, com `ListaDupla.buscar`: `pode_aceitar(fila com E4 na frente, lista [E4], alvo padrão)` → `(False, "E4 já está na custódia")`; caso forte: `pode_retirar(pilha [E2], lista [E2, E4, E1, E6], alvo padrão)` → `(False, "E2 já está na custódia")`, e não "cadeia completa"
     - caso forte da AD-018: `pode_guardar(fila vazia, pilha [E1], 3)` → `(False, "fila vazia")`; uma função que não recebe a fila daria `(True, "")`, porque a pilha tem vaga
257. IF `validar` recebe uma ação cujo tipo não é uma das quatro transferências THEN SHALL devolver `(False, "ação desconhecida: <tipo>")`, sem lançar erro e sem mudar nada (design §3.2, "nunca lança erro por jogada inválida"; RNF-03)
     - tipo PULAR → "ação desconhecida: PULAR"
258. WHEN `acoes_candidatas(s)` é chamada em qualquer estado THEN SHALL devolver as quatro transferências e só elas, nesta ordem: ACEITAR, GUARDAR, ARQUIVAR, RETIRAR (REQ-F2-05; AMB-05/DEC-05; design §1 P4; D22)
     - no estado inicial devolve as quatro, embora só GUARDAR passe em `validar`
259. WHEN uma transferência passa em `validar` e `aplicar(s, a)` roda THEN exatamente um item SHALL sair pela ponta de saída da origem e entrar pela ponta de entrada do destino, e `aplicar` SHALL devolver o próprio `s`, alterado, e o registro `(acao, item, origem, destino)` (REQ-F2-07; AMB-05/DEC-05; design §6.1 e §6.2)
     - GUARDAR no início → pilha [E1], fila E2…E6 e registro `("GUARDAR", "E1", "fila", "pilha")`
     - depois de GUARDAR: ACEITAR → lista [E2] por `inserir_fim`, fila E3…E6 e registro `("ACEITAR", "E2", "fila", "lista")`; em seguida ARQUIVAR → arquivo [E3] e registro `("ARQUIVAR", "E3", "fila", "arquivo")`
     - depois de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR: RETIRAR → lista E2 ⇄ E4 ⇄ E1, pilha vazia e registro `("RETIRAR", "E1", "pilha", "lista")`
260. IF `aplicar` recebe uma ação que `validar` recusa THEN SHALL lançar um erro cujo texto é o motivo de `validar` e deixar fila, pilha, lista e arquivo como estavam (design §1 P2; REQ-F2-12)
     - `aplicar(ARQUIVAR)` no estado inicial → erro "E1 pertence à cadeia; não pode ser arquivada"; a fila continua E1…E6
261. WHEN GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, ARQUIVAR, RETIRAR, ACEITAR são aplicadas desde o estado inicial THEN `objetivo(s)` SHALL ser verdadeiro, com a lista E2 ⇄ E4 ⇄ E1 ⇄ E6, o arquivo E3, E5 e a fila e a pilha vazias (T-F2-02; REQ-GER-04; design §6.1 e §9)
     - um elemento (REQ-F2-13): o 6º passo retira de uma pilha [E1], que fica vazia, e o 7º desenfileira de uma fila [E6], que fica vazia
262. WHEN a solução que troca ARQUIVAR(E5) e RETIRAR(E1) de lugar (GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, ACEITAR) é aplicada THEN `objetivo(s)` SHALL ser verdadeiro, com a mesma lista e o mesmo arquivo (T-F2-03)
263. IF a lista difere do alvo, ou a fila ou a pilha não está vazia, THEN `objetivo(s)` SHALL ser falso (design §9; REQ-GER-04)
     - caso forte: GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, GUARDAR, ACEITAR → lista completa E2 ⇄ E4 ⇄ E1 ⇄ E6 com a pilha [E5] → falso; estado inicial → falso
264. WHEN `objetivo(s)` é verdadeiro THEN `s.confirmacao()` SHALL devolver `(id_lote, evidencias, alvo, lista_final)` em tuplas, e antes da vitória SHALL devolver `None` (tasks §3, contrato Custódia; comparacao.md, linha 10)
     - fase avulsa: `("custodia-fase2", ("E1", "E2", "E3", "E4", "E5", "E6"), ("E2", "E4", "E1", "E6"), ("E2", "E4", "E1", "E6"))`
     - custódia construída com `id_lote="Verídia-Centro"` e as mesmas evidências e alvo → a confirmação traz `"Verídia-Centro"`, que é o uso de T10
265. WHEN o alvo do JSON é trocado por `["E4", "E2"]`, sem mudar código, THEN as regras SHALL seguir o novo alvo (T-F2-09; REQ-F2-10)
     - caso forte: ARQUIVAR no estado inicial é aceita (E1 vai ao arquivo); com o alvo padrão ela é recusada
     - ACEITAR no estado inicial → "E1 não é a próxima da cadeia (esperada: E4)"
     - ARQUIVAR, GUARDAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, ARQUIVAR → `objetivo` verdadeiro, lista E4 ⇄ E2 e arquivo E1, E3, E5, E6
266. WHEN `sem_jogadas(s)` é chamada THEN SHALL devolver verdadeiro se e só se nenhuma das quatro transferências passa em `validar` e `objetivo(s)` é falso (design §6.1; D12)
     - GUARDAR, GUARDAR, GUARDAR → verdadeiro (pilha [E1, E2, E3], fila [E4, E5, E6]); GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5), GUARDAR(E6) → verdadeiro (pilha [E1, E6], fila vazia)
     - GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) → falso, porque ACEITAR(E4) vale; estado de vitória → falso; entre os 32 estados alcançáveis, 9 dão verdadeiro (T-F2-08)
267. WHEN a custódia é montada THEN a fila SHALL ser uma `Fila`, a pilha temporária uma `Pilha` e a lista de custódia e o arquivo duas `ListaDupla`, todas de `urna_logica/estruturas/`, e a varredura de `urna_logica/dominio/fase2.py` SHALL NOT achar `deque`, `heapq`, `bisect` nem `set(` (REQ-F2-01…04; RF05; REQ-COB-01; design §1 P5; tasks §0, regra 2)
268. WHEN a Fase 2 devolve um texto de recusa, de aviso, de resposta da dica ou de erro de carga THEN o texto SHALL sair do catálogo `MENSAGENS` de `urna_logica/dominio/fase2.py`, que SHALL ter estes modelos caractere a caractere, além do título "Fase 2 — A Central de Triagem" e das três frases da abertura (D18; design §11.1, Instruções "geradas dos mesmos textos de recusa")
     - recusas: "<item> não é a próxima da cadeia (esperada: <esperada>)", "pilha temporária cheia (capacidade <capacidade>)", "topo <topo> não é a esperada (<esperada>)", "pilha vazia", "fila vazia", "<item> pertence à cadeia; não pode ser arquivada", "cadeia completa: <item> não entra na custódia", "<item> já está na custódia", "ação desconhecida: <tipo>"
     - avisos e respostas: "sem jogadas: desfaça ou reinicie", "há solução", "sem saída", "esperada: nenhuma (cadeia completa)", "política de dominância não vale para a custódia: o estado não tem energia"
     - carga: "campo ausente: <campo>", "evidências vazias", "evidência repetida: <id>", "alvo com item repetido: <id>", "alvo cita evidência inexistente: <id>", "capacidade inválida: <valor>"
     - "nada a desfazer" e "fase concluída" são textos da `SessaoManual` (T04, critério 106 e 109) e não entram neste catálogo

### S17: T07 - o desfazer da custódia é a operação inversa, com contadores e eventos `transferir` (P1)

Resultado: `python3 -m unittest tests.test_fase2` desfaz pela operação inversa, com os registros numa `Pilha` do próprio teste (o papel que a `SessaoManual` fará), e confere os contadores de T-F2-06 e T-F2-12, os 40 pares de T-F2-11 e os eventos `transferir`, que, refeitos, dão as mesmas estruturas. Entra depois de T01 (onda B, trilha 4).

**Acceptance Criteria**

269. WHEN `desfazer(s, registro)` recebe o registro da transferência mais recente THEN SHALL tirar o item pela ponta em que ele entrou (`remover_fim` na lista ou no arquivo, `desempilhar` na pilha) e devolvê-lo à origem (`devolver_frente` na fila, `empilhar` na pilha) (AMB-05/DEC-05; REQ-F2-05; REQ-GER-06; design §6.2)
     - caso forte (T-F2-12): depois de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, o 1º desfazer → fila [E5, E6] e arquivo [E3]; o 2º → pilha [E1] e custódia [E2, E4]: o RETIRAR desfeito volta à pilha, não à fila, e sai do fim da custódia [E2, E4, E1], não do início
270. WHEN GUARDAR(E1) é aplicada e desfeita THEN a fila SHALL ser exatamente E1, E2, E3, E4, E5, E6, com E1 na frente (T-F2-10)
     - devolver ao fim daria E2, E3, E4, E5, E6, E1, e o teste reprova
271. WHEN GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3) são aplicadas e desfeitas na ordem inversa THEN fila, pilha, lista e arquivo SHALL voltar exatamente aos do estado inicial, os dois primeiros desfazer SHALL usar `remover_fim` (no arquivo, depois na custódia) e os três SHALL usar `devolver_frente` (T-F2-06; REQ-F2-13, remoção do fim)
     - contadores no fim: `insercoes_lista` 2, `remocoes_lista` 2, `devolucoes_frente` 3
272. WHEN a partida GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR, desfazer, desfazer, RETIRAR, ARQUIVAR, ACEITAR é jogada desde o estado inicial THEN `objetivo(s)` SHALL ser verdadeiro, com `insercoes_lista` = 8, `remocoes_lista` = 2 e `devolucoes_frente` = 1 (T-F2-12; REQ-F2-03, remoção na lista dentro da Fase 2; ep §10; design §1 P6)
     - `insercoes_lista` e `remocoes_lista` somam a custódia e o arquivo; os três contadores valem 0 em `estado_inicial()`
273. WHEN cada um dos 40 pares (estado, ação válida) dos 32 estados alcançáveis com capacidade 3 é aplicado e logo desfeito com o registro devolvido THEN fila, pilha, lista e arquivo SHALL voltar a ser exatamente os de antes, em ordem e conteúdo (T-F2-11; REQ-F2-12; design §6.2 [oráculo])
     - os contadores ficam fora da comparação, porque só crescem
274. WHEN a varredura de texto lê `urna_logica/dominio/fase2.py` THEN SHALL achar uma única chamada a `devolver_frente`, dentro do desfazer, porque nas jogadas a fila só sai pela frente (AMB-05/DEC-05, "A fila continua FIFO nos comandos do jogador"; REQ-F2-05)
     - em toda partida sem desfazer, os itens saem da fila na ordem E1, E2, …, E6
275. WHERE um observador `ao_evento` é passado, WHEN uma transferência é aplicada THEN o domínio SHALL emitir exatamente um evento `transferir` com `item`, `de`, `para`, `frente`, `sai` e `entra` (DEC-25; AD-005; design §11.5)
     - GUARDAR(E1) → `{"t": "transferir", "item": "E1", "de": "fila", "para": "pilha", "frente": false, "sai": "frente", "entra": "topo"}`
     - ACEITAR → `"de": "fila", "para": "lista", "sai": "frente", "entra": "fim"`; ARQUIVAR → `"para": "arquivo", "entra": "fim"`; RETIRAR(E1) → `"de": "pilha", "para": "lista", "sai": "topo", "entra": "fim"`
     - a solução de T-F2-02 emite 7 `transferir`, um por jogada: E1 fila→pilha, E2 fila→lista, E3 fila→arquivo, E4 fila→lista, E5 fila→arquivo, E1 pilha→lista, E6 fila→lista, todos com `frente` falso (T-WEB-06, parte do domínio)
276. WHERE um observador é passado, WHEN `desfazer` reverte uma transferência THEN o domínio SHALL emitir um `transferir` no sentido inverso, com `frente` verdadeiro só quando usa `devolver_frente` (AD-005; design §11.5; T-WEB-06)
     - desfazer GUARDAR(E1) → `{"t": "transferir", "item": "E1", "de": "pilha", "para": "fila", "frente": true, "sai": "topo", "entra": "frente"}`; desfazer RETIRAR(E1) → `"de": "lista", "para": "pilha", "frente": false, "sai": "fim", "entra": "topo"`
     - os três desfazer de GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3) emitem, nesta ordem, E3 arquivo→fila, E2 lista→fila e E1 pilha→fila, os três com `frente` verdadeiro (T-F2-06)
277. WHEN os `transferir` emitidos desde o estado inicial são refeitos sobre ele, tirando `item` de `de` pela ponta `sai` e pondo-o em `para` pela ponta `entra`, THEN fila, pilha, lista e arquivo SHALL ser iguais aos do domínio depois de cada jogada e de cada desfazer, e o item tirado SHALL ser sempre o que está naquela ponta (T-WEB-06; DEC-25; AD-005)
     - vale para a partida de T-F2-02 e para a de T-F2-12, que tem dois desfazer
278. IF nenhum observador é passado THEN estruturas, registros e contadores SHALL ser idênticos aos da mesma partida com observador (design §11.5; tasks §3, Eventos; DEC-25)
     - a partida de T-F2-12 termina, com e sem observador, nas mesmas estruturas e nos contadores 8, 2 e 1

### S18: T07 - a dica e o solver da custódia respondem com as mesmas regras do jogo (P1)

Resultado: `dica(s)` diz "sem saída" na armadilha de T-F2-04 e "há solução" depois de desfazer, e `python3 -m urna_logica resolver custodia bfs` imprime a rota de 7 ações e a análise 32 / 7 / 2 / 9 / 18. Entra depois de T03 (S5) no `main` (BFS e DFS genéricas, `Visitados` e o comando `resolver`).

**Acceptance Criteria**

279. WHEN `chave(s)` é chamada THEN SHALL devolver `(i, tupla da pilha da base ao topo, j)`, com `i` = itens já desenfileirados e `j` = tamanho da lista, sem o arquivo nem o histórico (design §6.1 [oráculo]; tasks §3, Visitados)
     - estado inicial → `(0, (), 0)`; depois de GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) → `(3, ("E1", "E3"), 1)`
     - a chave determina fila, pilha, lista e arquivo: os 32 estados alcançáveis têm 32 chaves diferentes
280. WHEN `dica(s)` é chamada depois de GUARDAR(E1), ACEITAR(E2), GUARDAR(E3) THEN SHALL devolver `(False, "sem saída")` (T-F2-04; AMB-06/DEC-06; design §6.1)
     - essa armadilha não é "sem jogadas": ACEITAR(E4) ainda vale e o jogo continua
281. WHEN o jogador desfaz GUARDAR(E3), ficando com a pilha [E1], e `dica(s)` é chamada THEN SHALL devolver `(True, "há solução")` (T-F2-04)
     - estado inicial → `(True, "há solução")`; estado de vitória → `(True, "há solução")`; lista completa com a pilha [E5] → `(False, "sem saída")`
282. WHEN `dica(s)` roda THEN fila, pilha, lista, arquivo e contadores SHALL ficar iguais e nenhum `transferir` SHALL chegar ao observador do jogo (design §6.1, busca sobre a cópia `(i, pilha, j)` que "não entra no histórico"; design §1 P2)
283. WHEN a análise do espaço roda a partir do estado inicial com capacidade 3 THEN SHALL dar 32 estados alcançáveis, 7 ações na solução mínima, 2 soluções mínimas, 9 estados sem ação válida e 18 estados sem saída (T-F2-08; design §6.1 [oráculo])
     - "sem ação válida" = nenhuma das quatro transferências passa em `validar` e o estado não é vitória; "sem saída" = a vitória é inalcançável dali, contando os 9
     - custódia construída com capacidade 1 → 12, 7, 2, 1, 2; com 2 → 22, 7, 2, 4, 8; com 6 → 45, 7, 2, 13, 31 [oráculo]
     - alvo `["E4", "E2"]` com capacidade 3 → 57, 7, 3, 18, 44 [derivado]
284. WHEN a BFS de T03 roda sobre a custódia de `custodia_fase2.json` THEN SHALL devolver a rota GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5), RETIRAR(E1), ACEITAR(E6), com 32 descobertos, 29 visitados, 28 expandidos, 7 duplicados e `max_fronteira` 9 [derivado] (T-F2-08; DEC-18; design §1 P4; D22)
     - com a ordem da tabela do design (ACEITAR, GUARDAR, RETIRAR, ARQUIVAR) a rota seria a de T-F2-03, com 32/31/30/8: a ordem de `acoes_candidatas` decide qual das 2 soluções mínimas sai
285. WHEN a DFS recursiva de T03 roda sobre a mesma custódia THEN SHALL devolver a mesma rota de 7 ações, com 18 descobertos, 18 visitados, 17 expandidos, 2 duplicados e `prof_max` 7 [derivado], e a DFS iterativa SHALL visitar os mesmos 18 estados na mesma ordem (design §7.6 e §11.1; DEC-18; AD-007)
286. WHEN cada um dos 32 estados alcançáveis é montado THEN o conjunto de transferências que passam em `validar` SHALL ser igual ao conjunto de ações dos sucessores que a busca gera nesse estado, e a busca SHALL NOT emitir `transferir` (design §1 P1; REQ-TST-10; análogo de T-INT-01 e T-MAP-03)
     - 40 pares válidos ao todo; no estado inicial, só GUARDAR
287. WHEN o usuário roda `python3 -m urna_logica resolver custodia bfs` THEN a saída SHALL conter a rota GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5), RETIRAR(E1), ACEITAR(E6), descobertos 32, visitados 29, expandidos 28, duplicados 7, `max_fronteira` 9 e a análise "estados alcançáveis 32", "ações na solução mínima 7", "soluções mínimas 2", "estados sem ação válida 9" e "estados sem saída 18" (T-F2-08; design §11.1; REQ-MET-01)
     - `resolver custodia dfs` → a mesma rota, descobertos 18, visitados 18, expandidos 17, duplicados 2, `prof_max` 7 e a mesma análise
288. IF `resolver custodia` recebe `--politica dominancia` THEN o comando SHALL recusar com "política de dominância não vale para a custódia: o estado não tem energia", sem rodar a busca, e sair com código 2, com a mensagem no stderr (AMB-04/DEC-04; design §11.1; RNF-03)

### S19: T07 - a Fase 2 é jogável no terminal, com desfazer, reiniciar, dica e Selo 2 (P1)

Resultado: em `python3 -m urna_logica --texto`, opção `2` do menu mínimo ("Fase 2 — A Central de Triagem"): `aceitar` mostra BLOQUEADO e "E1 não é a próxima da cadeia (esperada: E2)", os 7 comandos de T-F2-02 dão OBJETIVO, Selo 2 e as estruturas finais, e `reiniciar` mantém os selos. Entra depois de T04 (S6) no `main` (`SessaoManual`, CLI mínima e `Progresso` mínimo de AD-006).

**Acceptance Criteria**

289. WHEN o jogador abre `python3 -m urna_logica --texto`, escolhe a opção `2` do menu mínimo, "Fase 2 — A Central de Triagem", THEN a tela SHALL mostrar as três frases da "Mensagem de abertura" do ep §6, caractere a caractere como nas linhas 291 a 293 de `outputs/oraculo/ep.txt`, e logo depois o estado inicial (ep §6; REQ-GER-02; REQ-GER-11; RF02)
290. WHILE o jogador está na Fase 2 da tela de texto, WHEN ele digita um comando THEN a tela SHALL aceitar `consultar`, `aceitar`, `guardar`, `retirar`, `arquivar`, `dica`, `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`, sem diferenciar maiúsculas, e `ajuda` SHALL listar esses 11 comandos, uma linha para cada (design §11.2; RF11; REQ-GER-09)
     - `GUARDAR` e `guardar` fazem a mesma jogada
291. IF a sessão da Fase 2 recebe uma transferência que `validar` recusa THEN a tela SHALL mostrar BLOQUEADO e o motivo literal do domínio, e estruturas e histórico SHALL ficar iguais (T-F2-01; RF11; REQ-F2-12, "informar por que"; ep §6.4)
     - `aceitar` no início → BLOQUEADO e "E1 não é a próxima da cadeia (esperada: E2)"; `guardar`, `aceitar`, `guardar`, `retirar` → BLOQUEADO e "topo E3 não é a esperada (E4)", o caso da Fase 2 de T-WEB-05
292. WHEN a sessão aceita uma transferência THEN SHALL empilhar na sua `Pilha` de histórico o registro devolvido por `aplicar`, e o `desfazer` da sessão SHALL desempilhá-lo e entregá-lo ao `desfazer` da Fase 2, sem outro histórico na custódia (REQ-GER-06; AMB-05/DEC-05; design §3.2)
     - depois de GUARDAR, ACEITAR, ARQUIVAR o histórico tem 3 registros, o do topo `("ARQUIVAR", "E3", "fila", "arquivo")`; depois de três `desfazer` ele fica vazio e o estado volta ao inicial (T-F2-06)
293. WHEN a enumeração de T-F2-11 passa pela sessão, com `jogar` e `desfazer` em cada um dos 40 pares válidos e `jogar` em cada um dos 88 recusados, THEN fila, pilha, lista, arquivo e histórico SHALL voltar aos de antes em todos os pares (T-F2-11; T-F2-01; REQ-F2-12) Nos 2 pares que vencem a fase, o desfazer é recusado (AD-025).
294. IF o histórico está vazio THEN `desfazer` SHALL responder "nada a desfazer", sem erro e sem mudar nada (T-F2-06; T-WEB-05; T-SES-03; REQ-F2-12; REQ-F2-13, estrutura vazia)
     - no estado inicial; e no segundo `desfazer` de `guardar`, `desfazer`, `desfazer`
295. WHEN a sessão aceita a 7ª jogada de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, ARQUIVAR, RETIRAR, ACEITAR THEN SHALL devolver OBJETIVO e conceder o Selo 2, e a tela SHALL mostrar as estruturas finais: lista E2 ⇄ E4 ⇄ E1 ⇄ E6, arquivo E3, E5, fila e pilha vazias (T-F2-02; T-F2-03; REQ-GER-12; DEC-02; design §6.1 e §9; AD-006)
     - selos [1, 3] antes → [1, 2, 3] depois; a solução de T-F2-03 também dá OBJETIVO e o Selo 2
296. WHILE a Fase 2 está concluída, WHEN o jogador tenta uma transferência ou `desfazer` THEN a sessão SHALL recusar com "fase concluída", sem mudar estado, histórico, selos nem confirmação (AD-014; T-SES-05)
     - `reiniciar`, `estado`, `consultar`, `dica`, `ajuda` e `voltar` continuam valendo
297. WHEN o jogador usa `reiniciar` no meio da fase THEN a sessão SHALL voltar ao estado inicial, com histórico vazio e contadores em 0, sem tocar nos selos das outras fases (T-F2-07; REQ-GER-05; RF02; T-SES-04; DEC-15)
     - selos [1, 3], `guardar`, `aceitar`, `reiniciar` → fila E1…E6, pilha, lista e arquivo vazios, histórico vazio e selos [1, 3]
298. WHEN o jogador usa `reiniciar` depois da vitória THEN o Selo 2 SHALL continuar em `selos`, a fase SHALL voltar ao estado inicial em andamento e `confirmacao()` SHALL voltar a `None` até a próxima vitória (AD-014; DEC-15)
299. IF a vitória vem da dica, do Resolver ou de uma custódia jogada fora da sessão da Fase 2, como a da Fase 5, THEN nenhum selo SHALL ser concedido, e `urna_logica/dominio/fase2.py` SHALL NOT importar o Progresso (REQ-GER-12; AMB-06/DEC-06; análogo de T-INT-02)
     - com selos [1], rodar a dica e a BFS da custódia e aplicar a solução de T-F2-02 direto por `aplicar` → selos continua [1]
300. WHEN uma transferência aceita deixa a custódia sem transferência válida e sem vitória THEN `jogar` SHALL devolver ACEITO com o aviso "sem jogadas: desfaça ou reinicie", e a tela SHALL mostrá-lo depois das estruturas (design §6.1; D12)
     - `guardar`, `guardar`, `guardar` → o aviso aparece; `guardar`, `aceitar`, `guardar` → não aparece, porque ACEITAR(E4) vale (T-F2-04)
301. WHEN uma transferência é aceita ou desfeita, a fase é reiniciada ou o jogador usa `estado` THEN a tela de texto SHALL mostrar a fila no formato `frente → [E4 E5 E6] ← fim`, a pilha com um item por linha do topo para a base, "topo" no primeiro e a capacidade 3, a lista no formato `E2 ⇄ E4` com início e fim marcados por `primeiro` e `ultimo`, o arquivo na ordem de entrada, a esperada e as 5 ações mais recentes, da mais antiga para a mais recente (REQ-F2-08; REQ-F2-03, percurso; design §6.3)
     - depois de GUARDAR, ACEITAR, ARQUIVAR: `frente → [E4 E5 E6] ← fim`, pilha só com E1, marcado como topo, lista E2 (início e fim), arquivo E3, "esperada: E4" e o histórico GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3)
     - caso forte, com 6 registros no histórico: depois de GUARDAR, ACEITAR, ARQUIVAR, ACEITAR, RETIRAR, ARQUIVAR aparecem só ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), RETIRAR(E1), ARQUIVAR(E5)
     - vazias: fila `frente → [] ← fim`, pilha "vazia", lista "vazia", arquivo "vazio"; lista completa: "esperada: nenhuma (cadeia completa)"
302. WHEN o jogador usa `consultar` THEN a tela SHALL mostrar a frente da fila, o topo da pilha, a custódia, o arquivo e a esperada, sem mudar nada, sem entrar no histórico e nunca como BLOQUEADO (design §6.1; ep §6.3, consultar o próximo item da fila; RF02)
     - no início: frente E1, topo "pilha vazia" e esperada E2; com a fila vazia, "fila vazia" no lugar da frente
303. WHEN o jogador usa `dica` THEN a tela SHALL mostrar o texto de `dica(s)`, "há solução" ou "sem saída", e nada SHALL entrar no histórico (T-F2-04; D12; AMB-06/DEC-06)
     - `guardar`, `aceitar`, `guardar`, `dica` → "sem saída"; depois `desfazer`, `dica` → "há solução"
304. WHEN a rota devolvida pela BFS da custódia é jogada pela sessão manual desde o estado inicial THEN cada jogada SHALL voltar ACEITO e a última SHALL voltar OBJETIVO (análogo de T-S1-12; design §1 P1; REQ-TST-10)
305. WHEN a partida de T-F2-12 é jogada pela sessão, com a tela de texto depois de cada passo, THEN a Fase 2 (domínio e tela) SHALL chamar da `ListaDupla`, ao menos uma vez cada, `inserir_fim`, `remover_fim`, `buscar`, `iterar`, `primeiro` e `ultimo` (REQ-F2-03; ep §6.2 e §10; REQ-COB-01)
     - conferido com um espião nos métodos da `ListaDupla`; `remover_fim` aparece nos 2 desfazer
306. WHEN T07 fecha THEN `docs/notas/T07.md` SHALL ter a seção "Para explicar na apresentação", com a ideia do desfazer por operação inversa, por que a lista é dupla, o custo O(1) de cada transferência e de cada desfazer e os arquivos e funções onde está o código, e `docs/uso_iag.md` SHALL ter a linha de T07 no formato do EP §14.4 (tasks §0, regras 4 e 5; REQ-F2-06; REQ-IAG-01; REQ-IAG-02; CLAUDE.md)
307. WHEN T07 fecha THEN `tests/test_fase2.py` SHALL ter ao menos um teste de cada caso do ep §6.4 no nível da fase, e `python3 -m unittest` SHALL passar inteiro (REQ-F2-13; ep §6.4)
     - vazia: "pilha vazia", "fila vazia" e "nada a desfazer"; um elemento: o 6º e o 7º passo da solução; vários: pilha cheia e topo errado; remoção do início (`desenfileirar`) e do fim (`remover_fim` no desfazer); tentativas inválidas: as recusas desta fase

### S20: T05 (integração de B) - `resolver s1 bfs` mostra a AVL dos visitados com 17 chaves, altura 5, LL 1, RR 4, LR 1, RL 0 e 7 primitivas, sem mudar rota nem contagens (P1)

Resultado (integração B: depois de T03, em S5, e de S7 e S8 no `main`; antes da onda C): a busca usa `VisitadosAVL` por padrão, T-S0-07 e T-S1-13 passam em `python3 -m unittest tests.test_visitados -v`, e `resolver s0 bfs` e `resolver s1 bfs` imprimem a linha da AVL.

**Acceptance Criteria**

308. WHEN `adicionar(c, no1)` de uma `VisitadosAVL`, importada de `urna_logica.algoritmos.visitados`, recebe uma chave nova THEN a `VisitadosAVL` SHALL devolver `True`, `contem(c)` SHALL passar a `True` e `tamanho()` SHALL crescer 1 (tasks §3, Visitados; design §8.1; AD-002)
309. IF `adicionar(c, no2)` repete uma chave já guardada com `no1` THEN a `VisitadosAVL` SHALL devolver `False`, manter `tamanho()` e continuar com o primeiro pai, `obter(c) is no1` (design §8.1 "uma chave repetida conserva o primeiro pai"; design §3.1; AD-002)
310. WHEN só `(3,1,0,0,6)` foi adicionada THEN `dominado((3,1,0,0,5))` SHALL ser `True` e `dominado((3,1,0,0,6))` também `True`, porque energia igual conta como ≥ (T-AVL-10 "→ dominado"; design §8.2; DEC-04; AMB-04)
311. IF a chave guardada com a mesma configuração tem menos energia, ou o `teto` da consulta é de outra configuração, THEN `dominado` SHALL ser `False`: só `(3,1,0,0,4)` guardada → `dominado((3,1,0,0,5))` = `False`; `(3,1,0,0,6)` e `(3,2,0,0,0)` guardadas → `dominado((3,1,0,0,7))` = `False` (design §8.2; DEC-04)
     - caso forte: `teto(c) is not None` erra o segundo caso (o teto é `(3,2,0,0,0)`); comparar só a configuração, sem a energia, erra o primeiro.
312. WHEN as 17 chaves descobertas pela BFS de S1 são adicionadas, na mesma ordem, a uma `VisitadosLista` e a uma `VisitadosAVL` THEN, para cada uma das 37 chaves do fecho de S1 com E0 = 6 (montado no teste com `sucessores`), `contem` e `dominado` SHALL responder igual nas duas (tasks §3, Visitados; design §7.4; propriedade própria do plano, fora de tasks.md)
313. WHEN a BFS exata roda em S0 (E0 = 4) com uma `VisitadosAVL(ao_evento=f)` THEN a BFS SHALL devolver A-B-D-B-F com 10/10/9/1, `max_fronteira` 4 e a ordem de visita de T-S0-03, e a AVL SHALL terminar com 10 chaves, altura 4, LL 0, RR 1, LR 1, RL 0 e 3 primitivas, com `f` recebendo `rotacao` RR na chave `(0,0,0,0,4)` e depois LR na chave `(2,1,1,0,2)` (T-S0-07; T-S0-03; DEC-22; AD-005; espelho de T-WEB-04)
314. WHEN as chaves de `ordem_descoberta` entram, na mesma ordem, numa `ArvoreBusca` THEN `altura()` SHALL ser 5 para a BFS de S0, 7 para a BFS de S1 e 6 para a DFS de S1 (T-S0-07; design §8.4)
315. WHEN a BFS exata roda em S1 (E0 = 6) com `VisitadosAVL` THEN a BFS SHALL devolver A-B-D-F com 17/11/10/7, `max_fronteira` 7 e a ordem de visita de T-S1-09, e a AVL SHALL terminar com 17 chaves (os descobertos), altura 5, LL 1, RR 4, LR 1, RL 0 e 7 primitivas (T-S1-13; T-S1-09; RF09; REQ-F4-01; REQ-F4-06; DEC-11; AMB-11; DEC-18)
     - caso forte: contar as chaves da AVL como visitados dá 17, não 11 (tasks §5).
316. WHEN a DFS recursiva roda em S1 (E0 = 6) com `VisitadosAVL` THEN a DFS SHALL devolver A-B-A-B-D-F com 16/16/15/5, `prof_max` 6 e a ordem começando `A6 B5 A4 B3 A2 B1 A0 D0(AUT)`, e a AVL SHALL terminar com 16 chaves, altura 5, LL 2, RR 2, LR 0, RL 3 e 10 primitivas (T-S1-13; T-S1-10; DEC-22)
317. WHEN uma busca termina com `VisitadosAVL` THEN `metricas` SHALL trazer `altura_avl`, `rotacoes` e `rotacoes_primitivas` iguais aos de `metricas_indice()`, que na BFS de S1 são 5, `{'LL': 1, 'RR': 4, 'LR': 1, 'RL': 0}` e 7 (tasks §3, Métricas; design §7.8; REQ-MET-01; ep §15.1)
318. WHEN a BFS roda em S1 sem que o chamador escolha os visitados THEN `metricas` SHALL trazer `altura_avl` 5 e `rotacoes_primitivas` 7, porque `VisitadosAVL` é o padrão do solver (RF09; tasks §1; AD-002)
319. WHEN `python3 -m urna_logica resolver s1 bfs` roda THEN a saída SHALL trazer, além da rota A-B-D-F, da ordem de visita e de 17/11/10/7, a linha `AVL dos visitados: 17 chaves, altura 5, rotações LL 1, RR 4, LR 1, RL 0 (7 primitivas)` (RF09; REQ-MET-01; ep §15.1; tasks §1; AD-002)
     - `resolver s0 bfs` → `AVL dos visitados: 10 chaves, altura 4, rotações LL 0, RR 1, LR 1, RL 0 (3 primitivas)`; `resolver s1 dfs` → `AVL dos visitados: 16 chaves, altura 5, rotações LL 2, RR 2, LR 0, RL 3 (10 primitivas)`.
320. WHEN esta fatia termina THEN `docs/notas/T05.md` SHALL ganhar, em "Para explicar na apresentação", a aplicação escolhida (estados visitados do solver, design §8.1) com as três razões do design §4.4 (pior caso O(log n); ordem, que dá `teto` e a dominância; determinismo, sem colisões), como os repetidos ficam sem expandir (BFS de S1: 17 chaves, 7 duplicados, 10 expandidos), os números de S0 e S1 (altura 4 contra 5 sem balanceamento; 5 contra 7) e onde está `VisitadosAVL`, e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-01; REQ-F4-06; RF09; ep §8.1; REQ-IAG-01; tasks §0 regras 4 e 5)

### S21: T08 - S2 resolvido pelo solver, com mecanismo e alcançáveis (P1)

Onda C, depois da integração B (S20: `VisitadosAVL` vira o padrão): `resolver s2 bfs` mostra A-C-E-G-D-F, 55/36/35/21, fronteira 20 e AVL de altura 7, e `resolver s2 dfs` mostra A-B-A-C-E-C-G-D-F e 37/37/36/12.

**Acceptance Criteria**

321. WHEN `carregar_cenario("s2")` roda THEN SHALL devolver (design §7.2, DEC-01, DEC-03, REQ-GER-01, AD-010):
     - os vértices A Central de Auditoria, B Arquivo Norte, C Arquivo Sul, D Unidade Leste (pista `AUT`), E Unidade Oeste (pista `SEQ`), F Centro de Validação (destino), G Arquivo Oeste e H Sala de Controle (mecanismo `PAINEL`);
     - a porta `PAINEL` em B–D, `requisitos_entrada {F: AUT, G: SEQ}` e `E0 = 8`;
     - `x` e `y` inteiros, na caixa 0 0 1200 800, iguais aos de `.specs/features/interface-web/referencia/coordenadas/s2.json`; se esse arquivo ainda não existir quando a fatia começar, a fatia o cria no formato `{"A": [x, y], ...}` (o dono das coordenadas é quem desenha o cenário primeiro);
     - as portas `AUT@DF`, `AUT@FH`, `PAINEL@BD`, `SEQ@CG`, `SEQ@DG` e `SEQ@EG`, nos bits 1, 2, 4, 8, 16 e 32.
322. WHEN o grafo de S2 é examinado THEN SHALL ter 8 vértices, 10 arestas, A com grau 3 e exatamente os caminhos simples A-H-F, A-B-D-F, A-C-G-D-F e A-C-E-G-D-F de A até F (T-S2-01, REQ-F3-03).
323. WHEN o jogador vai de A para H em S2 THEN o estado SHALL ser `(H, ∅, {PAINEL@BD}, 0, 7)`, com a chave `(7,0,4,0,7)`. Os eventos SHALL ser `andar {de: A, para: H, energia: 7}`, `mecanismo {id: PAINEL}` e `porta {id: PAINEL@BD}` (R5, DEC-03, AMB-03, AD-005).
324. WHEN a BFS roda no grafo puro de S2 THEN SHALL devolver A-H-F. O grafo puro é o mesmo grafo pelo `ProblemaGrafo`, sem portas nem pistas. Em S2, `validar_rota(A-H-F)` SHALL recusar no movimento 2 com "porta AUT@FH fechada (requer AUT)" (T-S2-02, REQ-F3-11 (c)).
325. WHEN `validar_rota` roda em S2 THEN SHALL (T-S2-03, T-S2-04, T-S2-05, REQ-F3-11 (b), REQ-F3-12):
     - recusar A-C-G-D-F no movimento 2, com "porta SEQ@CG fechada (requer SEQ)";
     - recusar A-B-D-F no movimento 2, com "porta PAINEL@BD fechada (requer PAINEL)";
     - aceitar A-C-E-G-D-F e A-H-A-B-D-F, com 5 movimentos cada.
326. WHEN as buscas exatas rodam em S2 com `E0 = 8` THEN SHALL devolver (T-S2-06, REQ-GER-07, AD-007):
     - BFS: A-C-E-G-D-F, com 55/36/35/21 e `max_fronteira` 20;
     - DFS recursiva: A-B-A-C-E-C-G-D-F, com 37/37/36/12 e `prof_max` 8;
     - DFS iterativa: a mesma rota e a mesma ordem da recursiva.
327. WHEN `alcancaveis` roda em S2 com `E0` igual a 5, 6, 8 e 10 THEN SHALL dar 41, 63, 130 e 201 estados e 22, 29, 39 e 39 configurações. Com `expandir_objetivo=False`, SHALL dar 41, 61, 122 e 188 estados (T-S2-08, D16).
328. IF S2 começa com `E0 = 4` THEN BFS e DFS SHALL devolver `sucesso` falso (T-S2-09).
329. WHEN os 130 estados alcançáveis de S2 com `E0 = 8` são percorridos THEN cada um SHALL passar nas conferências abaixo (T-S2-10, T-MAP-03, I1–I4):
     - I1–I4 valem;
     - `estado_da_chave` desfaz a chave;
     - os 130 rótulos são distintos;
     - as jogadas recusadas em T-S2-02…04 faltam em `sucessores`.
     - `(H,∅,{PAINEL@BD},0,7)` → só A; `(C,∅,∅,0,7)` → A e E; `(B,∅,∅,0,7)` → só A.
330. WHEN a BFS exata e a DFS exata de S2 usam `VisitadosAVL` THEN a AVL SHALL terminar assim (T-S2-11, DEC-22, REQ-F4-05):
     - BFS: 55 chaves, altura 7, LL 8, RR 3, LR 7, RL 6 (37 primitivas), e altura 13 sem balanceamento;
     - DFS: 37 chaves, altura 6, LL 4, RR 5, LR 1, RL 6 (23 primitivas), e altura 9 sem balanceamento.
331. WHEN o usuário roda `python3 -m urna_logica resolver s2 bfs` THEN a saída SHALL conter "rota: A-C-E-G-D-F", "descobertos 55", "visitados 36", "expandidos 35", "duplicados 21", "max_fronteira 20" e a métrica `altura_avl` 7 (design §7.7 (a), §7.9, REQ-F3-06).
     - `resolver s2 dfs` → "rota: A-B-A-C-E-C-G-D-F" e "prof_max 8".
     - `resolver s2 bfs --arvore` → 40 linhas de nós, "árvore cortada: 40 de 55 nós" e "nós por nível: 1 3 3 7 9 18 14".
     - Cenário desconhecido → "cenário desconhecido: s9 (aceitos: s0, s1, s2, custodia)", pela regra do critério 100.
332. WHEN a fatia fecha THEN `docs/notas/T08.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F3-03, REQ-F3-12, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz:
     - o mapa final e os dois cenários de teste do §7.5;
     - o mecanismo, e por que `portas` entra na chave (DEC-03);
     - os alcançáveis;
     - onde está cada parte.

### S22: T08 - S2 jogável no terminal e selo 3 pela partida manual (P1)

Onda C, depois de S21: em `--texto`, no S2, as três armadilhas voltam BLOQUEADO com o motivo, a rota A-H-A-B-D-F termina em OBJETIVO e concede o selo 3, e `resolver s2 bfs` não concede selo.

**Acceptance Criteria**

333. WHEN o jogador escolhe `s2` na Fase 3 de `--texto` THEN a sessão SHALL começar em `(A, ∅, ∅, 0, 8)`. Estas jogadas SHALL voltar BLOQUEADO (tasks §6, T-S2-02…04, REQ-F3-10):
     - F depois de A-H, com "porta AUT@FH fechada (requer AUT)";
     - D depois de A-B, com "porta PAINEL@BD fechada (requer PAINEL)";
     - G depois de A-C, com "porta SEQ@CG fechada (requer SEQ)".
     - O menu da Fase 3 passa a aceitar `s0`, `s1` e `s2`.
334. WHEN o teste do critério 115 roda com S2 (`E0 = 8`) THEN o fecho jogável SHALL ter 122 estados. Em todos, as jogadas aceitas pela sessão SHALL ser as de `sucessores` (T-INT-01, REQ-TST-10, D16).
335. WHEN a partida manual de S2 chega a F por A-H-A-B-D-F THEN a sessão SHALL conceder o selo 3 (T-INT-02, REQ-GER-12, design §9):
     - `jogar` devolve OBJETIVO;
     - `validar_rota` aceita a trilha;
     - `selo` devolve 3, e os selos passam a [3];
     - a sessão emite `selo {i: 3}`.
     - Caso forte: com `validar_rota` trocado no teste por uma versão que recusa, a mesma partida chega a OBJETIVO sem selo.
336. WHEN a BFS resolve S2 THEN a rota A-C-E-G-D-F SHALL passar em `validar_rota`. Nem a busca nem `resolver s2 …` SHALL conceder selo: um `Progresso` espião não recebe nenhuma chamada a `conceder` (T-INT-02, DEC-15).
337. WHEN o jogador chega a F de novo em S2, depois de `reiniciar` THEN `conceder(3)` SHALL devolver `False`, nenhum evento `selo` SHALL sair e os selos SHALL continuar [3]. Chegar ao objetivo de S0 ou de S1 SHALL não conceder selo (design §9, AD-014, REQ-GER-12).
338. WHEN a fatia fecha THEN `docs/notas/T08.md` SHALL explicar por que o selo 3 refaz a rota com `validar_rota` em vez de confiar na sessão, e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-GER-12, REQ-IAG-01, RF12).

### S23: T08 - dominância no solver e aviso JÁ EXPLORADO na partida (P1)

Onda C, depois de S22: `resolver s2 bfs --politica dominancia` mostra 23/17/16/11 e fronteira 8; na sessão de S2, B volta ACEITO, e A volta ACEITO com o aviso "JÁ EXPLORADO".

**Acceptance Criteria**

339. WHERE a política é `dominancia`, WHEN um sucessor `s'` é gerado THEN a busca SHALL descartá-lo se `visitados.dominado(chave(s'))` (design §8.2, DEC-04, AMB-04):
     - isso acontece quando já existe chave com a mesma configuração `(pos, P, L, k)` e energia ≥ `e(s')`;
     - na `VisitadosAVL`, a consulta usa `teto` e compara o prefixo.
     - Com um `Visitados` espião, a política exata nunca chama `dominado`, e a dominância o chama uma vez por sucessor gerado.
340. WHEN BFS e DFS com dominância rodam THEN SHALL devolver (T-S0-06, T-S1-14, T-S2-07):
     - S0: BFS A-B-D-B-F, 6/6/5/2, `max_fronteira` 2; DFS A-B-D-B-F, 6/6/5/2.
     - S1: BFS A-B-D-F, 11/8/7/6, `max_fronteira` 4; DFS A-B-D-C-E-F, 13/13/12/8.
     - S2: BFS A-C-E-G-D-F, 23/17/16/11, `max_fronteira` 8; DFS A-C-E-C-G-D-F, 17/17/16/9.
341. WHEN o usuário roda `resolver s2 bfs --politica dominancia` THEN a saída SHALL conter "rota: A-C-E-G-D-F", "descobertos 23", "visitados 17", "expandidos 16", "duplicados 11" e "max_fronteira 8" (design §11.1, T-S2-07).
342. IF a política `dominancia` é pedida com `dfs_iterativa` THEN `resolver` SHALL escrever "a DFS iterativa só aceita a política exata" no stderr e sair com 2 (design §11.1, T-S2-07, AD-007, porta P20).
343. WHEN o jogador faz B e depois A na sessão de S2 THEN as duas jogadas SHALL voltar ACEITO: a primeira sem aviso e a segunda com `aviso` "JÁ EXPLORADO". A configuração `(A, ∅, ∅, 0)` já foi ocupada com energia 8 ≥ 6. A CLI SHALL mostrar "ACEITO · JÁ EXPLORADO" (T-F4-05, DEC-04, AMB-04, REQ-F3-10).
     - S1, B e A → o mesmo aviso no A.
     - S0, B, D, B → nenhum aviso, porque B com `AUT` é uma configuração nova.
344. WHEN a sessão decide o aviso THEN SHALL comparar o estado novo com uma `VisitadosAVL` de todo estado ocupado desde o último `reiniciar`, inclusive o inicial, antes de inserir o novo. `desfazer` SHALL não apagar nada dessa memória, e `reiniciar` SHALL zerá-la (D17, RF09, REQ-F4-01).
     - S2 com C, `desfazer`, B, A, C → aviso no A e no último C.
     - Depois de `reiniciar`, B → sem aviso.
345. WHERE a fase tem `dominancia_manual` falso, como a Fase 4, a sessão SHALL nunca dar o aviso "JÁ EXPLORADO"; o mapa tem `dominancia_manual` verdadeiro em todos os cenários (DEC-04).
346. IF a DFS marca visitados só por `(pos, P, L, k)` THEN SHALL devolver `sucesso` falso no grafo A–B, A–C, B–C, C–F, com início A, destino F e `E0 = 2`. Essa DFS é um adaptador escrito no teste. No mesmo grafo, a DFS com chave completa, a DFS com dominância e a BFS SHALL devolver A-C-F (T-F4-06, DEC-04).
347. WHEN o teste de T-F4-11 gera 400 mapas THEN as cinco buscas SHALL concordar, em cada mapa, sobre existir solução: BFS exata, BFS com dominância, DFS recursiva exata, DFS recursiva com dominância e DFS iterativa (T-F4-11 (a), REQ-GER-08):
     - um único `Random(12345)` gera os 400 mapas;
     - o gerador segue o pseudo-código do design §8.2, com avaliação em curto-circuito;
     - cada mapa é montado como dicionário e carregado por `carregar_cenario`.
348. WHEN um desses mapas tem solução THEN as buscas SHALL cumprir (T-F4-11 (b)–(e)):
     - BFS exata e BFS com dominância devolvem rotas do mesmo comprimento, igual ao mínimo da força bruta quando `E0 ≤ 8`;
     - toda rota das cinco buscas passa em `validar_rota`.
     - IF nenhuma busca acha solução THEN a força bruta SHALL também não achar. Nos 400 mapas, a DFS iterativa SHALL repetir a ordem de visita e a rota da recursiva.
349. WHEN o gerador segue o pseudo-código THEN os totais SHALL ser 313 mapas com solução, 245 conferidos pela força bruta e 11 dos 313 perdidos pela DFS com chave sem energia. Dois processos, com `PYTHONHASHSEED` 0 e 1, SHALL dar os mesmos totais (T-F4-11, DEC-21, RNF-04).
350. WHEN a fatia fecha THEN `docs/notas/T08.md` SHALL ter o lema de dominância, por que a energia precisa estar na chave (T-F4-06) e o custo O(log n) do `teto`. `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-07, REQ-IAG-01, REQ-IAG-02, RF12).

### S24: T09 - Fase 4 jogável: pares de estados, rotações e selo 4 (P1)

Onda C, depois de S23 e em paralelo com T10 (S25 a S27): em `--texto`, na Fase 4, a Parte A traz seis pares, todos com "mesma chave?" e dois também com "qual permite entrar em F?"; a Parte B pede LL, RR, LR ou RL a cada desbalanceamento; e o jogador ganha o selo 4 e vê o relatório, com h e fb antes e depois de cada rotação.

**Acceptance Criteria**

351. WHEN `dados/fase4_quiz.json` é carregado THEN SHALL trazer os pares p1…p6, na forma `{id, cenario, rota_a, rota_b, pergunta_f}`, e as sequências `[30,20,10]`, `[10,20,30]`, `[30,10,20]`, `[10,30,20]` e `{"busca": "bfs", "cenario": "s0"}`, sem resposta nenhuma (DEC-12, AMB-12, DEC-17, design §1 P3, porta P45).
     - p1, s1: A-B-A-C-E × A-B-D-C-E, com pergunta de F.
     - p2, s2: A-H-A-H-A-H-A-H × A-H-A-B-D-B-A-H, com pergunta de F.
     - p3, s2: A-B-A × A-H-A.
     - p4, s1: A-B-D × A-C-D.
     - p5, s1: A-B-D-C-E-C × A-C-E-C-D-C.
     - p6, s2: A-B-A-C-E-C × A-C-E-C.
352. IF uma rota de `dados/fase4_quiz.json` é inválida THEN a carga SHALL lançar `ErroCenario` citando o par, o campo, o movimento e o motivo (DEC-12, AMB-12, porta P45).
     - Com a rota_b de p1 trocada por A-C-E-F → "par p1: rota_b inválida no movimento 3: porta AUT@EF fechada (requer AUT)".
353. WHEN um par é avaliado THEN os dois estados SHALL sair de `validar_rota(..., exigir_objetivo=False)`. A fase SHALL calcular as duas chaves, os componentes que diferem (`difere`, com índices a partir de 0) e os destinos de `sucessores` de cada estado (T-F4-01…04, REQ-F4-08, REQ-F3-09, DEC-13, AMB-13).
     - p1: chaves `(4,2,0,0,2)` × `(4,3,3,0,2)`; `difere` [1, 2]; destinos [C] × [C, F].
     - p2: chaves `(7,0,4,0,1)` × `(7,1,7,0,1)`; `difere` [1, 2]; destinos [A] × [A, F].
     - p3: chaves `(0,0,0,0,6)` × `(0,0,4,0,6)`; `difere` [2]; destinos [B, C, H] nos dois.
     - p4: chave `(3,1,3,0,4)` nos dois; `difere` []; destinos [B, C, F].
     - p5: chave `(2,3,3,0,1)` nos dois; `difere` []; destinos [A, D, E].
     - p6: chaves `(2,2,56,0,3)` × `(2,2,56,0,5)`; `difere` [4]; destinos [A, E, G] nos dois.
354. WHEN a BFS exata de S1 gera `(D,{AUT},e4)` pela segunda vez, a partir de C THEN SHALL contá-lo como duplicado, com `duplicado {chave: (3,1,3,0,4), de: 2}`, e expandi-lo uma vez só (T-F4-03, REQ-F4-06, RF08).
355. WHEN a Fase 4 começa THEN o estado SHALL estar na Parte A, "O estado que parece igual" (o enigma do ep.txt §8.2), no par 1 de 6: `(E,{SEQ},e2)` pela rota A-B-A-C-E e `(E,{AUT,SEQ},e2)` pela rota A-B-D-C-E, com a pergunta "mesma chave?" e as chaves ocultas. A resposta certa SHALL ser `RESPONDER_CHAVE {resposta: "diferente"}`: as chaves são `(4,2,0,0,2)` e `(4,3,3,0,2)`, e as saídas, [C] e [C, F]. A tela SHALL mostrar o sobretítulo "FASE 4 · O COFRE DOS ESTADOS" e a abertura, com as linhas 457–460 do ep.txt (T-F4-01, T-F4-08, DEC-12, AMB-12, SUG-04, ep.txt §8).
356. WHEN o jogador responde certo THEN `jogar` SHALL devolver ACEITO e revelar as chaves, `difere` e os movimentos. Nos pares com `pergunta_f`, a pergunta seguinte SHALL ser "qual permite entrar em F?", e a resposta certa é o estado com `AUT` (T-F4-08, DEC-12, D19).
     - p1: `RESPONDER_CHAVE {resposta: "diferente"}` → ACEITO; `RESPONDER_F {estado: 2}` → ACEITO.
357. IF o jogador responde errado THEN `jogar` SHALL devolver BLOQUEADO, com as duas chaves e os movimentos de cada estado, sem mudar o estado nem o histórico. A próxima resposta certa SHALL contar o par como acertado (T-F4-08, REQ-GER-04, design §8.4).
     - p1, `mesma` → "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]".
     - p4, `diferente` → "iguais: (3,1,3,0,4) × (3,1,3,0,4); saídas [B, C, F] × [B, C, F]".
     - p1, `RESPONDER_F {estado: 1}` → "só o estado 2 entra em F: saídas [C] × [C, F]".
358. WHEN as respostas certas são calculadas THEN SHALL vir só de `chave` e de `sucessores`, no domínio. `saidas()` da Fase 4 SHALL listar as respostas possíveis com `ok` e `motivo` `None`, sem revelar a certa (design §1 P3, DEC-25).
     - Caso forte: num arquivo de teste com a rota_a e a rota_b de p1 trocadas, a resposta certa de F passa a ser o estado 1.
359. IF a ação não cabe no momento THEN `jogar` SHALL devolver BLOQUEADO com uma destas mensagens (D19, REQ-GER-04, RNF-03):
     - `PROXIMO_PAR` antes de terminar o par → "responda o par atual primeiro".
     - `PROXIMO_PAR` depois de p6 → "não há mais pares".
     - `RESPONDER_F` antes da resposta da chave → "responda a pergunta atual: mesma chave?".
     - resposta a um par já terminado → "par já respondido: peça o próximo par".
     - ação da Parte B com a Parte A aberta, e o inverso → "abra a Parte B" e "abra a Parte A".
     - `INSERIR_PROXIMA` com rotação pendente → "identifique a rotação: LL, RR, LR ou RL".
     - identificação sem rotação pendente → "nenhuma rotação pendente".
     - `INSERIR_PROXIMA` depois da última sequência → "todas as sequências já foram inseridas".
360. WHEN `ESCOLHER_PARTE {parte: "B"}` e depois `INSERIR_PROXIMA` são jogados THEN a fase SHALL inserir a próxima chave da sequência atual numa AVL. No fim de uma sequência, a fase SHALL começar a seguinte com a árvore vazia (design §4.4, §8.4, REQ-F4-04, AD-015).
     - `[30,20,10]` dá LL em 30; `[10,20,30]`, RR em 10; `[30,10,20]`, LR em 30; `[10,30,20]`, RL em 10.
     - As quatro terminam com raiz 20 e altura 2.
361. WHEN uma inserção desbalanceia a árvore THEN a fase SHALL guardar `pendente {no, fb, nos}`, o retrato da árvore antes da rotação, com `h` e `fb` de cada nó, e SHALL aceitar só `IDENTIFICAR_ROTACAO` até a resposta certa (design §8.4, REQ-F4-05, AD-005).
     - `[10,30,20]` antes da rotação: 10 com h 3 e fb −2; 30 com h 2 e fb +1; 20 com h 1 e fb 0.
362. IF o jogador responde LL em `[10,30,20]` THEN `jogar` SHALL devolver BLOQUEADO com "fb(10) = −2 e fb(30) = +1 → caso RL". A resposta RL SHALL ser aceita e emitir `rotacao {caso: RL, no: 10}` e `arvore {nos}` (T-F4-09).
363. WHEN a quinta sequência insere as chaves da BFS exata de S0 THEN SHALL haver 11 tentativas, na ordem dos eventos `descobrir` e `duplicado`: um RR em `(0,0,0,0,4)` na 6ª e um LR em `(2,1,1,0,2)` na 8ª. O jogo SHALL pedir a identificação de cada um (T-F4-12, T-S0-07).
     - Recusa no RR: "fb((0,0,0,0,4)) = −2 e fb((1,0,0,0,3)) = −1 → caso RR".
     - Recusa no LR: "fb((2,1,1,0,2)) = +2 e fb((1,1,1,0,1)) = −1 → caso LR".
364. WHEN a 10ª tentativa da quinta sequência insere `(2,1,1,0,0)`, já na árvore, THEN `jogar` SHALL devolver ACEITO com o aviso "estado já registrado — não será expandido". A árvore SHALL ficar como estava, e o evento `repetida {chave}` SHALL sair (design §8.4, REQ-F4-06, REQ-TST-08).
365. WHEN a Parte A está toda certa e cada caso (LL, RR, LR e RL) teve um acerto THEN `jogar` SHALL devolver OBJETIVO, e o selo 4 SHALL ser concedido, qualquer que seja a ordem das partes (T-F4-08, AD-015, REQ-GER-12).
     - Caso forte: 5 pares certos e os quatro casos → sem selo.
     - 6 pares certos e só LL, RR e LR → sem selo.
     - Parte B inteira antes da Parte A → o selo sai no último par.
366. WHEN o jogador pede `desfazer` na Fase 4 THEN a sessão SHALL voltar ao estado anterior, inclusive a árvore da Parte B, com o mesmo retrato `nos`. `reiniciar` SHALL voltar ao par 1 e à primeira sequência, sem tocar os selos. Depois do OBJETIVO, valem as regras do critério 109 (REQ-GER-05, REQ-GER-06, DEC-05, AD-014).
     - Depois da 3ª inserção de `[30,20,10]`, com a rotação pendente, `desfazer` → árvore com 30 e 20, sem pendência.
367. WHEN o jogador pede `relatorio` THEN a Fase 4 SHALL mostrar, para `[10,20,30,40,50,25]` (T-F4-10, REQ-F4-09, REQ-F4-03, REQ-F4-05):
     - as rotações RR em 10, RR em 30 e RL em 20, cada uma com `h` e `fb` de cada nó antes e depois;
     - a árvore final `30(20(10,25),40(—,50))`, com altura 3;
     - `buscar(25)` achado em 3 passos e `buscar(35)` não achado depois de 2 passos;
     - os 7 duplicados não expandidos da BFS exata de S1.
     - Caso forte: no "antes" do RR em 30, os nós 30 e 20 aparecem com fb −2, e o relatório nomeia 30, o nó desbalanceado mais baixo.
368. WHEN o usuário escolhe `4` no menu de `--texto` THEN a Fase 4 SHALL aceitar estes comandos e mostrar a árvore com `h` e `fb` de cada nó (design §11.2, REQ-GER-09, REQ-F4-05):
     - `parte a` e `parte b`;
     - `mesma`, `diferente`, `qual 1` e `qual 2`;
     - `proximo`, `inserir`, `ll`, `rr`, `lr`, `rl` e `relatorio`;
     - os comandos da fase.
     - O script `4`, `mesma`, `diferente`, `qual 2` → BLOQUEADO "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]", ACEITO e ACEITO.
     - Opção `9` → "opção inválida: escolha 1, 2, 3, 4 ou 0", pela regra do critério 116.
369. WHEN o teste estático varre `dominio/fase4.py` THEN SHALL achar zero `sorted(`, `.sort(`, `set(`, `frozenset(` e literal ou compreensão de conjunto. Todo texto mostrado pela fase SHALL vir de `fase4.MENSAGENS` (D18, CLAUDE.md, RNF-02).
370. WHEN a fatia fecha THEN `docs/notas/T09.md` SHALL ter a seção "Para explicar na apresentação", e `docs/uso_iag.md` SHALL ganhar a linha da fatia (REQ-F4-01, REQ-F4-07, REQ-IAG-01, REQ-IAG-02, RF12). A seção traz:
     - a aplicação da AVL e por quê;
     - a complexidade de busca e inserção em função da altura: O(h), com h ≤ 1,44 log₂(n+2);
     - as quatro rotações;
     - a chave que separa estados que parecem iguais;
     - onde está cada parte.

### S25: T10 - o lote "Verídia-Centro" vira E1…E6 e a cadeia [E2, E4, E1, E6], e "Verídia-Norte" é recusado (P1)

Um teste de domínio escolhe o lote, ordena pela regra de auditoria e recebe as evidências e a cadeia derivadas dos dados; lotes de teste alterados mudam a cadeia (Onda C, depois de T08, em paralelo com T09).

**Acceptance Criteria**

371. WHEN a Fase 5 lê `urna_logica/dados/lotes_fase5.csv` THEN SHALL oferecer exatamente os lotes "Verídia-Centro" e "Verídia-Norte", nessa ordem, a do arquivo, com o cabeçalho `lote,id_registro,zona,secao,opcao,timestamp,status` e `opcao` só de `OPC-1` a `OPC-5`. (DEC-14; AMB-14; DEC-16; REQ-IAG-02; design §10.2)
     - "Verídia-Centro": as 12 linhas da tabela do design §10.2, na ordem dela, com `opcao` em ciclo de `OPC-1` a `OPC-5`; "Verídia-Norte": as mesmas 12 mais a 13ª, `VR-0107,02,021,OPC-2,17:50:00,PENDENTE`, para a recusa vir do id e não de uma linha idêntica.
372. IF o jogador seleciona o lote "Verídia-Norte" THEN a Fase 5 SHALL responder BLOQUEADO com "id VR-0107 repetido" e continuar na etapa de lote, sem lote escolhido. (T-F5-01; DEC-14; REQ-GER-04)
     - lote "Verídia-Sul", que não está no arquivo → BLOQUEADO com "lote desconhecido: Verídia-Sul".
373. WHEN o jogador seleciona "Verídia-Centro" THEN a Fase 5 SHALL aceitar o lote com 12 registros, na ordem do arquivo, e passar à etapa de ordenação. (DEC-14; REQ-F5-01; design §10.1)
374. WHEN o lote "Verídia-Centro" é ordenado pela regra de auditoria `zona, secao, timestamp` com Bubble, Merge ou Quick THEN a etapa SHALL aceitar (`primeiro_erro` nulo e `conservado` verdadeiro) e as evidências E1…E6 SHALL ser VR-0107, VR-0112, VR-0103, VR-0110, VR-0101 e VR-0105. (T-F5-02; REQ-F5-01; REQ-F5-11; design §10.3)
     - ordem pela chave total [derivado]: VR-0109, VR-0107, VR-0112, VR-0102, VR-0103, VR-0111, VR-0110, VR-0101, VR-0106, VR-0104, VR-0105, VR-0108; o único empate total, VR-0101 com VR-0106, não muda rótulo porque VR-0106 é PENDENTE.
375. IF o jogador ordena o lote com um critério diferente da regra de auditoria THEN a etapa SHALL responder BLOQUEADO com o texto do primeiro erro, no formato da Fase 1, e continuar na ordenação. (design §5.3; REQ-F5-01; REQ-GER-04)
     - Merge ou Bubble com `zona` → `primeiro_erro` 2 e "VR-0103 (01/013) antes de VR-0109 (01/011): seção" [derivado]; caso forte, `zona, secao` → `primeiro_erro` 0 e "VR-0107 (01/011/17:41:30) antes de VR-0109 (01/011/17:12:00): horário" [derivado].
376. WHEN a ordenação do lote é aceita THEN a Fase 5 SHALL derivar a cadeia [E2, E4, E1, E6], os locais [J, I, K, L] e as arquivadas E3 e E5, tomando as evidências com seção hospedada no mapa (011 → K, 012 → J, 021 → I, 031 → L) e ordenando-as com o `merge_sort` do projeto por `(timestamp, id_registro)`. (T-F5-03; REQ-F5-03; REQ-F5-11; design §10.3)
377. IF um lote de teste troca os horários de VR-0107 e VR-0112 THEN a cadeia derivada SHALL ser [E1, E4, E2, E6], com locais [K, I, J, L] [derivado]. (REQ-F5-03; design §10.3)
     - prova que a cadeia não está escrita no código: o T-F5-03 sozinho passa com [E2, E4, E1, E6] fixo.
378. IF um lote de teste põe VR-0110 (E4) às 17:05:00, o mesmo horário de VR-0112 (E2) THEN a cadeia derivada SHALL ser [E4, E2, E1, E6], com locais [I, J, K, L], porque o desempate é por `id_registro` (VR-0110 antes de VR-0112) [derivado]. (REQ-F5-11; design §10.3)
     - desempate pelo rótulo E daria [E2, E4, E1, E6]: o caso separa as duas leituras.
379. IF um lote de teste traz dois registros DIVERGENTE com a mesma `zona`, `secao` e `timestamp`, VR-0002 antes de VR-0001 no arquivo THEN os rótulos SHALL seguir a chave total, E1 = VR-0001 e E2 = VR-0002, com Bubble, Merge e Quick. (REQ-F5-11; design §10.3, "chave total")
     - o T-F5-02 não pega esse erro: o único empate total do lote real envolve um registro PENDENTE.

### S26: T10 - `python3 -m urna_logica resolver s3 bfs` imprime A-C-E-C-J-I-J-K-L-G-D-F com 1 444/1 146/1 145/2 020 (P1)

S3 nasce do lote padrão, o solver o resolve pelas mesmas regras da sessão, e a cadeia vira restrição do mapa (Onda C, depois de S25). Contagens no formato descobertos/visitados/expandidos/duplicados (design §7.8). Cada `resolver s3` termina em menos de 5 s (RNF-05).

**Acceptance Criteria**

380. WHEN S3 é montado com o lote "Verídia-Centro" THEN o cenário SHALL ter 12 vértices, 19 arestas, E0 = 14, `requisitos_objetivo` [AUT], cadeia [E2, E4, E1, E6] e locais {E2: J, E4: I, E1: K, E6: L}, vindos da derivação, enquanto `urna_logica/dados/cenario_s3.json` SHALL gravar `"cadeia": []` e `"locais_cadeia": {}`. (REQ-F5-01; REQ-F5-03; REQ-IAG-02; design §10.4; AD-009)
     - vértices novos: I "Escola Aurora" (seção 021), J "Escola Brisa" (012), K "Ginásio Cedro" (011) e L "Biblioteca Duna" (031), nomes fictícios; arestas novas A–I, B–I, I–J, C–J, J–K, E–K, K–L, G–L (porta SEQ) e H–L; cada vértice com `x` e `y` na caixa 0 0 1200 800, iguais aos de `.specs/features/interface-web/referencia/coordenadas/s3.json`, que a fatia cria no formato `{"A": [x, y], ...}` se ainda não existir (AD-010).
381. WHEN `python3 -m urna_logica resolver s3 bfs` roda THEN o sistema SHALL imprimir a rota A-C-E-C-J-I-J-K-L-G-D-F, 11 movimentos, energia gasta 11, descobertos 1 444, visitados 1 146, expandidos 1 145, duplicados 2 020, max_fronteira 320 e `tempo_ms`, e sair com código 0 [oráculo]. (T-F5-04; RF10; REQ-F5-04)
382. WHEN `python3 -m urna_logica resolver s3 dfs` roda THEN o sistema SHALL imprimir A-B-A-B-I-J-I-A-C-E-K-L-G-D-F, 14 movimentos, energia gasta 14, descobertos 985, visitados 985, expandidos 984, duplicados 1 238, prof_max 14 e `tempo_ms` [oráculo]. (T-F5-04; REQ-F5-08; RF10)
383. WHERE a política é dominância, WHEN S3 é resolvido THEN a BFS SHALL devolver A-C-E-C-J-I-J-K-L-G-D-F com 271/242/241/463 e max_fronteira 47, e a DFS SHALL devolver A-B-I-J-C-A-I-A-C-E-K-L-G-D-F com 331/331/330/351 [oráculo]. (T-F5-15; REQ-F5-06)
384. WHEN os estados alcançáveis de S3 com E0 = 14 são enumerados THEN SHALL haver 2 074 chaves e 304 configurações [oráculo]. (T-F5-15; REQ-F5-06)
385. WHEN as quatro rotas que o solver devolve em S3 (BFS e DFS, exata e dominância) passam por `validar_rota` THEN as quatro SHALL ser aceitas, com 11, 14, 11 e 14 movimentos. (REQ-F5-03; REQ-TST-10; design §10.4)
     - pega o solver que acha "uma rota" sem respeitar a cadeia (tasks §5, "verificar só 'achou uma rota'").
386. WHEN `validar_rota` roda em S3 com A-I-J-I-J-K-L-H-A-B-D-F THEN SHALL aceitar a rota, com 11 movimentos. (T-F5-05)
387. IF `validar_rota` roda em S3 com A-I-J-K-L THEN SHALL recusar com "rota termina fora do objetivo"; com A-I-J-I-J-K-L-H-F, SHALL recusar no movimento 8 com "porta AUT@FH fechada (requer AUT)". (T-F5-06; AD-008)
388. WHEN, numa `SessaoManual` sobre S3, a ficha entra em F com AUT e k < 4 THEN o movimento SHALL ser ACEITO, a fase SHALL continuar e o `aviso` SHALL ser "cadeia incompleta: faltam " seguido de `cadeia[k:]`, separada por ", ". (T-F5-07; design §10.4)
     - A-H-A-B-D-F (k = 0) → "cadeia incompleta: faltam E2, E4, E1, E6"; A-C-J-I-A-H-A-B-D-F (k = 2) → "cadeia incompleta: faltam E1, E6" [derivado]; caso forte, A-H-A-B-D-F-D-F → o último movimento sai ACEITO com "JÁ EXPLORADO; cadeia incompleta: faltam E2, E4, E1, E6" [derivado].
389. WHERE a sessão tem observador, WHEN a ficha chega ao local de `cadeia[k]` THEN o mapa SHALL emitir `{"t": "cadeia", "evidencia": <rótulo>, "k": <k novo>}` depois de `andar` e de `pista`, `mecanismo` e `porta`, se houver, e um local visitado fora da vez SHALL NOT emitir `cadeia`. (AD-005; design §10.4; design §11.5)
     - A-C-J → em J, `{"t": "cadeia", "evidencia": "E2", "k": 1}`; A-I → nenhum `cadeia`, porque a vez é de E2.
390. WHEN a árvore de S3 sem controle de visitados é gerada até a profundidade 9 THEN os níveis 0…9 SHALL ter 1, 4, 10, 32, 91, 279, 828, 2 537, 7 691 e 23 740 nós [oráculo]. (T-F4-07; REQ-F5-10; design §7.7; AD-009)
391. WHEN `python3 -m urna_logica resolver s3 bfs --arvore` roda THEN o sistema SHALL imprimir a contagem de nós por profundidade, no lugar do texto indentado: 1, 4, 7, 16, 29, 53, 81, 117, 158, 203, 238, 269 e 268 nas profundidades 0…12, soma 1 444 [derivado; a soma é do oráculo]. (REQ-F5-09; design §7.7 (b))
     - com `dfs`: 1, 1, 1, 1, 2, 6, 11, 22, 38, 60, 90, 128, 169, 213 e 242 nas profundidades 0…14, soma 985 [derivado].
392. WHEN a BFS exata resolve S3 THEN a impressão SHALL mostrar a contagem de visitados (1 146) e os 20 primeiros estados da ordem de visita, cujas posições começam por A, B, C, H e I, e o resultado SHALL guardar a ordem completa [derivado: as 5 primeiras posições]. (RF07; RF10; design §7.5)
393. IF S3 começa com E0 = 10 THEN BFS e DFS SHALL devolver SEM_SOLUCAO (`sucesso` falso); com E0 = 11, BFS e DFS SHALL devolver A-C-E-C-J-I-J-K-L-G-D-F [derivado]. (REQ-F5-04; REQ-GER-07; design §10.4)
     - a rota mínima tem 11 movimentos: com 10 falta energia para ela; um solver que ignore a energia acharia rota com E0 = 10.
394. WHEN cada um dos 2 074 estados do fecho jogável de S3 (a partir de A, com E0 = 14) é reproduzido na `SessaoManual` THEN as ações aceitas, testando `MOVER(v)` para os 12 vértices, SHALL ser as mesmas de `sucessores` [derivado: 2 074]. (T-INT-01 estendido a S3; REQ-TST-10; REQ-F5-03)
395. WHEN S3 é montado com o lote de horários de VR-0107 e VR-0112 trocados THEN a BFS SHALL devolver A-C-E-K-J-I-J-K-L-G-D-F (11 movimentos) e `validar_rota` SHALL recusar A-C-E-C-J-I-J-K-L-G-D-F com "rota termina fora do objetivo" (k = 1); com o lote de VR-0110 às 17:05:00, a BFS SHALL devolver A-I-J-C-E-K-L-G-D-F (9 movimentos) [derivado]. (REQ-F5-03; design §10.3)
396. WHEN `python3 -m urna_logica resolver s3 bfs` e `python3 -m urna_logica resolver s3 dfs` rodam, cada um num processo novo, THEN cada processo SHALL sair com código 0 em menos de 5 s de relógio, medidos pelo teste com `time.perf_counter` em volta do subprocesso, e o `tempo_ms` impresso SHALL ficar abaixo de 1 000. (RNF-05; T-F5-04; REQ-MET-01; design §10.4)
     - o design §10.4 dá menos de 0,1 s por busca no oráculo; os 5 s cobrem a partida do interpretador, as três execuções da mediana (porta P19) e uma máquina mais lenta, e os tempos medidos vão para as limitações do relatório técnico (T14).

### S27: T10 - a Fase 5 jogada no domínio dá "consistente", o selo 5 e o Cofre aberto (P1)

Um script de ações joga lote → ordenação → custódia → rota e recebe o relatório com os 7 itens ✓ e o selo 5; as três adulterações deixam o selo pendente; o Cofre abre só com os cinco selos (Onda C, depois de S26).

**Acceptance Criteria**

397. WHEN a sessão da Fase 5 começa THEN o `estado` SHALL ter `etapa` "LOTE", `lotes` ["Verídia-Centro", "Verídia-Norte"], `lote`, `ordenacao`, `evidencias`, `cadeia`, `locais`, `custodia`, `rota` e `relatorio` nulos, `historico` vazio e `concluida` falso. (REQ-F5-01; RF02; design §10.1)
398. IF a sessão recebe uma ação que não é da etapa atual THEN SHALL responder BLOQUEADO com "ação fora da etapa: <tipo> (etapa atual: <etapa>)" e não mudar o estado. (RNF-03; REQ-GER-04; design §10.1)
     - `MOVER` C na etapa de lote → "ação fora da etapa: MOVER (etapa atual: lote)"; `ORDENAR` na custódia → "ação fora da etapa: ORDENAR (etapa atual: custódia)".
399. WHEN a etapa de custódia começa THEN a fila SHALL ter E1…E6 na ordem de auditoria, o alvo SHALL ser [E2, E4, E1, E6], a pilha SHALL ter capacidade 3 e um `ACEITAR` logo de início SHALL ser recusado com "E1 não é a próxima da cadeia (esperada: E2)". (REQ-F5-01; T-F2-01; T-F2-09; design §10.1)
400. WHEN a custódia termina com a lista igual ao alvo e a fila e a pilha vazias THEN a própria sessão da Fase 5 SHALL emitir a confirmação ("Verídia-Centro", ("E1", "E2", "E3", "E4", "E5", "E6"), ("E2", "E4", "E1", "E6"), ("E2", "E4", "E1", "E6")) e passar à etapa de rota em S3, com a ficha em A e energia 14. (REQ-F5-01; design §10.5; tasks §3 Custódia)
401. WHEN, a partir de `selos` [1, 2, 3, 4], a sessão recebe `SELECIONAR` "Verídia-Centro"; `ORDENAR` merge com `zona, secao, timestamp`; `GUARDAR`, `ACEITAR`, `ARQUIVAR`, `ACEITAR`, `ARQUIVAR`, `RETIRAR`, `ACEITAR`; e `MOVER` C, E, C, J, I, J, K, L, G, D, F THEN o último movimento SHALL dar OBJETIVO, o relatório SHALL ser "consistente" com os 7 itens ✓ e `selos` SHALL ficar [1, 2, 3, 4, 5]. (T-INT-03; T-F5-08; REQ-F5-01; REQ-F5-02; REQ-F5-07; REQ-GER-12)
402. WHEN o relatório de encerramento é emitido THEN `conferir` SHALL devolver 7 itens, nesta ordem, cada um com ✓ ou ✗ e motivo: "lote aceito", "lote na ordem de auditoria e conservado", "evidências derivadas = 6", "cadeia derivada pela regra", "confirmação de custódia", "lista de custódia = cadeia" e "rota"; o veredito SHALL ser "consistente" se e somente se os 7 são ✓, e "inconsistente" nos demais casos. (REQ-F5-02; design §10.5)
     - item ✓ tem motivo vazio; o item "rota" refaz a rota com `validar_rota` e a cadeia derivada (D antes de F, G só com SEQ, locais na ordem, energia ≥ 0).
403. IF a confirmação traz o id "Verídia-Norte" THEN o item "confirmação de custódia" SHALL ser ✗ com "confirmação de outro lote: Verídia-Norte (esperado: Verídia-Centro)", o relatório SHALL ser "inconsistente" e o selo 5 SHALL ficar pendente, mesmo com a rota A-C-E-C-J-I-J-K-L-G-D-F. (T-F5-11; REQ-F5-02)
404. IF a lista de custódia da confirmação é [E2, E4, E1] THEN o item "lista de custódia = cadeia" SHALL ser ✗ com "lista de custódia ≠ cadeia: falta E6" e o selo 5 SHALL ficar pendente. (T-F5-12; REQ-F5-02)
405. IF a rota conferida é A-C-E-C-J-I-J-K-L-H-F THEN o replay SHALL recusar no movimento 10 com "porta AUT@FH fechada (requer AUT)", o item "rota" SHALL ser ✗ com "movimento 10: porta AUT@FH fechada (requer AUT)" e o selo 5 SHALL ficar pendente. (T-F5-13; REQ-F5-02; AD-008)
406. IF o lote, o vetor, as evidências ou a cadeia entregues a `conferir` não batem com a derivação THEN o item correspondente SHALL ser ✗ com o motivo e o relatório SHALL ser "inconsistente". (REQ-F5-02; design §10.5)
     - lote "Verídia-Norte" → "lote aceito" ✗ com "id VR-0107 repetido"; vetor ordenado só por `zona` (Merge) → "lote na ordem de auditoria e conservado" ✗ com "VR-0103 (01/013) antes de VR-0109 (01/011): seção"; vetor sem VR-0108 → o mesmo item ✗ com "vetor não conserva o lote"; lote com VR-0105 CONFERIDO → "evidências derivadas = 6" ✗ com "evidências derivadas: 5 (esperado: 6)"; cadeia [E2, E4, E6, E1] → "cadeia derivada pela regra" ✗ com "cadeia E2, E4, E6, E1 ≠ derivada E2, E4, E1, E6".
407. WHEN o relatório é emitido depois da rota A-C-E-C-J-I-J-K-L-G-D-F THEN `relatorios/relatorio_final.py` SHALL mostrar a rota do jogador com 11 movimentos e energia gasta 11; a BFS exata em S3 com 11 movimentos, 1 444/1 146/1 145, `tempo_ms` (mediana de r = 3), altura da AVL 13 (26 sem balanceamento, pela `ArvoreBusca` de T05, design §4.4) e rotações LL 474, RR 66, LR 161 e RL 104 (1 070 primitivas); e a DFS exata com 14 movimentos, 985/985/984, `tempo_ms`, altura 12 e LL 49, RR 247, LR 104 e RL 119 (742 primitivas) [oráculo]. (REQ-F5-04; RF10; REQ-MET-01; design §10.5 e §8.4)
408. WHEN o relatório é emitido THEN a tabela BFS × DFS SHALL ter 8 linhas, que entram na ordem (S2, S3) × (BFS, DFS) × (exata, dominância) e saem ordenadas pelo `merge_sort` do projeto por `expandidos` crescente: S2 BFS dominância 16, S2 DFS dominância 16, S2 BFS exata 35, S2 DFS exata 36, S3 BFS dominância 241, S3 DFS dominância 330, S3 DFS exata 984 e S3 BFS exata 1 145 [oráculo nos números]. (T-F5-10; REQ-F5-05; REQ-F5-11)
     - caso forte: o empate 16/16 fica na ordem de entrada, BFS antes de DFS; uma ordenação instável ou por nome pode trocar as duas linhas.
409. WHEN o relatório é "consistente" THEN a sessão SHALL conceder o selo 5 uma única vez e, com observador, emitir `{"t": "selo", "i": 5}` depois dos eventos do último movimento e `{"t": "cofre", "aberto": true}` logo em seguida. (T-F5-08; DEC-02; REQ-GER-12; AD-005)
410. IF o relatório é "inconsistente" THEN `selos` SHALL continuar [1, 2, 3, 4] e nem `selo` nem `cofre` SHALL ser emitido. (T-F5-11; T-F5-12; T-F5-13; DEC-02)
411. WHILE a Fase 5 está encerrada, WHEN o jogador tenta qualquer ação ou `desfazer` THEN a sessão SHALL recusar com "fase concluída", e o estado, o relatório e o selo 5 SHALL continuar iguais. (AD-014; T-SES-05)
412. WHEN o jogador usa `reiniciar` na Fase 5 THEN a sessão SHALL voltar à etapa de lote, sem lote escolhido e com histórico vazio, e `selos` SHALL continuar igual, inclusive o 5, se já ganho. (REQ-GER-05; RF02; AD-014; design §9)
413. WHEN o jogador usa `desfazer` na custódia ou na rota THEN a sessão SHALL desfazer só a última ação da etapa atual (operação inversa na custódia, estado anterior na rota) e, sem ação na etapa, SHALL responder "nada a desfazer", sem voltar à etapa anterior. (REQ-GER-06; DEC-05; T-SES-03)
     - logo depois do `ACEITAR` que vence a custódia, a etapa já é a rota: `desfazer` → "nada a desfazer"; na rota, C, E e `desfazer` → ficha em C, energia 13.
414. WHEN o jogador usa `estado` na Fase 5 THEN a sessão SHALL mostrar a etapa atual e, na rota, também posição, pistas, portas liberadas, energia e as evidências da cadeia já alcançadas e as que faltam. (RF02; design §11.2)
     - na rota, depois de C e J: posição J, energia 12, alcançada E2, faltam E4, E1, E6.
415. WHEN o Cofre de Verificação é consultado THEN `cofre_aberto()` SHALL ser verdadeiro só com `selos` [1, 2, 3, 4, 5], com o texto "Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente.", e fechado o texto SHALL listar os selos que faltam. (T-F5-09; REQ-GER-11; DEC-15; ep §2.2)
     - [1, 2, 3, 4] → "falta: selo 5"; [] → "faltam: selos 1, 2, 3, 4, 5".
416. WHEN os selos que faltam são escritos THEN o texto SHALL ser "falta: selo <n>" com um só e "faltam: selos " seguido dos números em ordem crescente, separados por ", ", com dois ou mais. (T-F5-09; T-F5-14; design §9)
     - Cofre com [2, 4] → "faltam: selos 1, 3, 5"; Fase 5 com [1, 2] → "faltam: selos 3, 4".
417. WHEN T10 termina THEN `docs/notas/T10.md` SHALL explicar, em "Para explicar na apresentação": a cadeia vem dos dados (filtro DIVERGENTE e Merge Sort por `(timestamp, id_registro)`), entra no estado como k e multiplica o espaço por até o tamanho da cadeia + 1 = 5; o relatório pega lote, custódia e rota adulterados; e por que o solver para na primeira solução (a BFS testa o objetivo ao desenfileirar, DEC-18). (REQ-F5-06; REQ-F5-10; REQ-IAG-02)

### S28: T11 - selos [1, 2, 3, 4] salvos em `demo` liberam a Fase 5 em outro processo (P1)

`dominio/progresso.py` fica completo: log em `ListaDupla`, trava da Fase 5, salvar e carregar com validação; um arquivo corrompido é recusado e nada muda (depois de T09, em S24, e de T10, em S25 a S27).

**Acceptance Criteria**

418. WHEN um `Progresso` novo é criado THEN `selos` SHALL ser [], `fase5_liberada()` e `cofre_aberto()` SHALL ser falsos e o log SHALL ser uma `ListaDupla` vazia. (DEC-15; AD-006; tasks §3 Progresso; design §4.3)
419. WHEN `fase5_liberada()` é consultado THEN SHALL ser verdadeiro com os selos 1 a 4 e, sem eles, falso, com o motivo dos faltantes. (T-F5-14; DEC-02; DEC-15)
     - [1, 2, 3] → "falta: selo 4"; [1, 2] → "faltam: selos 3, 4"; [] → "faltam: selos 1, 2, 3, 4"; [1, 2, 3, 4] → liberada.
420. IF `conceder(5)` é chamado sem os selos 1 a 4 THEN o `Progresso` SHALL recusar e manter `selos`. (DEC-02)
     - [1, 2, 3] → continua [1, 2, 3]; [1, 2, 3, 4] → [1, 2, 3, 4, 5].
421. WHEN `NOMES_SELOS` de `dominio/progresso.py` é lido THEN SHALL ser "Arquivo", "Custódia", "Rota", "Estados" e "Auditoria", na ordem dos selos 1 a 5. (REQ-GER-11; design §9)
422. WHEN uma ação é jogada em qualquer fase, aceita ou recusada, ou `desfazer` ou `reiniciar` é usado THEN o log SHALL ganhar no fim a entrada `(fase, acao, resultado, instante)`, com `resultado` ACEITO, BLOQUEADO ou OBJETIVO, `acao` em texto (o tipo seguido dos parâmetros) e `instante` em ISO 8601 local com segundos. (REQ-GER-06; design §9; ep §3)
     - depois do `ACEITAR` recusado de T-F2-01, a última entrada é (2, "ACEITAR", "BLOQUEADO", …); `MOVER` C na Fase 5 → (5, "MOVER C", "ACEITO", …); `REEMBARALHAR` com semente 2027 na Fase 1 → (1, "REEMBARALHAR 2027", "ACEITO", …), o que guarda a semente (design §5.2); `desfazer` entra como "DESFAZER".
423. WHERE a `SessaoFase5` recebe `ao_registrar`, WHEN `jogar`, `desfazer` ou `reiniciar` termina THEN ela SHALL chamar `ao_registrar(acao, resultado)` uma vez, como a `SessaoManual` faz desde T04 (critério 114), e a interface SHALL ligar o gancho das duas sessões a `progresso.registrar`; sem o parâmetro, a `SessaoFase5` SHALL se comportar como antes, com os critérios de S27 verdes. (REQ-GER-06; AD-006; design §9)
424. WHEN o progresso com `selos` [1, 2, 3, 4] é salvo com o nome `demo` e carregado num processo novo THEN `selos` SHALL ser [1, 2, 3, 4], o log SHALL ter as mesmas entradas e `fase5_liberada()` SHALL ser verdadeiro. (T-MEN-02; DEC-15; design §14 item 6)
     - arquivo `progresso/demo.json`, UTF-8, indentação 2: `{"versao": 1, "selos": [1, 2, 3, 4], "log": […]}`; a pasta `progresso/` é criada se não existe; salvar de novo sobrescreve.
425. IF `progresso/demo.json` está corrompido THEN `carregar` SHALL recusar com "progresso não carregado: progresso/demo.json está corrompido (<motivo>)" e deixar `selos` e o log atuais idênticos. (T-MEN-02; RNF-03; design §1 P2)
     - `{` → motivo "JSON inválido"; também corrompidos: chave a mais ou a menos, `versao` 2, `selos` [1, 6], [2, 1], [3, 3] ou [5], entrada de log sem uma das 4 chaves; arquivo inexistente → "progresso não carregado: progresso/demo.json não existe".
426. IF o nome do progresso não casa com `^[a-z0-9-]{1,32}$` THEN `salvar` e `carregar` SHALL recusar com "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen", sem abrir nem criar arquivo. (RNF-03; design §11.4)
     - recusados: `../x`, `a/b`, `Demo`, `..`, nome vazio, 33 caracteres, `ação` e `demo.json`; aceitos: `demo`, `partida-1`, `a` e 32 caracteres.
427. WHEN o progresso é salvo ou carregado sem erro THEN a mensagem SHALL ser "progresso salvo em progresso/demo.json" ou "progresso carregado de progresso/demo.json: selos 1, 2, 3, 4". (T-MEN-02; design §14 item 6)
     - carregar um arquivo com `selos` [] → "progresso carregado de progresso/x.json: nenhum selo".
428. WHEN qualquer fase é reiniciada THEN os selos de todas as fases SHALL continuar iguais, inclusive o da própria fase, e só carregar outro arquivo SHALL trocar o conjunto. (REQ-GER-05; T-SES-04; T-F2-07; design §9)
     - selo 3 ganho em S2 e `reiniciar` na Fase 3 → `selos` continua com o 3.

### S29: T11 - `python3 -m urna_logica --texto` abre o menu do RF01 e joga a campanha até o Cofre (P1)

O menu inicial tem os cinco itens do RF01; Jogar mostra os selos, as fases de 1 a 5 na ordem da narrativa, sem impor essa ordem, a Fase 5 travada ou aberta, o Cofre, salvar e carregar; a Fase 5 inteira roda por script na entrada padrão (depois de S28).

**Acceptance Criteria**

429. WHEN `python3 -m urna_logica --texto` inicia THEN o sistema SHALL mostrar o menu com as linhas `1 Jogar`, `2 Resolver`, `3 Instruções`, `4 Resultados` e `0 Sair`, nessa ordem. (RF01; T-MEN-01; design §11.1)
430. IF a opção digitada no menu inicial não é 1, 2, 3, 4 nem 0 THEN o sistema SHALL mostrar "opção inválida: escolha 1, 2, 3, 4 ou 0" e o menu de novo, sem sair. (T-MEN-01; RNF-03)
     - `9`, `x` e linha vazia → a mensagem e o menu; nos submenus, a mensagem lista as opções do próprio submenu.
431. IF a entrada padrão termina (EOF) em qualquer menu ou fase THEN o sistema SHALL encerrar sem traceback e com código de saída 0. (RNF-03; T-INT-03)
432. WHEN o jogador escolhe `0` no menu inicial THEN o sistema SHALL encerrar com código 0. (RF01)
433. WHEN o jogador escolhe `1 Jogar` THEN o sistema SHALL mostrar o cabeçalho de selos no formato `[1✓][2 ][3 ][4 ][5 ]`, as fases `1` "O Arquivo Embaralhado", `2` "A Central de Triagem", `3` "O Mapa das Seções", `4` "O Cofre dos Estados" e `5` "A Auditoria Final", e `6 Cofre de Verificação`, `s salvar progresso`, `c carregar progresso` e `0 voltar`. (REQ-GER-02; REQ-GER-03; REQ-GER-11; RF01; design §11.1 e §11.2)
     - com [1, 2, 3] → `[1✓][2✓][3✓][4 ][5 ]`.
434. WHILE `selos` é [], WHEN o jogador escolhe `4` no menu Jogar THEN a Fase 4 SHALL abrir, e o mesmo SHALL valer para 1, 2 e 3, em qualquer ordem. (DEC-15; AMB-15; REQ-ENT-01)
435. WHILE `selos` é [1, 2, 3], WHEN o jogador abre o menu Jogar THEN a linha da Fase 5 SHALL mostrar a fase travada com "falta: selo 4", e escolher `5` SHALL recusar com "falta: selo 4" sem abrir a fase. (T-F5-14; DEC-02; DEC-15)
436. WHEN `selos` é [1, 2, 3, 4] e o jogador escolhe `5` THEN a Fase 5 SHALL abrir com "Os quatro selos das fases anteriores foram recuperados." seguida da segunda frase da mensagem de abertura do §9 do EP (`outputs/oraculo/ep.txt`, linhas 507–508), sem mudança. (T-F5-14; DEC-02; AMB-02)
437. WHILE a Fase 5 está aberta na interface textual, a tela SHALL mostrar o cabeçalho de selos, as etapas `lote → ordenação → custódia → rota → relatório` com a atual marcada e, conforme a etapa, os lotes, o vetor, as evidências com a cadeia e os locais, as quatro estruturas da custódia, a posição, energia, trilha e saídas em S3, ou os 7 itens com o veredito, as métricas e a tabela BFS × DFS. (REQ-GER-02; REQ-F5-02; REQ-F5-04; design §11.2)
438. WHILE a Fase 5 está aberta na interface textual, ela SHALL aceitar, sem diferenciar maiúsculas, `lote <número ou nome>`, `ordenar <algoritmo> <campos separados por vírgula>`, `aceitar`, `guardar`, `retirar`, `arquivar`, `<vértice>` ou `mover <vértice>`, `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`, e levar cada um à ação de mesmo nome da sessão. (REQ-F5-01; RF11; design §11.2)
     - `lote 2` → "id VR-0107 repetido"; `ordenar merge zona` → "VR-0103 (01/013) antes de VR-0109 (01/011): seção"; `pular` → "comando desconhecido: pular (use ajuda)".
439. WHEN o script de T-INT-03 é lido da entrada padrão (`1`, `c`, `demo`, `5`, `lote 1`, `ordenar merge zona,secao,timestamp`, `guardar`, `aceitar`, `arquivar`, `aceitar`, `arquivar`, `retirar`, `aceitar`, `C`, `E`, `C`, `J`, `I`, `J`, `K`, `L`, `G`, `D`, `F`), com `progresso/demo.json` em [1, 2, 3, 4] THEN a saída SHALL conter "consistente", os 7 itens com ✓ e o cabeçalho `[1✓][2✓][3✓][4✓][5✓]`, e o processo SHALL sair com código 0 no fim da entrada. (T-INT-03; REQ-F5-07; T-MEN-02)
440. WHEN o jogador escolhe `6 Cofre de Verificação` THEN o sistema SHALL mostrar, com `selos` [1, 2, 3, 4, 5], "Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente."; com [1, 2, 3, 4], o Cofre fechado e "falta: selo 5". (T-F5-09; REQ-GER-11; DEC-15)
441. WHEN o jogador salva com `s` e o nome `demo`, com `selos` [1, 2, 3, 4], e num processo novo carrega com `c` e `demo` THEN o menu Jogar SHALL mostrar `[1✓][2✓][3✓][4✓][5 ]` e a Fase 5 aberta. (T-MEN-02; DEC-15; design §14 item 6)
     - carregar `quebrado` com o conteúdo `{` → "progresso não carregado: progresso/quebrado.json está corrompido (JSON inválido)" e o cabeçalho continua igual.
442. WHEN um progresso é carregado pelo menu Jogar THEN a interface SHALL manter as sessões em andamento das fases 1 a 4 e descartar a da Fase 5 se `fase5_liberada()` deixar de valer. (DEC-15; design §1 P2)
     - Fase 5 aberta com [1, 2, 3, 4] e carregar um arquivo com [1, 2] → a linha da Fase 5 mostra "faltam: selos 3, 4".
443. WHEN o jogador usa `voltar` numa fase e depois entra nela de novo THEN o estado SHALL ser o mesmo de antes de sair. (RF02; design §11.2)
     - Fase 2 com `guardar`, `aceitar`, `voltar` e `2` → fila E3, E4, E5, E6, pilha [E1], lista [E2].
444. WHEN o jogador escolhe `2 Resolver` THEN o sistema SHALL oferecer os cenários S0, S1, S2, S3 e custódia, os algoritmos BFS, DFS e DFS iterativa, a política exata ou dominância e "mostrar árvore", e imprimir rota, métricas e `tempo_ms` (mediana de r = 3) da escolha. (RF10; DEC-06; AMB-06; design §11.1)
     - custódia com BFS → solução mínima de 7 ações e 32 estados alcançáveis (T-F2-08).
445. WHILE `selos` é [], WHEN o jogador usa `2 Resolver` com S3 e BFS exata THEN o sistema SHALL imprimir a rota A-C-E-C-J-I-J-K-L-G-D-F com 1 444/1 146/1 145/2 020, e `selos` SHALL continuar []. (T-F5-14; T-F5-04; DEC-15; REQ-GER-12)
446. WHEN `README.md` é lido THEN SHALL trazer os comandos `python3 -m urna_logica`, `python3 -m urna_logica --texto`, `python3 -m urna_logica resolver s1 bfs`, `python3 -m urna_logica benchmark` e `python3 -m unittest`, cada um com uma linha do que faz. (REQ-ENT-01; ep §16)
447. WHEN o jogador abre `1 Jogar` em `python3 -m urna_logica --texto` THEN o menu SHALL listar as fases na ordem da narrativa, de 1 a 5, com os títulos "O Arquivo Embaralhado", "A Central de Triagem", "O Mapa das Seções", "O Cofre dos Estados" e "A Auditoria Final", e essa ordem SHALL NOT ser imposta: as Fases 1 a 4 abrem em qualquer ordem, e a 5, só com os selos 1 a 4. (RF01; SUG-01; DEC-15; AMB-15; design §11.1)
     - com `selos` [], o roteiro `1`, `4`, `voltar`, `2`, `voltar`, `1`, `voltar`, `5` abre as Fases 4, 2 e 1, nessa ordem, sem recusa, e o `5` mostra "faltam: selos 1, 2, 3, 4" sem abrir a Fase 5; os critérios 433, 434 e 435 conferem o menu e cada fase sozinha.

### S30: T11 - Instruções com os textos de recusa do domínio e Resultados ordenados por Merge Sort (P1)

`3 Instruções` mostra cada fase com as recusas tiradas do mesmo catálogo que `validar` usa; `4 Resultados` mostra execuções, benchmarks, BFS × DFS, relatório final e uso de IAG, e diz o que fazer quando falta dado (depois de S29).

**Acceptance Criteria**

448. WHEN o jogador escolhe `3 Instruções` e a fase n (1 a 5) THEN o sistema SHALL mostrar o título, o objetivo, os comandos, a condição do selo n (tabela do design §9) e cada regra com o seu texto de recusa, vindos de `instrucoes(n)`, que lê o catálogo `MENSAGENS` da própria fase. (REQ-GER-04; REQ-ENT-01; design §11.1)
     - Fase 3: "sem conexão", "porta AUT@BF fechada (requer AUT)", "energia insuficiente", "nada a desfazer", "fase concluída" e o aviso "JÁ EXPLORADO"; Fase 2: "E1 não é a próxima da cadeia (esperada: E2)", "pilha temporária cheia (capacidade 3)", "topo E3 não é a esperada (E4)", "pilha vazia" e "nada a desfazer"; Fase 5: "id VR-0107 repetido", "cadeia incompleta: faltam E1, E6" e as etapas lote → ordenação → custódia → rota → relatório.
449. WHEN se enumeram as recusas de todos os estados alcançáveis da Fase 2 (32, com capacidade 3) e de S0, S1 e S2, testando todas as ações candidatas THEN todo motivo emitido SHALL casar com um modelo das regras de `instrucoes(n)` da fase. (REQ-GER-04; design §11.1)
450. WHEN o jogador usa `ajuda` na fase n THEN o sistema SHALL mostrar o mesmo texto de `3 Instruções` para a fase n. (REQ-GER-04; design §11.2)
451. WHEN `instrucoes(n)` é pedido THEN SHALL trazer `exemplo` com `cenario` e `acoes`, com ao menos uma ação recusada cujo texto está nas regras da fase, e a interface SHALL rodar o exemplo numa sessão temporária, deixando a sessão do jogador igual. (REQ-GER-04; REQ-ENT-01; design §11.1)
     - Fase 3: S0 com B, F, D, B, F → F recusado com "porta AUT@BF fechada (requer AUT)" e, no fim, OBJETIVO; Fase 5: `SELECIONAR` "Verídia-Norte" → "id VR-0107 repetido".
452. WHEN o jogador escolhe `4 Resultados` THEN o sistema SHALL oferecer Execuções, Benchmarks, Comparação BFS × DFS, Relatório final e Uso de IAG. (RF12; DEC-07; design §11.1)
453. WHEN, no mesmo processo, o Resolver roda S1 DFS, S1 BFS e S0 BFS (política exata) e o jogador abre Resultados → Execuções THEN a lista SHALL vir ordenada pelo `merge_sort` do projeto por `expandidos` crescente: S0 BFS 9, S1 BFS 10, S1 DFS 15. (REQ-F5-11; tasks §2 T11; T-S0-03; T-S1-09; T-S1-10)
     - caso forte: S0 BFS rodada duas vezes → as duas linhas de 9 ficam na ordem de execução; sem execução → "nenhuma execução neste processo: use 2 Resolver".
454. WHEN o jogador abre Resultados → Benchmarks THEN o sistema SHALL mostrar o ambiente e, por linha, algoritmo, n, tipo de entrada, r, mediana do tempo em ms, comparações e movimentações, lidos de `docs/relatorio/benchmark.json` na ordem do arquivo. (REQ-MET-01; T-BEN-01; AD-016)
455. IF `docs/relatorio/benchmark.json` não existe THEN Resultados → Benchmarks SHALL mostrar "benchmark ainda não rodado: use python3 -m urna_logica benchmark", sem traceback. (RNF-03; AD-016)
456. WHEN o jogador abre Resultados → Comparação BFS × DFS THEN o sistema SHALL mostrar, calculadas na hora, as 8 linhas da tabela do relatório, na mesma ordem, de S2 BFS dominância 16 a S3 BFS exata 1 145. (T-F5-10; REQ-F5-05; REQ-F5-11; AD-016)
457. WHEN o jogador abre Resultados → Relatório final antes de encerrar a Fase 5 no processo THEN o sistema SHALL mostrar "relatório de encerramento ainda não emitido: conclua a Fase 5"; depois do encerramento, SHALL mostrar o último relatório emitido, com os 7 itens, as métricas e a tabela BFS × DFS. (REQ-F5-02; design §11.1)
458. WHEN o jogador abre Resultados → Uso de IAG THEN o sistema SHALL exibir o conteúdo de `docs/uso_iag.md`, com o cabeçalho "Ferramenta e data", "Objetivo do prompt", "Trecho/ideia aproveitada", "Alterações feitas por você" e "Como foi validado". (RF12; DEC-07; AMB-07; design §11.3)
459. IF `docs/uso_iag.md` não existe THEN Resultados → Uso de IAG SHALL mostrar "docs/uso_iag.md não encontrado", sem traceback. (RNF-03; RF12)
460. WHEN o teste estático varre `dominio/fase5.py`, `dominio/instrucoes.py` e `relatorios/relatorio_final.py` (`dominio/progresso.py` e `interface/cli.py` já estão no teste do critério 119) THEN SHALL achar zero ocorrências de `sorted(` e `.sort(`, porque toda ordem que o jogo e o relatório mostram vem do `merge_sort` do projeto. (REQ-F5-11; tasks §0 regra 2; CLAUDE.md)
461. WHEN T11 termina THEN `docs/notas/T11.md` SHALL explicar, em "Para explicar na apresentação": a trava da Fase 5 decidida no domínio; o progresso salvo em JSON e validado inteiro antes de trocar o estado, sem assinatura contra edição manual; e os Resultados ordenados com Merge Sort, estável e O(n log n). (REQ-IAG-02; DEC-15)

## Out of scope

| Excluded | Why |
| --- | --- |
| Remoção na AVL | o EP §8.1 não pede; design §4.4: "não é implementada" |
| `ao_evento` em `Fila`, `Pilha` e `ListaDupla` | nenhum consumidor: a animação da custódia vem de `transferir` (T07) e a da busca, dos eventos de T03 |
| Capacidade na `Pilha` | o limite 3 é regra da Fase 2 (design §6.1), testado em T-F2-05 (T07) |
| Índice de `id_registro` na AVL (uso secundário opcional, design §8.1) | opcional; a recusa de id repetido é do validador de carga (T-REGV-02 e T-F5-01) |
| Tabela de dispersão, `dict` ou `set` como visitados | design §13: a AVL dá ordem e `teto`; RF09 e tasks §0 regra 2 |
| Lista simplesmente ligada | design §4.3: `remover_fim` em O(1) exige a lista dupla |
| Campos extras no `Registro` | o EP §5.1 permite com explicação; o projeto não acrescenta nenhum |
| Mediana de três e pivô aleatório no Quick | alternativas do design §13, rejeitadas pela DEC-20 |
| Selo por `ORDENAR`, `COMPARAR_ALGORITMOS` ou pelo Resolver | o selo 1 só vem do `VALIDAR` (REQ-GER-12), e solução de máquina não dá selo (D13; T-INT-02) |
| Comando `Confirmar` da análise anterior | rejeitado (comparacao.md, linha 10 da tabela de diferenças): a confirmação sai sozinha na vitória |
| Capacidade como opção do jogador | a capacidade vem do JSON (3); as capacidades 1, 2 e 6 aparecem só na análise e nos testes |
| Salvar e carregar uma partida em andamento | o design §14 item 6 só pede retomar a campanha: o arquivo de progresso guarda selos e log |
| Assinatura do arquivo de progresso contra edição manual | o EP não exige; a limitação fica escrita na nota do T11 |
| `--energia` no `resolver` | os testes trocam `E0` com `carregar_cenario(…, energia_inicial=…)` |
| Mapas sorteados dentro do jogo | o gerador de T-F4-11 vive só nos testes |
| Pesos no jogo, Dijkstra e A* | DEC-08 |
| DFS iterativa com dominância | T-F4-11 não a pede; `resolver` a recusa com código 2 (critério 342) |
| Rodar o benchmark dentro de Resultados | AD-016: `python3 -m urna_logica benchmark` grava o arquivo, e a tela só lê |
| Servidor, rotas da API, conversão de eventos e `estado` em JSON, telas web e animações (T15 a T17), inclusive a parte HTTP de T-WEB-02, T-WEB-04, T-WEB-05 e T-WEB-06, o evento `fora_de_ordem` e as capturas das telas | plano `interface-web`; este plano entrega o domínio, os eventos (AD-005), `diagnosticar` e os textos que a API só repassa |
| `python3 -m urna_logica` sem argumentos subindo o servidor | T15, plano `interface-web`; até lá, sem argumentos o programa mostra o uso |
| Relatório técnico, roteiro de demonstração e teste com pessoa: a parte "limitações observadas registradas" do RNF-05, com os tempos de `docs/relatorio/benchmark.json`, como o do Bubble com n = 5 000, e os de `resolver s3`; o roteiro de 12 etapas do EP §13 (SUG-05), cujas etapas 1 a 11 viraram o tasks.md que as fatias seguem; as 10 seções do relatório do EP §16.1 (SUG-06); o texto que as fatias deixam para T14: lista simples × dupla (REQ-F2-06), REQ-F3-01, REQ-F3-04, REQ-F3-07, REQ-F3-08, REQ-F4-01, REQ-F4-07, os desenhos antes e depois de cada rotação (REQ-F4-09), REQ-F5-05, o espaço de estados (REQ-F5-06), o crescimento da árvore e a parada do solver (REQ-F5-10), teoria × experimento (REQ-MET-01; EP §9.1 e §15.1) e o relatório em PDF com a demonstração em sala (REQ-ENT-01); e T12, o teste com uma pessoa que não programou o jogo (a etapa 12 do EP §13) | Etapa 4, com checks próprios (T14, o roteiro de demonstração e T12); este plano entrega os números, `benchmark.json`, o tempo de `resolver s3` (critério 396) e as notas de tarefa, e o resultado de T12 depende de uma pessoa real e não é inventado (AD-002; CLAUDE.md) |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Posição de T13, que o tasks §2 chama de contínua | a fatia S3 cria `tests/test_uso_iag.py` logo depois de T01, na onda A (S1 → S2 → S3), e daí em diante cada fatia acrescenta a sua linha e a sua nota | tasks §2 põe T01 depois de T00; com o teste em S3, as notas de T00 e T01 já passam pela conferência, e nenhuma tarefa seguinte fecha sem nota; user delegated (AD-002) | y |
| Numeração dos critérios | 1 a 461, global, sem recomeçar por fatia; as fatias se citam por "critério N" | `validate_checks.py` usa o número como chave única (decisões do orquestrador, §4); user delegated (AD-002) | y |
| Critérios com dois requisitos | cada um virou dois ou três critérios, um requisito por critério: `--ajuda` e comando desconhecido; os três casos de `validar_rota`; DFS iterativa aprovada e versão que marca ao empilhar; S1 com `E0` de 3 a 8 e com `E0 = 2`; `conceder` e `conceder` fora de 1–5; roteiro de `--texto` e EOF; dominância de S2 e dominância com `dfs_iterativa`; carga do quiz e rota inválida no quiz | a tlc-plan pede um requisito por critério, e a tlc-implement tira uma verificação de cada um; texto, valores e rastreabilidade não mudaram; user delegated (AD-002) | y |
| Caminho das coordenadas de referência | `.specs/features/interface-web/referencia/coordenadas/<cenário>.json`, um arquivo por cenário, na forma `{"A": [x, y], …}`; `s0.json` e `s1.json` existem; S21 e S26 criam `s2.json` e `s3.json` se faltarem | o texto do AD-010 fala em `coordenadas.json`, mas a pasta de referência guarda um arquivo por cenário, e o README dela diz que as coordenadas de um cenário são de quem o desenha primeiro; user delegated (AD-002) | y |
| `pode_guardar` e a fila | `pode_guardar(fila, pilha, capacidade)`, no lugar de `pode_guardar(pilha, C)` do design §6.1 (critério 256) | AD-018, registrado em `.specs/STATE.md` com o texto antes proposto aqui: a linha GUARDAR do §6.1 exige fila não vazia e tamanho(pilha) < C, e uma função que não recebe a fila não confere essa condição; com a fila, cada função de regra fica completa e testável sozinha (REQ-F2-11); user delegated (AD-002) | y |
| Registro nulo devolvido por `aplicar` | a `SessaoManual` de T04 não empilha registro `None` (critério 111); a Fase 1 devolve `None` nas escolhas, em `VALIDAR` e em `COMPARAR_ALGORITMOS` | a Fase 1 (T06) precisa da regra, e a sessão é de T04, que a testa com uma fase de teste; o pseudocódigo do design §3.2 empilha sempre, e a diferença está em Differences; user delegated (AD-002) | y |
| Cenários aceitos pelo `resolver` em cada fatia | a lista de aceitos segue a ordem fixa `s0`, `s1`, `s2`, `s3`, `custodia` e traz só os cenários cujo arquivo já existe; a mensagem de cenário desconhecido mostra essa lista, e o teste monta a lista esperada pela mesma regra (critério 100) | assim os critérios de S5, S18, S21 e S26 continuam verdes quando uma fatia acrescenta um cenário; user delegated (AD-002) | y |
| Ordem dos bits das máscaras e índice da posição (leitor 4 L2) | bit 2^i para o i-ésimo id em ordem crescente; `indice(pos)` é a posição na lista ordenada de vértices (D15) | é a convenção que reproduz T-S0-07 `(2,1,1,0,2)`, T-S1-13 e T-S2-11; D15; user delegated (AD-002) | y |
| Dois sentidos de "estado alcançável" (L4) | `alcancaveis(expandir_objetivo=True)` em T-S2-08, T-S2-10 e no relatório; T-INT-01 usa o fecho jogável, sem expandir objetivos (S0 10, S1 37, S2 122) | mantém os números [oráculo] e não testa estados que nenhuma partida alcança; D16; user delegated (AD-002) | y |
| Testes que citam S2 antes de T08 (L5c) | T-MAP-03 e T-INT-01 parametrizados por cenário: S0 e S1 em T02/T04; S2 em T08, sem mudar o teste | cada fatia fecha verde sem esperar S2; user delegated (AD-002) | y |
| Onde nasce a trilha (L5d) | `ListaDupla` em T04, um item por movimento aceito (o destino), sem o vértice inicial; o `desfazer` usa `remover_fim` | T-SES-02 já confere `remover_fim` em T04; a tela põe o início na frente (leitor 6); user delegated (AD-002) | y |
| Memória do "JÁ EXPLORADO" (L7) | `VisitadosAVL` com todo estado ocupado desde o último `reiniciar`, inclusive o inicial; o `desfazer` não apaga; o `reiniciar` zera; a comparação vem antes da inserção | T-F4-05 só dispara se o inicial estiver na memória; D17; user delegated (AD-002) | y |
| Ações candidatas e ids desconhecidos (L8) | `MOVER` para cada vizinho, em ordem crescente; destino não vizinho ou inexistente → "sem conexão"; tipo desconhecido → "ação desconhecida: PULAR"; nada lança exceção | um só conjunto de mensagens; T-INT-01 fica mais forte testando todo vértice; user delegated (AD-002) | y |
| Forma de `validar_rota` (L9) | `(ok, movimento, motivo, estado_final)`, com movimento a partir de 1 e `None` quando aceita ou quando a rota termina fora do objetivo; "rota não começa em A" no movimento 0; movimento depois do objetivo → "fase concluída"; `exigir_objetivo=False` para a Fase 4 | T08 (selo 3), T10 (T-F5-13) e a web usam o número do movimento; R7 encerra a fase; user delegated (AD-002) | y |
| Formato de `fase4_quiz.json` (L10) | porta P45: pares descritos por rotas, mais as sequências, sem respostas | os estados saem do replay com as regras e respeitam I1–I4; as respostas vêm de `chave` e de `sucessores`; user delegated (AD-002) | y |
| Mecânica da Parte B além do AD-015 (L12) | sequências na ordem do arquivo; `INSERIR_PROXIMA` no fim de uma sequência começa a seguinte com a árvore vazia; com rotação pendente, só `IDENTIFICAR_ROTACAO`; a 10ª tentativa de S0, `(2,1,1,0,0)`, volta ACEITO com o aviso; tentativas ilimitadas | é o mínimo que torna T-F4-08, T-F4-09 e T-F4-12 testáveis e mostra o REQ-F4-06 no jogo; user delegated (AD-002) | y |
| Objetivo da Fase 4 | o objetivo é a condição do selo 4; a sequência de S0 se joga antes de concluir (Parte B antes da A) ou depois de `reiniciar` | uma regra só para o fim de fase e o selo (AD-014, AD-015); user delegated (AD-002) | y |
| Linha de comando do Incremento 1 (L13) | `--texto` abre um menu mínimo até T11 (opção 3 em T04, 1 em T06, 2 em T07 e 4 em T09); a jogada é o id do vértice, em qualquer caixa, ou `mover B`; `resolver <cenário> <algoritmo> [--politica] [--arvore]`, com política exata e sem árvore por padrão; o algoritmo se chama `dfs_iterativa` | sem a opção na linha de comando, T-S2-07 não teria saída visível; `dfs_iterativa` é o valor da API (leitor 6); user delegated (AD-002) | y |
| Curto-circuito no gerador de T-F4-11 (L14) | `u()` só é sorteado quando as condições anteriores do "e" valem | sem isso os totais 313/245/11 mudam, e o teste perde a conferência com o oráculo; user delegated (AD-002) | y |
| Vocabulário da Fase 4 (D19) | `ESCOLHER_PARTE`, `RESPONDER_CHAVE`, `RESPONDER_F`, `PROXIMO_PAR`, `INSERIR_PROXIMA` e `IDENTIFICAR_ROTACAO` | o mesmo vocabulário na CLI, na API e nas rotas reproduzíveis; D19; user delegated (AD-002) | y |
| Rótulo de estado | `(pos,P[,L=…][,k<k>],e<e>)`, com `L=` (todo o L, em ordem crescente) só quando há porta aberta por mecanismo e `k` só quando há cadeia; `formatar_chave` sem espaços | reproduz os textos de tasks.md e das capturas e dá rótulos distintos nos 10, 37 e 130 estados de S0, S1 e S2; user delegated (AD-002) | y |
| Forma da ação | dicionário com `tipo` em maiúsculas, igual ao corpo da API | a API passa a ação adiante sem traduzir; user delegated (AD-002) | y |
| Resposta da sessão | `Resposta(resultado, motivo, aviso)`, com `None` no que falta; `desfazer` e `reiniciar` também devolvem `Resposta`; "nada a desfazer" é BLOQUEADO | uma forma só para CLI e API, e a API devolve 200 com `ok: false` nas recusas; user delegated (AD-002) | y |
| Quem decide o selo | a fase, por `selo(sessao) -> int ou None`, que a sessão chama no OBJETIVO; a sessão chama `conceder` e emite `selo {i}` só quando o selo é novo | CLI e API não repetem regra de selo, e o mesmo gancho serve às Fases 1, 2 e 5; user delegated (AD-002) | y |
| Fila ao parar (leitor 6 L14) | `fronteira_final`: chaves na ordem da fila (BFS) ou da base ao topo (DFS iterativa); vazia na DFS recursiva | T-S1-09 fala dos 6 estados que ficam na fila, e o Resolver os mostra; user delegated (AD-002) | y |
| Campos de `NoBusca` | `id` a partir de 0, na ordem de descoberta; `ordem_descoberta = id + 1`; `ordem_visita` a partir de 1, ou `None`; mais `pai` (id) e `estado` | os eventos usam ids, a API mostra `pai`, e a rota se refaz sem decodificar a chave; user delegated (AD-002) | y |
| Ordens no resultado | `ordem_visita`, `ordem_descoberta` e `fronteira_final` são listas de chaves | T05 refaz a AVL a partir de `ordem_descoberta` (leitor 1); user delegated (AD-002) | y |
| Tempo | `tempo_ms` de uma execução nas métricas; `medir` dá a mediana de r execuções, sem `sorted`, com r = 5 por padrão; `resolver`, o Resolver do menu e o relatório final chamam `medir` com r = 3 e mostram a mediana (porta P19; critério 407) | o design §7.8 pede a mediana, e medir cinco vezes em toda busca multiplicaria o custo; com r = 3 a mediana ainda descarta uma medida fora da curva; user delegated (AD-002) | y |
| Métricas da AVL com `VisitadosLista` (leitor 1 L6) | 0, `{LL: 0, RR: 0, LR: 0, RL: 0}` e 0, vindos de `metricas_indice()` | a busca não precisa perguntar o tipo do índice; o leitor 6 propunha `null` na API, e T15 converte; user delegated (AD-002) | y |
| Métricas que não se aplicam | `prof_max` é `None` na BFS; `max_fronteira`, `None` na DFS recursiva; `comprimento` e `energia_gasta`, `None` sem solução | segue as definições do design §7.8 e a forma da API (leitor 6); user delegated (AD-002) | y |
| Ordenação e conjuntos nos módulos do mapa, da busca, da sessão e da Fase 4 | zero `sorted(`, `.sort(`, `set(`, `frozenset(` e conjunto literal em `mapa.py`, `busca.py`, `visitados.py`, `sessao.py`, `progresso.py`, `fase4.py`, `cli.py` e `telas.py`; a ordem vem da inserção ordenada | CLAUDE.md e tasks §0 regra 2; o teste estático torna a regra verificável (leitor 5 B5-71); user delegated (AD-002) | y |
| Mensagens de `ErroCenario` | as sete da porta P8 | o teste precisa do texto exato; RNF-03; user delegated (AD-002) | y |
| Eventos do mapa além do design §11.5 | `cadeia {evidencia, k}` já em T02; `pista` só se nova; `mecanismo` só se abriu porta; ordem andar → pista → mecanismo → porta → cadeia; o desfazer emite um `andar` inverso | ordem fixa para T-WEB-01 e para a reprodução (leitor 6 L12); user delegated (AD-002) | y |
| Saídas depois do objetivo | cada candidata vira `(acao, False, "fase concluída")` | a sessão recusa tudo nesse estado (AD-014), e a lista mostra o mesmo; user delegated (AD-002) | y |
| Árvore sem visitados | estado-objetivo é folha | bate com as 13 rotas de T-S1-11; S3 não foi conferido aqui, e T10 confere os números de T-F4-07 com esta mesma função (registra um AD se divergirem); user delegated (AD-002) | y |
| Onde vale o "JÁ EXPLORADO" | em todo cenário da Fase 3 (`dominancia_manual` verdadeiro no mapa); nunca na Fase 4 | a DEC-04 é mecânica da Fase 3, não só do S2; user delegated (AD-002) | y |
| `resolver` em T03 | o subcomando nasce em T03; T04 acrescenta `--texto` | dá saída visível à fatia da busca (leitor 4 F2); user delegated (AD-002) | y |
| T08 em três fatias | S2 resolvido; S2 jogável com o selo 3; dominância e "JÁ EXPLORADO" | cada fatia fecha um commit verde com saída própria; user delegated (AD-002) | y |
| Estado do mapa | `pistas` e `portas` como tuplas em ordem crescente | evita `set`, e a API serializa listas na mesma ordem; user delegated (AD-002) | y |
| Respostas da Fase 4 nas saídas | `saidas()` lista as respostas possíveis com `ok` e `motivo` `None` (`respostas_ocultas` na fase) | com `validar` nas saídas, quem as lesse veria a resposta certa; user delegated (AD-002) | y |
| DFS iterativa com dominância | não é oferecida: `resolver` sai com 2, e a função lança `ValueError` | T-F4-11 não a pede, e assim não fica uma variante sem teste; user delegated (AD-002) | y |
| Uso e erros do `__main__` | `--ajuda` imprime o uso e sai com 0; comando desconhecido vai ao stderr e sai com 2; sem argumentos, mostra o uso até T15 subir o servidor | o teste de T00 não quebra quando T15 mudar o comportamento sem argumentos; user delegated (AD-002) | y |
| Texto do menu mínimo | "opção inválida: escolha 3 ou 0" em S6 e "opção inválida: escolha 1, 2, 3, 4 ou 0" em S24: a mensagem lista as opções que o menu tiver, em ordem crescente, e o teste monta o texto esperado pela mesma regra (critério 116) | T11 troca esse menu pelo RF01; user delegated (AD-002) | y |
| Abertura das fases | `MENSAGENS["abertura"]` com as linhas 357–360 (Fase 3) e 457–460 (Fase 4) do ep.txt; as quebras do PDF viram espaço | o texto é do EP, e nenhum T-* o confere (leitor 4, conferência 6); user delegated (AD-002) | y |
| Teste estrutural de T00 | regra de dependência por `ast`, na ordem estruturas < algoritmos < dominio < relatorios < interface < `__main__`; biblioteca padrão por `sys.stdlib_module_names`; `deque`, `heapq` e `bisect` proibidos | no Python 3.14 a suíte vazia sai com 5, e o teste vale para todo o projeto; user delegated (AD-002) | y |
| Erro de rota no quiz | `ErroCenario("par p1: rota_b inválida no movimento 3: porta AUT@EF fechada (requer AUT)")` | quem edita o quiz vê qual par corrigir; user delegated (AD-002) | y |
| Estado imutável na Fase 4 | a árvore da Parte B se refaz inserindo as chaves já inseridas numa AVL nova; `desfazer` volta ao estado anterior | a DEC-05 pede estado anterior na Fase 4; com no máximo 11 chaves, o custo é desprezível; user delegated (AD-002) | y |
| Relatório da Fase 4 | `relatorio()` na fase e o comando `relatorio` na CLI, com `[10,20,30,40,50,25]`, as buscas de 25 e 35 e os duplicados de S1 | T-F4-10 pede o relatório, e o REQ-F4-09 pede as buscas; user delegated (AD-002) | y |
| Ações da outra parte | com a Parte A aberta, uma ação da Parte B volta BLOQUEADO "abra a Parte B", e o inverso também | a aba da tela segue o estado do domínio; user delegated (AD-002) | y |
| `dados/` como pacote | `urna_logica/dados/__init__.py` vazio | o git guarda a pasta desde T00, e a carga acha os arquivos pelo pacote; user delegated (AD-002) | y |
| Conteúdo dos campos dos eventos da AVL (o design §11.5 dá só os nomes) | `no` = chave do nó; `caminho` = chaves comparadas da raiz para baixo até a vaga, ou até a própria chave quando repetida (25 em `20(10,40(30,50))` dá `[20, 40, 30]`); `nos` = pré-ordem de `{chave, h, fb, esq, dir}` com filhos pela chave ou `None`; ordem por inserção `inserir`, [`desbalanceado`, `rotacao`], `arvore`; chave repetida: `inserir` e `repetida`, sem `arvore` | a AVL não repete chave, então a chave identifica o nó (T-WEB-04 fala em "rotação RR na chave `(0,0,0,0,4)`"); filhos pela chave deixam refazer cada retrato e conferir A1–A3; a pré-ordem é determinística; user delegated (AD-002) | y |
| De onde vêm h e fb no retrato `nos` | da forma da árvore no instante do evento, não das alturas guardadas | quando o desequilíbrio aparece, os ancestrais ainda guardam a altura antiga (com 50 entrando em 10, 20, 30, 40, a raiz 20 guarda h 3 e tem h 4); A2 pede a altura verdadeira; user delegated (AD-002) | y |
| O que o contrato da AVL de tasks §3 deixa de fora e os testes leem | `tamanho()` (contador O(1)), `contem(chave)`, `retrato()` (o mesmo `nos` dos eventos) e `raiz` legível com `chave`, `valor`, `esq`, `dir`, `altura` | T-AVL-07 lê o tamanho; T-AVL-01…05 leem a raiz e a forma; `buscar` devolve `(None, passos)` também para chave guardada com valor `None`; os testes de `verificar_invariantes` montam árvores à mão; user delegated (AD-002) | y |
| Como desenhar a árvore antes da rotação (EP §8.3; REQ-F4-09) | `desenhar(nos=None)`: sem argumento, desenha a árvore atual; com o `nos` de um `desbalanceado`, desenha a árvore antes da rotação, no mesmo formato | o estado antes da rotação só existe no retrato; um só desenho serve à nota de T05, à Parte B de T09 e ao relatório de T14; user delegated (AD-002) | y |
| Texto de `desenhar()` | um nó por linha, pré-ordem, 4 espaços por nível, `str(chave) (h H, fb F)`, `—` (U+2014) na vaga vazia que tem irmão; fb `+1`, `0`, `−1` com o sinal U+2212 | o design §7.7 usa texto indentado em pré-ordem para a árvore de busca; tasks.md escreve fb com `+` e `−` em T-AVL-03/04 e T-F4-09, e um traço diferente quebra a comparação de texto; o formato exato deixa o teste comparar o texto inteiro; user delegated (AD-002) | y |
| Teste negativo de `verificar_invariantes` (T-AVL-08 só o usa aprovando) | três árvores montadas à mão, uma por invariante: A2 (raiz 20 com `altura` 5), A1 (25 como filho direito de 10 em `20(10,30)`), A3 (cadeia 1 → 2 → 3) | um `return (True, "")` passaria o catálogo inteiro; o 25 abaixo de 10 reprova também quem confere só pai e filho (o leitor propunha trocar 10 e 30, caso que essa conferência pega); user delegated (AD-002) | y |
| Onde moram `Visitados`, `VisitadosLista` e `VisitadosAVL` (decisão D14 do orquestrador) | `urna_logica/algoritmos/visitados.py`; `busca.py` importa de lá; `estruturas/avl.py` continua genérica | o design §2 proíbe `estruturas/` de importar o projeto, e `dominado` precisa saber que a energia é o último campo; T03 e T05 não editam o mesmo arquivo em paralelo (AD-004); user delegated (AD-002) | y |
| Quando a AVL vira o padrão do solver e como as métricas dela chegam ao resultado | na fatia de integração (S20), depois de T03; `Visitados.metricas_indice()` devolve `altura_avl`, `rotacoes` e `rotacoes_primitivas` (zeros na `VisitadosLista`); `resolver` imprime a linha da AVL | tasks §1 chama a `VisitadosLista` de provisória e RF09 exige a AVL; o EP §15.1 pede altura e rotações; sem o método, a busca perguntaria o tipo do objeto; user delegated (AD-002) | y |
| Quando rodam T-S0-07 e T-S1-13, aceites de T05 que precisam de S0, S1 e da busca | a AVL isolada fecha em duas fatias, junto com T02 → T03; os dois testes rodam na fatia de integração (S20); T-S2-11 e T-F4-11 ficam no aceite de T08 | preserva o paralelismo de tasks §2 sem declarar T05 pronto com aceite faltando; o EP §13, Etapa 9, pede testar a AVL antes de ligá-la aos visitados; user delegated (AD-002) | y |
| De onde vem a "altura sem balanceamento" (T-S0-07, T-S2-11, design §4.4) | `ArvoreBusca` em `urna_logica/estruturas/arvore_busca.py`, com `inserir(chave) -> bool` iterativo e `altura()` | o número entra no relatório como evidência de REQ-F4-07 e precisa sair de código do projeto (o oráculo só confere); a classe separada não põe desvio dentro da AVL; iterativa porque 0…999 crescente passa do limite de recursão; user delegated (AD-002) | y |
| Erro de nó alheio e lugar dos erros (T-LIS-04 diz só "erro") | `urna_logica/estruturas/erros.py` com `ErroEstruturaVazia` e `ErroNoInvalido`; cada nó guarda a lista dona e a remoção limpa o dono | o teste precisa de um tipo exato; separar de `ErroEstruturaVazia` impede que um defeito vire "estrutura vazia" numa regra; o dono dá a conferência em O(1); user delegated (AD-002) | y |
| O que `primeiro`, `ultimo`, as remoções e as inserções da lista devolvem | `primeiro()` e `ultimo()` devolvem o elemento ou `None`; `remover_*` devolvem o elemento; `inserir_*` devolvem o nó criado | custódia, trilha e rota trabalham com evidências e vértices; o nó só aparece onde a posição importa (`buscar`, `inserir_apos`, `remover_no`); user delegated (AD-002) | y |
| As lineares emitem eventos? (o design §11.5 diz "estruturas", sem tipo para fila, pilha ou lista) | não: `Fila`, `Pilha` e `ListaDupla` não têm `ao_evento` | nenhum consumidor; `transferir` vem da Fase 2 (T07) e os passos da BFS, da busca (T03); os contadores de T-F2-12 são da Fase 2; user delegated (AD-002) | y |
| Consulta por chave nos visitados (o `NoBusca` guarda `chave_pai`, design §3.1) | `Visitados.obter(chave)` devolve o nó ou `None` (na AVL, `buscar(chave)[0]`; na lista, busca linear) | `reconstruir` (design §7.5) acha o pai pela chave, e "uma chave repetida conserva o primeiro pai" só se confere lendo o nó guardado; sem isso cada busca manteria um `dict` ao lado, fora da AVL que RF09 exige; user delegated (AD-002) | y |
| Linha da AVL no `resolver` (tasks §1 fixa rota e 17/11/10/7, não a AVL) | `AVL dos visitados: 17 chaves, altura 5, rotações LL 1, RR 4, LR 1, RL 0 (7 primitivas)` | texto fixo deixa o teste procurar a linha; os números são os de T-S1-13; user delegated (AD-002) | y |
| Profundidade de `copia()` (T-FIL-05 só diz "independente") | nós novos, os mesmos elementos | os elementos do jogo são imutáveis (textos, tuplas, `EstadoMapa`); copiar os elementos não muda teste nenhum e gasta memória; user delegated (AD-002) | y |
| Testes de propriedade que tasks.md não pede | modelo com `list` para `Fila`, `Pilha` e `ListaDupla` (sementes 1…20, 200 operações) e `VisitadosLista` × `VisitadosAVL` no fecho de S1 (37 chaves) | os casos fixos do catálogo não percorrem sequências longas nem comparam as duas formas de guardar visitados; user delegated (AD-002) | y |
| Gatilho do Selo 1 | `VALIDAR` com o vetor na regra de auditoria e conservado conclui a fase e a sessão concede o selo 1; `ORDENAR` nunca concede, mesmo deixando o vetor na ordem | REQ-GER-12 pede uma ação que demonstra a regra, e o `VALIDAR` dá à Fase 1 a jogada recusada com feedback (REQ-GER-04); decisão D13 do orquestrador sobre o leitor 2, L1; user delegated (AD-002) | y |
| Textos da Fase 1 | o catálogo da porta P35; o texto de ordem segue `<id> (<valores>) antes de <id> (<valores>): <rótulo>`, com os valores até o campo que quebrou e os rótulos zona, seção e horário; o resultado traz também `campo` sem acento | generaliza o texto da captura (identidade §9.2) e atende T-ORD-04 ("campo `secao`") sem acento em identificador (CLAUDE.md); leitor 2, L2; user delegated (AD-002) | y |
| Base do `REEMBARALHAR` | sempre uma cópia da ordem do arquivo, nunca o vetor atual | só assim a semente reproduz a ordem (REQ-GER-08): embaralhar de novo a ordem de 2026 com 2026 dá VR-0045, VR-0033, … [conferido]; leitor 2, L3; user delegated (AD-002) | y |
| Semente inicial | 2026, constante de `fase1.py`, mostrada na tela | todos os números [oráculo], T-WEB-02 e as capturas da Fase 1 assumem 2026; leitor 2, L4; user delegated (AD-002) | y |
| Carga com erro | tudo ou nada, citando a primeira linha inválida, com o cabeçalho na linha 1; 0 bytes e só cabeçalho → `[]`; cabeçalho diferente recusado; linha sem 6 campos recusada; linha vazia ignorada | pular uma linha perde registro em silêncio (REQ-F1-06) e o lote da Fase 5 também é recusado inteiro (DEC-14); "linha recusada com motivo" de T-REGV-04 vira o motivo que cita a linha; leitor 2, L5; user delegated (AD-002) | y |
| Opções de critério | prontas = cada um dos seis campos sozinho; personalizado = 1 a 4 campos distintos em ordem de prioridade; a fase começa sem critério nem algoritmo; `zona, secao, timestamp` nunca é oferecido pronto | oferecer a resposta acaba com o enigma ("não basta ordenar apenas pelo primeiro campo", REQ-F1-08); o design §12 limita a 4 campos; na web, o plano `interface-web` também nunca oferece "zona, seção, horário" pronto: as abas prontas são "zona" e "zona, seção", mais o "montar…" (o critério 130 daquele plano; AD-019); leitor 2, L6; user delegated (AD-002) | y |
| Escopo do `COMPARAR_ALGORITMOS` na fase | os três algoritmos sobre cópias do vetor atual, com o critério atual; exige só o critério; não entra no histórico | a captura `fase1-comparar` e a identidade §9.2 mostram três raias sobre os 12 registros (63/27/54 e 99/88/95); o benchmark de tamanhos é o comando da AD-016; leitor 2, L7; user delegated (AD-002) | y |
| Detalhes do benchmark | n = 100, 1 000, 2 000 e 5 000 em todos os algoritmos; chave total em `aleatoria`, `ordenada` e `inversa`; `poucos_valores` pela chave `zona`; `aleatoria` = `embaralhar(gerar_registros(n, 3), 3)`; r = 5 e Bubble com n > 2 000 com r = 1; mediana pelo `merge_sort`, com r par dando a média das duas centrais; teste com n em {10, 20} e r = 3 | o design §5.6 não fixa a chave, o r de Merge e Quick nem se 2 000 é tamanho; com 2 000 se confere o M 43 904; com essa entrada a linha de 5 000 confere T-ORD-10; `statistics.median` usa `sorted`; leitor 2, L8; user delegated (AD-002) | y |
| Injeção do gerador falso | parâmetro `fabrica_rng=random.Random` em `embaralhar` e `gerar_registros` | explícito e defensável na apresentação, sem `mock.patch` de nome de módulo; leitor 2, L10; user delegated (AD-002) | y |
| Lugar de cada peça | `gerar_registros`, `carregar_registros`, `validar_linhas`, `REGRA_AUDITORIA` e `CHAVE_TOTAL` em `dominio/registro.py`; `embaralhar` genérico em `algoritmos/`; comparador por nome de campo, via `getattr`, em `ordenacao.py`; `diagnosticar` e `MENSAGENS` em `dominio/fase1.py` | `algoritmos/` não importa `dominio` (design §2, RNF-02) e regra de jogo fica em `dominio/` (CLAUDE.md); leitor 2, L11; user delegated (AD-002) | y |
| Dependências da Fase 1 | a fatia de regras testa `fase1.py` pelo contrato `Fase` sem esperar T04; a fatia jogável põe a Fase 1 no menu mínimo de `--texto` de T04 e a de medições liga o subcomando `benchmark` no `cli.py` de T04, as duas depois de T04 estar no `main`; T11 troca esse menu pelo RF01 | a tabela do tasks §2 liga T06 só a T01, mas sessão, selo e menu mínimo são de T04 (leitor 4, L13), e T06 corre em paralelo com T02 → T04 na onda B; leitor 2, L12; user delegated (AD-002) | y |
| O que entra no histórico | só `ORDENAR` e `REEMBARALHAR`; `aplicar` devolve registro `None` nas outras ações e a `SessaoManual` não empilha `None` | o design §5.7 diz que `DESFAZER` "volta ao vetor anterior"; o CONSULTAR da Fase 2 também fica fora do histórico; leitor 2, L13; user delegated (AD-002) | y |
| Mensagem de abertura | a do EP §5 (ep.txt, linhas 217 a 219), sem alteração, ao abrir a fase | a narrativa conta no §17 do EP e o design §9 faz o mesmo na Fase 5; leitor 2, L14; user delegated (AD-002) | y |
| Dados de T-ORD-08 | VR-0004 (02), VR-0002 (01), VR-0003 (02) e VR-0001 (01) por `zona` → VR-0002, VR-0001, VR-0004, VR-0003 | separa algoritmo estável do Quick e de uma ordenação pela chave total [conferido]; leitor 2, L15; user delegated (AD-002) | y |
| Ações candidatas da Fase 1 | `ORDENAR`, `VALIDAR` e `COMPARAR_ALGORITMOS`, sem parâmetro, nessa ordem; `Fase1` não tem `chave` | o contrato `Fase` exige `acoes_candidatas` (design §3.2), mas a Fase 1 não tem busca nem dica, e as ações de parâmetro livre (critério, algoritmo e semente) não cabem numa lista finita; o leitor 2 dispensa `chave` na Fase 1; user delegated (AD-002) | y |
| Arquivo da Fase 1 nos testes | `Fase1(caminho=None)`: `None` é o arquivo do pacote; o teste passa um arquivo temporário | a carga recusada (RF03, RNF-03) só é testável na fase e na tela com outro arquivo, sem tocar em `urna_logica/dados/`; user delegated (AD-002) | y |
| Ação de tipo desconhecido | `validar` devolve "ação desconhecida: <tipo>", sem exceção | mesmo texto do leitor 3 (L12) na Fase 2; o design §3.2 diz que `validar` nunca lança erro por jogada inválida; user delegated (AD-002) | y |
| Semente aceita no `REEMBARALHAR` | inteiro maior ou igual a 0; o resto é recusado com "semente deve ser um inteiro maior ou igual a 0" | `Random(-1)` e `Random(1)` dão a mesma sequência; a API usa `seed` maior ou igual a 0 (plano `interface-web`, rota `POST /api/ordenar`); o texto do leitor 2 (L2) passa a cobrir o negativo; user delegated (AD-002) | y |
| Ordem das conferências | `ESCOLHER_CRITERIO`: vazia, mais de 4 campos, depois da esquerda para a direita desconhecido ou repetido; `ORDENAR`: critério antes de algoritmo; `VALIDAR`: conservação antes da ordem | com dois problemas o teste precisa de uma resposta só; perder registro é mais grave que ordem errada (REQ-F1-06); user delegated (AD-002) | y |
| Última ordenação e última comparação | `ultima_ordenacao` volta com o `desfazer`; `ultima_comparacao` fica nula quando o vetor muda | o placar não pode mostrar números de um vetor que não está na tela (REQ-F1-09); a web lê os dois do estado (leitor 6, L17); user delegated (AD-002) | y |
| Par do `VALIDAR` recusado na web | `fase1.diagnosticar(v)` dá posição, ids, campo e mensagem; T15 o converte no evento `fora_de_ordem` (leitor 6, L12) | `validar` não recebe observador no contrato `Fase`, e o motivo e o par saem da mesma função, sem regra na API (DEC-25); user delegated (AD-002) | y |
| Eventos do `COMPARAR_ALGORITMOS` | os do Bubble, depois os do Merge e por fim os do Quick, cada um com `raia` | as três raias da captura `fase1-comparar` vêm de uma resposta só e a tela não conta eventos (leitor 6, L17); user delegated (AD-002) | y |
| Forma de `embaralhar` | embaralha `v` no lugar, como o design §5.2, e devolve o mesmo `v` | a notação `embaralhar(gerar_registros(5000, 3), 3)` de T-ORD-10 funciona; a Fase 1 sempre embaralha uma cópia da ordem do arquivo; user delegated (AD-002) | y |
| `contadores` opcional | `contadores=None` cria um interno; quem quer os números passa o seu | o `merge_sort` é reusado em tabelas e relatórios (REQ-F5-11), onde a contagem não interessa; user delegated (AD-002) | y |
| Comandos da Fase 1 no terminal | `criterio a,b,c`, `algoritmo <nome>`, `ordenar`, `validar`, `comparar` e `reembaralhar <s>`, mais os comuns `desfazer`, `reiniciar`, `estado`, `ajuda` e `voltar`; `ajuda` lista os comandos até T11 trocá-la pelo texto de Instruções (B5-63 do leitor 5) | mesmos nomes das ações da API (leitor 2) e dos comandos comuns do design §11.2; user delegated (AD-002) | y |
| Benchmark: opções, gravação e falhas | `--tamanhos`, `--repeticoes` e `--saida`; grava só no fim, deixando o arquivo anterior intacto se algo falhar; códigos 0, 1 e 2 | Resultados lê o arquivo (AD-016) e um arquivo pela metade quebraria a tela; o teste precisa de tamanhos pequenos e de outra pasta; o default leva cerca de 1 a 2 minutos [estimado do Bubble medido nesta escrita]; user delegated (AD-002) | y |
| Fase 1 com arquivo que não carrega | `Fase1(caminho).estado_inicial()` lança o `ErroCarga`; a tela mostra o motivo e volta ao menu | estado de erro da tela: o arquivo do jogo é fixo, mas o teste prova que a recusa chega ao jogador sem traceback (RNF-03); user delegated (AD-002) | y |
| Dica e solver da Fase 2, "opcionais" na DEC-06, com T-F2-04 e T-F2-08 no aceite de T07 (leitor 3, L01) | construídos em T07, na fatia que entra depois de T03 | a DEC-06 trata do que o EP exige, não do catálogo de testes; são 32 estados; a dica é a saída do beco que o design descreve; user delegated (AD-002) | y |
| Texto de ACEITAR, GUARDAR e ARQUIVAR com a fila vazia, que o design só dá para CONSULTAR (L02) | "fila vazia", conferida antes de qualquer outra condição | é o texto de CONSULTAR e faz par com "pilha vazia"; o estado é alcançável; user delegated (AD-002) | y |
| Texto com a esperada nula, quando a lista está completa (L03) | "cadeia completa: <item> não entra na custódia" em ACEITAR e RETIRAR; "esperada: nenhuma (cadeia completa)" na tela | o modelo do design imprimiria "(None)"; o caso é alcançável com o alvo padrão e, com `["E4", "E2"]`, em 13 estados fora a vitória; user delegated (AD-002) | y |
| Qual motivo sai quando mais de uma condição falha | nas regras: origem vazia, item já na custódia, cadeia completa, regra da esperada ou do alvo; na carga do JSON: campos, evidências, alvo, capacidade | uma recusa tem um motivo só, e o teste precisa saber qual; a fila vazia primeiro segue L02; user delegated (AD-002) | y |
| `buscar` "recusa duplicata" (design §4.3), sem regra nem texto no §6.1 (L05) | validar o JSON na carga e pôr a guarda `lista.buscar(item)` em `pode_aceitar` e `pode_retirar`, com "<item> já está na custódia", testada por chamada direta | dá uso real a `buscar` na Fase 2 (ep §6.2) sem mudar número nenhum; com um JSON válido a duplicata não se alcança jogando; user delegated (AD-002) | y |
| Formato e validação de `custodia_fase2.json` (L06 e L05) | campos `id`, `nome`, `evidencias`, `alvo` e `capacidade`, com `nome` opcional; recusas "campo ausente", "evidências vazias", "evidência repetida", "alvo com item repetido", "alvo cita evidência inexistente" e "capacidade inválida" | o princípio P3 do design §1 põe os alvos nos dados; com a capacidade no JSON as capacidades 1, 2, 3 e 6 se testam sem mudar código; o design §3.1 valida cenários na carga; user delegated (AD-002) | y |
| Nome e lugar dos contadores de T-F2-06 e T-F2-12 (L07) | `insercoes_lista`, `remocoes_lista` (custódia e arquivo juntos) e `devolucoes_frente`, no estado da custódia; em 0 em `estado_inicial()` e, por isso, no `reiniciar`; fora da comparação de T-F2-11 | o princípio P6 do design §1 (medir com contadores) e nomes fixos para os testes; user delegated (AD-002) | y |
| Ordem das ações candidatas (L08) | ACEITAR, GUARDAR, ARQUIVAR, RETIRAR | a BFS devolve a solução de T-F2-02, a primeira que o design escreve; as contagens de T-F2-08 não dependem da ordem; decisão D22 do orquestrador; user delegated (AD-002) | y |
| Dono do histórico da Fase 2 (L09, item a) | um só histórico, a `Pilha` de registros da `SessaoManual`; as fatias de domínio, anteriores a T04, guardam os registros numa `Pilha` do próprio teste | um mecanismo de desfazer (DEC-05, "em todas as fases") e uma sessão por fase na web (design §11.4); user delegated (AD-002) | y |
| Selo e soluções de máquina (L09, item c) | a dica e o Resolver nunca concedem selo; `dominio/fase2.py` não importa o Progresso; só a sessão da Fase 2 concede o Selo 2 | o selo vem do jogo (REQ-GER-12; T-INT-02); a custódia da Fase 5 não pode conceder o Selo 2; user delegated (AD-002) | y |
| Superfície da dica e do aviso "sem jogadas" (L11) | `dica(s)` e `sem_jogadas(s)` no domínio; comando `dica` na CLI; o aviso no retorno de `jogar`; a rota `POST /api/fase/2/dica`, com o texto em `aviso`, fica no plano interface-web | o JavaScript não calcula a dica, e a dica não é recusa nem entra no histórico; decisão D12 do orquestrador; user delegated (AD-002) | y |
| `dica` com a fase concluída | continua valendo e responde "há solução": a busca acha a vitória no próprio estado | a dica só lê, como `estado`; AD-014 recusa só as jogadas e o `desfazer`; user delegated (AD-002) | y |
| CONSULTAR e ações desconhecidas (L12) | CONSULTAR só lê, nunca é BLOQUEADO, não entra no histórico nem em `acoes_candidatas` e mostra "fila vazia" ou "pilha vazia" no lugar do item; outro tipo em `validar` → "ação desconhecida: <tipo>", sem erro | o design põe "fila vazia" na coluna de recusa de CONSULTAR, que não tem pré-condição; `validar` "nunca lança erro por jogada inválida" (design §3.2); user delegated (AD-002) | y |
| `aplicar` chamado com uma ação recusada | lança erro com o motivo de `validar` e não muda nada | o princípio P2 do design §1: nenhuma estrutura muda antes de a regra aprovar, também fora da sessão (solver e Fase 5); user delegated (AD-002) | y |
| Campos do `transferir` depois de AD-005 | `t`, `item`, `de`, `para`, `frente`, `sai` e `entra`: `frente` fica, e `sai` e `entra` valem `frente`, `fim` ou `topo` | a decisão D3 do orquestrador junta o D6 do leitor 3, que tem `frente`, ao L13 do leitor 6; T-WEB-06 confere `frente`; com as pontas, refazer os eventos dispensa tabela por estrutura; user delegated (AD-002) | y |
| Forma de `confirmacao()` (L14) | método do estado da custódia; `evidencias` na ordem da fila; `id_lote` = `id` do JSON na fase avulsa e o do lote na Fase 5; tuplas; `None` antes da vitória; construção por argumentos nomeados | T07 fica independente do lote, e T10 confere id e evidências (T-F5-11); os leitores 3 e 5 dão ordens diferentes aos argumentos; user delegated (AD-002) | y |
| Entrada da Fase 2 antes do menu de T11 e nome dos comandos (L15) | o menu mínimo de T04 ganha a opção `2`, "Fase 2 — A Central de Triagem"; comandos `consultar`, `aceitar`, `guardar`, `retirar`, `arquivar`, `dica` e os comuns do design §11.2, sem diferenciar maiúsculas | a fatia precisa ser jogável no terminal; o título é o oficial (decisões do orquestrador, §3); user delegated (AD-002) | y |
| Mensagem de abertura do ep §6, que nenhum T-* exibe (conferência com o PDF, item 1) | as três frases aparecem ao abrir a Fase 2, vindas de `MENSAGENS` | o EP a escreve para a fase; com a DEC-15 a primeira frase fica como narrativa; a web pode mostrar o mesmo texto; user delegated (AD-002) | y |
| Detalhes da tela de texto que o design §6.3 não fixa | pilha com um item por linha do topo à base e "topo" no primeiro; histórico com as 5 mais recentes, da mais antiga para a mais recente, cada uma como `GUARDAR(E1)`; vazias: `frente → [] ← fim`, pilha e lista "vazia", arquivo "vazio" | a ordem cronológica lê como um registro; um formato fixo é o que o teste confere; user delegated (AD-002) | y |
| Resolver da custódia com DFS e com dominância (o design §11.1 deixa escolher algoritmo e política para a custódia) | `resolver custodia` aceita `bfs`, `dfs` e `dfs_iterativa`; a dominância é recusada com "política de dominância não vale para a custódia: o estado não tem energia" no stderr e código 2 | a dominância compara energias (DEC-04), que a custódia não tem: aplicada à chave `(i, pilha, j)`, daria números sem sentido; user delegated (AD-002) | y |
| Rótulos da análise na saída de `resolver custodia` | "estados alcançáveis", "ações na solução mínima", "soluções mínimas", "estados sem ação válida" e "estados sem saída", cada um seguido do número | o teste confere texto fixo, no estilo "rótulo número" das métricas de T03; user delegated (AD-002) | y |
| Números que os documentos não trazem | BFS 32/29/28/7 com `max_fronteira` 9; DFS 18/18/17/2 com `prof_max` 7; alvo `["E4", "E2"]` 57/7/3/18/44; 88 pares recusados | recalculados nesta etapa por uma enumeração própria, fora do repositório, que também reproduziu os números [oráculo] das capacidades 1, 2, 3 e 6 e os 40 pares; batem com o leitor 3; user delegated (AD-002) | y |
| Ordem das fatias de T07 em relação a T03 e T04 | as duas fatias de domínio entram logo depois de T01; a da dica e do solver, depois de T03; a jogável no terminal, depois de T04 | o Selo 2, "nada a desfazer", "fase concluída" e `reiniciar` são da sessão e do `Progresso` mínimo de T04 (AD-006); a onda B só pede T03 para o solver; user delegated (AD-002) | y |
| Onde moram os textos de recusa que as Instruções mostram (leitor 5, L3) | `MENSAGENS` em `dominio/fase1.py`, `fase2.py`, `mapa.py`, `sessao.py`, `fase4.py` e `fase5.py`, mais `dominio/instrucoes.py`; motivo = `MENSAGENS[chave].format(...)`; `ajuda` mostra o mesmo texto; cada regra traz um exemplo feito com o cenário da fase | recusa e instrução com uma fonte só: Instruções, CLI e API mostram o mesmo texto, e a enumeração das recusas pega divergência; decisão D18 do orquestrador; user delegated (AD-002) | y |
| Etapas e ações da Fase 5 (L5) | LOTE → ORDENACAO → CUSTODIA → ROTA → ENCERRADA, com transição automática; ordenação errada mostra o primeiro erro e não avança; ação de outra etapa é recusada; `desfazer` só dentro da etapa; `reiniciar` volta ao lote; o selo 5 exige a rota jogada com `MOVER`, e o solver entra só no relatório | T-INT-03 precisa de um roteiro estável; desfazer entre etapas reabriria uma confirmação já emitida; o REQ-F5-07 pede jogo manual e solver sem um virar atalho do outro; user delegated (AD-002) | y |
| Conteúdo do arquivo de progresso e o que é "corrompido" (L6) | o formato da porta P53; corrompido é qualquer desvio; arquivo inexistente tem mensagem própria; salvar sobrescreve; carregar troca selos e log de uma vez; `instante` em ISO 8601 local com segundos, com relógio injetável nos testes; sem assinatura contra edição manual | regra objetiva para T-MEN-02 e carga atômica (design §1 P2); a assinatura seria custo sem exigência do EP, e a limitação fica na nota do T11; user delegated (AD-002) | y |
| `conceder(5)` sem os selos 1 a 4 (L6) | recusado, com `selos` igual | não existe estado impossível, como a Fase 5 vencida sem estar liberada; user delegated (AD-002) | y |
| Linhas, ordem e empate da tabela BFS × DFS e métricas do relatório (L7) | 8 linhas (S2, S3) × (BFS, DFS) × (exata, dominância), nessa ordem de entrada, Merge Sort crescente por `expandidos`, empate na ordem de entrada; métricas da rota do jogador e de BFS e DFS exatas em S3; r = 3 no Resolver e no relatório; a impressão de S3 mostra a contagem e os 20 primeiros estados da ordem de visita | o T-F5-10 ganha um valor esperado único, e o empate 16/16 exercita a estabilidade que o REQ-F5-11 cobra; user delegated (AD-002) | y |
| O que mostram Execuções e Relatório final em Resultados (L8) | Execuções são as buscas do Resolver no processo, em memória e fora do arquivo de progresso, ordenadas por `expandidos` com Merge Sort; Relatório final é o último emitido no processo; tela sem dado diz o que fazer | nenhuma tela vazia sem explicação, e tudo é determinístico menos o tempo; os benchmarks seguem AD-016; user delegated (AD-002) | y |
| Canal da frase "cadeia incompleta" (L9) | `aviso`, com "JÁ EXPLORADO; " na frente quando os dois valem | o movimento foi aceito, e a ordem fixa mantém T-WEB-01 determinístico; user delegated (AD-002) | y |
| Onde ficam Cofre, salvar e carregar na interface textual (L10) | dentro de `1 Jogar`: `1` a `5` (fases), `6 Cofre de Verificação`, `s salvar progresso`, `c carregar progresso` e `0 voltar`; o nome é pedido com a regra do design §11.4 | o menu inicial fica exatamente com os cinco itens do RF01 (T-MEN-01) e o progresso fica junto da campanha; decisão D20 do orquestrador; user delegated (AD-002) | y |
| Selo da própria fase ao reiniciar (L11) | selo ganho nunca sai; só carregar outro arquivo troca o conjunto | tirar o selo puniria quem reinicia para estudar e poderia fechar a Fase 5 no meio da demonstração; user delegated (AD-002) | y |
| Textos que os documentos não fixam (L12) | "opção inválida: escolha 1, 2, 3, 4 ou 0"; "falta: selo 4" e "faltam: selos 3, 4"; a abertura da Fase 5 com a 2ª frase do §9 do EP sem mudança; "Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é consistente."; os 7 itens e os motivos do relatório; as mensagens do progresso; "relatório de encerramento ainda não emitido: conclua a Fase 5"; "docs/uso_iag.md não encontrado"; "benchmark ainda não rodado: use python3 -m urna_logica benchmark"; "nenhuma execução neste processo: use 2 Resolver"; "lote desconhecido: Verídia-Sul"; "ação fora da etapa: MOVER (etapa atual: lote)"; "comando desconhecido: pular (use ajuda)" | seguem os padrões já fixados ("(esperada: E2)", "faltam E1, E6"), e o texto exato vira valor de teste; o do Cofre é o mesmo da tela de referência `cofre-aberto`; user delegated (AD-002) | y |
| Desempate da cadeia (L13) | por `id_registro` | o rótulo E vem da ordem de auditoria e misturaria dois critérios; o lote de teste com VR-0110 às 17:05:00 separa as duas leituras; decisão D23 do orquestrador; user delegated (AD-002) | y |
| Dados do lote que o design não fixa (L14) | `opcao` de `OPC-1` a `OPC-5` em ciclo; "Verídia-Norte" são as 12 linhas mais `VR-0107` com outros dados; linhas na ordem da tabela do design §10.2; lotes na ordem do arquivo | valores fixos e fictícios, sem efeito nos números do oráculo; a recusa vem do id, e não de uma linha idêntica; user delegated (AD-002) | y |
| Exemplo das Instruções (leitor 6, L23) | `instrucoes(n)` traz `exemplo` com `cenario` e `acoes`; a interface o roda numa sessão temporária; na Fase 3, S0 com B, F, D, B, F | mostra a regra com o texto do domínio sem tocar na partida do jogador; user delegated (AD-002) | y |
| Comandos da Fase 5 na interface textual | `lote`, `ordenar`, os quatro da custódia, vértice ou `mover`, mais os comuns do design §11.2, sem diferenciar maiúsculas | espelham as ações da porta P49 e os comandos das Fases 1 a 3, e dão ao T-INT-03 um script estável; user delegated (AD-002) | y |
| Entrada do log e semente da Fase 1 (leitor 2 C47 contra leitor 5 B5-12) | `resultado` só ACEITO, BLOQUEADO ou OBJETIVO; `acao` em texto com os parâmetros, e a semente vai no texto da ação ("REEMBARALHAR 2027") | atende o design §5.2 ("a semente fica registrada no log") sem criar um quarto resultado; user delegated (AD-002) | y |
| Quem alimenta o log global (leitor 5) | `SessaoManual(fase, progresso=None, ao_registrar=None)` tem o gancho desde T04 (critério 114); a `SessaoFase5` o ganha em T11 (critério 423); T11 liga os dois a `progresso.registrar` | o log é de T11 (AD-006), e a sessão é o único ponto por onde passa toda jogada; com o gancho já em T04, T11 liga o log sem mexer na sessão; user delegated (AD-002) | y |
| Quem emite `selo` 5 e `cofre` | a sessão da Fase 5, pelo observador da jogada que encerra a fase | AD-005 põe o observador na tarefa dona, e a ordem é a do leitor 6 (L12); user delegated (AD-002) | y |
| README com os comandos (leitor 5, conferência com o PDF, item 13) | `README.md` nasce em T11, junto do menu | o EP §16 pede instruções para execução, e nenhuma tarefa o entregava; user delegated (AD-002) | y |
| Formato da nota de tarefa | seção "## Para explicar na apresentação" com "- Ideia:", "- Complexidade:" e "- Onde está:" | dá ao teste o que conferir e à apresentação um roteiro (REQ-IAG-02); user delegated (AD-002) | y |
| Lugar e forma do teste do registro de IAG (leitor 5, conferência item 11) | teste automático em `tests/test_uso_iag.py`, com a fatia de T13 logo depois de T01, e rodando em toda fatia seguinte | o tasks.md diz "revisão" para T13; o teste pega o esquecimento na própria fatia que esqueceu; user delegated (AD-002) | y |
| Valores marcados [derivado] nos exemplos | calculados nesta etapa com uma implementação própria das regras R1–R7, fora do repositório; não estão no oráculo | a mesma implementação reproduz todos os números [oráculo] de S2 e S3; se a construção divergir, vale o oráculo e o desvio vira um AD novo, com a explicação (tasks §0 regra 4); user delegated (AD-002) | y |

**Open questions:** none - all resolved or logged above.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| tasks.md §2, linha de T15: o observador `ao_evento` "em ordenação, busca, AVL, custódia e mapa" é entrega de T15; design §3.2: `aplicar(s, a)` | o observador nasce na tarefa dona e é testado no núcleo: mapa em T02, busca em T03, sessão em T04, AVL em T05, ordenação e Fase 1 em T06, custódia em T07, Fase 4 em T09 e Fase 5 em T10 (`cadeia`, `selo` 5 e `cofre`); `aplicar` e `desfazer` recebem `ao_evento`; T15 só converte os eventos em JSON | y - AD-005 |
| design §11.5: `desbalanceado {no, fb}` | `desbalanceado {no, fb, nos}`, com o retrato da árvore antes da rotação; nenhum `arvore` sai desbalanceado | y - AD-005 |
| design §11.5: `transferir {item, de, para, frente}` | `transferir {item, de, para, frente, sai, entra}`, com `sai` e `entra` em `frente`, `fim` ou `topo` | y - AD-005 |
| design §11.5: "Algoritmos, estruturas e fases aceitam um observador opcional `ao_evento`" | `Fila`, `Pilha` e `ListaDupla` não aceitam observador; entre as estruturas, só a `AVL` aceita, e a `VisitadosAVL` o repassa | y - AD-002 (a lista de produtores do AD-005 não inclui as lineares) |
| tasks.md §2 e §3: `progresso.py` entregue por T11 e consumido por T04 a T10; tasks §1: "Fica para depois: Progresso salvo, selos" | `Progresso` mínimo em T04, com os selos em memória, usado pelos selos 1 a 4; T10 acrescenta o Cofre; T11 completa log, trava, salvar e carregar | y - AD-006 |
| design.md §5.7: "`COMPARAR_ALGORITMOS` (benchmark)" | na fase, `COMPARAR_ALGORITMOS` roda os três algoritmos sobre o vetor atual (identidade §9.2); o benchmark de tamanhos é `python3 -m urna_logica benchmark`, que grava `docs/relatorio/benchmark.json`, lido por Resultados | y - AD-016 |
| design §3.2 e §5.7 e T-SES-05: recusam "novas ações" depois do objetivo, e o `desfazer` da sessão não olha o objetivo | depois do OBJETIVO, em toda fase, jogadas e `desfazer` voltam BLOQUEADO "fase concluída"; `reiniciar` e `estado` continuam valendo, e o selo fica | y - AD-014 |
| design §3.2: `jogar` empilha sempre o registro de `aplicar` (`historico.empilhar(r)`) | `jogar` empilha só registro não nulo; a Fase 1 devolve `None` nas escolhas, em `VALIDAR` e em `COMPARAR_ALGORITMOS` (critério 111) | y - AD-002 |
| design §6.1: `pode_guardar(pilha, C)`, que não recebe a fila, embora a pré-condição seja "fila não vazia e tamanho(pilha) < C" | `pode_guardar(fila, pilha, capacidade)` | y - AD-018 |
| design §7.3: "porta X fechada: requer Y"; design §11.2: "D (porta PAINEL fechada)" | "porta AUT@BF fechada (requer AUT)" no replay, na CLI, nas Instruções e na lista de saídas | y - AD-008 |
| tasks §2, T03: "DFS iterativa (opcional)"; design §7.6 | DFS iterativa obrigatória em T03, com a `Pilha` própria, marcando ao desempilhar | y - AD-007 |
| tasks.md §2: T-F4-07 no aceite de T08 | T-F4-07 no aceite de T10, que cria S3 | y - AD-009 |
| design §10.4: `cadeia` e `locais` escritos como dados de S3 | `cenario_s3.json` grava `cadeia` [] e `locais_cadeia` {}; os dois vêm da derivação do lote; `secao` nos vértices I a L | y - AD-009 |
| tasks.md §3, contrato "Cenário de mapa (JSON)": sem coordenadas | `x` e `y` por vértice em `cenario_s0.json` a `cenario_s3.json`, ignorados pelo domínio | y - AD-010 |
| tasks §2, T00: "`python -m unittest` roda vazio"; no Python 3.14 a suíte vazia sai com 5 | T00 entrega um teste estrutural da regra de dependência em vez de uma suíte vazia | y - AD-002 |
| tasks.md §2: `Visitados` (interface e `VisitadosLista`) em `busca.py` (T03) e `VisitadosAVL` na entrega de `avl.py` (T05) | as três classes em `urna_logica/algoritmos/visitados.py`; `busca.py` importa de lá; `estruturas/avl.py` não conhece estados | y - AD-002 |
| tasks.md §2: T05 depende só de T01, com aceite T-AVL-*, T-S0-07 e T-S1-13 | duas fatias da AVL isolada correm junto com T02 → T03; T-S0-07 e T-S1-13 fecham T05 na fatia de integração (S20), depois de T03 | y - AD-002, AD-004 |
| design §2: `estruturas/` com `fila.py`, `pilha.py`, `lista_dupla.py` e `avl.py`; nenhum `dominio/sessao.py` nem `algoritmos/visitados.py` | mais `estruturas/erros.py` (erros próprios), `estruturas/arvore_busca.py` (altura sem balanceamento), `dominio/sessao.py` e `algoritmos/visitados.py`; a regra "não importam nada do projeto" continua | y - AD-002 |
| tasks §3 (`Resultado da busca`, `Visitados`); design §3.1 (`NoBusca`); design §3.2 (`Fase`) | contratos com campos a mais: `fronteira_final`; `obter` e `metricas_indice`; `pai` e `estado` em `NoBusca`; `selo`, `dominancia_manual` e `respostas_ocultas` na fase | y - AD-002 |
| tasks §2: CLI em T04 | `resolver` nasce em T03, e T04 acrescenta `--texto` | y - AD-002 |
| tasks §2: "trilha com `ListaDupla`" em T08 | a trilha em `ListaDupla` nasce em T04 | y - AD-002 |

## Sources

- `outputs/oraculo/ep.txt` (texto de `EP/EP Urna Lógica.pdf`), §1.1, §5 a §10, §13 a §15 e §17 -
  binding - fases, regras, estruturas, algoritmos, etapas, curadoria de IAG e avaliação
- `outputs/contexto-final/requirements.md` (REQ-*, RF*, RNF-*, AMB-01 a AMB-17 e DEC-01 a DEC-27) -
  binding - requisitos e decisões que cada critério rastreia
- `outputs/contexto-final/design.md` §1 a §14 - binding - princípios, contrato de fase, estruturas,
  regras R1–R7, Fases 1 a 5, eventos, linha de comando e complexidade
- `outputs/contexto-final/tasks.md` §0 a §6 - binding - tarefas T00 a T13, ondas, contratos e os
  testes T-* que os critérios citam
- `outputs/contexto-final/identidade-visual.md` §9 - binding - o texto de ordem da Fase 1 e as três
  raias de Comparar algoritmos, que o domínio produz e a interface de texto mostra
- `outputs/contexto-final/comparacao.md`, linhas 7, 10 e 17 da tabela de diferenças - binding -
  desfazer da Fase 2, fim da Fase 2 sem `Confirmar` e cadeia derivada do lote
- `.specs/STATE.md`, AD-001 a AD-019 - binding - decisões que o plano segue
- `.specs/features/interface-web/referencia/coordenadas/` (`s0.json` e `s1.json`; 2026-12-07) -
  binding - `x` e `y` dos vértices de S0 e S1 (AD-010)
- decisões D1 a D24 do orquestrador, aceitas pela delegação do usuário (AD-002) - binding - cada uma
  está escrita no critério, na porta ou na linha de Assumptions que a usa; o número D só indica a
  origem
