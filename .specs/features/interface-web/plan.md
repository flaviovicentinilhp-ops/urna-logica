# Interface web (T15–T18)

**Approved**: 2026-12-06 - user: "mensagem omitida na cópia de entrega"

> Construa com a **tlc-implement**. Cada critério vira uma verificação com prova; nada sob as
> perguntas abertas se decide durante a construção.

## Problem

O avaliador e a turma não veem as estruturas e a busca do jogo trabalhando. O EP pede uma camada de
visualização do estado do jogo, com registros, fila, pilhas, listas, mapa/grafo, pistas e progresso
(§1.1); diz que "a clareza da experiência é obrigatória" (§3); avalia se a professora, que declara
limitação com jogos e usabilidade, consegue jogar (§17, peso 20); e dá bônus à animação da fila, da
pilha, da lista ligada, da AVL e da árvore de busca (§18; DEC-27). O EP não traz outra evidência além
desses trechos.

Hoje o domínio do plano `nucleo` responde só em texto, no terminal. A fila, a pilha e a lista aparecem
como linhas impressas; a BFS de S1 aparece como três números no fim (17, 11 e 10); uma rotação da AVL
aparece como uma sigla (RL); e a recusa "porta AUT@BF fechada (requer AUT)" é uma linha entre outras.
Ninguém na sala pausa a BFS depois do 19º evento para contar 8 estados descobertos e 5 visitados, vê
E1 presa sob E3 na pilha, ou acompanha a chave descendo pela AVL até o nó que desbalanceia. Quem paga
é o aluno: as notas de jogabilidade (20) e de experiência (15) dependem de a professora jogar e
entender sem explicação oral, e a defesa (REQ-IAG-02) fala de algoritmos que ninguém viu funcionar.

Quando isto estiver pronto, a professora roda `python3 -m urna_logica`, o navegador abre sozinho e
ela joga as cinco fases com o mouse ou só com o teclado. A turma vê cada comparação, transferência,
onda da BFS e rotação acontecer, pode pausar no passo 19 e contar 8, 5, 4 e 2, e cada número da tela
é o mesmo que o terminal e os testes dão, porque a tela só desenha o que o domínio devolve.

## Shape

Reaproveita o domínio inteiro do plano `nucleo` (`SessaoManual`, `validar`, `aplicar`, `desfazer`,
buscas, AVL, ordenações e `Progresso`, com o observador `ao_evento` de AD-005) e a identidade de
`outputs/identidade/`: a tela só desenha o `estado` e anima os `eventos` que a API devolve, sem regra
de jogo no JavaScript (CLAUDE.md; design §11.4 a §11.6). As regras que mudam um resultado (validar,
aplicar, desfazer, ordenar, buscar, contar, conceder selo, montar saídas e mensagens) rodam em
`urna_logica/dominio/` e nos algoritmos que ele chama, alcançados por `python3 -m unittest`; a API só
confere o protocolo e converte JSON, e `tests/test_web_*.py` sobem o servidor com a porta 0 numa
pasta temporária.

1. clique ou tecla numa tela -> `static/js/telas/` (new) - monta a ação do controle, como `{"tipo": "MOVER", "destino": "D"}`, e a entrega a `static/js/api.js` (new), que faz `POST /api/fase/3/acao` com `Content-Type: application/json`
2. `urna_logica/interface/web/servidor.py` (door 10) - confere `Host` (403), rota (404), método (405), `Content-Type` (415) e JSON (400), nessa ordem, põe CSP e `nosniff` (door 7) e passa método, caminho e corpo a `Api.tratar`
3. `urna_logica/interface/web/api.py` (door 5) - pega a trava única, confere os campos (400 "campo inválido: <campo>") e chama `SessaoManual.jogar(acao, ao_evento=Coletor())` da fase
4. `urna_logica/dominio/` (door 3) - `validar` decide `ACEITO` ou `BLOQUEADO` com o motivo; se aceita, `aplicar` muda o estado, empilha o histórico e emite `andar`, `pista`, `porta`, `mecanismo` e `cadeia`; no OBJETIVO concede o selo e emite `selo`
5. `urna_logica/interface/web/eventos.py` (door 2) - `para_json` converte eventos, `estado` e `saidas` (tuplas viram listas; conjuntos, listas ordenadas)
6. `urna_logica/interface/web/api.py` (door 1) - monta o envelope de oito chaves e solta a trava; o servidor responde 200, também na recusa
7. out: `static/js/reprodutor.js` (new) reproduz os `eventos`, `static/js/telas/` (new) desenha o último quadro a partir de `estado`, `static/js/palco.js` (new) anuncia "<resultado>: <motivo ou aviso>" na região `aria-live`, e `static/js/app.js` (door 4) grava a rota da tela com `history.replaceState`
8. salvar: `POST /api/progresso/salvar` -> `urna_logica/interface/web/api.py` (door 5) chama `Progresso.salvar`, que grava `progresso/` (door 6) `<nome>.json` na pasta de trabalho

```mermaid
sequenceDiagram
    participant T as telas
    participant J as api.js
    participant S as servidor.py
    participant A as api.py
    participant D as dominio
    participant E as eventos.py
    participant R as reprodutor.js
    participant P as palco.js
    participant H as app.js
    participant G as progresso
    T->>J: 1. ação do controle
    J->>S: 1. POST /api/fase/3/acao em JSON
    S->>A: 2. Host, rota, método, Content-Type e JSON conferidos
    A->>D: 3. SessaoManual.jogar(acao, ao_evento=Coletor())
    D-->>A: 4. resultado, motivo, estado, saídas e eventos
    A->>E: 5. para_json
    E-->>A: 5. JSON
    A-->>S: 6. envelope de oito chaves
    S-->>J: 6. 200 com CSP e nosniff
    J->>R: 7. eventos para reproduzir
    R->>T: 7. último quadro desenhado do estado
    J->>P: 7. anúncio na região aria-live
    J->>H: 7. history.replaceState com a rota da tela
    A->>G: 8. Progresso.salvar grava progresso/nome.json
```

**Changes underneath**

| Front | What changes |
| --- | --- |
| domain | `motivo` passa a carregar só recusa e erro; o que não é recusa (abertura da fase, "JÁ EXPLORADO", "sem jogadas: desfaça ou reinicie", "sem saída", "há solução", "cadeia incompleta: faltam E1, E6", "progresso salvo em …") vai em `aviso` (door 1) - ninguém ramifica nesses campos hoje; a CLI do plano `nucleo` mostra os dois |
| domain | todo `estado` de fase traz `historico`, do topo para a base (L26), e `NOMES_SELOS` mora em `dominio/progresso.py` (door 9) - lidos pela coluna lateral e pela faixa de selos |
| domain | os eventos de AD-005 ganham `cadeia {evidencia, k}`, `fora_de_ordem {a, b, campo}` e o campo `raia` (door 2); `rotulo(estado)` fica no domínio (L12), e cada nó da árvore de busca sai com `rotulo` e `estado` decodificado (`pos`, `pistas`, `portas`, `k`, `energia`), para a tela não decodificar bits (D15) |
| stored data | `progresso/<nome>.json` nasce agora, no formato do plano `nucleo` (`{"versao": 1, "selos": [...], "log": [...]}`, door 6) - nada a migrar |
| stored data | `cenario_s0.json` a `cenario_s3.json` nascem com `x` e `y` por vértice (AD-010, door 8) e `docs/relatorio/benchmark.json` é gravado por `python3 -m urna_logica benchmark` (AD-016) - nada a migrar |
| readers | a faixa de selos de toda tela (W1), `#/jogar` (W2 e W8), Resultados (W9) e a CLI `--texto`, que mostra os mesmos `motivo` e `aviso` (plano `nucleo`; Out of scope aqui) |

```mermaid
erDiagram
    Api ||--o{ SessaoManual : "guarda uma por fase"
    Api ||--|| Progresso : "guarda na memória do processo"
    Progresso ||--o{ ArquivoProgresso : "salva e carrega"
    SessaoManual }o--o| Cenario : "joga na Fase 3 e na rota da Fase 5"
    Api ||--o{ Cenario : "serve em GET /api/cenario"
    SessaoManual ||--o{ Evento : "emite a cada jogada"
    Api ||--o{ Execucao : "roda no Resolver e em /api/ordenar"
    Execucao ||--o{ Evento : "emite com eventos true"
    Api ||--o| Benchmark : "lê docs/relatorio/benchmark.json"
    Api ||--o| RegistroIag : "lê docs/uso_iag.md"
```

New: a `Api` guarda as `SessaoManual` e o `Progresso` na memória do processo (door 5); o
`ArquivoProgresso` em `progresso/<nome>.json` (door 6); o `Evento` sai como JSON (door 2); o `Cenario`
ganha `x` e `y` (door 8). One-way constraints: `nome` casa com `^[a-z0-9-]{1,32}$` (door 6); `x` e
`y` ficam dentro da caixa 0 0 1200 800 (door 8); `selos` é lista crescente de inteiros de 1 a 5
(door 9).

Reprodução de uma resposta (o reprodutor; o último quadro sempre vem do `estado`):

```mermaid
stateDiagram-v2
    [*] --> Reproduzindo : resposta com eventos
    [*] --> UltimoQuadro : movimento=0 ou movimento reduzido
    [*] --> Pausado : rota com passo=k, parada depois de k eventos
    Reproduzindo --> Pausado : Espaço
    Pausado --> Reproduzindo : Espaço
    Pausado --> Pausado : seta direita avança um passo
    Pausado --> UltimoQuadro : seta direita no último passo
    Reproduzindo --> UltimoQuadro : último evento reproduzido
    Reproduzindo --> UltimoQuadro : End
    Pausado --> UltimoQuadro : End
    UltimoQuadro --> Reproduzindo : nova resposta com eventos
    UltimoQuadro --> Reproduzindo : Espaço reproduz do início
    UltimoQuadro --> UltimoQuadro : nova resposta sem eventos
    note right of UltimoQuadro : desenhado do estado da resposta
```

Navegação entre telas (rotas com hash; Esc volta à abertura; em toda troca, a tela anterior sai em
0,3 s e a nova entra em ordem, critérios 45 e 46):

```mermaid
stateDiagram-v2
    [*] --> Abertura : rota da raiz
    [*] --> Desconhecida : endereço fora da gramática
    Desconhecida --> Abertura : Voltar ao menu
    Abertura --> Jogar : tecla 1
    Abertura --> Resolver : tecla 2
    Abertura --> Instrucoes : tecla 3
    Abertura --> Resultados : tecla 4
    Abertura --> ConfirmarSair : tecla 0
    Abertura --> Abertura : outro algarismo anuncia opção inválida
    Jogar --> Fase : teclas 1 a 5
    Jogar --> Cofre : Cofre de Verificação
    Fase --> Fase : U desfaz, R duas vezes reinicia
    Fase --> Instrucoes : tecla ?
    Resolver --> Resolver : escolha do cenário, depois abas BFS, DFS, exata e dominância
    Resolver --> Instrucoes : tecla ?
    Fase --> Abertura : Esc
    Jogar --> Abertura : Esc
    Resolver --> Abertura : Esc
    Instrucoes --> Abertura : Esc
    Resultados --> Abertura : Esc
    Cofre --> Abertura : Esc
    ConfirmarSair --> Abertura : Esc
    ConfirmarSair --> Encerrado : confirma e chama POST /api/sair
    Encerrado --> [*]
```

## Surface

| Route | In | Out | Status | Who |
| --- | --- | --- | --- | --- |
| `GET /` | nada | `static/index.html` | 200; 403; 405 com `Allow: GET` | anyone, só em 127.0.0.1; Host diferente → 403 |
| `GET /static/<arquivo>` | caminho de um arquivo dentro de `static/` | o arquivo, com o tipo da tabela fixa | 200; 403; 404; 405 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `GET /api/estado` | nada | `{ok, motivo, selos, nomes_selos, fase5_liberada, fase5_motivo, cofre_aberto, cofre_motivo, fases}`; `fases` com as chaves "1" a "5", cada uma `{estado, saidas}` ou `null` | 200; 403; 405; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `GET /api/cenario/<id>` | `<id>` de `s0` a `s3` | `{ok, motivo, cenario}`, com `id`, `nome`, `vertices` com `x` e `y`, `arestas`, `portas` com `id`, `aresta` e `requisito`, `inicio`, `destino`, `energia_inicial`, `requisitos_objetivo`, `cadeia` e `locais_cadeia` | 200; 403; 404; 405; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/fase/<n>/iniciar` | `{"cenario": "s0"}`, `"s1"` ou `"s2"` na Fase 3; `{}` nas outras | envelope de oito chaves; `resultado null`; `aviso` com a abertura da fase; Fase 5 travada: `ok false`, `BLOQUEADO`, "falta: selo 4", `estado null` | 200, também na recusa; 400; 403; 404 (fase fora de 1 a 5); 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/fase/<n>/acao` | `{"acao": {"tipo": "...", ...}}` | envelope de oito chaves | 200, também na recusa; 400; 403; 404; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/fase/<n>/desfazer` | `{}` | envelope, com os eventos inversos | 200, também na recusa; 400; 403; 404; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/fase/<n>/reiniciar` | `{}` | envelope; `resultado null`; `eventos []`; `selos` igual | 200, também na recusa; 400; 403; 404; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/fase/2/dica` | `{}` | envelope; `resultado null`; `aviso` "sem saída" ou "há solução"; estado e histórico intactos | 200, também na recusa; 400; 403; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/resolver` | `{cenario, algoritmo, politica, eventos}`: `cenario` de `s0` a `s3` ou `custodia`; `algoritmo` `bfs`, `dfs` ou `dfs_iterativa`; `politica` `exata` (padrão) ou `dominancia`; `eventos` booleano (padrão `false`) | `{ok, motivo, cenario, algoritmo, politica, sucesso, rota, acoes, metricas, ordem_visita, fronteira_final, arvore, eventos}`; `rota` é a lista de vértices, ou de tipos de ação na custódia; cada nó de `arvore` é `{id, pai, acao, chave, profundidade, rotulo, estado}`, com `estado` = `{pos, pistas, portas, k, energia}` nos cenários de mapa | 200; 400; 403; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/ordenar` | `{algoritmo, criterio, seed, n, eventos}`: `algoritmo` `bubble`, `merge` ou `quick`; `criterio` com 1 a 4 campos distintos; `seed` inteiro maior ou igual a 0; `n` de 0 a 5000 ou ausente | `{ok, motivo, vetor_inicial, vetor, contadores, primeiro_erro, conservado, eventos}`; sem `n`, os 12 registros da Fase 1 embaralhados pela `seed`; com `n`, `embaralhar(gerar_registros(n, seed), seed)` | 200; 400, também "animação limitada a 16 registros"; 403; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `GET /api/instrucoes/<n>` | `<n>` de 1 a 5 | `{ok, motivo, titulo, objetivo, comandos, selo, regras, exemplo}`; `exemplo` = `{fase, cenario, acoes, respostas}` | 200; 403; 404; 405; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `GET /api/resultados` | nada | `{ok, motivo, execucoes, benchmarks, bfs_dfs, relatorio_final, uso_iag}`; `uso_iag` = `{cabecalho, linhas, aviso}` | 200; 403; 405; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/progresso/salvar` | `{"nome": "demo"}` | `{ok, motivo, aviso, selos}` | 200, também com nome recusado; 400; 403; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/progresso/carregar` | `{"nome": "demo"}` | `{ok, motivo, aviso, selos}` | 200, também com arquivo recusado; 400; 403; 405; 415; 500 | anyone, só em 127.0.0.1; Host diferente → 403 |
| `POST /api/sair` | `{}` | `{"ok": true, "motivo": ""}`; depois o processo termina com código 0 | 200; 400; 403; 405; 415 | anyone, só em 127.0.0.1; Host diferente → 403 |

Erros HTTP, sempre com o corpo `{"ok": false, "motivo": "..."}` e conferidos nesta ordem (L9):

- 403 "host não permitido": `Host` fora de `127.0.0.1:<porta>` e `localhost:<porta>`, ou ausente.
- 404 "não encontrado": rota desconhecida, caminho fora de `static/`, pasta, cenário ou fase
  inexistente.
- 405 "método não permitido", com o cabeçalho `Allow`.
- 415 "envie Content-Type: application/json": `POST` sem `application/json` (com ou sem
  `; charset=utf-8`).
- 400 "JSON malformado": corpo que não é um objeto JSON em UTF-8.
- 400 "campo inválido: <campo>": campo fora do contrato da rota.
- 400 "animação limitada a 16 registros": `eventos` verdadeiro com mais de 16 registros.
- 500 "erro interno": exceção não tratada; o traceback vai só para o terminal.
- Recusa de jogo não é erro HTTP: volta 200 com `ok: false`, `resultado: "BLOQUEADO"` e o mesmo
  `motivo` da interface textual, inclusive "fase <n> não iniciada".

Toda resposta traz `Content-Security-Policy: default-src 'self'; base-uri 'none'; frame-ancestors
'none'` e `X-Content-Type-Options: nosniff`; as de `/api/` trazem também `Cache-Control: no-store` e
`Content-Type: application/json; charset=utf-8`. Tabela fixa de tipos: `.html` text/html, `.css`
text/css, `.js` text/javascript (os três com `; charset=utf-8`), `.svg` image/svg+xml e `.txt`
text/plain com `; charset=utf-8`.

Comandos:

- `python3 -m urna_logica`: sobe o servidor em 127.0.0.1, na primeira porta livre de 8765 a 8775, abre
  o navegador e escreve o endereço com "Ctrl+C para sair"; `--sem-navegador`, `--porta N` e
  `--texto` (este sem socket).
- `python3 -m unittest`: a suíte, com `tests/test_web_servidor.py`, `tests/test_web_static.py`,
  `tests/test_web_api.py` e `tests/test_web_eventos.py`, que sobem o servidor com a porta 0 numa pasta
  temporária.
- `python3 tests/web/preparar_capturas.py <pasta>`: grava os progressos `selos-123`, `selos-1234` e
  `cinco-selos` jogando as fases pela API.
- `python3 tests/web/capturas.py`: sobe um servidor novo por rota e gera as imagens de conferência das
  28 rotas com o comando do Chrome da identidade §11; fica fora da suíte porque precisa do Chrome.

Gramática das rotas reproduzíveis (door 4):

- Telas: `#/`, `#/jogar`, `#/fase/<n>`, `#/resolver`, `#/instrucoes/<n>`, `#/resultados` e `#/cofre`;
  `#/resolver` sem `cenario` é a escolha do cenário.
- Parâmetros: `movimento=0` (sem animação: a tela vai direto ao último quadro; o Resolver pede os
  eventos assim mesmo, porque a régua e o passo de entrada na fila vêm deles);
  `progresso=<nome>` (carrega antes de tudo); `cenario=<id>`; `algoritmo=bfs`, `dfs`, `dfs_iterativa`
  ou `bfs,dfs` (lado a lado); `politica=exata` ou `dominancia`; `jogadas=<fichas>`; `passo=<k>`
  (congela a reprodução depois de k eventos, ou de k passos agrupados).
- `jogadas` é uma lista de fichas separadas por vírgula; cada ficha é uma chamada à API, na ordem, e
  uma recusa no meio não interrompe. Comuns: `desfazer`, `reiniciar`. Fase 1:
  `criterio:zona.secao.timestamp`, `algoritmo:merge`, `ordenar`, `validar`, `reembaralhar:2027`,
  `comparar`. Fase 2: `aceitar`, `guardar`, `retirar`, `arquivar`, `dica`. Fase 3: o id do vértice.
  Fase 4: `parte:a`, `parte:b`, `mesma`, `diferente`, `qual:1`, `qual:2`, `proximo`, `inserir`, `ll`,
  `rr`, `lr`, `rl`. Fase 5: `lote:<nome com %-codificação>`, `ordenar:<algoritmo>:<campos com ponto>`,
  as fichas da Fase 2 na custódia e ids de vértice na rota.
- Uma rota com `cenario` ou `jogadas` chama `iniciar` e reproduz as fichas; sem os dois, retoma a
  partida da sessão. Durante o jogo a tela grava a rota atual com `history.replaceState`.

Formas que as telas e os testes leem:

```text
Envelope de fase (door 1), sempre com as oito chaves:
{"ok": false, "motivo": "porta AUT@BF fechada (requer AUT)", "resultado": "BLOQUEADO", "aviso": "",
 "estado": {...}, "saidas": [...], "eventos": [], "selos": []}

Saída: {"acao": {"tipo": "MOVER", "destino": "F"}, "ok": false, "motivo": "porta AUT@BF fechada (requer AUT)"}
  uma por ação de acoes_candidatas, na ordem dela:
  Fase 1: ORDENAR, VALIDAR, COMPARAR_ALGORITMOS (critério, algoritmo e semente são controles da tela)
  Fase 2: ACEITAR, GUARDAR, ARQUIVAR, RETIRAR (D22)
  Fase 3 e rota da Fase 5: um MOVER por vizinho, em ordem crescente de id
  Fase 4: as respostas possíveis da pergunta atual

estado por fase (todos com "historico" do topo para a base e "concluida"):
Fase 1: {"seed": 2026, "vetor": [12 registros], "criterio": null, "algoritmo": null,
         "ultima_ordenacao": null, "ultima_comparacao": null, "historico": [], "concluida": false}
         ultima_ordenacao = {"comparacoes", "movimentacoes", "tempo_ms"}
         ultima_comparacao = [{"algoritmo": "bubble", "comparacoes", "movimentacoes", "tempo_ms"}, merge, quick]
Fase 2: {"fila": [...], "pilha": [...], "capacidade": 3, "lista": [...], "arquivo": [...],
         "alvo": ["E2","E4","E1","E6"], "esperada": "E2", "itens": {...}, "historico": [], "concluida": false}
         fila da frente para o fim; pilha da base para o topo
Fase 3: {"cenario": "s1", "pos": "D", "pistas": ["AUT"], "portas": ["AUT@DF","AUT@EF"], "k": 0,
         "energia": 4, "chave": [3,1,3,0,4], "trilha": ["B","D"], "historico": [...], "concluida": false}
         trilha sem o vértice inicial; a tela põe cenario.inicio na frente
Fase 4: {"parte": "A",
         "parte_a": {"indice", "total", "cenario", "rotas", "estados", "pergunta", "revelado",
                     "chaves", "difere", "movimentos", "acertos"},
         "parte_b": {"sequencia", "total", "chaves", "inseridas", "arvore", "pendente", "identificadas"},
         "historico": [], "concluida": false}
Fase 5: {"etapa": "LOTE", "lotes": ["Verídia-Centro", "Verídia-Norte"], "lote": null, "ordenacao": null,
         "evidencias": null, "cadeia": null, "locais": null, "custodia": null, "rota": null,
         "relatorio": null, "historico": [], "concluida": false}
         etapa em LOTE, ORDENACAO, CUSTODIA, ROTA, ENCERRADA
         relatorio = {"itens": [7 x {"item", "ok", "motivo"}], "consistente": true}

Ações (corpo {"acao": {...}} de POST /api/fase/<n>/acao):
Fase 1: ESCOLHER_CRITERIO {campos}, ESCOLHER_ALGORITMO {algoritmo}, ORDENAR, VALIDAR,
        REEMBARALHAR {seed}, COMPARAR_ALGORITMOS
Fase 2: ACEITAR, GUARDAR, ARQUIVAR, RETIRAR
Fase 3: MOVER {destino}
Fase 4: ESCOLHER_PARTE {parte}, RESPONDER_CHAVE {resposta}, RESPONDER_F {estado}, PROXIMO_PAR,
        INSERIR_PROXIMA, IDENTIFICAR_ROTACAO {caso}   (D19)
Fase 5: SELECIONAR {lote}, ORDENAR {algoritmo, criterio}, as quatro da Fase 2, MOVER {destino}

Eventos (door 2; design §11.5 com AD-005):
comparar {a, b}; mover {de, para}           posições "v[3]", "aux[0]", "tmp", "pivo"; troca = 3 mover
fora_de_ordem {a, b, campo}                 VALIDAR recusado
raia                                        campo extra em COMPARAR_ALGORITMOS: "bubble", "merge" ou "quick"
transferir {item, de, para, frente, sai, entra}
                                            de/para em fila, pilha, lista, arquivo; sai/entra em frente, fim, topo
descobrir {no, pai, acao, chave, profundidade}; visitar {no}; expandir {no}; duplicado {chave, de}; objetivo {no}
inserir {chave, caminho}; repetida {chave}; desbalanceado {no, fb, nos}; rotacao {caso, no}; arvore {nos}
andar {de, para, energia}; pista {id}; mecanismo {id}; porta {id}; cadeia {evidencia, k}
selo {i}; cofre {aberto}
Ordem numa resposta:
  mapa: andar, pista nova, mecanismo, cada porta aberta em ordem de id, cadeia
  busca: descobrir da raiz; depois, por nó tirado da fronteira, visitar, então objetivo ou
         expandir e um descobrir ou duplicado por sucessor
  AVL: inserir, [desbalanceado, rotacao], arvore; chave repetida: inserir, repetida
  progresso: selo depois dos eventos da jogada; cofre logo depois do selo 5
```

## Landing

A porta n do caminho em Shape é a linha Pn desta tabela.

| One-way door | Literal shape | Alternative rejected |
| --- | --- | --- |
| P1 - Envelope da API, com a recusa em 200 (design §11.4; tasks §3) | `{"ok": false, "motivo": "porta AUT@BF fechada (requer AUT)", "resultado": "BLOQUEADO", "aviso": "", "estado": {...}, "saidas": [...], "eventos": [], "selos": []}`; as oito chaves sempre; `motivo` só recusa; erro de protocolo volta 4xx ou 500 só com `{"ok": false, "motivo": "..."}` | recusa como 4xx: o `fetch` trataria o feedback do jogo como falha e o motivo se afastaria do da CLI (design §11.4 pede o mesmo); chaves opcionais: cada tela teria de testar presença |
| P2 - Formato dos eventos (design §11.5; AD-005) | dicionário com `"t"` e os campos da lista de Surface; posições da ordenação como texto (`"v[3]"`, `"aux[2]"`, `"tmp"`, `"pivo"`); nós da busca por id na ordem de descoberta, a partir de 0; chaves como listas; ids do mapa como texto; um evento por sucessor na ordem de `acoes_candidatas`; extensões `cadeia {evidencia, k}`, `fora_de_ordem {a, b, campo}`, `raia`, e `sai` e `entra` no `transferir` | retrato do estado inteiro a cada passo: a tela carregaria estado e S3 teria megabytes; diferenças de `estado`: a tela teria de conhecer o modelo do domínio; nós referidos pela chave: uma chave volta como duplicado e só o id é único |
| P3 - Observador `ao_evento=None` como parâmetro (tasks §3; AD-005) | `ordenar(v, criterio, algoritmo, contadores, ao_evento=None)`; `bfs(fase, politica="exata", visitados=None, ao_evento=None)`, `dfs(...)` e `dfs_iterativa(...)`; `AVL(ao_evento=None)`; `Fase.aplicar(s, a, ao_evento=None)` e `Fase.desfazer(s, registro, ao_evento=None)`; `SessaoManual.jogar(acao, ao_evento=None)` e `SessaoManual.desfazer(ao_evento=None)`; sem observador nada é registrado e os resultados são os mesmos | barramento global de eventos: estado compartilhado entre requisições e entre testes; funções que devolvem a lista de eventos: mudaria o retorno de todo algoritmo e gastaria memória sem observador |
| P4 - Gramática das rotas reproduzíveis e nomes das capturas (identidade §4 e §11) | `#/<tela>?<parâmetro>=<valor>&...` com as telas, os parâmetros e as fichas de Surface, e os 28 nomes de captura de `abertura` a `instrucoes-3` | rotas do lado do servidor (`/fase/3?...`): exigiriam montar HTML no Python; partida no `localStorage`: poria estado de jogo no navegador |
| P5 - Sessão no servidor, um jogador por processo, trava única (design §11.4) | uma `SessaoManual` por fase e um `Progresso` na memória da `Api`, atrás de uma trava única em `Api.tratar`; o navegador guarda só o que está na tela | API sem estado, com o navegador devolvendo o estado: o navegador forjaria estado e "a tela só desenha" (DEC-25) se perderia; sem trava: o `ThreadingHTTPServer` perderia jogadas (8 `GUARDAR` juntos) |
| P6 - Arquivo de progresso (design §11.4; AD-006) | `progresso/<nome>.json` na pasta de trabalho, nome `^[a-z0-9-]{1,32}$`, conteúdo `{"versao": 1, "selos": [1, 2, 3, 4], "log": [...]}` em UTF-8 com indentação 2 | caminho livre: abre travessia de pastas; pasta do usuário: fica escondida, e a demonstração carrega da pasta do projeto (design §14 item 6) |
| P7 - CSP sem `'unsafe-inline'`, com módulos ES (design §11.4) | `Content-Security-Policy: default-src 'self'; base-uri 'none'; frame-ancestors 'none'` e `X-Content-Type-Options: nosniff` em toda resposta; estilo só por classe ou por `elemento.style.<propriedade>` | afrouxar a CSP para estilo embutido: facilita o JavaScript, mas perde a garantia que T-WEB-10 confere |
| P8 - Coordenadas no JSON do cenário (AD-010) | `"vertices": [{"id": "A", "nome": "Central de Auditoria", ..., "x": 120, "y": 400}]` na caixa `0 0 1200 800`, com os valores das telas de referência | coordenadas fixas no JavaScript: dados do mapa no navegador (tasks §0 regra 8); arranjo automático no JavaScript: as posições e as capturas mudariam |
| P9 - `selos` como lista crescente, com `nomes_selos` (AD-006) | `"selos": [1, 2, 3]` em toda resposta; `"nomes_selos": ["Arquivo", "Custódia", "Rota", "Estados", "Auditoria"]` em `GET /api/estado` | cinco booleanos: a posição 0 seria o selo 1 (Armadilha A19); lista de objetos: repetiria os nomes em toda resposta e se afastaria de `Progresso.selos` |
| P10 - Endereço, portas e Host (DEC-24) | `127.0.0.1`, portas de 8765 a 8775, `Host` igual a `127.0.0.1:<porta>` ou `localhost:<porta>` | `0.0.0.0`: expõe o jogo na rede; porta aleatória: rotas, capturas e demonstração precisam de endereço conhecido |
| P11 - Desenho das URLs | `/` devolve `static/index.html`; `/static/<arquivo>` devolve os estáticos com a tabela fixa de tipos; `/api/<rota>` é a API; o resto é 404 | estáticos na raiz (`/css/...`): disputariam nomes com a API e tirariam o sentido do teste `/static/..` de T-WEB-09 |
| P12 - Rotas além da tabela do design | `GET /api/cenario/<id>` e `POST /api/fase/2/dica` | o cenário dentro de toda resposta: pesa e se repete; a dica como ação de `jogar`: entraria no histórico, e o design §6.1 diz que não entra |

- Nada mais nesta mudança é difícil de desfazer: telas, CSS, módulos de JavaScript e textos da casca
  se refazem num commit.

## Criteria

Numeração global (1, 2, 3…), sem recomeçar por fatia. Cada fatia é um commit com a suíte verde e as
capturas dela aprovadas. W1 a W3 fecham o Incremento 2 (tasks §1) e integram no `main` antes da
onda C do plano `nucleo` (critério 120). Uma tela de fase só começa depois da tarefa de
domínio dela (tasks §2).

### W1: T15 e T16 - servidor e casca: a abertura no navegador e o menu respondendo (P1)

A pessoa roda `python3 -m urna_logica`, a abertura aparece, o menu responde a 1, 2, 3 e 4, P liga o
projetor, cada tela entra em ordem e sai em 0,3 s, e todo erro HTTP volta em JSON. Depende de T00
e do `Progresso` mínimo de T04 (AD-006); as telas usam fixtures até cada rota existir (L31).

**Acceptance Criteria**

1. WHEN `python3 -m urna_logica` roda com a porta 8765 livre THEN o sistema SHALL escutar em 127.0.0.1:8765, chamar `webbrowser.open` com esse endereço e escrever no terminal "Urna Lógica em http://127.0.0.1:8765/ (Ctrl+C para sair)" (design §11.4; DEC-24; L22)
2. WHEN a porta 8765 está ocupada THEN o sistema SHALL escutar na primeira porta livre de 8766 a 8775 e escrever esse endereço: com a 8765 presa por um socket do teste, o endereço escrito é http://127.0.0.1:8766/ (design §11.4; DEC-24)
3. IF as portas de 8765 a 8775 estão todas ocupadas THEN o sistema SHALL escrever "nenhuma porta livre entre 8765 e 8775; use --porta N" e sair com código 1, sem traceback (design §11.4; DEC-24; L22)
4. WHEN `--porta 9000` é dado com a 9000 livre THEN o sistema SHALL escutar só em 127.0.0.1:9000 (design §11.4; DEC-24)
5. IF `--porta 9000` é dado com a 9000 ocupada THEN o sistema SHALL escrever "porta 9000 ocupada" e sair com código 1, sem tentar outra porta (design §11.4; DEC-24; L22)
6. WHEN `--sem-navegador` é dado THEN o sistema SHALL subir o servidor sem chamar `webbrowser.open`, conferido por um dublê que registra as chamadas (design §11.4; DEC-24)
7. WHEN `--texto` é dado THEN o sistema SHALL abrir o menu textual do RF01 sem criar socket: com `socket.socket` trocado por um dublê que lança erro, o menu aparece igual (RNF-06; DEC-24; REQ-GER-09)
8. WHEN o usuário aperta Ctrl+C no terminal do servidor THEN o sistema SHALL fechar o socket e sair com código 0, sem traceback (design §11.4; DEC-24; L22)
9. WHILE o servidor está no ar, ele SHALL estar ligado só a 127.0.0.1 (`server_address[0] == "127.0.0.1"`), e uma conexão ao IPv4 da máquina fora do loopback, na mesma porta, é recusada (T-WEB-09; DEC-24)
10. WHEN todo `import` e `from … import` de `urna_logica/` é lido por `ast` THEN cada nome SHALL estar em `sys.stdlib_module_names` ou começar por `urna_logica` (T-WEB-09; REQ-GER-10; RNF-06)
11. WHEN o servidor responde qualquer pedido (página, arquivo, API ou erro) THEN ele SHALL mandar `Content-Security-Policy: default-src 'self'; base-uri 'none'; frame-ancestors 'none'` e `X-Content-Type-Options: nosniff` (design §11.4; T-WEB-10; DEC-24)
12. WHEN a resposta é de `/api/` THEN o servidor SHALL mandar também `Cache-Control: no-store` e `Content-Type: application/json; charset=utf-8`, com o JSON em UTF-8 sem escapar acentos (design §11.4; DEC-24)
13. WHEN chega `GET /` THEN o servidor SHALL devolver `static/index.html` com 200 e `Content-Type: text/html; charset=utf-8` (design §11.4; DEC-24)
14. WHEN chega `GET /static/<caminho>` de um arquivo de `static/` THEN o servidor SHALL devolvê-lo com o tipo da tabela fixa (`.html` → `text/html; charset=utf-8`; `.css` → `text/css; charset=utf-8`; `.js` → `text/javascript; charset=utf-8`; `.svg` → `image/svg+xml`; `.txt` → `text/plain; charset=utf-8`), os mesmos com `mimetypes.guess_type` trocado por um dublê que devolve `text/plain` (design §11.4; DEC-24; Armadilha A12)
15. IF o cabeçalho `Host` não é `127.0.0.1:<porta>` nem `localhost:<porta>` THEN o servidor SHALL responder 403 com `{"ok": false, "motivo": "host não permitido"}`, também em `GET /`; recusados: `outro.invalid:8765`, `127.0.0.1:9999`, `127.0.0.1.outro.invalid:8765` e `Host` ausente (design §11.4; T-WEB-09; L9)
16. IF a rota não existe, o caminho sai de `static/` ou aponta para uma pasta THEN o servidor SHALL responder 404 com `{"ok": false, "motivo": "não encontrado"}`, sem listar pasta; recusados, mandados crus por `http.client`: `/static/../dominio/mapa.py`, `/static/../servidor.py`, `/static/../../../dominio/mapa.py`, `/static/%2e%2e/servidor.py`, `/static/..%2fservidor.py`, `/static/css/` e `/api/fase/6/iniciar` (T-WEB-09; Armadilha A13)
17. IF o método não é o da rota THEN o servidor SHALL responder 405 com `{"ok": false, "motivo": "método não permitido"}` e o cabeçalho `Allow`: `POST /api/estado` → `Allow: GET`; `PUT /`, `DELETE /` e `PATCH /` → `Allow: GET`; `OPTIONS /api/estado` → 405 sem cabeçalho `Access-Control-*` (T-WEB-09; Armadilha A15; L9)
18. IF uma exceção escapa da `Api` THEN o servidor SHALL responder 500 com `{"ok": false, "motivo": "erro interno"}`, escrever o traceback só no terminal e responder 200 ao pedido seguinte, provado com um dublê da `Api` que lança erro em `GET /api/estado` (DEC-24; L9)
19. WHEN o servidor acaba de subir THEN `GET /api/estado` SHALL devolver `ok: true`, `motivo ""`, `selos []`, `nomes_selos ["Arquivo", "Custódia", "Rota", "Estados", "Auditoria"]` e `fases` com as chaves "1" a "5" nulas (design §9 e §11.4; DEC-24; L5; L8)
20. WHERE `static/` é servido, o sistema SHALL NOT carregar nada de fora de 127.0.0.1: nenhum `src=`, `href=`, `url(`, `@import`, `import … from` ou `fetch(` com esquema ou com `//`, e "http://" e "https://" só aparecem como o identificador de namespace "http://www.w3.org/2000/svg" dentro dos arquivos `.svg` e no texto de `static/icones/LICENSE-lucide.txt`; o JavaScript cria SVG com o `namespaceURI` de um `<svg>` da página (T-WEB-10; AD-013; DEC-24)
21. WHEN `#/?movimento=0` abre no Chrome sem janela THEN o registro de rede SHALL ter só pedidos a 127.0.0.1, e o console SHALL NOT ter erro nem violação de CSP (T-WEB-10; AD-013; DEC-24)
22. WHEN os arquivos de `static/` são somados THEN o total SHALL ser de no máximo 1 500 000 bytes (T-WEB-10; DEC-24)
23. WHEN `static/icones/` e `static/css/tokens.css` são comparados com `outputs/identidade/` THEN os 15 SVG, o `LICENSE-lucide.txt` e o `tokens.css` SHALL ser iguais byte a byte, e cada ícone novo (como `fila`, `pilha` e `cadeado-aberto`) SHALL trazer a origem num comentário do SVG (tasks §0 regra 8; identidade §7; T-WEB-10; DEC-26)
24. WHEN `static/` é varrido THEN ele SHALL NOT ter `<script>` sem `src`, `<style>`, atributo `style=`, atributo `on…=`, `setAttribute('style'`, `eval(`, `new Function(` nem `innerHTML` com texto da API (design §11.4; T-WEB-10; DEC-24)
25. WHEN `static/` é varrido THEN ele SHALL usar só as pilhas `--fonte` e `--fonte-mono` de `tokens.css`, sem `@font-face`, sem arquivo de fonte e sem as fontes Inter, Roboto ou Space Grotesk (identidade §3, §12 e §13; DEC-26; L29)
26. WHEN `static/js/` é varrido THEN ele SHALL ter zero `.sort(`, zero motivos de recusa ("fechada (requer", "não é a esperada", "nada a desfazer", "pilha temporária cheia", "fase concluída", "falta: selo", "repetido") e nenhuma lista de arestas, portas, pistas ou registros (tasks §0 regra 8; DEC-25; CLAUDE.md)
27. WHEN `static/` é varrido por "Lucide" THEN a busca SHALL achar só `static/icones/LICENSE-lucide.txt`, e nenhuma tela mostra nome, logotipo ou marca de terceiros (DEC-26; REQ-GER-01; CLAUDE.md)
28. WHEN o CSS de `static/` é lido THEN `--algoritmo`, `--algoritmo-tinta` e `--algoritmo-claro` SHALL aparecer só em regras cujo seletor tem a classe `algoritmo` (identidade §1 e §6; DEC-26)
29. WHEN alguém abre `#/?movimento=0` num servidor novo THEN the system SHALL show a abertura com o sobretítulo "Verídia, 2042 · Comissão Independente de Verificação", o título "Urna Lógica", o subtítulo "O Enigma da Eleição de Verídia", os cinco selos vazados com nome (Arquivo, Custódia, Rota, Estados e Auditoria), o `cadeado` do Cofre com "0 de 5 selos", a frase "Um selo por fase. O Cofre de Verificação só abre com os cinco.", a manchete "Cinco selos. Um cofre. Nenhum palpite.", o menu Jogar 1, Resolver 2, Instruções 3, Resultados 4 e Sair 0 com o foco em Jogar, os comandos "? ajuda" e "P projetor", a nota "Verídia, seus locais, registros e candidatos são fictícios." e nenhum azul, in `.specs/features/interface-web/captures/abertura.png` (T-WEB-11; RF01; REQ-GER-01; DEC-26)
30. WHEN o jogador aperta 1, 2, 3 ou 4 na abertura THEN o endereço SHALL passar a `#/jogar`, `#/resolver`, `#/instrucoes/1` ou `#/resultados`, respectivamente (RF01; T-MEN-01)
31. IF o jogador aperta na abertura um algarismo que não é 1, 2, 3, 4 nem 0 THEN a região `aria-live` SHALL anunciar "opção inválida: escolha 1, 2, 3, 4 ou 0" e a abertura continua na tela (RF01; T-MEN-01)
32. IF o endereço está fora da gramática de rotas, como `#/xyz`, THEN o sistema SHALL mostrar "Endereço desconhecido: #/xyz" e o botão "Voltar ao menu", que leva a `#/` (REQ-GER-09; L20)
33. WHILE qualquer tela está aberta, o sistema SHALL desenhar um palco de 1920 × 1080 escalado por `transform: scale(…)` para caber na janela, centralizado e sem barra de rolagem, em 1920 × 1080 e em 1280 × 720 (identidade §4; T-WEB-12; DEC-26)
34. WHILE qualquer tela está aberta, cada nó de texto do palco SHALL ter `getComputedStyle(…).fontSize` de 20 px ou mais, medido antes da escala (identidade §3 e §10; T-WEB-12; DEC-26)
35. WHILE o tema escuro do sistema está emulado (`prefers-color-scheme: dark`), a captura da abertura SHALL ser igual, pixel a pixel, à do tema claro (identidade §10 e §12; DEC-26)
36. WHEN o jogador aperta P THEN o sistema SHALL ligar o modo projetor (fios de 3 px, `--mut` trocado por `--ink-2`, coluna lateral só com manchete e placar, velocidade padrão de 0,75×), e P de novo o desliga (identidade §10; T-WEB-12; DEC-26)
37. WHEN um controle recebe foco pelo teclado THEN o sistema SHALL desenhar nele um contorno de 3 px em tinta, afastado 3 px (identidade §10 e §11; T-WEB-12)
38. WHILE qualquer tela além da abertura está aberta, a faixa superior SHALL mostrar os cinco pontos, o `cadeado` e "<n> de 5 selos", com cheio exatamente o ponto de cada número de `selos`: com um dublê da API que devolve `selos [3]`, só o terceiro ponto fica cheio e o texto é "1 de 5 selos"; na abertura, os selos aparecem com nome no corpo (identidade §5; DEC-26; Armadilha A19)
39. WHEN um evento `{"t": "selo", "i": 3}` é reproduzido THEN o terceiro ponto SHALL encher em 0,6 s e a manchete SHALL anunciar "Selo 3 recuperado: Rota", com o nome tirado de `nomes_selos`, provado com um dublê da API (identidade §5; DEC-27; L20)
40. WHEN um botão é desenhado THEN ele SHALL ter altura mínima de 56 px, raio de 8 px e o atalho escrito ao lado, como "U desfazer", cheio em tinta na ação principal e só texto na secundária (identidade §5; DEC-26)
41. IF a API responde 4xx ou 500 THEN o sistema SHALL mostrar o `motivo` da resposta, como "campo inválido: politica", e manter a última tela desenhada, provado com um dublê da API (RNF-03; DEC-24; L9)
42. WHERE uma fixture de `tests/web/fixtures/` corresponde a uma rota que a API já serve, a fixture SHALL ser igual à resposta real dessa rota, menos `tempo_ms` (tasks §2 T16; DEC-25; L31)
43. WHEN a fatia W1 fecha THEN `docs/notas/T16.md` SHALL existir com a seção "Para explicar na apresentação" (a ideia, a complexidade e onde o código está) (tasks §0 regra 4; REQ-IAG-02; CLAUDE.md)
44. WHILE as fatias W1 a W10 são construídas, cada commit de fatia SHALL acrescentar a `docs/uso_iag.md` uma linha com as 6 colunas do §14.4 do EP (número, ferramenta e data, objetivo, trecho aproveitado, alterações e como foi validado) (tasks §0 regra 5; REQ-IAG-01; CLAUDE.md)
45. WHEN uma tela abre sem `movimento=0` e sem `prefers-reduced-motion: reduce` THEN o sistema SHALL fazer uma entrada orquestrada: a manchete, depois o visual principal e por fim os números, com 70 ms entre o início de uma revelação e o da seguinte, cada revelação de 0,6 a 1,4 s e a curva `--curva-entra`; em `document.getAnimations()`, no Resolver de S1 com BFS, a manchete começa em t, o mapa e a árvore em t + 70 ms e o placar em t + 140 ms (início = `startTime` mais o `delay` do efeito), cada `duration` fica entre 600 e 1 400 ms e o `easing` é `cubic-bezier(0.22, 1, 0.36, 1)`; numa tela sem números, entram só a manchete e o visual; com `movimento=0` ou `prefers-reduced-motion: reduce`, a tela SHALL aparecer já no lugar, sem animação de entrada (identidade §8.1, §8.2 e §8.5; DEC-27)
46. WHEN o endereço passa de uma tela a outra, como de `#/` para `#/jogar` pela tecla 1, THEN a tela anterior SHALL sair em 0,3 s com a curva `--curva-sai`, animando só `opacity` e `transform`, e a entrada da tela nova (critério 45) SHALL começar depois do fim da saída: em `document.getAnimations()`, a saída tem `duration` 300 ms e `easing` `cubic-bezier(0.55, 0, 1, 0.45)`, e o início da manchete nova não é anterior ao fim da saída; com `movimento=0` ou `prefers-reduced-motion: reduce`, a troca SHALL ser imediata, sem animação de saída (identidade §8.1, §8.2 e §8.5; DEC-27)

### W2: T15 e T17 - Fase 3 com S0 e S1 jogável no navegador (P1)

A pessoa joga S0 e S1 no navegador: mapa, cadeados, ficha andando, energia, trilha, saídas com motivo,
desfazer e reiniciar. Depende de T04 e das coordenadas de S0 e S1 (AD-010).

**Acceptance Criteria**

47. IF um `POST` chega sem `Content-Type: application/json` THEN o servidor SHALL responder 415 com `{"ok": false, "motivo": "envie Content-Type: application/json"}`; `application/json; charset=utf-8` também vale (design §11.4; T-WEB-09; L9)
48. IF o corpo de um `POST` não é um objeto JSON em UTF-8 THEN o servidor SHALL responder 400 com `{"ok": false, "motivo": "JSON malformado"}`; exemplos: `{"acao":`, `[1,2]` e o byte `\xff` (design §11.4; T-WEB-09)
49. IF um campo do corpo foge do contrato da rota THEN a API SHALL responder 400 com `{"ok": false, "motivo": "campo inválido: <campo>"}` sem tocar em sessão nem progresso: `{"cenario": "s9"}` em `/api/fase/3/iniciar` → "campo inválido: cenario"; `/api/fase/3/acao` sem `acao` → "campo inválido: acao" (design §11.4; DEC-24; L9)
50. IF a ação é bem formada e o domínio a recusa THEN a API SHALL responder 200, não 4xx: `{"tipo": "MOVER", "destino": "F"}` a partir de A em S1 volta `ok: false`, `resultado "BLOQUEADO"` e `motivo "sem conexão"` (design §11.4; T-S1-03; DEC-25)
51. IF um pedido tem mais de um defeito THEN o servidor SHALL responder pelo primeiro na ordem Host 403, rota 404, método 405, `Content-Type` 415, JSON 400 e campo 400: `GET /api/fase/3/acao` com `Host: outro.invalid:8765` → 403; `POST /api/fase/6/iniciar` sem `Content-Type` → 404 (T-WEB-09; DEC-24; L9)
52. IF chega `GET /api/fase/3/acao` THEN o servidor SHALL responder 405 com `{"ok": false, "motivo": "método não permitido"}` e `Allow: POST` (T-WEB-09; DEC-24)
53. WHEN chega `POST /api/fase/3/iniciar` com `{"cenario": "s1"}` THEN a API SHALL responder `ok: true`, `resultado null`, `eventos []`, `estado` com `cenario "s1"`, `pos "A"`, `pistas []`, `portas []`, `k 0`, `energia 6`, `chave [0,0,0,0,6]`, `trilha []` e `historico []`, e `saidas` com `MOVER(B)` e `MOVER(C)`, as duas com `ok: true` (T-S1-01; T-SES-02; design §11.4)
54. WHEN uma rota `/api/fase/3/…` responde 200 THEN o corpo SHALL ter as oito chaves `ok`, `motivo`, `resultado`, `aviso`, `estado`, `saidas`, `eventos` e `selos`, com `motivo ""` quando `ok` é verdadeiro e `aviso ""` sem aviso (tasks §3; design §11.4; DEC-25)
55. WHEN S0 está em `(B, ∅, ∅, 0, 3)` e chega `MOVER(F)` THEN a API SHALL responder 200 com `ok: false`, `resultado "BLOQUEADO"`, `motivo "porta AUT@BF fechada (requer AUT)"` e `eventos []`, com o corpo de `GET /api/estado` idêntico antes e depois e um `desfazer` seguinte desfazendo o `MOVER(B)` (T-WEB-05; T-S0-02; T-SES-01; AD-008)
56. WHEN S0 está em `(B, ∅, ∅, 0, 3)` THEN `saidas` SHALL ser, nesta ordem, `MOVER(A)` livre, `MOVER(D)` livre e `MOVER(F)` com `ok: false` e "porta AUT@BF fechada (requer AUT)" (design §11.2 e §11.4; T-WEB-01; AD-008)
57. IF `POST /api/fase/3/desfazer` chega com a Fase 3 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03)
58. WHEN S1 recebe `MOVER` B, D e F pela API THEN `resultado` SHALL ser `ACEITO`, `ACEITO` e `OBJETIVO`, sem evento `selo` e com `selos` ainda `[]`, porque o selo 3 é de S2 (T-SES-05; REQ-TST-10; design §9)
59. WHILE a Fase 3 está concluída, WHEN chega `MOVER(D)` ou `desfazer` THEN a API SHALL responder 200 com `BLOQUEADO` e "fase concluída", e `reiniciar` e `GET /api/estado` continuam valendo (T-SES-05; AD-014)
60. WHEN chega `POST /api/fase/3/reiniciar` depois de B e D em S1 THEN a API SHALL voltar ao estado `(A, ∅, ∅, 0, 6)` com `historico []`, `resultado null` e `eventos []`, e `selos` fica igual (RF02; REQ-GER-05; REQ-GER-06; T-SES-04)
61. IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 3 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 3 não iniciada" (DEC-25; L9)
62. WHILE a Fase 3 está em andamento, `GET /api/estado` SHALL trazer em `fases["3"]` o `estado` e as `saidas` da última resposta 200 da Fase 3 (design §11.4; DEC-24; L5)
63. WHEN cada estado não objetivo alcançável de S0 e de S1 é reproduzido pela API e cada ação candidata é tentada por `POST /api/fase/3/acao` e desfeita THEN as ações aceitas SHALL ser as de `sucessores`, e `saidas` traz o mesmo conjunto, com o motivo de cada recusa igual ao de `validar` (T-WEB-01; T-INT-01; T-MAP-03)
64. WHEN uma jogada é aceita THEN refazer os eventos sobre o estado anterior SHALL dar o `estado` da resposta: `andar` troca `pos` e `energia` e põe `para` no fim da `trilha`, `pista` acrescenta a pista, `porta` acrescenta a porta e `mecanismo` não muda campo (T-WEB-01; design §11.5; DEC-25)
65. WHEN S1 está em `(B, ∅, ∅, 0, 5)` e recebe `MOVER(D)` THEN `eventos` SHALL ser exatamente `[{"t":"andar","de":"B","para":"D","energia":4}, {"t":"pista","id":"AUT"}, {"t":"porta","id":"AUT@DF"}, {"t":"porta","id":"AUT@EF"}]`, e o estado tem `pos "D"`, `pistas ["AUT"]`, `portas ["AUT@DF","AUT@EF"]`, `k 0`, `energia 4` e `chave [3,1,3,0,4]` (T-S1-02; design §11.5; L12)
66. WHEN a ficha volta a um vértice cuja pista já foi coletada THEN `eventos` SHALL ter só o `andar`: em S1, na sequência B, D, B, D, a quarta resposta traz só `{"t":"andar","de":"B","para":"D","energia":2}` (design §11.5; DEC-25; L12)
67. WHEN `desfazer` reverte um `MOVER` THEN `eventos` SHALL ser um único `andar` no sentido inverso, com a energia restaurada: em S1, depois de B e D, `desfazer` devolve `[{"t":"andar","de":"D","para":"B","energia":5}]` e o estado `(B, ∅, ∅, 0, 5)` com `chave [1,0,0,0,5]` (design §11.5; T-SES-02; L12)
68. WHEN chega `GET /api/cenario/s1` THEN a API SHALL responder `ok: true` e `cenario` com `id`, `nome`, os 6 `vertices` com `x` e `y` dentro da caixa 0 0 1200 800, as 7 `arestas`, as `portas` com `id`, `aresta` e `requisito`, `inicio "A"`, `destino "F"` e `energia_inicial 6` (design §7.2; AD-010; DEC-25; L3)
69. IF chega `GET /api/cenario/s9` THEN a API SHALL responder 404 com `{"ok": false, "motivo": "não encontrado"}` (T-WEB-09; L3; L9)
70. WHEN uma tela de fase abre sem `cenario` nem `jogadas` na rota THEN o sistema SHALL retomar a partida da sessão lida em `GET /api/estado` ou, sem partida, chamar `iniciar`; na Fase 3 sem partida, mostra as abas de mapa sem mapa e chama `iniciar` com o cenário da aba escolhida (design §11.4; DEC-25; L5)
71. WHEN uma rota traz `cenario` ou `jogadas` THEN o sistema SHALL chamar `iniciar` e depois a API uma vez por ficha de `jogadas`, na ordem, seguindo depois de uma recusa, e mostrar a tela da última resposta (identidade §4; design §11.6; DEC-25; L6)
72. WHEN o jogador faz uma jogada THEN o endereço SHALL passar, por `history.replaceState`, a uma rota que reproduz a tela atual: depois de B e D em S1, `#/fase/3?cenario=s1&jogadas=B,D` (identidade §4; design §11.6; DEC-25; L6)
73. WHEN `#/jogar` abre THEN o sistema SHALL listar as fases 1 a 5 nessa ordem, a da narrativa, com os títulos "O Arquivo Embaralhado", "A Central de Triagem", "O Mapa das Seções", "O Cofre dos Estados" e "A Auditoria Final" e a situação de cada uma (concluída quando o selo dela está em `selos`; em andamento quando `fases[n]` não é nulo), e as teclas 1 a 5 SHALL abrir `#/fase/<n>` em qualquer ordem, sem impor a da lista: com `selos` [], a tecla 4 abre `#/fase/4` sem recusa, e a 5 abre a Fase 5 travada, com o motivo (critério 218) (RF01; SUG-01; DEC-15; AMB-15; design §11.1)
74. WHEN a Fase 3 abre num cenário THEN o sistema SHALL buscar `GET /api/cenario/<id>` e desenhar o mapa em SVG com os `x` e `y` dele, um `cadeado` em cada aresta de porta fechada, a ficha (`pessoa`), `casa` em A, `alvo` em F, a energia em segmentos, a trilha e a chave como o único texto em mono (identidade §3 e §9.4; DEC-26; L2; L3)
75. WHEN o jogador clica num vértice, aperta a letra dele ou escolhe uma saída com as setas e Enter THEN o sistema SHALL mandar `MOVER {destino}` e desenhar o `estado` da resposta (identidade §9.4 e §10; DEC-25; L24)
76. WHEN `saidas` chega THEN a coluna lateral SHALL listar cada saída com o destino e, se recusada, o motivo de `validar` sem mudança, como "F: porta AUT@BF fechada (requer AUT)" (design §11.2; identidade §9.4; AD-008; REQ-GER-04)
77. WHEN um `andar` é reproduzido THEN a ficha SHALL andar pela aresta de `de` até `para`, um segmento de energia esvazia e a trilha se desenha atrás por `stroke-dashoffset`, em 0,6 s (identidade §8 e §9.4; DEC-27)
78. WHEN `pista` e `porta` são reproduzidos THEN a pista SHALL aparecer na ficha com a marca da cor dela (`--dado-1` para AUT, `--dado-2` para SEQ) e o rótulo escrito, e o `cadeado` da aresta da porta se abre (identidade §6 e §9.4; DEC-27)
79. WHEN uma resposta com eventos chega THEN o sistema SHALL reproduzir os eventos e, no fim, redesenhar a tela a partir do `estado` da resposta: com um dublê da API que devolve `energia 9` depois de um `andar` com `energia 4`, o último quadro mostra 9 (identidade §8.3; DEC-25; T-WEB-12; Armadilha A1)
80. WHEN a rota leva `movimento=0`, ou o navegador pede `prefers-reduced-motion: reduce`, THEN o sistema SHALL trocar o estado sem deslocamento e mostrar as contagens prontas, e as capturas de `#/fase/3?cenario=s1&jogadas=B,D` com `movimento=0`, depois de End e no fim da animação completa são iguais pixel a pixel (identidade §8.3 e §8.5; design §11.6; T-WEB-12)
81. WHILE uma animação roda, o sistema SHALL animar só `transform`, `opacity` e `stroke-dashoffset`, sem duração abaixo de 0,3 s e com revelações de 0,6 a 1,4 s (identidade §8.1 e §8.6; DEC-27)
82. WHEN uma resposta de jogada chega THEN o sistema SHALL anunciar numa única região `aria-live="polite"` o texto "<resultado>: <motivo ou aviso>", ou só "<resultado>" quando os dois estão vazios, como "BLOQUEADO: porta AUT@BF fechada (requer AUT)" (identidade §10; T-WEB-12)
83. WHEN o jogador aperta U, R ou Esc numa tela de fase THEN o sistema SHALL, respectivamente, chamar `desfazer`, pedir confirmação e chamar `reiniciar` só com R de novo, e voltar para `#/`; num campo de texto, as teclas só escrevem (identidade §10; REQ-GER-06; L24)
84. WHEN o jogador escolhe S0 ou S1 nas abas de mapa durante uma partida THEN o sistema SHALL pedir a confirmação "Trocar de mapa reinicia a Fase 3." e, confirmada, chamar `iniciar` com o cenário novo (REQ-GER-05; L5; L20)
85. WHEN S1 chega a F THEN a manchete SHALL dizer "Rota concluída: A → B → D → F", montada da trilha de `estado` com `inicio` na frente, sem anúncio de selo (design §9; REQ-GER-09; L20)
86. WHEN alguém abre `#/fase/3?cenario=s1&movimento=0` num servidor novo THEN the system SHALL show a Fase 3 em S1 no início, com o sobretítulo "FASE 3 · O MAPA DAS SEÇÕES", o mapa de 6 vértices e 7 arestas, os cadeados em D–F e E–F, a ficha em A, a energia 6 de 6, a chave (0,0,0,0,6) e as saídas B e C livres, in `.specs/features/interface-web/captures/fase3-s1-inicial.png` (T-WEB-11; DEC-26)
87. WHEN alguém abre `#/fase/3?cenario=s1&jogadas=B,D&movimento=0` num servidor novo THEN the system SHALL show a ficha em D com a pista AUT, D–F e E–F abertas, a trilha A → B → D, a energia 4 de 6, a chave (3,1,3,0,4), ACEITO e as saídas B, C e F livres, in `.specs/features/interface-web/captures/fase3-s1-bd.png` (T-WEB-11; T-S1-02; DEC-26)
88. WHEN alguém abre `#/fase/3?cenario=s0&jogadas=B,F&movimento=0` num servidor novo THEN the system SHALL show a ficha em B, a energia 3 de 4, BLOQUEADO com "porta AUT@BF fechada (requer AUT)" e as saídas A e D livres e F com o motivo, in `.specs/features/interface-web/captures/fase3-s0-recusa.png` (T-WEB-11; T-S0-02; AD-008)

### W3: T15 e T17 - Resolver de S0 e S1 animado, fecha o Incremento 2 (P1)

O Resolver mostra a BFS de S1 em ondas, a árvore crescendo, a ordem de visita, o placar 17, 11 e 10 e
a DFS ao lado. Depende de T03 e da `VisitadosAVL` como padrão do solver (T-S1-13), porque a tela diz
"já estavam na AVL". Integra no `main` antes de S21 do plano `nucleo` (critério 120).

**Acceptance Criteria**

89. WHEN chega `POST /api/resolver` com `{"cenario":"s1","algoritmo":"bfs","politica":"exata","eventos":true}` THEN a API SHALL responder `sucesso: true`, `rota ["A","B","D","F"]`, que passa em `validar_rota`, `metricas` com `descobertos 17`, `visitados 11`, `expandidos 10`, `duplicados 7`, `max_fronteira 7`, `comprimento 3` e `energia_gasta 3`, e `eventos` com 17 `descobrir`, 11 `visitar`, 10 `expandir`, 7 `duplicado` e 1 `objetivo`, 46 no total (T-WEB-03; T-S1-09; T-S1-12)
90. WHEN a resposta de S1 com BFS exata chega THEN os `visitar` SHALL sair na ordem de `ordem_visita`, com os rótulos `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4) (B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)` (T-WEB-03; T-S1-09)
91. WHEN o Resolver roda S0 com BFS exata THEN a API SHALL devolver a rota A-B-D-B-F, 10 `descobrir`, 10 `visitar`, 9 `expandir`, 1 `duplicado`, `max_fronteira 4` e os `visitar` na ordem `(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1) (A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)` (T-WEB-03; T-S0-03)
92. WHEN o Resolver roda S1 com DFS recursiva THEN a API SHALL devolver a rota A-B-A-B-D-F, 16 `descobrir`, 16 `visitar`, `prof_max 6` e `max_fronteira null`, com os `visitar` começando por `(A,∅,e6) (B,∅,e5) (A,∅,e4) (B,∅,e3) (A,∅,e2) (B,∅,e1) (A,∅,e0) (D,{AUT},e0)` (T-WEB-03; T-S1-10)
93. WHEN a árvore é refeita só pelos `descobrir` THEN `arvore[id].pai` SHALL ser o `pai` do `descobrir` de mesmo `no`, com a raiz de `pai null`; em S1 com BFS, o nó 4 é `{"id":4,"pai":1,"acao":{"tipo":"MOVER","destino":"D"},"chave":[3,1,3,0,4],"profundidade":2,"rotulo":"(D,{AUT},e4)","estado":{"pos":"D","pistas":["AUT"],"portas":["AUT@DF","AUT@EF"],"k":0,"energia":4}}` (T-WEB-03; design §7.7; REQ-F5-09)
94. WHEN a mesma requisição vem com `"eventos": false` THEN `eventos` SHALL ser `[]`, e `sucesso`, `rota`, `acoes`, `metricas` (menos `tempo_ms`), `ordem_visita` e `arvore` são idênticos aos da resposta com eventos (design §11.5; DEC-25)
95. WHEN chega `"eventos": true` THEN a API SHALL tirar `tempo_ms` de uma execução sem observador: com o `Coletor` trocado por um dublê que espera 1 ms por evento, o `tempo_ms` de S1 com BFS fica abaixo de 46 ms (REQ-MET-01; design §11.5; L11; Armadilha A21)
96. WHEN o Resolver responde S1 com BFS THEN `fronteira_final` SHALL trazer os 6 nós descobertos e não visitados, na ordem da fila: (C,{SEQ},e3), (A,∅,e2), (D,{AUT},e2), (E,{SEQ},e2), (A,{AUT},e2) e (E,{AUT,SEQ},e2) (T-S1-09; L14)
97. IF `POST /api/resolver` chega com `"algoritmo": "a*"` THEN a API SHALL responder 400 com "campo inválido: algoritmo" (design §11.4; T-WEB-09; L9)
98. WHEN `#/resolver` abre sem `cenario` THEN o sistema SHALL listar os cenários S0, S1, S2, S3 e custódia, com as teclas 1 a 5, e a opção "BFS e DFS lado a lado", com a tecla L, que liga e desliga; escolher um cenário leva a `#/resolver?cenario=<id>&algoritmo=bfs&politica=exata`, ou a `algoritmo=bfs,dfs` com a opção ligada (design §11.1; RF07; DEC-25)
99. WHEN a tela do Resolver abre com `cenario` THEN a faixa SHALL mostrar o sobretítulo "Resolver · Cenário S1" em versal, as abas BFS e DFS, o rótulo "visitados:" com as abas exata e dominância, os selos e os comandos "Esc menu", "? ajuda" e "P projetor", com as abas da rota sublinhadas (identidade §5; design §11.1; DEC-26)
100. WHEN a tela do Resolver abre com `cenario`, ou o jogador troca a aba de algoritmo ou de política, THEN o sistema SHALL mandar `POST /api/resolver` com `"eventos": true`, uma vez por algoritmo, gravar a rota nova com `history.replaceState` e reproduzir a resposta desde o passo 1, ou ir direto ao último quadro quando a rota leva `movimento=0` (design §11.1; RF07; DEC-25; L6)
101. WHEN a rota leva `algoritmo=dfs_iterativa` THEN o sistema SHALL mandar `"algoritmo": "dfs_iterativa"` e reproduzir a resposta como a da DFS (AD-007; design §11.4; REQ-F3-05; L6)
102. WHILE a reprodução do Resolver está na tela, o rodapé SHALL mostrar "passo N de M", a régua com uma marca por passo (maior a cada 5, cursor no atual), "Reproduzir" (Espaço) quando parada, "Pausar" (Espaço) enquanto reproduz, "Reproduzir do início" (Espaço) no último quadro, "Avançar" (→), "Pular para o fim" (End) e "Velocidade" com 0,5×, 1×, 2× e 4×, com 1× marcado ao abrir (identidade §8.4 e §10; DEC-27)
103. WHEN a BFS é reproduzida THEN a árvore SHALL crescer nó a nó em ondas por `profundidade`, ligando cada `descobrir` ao `pai`; cada `visitar` enche o nó em `--algoritmo-tinta` e escreve o estado na ordem de visita; o placar conta junto; e, no fim, a rota acende em azul de 6 px e a ficha a percorre (identidade §6 e §9.5; REQ-F3-06; REQ-F5-09; DEC-27)
104. WHEN um `duplicado` é reproduzido THEN o nó `de` SHALL piscar em cinza e a contagem de duplicados sobe um (identidade §6; DEC-27)
105. WHEN a DFS é reproduzida THEN o sistema SHALL mostrar o mergulho e a volta, com a pilha de chamadas ao lado igual ao caminho da raiz até o nó atual pelos `pai` (identidade §9.5; DEC-27)
106. WHILE a reprodução do Resolver mostra o evento k, o painel do passo SHALL mostrar "Passo k · <tipo do evento>"; o rótulo e a chave do nó do evento (no `duplicado`, o nó já registrado com a `chave` do evento), como "(D,{AUT},e4) · chave (3,1,3,0,4)"; a chave lida parte por parte a partir de `arvore[no].estado`, como "posição D · pistas {AUT} · portas AUT@DF e AUT@EF liberadas · cadeia 0 · energia 4", com "pistas ∅" e "nenhuma porta liberada" nos vazios; o pai e a aresta, como "filho de (B,∅,e5), por B → D", ou "raiz da busca"; e o evento seguinte, como "próximo passo: expandir (D,{AUT},e4)", ou, no `objetivo`, "objetivo: F é o destino, fim da busca" (identidade §9.5; REQ-F4-02; REQ-F3-06; DEC-27)
107. WHILE a reprodução do Resolver mostra um evento antes do último, a manchete e o lede SHALL narrar o evento: manchete "A fila não pula nível." na BFS e "A DFS mergulha e volta." na DFS; lede, num `visitar` da BFS, "Sai da frente da fila <rótulo>: o <n>º visitado", mais " e o primeiro com a pista <id>" quando nenhum visitado antes tinha a pista, e ponto final; num `visitar` da DFS, "Visita <rótulo>: o <n>º visitado, na profundidade <p>."; num `descobrir`, "<rótulo> entra no fim da fila, filho de <pai>." na BFS e "<rótulo> é descoberto, filho de <pai>." na DFS; num `expandir`, "Expande <rótulo>: os sucessores saem na ordem das ações."; num `duplicado`, "<rótulo> já estava na AVL e não entra." (identidade §9.5; DEC-27; L20)
108. WHILE a reprodução do Resolver mostra o evento k, cada vértice do mapa SHALL aparecer como atual (claro com contorno) se o nó do evento está nele, senão visitado (cheio) se algum nó visitado até k está nele, senão na fila (anel azul) se algum nó da fila está nele, senão não descoberto (anel cinza tracejado): no passo 19 de S1, A, B e C visitados, D atual, E na fila e F não descoberto (identidade §6 e §9.5; DEC-27)
109. WHILE a reprodução do Resolver mostra o evento k, o sistema SHALL listar os visitados até k, na ordem, sob "visitados, na ordem; embaixo, o passo em que cada um entrou na fila", cada um com o número do evento `descobrir` dele, e, na BFS, a fila entre "frente →" e "← fim", sob "fila: entra pelo fim, sai pela frente", com o mesmo número: no passo 19 de S1, (A,∅,e6) 1, (B,∅,e5) 4, (C,∅,e5) 5, (A,∅,e4) 8 e (D,{AUT},e4) 9, e a fila (E,{SEQ},e4) 14, (B,∅,e3) 17 e (C,∅,e3) 18 (identidade §9.3 e §9.5; REQ-F3-06; DEC-27)
110. WHILE a reprodução do Resolver mostra o evento k, a contagem de duplicados até k SHALL aparecer a 44 px com "duplicados" e, num passo antes do último com 1 ou 2 duplicados, os rótulos deles, como "(A,∅,e4) e (D,{AUT},e4) já estavam na AVL"; nos outros casos, "já estavam na AVL e não entraram na fila"; com 1, no singular ("duplicado", "já estava", "entrou") (AD-012; identidade §9.5; DEC-27)
111. WHEN o Resolver chega ao último quadro THEN a manchete SHALL ser "A <BFS ou DFS> achou <rota> visitando <n> estados", montada de `rota` e `metricas.visitados`, como "A BFS achou A-B-D-F visitando 11 estados", ou "A <BFS ou DFS> não achou rota visitando <n> estados" sem solução, sem lede; e, em todo quadro, a grade tem um ponto por estado descoberto até ali, até 10 por linha, cheio para visitado e vazado para o que está na fila, com a frase "<v> de <d> estados descobertos foram visitados", como "11 de 17 estados descobertos foram visitados" (identidade §5 e §9.5; AD-017; DEC-26)
112. WHILE a reprodução do Resolver mostra o evento k, cada porta do mapa SHALL aparecer com `cadeado-aberto` quando está em `estado.portas` do nó do evento e com `cadeado` quando não está: no passo 19 e no último quadro de S1, D–F e E–F abertas (AD-011; DEC-25)
113. WHEN a rota leva `passo=<k>` THEN o sistema SHALL parar a reprodução depois de k eventos, ou de k passos agrupados, e mostrar "passo k de M", "Reproduzir" e "eventos da API · pausado" (DEC-27; L6)
114. WHEN "lado a lado" está ligado THEN as duas colunas SHALL mostrar o mesmo cenário, cada uma com a rota e os números da sua resposta a 44 px: S1 BFS 17/11/10/7 e DFS 16/16/15/5 (identidade §9.5; T-S1-10; AD-012)
115. WHILE o Resolver reproduz, o selo de execução SHALL ficar cheio e pulsando, com "eventos da API · reproduzindo"; parado antes do fim, cheio e parado, com "eventos da API · pausado"; e, no último quadro, vazado, com "eventos da API · resultado final" (identidade §5; DEC-27)
116. WHEN a reprodução do Resolver para num passo ou chega ao último quadro THEN a região `aria-live` SHALL anunciar o passo e o placar, como, na BFS de S1, "Passo 19 de 46: visitar (D,{AUT},e4). 8 descobertos, 5 visitados, 4 expandidos, 2 duplicados." e "Fim da BFS em 46 passos: rota A-B-D-F; 17 descobertos, 11 visitados, 10 expandidos, 7 duplicados." (identidade §10; T-WEB-12)
117. WHEN alguém abre `#/resolver?cenario=s1&algoritmo=bfs&politica=exata&movimento=0` num servidor novo THEN the system SHALL show a BFS de S1 no último quadro: a manchete "A BFS achou A-B-D-F visitando 11 estados", o placar 17, 11 e 10 a 128 px, "7 duplicados" a 44 px com "já estavam na AVL e não entraram na fila", a grade "11 de 17 estados descobertos foram visitados", a rota A-B-D-F em azul de 6 px com a ficha em F e os cadeados de D–F e E–F abertos, o painel "Passo 46 · objetivo" com "(F,{AUT},e3) · chave (5,1,3,0,3)", a árvore de 17 nós em 5 profundidades, os 11 visitados com os passos 1, 4, 5, 8, 9, 14, 17, 18, 21, 22 e 23, a fila final de 6 estados, "passo 46 de 46", "Reproduzir do início" e "eventos da API · resultado final" vazado, in `.specs/features/interface-web/captures/resolver-s1-bfs.png` (T-WEB-11; T-S1-09; AD-012; AD-017)
118. WHEN alguém abre `#/resolver?cenario=s1&algoritmo=bfs&politica=exata&passo=19&movimento=0` num servidor novo THEN the system SHALL show o quadro depois dos 19 primeiros eventos: a manchete "A fila não pula nível." com o lede "Sai da frente da fila (D,{AUT},e4): o 5º visitado e o primeiro com a pista AUT.", o placar 8, 5 e 4, "2 duplicados" com "(A,∅,e4) e (D,{AUT},e4) já estavam na AVL", a grade "5 de 8 estados descobertos foram visitados", o painel "Passo 19 · visitar" com "(D,{AUT},e4) · chave (3,1,3,0,4)", "filho de (B,∅,e5), por B → D" e "próximo passo: expandir (D,{AUT},e4)", F não descoberto, "passo 19 de 46", "Reproduzir" e "eventos da API · pausado" cheio, in `.specs/features/interface-web/captures/resolver-s1-bfs-passo19.png` (T-WEB-11; DEC-27)
119. WHEN alguém abre `#/resolver?cenario=s1&algoritmo=bfs,dfs&politica=exata&movimento=0` num servidor novo THEN the system SHALL show as duas colunas no mesmo cenário, a BFS A-B-D-F com 17/11/10/7 e a DFS A-B-A-B-D-F com 16/16/15/5 e profundidade máxima 6, com os números a 44 px, in `.specs/features/interface-web/captures/resolver-s1-lado-a-lado.png` (T-WEB-11; T-S1-10; AD-012)
120. WHEN W3 integra no `main` THEN, em `git log --reverse`, o commit dela SHALL vir depois dos commits de S6, S7, S8 e S20 do plano `nucleo` e antes do primeiro commit de S21 (T08, onda C), e nele `python3 -m unittest` SHALL sair com 0, com os critérios de T-WEB-01, T-WEB-03, T-WEB-05, T-WEB-09 e T-WEB-10 de W1 a W3 passando e as capturas das telas de S1 (critérios 86, 87, 117, 118 e 119) aprovadas: o Incremento 2 fecha antes do resto da interface (tasks §1, Incremento 2; tasks §2; AD-004)

### W4: T15 e T17 - Fase 1 com cartões que se reordenam e Comparar algoritmos (P1)

Cartões que deslizam com FLIP, placar C e M, controles de passo no rodapé, Validar com o par em carmim
e as três raias de Comparar. Depende de T06.

**Acceptance Criteria**

121. WHEN chega `POST /api/ordenar` com `{"algoritmo":"bubble","criterio":["zona","secao","timestamp"],"seed":2026,"eventos":true}` THEN `contadores` SHALL ter `comparacoes 63` e `movimentacoes 99`, e `eventos`, 63 `comparar` e 99 `mover`; com `merge`, 27 e 88; com `quick`, 54 e 95 (T-WEB-02; T-ORD-09)
122. WHEN os `mover` de cada resposta do critério 121 são refeitos sobre `vetor_inicial`, com as posições `v[i]`, `aux[i]`, `tmp` e `pivo`, THEN o resultado SHALL ser `vetor`: VR-0072, VR-0052, VR-0090, VR-0007, VR-0033, VR-0026, VR-0038, VR-0061, VR-0014, VR-0019, VR-0045, VR-0081 (T-WEB-02; T-ORD-03)
123. WHEN chega `seed 2026` sem `n` THEN `vetor_inicial` SHALL ser VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007 (T-REGV-05; design §11.4; L10)
124. WHEN a requisição do critério 121 vem com `"eventos": false` THEN `contadores` (menos `tempo_ms`) e `vetor` SHALL ser idênticos e `eventos` é `[]` (T-WEB-02; DEC-25)
125. IF chegam `"eventos": true` e `n` 17 THEN a API SHALL responder 400 com `{"ok": false, "motivo": "animação limitada a 16 registros"}`; com `n` 16, responde 200 com eventos (T-WEB-02; design §11.4; L10)
126. WHEN chega `{"algoritmo":"merge","criterio":["zona"],"seed":2026}` THEN `primeiro_erro` SHALL ser `{"posicao":5,"antes":"VR-0061","depois":"VR-0033","campo":"secao","mensagem":"VR-0061 (02/014) antes de VR-0033 (02/009): seção"}` e `conservado` é verdadeiro (T-ORD-04; REQ-F1-09; L10)
127. WHEN chega `{"n":5000,"seed":3,"criterio":["zona"],"algoritmo":"quick","eventos":false}` THEN a API SHALL ordenar `embaralhar(gerar_registros(5000, 3), 3)` e devolver `"comparacoes": 10057` e `"movimentacoes": 15171`; com `merge`, 48469 e 123616 (T-ORD-10; REQ-MET-01; L10)
128. IF `n` fica fora de 0 a 5000, `seed` não é inteiro maior ou igual a 0, `algoritmo` não é `bubble`, `merge` nem `quick`, ou `criterio` não tem de 1 a 4 campos distintos e conhecidos THEN a API SHALL responder 400 com "campo inválido: <campo>": `"n": 5001` → "campo inválido: n" (design §11.4; RNF-03; L10)
129. WHEN chega `POST /api/fase/1/iniciar` THEN `estado` SHALL ter `seed 2026`, os 12 registros na ordem de T-REGV-05, `criterio null`, `algoritmo null`, `ultima_ordenacao null`, `ultima_comparacao null` e `historico []`, e `saidas` são `ORDENAR`, `VALIDAR` e `COMPARAR_ALGORITMOS`, cada uma com o `ok` e o `motivo` de `validar` (design §5.7; T-REGV-05; L26)
130. WHILE a Fase 1 está na tela, as abas de critério SHALL oferecer como prontas só "zona" e "zona, seção", mais "montar…", que liga a escolha de 1 a 4 campos distintos, clicados nos rótulos do cabeçalho na ordem de prioridade, e manda `ESCOLHER_CRITERIO {campos}` com "Confirmar"; uma aba pronta também manda `ESCOLHER_CRITERIO {campos}`, e a tela sublinha a aba de `estado.criterio`, nenhuma com `estado.criterio` nulo. "zona, seção, horário" SHALL NOT ser aba pronta: com um `estado.criterio` que não é aba pronta, como `["zona","secao","timestamp"]`, a aba sublinhada SHALL ser "montar…", com os campos escritos nela, aqui "zona, seção, horário" (REQ-F1-05; REQ-F1-08; SUG-02; design §5.7; AD-019)
131. WHEN o jogador escolhe Bubble, Merge ou Quick nas abas THEN o sistema SHALL mandar `ESCOLHER_ALGORITMO {algoritmo}` e sublinhar a aba de `estado.algoritmo` (design §5.7; identidade §5; REQ-F1-05)
132. WHEN o jogador aperta "Ordenar" (O) THEN o sistema SHALL mandar `ORDENAR` e reproduzir os eventos: a cada `comparar`, os dois cartões ganham contorno azul; a cada `mover`, o cartão desliza com FLIP; o placar C e M conta junto; e o último quadro vem de `estado.vetor` e de `estado.ultima_ordenacao` (identidade §9.2; DEC-25; DEC-27)
133. WHEN o jogador aperta "Validar" (V) e a resposta traz `fora_de_ordem {a, b, campo}` THEN o sistema SHALL contornar com `--recusa` os cartões das posições `a` e `b` e mostrar o callout "POR QUE FOI RECUSADO" com o `motivo` (identidade §9.2; T-ORD-04; REQ-F1-09; L12)
134. WHEN o jogador aperta "Validar" (V) com o vetor na ordem de auditoria e conservado THEN a resposta SHALL ser `OBJETIVO` com o evento `{"t":"selo","i":1}` e o 1 em `selos`, e `ORDENAR` não concede o selo 1 em caso nenhum (design §9; REQ-GER-12; REQ-F1-08)
135. WHEN o jogador aperta "Comparar algoritmos" (C) com o critério de auditoria THEN o sistema SHALL mandar `COMPARAR_ALGORITMOS`, reproduzir ao mesmo tempo três raias, uma por valor de `raia`, e terminar no placar de `estado.ultima_comparacao`: comparações 63, 27 e 54 e movimentações 99, 88 e 95, a 44 px (identidade §9.2; REQ-F1-07; AD-012; L17)
136. WHEN o jogador aperta "Reembaralhar" e digita uma semente THEN o sistema SHALL mandar `REEMBARALHAR {seed}` e desenhar os cartões de `estado.vetor`; com "abc", a recusa "semente deve ser um número inteiro" vem do domínio (design §5.7; REQ-F1-04; RNF-03)
137. IF `POST /api/fase/1/desfazer` chega com a Fase 1 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03)
138. IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 1 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 1 não iniciada" (DEC-25; L9)
139. WHEN alguém abre `#/fase/1?movimento=0` num servidor novo THEN the system SHALL show o sobretítulo "FASE 1 · O ARQUIVO EMBARALHADO", a semente 2026 e os doze cartões na ordem de T-REGV-05, cada um com a faixa da zona, com critério e algoritmo sem escolha, in `.specs/features/interface-web/captures/fase1-inicial.png` (T-WEB-11; REQ-F1-09)
140. WHEN alguém abre `#/fase/1?jogadas=criterio:zona,algoritmo:merge,ordenar,validar&movimento=0` num servidor novo THEN the system SHALL show o vetor VR-0072, VR-0052, VR-0090, VR-0007, VR-0026, VR-0061, VR-0033, VR-0038, VR-0014, VR-0019, VR-0081, VR-0045, o par das posições 5 e 6 (VR-0061, VR-0033) com contorno `--recusa`, o callout "POR QUE FOI RECUSADO" com "VR-0061 (02/014) antes de VR-0033 (02/009): seção", BLOQUEADO e o placar C 29 e M 88, in `.specs/features/interface-web/captures/fase1-erro-zona.png` (T-WEB-11; T-ORD-04; REQ-F1-09)
141. WHEN alguém abre `#/fase/1?jogadas=criterio:zona.secao.timestamp,comparar&movimento=0` num servidor novo THEN the system SHALL show as três raias Bubble, Merge e Quick no último quadro, com comparações 63, 27 e 54 e movimentações 99, 88 e 95 a 44 px, in `.specs/features/interface-web/captures/fase1-comparar.png` (T-WEB-11; T-ORD-09; AD-012)
142. WHEN alguém abre `#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,ordenar,validar&movimento=0` num servidor novo THEN the system SHALL show o vetor na ordem de T-ORD-03, o placar C 27 e M 88, OBJETIVO e o ponto 1 cheio, in `.specs/features/interface-web/captures/fase1-sucesso.png` (T-WEB-11; T-ORD-03; REQ-GER-12)
143. WHILE a resposta de `ORDENAR` ou de `COMPARAR_ALGORITMOS` é reproduzida na Fase 1, o rodapé SHALL mostrar os controles de passo do Resolver (critério 102): "passo N de M", "Pausar" ou "Reproduzir" (Espaço), "Avançar" (→), "Pular para o fim" (End) e "Velocidade" com 0,5×, 1×, 2× e 4×; e o selo de execução SHALL ficar cheio e pulsando, com "eventos da API · reproduzindo" (critério 115). Com Merge, a regra de auditoria e a semente 2026, a resposta de `ORDENAR` tem 115 eventos (27 `comparar` e 88 `mover`), e a rota `#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,ordenar&passo=40` SHALL parar a reprodução da última ficha em "passo 40 de 115", com "Reproduzir" e "eventos da API · pausado". No último quadro, o selo SHALL ficar vazado, com "eventos da API · resultado final", e o rodapé SHALL voltar às ações da fase, como na captura `fase1-comparar`; a resposta de outra ação, como `VALIDAR`, SHALL tirar o selo da tela, como nas capturas `fase1-erro-zona` e `fase1-sucesso` (identidade §4, §5 e §8.4; DEC-27; T-WEB-02)

### W5: T15 e T17 - Fase 2 com fila, pilha, lista e arquivo animados (P1)

Fila, pilha, lista e arquivo lado a lado; cartões em arco; balanço na recusa; desfazer com as
extremidades escritas; "Há saída?". Depende de T07 (com a dica e o solver da custódia).

**Acceptance Criteria**

144. WHEN chega `POST /api/fase/2/iniciar` THEN `estado` SHALL ter `fila ["E1","E2","E3","E4","E5","E6"]`, `pilha []`, `capacidade 3`, `lista []`, `arquivo []`, `alvo ["E2","E4","E1","E6"]`, `esperada "E2"` e `historico []`, e `saidas` vêm na ordem `ACEITAR`, `GUARDAR`, `ARQUIVAR`, `RETIRAR`, cada uma com o `ok` e o `motivo` de `validar` (design §6.1; REQ-F2-08; D22)
145. WHEN a Fase 2 recebe `GUARDAR`, `ACEITAR`, `GUARDAR` e `RETIRAR` pela API THEN o `RETIRAR` SHALL voltar 200 com `ok: false`, `BLOQUEADO` e "topo E3 não é a esperada (E4)", com estado e histórico iguais aos de antes (T-WEB-05; T-F2-04)
146. WHEN a solução de T-F2-02 (`GUARDAR`, `ACEITAR`, `ARQUIVAR`, `ACEITAR`, `ARQUIVAR`, `RETIRAR`, `ACEITAR`) é jogada pela API THEN cada uma das 7 respostas SHALL trazer um único `transferir` com `frente: false`, nesta ordem: E1 fila→pilha, E2 fila→lista, E3 fila→arquivo, E4 fila→lista, E5 fila→arquivo, E1 pilha→lista e E6 fila→lista; e a sétima tem `OBJETIVO`, o evento `{"t":"selo","i":2}` depois do `transferir` e o 2 em `selos` (T-WEB-06; T-F2-02; REQ-GER-12)
147. WHEN `GUARDAR`, `ACEITAR` e `ARQUIVAR` são seguidos de três `desfazer` THEN as respostas SHALL trazer, nesta ordem, `transferir` E3 arquivo→fila, E2 lista→fila e E1 pilha→fila, os três com `frente: true`, e o último estado é o inicial, com a fila E1…E6 e pilha, lista, arquivo e histórico vazios (T-WEB-06; T-F2-06; REQ-GER-06)
148. WHEN um `transferir` é emitido THEN ele SHALL trazer `sai` e `entra` com a extremidade usada em cada estrutura: `GUARDAR` → `"sai":"frente","entra":"topo"`; `RETIRAR` → `"sai":"topo","entra":"fim"`; o desfazer de `ACEITAR` → `"sai":"fim","entra":"frente"`; o desfazer de `GUARDAR` → `"sai":"topo","entra":"frente"` (T-WEB-06; AD-005; DEC-25)
149. WHEN os `transferir` de uma partida são refeitos sobre o estado inicial, tirando o item de `de` pela extremidade `sai` e pondo em `para` pela extremidade `entra`, THEN cada resultado SHALL ser o `estado` da resposta (T-WEB-06; AD-005; DEC-25)
150. WHEN chega `GUARDAR` e depois `desfazer` THEN a fila SHALL ser exatamente E1, E2, E3, E4, E5, E6 (T-F2-10; REQ-GER-06)
151. WHEN, depois de `GUARDAR`, `ACEITAR` e `GUARDAR`, chega `POST /api/fase/2/dica` com `{}` THEN a API SHALL responder `ok: true`, `resultado null` e `aviso "sem saída"`, com estado e histórico intactos, e depois de um `desfazer` a mesma rota responde `aviso "há solução"` (T-F2-04; design §6.1; D12; L18)
152. WHEN `GUARDAR` é aceito três vezes seguidas THEN a terceira resposta SHALL ter `ACEITO` e `aviso "sem jogadas: desfaça ou reinicie"` (design §6.1; REQ-GER-04; D12)
153. WHEN 8 pedidos `POST /api/fase/2/acao` com `{"acao": {"tipo": "GUARDAR"}}` chegam juntos numa Fase 2 recém-iniciada THEN a API SHALL atendê-los um de cada vez: exatamente 3 voltam `ACEITO`, 5 voltam `BLOQUEADO` com "pilha temporária cheia (capacidade 3)", e a pilha final é E1, E2, E3 (design §11.4; T-F2-05; Armadilha A18)
154. WHEN chega `{"cenario": "custodia", "algoritmo": "bfs"}` em `POST /api/resolver` THEN a API SHALL devolver `sucesso: true` e 7 ações que, jogadas pela sessão da Fase 2, vencem, sem mudar `selos` (T-F2-08; REQ-GER-12; D22)
155. WHEN chega `POST /api/fase/2/reiniciar` depois de `GUARDAR` e `ACEITAR` THEN a fila SHALL voltar a E1…E6, com pilha, lista, arquivo e histórico vazios, e `selos` fica igual (RF02; REQ-GER-05; T-F2-07; T-SES-04)
156. IF `POST /api/fase/2/desfazer` chega com a Fase 2 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03)
157. IF `acao`, `desfazer`, `reiniciar` ou `dica` chega para a Fase 2 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 2 não iniciada" (DEC-25; L9)
158. WHEN uma resposta da Fase 2 chega THEN o sistema SHALL desenhar fila, pilha, lista e arquivo lado a lado a partir de `estado`: a fila na horizontal com "frente →" e "← fim", a pilha na vertical com três vagas e o topo marcado, a lista com setas ⇄ e início e fim marcados, e o arquivo com o ícone `banco` (identidade §9.3; REQ-F2-08; DEC-26)
159. WHEN um `transferir` é reproduzido THEN o cartão do `item` SHALL viajar em arco da estrutura `de` para a estrutura `para`, saindo pela extremidade `sai` e entrando pela `entra`, em 0,6 s, e o último quadro vem de `estado` (identidade §9.3; DEC-27; AD-005)
160. WHEN a resposta é `BLOQUEADO` THEN o cartão em jogo SHALL balançar por 0,3 s e o callout mostra o `motivo` (identidade §9.3; REQ-GER-04)
161. WHEN o jogador aperta U na Fase 2 THEN o arco SHALL ir ao contrário e a tela escreve a transferência desfeita com as extremidades, como "E2: lista (fim) → fila (frente)", montada de `item`, `de`, `sai`, `para` e `entra` (identidade §9.3; REQ-GER-06; AD-005)
162. WHEN o jogador aperta "Há saída?" (H) THEN o sistema SHALL chamar `POST /api/fase/2/dica` e mostrar o `aviso` ("sem saída" ou "há solução") na manchete (identidade §9.3; REQ-GER-04; D12)
163. WHEN o jogador aperta A, G, Q ou T na Fase 2 THEN o sistema SHALL mandar `ACEITAR`, `GUARDAR`, `ARQUIVAR` ou `RETIRAR`, respectivamente, e desenhar a resposta (identidade §10; REQ-F2-08; L24)
164. WHEN o jogador escolhe "custódia" na escolha do cenário do Resolver THEN o sistema SHALL mandar `POST /api/resolver` com `"cenario": "custodia"` e mostrar, sob o sobretítulo "Resolver · Custódia", sem mapa e sem as abas de política, as 7 ações da solução, o placar e a árvore da resposta, sem mudar a faixa de selos (design §11.1; REQ-GER-12; T-F2-08)
165. WHEN alguém abre `#/fase/2?movimento=0` num servidor novo THEN the system SHALL show a fila E1, E2, E3, E4, E5, E6 com "frente →" e "← fim", a pilha com 3 vagas vazias e o topo marcado, a lista dupla vazia com início e fim, o arquivo vazio com o `banco`, o alvo E2, E4, E1, E6 e a esperada E2, in `.specs/features/interface-web/captures/fase2-inicial.png` (T-WEB-11; REQ-F2-08)
166. WHEN alguém abre `#/fase/2?jogadas=guardar,aceitar,guardar,retirar&movimento=0` num servidor novo THEN the system SHALL show a fila E4, E5, E6, a pilha com E1 na base e E3 no topo, a lista E2, a esperada E4, o callout com "topo E3 não é a esperada (E4)" e BLOQUEADO, in `.specs/features/interface-web/captures/fase2-armadilha.png` (T-WEB-11; T-F2-04)
167. WHEN alguém abre `#/fase/2?jogadas=guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar&movimento=0` num servidor novo THEN the system SHALL show a lista E2 ⇄ E4 ⇄ E1 ⇄ E6, o arquivo E3 e E5, fila e pilha vazias, OBJETIVO e o ponto 2 cheio, in `.specs/features/interface-web/captures/fase2-vitoria.png` (T-WEB-11; T-F2-02)

### W6: T15 e T17 - S2 jogável, dominância no Resolver e selo 3 (P1)

S2 jogável com "JÁ EXPLORADO" e o selo 3 aceso na faixa; o Resolver ganha S2 e a dominância. Depende de
T08.

**Acceptance Criteria**

168. WHEN S2 recebe `MOVER(B)` e depois `MOVER(A)` THEN a segunda resposta SHALL ter `resultado "ACEITO"`, `aviso "JÁ EXPLORADO"` e `estado.energia` 6 (T-F4-05; DEC-04; design §11.4)
169. WHEN S2 recebe `MOVER(H)` no início THEN `eventos` SHALL ser `[{"t":"andar","de":"A","para":"H","energia":7}, {"t":"mecanismo","id":"PAINEL"}, {"t":"porta","id":"PAINEL@BD"}]` e o estado `(H, ∅, {PAINEL@BD}, 0, 7)` (design §7.2 e §11.5; DEC-25)
170. WHEN S2 é jogada pela API com C, E, G, D e F THEN a última resposta SHALL ter `OBJETIVO`, o evento `{"t":"selo","i":3}` e o 3 em `selos`, e resolver S2 por `POST /api/resolver` não muda `selos` (T-INT-02; T-S2-05; REQ-GER-12)
171. WHEN o selo 3 já foi ganho e chega `POST /api/fase/3/reiniciar` THEN `selos` SHALL continuar com o 3 (REQ-GER-05; T-SES-04)
172. WHEN cada estado não objetivo alcançável de S2 é reproduzido pela API e cada ação candidata é tentada e desfeita THEN as ações aceitas SHALL ser as de `sucessores`, e `saidas` traz o mesmo conjunto com os motivos de `validar` (T-WEB-01; T-INT-01)
173. WHEN chega `"politica": "dominancia"` THEN o Resolver SHALL devolver os números da dominância: S1 BFS com 11/8/7/6 e `max_fronteira 4`, e S2 BFS com A-C-E-G-D-F, 23/17/16/11 e `max_fronteira 8` (T-S1-14; T-S2-07)
174. WHEN o jogador escolhe S2 na escolha do cenário do Resolver, ou a aba "dominância", THEN o sistema SHALL mandar `POST /api/resolver` com `"cenario": "s2"` ou `"politica": "dominancia"` e reproduzir a resposta como a de S1; com a dominância, os duplicados dizem "dominados por um estado da AVL" no lugar de "já estavam na AVL" (design §11.1; identidade §5; REQ-F3-06; DEC-04)
175. WHEN o jogador escolhe a aba S2 nas abas de mapa da Fase 3 THEN o sistema SHALL pedir "Trocar de mapa reinicia a Fase 3." quando há partida e chamar `iniciar` com `"cenario": "s2"` (REQ-GER-05; L5)
176. WHEN `mecanismo` e `porta` são reproduzidos em S2 THEN a `engrenagem` de H SHALL ganhar a marca `--dado-3` com o rótulo PAINEL e o `cadeado` de B–D se abre (identidade §6, §7 e §9.4; DEC-27)
177. WHEN S2 chega a F THEN a manchete SHALL dizer "Rota concluída: A → C → E → G → D → F", montada da trilha de `estado`, e o selo 3 é anunciado com "Selo 3 recuperado: Rota" (design §9; REQ-GER-12; L20)
178. WHEN alguém abre `#/fase/3?cenario=s2&movimento=0` num servidor novo THEN the system SHALL show S2 com 8 vértices e 10 arestas, seis cadeados (B–D por PAINEL; C–G, D–G e E–G por SEQ; D–F e F–H por AUT), a ficha em A, a energia 8 de 8 e as saídas B, C e H, in `.specs/features/interface-web/captures/fase3-s2-inicial.png` (T-WEB-11; REQ-F3-03)
179. WHEN alguém abre `#/fase/3?cenario=s2&jogadas=B,A&movimento=0` num servidor novo THEN the system SHALL show a ficha em A, a trilha A → B → A, a energia 6 de 8 e ACEITO com o aviso "JÁ EXPLORADO", in `.specs/features/interface-web/captures/fase3-s2-ja-explorado.png` (T-WEB-11; T-F4-05)
180. WHEN alguém abre `#/fase/3?cenario=s2&jogadas=C,E,G,D,F&movimento=0` num servidor novo THEN the system SHALL show a ficha em F, as pistas SEQ e AUT, a trilha A → C → E → G → D → F, a energia 3 de 8, OBJETIVO e o ponto 3 cheio, in `.specs/features/interface-web/captures/fase3-s2-objetivo.png` (T-WEB-11; T-S2-05)

### W7: T15 e T17 - Fase 4 com o estado que parece igual e a AVL animada (P1)

Parte A com o par que parece igual e as chaves acesas; Parte B com a AVL animada, os controles de
passo e a escolha LL, RR, LR ou RL. Depende de T05 e T09.

**Acceptance Criteria**

181. WHEN `AVL(ao_evento=Coletor())` recebe as chaves da BFS exata de S0 na ordem de descoberta `(0,0,0,0,4) (1,0,0,0,3) (0,0,0,0,2) (2,1,1,0,2) (1,0,0,0,1) (1,1,1,0,1) (0,0,0,0,0) (2,1,1,0,0) (0,1,1,0,0) (3,1,1,0,0)` THEN o JSON de `para_json` SHALL ter `rotacao` RR com `no [0,0,0,0,4]` e LR com `no [2,1,1,0,2]`, nessa ordem, e 3 primitivas (T-WEB-04; T-S0-07)
182. WHEN a AVL recebe as 17 chaves da BFS exata de S1 na ordem de descoberta THEN os `rotacao` SHALL somar LL 1, RR 4, LR 1 e RL 0, com 7 primitivas (T-WEB-04; T-S1-13)
183. WHEN a AVL recebe 10, 20, 30, 40, 50 e 25 THEN os `rotacao` SHALL ser `{"caso":"RR","no":10}`, `{"caso":"RR","no":30}` e `{"caso":"RL","no":20}`, cada um logo depois de um `desbalanceado` com `fb` −2 no mesmo nó, e o `inserir` de 25 tem `caminho [20, 40, 30]` (T-WEB-04; T-AVL-05)
184. WHEN um `arvore {nos}` é refeito como árvore THEN ele SHALL passar em `verificar_invariantes`, e o retrato de antes da rotação vai só em `desbalanceado.nos` (T-WEB-04; AD-005)
185. WHERE a busca usa `VisitadosAVL`, WHEN o Resolver roda S1 com BFS exata THEN `metricas` SHALL trazer `altura_avl 5`, `rotacoes {"LL":1,"RR":4,"LR":1,"RL":0}` e `rotacoes_primitivas 7`, e `eventos` não traz eventos da AVL (T-S1-13; REQ-MET-01; L12)
186. WHEN chega `POST /api/fase/4/iniciar` THEN `estado.parte` SHALL ser "A", com o par 1 de 6 de S1 (`(E,{SEQ},e2)` pela rota A-B-A-C-E e `(E,{AUT,SEQ},e2)` pela rota A-B-D-C-E) e as chaves ocultas, e `saidas` são as respostas possíveis da pergunta atual (design §8.3 e §8.4; T-F4-01; D19; SUG-04)
187. WHEN a Parte B chega à sequência `[10,30,20]` e insere as três chaves pela API THEN a terceira resposta SHALL trazer `inserir` e `desbalanceado {"no":10,"fb":-2,"nos":[…]}` e esperar a identificação; `IDENTIFICAR_ROTACAO` com `LL` volta `BLOQUEADO` com "fb(10) = −2 e fb(30) = +1 → caso RL", e com `RL`, `ACEITO` com `rotacao {"caso":"RL","no":10}` e `arvore` (T-F4-09; T-WEB-04; D19)
188. WHEN a Parte B chega às chaves da BFS de S0 THEN a API SHALL pedir duas identificações, RR e depois LR, e a tentativa repetida de `(2,1,1,0,0)` volta com "estado já registrado — não será expandido" e o evento `repetida {chave}` (T-F4-12; design §8.4)
189. WHEN a Parte A fica toda certa e a Parte B tem um acerto de cada caso LL, RR, LR e RL, em qualquer ordem das partes, THEN a resposta que completa SHALL ter o evento `{"t":"selo","i":4}` e o 4 em `selos` (design §8.4; REQ-GER-12; AD-015)
190. IF `POST /api/fase/4/desfazer` chega com a Fase 4 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03)
191. IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 4 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 4 não iniciada" (DEC-25; L9)
192. WHEN o jogador troca entre as abas "Parte A" e "Parte B" THEN o sistema SHALL mandar `ESCOLHER_PARTE {parte}` e mostrar a parte com o progresso que ela guardava (identidade §5; DEC-12; AD-015; D19)
193. WHEN a Parte A mostra um par THEN o sistema SHALL desenhar dois cartões de estado com posição, pistas e energia, sem a chave, e os botões "Mesma chave" (S) e "Chaves diferentes" (N); nos pares do enunciado, depois "Estado 1" (1) e "Estado 2" (2) para "qual permite entrar em F?" (identidade §9.6; T-F4-08; L24)
194. WHEN a resposta da Parte A chega THEN as chaves SHALL aparecer com os componentes de `difere` acesos e os movimentos válidos de cada estado desenhados num mapa pequeno (identidade §9.6; T-F4-01; DEC-27)
195. IF a resposta da Parte A está errada THEN o sistema SHALL mostrar o `motivo` com as duas chaves e os movimentos, como "diferentes: (4,2,0,0,2) × (4,3,3,0,2); saídas [C] × [C, F]", e deixar o jogador tentar de novo (T-F4-08; REQ-GER-04)
196. WHEN a Parte B insere uma chave THEN a chave SHALL descer pelo `caminho`, com contorno azul em cada nó comparado; h e fb mudam pelo `arvore`; e o nó de `desbalanceado` pulsa com contorno `--recusa` e o fb escrito, à espera de LL, RR, LR ou RL (identidade §6 e §9.6; T-F4-09; DEC-27)
197. WHEN o jogador escolhe o caso certo (teclas 1 a 4 para LL, RR, LR e RL) THEN a rotação SHALL acontecer com FLIP dos nós em azul e as arestas se redesenham por `stroke-dashoffset`, terminando no `arvore` da resposta (identidade §6 e §9.6; DEC-27; L24)
198. WHEN alguém abre `#/fase/4?movimento=0` num servidor novo THEN the system SHALL show a aba "Parte A" ativa, o par 1 de 6 com `(E,{SEQ},e2)` pela rota A-B-A-C-E e `(E,{AUT,SEQ},e2)` pela rota A-B-D-C-E, a pergunta "mesma chave?" e as chaves ocultas, in `.specs/features/interface-web/captures/fase4-a-inicial.png` (T-WEB-11; T-F4-01)
199. WHEN alguém abre `#/fase/4?jogadas=diferente,qual:2&movimento=0` num servidor novo THEN the system SHALL show as chaves (4,2,0,0,2) e (4,3,3,0,2) com os componentes P e L acesos, os mapas pequenos com os movimentos [C] e [C, F] e ACEITO, in `.specs/features/interface-web/captures/fase4-a-resposta.png` (T-WEB-11; T-F4-01)
200. WHEN alguém abre `#/fase/4?jogadas=parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,rr,inserir,inserir,inserir,lr,inserir,inserir,inserir,ll&movimento=0` num servidor novo THEN the system SHALL show a sequência 4, [10,30,20], antes da rotação, com o nó 10 em contorno `--recusa` e "fb −2", o nó 30 com "fb +1", h e fb em todos os nós, o callout com "fb(10) = −2 e fb(30) = +1 → caso RL" e BLOQUEADO, in `.specs/features/interface-web/captures/fase4-b-rl.png` (T-WEB-11; T-F4-09)
201. WHILE uma resposta da Parte B com eventos da AVL é reproduzida, o rodapé SHALL mostrar os controles de passo e o selo de execução do critério 143: a rota `#/fase/4?jogadas=parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,rr,inserir,inserir,inserir,lr,inserir,inserir,inserir&passo=1` SHALL parar a reprodução da última ficha em "passo 1 de 2", depois do `inserir` da chave 20 pelo `caminho` [10, 30] e antes do `desbalanceado` do nó 10 (critério 187), com "Reproduzir" e "eventos da API · pausado". No último quadro, o rodapé SHALL voltar às ações da fase, e uma resposta sem eventos, como a recusa de LL, SHALL tirar o selo da tela, como na captura `fase4-b-rl` (identidade §4, §5 e §8.4; DEC-27; T-F4-09)

### W8: T15 e T17 - progresso, Fase 5 e Cofre (P1)

Salvar e carregar; Fase 5 travada e aberta; o pipeline completo; o Cofre fechado e aberto; o Resolver
ganha S3. Depende de T10 e T11.

**Acceptance Criteria**

202. WHEN `selos` é [1, 2, 3], carregado de um progresso feito jogando, e chega `POST /api/fase/5/iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO`, "falta: selo 4", `estado null` e `saidas []` (T-WEB-07; T-F5-14; DEC-15)
203. WHEN `selos` é [1, 2, 3, 4] e chega `POST /api/fase/5/iniciar` THEN a API SHALL responder `ok: true`, com `aviso` começando por "Os quatro selos das fases anteriores foram recuperados." e `estado.etapa "LOTE"` com os lotes "Verídia-Centro" e "Verídia-Norte", nessa ordem (T-WEB-07; T-F5-14; L8)
204. WHEN `selos` é [1, 2, 3, 4] e chega `POST /api/progresso/salvar` com `{"nome":"demo"}` THEN a API SHALL gravar `progresso/demo.json` na pasta de trabalho e responder `{"ok":true,"motivo":"","aviso":"progresso salvo em progresso/demo.json","selos":[1,2,3,4]}` (T-WEB-07; T-MEN-02; L8)
205. WHEN um servidor novo recebe `POST /api/progresso/carregar` com `{"nome":"demo"}` THEN `selos` SHALL ser [1, 2, 3, 4] e `GET /api/estado` dá `fase5_liberada true` (T-WEB-07; T-MEN-02)
206. IF `progresso/demo.json` está corrompido (JSON inválido, `selos` fora de 1 a 5 ou com repetição) THEN `carregar` SHALL responder 200 com `ok: false` e "progresso não carregado: progresso/demo.json está corrompido (<motivo>)", e `selos` continua o de antes (T-WEB-07; T-MEN-02; RNF-03)
207. IF `progresso/demo.json` não existe THEN `carregar` SHALL responder 200 com `ok: false` e "progresso não carregado: progresso/demo.json não existe" (T-MEN-02; RNF-03)
208. IF o nome não casa com `^[a-z0-9-]{1,32}$` THEN `salvar` e `carregar` SHALL responder 200 com `ok: false` e "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen", sem criar arquivo; aceitos: `demo`, `partida-1`, `a` e um nome de 32 caracteres; recusados: `Demo`, `a/b`, `..`, `../x`, nome vazio, 33 caracteres, `ação` e `demo.json` (T-WEB-07; design §11.4)
209. WHEN o servidor sobe sem selos THEN `GET /api/estado` SHALL trazer também `fase5_liberada false`, `fase5_motivo "faltam: selos 1, 2, 3, 4"`, `cofre_aberto false` e `cofre_motivo "faltam: selos 1, 2, 3, 4, 5"` (design §9 e §11.4; REQ-GER-11; L8)
210. WHEN `selos` é [1, 2, 3, 4] THEN `GET /api/estado` SHALL dar `cofre_aberto false` e `cofre_motivo "falta: selo 5"` (T-WEB-08; T-F5-09)
211. WHEN a Fase 5 é jogada inteira pela API com o roteiro de T-INT-03 (lote "Verídia-Centro"; `ORDENAR` merge com a regra de auditoria; `GUARDAR`, `ACEITAR`, `ARQUIVAR`, `ACEITAR`, `ARQUIVAR`, `RETIRAR`, `ACEITAR`; `MOVER` C, E, C, J, I, J, K, L, G, D, F) THEN a última resposta SHALL ter `OBJETIVO`, `estado.relatorio.consistente true` com os 7 itens ✓, os eventos `{"t":"selo","i":5}` e `{"t":"cofre","aberto":true}` e `selos [1,2,3,4,5]`, e `GET /api/estado` dá `cofre_aberto true` (T-WEB-08; T-INT-03; T-F5-08)
212. WHEN a etapa de rota da Fase 5 recebe A-C-J-I-A-H-A-B-D-F THEN a resposta que chega a F SHALL ter `ACEITO`, `aviso "cadeia incompleta: faltam E1, E6"` e `concluida` falso (T-F5-07; design §10.4)
213. WHERE o cenário tem cadeia (S3 na etapa de rota da Fase 5), WHEN a ficha chega ao local da próxima evidência THEN a API SHALL mandar `{"t":"cadeia","evidencia":"E2","k":1}` depois do `andar`: na rota C, E, C, J, o quarto movimento traz esse evento (design §10.3; T-F5-03; L12)
214. WHEN o Resolver roda S3 com BFS exata e nenhum selo ganho THEN a API SHALL responder `ok: true`, a rota A-C-E-C-J-I-J-K-L-G-D-F, `descobertos 1444`, `visitados 1146`, `expandidos 1145`, `duplicados 2020` e `max_fronteira 320`, e, com `"eventos": true`, 5756 eventos (T-WEB-07; T-F5-14; T-F5-04)
215. WHEN uma resposta tem mais de 120 eventos THEN o reprodutor SHALL agrupar ⌈eventos ÷ 120⌉ eventos seguidos por passo: S3 com BFS (5756 eventos) mostra "passo 1 de 120", e End leva ao último quadro em menos de 1 s (identidade §8.7; design §11.5; DEC-27; L14)
216. WHILE a árvore de busca tem mais de 40 nós, o Resolver SHALL desenhá-la como pontos por profundidade, com rótulo só nos nós da rota e a contagem por nível (identidade §8.7; REQ-F5-09; L14)
217. WHEN o jogador escolhe a aba S3 no Resolver e aperta "Resolver" THEN o sistema SHALL mandar `POST /api/resolver` com `"cenario": "s3"`, sem exigir selo (T-F5-14; design §11.1)
218. WHEN `#/fase/5` abre com selos faltando THEN o sistema SHALL mostrar só a faixa, o `cadeado` e o `motivo`, como "falta: selo 4" (identidade §5; T-F5-14; DEC-15)
219. WHEN a Fase 5 abre THEN o sistema SHALL mostrar o pipeline lote, ordenação, custódia, rota e relatório em linha, com a etapa de `estado.etapa` em destaque e a peça da fase dela em tamanho compacto (identidade §9.7; DEC-27)
220. WHEN o jogador age na etapa ativa da Fase 5 THEN cada controle SHALL mandar a ação dela (`SELECIONAR {lote}`, `ORDENAR {algoritmo, criterio}`, as quatro da Fase 2 ou `MOVER {destino}`), e a tela passa à etapa de `estado.etapa` da resposta (identidade §9.7; REQ-TST-10)
221. WHEN o relatório de encerramento chega THEN os itens SHALL aparecer um a um, com `check` (✓) ou ✗ e o motivo, e "consistente" enche o quinto ponto (identidade §9.7; T-F5-08; DEC-27)
222. WHEN `#/cofre` abre com os cinco selos THEN os pontos SHALL viajar até o cadeado, a alça sobe e a manchete final aparece, nessa ordem (identidade §9.8; REQ-GER-11; DEC-27)
223. WHEN `#/cofre` abre sem os cinco selos THEN a tela SHALL mostrar o cadeado fechado e o `cofre_motivo`, como "falta: selo 5" (identidade §9.8; T-F5-09)
224. WHEN `#/jogar` abre THEN a Fase 5 SHALL mostrar `fase5_motivo` enquanto travada, e a lista traz também "Cofre de Verificação", "Salvar progresso" e "Carregar progresso" (RF01; design §14 item 6; D20)
225. WHEN o jogador digita um nome em "Salvar progresso" e confirma THEN o sistema SHALL chamar `POST /api/progresso/salvar` e mostrar o `aviso`, como "progresso salvo em progresso/demo.json", ou o `motivo` da recusa (RF01; T-MEN-02; D20)
226. WHEN o jogador digita um nome em "Carregar progresso" e confirma THEN o sistema SHALL chamar `POST /api/progresso/carregar` e encher na faixa os pontos de `selos`, ou mostrar o `motivo` da recusa (RF01; T-MEN-02; D20)
227. WHEN a abertura abre com progresso carregado THEN os pontos ganhos SHALL encher um a um, em 0,6 s cada, e com `movimento=0` aparecem já cheios (identidade §5 e §9.1; DEC-27)
228. WHEN uma rota leva `progresso=<nome>` THEN o sistema SHALL chamar `POST /api/progresso/carregar` com esse nome antes de qualquer outra chamada (identidade §4; T-WEB-11; L6; L7)
229. WHEN `python3 tests/web/preparar_capturas.py <pasta>` roda THEN ele SHALL jogar as fases pela API e gravar na pasta `progresso/selos-123.json`, `progresso/selos-1234.json` e `progresso/cinco-selos.json`, com os selos [1, 2, 3], [1, 2, 3, 4] e [1, 2, 3, 4, 5] (T-WEB-11; design §14 item 6; L7)
230. IF `POST /api/fase/5/desfazer` chega com a Fase 5 iniciada e sem histórico THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "nada a desfazer" (T-WEB-05; T-SES-03)
231. IF `acao`, `desfazer` ou `reiniciar` chega para a Fase 5 antes de `iniciar` THEN a API SHALL responder 200 com `ok: false`, `BLOQUEADO` e "fase 5 não iniciada" (DEC-25; L9)
232. WHEN alguém abre `#/fase/5?progresso=selos-123&movimento=0` num servidor novo THEN the system SHALL show os pontos 1, 2 e 3 cheios, o `cadeado` e "falta: selo 4", sem pipeline, in `.specs/features/interface-web/captures/fase5-travada.png` (T-WEB-11; T-F5-14)
233. WHEN alguém abre `#/fase/5?progresso=selos-1234&movimento=0` num servidor novo THEN the system SHALL show a manchete com "Os quatro selos das fases anteriores foram recuperados." e a segunda frase da abertura do §9 do EP, o pipeline lote → ordenação → custódia → rota → relatório com "lote" ativo e os lotes "Verídia-Centro" e "Verídia-Norte", in `.specs/features/interface-web/captures/fase5-inicial.png` (T-WEB-11; T-F5-14)
234. WHEN alguém abre `#/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Norte&movimento=0` num servidor novo THEN the system SHALL show a etapa "lote" ainda ativa e BLOQUEADO com "id VR-0107 repetido", in `.specs/features/interface-web/captures/fase5-lote-recusado.png` (T-WEB-11; T-F5-01)
235. WHEN alguém abre `#/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Centro,ordenar:merge:zona.secao.timestamp,guardar,aceitar,arquivar,aceitar,arquivar,retirar,aceitar,C,E,C,J,I,J,K,L,G,D,F&movimento=0` num servidor novo THEN the system SHALL show as evidências E1…E6 = VR-0107, VR-0112, VR-0103, VR-0110, VR-0101, VR-0105, a cadeia E2, E4, E1, E6 nos locais J, I, K, L, a rota A-C-E-C-J-I-J-K-L-G-D-F com 11 movimentos, o relatório com os 7 itens ✓ e "consistente" e o ponto 5 cheio, in `.specs/features/interface-web/captures/fase5-consistente.png` (T-WEB-11; T-INT-03)
236. WHEN alguém abre `#/cofre?progresso=selos-1234&movimento=0` num servidor novo THEN the system SHALL show o cadeado fechado, os pontos 1 a 4 cheios e "falta: selo 5", in `.specs/features/interface-web/captures/cofre-fechado.png` (T-WEB-11; T-F5-09)
237. WHEN alguém abre `#/cofre?progresso=cinco-selos&movimento=0` num servidor novo THEN the system SHALL show o último quadro com os cinco pontos cheios junto do cadeado aberto, a manchete de até 2 linhas a 68 px e o lede com "os cinco selos estão reunidos e a trilha é consistente", no texto das telas de referência, in `.specs/features/interface-web/captures/cofre-aberto.png` (T-WEB-11; REQ-GER-11)

### W9: T15 e T17 - Instruções, Resultados e Sair (P1)

Instruções por fase com o exemplo animado; Resultados com as barras na ordem do Merge Sort e o
registro de IA; Sair encerra o servidor. Depende de T11 e T13.

**Acceptance Criteria**

238. WHEN chega `GET /api/instrucoes/3` no meio de uma partida de S1 THEN `titulo`, `objetivo`, `comandos`, `selo` e `regras` SHALL ser iguais aos de `instrucoes(3)` do domínio, inclusive os textos de recusa, e `GET /api/estado` fica igual antes e depois (design §11.1; REQ-GER-04; D18; Armadilha A20)
239. WHEN chega `GET /api/instrucoes/3` THEN `exemplo` SHALL trazer `cenario "s0"`, as ações B, F, D, B e F e as 5 respostas de uma `SessaoManual` temporária, a segunda com `BLOQUEADO` e "porta AUT@BF fechada (requer AUT)" e a última com `OBJETIVO` (identidade §9.10; REQ-GER-09; L23)
240. IF chega `GET /api/instrucoes/6` THEN a API SHALL responder 404 com "não encontrado" (design §11.1; T-WEB-09; L9)
241. WHEN chega `GET /api/resultados` THEN a API SHALL responder com `execucoes`, `benchmarks`, `bfs_dfs`, `relatorio_final` e `uso_iag`, e `bfs_dfs` vem na ordem do Merge Sort do domínio por `expandidos`: 16, 16, 35, 36, 241, 330, 984 e 1145 (S2 BFS dominância, S2 DFS dominância, S2 BFS exata, S2 DFS exata, S3 BFS dominância, S3 DFS dominância, S3 DFS exata, S3 BFS exata) (T-F5-10; RF12; design §11.3)
242. WHEN chega `GET /api/resultados` THEN `benchmarks` SHALL ser o conteúdo de `docs/relatorio/benchmark.json`, ou `null` com o aviso "benchmark ainda não rodado: use python3 -m urna_logica benchmark" quando o arquivo falta (REQ-MET-01; AD-016)
243. WHILE a Fase 5 não foi concluída, `relatorio_final` SHALL trazer o aviso "relatório de encerramento ainda não emitido: conclua a Fase 5" (RF12; design §10.5)
244. WHEN chega `GET /api/resultados` THEN `uso_iag.linhas` SHALL trazer as linhas de `docs/uso_iag.md`, cada uma com as 6 colunas do §14.4 do EP (RF12; design §11.3)
245. IF `docs/uso_iag.md` não existe THEN `uso_iag` SHALL trazer `linhas []` e `aviso "docs/uso_iag.md não encontrado"`, sem erro 500 (RF12; RNF-03)
246. WHEN chega `POST /api/sair` com `{}` THEN a API SHALL responder `{"ok": true, "motivo": ""}` e o processo termina com código 0 em até 2 s (design §11.4; RF01; Armadilha A14)
247. WHEN o jogador aperta 0 na abertura THEN o sistema SHALL pedir confirmação e, confirmada, chamar `POST /api/sair` e mostrar "Servidor encerrado. Pode fechar esta aba." (RF01; L20)
248. IF uma chamada à API falha por rede THEN o sistema SHALL mostrar "Sem resposta do servidor local. Rode python3 -m urna_logica." e manter a última tela (RNF-03; L20)
249. WHEN `#/resultados` abre THEN as barras SHALL seguir a ordem de `bfs_dfs`, crescendo com FLIP, com rótulo direto à esquerda e valor na ponta, e as contagens C e M por tamanho e a tabela de uso de IA vêm da resposta; com um dublê que devolve as linhas fora de ordem, a tela mantém a ordem recebida (identidade §5 e §9.9; RF12; Armadilha A22)
250. WHEN `#/instrucoes/<n>` abre THEN o sistema SHALL mostrar os textos de `GET /api/instrucoes/<n>` com abas de 1 a 5 e reproduzir o exemplo de `exemplo.respostas` (identidade §9.10; design §11.1; REQ-GER-09)
251. WHEN o jogador aperta ? THEN o endereço SHALL passar a `#/instrucoes/<n>` da fase aberta, a `#/instrucoes/3` no Resolver e a `#/instrucoes/1` nas outras telas (identidade §10; REQ-GER-09; L24)
252. WHEN a fatia W9 fecha THEN `docs/notas/T15.md` SHALL existir com a seção "Para explicar na apresentação" (a ideia, a complexidade e onde o código está) (tasks §0 regra 4; REQ-IAG-02; CLAUDE.md)
253. WHEN alguém abre `#/resultados?movimento=0` num servidor novo THEN the system SHALL show as barras de `expandidos` na ordem da API (S2 BFS dominância 16, S2 DFS dominância 16, S2 BFS exata 35, S2 DFS exata 36, S3 BFS dominância 241, S3 DFS dominância 330, S3 DFS exata 984, S3 BFS exata 1 145), as contagens C e M por tamanho e a tabela de `docs/uso_iag.md`, in `.specs/features/interface-web/captures/resultados.png` (T-WEB-11; T-F5-10; RF12)
254. WHEN alguém abre `#/instrucoes/3?movimento=0` num servidor novo THEN the system SHALL show a aba 3 ativa com título, objetivo, comandos e o selo 3 "Rota", as regras com os textos de recusa do domínio ("sem conexão", "porta AUT@BF fechada (requer AUT)", "energia insuficiente", "nada a desfazer", "fase concluída") e o aviso "JÁ EXPLORADO", e o exemplo de S0 no último quadro, in `.specs/features/interface-web/captures/instrucoes-3.png` (T-WEB-11; REQ-GER-04)

### W10: T17 e T18 - uso só com teclado, projetor e jogabilidade (P1)

O roteiro de teclado inteiro, o modo projetor nas duas resoluções, as 28 telas conferidas e o
relatório de T18. Depende de todas as fatias anteriores; T12 vem depois, fora deste plano.

**Acceptance Criteria**

255. WHEN a reprodução de cada estrutura do bônus é pausada no meio (fila, pilha e lista num `transferir` da Fase 2; AVL numa `rotacao` da Parte B; árvore de busca num `descobrir` do Resolver) THEN `document.getAnimations()` SHALL listar ao menos uma animação da peça daquela estrutura (DEC-27; SUG-08; REQ-GER-02)
256. WHEN `python3 tests/web/capturas.py` refaz as 28 rotas de captura como <nome>.running.png, cada uma num servidor novo e pela rota do critério da captura, THEN cada imagem SHALL ter exatamente 1920 × 1080 px, o tamanho das capturas aprovadas em `.specs/features/interface-web/captures/`, gerada pelo comando do Chrome da identidade §11 (`--headless=new --hide-scrollbars --window-size=1920,1080 --virtual-time-budget=8000`), e SHALL ser julgada igual à captura aprovada pelo sub-agente de telas, menos o que `## Differences from the source` lista, e passar nas 9 perguntas de conferência da identidade §11 (T-WEB-11; DEC-26; identidade §4 e §11)
257. WHEN as 28 rotas de captura abrem no Chrome sem janela THEN o registro de rede SHALL ter só pedidos a 127.0.0.1, e o console não tem erro nem violação de CSP (T-WEB-10; AD-013; DEC-24)
258. WHEN o roteiro de teclado roda (`#/` → 1 → 3 → aba S1 → B → A → U → D → F) THEN o sistema SHALL chegar ao OBJETIVO de S1 sem mouse, com o foco visível em todo controle tocado e cada resultado anunciado na região `aria-live` (T-WEB-12; L24)
259. WHILE o modo projetor está ligado, a 1920 × 1080 e a 1280 × 720, nenhuma tela das 28 rotas SHALL ter texto abaixo de 20 px, elemento fora da área segura de 96 px nas laterais e 72 px em cima e embaixo, ou barra de rolagem (T-WEB-12; identidade §4 e §10)
260. WHILE o tema escuro do sistema está emulado, as 28 rotas SHALL dar capturas iguais, pixel a pixel, às do tema claro (identidade §10 e §12; DEC-26)
261. WHEN cada tela animada (Fases 1 a 5, Resolver, Cofre, Resultados e Instruções) é capturada com `movimento=0`, depois de End e no fim da animação completa THEN as três capturas SHALL ser iguais pixel a pixel (T-WEB-12; identidade §8.3 e §8.5; design §11.6)
262. IF `python3 -m unittest` está vermelho THEN nenhuma captura SHALL ser aprovada e nenhuma tarefa de tela fecha (tasks §0 regra 8; identidade §11; DEC-27)
263. WHEN T18 roda THEN um agente que não leu o código SHALL jogar cada fase pela web só com a tela de Instruções e registrar em `docs/jogabilidade/T18.md`, numa tabela por fase, o tempo, onde travou e os textos ajustados, com os ajustes feitos no catálogo `MENSAGENS` do domínio ou em `static/js/textos.js` e T-WEB-11 refeito sem regressão (tasks §2 T18; REQ-GER-04; REQ-GER-09; L28)
264. WHEN a fatia W10 fecha THEN `docs/notas/T17.md` e `docs/notas/T18.md` SHALL existir com a seção "Para explicar na apresentação" (a ideia, a complexidade e onde o código está) (tasks §0 regra 4; REQ-IAG-02; CLAUDE.md)

## Out of scope

| Excluded | Why |
| --- | --- |
| T12, o teste com uma pessoa que não programou o jogo | depende de uma pessoa real; roteiro e ficha ficam prontos e o resultado não é inventado (AD-002; CLAUDE.md) |
| o domínio, a CLI `--texto` e os comandos `resolver` e `benchmark` | são do plano `nucleo`; este plano só os chama pela API e confere que `--texto` não abre socket |
| rodar o benchmark dentro de `GET /api/resultados` | o Bubble com 5 000 registros prenderia a trava da API e congelaria a tela (AD-016) |
| janelas menores que 1280 × 720 e celular | o palco escala para caber, mas só 1920 × 1080 e 1280 × 720 são conferidos (T-WEB-12) |
| tema escuro | a identidade fixa `color-scheme: light` (identidade §1, §10 e §12) |
| vários jogadores, login, HTTPS e acesso pela rede | um jogador por processo, só em 127.0.0.1 (DEC-24; design §11.4) |
| salvar a partida em andamento | o progresso guarda só selos e log; a sessão de cada fase fica na memória (leitor 5 P2) |
| partida ou estado no `localStorage` ou em cookie | a sessão mora no servidor (P4 e P5) |
| os outros bônus do §18 (editor de fases, geração procedural, níveis, heurísticas, modo cooperativo) | só a animação das estruturas foi adotada (DEC-27; tasks §7) |
| fonte embutida | a pilha do sistema basta e nada é baixado (identidade §13; L29) |
| o relatório técnico (T14) e o README com `py -m urna_logica` | entram nas tarefas de documentação, fora de T15 a T18 |

## Assumptions

| Assumption | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| L1: T-WEB-10 ao pé da letra é impossível | as duas exceções do AD-013 (namespace dentro dos `.svg` e `LICENSE-lucide.txt`) e o registro de rede; o JavaScript não escreve o literal do namespace e usa o `namespaceURI` de um `<svg>` da página | o AD-013 nomeia só os SVG e o arquivo de licença, e ler o namespace do DOM cumpre a regra sem abrir exceção nova; user delegated (AD-002) | y |
| L2: geometria do mapa | `x` e `y` por vértice nos JSON de cenário, na caixa 0 0 1200 800, com os valores das telas de referência | AD-010 | y |
| L3: como a tela recebe o cenário | `GET /api/cenario/<id>` com o cenário normalizado; `estado.cenario` traz o id | uma rota serve Fase 3, Fase 4, rota da Fase 5, Resolver e Instruções sem repetir o cenário em cada resposta (leitor 6 L3); user delegated (AD-002) | y |
| L4: ações da Fase 4 | `ESCOLHER_PARTE`, `RESPONDER_CHAVE`, `RESPONDER_F`, `PROXIMO_PAR`, `INSERIR_PROXIMA` e `IDENTIFICAR_ROTACAO`; sequências `[30,20,10]`, `[10,20,30]`, `[30,10,20]`, `[10,30,20]` e as chaves da BFS de S0, cada uma com a árvore vazia; durante um desbalanceamento só `IDENTIFICAR_ROTACAO` é aceita | D19 (leitor 6 L4; o leitor 4 deixava o fluxo aberto); user delegated (AD-002) | y |
| L4: ordem das partes da Fase 4 | A e B em qualquer ordem, por abas; cada parte guarda o próprio progresso | AD-015 (o leitor 4 punha A antes de B) | y |
| L5: retomada e forma de `fases` | `fases` com as chaves "1" a "5", cada uma `{estado, saidas}` ou `null`; rota sem `cenario` nem `jogadas` retoma; com um dos dois chama `iniciar`; trocar de mapa pede confirmação | a rota reproduzível não depende do que veio antes, e quem volta ao menu não perde a partida (leitor 6 L5); user delegated (AD-002) | y |
| Fase 3 aberta sem partida e sem `cenario` | mostra as abas de mapa sem mapa; a aba escolhida chama `iniciar`; as outras fases chamam `iniciar` direto | a Fase 3 precisa de um cenário, e o roteiro de T-WEB-12 escolhe a aba S1; user delegated (AD-002) | y |
| L6: gramática das rotas | a de Surface, com `passo=<k>`; o Resolver pede os eventos sempre, também com `movimento=0`, que só leva direto ao último quadro | capturas, demonstração, T-WEB-12 e T18 dependem dela, `passo` é o que prova a animação numa captura, e a captura resolver-s1-bfs, com `movimento=0`, mostra "passo 46 de 46" e o passo em que cada estado entrou na fila, que só os eventos dão (leitor 6 L6); user delegated (AD-002) | y |
| L7: isolamento das capturas | um servidor novo por captura numa pasta de trabalho temporária; `progresso=selos-123`, `selos-1234` e `cinco-selos` gravados por `tests/web/preparar_capturas.py` jogando pela API; tempos e instantes fora da comparação | sem isso a abertura dependeria da ordem das capturas, e fixtures seriam atalho (leitor 6 L7); user delegated (AD-002) | y |
| Onde a API lê `docs/` | `docs/uso_iag.md` e `docs/relatorio/benchmark.json` vêm da raiz do projeto (a pasta acima de `urna_logica/`); só `progresso/` usa a pasta de trabalho | as capturas rodam numa pasta temporária (L7) e Resultados ainda mostra a tabela de IA e o benchmark (identidade §9.9); user delegated (AD-002) | y |
| L8: selos, faltantes e mensagens que não são recusa | `selos` como lista crescente; "falta: selo 4" e "faltam: selos 3, 4"; `fase5_motivo` e `cofre_motivo` em `GET /api/estado`; a abertura da fase e "progresso salvo em …" no `aviso` | T-WEB-07 e T-WEB-08 comparam números, e `motivo` fica só para recusa (leitor 6 L8; leitor 5 P1 e P8); user delegated (AD-002) | y |
| L9: textos e códigos dos erros HTTP | os da lista de Surface; ação bem formada de tipo desconhecido volta 200 `BLOQUEADO` com o motivo do domínio; 500 "erro interno" sem traceback na resposta | os testes de T-WEB-09 precisam de literais, e a tela separa recusa de jogo de defeito (leitor 6 L9); user delegated (AD-002) | y |
| Ordem das conferências HTTP | Host 403, rota 404, método 405, `Content-Type` 415, JSON 400 e campo 400 | um pedido com dois defeitos recebe sempre o mesmo código, e o Host vem antes de tudo (DEC-24); user delegated (AD-002) | y |
| L10: `/api/ordenar` | `vetor_inicial`, `conservado` e `primeiro_erro {posicao, antes, depois, campo, mensagem}`; com `n`, `embaralhar(gerar_registros(n, seed), seed)`; `n` de 0 a 5000; eventos só até 16 registros | T-WEB-02 refaz os `mover` sobre o vetor inicial, e T-ORD-10 só sai com essa entrada (leitor 6 L10); user delegated (AD-002) | y |
| L11: `tempo_ms` com o observador | com `"eventos": true`, a API roda duas vezes; a primeira, sem observador, dá métricas e tempo | REQ-MET-01 manda medir fora da interface (leitor 6 L11); user delegated (AD-002) | y |
| L12: eventos que o design não detalha | a ordem da lista de Surface; ids da busca na ordem de descoberta; `cadeia {evidencia, k}`; desfazer no mapa = um `andar` inverso; `fora_de_ordem {a, b, campo}`; `rotulo(estado)` no domínio; o Resolver não liga o observador da `VisitadosAVL` | sem ordem fixa T-WEB-01 e a reprodução divergem, e S3 mandaria 1 444 retratos da AVL (leitor 6 L12; AD-005); user delegated (AD-002) | y |
| L13: operação usada no `transferir` | `sai` e `entra` com a extremidade (`frente`, `fim`, `topo`), mais o `frente` do design §11.5; a tela escreve "E2: lista (fim) → fila (frente)" | D3 e AD-005 (o leitor 6 propunha nomes de operação, como `remover_fim`) | y |
| L14: execuções grandes | até 120 passos de ⌈eventos ÷ 120⌉ eventos; acima de 40 nós a árvore vira pontos por profundidade com rótulo só na rota; `fronteira_final` na resposta do Resolver | "passo 37 de 120" é o exemplo da identidade §8.4, e a página não pode travar (leitor 6 L14); user delegated (AD-002) | y |
| L15: até 3 números grandes | 128 px só para descobertos, visitados e expandidos; o resto a 44 px; raias e lado a lado a 44 px | AD-012 | y |
| L16: texto da saída bloqueada | "F: porta AUT@BF fechada (requer AUT)": o destino e o motivo de `validar` sem mudança | AD-008 | y |
| L17: Comparar algoritmos na Fase 1 | a ação `COMPARAR_ALGORITMOS`, os eventos com `raia` e `estado.ultima_comparacao` | a tela não conta eventos para achar o placar (leitor 6 L17; leitor 2 C45); user delegated (AD-002) | y |
| L18: rota e canal da dica | `POST /api/fase/2/dica` com o texto em `aviso`; "sem jogadas: desfaça ou reinicie" no `aviso` da ação | D12 (o leitor 3 punha o texto em `motivo`, que é o canal de recusa) | y |
| L19: nome do lote na rota | o id (`Verídia-Centro`) com %-codificação (`Ver%C3%ADdia-Centro`) | o nome é o literal de T-F5-01 (leitor 6 L19); user delegated (AD-002) | y |
| L20: textos da casca | catálogo `static/js/textos.js` só com textos de casca; sobretítulos oficiais de "FASE 1 · O ARQUIVO EMBARALHADO" a "FASE 5 · A AUDITORIA FINAL" | um texto escrito duas vezes diverge, e T18 revisa o catálogo (leitor 6 L20; títulos do EP); user delegated (AD-002) | y |
| L21: benchmark em Resultados | a tela lê `docs/relatorio/benchmark.json`; sem ele, `benchmarks null` e o comando a rodar | AD-016 (o leitor 5 media na hora) | y |
| L22: mensagens e códigos de saída do servidor | os textos dos critérios 1, 3, 5 e 8; código 0 ao sair, 1 sem porta | o design só diz "Ctrl+C para sair" (leitor 6 L22); user delegated (AD-002) | y |
| L23: exemplo das Instruções | `instrucoes(n)` traz `exemplo {cenario, acoes}`; a API o roda numa `SessaoManual` temporária; na Fase 3, S0 com B, F, D, B e F | mostra a regra com o texto do domínio sem tocar na partida (leitor 6 L23); user delegated (AD-002) | y |
| L24: teclas | Fase 1: O, V e C; Fase 2: A, G, T, Q e H; mapa: letra do vértice ou setas e Enter; Fase 4: S, N, 1 e 2 na Parte A, I e 1 a 4 na Parte B; sempre U, R (R de novo confirma), P, ? (abre `#/instrucoes/<n>`), Esc (volta a `#/`), End, → e Espaço (fora de botão); num campo de texto as teclas só escrevem | U, R e P já são globais, e as letras de A a L só são vértices nas telas de mapa (leitor 6 L24); user delegated (AD-002) | y |
| L25: desfazer depois do OBJETIVO | recusado com "fase concluída"; `reiniciar` e `estado` valem; o selo fica | AD-014 | y |
| L26: histórico visível | todo `estado` traz `historico` do topo para a base; a coluna lateral mostra as cinco últimas | a pilha de desfazer (REQ-GER-06) aparece sem a tela guardar nada (leitor 6 L26); user delegated (AD-002) | y |
| L27: salvar, carregar e Cofre | dentro de `#/jogar`; o menu inicial fica só com os 5 itens do RF01 | D20 | y |
| L28: relatório de T18 | `docs/jogabilidade/T18.md`, com uma tabela por fase | T12 usa o mesmo formato (leitor 6 L28); user delegated (AD-002) | y |
| L29: fonte | só a pilha do sistema, sem fonte embutida | a identidade §13 deixa a escolha ao plano e o limite de 1,5 MB fica folgado (leitor 6 L29); user delegated (AD-002) | y |
| L30: `--mut` em texto de 20 px | texto abaixo de 26 px usa `--ink-2`, por regra de `casca.css`; `tokens.css` fica igual | AD-012 | y |
| L31: dados de exemplo de T16 | `tests/web/fixtures/*.json`, servidos por um dublê da `Api`, nunca em `static/`; viram teste de contrato quando a rota existe | `static/` não guarda dado de jogo (Armadilha A1; leitor 6 L31); user delegated (AD-002) | y |
| Ordem das saídas da Fase 2 | `ACEITAR`, `GUARDAR`, `ARQUIVAR`, `RETIRAR` | D22 (o leitor 6 listava `RETIRAR` antes de `ARQUIVAR`) | y |
| Forma do `estado` de cada fase | a da lista de Surface: Fase 1 do leitor 2, Fase 2 do leitor 3, Fase 4 de D19 e Fase 5 do leitor 5 | os testes e as telas leem os mesmos campos (leitor 6, contrato da API); user delegated (AD-002) | y |
| Cenários e abas do Resolver por fatia | a escolha do cenário lista S0, S1, S2, S3 e custódia, e a faixa mostra BFS, DFS, exata e dominância desde W3; o que a API ainda não serve volta 400 "campo inválido: cenario" ou "campo inválido: politica", e a tela mostra o motivo; a API serve S0, S1, BFS, DFS e exata em W3, custódia em W5, S2 e dominância em W6 e S3 em W8; `dfs_iterativa` só pela rota | a captura resolver-s1-bfs, de W3, já mostra a aba dominância, que depende de T08 (tasks §2), e a tela fica igual às capturas desde a primeira fatia; user delegated (AD-002) | y |
| Escolha do cenário no Resolver | `#/resolver` sem `cenario` lista S0, S1, S2, S3 e custódia (teclas 1 a 5) e a opção "BFS e DFS lado a lado" (tecla L); a tela de um cenário roda a busca ao abrir e a cada troca de aba, sem botão "Resolver" | a faixa das capturas do Resolver só tem BFS, DFS, exata e dominância, e o design §11.1 pede a escolha entre S0, S1, S2, S3 e custódia; user delegated (AD-002) | y |
| Estado decodificado nos nós do Resolver | cada nó de `arvore` traz `rotulo` e `estado` (`pos`, `pistas`, `portas`, `k`, `energia`) vindos do domínio | o painel do passo e os cadeados (D21) leem o estado sem a tela conhecer a ordem dos bits da chave (D15); user delegated (AD-002) | y |
| Textos do Resolver fora das capturas | manchete por algoritmo, lede por tipo de evento, painel do passo, duplicados e anúncio `aria-live` nos moldes dos critérios de W3, no catálogo `static/js/textos.js`; "reproduzindo", "Pausar", "raiz da busca", "nenhuma porta liberada" e o singular de "duplicado" completam os textos das capturas | as duas capturas do Resolver fixam um exemplo de cada texto (`referencia/textos/g0-sistema.md`), e o resto segue o mesmo molde para nenhum texto ficar para a construção; user delegated (AD-002) | y |
| Ajuda fora das fases | ? abre `#/instrucoes/3` no Resolver e `#/instrucoes/1` na abertura, em `#/jogar`, em Resultados e no Cofre | as capturas mostram "? ajuda" também na abertura e no Resolver, e a busca no mapa é a da Fase 3; user delegated (AD-002) | y |
| Velocidade no modo projetor | 0,75× ao ligar P, sem nenhum dos botões 0,5×, 1×, 2× e 4× marcado até o jogador escolher um | a identidade §10 manda 0,75× no projetor e a §8.4 lista só os quatro botões; user delegated (AD-002) | y |
| Nomes dos selos | `NOMES_SELOS` em `dominio/progresso.py`: "Arquivo", "Custódia", "Rota", "Estados" e "Auditoria" | os nomes são do design §9 e são dado do domínio, não da tela; user delegated (AD-002) | y |
| Cadeados no mapa do Resolver | o cadeado de uma porta em `estado.portas` do nó do evento mostrado aparece aberto | D21 e AD-011 | y |
| Grade de pontos do Resolver | um ponto por estado descoberto, até 10 por linha | AD-017 | y |
| Selo 1 | só `VALIDAR` na ordem de auditoria concede; `ORDENAR` nunca | D13 (leitor 2 L1); user delegated (AD-002) | y |
| Texto final do Cofre aberto | o das telas de referência, que o domínio de T10 e T11 usa igual; manchete de até 2 linhas | ajuste do orquestrador na tabela de capturas, e um texto só tem uma fonte; user delegated (AD-002) | y |
| Dependências das fatias | W1 depende de T00 e do `Progresso` mínimo de T04 (AD-006); W3 depende também da `VisitadosAVL` como padrão do solver; cada tela de fase só começa depois da tarefa de domínio dela; o Incremento 2 vem primeiro: W1 a W3 são construídas em paralelo com S9 a S19 do plano `nucleo` e integram no `main` logo depois de S6, S7, S8 e S20, antes da onda C (S21; critério 120) | `GET /api/estado` lê os selos do domínio, e a interface não compensa algoritmo errado (tasks §2; ep §17); o tasks §1 põe o Incremento 2 logo depois do Incremento 1, e W3 precisa da `VisitadosAVL` de S20 (T-S1-13); crítico de completude da Etapa 1; user delegated (AD-002) | y |

**Open questions:** none - as lacunas L1 a L31 do leitor 6 e os conflitos com os leitores 3, 4 e 5
estão resolvidos acima pelas decisões D3, D9, D10, D11, D12, D19, D20, D21 e D22 e pelos AD-005 a
AD-017 e pelo AD-019, que resolve o conflito das abas de critério com o plano `nucleo`.

## Differences from the source

| Source shows | Product shows | Confirmed |
| --- | --- | --- |
| identidade §4 e comentário de `tokens.css`: 12 colunas de 120 px com calha de 24 px, somando 1 728 px | grade de 1 704 px centrada, com margem de 108 px, dentro da área segura de 96 px | y - AD-012 |
| identidade §3 e §5: nota, eixo, sobretítulo e selo de execução em 20 a 22 px com `--mut` | texto abaixo de 26 px em `--ink-2`, por regra de `casca.css`; `tokens.css` igual ao original | y - AD-012 |
| identidade §5 e §9.5: placar do Resolver com descobertos, visitados, expandidos e duplicados | descobertos, visitados e expandidos a 128 px; "7 duplicados" a 44 px como texto rotulado | y - AD-012 |
| identidade §5 e §9.2: placar de 128 px também em Comparar algoritmos (6 números) e no lado a lado (8 números) | todos a 44 px, sem número grande | y - AD-012 |
| identidade §5: grade de pontos 10 × 10 proporcional | um ponto por estado descoberto, até 10 por linha, cheio para visitado e vazado para o que ficou na fila; a frase "11 de 17 estados descobertos foram visitados" fica | y - AD-017 |
| tasks §4.12 T-WEB-10: nenhum arquivo de `static/` cita `http://` ou `https://` | duas exceções nomeadas (o namespace SVG dentro dos `.svg` e `LICENSE-lucide.txt`) e a conferência do registro de rede, com toda requisição a 127.0.0.1 | y - AD-013 |
| design §11.2 e identidade §9.4: saída "D (porta PAINEL fechada)"; design §7.3: "porta X fechada: requer Y" | "D: porta PAINEL@BD fechada (requer PAINEL)", com o motivo canônico sem mudança | y - AD-008 |
| identidade §9.3: o desfazer mostra a operação usada (`remover_fim`, `devolver_frente`) | o desfazer mostra as extremidades do `transferir`, como "E2: lista (fim) → fila (frente)" | y - AD-005 |
| direção A e identidade §9.4: o cadeado só se abre quando o jogador coleta a pista; no mapa do Resolver, os cadeados ficavam fechados | no Resolver, o cadeado de uma porta liberada na chave do nó atual (bits de L) aparece aberto | y - AD-011 |
| capturas `fase1-inicial` e `fase1-erro-zona`: abas de critério "zona", "zona, seção", "zona, seção, horário" e "montar…" | só "zona", "zona, seção" e "montar…"; "zona, seção, horário" não é aba pronta (critério 130) | y - AD-019 |
| capturas `fase1-comparar` e `fase1-sucesso`: a aba pronta "zona, seção, horário" sublinhada, antes de "montar…" | a aba "montar…" sublinhada, com "zona, seção, horário" escrito nela | y - AD-019 |
| capturas `fase4-a-inicial`, `fase4-a-resposta` e `fase4-b-rl`: abas das partes sem tecla | teclas A e B nas abas e botão para a Parte B | y - AD-037 |
| captura `fase5-consistente`: sem botão para o Cofre | botão "Abrir o Cofre", com a tecla C | y - AD-037 |
| captura `resultados`: sem "E execuções" nem páginas no registro de IA | seção "E execuções" e paginação | y - AD-036 |
| captura `instrucoes-3`: 6 regras | as 8 regras do domínio, em linhas menores | y - AD-036 |

## Sources

- `outputs/oraculo/ep.txt` (texto de `EP/EP Urna Lógica.pdf`), §1.1, §3, §13, §16, §17 e §18 -
  binding - o que o jogo mostra, a clareza obrigatória, a avaliação da jogabilidade e o bônus da
  animação
- `outputs/contexto-final/requirements.md` (REQ-GER-09, REQ-GER-10, RNF-06, DEC-24 a DEC-27, SUG-08)
  - binding - web local, eventos do domínio, identidade e animação
- `outputs/contexto-final/design.md` §2, §6.1, §7.2, §8.3, §8.4, §9, §10 e §11.1 a §11.6 - binding -
  API, eventos, execução, selos e cenários
- `outputs/contexto-final/tasks.md` §0, §1, §2 (T15 a T18), §3, §4.12 (T-WEB-01 a T-WEB-12), §5 e §6
  - binding - testes, contratos e armadilhas
- `outputs/contexto-final/identidade-visual.md` - binding - tokens, tipografia, palco, componentes,
  cor, ícones, movimento, telas, acessibilidade e conferência
- `outputs/identidade/` (`tokens.css`, os 15 ícones e `LICENSE-lucide.txt`) - binding - cópia byte a
  byte em `static/`
- `.specs/STATE.md`, AD-001 a AD-019 - binding - decisões que o plano segue
- `.specs/features/interface-web/referencia/` (HTML e CSS estáticos, ícones, coordenadas e textos das
  telas de referência da direção A com os enxertos; 2026-12-07) - binding - de onde saem as 28
  capturas, as coordenadas dos mapas (AD-010) e o texto final do Cofre
- ![abertura](captures/abertura.png) - binding - a abertura: título, cinco pontos vazados, cadeado, manchete e menu do RF01, sem azul
- ![fase1-inicial](captures/fase1-inicial.png) - binding - Fase 1 no início, com os doze cartões na ordem de T-REGV-05
- ![fase1-erro-zona](captures/fase1-erro-zona.png) - binding - Fase 1 recusada pelo critério só zona, com o par 5 e 6 em carmim e o callout
- ![fase1-comparar](captures/fase1-comparar.png) - binding - as três raias de Comparar algoritmos no último quadro
- ![fase1-sucesso](captures/fase1-sucesso.png) - binding - Fase 1 concluída com o Merge e o ponto 1 cheio
- ![fase2-inicial](captures/fase2-inicial.png) - binding - Fase 2 no início: fila, pilha, lista e arquivo
- ![fase2-armadilha](captures/fase2-armadilha.png) - binding - a armadilha de T-F2-04 com o callout
- ![fase2-vitoria](captures/fase2-vitoria.png) - binding - Fase 2 vencida e o ponto 2 cheio
- ![fase3-s1-inicial](captures/fase3-s1-inicial.png) - binding - S1 no início, com a ficha em A
- ![fase3-s1-bd](captures/fase3-s1-bd.png) - binding - S1 depois de B e D, com a pista AUT e as portas abertas
- ![fase3-s0-recusa](captures/fase3-s0-recusa.png) - binding - S0 com a recusa da porta AUT@BF
- ![fase3-s2-inicial](captures/fase3-s2-inicial.png) - binding - S2 no início, com os seis cadeados
- ![fase3-s2-ja-explorado](captures/fase3-s2-ja-explorado.png) - binding - S2 com o aviso JÁ EXPLORADO
- ![fase3-s2-objetivo](captures/fase3-s2-objetivo.png) - binding - S2 concluída e o ponto 3 cheio
- ![resolver-s1-bfs](captures/resolver-s1-bfs.png) - binding - o Resolver com a BFS de S1 no fim
- ![resolver-s1-bfs-passo19](captures/resolver-s1-bfs-passo19.png) - binding - a BFS de S1 parada depois de 19 eventos
- ![resolver-s1-lado-a-lado](captures/resolver-s1-lado-a-lado.png) - binding - BFS e DFS de S1 lado a lado
- ![fase4-a-inicial](captures/fase4-a-inicial.png) - binding - Parte A com o par 1 de 6
- ![fase4-a-resposta](captures/fase4-a-resposta.png) - binding - Parte A depois da resposta, com as chaves e os mapas pequenos
- ![fase4-b-rl](captures/fase4-b-rl.png) - binding - Parte B recusando LL no caso RL
- ![fase5-travada](captures/fase5-travada.png) - binding - Fase 5 travada por falta do selo 4
- ![fase5-inicial](captures/fase5-inicial.png) - binding - Fase 5 aberta, com o pipeline e a etapa lote ativa
- ![fase5-lote-recusado](captures/fase5-lote-recusado.png) - binding - o lote Verídia-Norte recusado
- ![fase5-consistente](captures/fase5-consistente.png) - binding - o relatório consistente e o ponto 5 cheio
- ![cofre-fechado](captures/cofre-fechado.png) - binding - o Cofre fechado por falta do selo 5
- ![cofre-aberto](captures/cofre-aberto.png) - binding - o último quadro do Cofre aberto
- ![resultados](captures/resultados.png) - binding - Resultados: barras BFS × DFS, contagens por tamanho e a tabela de uso de IA
- ![instrucoes-3](captures/instrucoes-3.png) - binding - Instruções da Fase 3 com as regras e o exemplo de S0
- `.specs/features/interface-web/direcoes/` (direções a, b e c, com `dados/traco_s1.json`) -
  exploração interna, superada pelas telas de referência (AD-011) - registra a escolha da direção A
  com os enxertos
- referência visual externa (omitida na cópia de entrega) - non-binding - informou a identidade
