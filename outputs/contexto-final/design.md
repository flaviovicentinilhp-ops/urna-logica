# Projeto lógico — EP Urna Lógica (síntese final)

> Requisitos em `requirements.md` (IDs `REQ-*`, `RF*`, `AMB-*`/`DEC-*`); tarefas e testes em
> `tasks.md`; diferenças entre as análises em `comparacao.md`. Números marcados **[oráculo]** foram
> conferidos por enumeração independente (scripts de rascunho em Python, guardados em
> `outputs/oraculo/`), com as regras exatamente como descritas aqui. Origem das decisões: (A)
> análise anterior, (I) análise independente, (S) nova na síntese, (U) decisão do usuário depois da
> síntese (interface web, §11.4–11.6; identidade visual em `identidade-visual.md`).
> Livros: CLRS = Cormen et al., 4ª ed.; G&T = Goodrich & Tamassia, 5ª ed.; K&T = Kleinberg &
> Tardos; M&R = Motwani & Raghavan; Ziviani = *Projeto de Algoritmos com Implementações em Java e
> C++*. A situação de cada capítulo/seção citado está em §15.

## 1. Princípios de projeto

| # | Princípio | Requisito atendido | Consequência para o código |
|---|---|---|---|
| P1 | **Uma fonte de regras.** Cada fase expõe `validar(estado, ação) → (ok, motivo)` e `aplicar(estado, ação)`. O modo manual e o solver chamam as mesmas funções; `sucessores` é derivado delas. (A+I) | Etapa 11, p. 14; REQ-TST-10 | Não existe "regra do solver" separada. |
| P2 | **Validar antes de mudar.** Nenhuma estrutura é alterada antes de a regra aprovar a ação. No mapa e nas buscas os estados são **imutáveis** (`aplicar` devolve um estado novo); na Fase 2 o estado são as próprias estruturas, e o desfazer é a operação inversa (DEC-05). | REQ-F2-12 | Jogada inválida não corrompe; o solver gera sucessores sem efeitos colaterais. |
| P3 | **Cenários são dados.** Mapas, pistas, portas, alvos de custódia e lotes ficam em JSON/CSV. | REQ-F2-10, REQ-F5-03 | Nenhuma solução embutida no código. |
| P4 | **Determinismo.** Vizinhos em ordem crescente de id; ações candidatas em ordem fixa; seeds explícitas; geradores consomem só `random()` e nunca sorteiam a partir de `set`/`dict` não ordenado (DEC-21). | REQ-GER-08, REQ-TST-07 | Ordens de visita e contagens viram oráculos de teste. |
| P5 | **Estruturas próprias.** Fila, Pilha, Lista duplamente ligada e AVL são do projeto; o "vetor" de registros é o array nativo da linguagem. | REQ-F2-04, RF05, RF09 | Nada de `deque`, `heapq`, `bisect`, `set` no lugar das estruturas exigidas. |
| P6 | **Medir com contadores.** Comparações, movimentações, estados descobertos/visitados/expandidos etc. são contados, não estimados. | REQ-MET-01 | Cada algoritmo recebe um objeto de contadores. |

## 2. Arquitetura

```
urna_logica/
  estruturas/   fila.py  pilha.py  lista_dupla.py  avl.py          (não importam nada do projeto)
  algoritmos/   ordenacao.py  embaralhamento.py  busca.py           (dependem só de estruturas)
  dominio/      registro.py  fase1.py  fase2.py  mapa.py  fase4.py  fase5.py  progresso.py
  interface/    cli.py  telas.py                                    (texto; só chama dominio)
                web/servidor.py  web/api.py  web/eventos.py         (web local, DEC-24; só chama dominio)
                web/static/  index.html  css/  js/  icones/         (sem bibliotecas e sem build)
  relatorios/   metricas.py  benchmark.py  relatorio_final.py
  dados/        registros_fase1.csv  lotes_fase5.csv  cenario_s0.json  cenario_s1.json
                cenario_s2.json  cenario_s3.json  custodia_fase2.json  fase4_quiz.json
tests/          test_<modulo>.py  (unittest da biblioteca padrão)
docs/           uso_iag.md  relatorio/
```

Regra de dependência (RNF-02): `estruturas ← algoritmos ← dominio ← {interface, relatorios}`.
Linguagem recomendada: Python ≥ 3.10, só biblioteca padrão (`json`, `csv`, `time`, `random`,
`unittest`; na interface web, `http.server` e `webbrowser`). Interface web local, com a textual
mantida (DEC-24; §11.4–11.6); as duas só chamam `dominio`.

## 3. Modelo de dados e contrato de fase

### 3.1 Entidades

| Entidade | Campos | Invariantes / observações |
|---|---|---|
| `Registro` (imutável) | `id_registro` (`VR-0081`), `zona` (`"03"`), `secao` (`"014"`), `opcao` (`"OPC-1"`…`"OPC-5"`), `timestamp` (`"HH:MM:SS"`, 24 h, zero à esquerda), `status` ∈ {`PENDENTE`, `CONFERIDO`, `DIVERGENTE`} | `id_registro` único no lote; com largura fixa e zeros à esquerda a ordem de texto coincide com a numérica/cronológica (a carga recusa largura errada e hora inválida). Seção **repete entre zonas** (a seção 014 existe nas zonas 01, 02 e 03). Códigos `OPC-*` evitam coincidência com números reais (DEC-16). |
| `Evidencia` | `id` (`E1`…), `registro`, `local` (vértice ou nulo) | Rótulos atribuídos pela ordem de auditoria (Fase 5). |
| `Cenario` (mapa) | vértices `{id, nome, descricao, pista?, mecanismo?}`, arestas `{u, v, peso=1}`, portas `{aresta, requisito}`, `requisitos_entrada {vértice: pista}`, `inicio`, `destino`, `energia_inicial`, `requisitos_objetivo`, `cadeia`, `locais_cadeia` | Validação na carga: sem laço, sem aresta repetida, porta só em aresta existente, ids conhecidos. `requisitos_entrada[v] = p` é açúcar sintático: vira porta com requisito `p` em **toda** aresta incidente a `v`. |
| `EstadoMapa` (imutável) | `pos`, `pistas` (conjunto), `portas` (conjunto de ids liberados), `k` (progresso na cadeia), `energia` | Ver invariantes I1–I4 em §7.4. |
| `Chave` | tupla `(indice(pos), mascara(pistas), mascara(portas), k, energia)` | Ordem lexicográfica; bits em ordem alfabética dos ids. Bijetora com o estado (§7.4). |
| `Metricas` | busca: `descobertos`, `visitados`, `expandidos`, `duplicados`, `max_fronteira`, `prof_max`, `tempo_ms`, `comprimento`, `energia_gasta`, `altura_avl`, `rotacoes{LL,RR,LR,RL}`, `rotacoes_primitivas`; ordenação: `comparacoes`, `movimentacoes` | Definições exatas em §5.4 e §7.8. |
| `NoBusca` | `id`, `chave`, `chave_pai`, `acao`, `profundidade`, `ordem_descoberta`, `ordem_visita` | Conjunto dos nós + pais = árvore de busca (REQ-F5-09). Uma chave repetida conserva o primeiro pai. |
| `Progresso` | `selos[1..5]`, `log` de eventos | Em memória; pode ser salvo em arquivo (DEC-15). |

### 3.2 Contrato comum de fase

```text
interface Fase:
    estado_inicial() -> Estado
    acoes_candidatas(s) -> sequência ORDENADA de Acao      # inclui ações que podem ser inválidas
    validar(s, a) -> (ok: bool, motivo: texto)             # nunca lança erro por jogada inválida
    aplicar(s, a) -> (Estado, RegistroDesfazer)            # pré: validar(s,a).ok
    desfazer(s, registro) -> Estado
    objetivo(s) -> bool
    chave(s) -> tupla comparável                           # fases com busca

função sucessores(fase, s):                                # só para fases de estado imutável
    para cada a em fase.acoes_candidatas(s):
        (ok, _) <- fase.validar(s, a)
        se ok: produzir (a, fase.aplicar(s, a).estado)

classe SessaoManual(fase):
    estado <- fase.estado_inicial();  historico <- Pilha()      # pilha de RegistroDesfazer
    jogar(a):   (ok, m) <- fase.validar(estado, a)
                se não ok: devolver BLOQUEADO(m)                 # estado e histórico intactos
                (estado, r) <- fase.aplicar(estado, a); historico.empilhar(r)
                devolver ACEITO (+ OBJETIVO se fase.objetivo(estado))
    desfazer(): se historico.vazia(): devolver "nada a desfazer"
                estado <- fase.desfazer(estado, historico.desempilhar())
    reiniciar(): estado <- fase.estado_inicial(); historico <- Pilha()   # só esta fase (REQ-GER-05)
```

O `RegistroDesfazer` depende da fase (DEC-05): no mapa e na Fase 4 é o **estado anterior**
(estados imutáveis e pequenos — tupla de 5 inteiros —, corretude do desfazer por construção); na
Fase 2 é a **transferência** `(ação, evidência, origem, destino)`, revertida pela operação inversa
(§6.2), o que exercita a remoção na lista ligada exigida pelo §10.

## 4. Estruturas de dados próprias

### 4.1 Fila — encadeada com `inicio` e `fim`

Operações: `enfileirar(x)`, `desenfileirar()`, `frente()`, `vazia()`, `tamanho()`, `iterar()`,
`copia()` e a operação interna `devolver_frente(x)`, usada só pelo desfazer da Fase 2 para pôr de
volta, na frente, o item que acabou de sair (A). Todas O(1), exceto `iterar`/`copia` O(n).
`desenfileirar`/`frente` em fila vazia lançam `ErroEstruturaVazia` (erro próprio e documentado);
a camada de regras verifica `vazia()` antes e devolve mensagem (REQ-F2-12). Invariante:
`inicio = nulo ⇔ fim = nulo ⇔ tamanho = 0` e `fim.proximo = nulo`. Uso: entrada da triagem
(Fase 2) e fronteira da BFS (CLRS §10.1; G&T cap. 5; Ziviani §3.3).

### 4.2 Pilha — encadeada com `topo`

`empilhar`, `desempilhar`, `topo`, `vazia`, `tamanho`, `iterar` (topo→base), `copia`: O(1) / O(n).
Usos: histórico de desfazer (todas as fases), pilha temporária da Fase 2 (a capacidade é **regra
do jogo**, não da estrutura) e DFS iterativa opcional (CLRS §10.1; G&T cap. 5; Ziviani §3.2).

### 4.3 Lista duplamente ligada com sentinelas

`inserir_inicio`, `inserir_fim`, `inserir_apos(no, x)`, `remover_inicio`, `remover_fim`,
`remover_no(no)`, `buscar(x) → no|nulo`, `primeiro`, `ultimo`, `iterar`, `iterar_reverso`,
`tamanho`, `copia`. Extremidades O(1); busca e posição *i* O(n).

**Por que dupla** (REQ-F2-06): o jogo precisa de `remover_fim` O(1) (desfazer na custódia e no
arquivo da Fase 2; desfazer o último movimento da trilha na Fase 3), `inserir_inicio` O(1)
(reconstruir a rota pelos pais, do destino para a origem) e `inserir_fim` O(1) (custódia). Numa
lista simples `remover_fim` custa O(n), pois exige o predecessor. Sentinelas eliminam os casos
especiais de lista vazia (CLRS §10.2; G&T §3.3).

| Uso no jogo | Operações |
|---|---|
| Lista de custódia (Fase 2) | `inserir_fim` (aceitar), `remover_fim` (desfazer), `buscar` (recusa duplicata), `primeiro`/`ultimo`, `iterar` |
| Arquivo de descartes (Fase 2) | `inserir_fim` (arquivar), `remover_fim` (desfazer), `iterar` |
| Trilha do jogador (Fase 3/5) | `inserir_fim` a cada movimento, `remover_fim` no desfazer |
| Rota do solver | `inserir_inicio` ao seguir os pais |
| Log de eventos | `inserir_fim`, `iterar_reverso` (últimos eventos) |

### 4.4 Árvore AVL

Nó: `chave`, `valor`, `esq`, `dir`, `altura` (folha = 1, nulo = 0). `fb(n) = altura(esq) − altura(dir)`.

Operações: `inserir(chave, valor) → bool` (falso se já existe, sem alterar valor nem estrutura),
`buscar(chave) → (valor|nulo, passos)`, `teto(chave)` (menor chave ≥ dada), `em_ordem()`,
`altura()`, `verificar_invariantes() → (ok, msg)`, `desenhar()` (texto com `h` e `fb`),
contadores de rotação **por caso** (LL, RR, LR, RL) e **primitivas** (simples = 1, dupla = 2;
DEC-22). Remoção não é exigida (§8.1, p. 9) e não é implementada.

```text
inserir(n, x):                                   # recursiva; devolve a nova raiz da subárvore
    se n = nulo: devolver No(x)
    se x < n.chave: n.esq <- inserir(n.esq, x)
    senão se x > n.chave: n.dir <- inserir(n.dir, x)
    senão: devolver n                            # chave repetida: nada muda
    n.altura <- 1 + max(h(n.esq), h(n.dir))
    se fb(n) = +2 e x < n.esq.chave: contar LL; devolver rot_dir(n)
    se fb(n) = -2 e x > n.dir.chave: contar RR; devolver rot_esq(n)
    se fb(n) = +2 e x > n.esq.chave: contar LR; n.esq <- rot_esq(n.esq); devolver rot_dir(n)
    se fb(n) = -2 e x < n.dir.chave: contar RL; n.dir <- rot_dir(n.dir); devolver rot_esq(n)
    devolver n
```

Regra equivalente pelo filho (usada no quiz da Fase 4): `fb=+2` e `fb(esq)>0` → LL;
`fb=+2` e `fb(esq)<0` → LR; `fb=−2` e `fb(dir)<0` → RR; `fb=−2` e `fb(dir)>0` → RL.

Invariantes: (A1) ordem de árvore de busca; (A2) `altura` correta em todo nó; (A3) `|fb| ≤ 1`.
Uma rotação (simples ou dupla) por inserção restaura A3 e preserva A1. Altura
`h ≤ 1,4405·log₂(n+2) − 0,3277` ⇒ busca e inserção O(h) = O(log n) (G&T §10.2; CLRS Problema 13-3).

**[oráculo]** sequências de teste: `[30,20,10]` → LL em 30; `[10,20,30]` → RR em 10;
`[30,10,20]` → LR em 30; `[10,30,20]` → RL em 10 (todas terminam com raiz 20, altura 2).
`[10,20,30,40,50,25]` → RR em 10, RR em 30, RL em 20; árvore final `30(20(10,25), 40(—,50))`,
altura 3; `buscar(25)` encontra em 3 passos; `buscar(35)` falha após 2 passos; `teto(35) = 40`.
Inserir 0…9999 em ordem crescente dá altura 14 (uma árvore de busca sem balanceamento teria 10 000).

**Por que AVL para estados visitados** (REQ-F4-01): (1) pior caso O(log n) garantido; as chaves
chegam em ordem quase crescente em vários trechos da busca — com as 1 444 chaves descobertas pela
BFS em S3, uma árvore de busca sem balanceamento chega à altura 26 e a AVL fica em 13 [oráculo]
(Ziviani §5.3.1 analisa esse pior caso; o livro balanceia com árvores SBB, não AVL); (2) a AVL é
**ordenada**: `teto` permite a consulta de dominância (§8.2) e a listagem ordenada dos estados no
relatório, o que uma tabela de dispersão não oferece; (3) comportamento determinístico, sem
colisões. A tabela de dispersão (O(1) esperado) fica registrada como alternativa (§13).

## 5. Fase 1 — O Arquivo Embaralhado

### 5.1 Dados

`dados/registros_fase1.csv` — 12 registros curados [oráculo]:

| id | zona | secao | opcao | timestamp | status |
|---|---|---|---|---|---|
| VR-0081 | 03 | 014 | OPC-2 | 18:42:10 | PENDENTE |
| VR-0007 | 01 | 014 | OPC-1 | 18:42:10 | CONFERIDO |
| VR-0033 | 02 | 009 | OPC-3 | 17:15:00 | DIVERGENTE |
| VR-0052 | 01 | 009 | OPC-2 | 17:58:30 | PENDENTE |
| VR-0014 | 03 | 009 | OPC-4 | 17:15:00 | CONFERIDO |
| VR-0090 | 01 | 014 | OPC-3 | 17:20:45 | CONFERIDO |
| VR-0061 | 02 | 014 | OPC-1 | 18:05:00 | PENDENTE |
| VR-0045 | 03 | 014 | OPC-5 | 17:40:20 | DIVERGENTE |
| VR-0026 | 02 | 009 | OPC-2 | 18:30:00 | CONFERIDO |
| VR-0072 | 01 | 009 | OPC-4 | 17:05:10 | DIVERGENTE |
| VR-0038 | 02 | 014 | OPC-5 | 17:15:00 | CONFERIDO |
| VR-0019 | 03 | 009 | OPC-1 | 18:42:10 | PENDENTE |

Propriedades garantidas: mesmo horário em zonas diferentes (18:42:10 nas zonas 01 e 03;
17:15:00 nas zonas 02 e 03), seção repetida entre zonas, nenhum empate total
(zona, seção, horário). Para medições, `gerar_registros(n, seed)` produz ids únicos por construção
e consome só `rng.random()` (DEC-21), sete sorteios por registro, nesta ordem:

```text
gerar_registros(n, seed, zonas=3, secoes=4):
    rng <- Random(seed); u <- rng.random                       # inteiro em [0, m) = piso(u() * m)
    para i de 1 até n:
        z <- 1 + piso(u()*zonas);  s <- 1 + piso(u()*secoes)
        hh <- 17 + piso(u()*2);  mm <- piso(u()*60);  ss <- 10 * piso(u()*6)
        op <- 1 + piso(u()*5);   st <- piso(u()*3)              # índice em [PENDENTE, CONFERIDO, DIVERGENTE]
        produzir Registro("VR-%04d" % i, "%02d" % z, "%03d" % (10*z + s), "OPC-%d" % op,
                          "%02d:%02d:%02d" % (hh, mm, ss), SITUACOES[st])
```

Os números [oráculo] de §5.4 e §5.6 que usam registros gerados dependem desse gerador exato.

### 5.2 Embaralhamento reproduzível

Fisher–Yates próprio (RANDOMLY-PERMUTE, CLRS cap. 5):

```text
embaralhar(v, seed):
    rng <- Random(seed)
    para i de |v|-1 até 1:
        j <- piso(rng.random() * (i+1))     # 0 ≤ j ≤ i
        trocar v[i], v[j]
```

Só `random()` é consumido porque, no CPython, a documentação do módulo `random` garante a mesma
sequência de `random()` para a mesma semente entre versões; `shuffle`/`randrange`/`choice` não têm
essa garantia. A semente fica registrada no log. **[oráculo]** com semente 2026 a ordem embaralhada é
`VR-0026, VR-0014, VR-0061, VR-0072, VR-0033, VR-0052, VR-0019, VR-0081, VR-0045, VR-0038, VR-0090, VR-0007`.

### 5.3 Critério, regra de auditoria e validação

- **Critério** = tupla de campos em ordem de prioridade; `comparar(a, b) ∈ {−1, 0, +1}` compara
  campo a campo (lexicográfico).
- **Regra de auditoria** (SUG-02/REQ-F1-08): `(zona, secao, timestamp)`.
- **Chave total** (comparação entre algoritmos, DEC-10): `(zona, secao, timestamp, id_registro)`.
- `primeiro_erro(v, regra)`: menor `i` com `chave(v[i]) > chave(v[i+1])`, ou nulo.
- `conservado(original, v)`: mesmo multiconjunto de ids (ordenar os dois vetores de ids com o
  Merge Sort do projeto e comparar posição a posição).
- **Sucesso / Selo 1**: `primeiro_erro(v, auditoria) = nulo` **e** `conservado`.

### 5.4 Algoritmos e contadores

Definições (DEC-19, convenção de C(n) e M(n) de Ziviani, cap. 4): **comparação** = uma chamada a
`comparar`; **movimentação** = toda atribuição de um registro — a uma posição do vetor principal,
do vetor auxiliar ou a uma variável temporária. Logo: troca = 3 movimentações (como em Ziviani
§4.1.1, Seleção: M(n) = 3(n − 1)); `trocar(v, i, i)` não faz nada e não conta; a cópia do pivô
conta 1; no Merge, cada cópia para o auxiliar e cada escrita de volta contam 1.

```text
bubble(v):                                     # estável: troca só se estritamente maior
    para p de 0 até n-2:
        trocou <- falso
        para j de 0 até n-2-p:
            se comparar(v[j], v[j+1]) > 0: trocar(v, j, j+1); trocou <- verdadeiro
        se não trocou: parar                    # melhor caso: n-1 comparações
merge_sort(v, lo, hi):                          # estável: empate sai da metade esquerda
    se lo >= hi: devolver
    m <- (lo+hi) div 2; merge_sort(v, lo, m); merge_sort(v, m+1, hi)
    copiar v[lo..hi] para aux (alocado uma vez)  # movimentações
    intercalar de volta em v, escolhendo aux esquerdo quando comparar(esq, dir) <= 0
quick_sort(v, lo, hi):                          # 3 vias, pivô central (DEC-20; Ziviani §4.1.4)
    enquanto lo < hi:
        p <- v[(lo+hi) div 2]                   # cópia do pivô
        lt, i, gt <- lo, lo, hi
        enquanto i <= gt:
            c <- comparar(v[i], p)
            se c < 0: trocar(v, lt, i); lt++, i++
            senão se c > 0: trocar(v, i, gt); gt--
            senão: i++
        # v[lo..lt-1] < p,  v[lt..gt] = p,  v[gt+1..hi] > p
        se lt-lo < hi-gt: quick_sort(v, lo, lt-1); lo <- gt+1    # recursão na parte menor
        senão: quick_sort(v, gt+1, hi); hi <- lt-1                # laço na maior: pilha O(log n)
```

Invariantes (prova por invariante de laço, CLRS §2.1): Bubble — após a passada *p*, as *p+1*
últimas posições contêm os maiores elementos em ordem final; Merge — `intercalar` mantém
`v[lo..k-1]` ordenado e formado pelos menores elementos ainda não colocados (CLRS §2.3);
Quick — o invariante das três regiões do comentário acima.

**Por que três vias e pivô central:** com chaves de poucos valores distintos (ordenar só por
`zona`, 3 valores), a partição de Lomuto em duas vias degenera para Θ(n²) e profundidade de
recursão Θ(n) (estoura a pilha do Python). A partição de três vias junta os iguais no meio e
termina em Θ(n) quando todas as chaves são iguais; o pivô central é o de Ziviani §4.1.4 e evita o
pior caso clássico em entradas já ordenadas ou inversas; a mediana de três, que o próprio livro cita como
melhoria, faz de 5 % a 9 % menos comparações em entradas embaralhadas, mas mais movimentações, e
combinada com esta partição piora muito em entrada já ordenada (`comparacao.md`, decisão 12). **[oráculo]** n = 5 000
registros de `gerar_registros(5000, 3)` embaralhados com `embaralhar(v, 3)`, chave `zona`: Quick = 10 057 comparações e 15 171
movimentações; Merge = 48 469 comparações e 123 616 movimentações.

### 5.5 O enigma e a estabilidade

Resposta esperada do enigma (§5.3, p. 5): **critério composto** `(zona, secao, timestamp)`;
com ele, qualquer dos três algoritmos produz a ordem pedida. Cada ordenação é aplicada **ao vetor
atual**, então o jogador também pode ordenar em passadas. Aí entra a estabilidade: passadas
`timestamp → secao → zona` com algoritmo estável produzem a ordem correta (princípio do radix
LSD, CLRS §8.3); com Quick Sort, não. Isso responde à pergunta "qual algoritmo" do enigma.

**[oráculo]** com os 12 registros e semente 2026:

| Critério / estratégia (Merge Sort) | `primeiro_erro` |
|---|---|
| `zona` | 5 (VR-0061 02/014 antes de VR-0033 02/009) |
| `secao` | 1 |
| `timestamp` | 1 |
| `zona, secao` | 4 |
| `zona, timestamp` | 1 |
| `timestamp, secao, zona` (prioridade invertida) | 2 |
| `zona, secao, timestamp` (Bubble, Merge e Quick) | nenhum → **sucesso** |
| Passadas `timestamp → secao → zona` com Bubble ou Merge | nenhum |
| Passadas `timestamp → secao → zona` com Quick | 5 (VR-0061 antes de VR-0033) |
| Passadas na ordem errada `zona → secao → timestamp` (Merge) | 2 |

Ordem final correta: VR-0072, VR-0052, VR-0090, VR-0007, VR-0033, VR-0026, VR-0038, VR-0061,
VR-0014, VR-0019, VR-0045, VR-0081. Contagens com a chave de auditoria (DEC-19): Bubble C=63,
M=99; Merge C=27, M=88; Quick C=54, M=95.

### 5.6 Medições (REQ-F1-07, REQ-MET-01)

Tamanhos 100, 1 000 e 5 000 (Bubble até 2 000 com r = 5; 5 000 com r = 1), entradas aleatória
(seed), ordenada, inversa e "poucos valores" (chave `zona`); mediana de *r* repetições com relógio
monotônico, fora da interface e sem contar geração, cópia e validação; registrar CPU, SO, versão
do Python. Valores exatos que servem de verificação independente dos dados: Bubble em entrada
ordenada: C = n−1, M = 0; em entrada inversa com chaves distintas: C = n(n−1)/2, M = 3n(n−1)/2;
Merge: M depende só de n (100 → 1 344; 1 000 → 19 952; 2 000 → 43 904) [oráculo]. A tabela de
resultados é ordenada por tempo com o Merge Sort (REQ-F5-11).

### 5.7 Ações da Fase 1

`ESCOLHER_CRITERIO(campos)` (opções prontas + personalizado), `ESCOLHER_ALGORITMO`,
`ORDENAR` (aplica ao vetor atual; mostra C, M, tempo), `VALIDAR` (sucesso ou primeiro erro com os
dois registros e o campo que quebrou a ordem), `REEMBARALHAR(seed)`, `DESFAZER` (volta ao vetor
anterior), `COMPARAR_ALGORITMOS` (benchmark), `REINICIAR`.

## 6. Fase 2 — A Central de Triagem

### 6.1 Estado e regras

Estruturas: `fila` (entrada E1…E6), `pilha` (temporária, capacidade **C = 3**), `lista`
(custódia), `arquivo` (descartes), `historico` (pilha de transferências). Alvo
`T = [E2, E4, E1, E6]` vem de `custodia_fase2.json`. `esperada = T[|lista|]`, ou nula se a lista
estiver completa.

| Ação | Pré-condição (função de regra) | Efeito | Mensagem de recusa |
|---|---|---|---|
| `CONSULTAR` | — | mostra `fila.frente()`, topo, custódia, arquivo e esperada; não entra no histórico | "fila vazia" |
| `ACEITAR` | `pode_aceitar(fila, lista, T)`: fila não vazia e `frente = esperada` | desenfileira → `lista.inserir_fim` | "E1 não é a próxima da cadeia (esperada: E2)" |
| `GUARDAR` | `pode_guardar(pilha, C)`: fila não vazia e `tamanho(pilha) < C` | desenfileira → empilha | "pilha temporária cheia (capacidade 3)" |
| `RETIRAR` | `pode_retirar(pilha, lista, T)`: pilha não vazia e `topo = esperada` | desempilha → `lista.inserir_fim` | "topo E3 não é a esperada (E1)" / "pilha vazia" |
| `ARQUIVAR` | `pode_arquivar(fila, T)`: fila não vazia e `frente ∉ T` | desenfileira → `arquivo.inserir_fim` | "E1 pertence à cadeia; não pode ser arquivada" |
| `DESFAZER` | histórico não vazio | operação inversa da última transferência (§6.2) | "nada a desfazer" |
| `REINICIAR` | — | estado inicial | — |

**Vitória / Selo 2**: `lista = T`, `fila` vazia e `pilha` vazia (todas as evidências processadas;
E3 e E5 no arquivo); a fase se encerra e mostra as estruturas finais. As funções de regra recebem a
estrutura e o elemento e devolvem `(bool, mensagem)` (REQ-F2-11). O alvo é dado; a validação é
geral (REQ-F2-10). Toda regra é avaliada **antes** de remover da origem (P2).

**Armadilhas (o que torna o enigma interessante):** guardar E3 por cima de E1 enterra E1 — E3 só
sai da pilha para a lista, e E3 não pertence à cadeia; guardar E6 antes de retirar E1 também
bloqueia. A pilha mostra o LIFO na prática e o desfazer tira o jogador do beco. (A análise anterior
só deixava guardar evidência ainda pendente no alvo: 19 estados alcançáveis, 5 deles sem saída,
contra 32 e 18 aqui [oráculo]. As duas regras têm armadilhas de ordem LIFO; esta acrescenta a de
enterrar uma evidência da cadeia sob outra que não pertence a ela e deixa ao jogador decidir o que
guardar, por isso foi mantida.)

**[oráculo]** (estado canônico `(itens já desenfileirados, conteúdo da pilha, tamanho da lista)`):

| Capacidade | Estados alcançáveis | Mínimo de ações | Soluções mínimas | Estados sem ação válida | Estados sem saída |
|---|---|---|---|---|---|
| 1 | 12 | 7 | 2 | 1 | 2 |
| 2 | 22 | 7 | 2 | 4 | 8 |
| **3** | **32** | **7** | **2** | **9** | **18** |
| 6 | 45 | 7 | 2 | 13 | 31 |

Solução mínima: `GUARDAR(E1), ACEITAR(E2), ARQUIVAR(E3), ACEITAR(E4), ARQUIVAR(E5),
RETIRAR(E1), ACEITAR(E6)`; a outra troca a ordem de `ARQUIVAR(E5)` e `RETIRAR(E1)` (é o traço de
referência da análise anterior). C = 3 tem armadilhas suficientes sem tornar a pilha irrelevante.

"Sem ação válida" é detectável na hora ("sem jogadas: desfaça ou reinicie"). "Sem saída" exige
busca; a dica opcional roda BFS a partir do estado atual com as mesmas regras (P1), sobre uma
cópia imutável `(i, pilha, j)` do estado.

### 6.2 Desfazer por operação inversa (DEC-05)

```text
transferir(acao):                              # ACEITAR, GUARDAR, RETIRAR, ARQUIVAR
    (ok, motivo) <- regra(acao)(estrutura de origem, elemento)
    se não ok: devolver BLOQUEADO(motivo)      # nada muda, nem o histórico
    x <- remover da origem (fila.desenfileirar ou pilha.desempilhar)
    inserir x no destino (lista.inserir_fim, pilha.empilhar ou arquivo.inserir_fim)
    historico.empilhar((acao, x, origem, destino))
desfazer():
    se historico.vazia(): devolver "nada a desfazer"
    (acao, x, origem, destino) <- historico.desempilhar()
    remover x pela extremidade onde entrou (lista/arquivo.remover_fim ou pilha.desempilhar)
    devolver x à origem (pilha.empilhar ou fila.devolver_frente)    # FRENTE, não fim
```

**[oráculo]** por enumeração: nos 32 estados alcançáveis (C = 3) há 40 pares (estado, ação
válida); em todos, aplicar e desfazer reproduz exatamente fila, pilha, lista, arquivo e histórico,
e toda recusa deixa tudo intacto. Uma partida vencedora com dois desfazer (de `ARQUIVAR(E5)` e de
`RETIRAR(E1)`, refazendo depois) faz 8 inserções e 2 remoções nas listas (custódia e arquivo) e
1 devolução à frente da fila (o desfazer de `RETIRAR` devolve E1 ao topo da pilha) — a remoção na
lista ligada aparece na própria Fase 2, como pede o §10.
Erro típico que o teste T-F2-10 pega: devolver ao **fim** da fila (depois de `GUARDAR(E1)` e
desfazer, a fila precisa voltar a `E1, E2, …, E6`).

### 6.3 Exibição

Após cada ação (REQ-F2-08): fila `frente → [E4 E5 E6] ← fim`, pilha em coluna com o topo
marcado, lista `E2 ⇄ E4` com início/fim, arquivo, esperada, últimas 5 ações do histórico.

## 7. Fase 3 — O Mapa das Seções

### 7.1 Representação

Grafo **não dirigido** (DEC-09), **lista de adjacência** (vetor de listas indexado pelo índice do
vértice, vizinhos em ordem crescente de id). Justificativa (REQ-F3-04): grafo esparso
(|E| entre 1,2·|V| e 1,6·|V|), memória O(V+E) e iteração de vizinhos O(grau), que é a operação
dominante de BFS/DFS (CLRS §20.1; G&T §13.2; Ziviani §7.2). O **espaço de estados** é um grafo
**implícito**: os vizinhos de um estado são gerados por `sucessores` (REQ-F3-04 permite e pede
documentação).

Direção: o protótipo do PDF usa a notação A–B (§7.1, p. 7), e voltar atrás para buscar uma pista é
o centro do enigma. A análise anterior propunha arcos dirigidos ("fluxos autorizados"); no mapa
dela, depois de A→B não há volta a C nem a E, e F fica inalcançável com **qualquer** energia
[oráculo]. Com arestas não dirigidas, um movimento errado custa energia, mas não fecha o jogo.

### 7.2 Cenários

**S0 — mapa mínimo de teste** (DEC-23; ideia da análise anterior, aqui sem direção): vértices A, B,
D, F; arestas A–B, B–D, B–F; pista D: `AUT`; entrada em F exige `AUT`; `E0 = 4`. A primeira passagem
B→F é recusada; a solução obriga a voltar a B depois de D: A-B-D-B-F. Marcar visitados **só pela
posição** descarta a segunda visita a B e torna o mapa insolúvel [oráculo]; em S1 esse erro passa
despercebido (A-B-D-F não repete vértice). Com `E0 = 3` não há solução.

**S1 — protótipo do PDF** (§7.1, p. 7): vértices A–F da tabela do enunciado; arestas A–B, A–C,
B–D, C–D, C–E, D–F, E–F; pistas D: `AUT`, E: `SEQ`; entrada em F exige `AUT`; `E0 = 6`.

**S2 — mapa final da Fase 3** (8 vértices, 10 arestas, REQ-F3-03):

| Vértice | Nome fictício | Papel |
|---|---|---|
| A | Central de Auditoria | início |
| B | Arquivo Norte | passagem; porta B–D por mecanismo |
| C | Arquivo Sul | bifurcação para E e G |
| D | Unidade Leste | pista `AUT` (ponto de autenticação) |
| E | Unidade Oeste | pista `SEQ` |
| F | Centro de Validação | destino; entrada exige `AUT` |
| G | Arquivo Oeste | entrada exige `SEQ` (DEC-01) |
| H | Sala de Controle | mecanismo `PAINEL` libera a porta B–D |

Arestas: A–B, A–C, A–H, B–D [`PAINEL`], C–E, C–G [`SEQ`], D–G [`SEQ`], E–G [`SEQ`],
D–F [`AUT`], F–H [`AUT`]. `E0 = 8`. Bifurcações em A (3 saídas) e C; caminhos alternativos até F.

```
   H ─────────────────[AUT]──────────────┐
   │                                     │
   A ── B ──[PAINEL]── D (AUT) ──[AUT]── F
   │                   │
   │                 [SEQ]
   │                   │
   C ──────[SEQ]────── G
   │                   │
   E (SEQ) ──[SEQ]─────┘
```

### 7.3 Regras formais

| Regra | Enunciado formal | Origem |
|---|---|---|
| R1 Movimento | `MOVER(v)` é válido em `s=(u,P,L,k,e)` sse `{u,v} ∈ E`, toda porta de `{u,v}` está em `L` e `e ≥ w(u,v)`. A validação usa só o estado de origem: a pista de `v` ainda não conta para entrar em `v`. | §7.4 |
| R2 Chegada | ao chegar em `v`: `P ← P ∪ {pista(v)}`; `L ← L ∪ {d : req(d) ∈ P} ∪ {d : req(d) = mecanismo(v)}`; se `k < len(cadeia)` e `v = local(cadeia[k])`, então `k ← k+1`. Também vale para o vértice inicial. | §7.4 |
| R3 Autenticação | toda aresta incidente a F é porta com requisito `AUT`. | §7.5 (a) |
| R4 Arquivo Oeste | toda aresta incidente a G é porta com requisito `SEQ`. | §7.5 (b), DEC-01 |
| R5 Mecanismo | chegar a H libera a porta B–D. | §2.2, DEC-03 |
| R6 Energia | `w = 1` em toda aresta; `e` nunca fica negativa; `e = 0` fora do objetivo é beco. | §7.4, DEC-08 |
| R7 Objetivo | `pos = destino ∧ requisitos_objetivo ⊆ P ∧ k = len(cadeia)`; ao ser atingido, a fase termina. | §7.5, §9.1 |

Consequência de R2+R3 (prova da regra (a)): `AUT ∈ P` só depois de visitar D; entrar em F exige
`AUT ∈ L`, logo exige `AUT ∈ P`. Portanto **toda** rota aceita passa por D antes de F, inclusive
no protótipo, sem regra especial no solver.

Feedback (REQ-F3-10): **ACEITO**; **BLOQUEADO** (`sem conexão`, `porta X fechada: requer Y`,
`energia insuficiente`); **JÁ EXPLORADO** (movimento aceito, mas a configuração já foi vista com
energia maior ou igual — DEC-04); **OBJETIVO**.

### 7.4 Estado, chave e invariantes

`s = (pos, P, L, k, e)`; chave `(indice(pos), máscara(P), máscara(L), k, e)`.

| Invariante | Enunciado | Verificação |
|---|---|---|
| I1 | `L = {d : req(d) ∈ P} ∪ {d : req(d) = mecanismo(v) para algum v visitado}` | teste de propriedade em todos os estados alcançáveis |
| I2 | `e = E0 − (nº de movimentos)` | idem |
| I3 | `P`, `L` e `k` só crescem ao longo de uma rota | idem |
| I4 | chave ↔ estado é bijeção (máscaras sobre ids ordenados) | testes de ida e volta |

A ordem de coleta não entra na chave (conjunto → máscara): rotas que coletam `AUT` e `SEQ` em
ordens diferentes chegam ao **mesmo** estado (§8.3).

Tamanho do espaço: `|S| ≤ |V| · 2^|pistas| · 2^|portas| · (|cadeia|+1) · (E0+1)`, mas só uma
fração é alcançável. **[oráculo]** alcançáveis: S1 (E0=6) 37 chaves / 18 configurações;
S2 com E0 = 5, 6, 8, 10 → 41, 63, 130, 201 chaves (22, 29, 39, 39 configurações).
A energia na chave multiplica os estados; a dominância (§8.2) os reduz às configurações.

### 7.5 BFS (fila própria)

```text
BFS(fase):
    s0 <- fase.estado_inicial(); vistos <- AVL()
    vistos.inserir(chave(s0), no(s0, pai=nulo)); descobertos <- 1
    F <- Fila(); F.enfileirar(s0)
    enquanto não F.vazia():
        s <- F.desenfileirar(); visitados++; ordem_visita.inserir_fim(s)
        se fase.objetivo(s): devolver reconstruir(s)          # teste ao RETIRAR (DEC-18)
        expandidos++
        para cada (a, s') em sucessores(fase, s):              # ordem determinística
            se vistos.buscar(chave(s')) existe: duplicados++; continuar
            vistos.inserir(chave(s'), no(s', pai=s, acao=a)); descobertos++   # marca na DESCOBERTA
            F.enfileirar(s'); max_fronteira <- max(max_fronteira, F.tamanho())
    devolver SEM_SOLUCAO
reconstruir(s): rota <- ListaDupla(); enquanto s ≠ nulo: rota.inserir_inicio(s.pos); s <- pai(s)
```

**Por que testar ao retirar** (DEC-18, da análise anterior): "visitar" passa a ser o mesmo evento
nas duas buscas (testar o objetivo e, se não for, expandir), que é a ordem de visita do RF07; o
estado inicial não precisa de caso especial; e a rota é a mesma do teste na descoberta, porque a
fila retira na ordem em que descobre — o primeiro objetivo retirado é o primeiro descoberto. O
custo é descobrir parte do último nível antes de parar (S1: 17 descobertos e 11 visitados; com
teste na descoberta seriam 11 descobertos). Marcar na descoberta, e não na retirada, evita que o
mesmo estado entre duas vezes na fila.

**Quando a BFS dá o menor número de arestas** (REQ-F3-08): (i) todas as ações têm o mesmo custo
(aqui, cada `MOVER` conta 1); (ii) fila FIFO; (iii) estado marcado ao ser **descoberto**;
(iv) o objetivo é testado na descoberta ou na retirada da fila. Então os estados saem da fila em
ordem não decrescente de profundidade e a profundidade registrada é a distância mínima no grafo
de estados (CLRS §20.2; K&T §3.2). Como cada movimento custa 1 de energia, a rota da BFS também é
a de **menor energia**. Com pesos diferentes isso deixa de valer: o teste T-GRA-07 mostra um grafo
em que a BFS devolve o caminho com menos arestas e custo maior; menor custo exigiria Dijkstra
(CLRS cap. 22; K&T §4.4).

A BFS sobre o **grafo puro** (sem portas/pistas) acha o caminho mais curto em arestas, que pode
ser **inválido** (§7.5 (c), p. 9): em S2 é A–H–F, recusado por R3.

### 7.6 DFS recursiva (e iterativa opcional)

```text
DFS(fase):
    s0 <- estado_inicial(); vistos.inserir(chave(s0)); devolver DFS_REC(s0, 0)

DFS_REC(s, prof):
    visitados++; prof_max <- max(prof_max, prof)
    se fase.objetivo(s): devolver s                     # CASO-BASE 1: sucesso
    expandidos++
    para cada (a, s') em sucessores(fase, s):
        se vistos.buscar(chave(s')) existe: duplicados++; continuar
        vistos.inserir(chave(s'), no(s', pai=s, acao=a)); descobertos++
        r <- DFS_REC(s', prof+1)                        # CHAMADA RECURSIVA
        se r ≠ FALHA: devolver r                        # RETORNO: propaga o sucesso
    devolver FALHA                                       # CASO-BASE 2: nenhum sucessor novo
```

A profundidade de recursão é limitada por `E0` (cada chamada consome 1 de energia), então não há
risco de estourar a pilha do Python nos cenários do jogo (S3: profundidade ≤ 14). A versão
iterativa com a `Pilha` própria **marca ao desempilhar** e empilha os sucessores em ordem
**reversa**; assim visita na mesma ordem da recursiva. **[oráculo]** em S1, S2 e S3 as duas
versões produzem a mesma ordem e a mesma rota. (Marcar ao empilhar gera outra ordem: armadilha
de teste registrada em `tasks.md`.)

### 7.7 Árvore de busca

Cada estado descoberto vira `NoBusca(id, chave, pai, ação, profundidade, ordem)`; as ligações
pai→filho formam a árvore de BFS ou de DFS (REQ-F5-09). Saída: (a) texto indentado em pré-ordem
para cenários pequenos (S0 e S1 inteiros, S2 até 40 nós); (b) contagem de nós por profundidade;
(c) "árvore sem controle de visitados" limitada por profundidade, para mostrar o crescimento.
**[oráculo]** S3, sem controle de visitados, nós por nível 0…9: 1, 4, 10, 32, 91, 279, 828,
2 537, 7 691, 23 740 (fator ≈ 3 por nível); com controle, a BFS até o objetivo descobre 1 444
estados e visita 1 146.

### 7.8 Métricas (definições exatas)

`descobertos` = estados inseridos na AVL (inclui o inicial); `visitados` = estados testados como
objetivo (retirados da fila na BFS; chamadas na DFS) — é o "estados visitados" do RF10;
`expandidos` = visitados cujos sucessores foram gerados (todos menos o objetivo);
`duplicados` = sucessores recusados por já estarem na AVL (ou dominados); `max_fronteira` = maior
tamanho da fila (BFS) ou da pilha (DFS iterativa); `prof_max` = maior profundidade de chamada
(DFS recursiva, faz o papel de "tamanho máximo da pilha"); `comprimento` = nº de movimentos;
`energia_gasta` = `E0 − e_final`; `tempo_ms` = mediana de *r* execuções (`perf_counter_ns`);
`altura_avl` e `rotacoes` ao final. Na BFS, `visitados` com teste ao retirar é igual a
`descobertos` com teste na descoberta (S1: 11; S2: 36; S3: 1 146).

### 7.9 Resultados de referência [oráculo]

S0 (E0 = 4), política exata — rota A-B-D-B-F (4 mov.) nas duas buscas:

| Algoritmo | descobertos | visitados | expandidos | duplicados | fronteira / prof. |
|---|---|---|---|---|---|
| BFS | 10 | 10 | 9 | 1 | fronteira 4 |
| DFS rec. | 10 | 10 | 9 | 1 | prof 4 |

Ordem de visita da BFS em S0: `(A,∅,e4) (B,∅,e3) (A,∅,e2) (D,{AUT},e2) (B,∅,e1) (B,{AUT},e1)
(A,∅,e0) (D,{AUT},e0) (A,{AUT},e0) (F,{AUT},e0)`. `validar_rota(A-B-F)` → recusada no movimento 2
(porta `AUT@BF`). Com E0 = 3, BFS e DFS → SEM_SOLUCAO.

S1 (E0 = 6), política exata:

| Algoritmo | Rota | Mov. | descobertos | visitados | expandidos | duplicados | fronteira / prof. |
|---|---|---|---|---|---|---|---|
| BFS | A-B-D-F | 3 | 17 | 11 | 10 | 7 | fronteira 7 |
| DFS rec. | A-B-A-B-D-F | 5 | 16 | 16 | 15 | 5 | prof 6 |

Ordem de visita da BFS em S1: `(A,∅,e6) (B,∅,e5) (C,∅,e5) (A,∅,e4) (D,{AUT},e4) (E,{SEQ},e4)
(B,∅,e3) (C,∅,e3) (B,{AUT},e3) (C,{AUT},e3) (F,{AUT},e3)`. Os 2 primeiros duplicados, gerados a
partir de `(C,∅,e5)`, são `(A,∅,e4)` e `(D,{AUT},e4)` — o segundo é a mesma configuração
alcançada por A–B–D e por A–C–D (equivalência real, §8.2, p. 9).
Rotas mínimas (força bruta sem visitados, até 6 movimentos): A-B-D-F e A-C-D-F (3 mov.).
`validar_rota(A-C-E-F)` → recusada no movimento 3 (E→F: porta exige `AUT`).
Com E0 = 2 não há solução; com E0 = 3 a DFS também acha A-B-D-F.

S2 (E0 = 8):

| Algoritmo / política | Rota | Mov. | descobertos | visitados | expandidos | duplicados |
|---|---|---|---|---|---|---|
| BFS, exata | A-C-E-G-D-F | 5 | 55 | 36 | 35 | 21 |
| DFS, exata | A-B-A-C-E-C-G-D-F | 8 | 37 | 37 | 36 | 12 |
| BFS, dominância | A-C-E-G-D-F | 5 | 23 | 17 | 16 | 11 |
| DFS, dominância | A-C-E-C-G-D-F | 6 | 17 | 17 | 16 | 9 |

Fronteira máxima da BFS: 20 (exata) e 8 (dominância); `prof_max` da DFS: 8 nas duas políticas.
Caminho mais curto do grafo puro: A-H-F (2 arestas) — inválido. Caminhos simples de A a F:
AHF, ABDF, ACGDF, ACEGDF. Rotas mínimas válidas (força bruta): A-C-E-G-D-F e A-H-A-B-D-F.
Rotas-armadilha recusadas: `A-H-F` (mov. 2, porta `AUT`), `A-C-G-D-F` (mov. 2, porta `SEQ`),
`A-B-D-F` (mov. 2, porta `PAINEL`). Com E0 = 4 não há solução.

## 8. Fase 4 — O Cofre dos Estados

### 8.1 Aplicação escolhida

AVL de **estados visitados do solver** (chave da §7.4; valor = `NoBusca`, o que faz da AVL o
índice da árvore de busca; uma chave repetida conserva o primeiro pai e a ação correspondente).
Uso secundário opcional: índice de `id_registro` para rejeitar ids repetidos na carga
(REQ-TST-01) com a mesma classe.

### 8.2 Políticas de visitados

- **EXATA** (padrão, literal ao §8.1): descarta `s'` se `chave(s')` já está na AVL.
- **DOMINÂNCIA** (opcional, para análise): descarta `s'` se existe chave com a mesma configuração
  `(pos,P,L,k)` e energia ≥ `e(s')`. Como a chave termina na energia, basta
  `c ← teto(chave(s'))` e testar se `c` tem o mesmo prefixo de configuração — uma consulta
  O(log n) que depende da **ordem** da AVL.
- Lema de dominância: se `s` e `s'` têm a mesma configuração e `e(s) ≥ e(s')`, toda sequência
  válida a partir de `s'` é válida a partir de `s` (a energia só aparece na pré-condição `e ≥ w`)
  e termina na mesma configuração com energia ≥. Logo a poda preserva a completude, e a BFS com
  dominância continua ótima em movimentos (a primeira chegada a uma configuração tem a maior
  energia possível).
- Por que a energia **precisa** estar na chave (ou na dominância): se a chave omitisse a energia,
  a DFS poderia marcar uma configuração vista com pouca energia e depois descartar a mesma
  configuração alcançada com mais energia, perdendo uma rota viável. Teste T-F4-06.
- Teste de propriedade (T-F4-11): 400 mapas aleatórios, um `Random(12345)` para os 400, gerados
  só com `random()` e listas ordenadas (DEC-21):

  ```text
  mapa_aleatorio(rng):                       # u = rng.random; ri(a,b) = a + piso(u()*(b-a+1))
      n <- ri(5, 9); V <- as n primeiras letras (A, B, …)
      arestas <- []                          # pares ordenados (menor, maior), sem repetição
      para j de 1 até n-1: acrescentar (V[piso(u()*j)], V[j]) se nova       # árvore geradora
      repetir ri(1, n) vezes: x <- V[piso(u()*n)]; y <- V[piso(u()*n)]
                              acrescentar (x, y) se x ≠ y e nova
      ordenar arestas
      meio <- V[1..n-2]; pistas <- {}
      para p em (AUT, SEQ): se u() < 0,8: pistas[meio[piso(u()*|meio|)]] <- p   # SEQ pode sobrescrever AUT
      req <- {}; se AUT é valor de pistas: req[V[n-1]] <- AUT
      outros <- vértices de meio sem pista, em ordem
      se SEQ é valor de pistas e outros ≠ [] e u() < 0,7: req[outros[piso(u()*|outros|)]] <- SEQ
      se outros ≠ [] e u() < 0,5: porta PAINEL em arestas[piso(u()*|arestas|)]
                                  mecanismo PAINEL em V[piso(u()*n)]
      devolver cenário(V, arestas, início V[0], destino V[n-1], pistas, req, portas, mecanismo,
                       E0 = ri(2, 10))
  ```

  **[oráculo]** BFS e DFS, exatas e com dominância, concordam sobre existir solução; a BFS com
  dominância mantém o comprimento mínimo (conferido contra força bruta em 245 mapas, os solúveis
  com E0 ≤ 8); toda rota passa no replay; a DFS iterativa repete a ordem e a rota da recursiva;
  dos 313 mapas solúveis, a DFS com chave sem energia perde a solução em 11.
- O feedback manual "JÁ EXPLORADO" usa a dominância sobre os estados da partida atual (DEC-04).
  Com a chave exata ele nunca dispararia: a energia cai a cada movimento, então o estado completo
  não se repete sem desfazer (no mapa da análise anterior, a partida A-C-E-B-D-B-D-B tem 0
  repetições exatas e 2 configurações dominadas).

### 8.3 O estado que parece igual (§8.2, p. 9)

| Par | Mesma chave? | Por quê [oráculo] |
|---|---|---|
| S1: `(E,{SEQ},e2)` × `(E,{AUT,SEQ},e2)` | Não | sucessores `[C]` × `[C, F]` |
| S2: `(H,∅,L={PAINEL@BD},e1)` × `(H,{AUT},L={AUT@DF,AUT@FH,PAINEL@BD},e1)` | Não | `[A]` × `[A, F]` |
| S2: `(A,∅,L=∅,e6)` × `(A,∅,L={PAINEL@BD},e6)` | Não | só o segundo atravessa B–D depois |
| S1: `(D,{AUT},e4)` via A–B–D × via A–C–D | **Sim** | caminho não entra na chave; o 2º é duplicado |
| `{AUT,SEQ}` coletadas em ordens diferentes, mesma posição e energia | **Sim** | conjunto → máscara |
| S2: `(C,{SEQ},e3)` × `(C,{SEQ},e5)` (via A-B-A-C-E-C e A-C-E-C) | Não (mas o 2º domina o 1º) | energia limita ações futuras |

### 8.4 Jogabilidade (DEC-12)

- **Parte A — "O estado que parece igual"** (`fase4_quiz.json`): para cada par, o jogador responde
  *mesma* ou *diferente* e, nos pares do enunciado, **qual dos dois permite entrar em F** (pergunta
  da análise anterior); o jogo calcula as chaves, mostra os movimentos válidos de cada estado e
  explica.
- **Parte B — "O cofre se reorganiza"**: o jogo insere na AVL, uma a uma, as chaves de uma
  sequência (as 4 sequências de 3 chaves de §4.4 e as chaves da BFS de S0); a cada
  desbalanceamento mostra a árvore com `h` e `fb` e o jogador escolhe LL, RR, LR ou RL; erro
  gera explicação pelos fatores de balanceamento; repetição de chave mostra "estado já
  registrado — não será expandido".
- **Selo 4**: todos os pares da Parte A corretos e ≥ 4 rotações identificadas (uma de cada tipo),
  com tentativas ilimitadas.
- **Evidência técnica** (REQ-F4-09): desenhos antes/depois do exemplo `[10,20,30,40,50,25]`,
  buscas existente/inexistente, contagem de duplicados não expandidos no solver.

**[oráculo]** AVL alimentada pela ordem de descoberta (política exata, DEC-18):

| Execução | Chaves | Altura AVL | LL | RR | LR | RL | Rotações primitivas | Altura sem balanceamento |
|---|---|---|---|---|---|---|---|---|
| S0 / BFS | 10 | 4 | 0 | 1 | 1 | 0 | 3 | 5 |
| S1 / BFS | 17 | 5 | 1 | 4 | 1 | 0 | 7 | 7 |
| S1 / DFS | 16 | 5 | 2 | 2 | 0 | 3 | 10 | 6 |
| S2 / BFS | 55 | 7 | 8 | 3 | 7 | 6 | 37 | 13 |
| S2 / DFS | 37 | 6 | 4 | 5 | 1 | 6 | 23 | 9 |
| S3 / BFS | 1 444 | 13 | 474 | 66 | 161 | 104 | 1 070 | 26 |
| S3 / DFS | 985 | 12 | 49 | 247 | 104 | 119 | 742 | 24 |

(Esses números dependem da codificação exata da chave e da ordem de descoberta.)

## 9. Progresso, selos e histórico global

| Selo | Condição verificável |
|---|---|
| 1 Arquivo | vetor na ordem de auditoria e conservado (§5.3) |
| 2 Custódia | `lista = T`, fila e pilha vazias (§6.1) |
| 3 Rota | chegar a F em S2 no modo manual (a validação refaz a rota com as regras) |
| 4 Estados | §8.4 |
| 5 Auditoria | relatório de encerramento "consistente" (§10.5) |

Fases 1–4 em qualquer ordem. A **Fase 5 só abre com os selos 1–4** (DEC-02/DEC-15, da análise
anterior): a mensagem de abertura do §9 ("Todos os selos foram recuperados") passa a ser
verdadeira para os selos das fases anteriores e é exibida como "Os quatro selos das fases
anteriores foram recuperados". Sem eles, o menu lista os faltantes. `Resolver` roda o solver em
qualquer cenário sem exigir selos. Cofre de Verificação: abre se e somente se os cinco selos estão
presentes; senão lista os faltantes. Reiniciar uma fase não apaga selos de outras. O log global
registra `(fase, ação, resultado, instante)`; o progresso pode ser salvo e carregado de arquivo.

## 10. Fase 5 — A Auditoria Final

### 10.1 Pipeline

```
lote escolhido ──ordenar (Fase 1)──▶ lote validado ──filtro DIVERGENTE──▶ E1..E6 (ordem de auditoria)
   ──regra da cadeia──▶ alvo T ──custódia (regras da Fase 2)──▶ confirmação (lote, T)
   ──locais de T──▶ cadeia do mapa S3 ──rota (regras da Fase 3) + solver──▶ relatório + Selo 5
```

### 10.2 Dados do lote (`lotes_fase5.csv`)

Lote "Verídia-Centro" (12 registros). Lote "Verídia-Norte": cópia com `VR-0107` repetido —
deve ser **recusado** na seleção ("id VR-0107 repetido") (DEC-14).

| id | zona | secao | timestamp | status | papel |
|---|---|---|---|---|---|
| VR-0107 | 01 | 011 | 17:41:30 | DIVERGENTE | E1 → local K |
| VR-0112 | 01 | 012 | 17:05:00 | DIVERGENTE | E2 → local J |
| VR-0103 | 01 | 013 | 17:20:10 | DIVERGENTE | E3 (seção fora do mapa) |
| VR-0110 | 02 | 021 | 17:20:10 | DIVERGENTE | E4 → local I |
| VR-0101 | 02 | 022 | 17:58:40 | DIVERGENTE | E5 (seção fora do mapa) |
| VR-0105 | 03 | 031 | 18:02:50 | DIVERGENTE | E6 → local L |
| VR-0109 | 01 | 011 | 17:12:00 | CONFERIDO | — |
| VR-0102 | 01 | 012 | 17:44:20 | PENDENTE | — |
| VR-0111 | 02 | 021 | 17:05:00 | CONFERIDO | — |
| VR-0104 | 03 | 031 | 17:30:30 | PENDENTE | — |
| VR-0108 | 03 | 032 | 18:10:00 | CONFERIDO | — |
| VR-0106 | 02 | 022 | 17:58:40 | PENDENTE | empate total com VR-0101 (desempate por id) |

(`opcao` omitida aqui; usar `OPC-1`…`OPC-5`.) Hospedagem das seções no mapa:
011 → K, 012 → J, 021 → I, 031 → L.

### 10.3 Regras de derivação

- **Evidências** = registros `DIVERGENTE` do lote validado, na ordem de auditoria (chave total) →
  rótulos E1…E6.
- **Cadeia** = evidências cuja seção está hospedada no mapa, ordenadas por `(timestamp, id)` com
  o Merge Sort (estável; REQ-F5-11). As demais vão para o arquivo.
- **[oráculo]** resultado: `T = [E2, E4, E1, E6]`, locais `[J, I, K, L]`, arquivadas `E3, E5` —
  o mesmo enigma da Fase 2, agora derivado dos dados. E3/E4 (17:20:10, zonas 01/02) e
  VR-0112/VR-0111 (17:05:00) repetem horário em zonas diferentes.

### 10.4 Mapa S3 (12 vértices, 19 arestas)

S2 + I Escola Aurora, J Escola Brisa, K Ginásio Cedro, L Biblioteca Duna (nomes fictícios).
Arestas novas: A–I, B–I, I–J, C–J, J–K, E–K, K–L, G–L [`SEQ`], H–L. `cadeia = [E2,E4,E1,E6]`,
`locais = {E2:J, E4:I, E1:K, E6:L}`, `requisitos_objetivo = {AUT}`, `E0 = 14`. Visitar um local
fora da vez não conta (só `cadeia[k]` avança `k`). Entrar em F com `k < 4` é permitido mas não
encerra ("cadeia incompleta: faltam E1, E6").

**[oráculo]** S3:

| Algoritmo / política | Rota | Mov. | descobertos | visitados | expandidos | duplicados |
|---|---|---|---|---|---|---|
| BFS, exata | A-C-E-C-J-I-J-K-L-G-D-F | 11 | 1 444 | 1 146 | 1 145 | 2 020 |
| DFS, exata | A-B-A-B-I-J-I-A-C-E-K-L-G-D-F | 14 | 985 | 985 | 984 | 1 238 |
| BFS, dominância | A-C-E-C-J-I-J-K-L-G-D-F | 11 | 271 | 242 | 241 | 463 |
| DFS, dominância | A-B-I-J-C-A-I-A-C-E-K-L-G-D-F | 14 | 331 | 331 | 330 | 351 |

Fronteira máxima da BFS: 320 (exata) e 47 (dominância); `prof_max` da DFS: 14. Alcançáveis com
E0 = 14: 2 074 chaves / 304 configurações. A rota A-I-J-I-J-K-L-H-A-B-D-F (11 mov.) também é
válida e mínima (usa o mecanismo). Tempo de cada busca < 0,1 s no oráculo. A cadeia é a "condição
adicional" do §9.1: ela multiplica o espaço por até `|cadeia|+1` e é o que a discussão de
REQ-F5-06 deve medir.

### 10.5 Relatório de encerramento

Checklist de consistência (cada item com ✓/✗ e motivo): lote aceito (sem id repetido);
lote na ordem de auditoria e conservado; evidências derivadas = 6; cadeia derivada pela regra;
confirmação de custódia **emitida pela própria sessão** da Fase 5, com o id do lote, as evidências
e o alvo conferidos (A); lista de custódia = cadeia; rota validada pelo replay das regras (passa
por D antes de F; G só com `SEQ`; locais da cadeia na ordem; energia ≥ 0). Métricas: rota,
energia gasta, estados descobertos/visitados/expandidos, tempo, altura da AVL, rotações.
Comparação BFS × DFS em S2 e S3 (REQ-F5-05), tabela ordenada por `expandidos` com Merge Sort.
**Consistente** ⇔ todos os itens ✓ → Selo 5. Trocar o id do lote, tirar uma evidência da
custódia ou alterar um movimento da rota faz o item correspondente falhar e deixa o selo 5
pendente, mesmo com o resto correto (T-F5-11…13).

## 11. Interface e relatórios

### 11.1 Menu (RF01)

`1 Jogar` (fases 1–4 livres; fase 5 após os selos 1–4; selos visíveis) · `2 Resolver` (cenário
S0/S1/S2/S3 ou custódia; BFS/DFS; política exata/dominância; mostrar árvore) · `3 Instruções`
(regras por fase, geradas dos mesmos textos de recusa) · `4 Resultados` (execuções ordenadas,
benchmarks, comparação BFS×DFS, relatório final, uso de IAG) · `0 Sair`.

### 11.2 Telas por fase

Cabeçalho comum: fase, selos `[1✓][2 ][3 ][4 ][5 ]`, comandos (`desfazer`, `reiniciar`,
`estado`, `ajuda`, `voltar`). Mapa: desenho ASCII fixo do cenário + posição, pistas, portas
liberadas, energia em barra, trilha (`A → C → E`), e a lista de saídas com situação
("D (porta PAINEL fechada)"). Toda recusa diz a regra violada. A interface web mostra as mesmas
informações (§11.4–11.6).

### 11.3 Uso de IAG (RF12)

`docs/uso_iag.md` com a tabela do §14.4 do enunciado (p. 17; ≥ 5 interações); a opção
*Resultados → Uso de IAG* exibe o arquivo (DEC-07). Primeiras entradas, a completar pela equipe
com "alterações feitas" e "como foi validado": (1) Codex, 06/12/2026 — análise anterior
(`contexto-urna/`); (2) Claude Code, 06/12/2026 — análise independente, confronto e esta síntese
(`outputs/contexto-final/`).

### 11.4 Interface web local (DEC-24)

**Execução.** `python3 -m urna_logica` sobe o servidor em `127.0.0.1`, na porta 8765 (se ocupada,
nas seguintes, até 8775), abre o navegador com `webbrowser` e escreve no terminal o endereço e
"Ctrl+C para sair". `--sem-navegador` só sobe o servidor; `--porta N` fixa a porta; `--texto` abre
a interface textual (§11.1–11.2); `resolver <cenário> <algoritmo>` imprime a busca no terminal
(`tasks.md` §1). Nada é instalado e nada vem da internet.

**Servidor** (`interface/web/servidor.py`): `http.server.ThreadingHTTPServer` ligado só a
`127.0.0.1`, servindo `static/` e a API. Toda resposta traz
`Content-Security-Policy: default-src 'self'; base-uri 'none'; frame-ancestors 'none'` e
`X-Content-Type-Options: nosniff`; a API traz também `Cache-Control: no-store`. Com essa política
não há `<script>` nem `<style>` embutidos nem atributo `style` no HTML: estilos ficam em `css/` e
scripts em módulos de `js/`; o JavaScript pode mudar `elemento.style` propriedade a propriedade e
usar a Web Animations API (`setAttribute('style', …)` é bloqueado). Erros, todos com
corpo `{"ok": false, "motivo": "..."}`: `Host` diferente de `127.0.0.1:<porta>` ou
`localhost:<porta>` → 403; `POST` sem `Content-Type: application/json` → 415; JSON malformado →
400; rota desconhecida ou caminho fora de `static/` → 404; método errado → 405.

**Estado.** Um jogador por processo: as `SessaoManual` das fases e o `Progresso` ficam na memória
do servidor, como na interface textual. O navegador guarda só o que está na tela.

**API** (`interface/web/api.py`; JSON nos dois sentidos; só chama `dominio`):

| Rota | Corpo | Resposta, além de `ok` e `motivo` |
|---|---|---|
| `GET /api/estado` | | `selos`, `fase5_liberada`, `cofre_aberto`, fases em andamento |
| `POST /api/fase/<n>/iniciar` | `{"cenario": "s1"}` na Fase 3; `{}` nas outras | `estado`, `saidas`, `selos` |
| `POST /api/fase/<n>/acao` | `{"acao": {"tipo": "MOVER", "destino": "B"}}` | `resultado`, `aviso`, `estado`, `saidas`, `eventos`, `selos` |
| `POST /api/fase/<n>/desfazer` | `{}` | as mesmas de `acao` |
| `POST /api/fase/<n>/reiniciar` | `{}` | `estado`, `saidas`, `selos` |
| `POST /api/resolver` | `cenario` (`s0` a `s3` ou `custodia`), `algoritmo`, `politica`, `eventos` | `sucesso`, `rota`, `metricas`, `ordem_visita`, `arvore`, `eventos` |
| `POST /api/ordenar` | `algoritmo`, `criterio`, `seed`, `n` (opcional), `eventos` | `vetor`, `contadores`, `primeiro_erro`, `eventos` |
| `GET /api/instrucoes/<n>` | | textos da fase, montados dos textos de recusa |
| `GET /api/resultados` | | execuções, comparação de algoritmos, BFS × DFS, relatório final, uso de IAG |
| `POST /api/progresso/salvar` e `/api/progresso/carregar` | `{"nome": "demo"}` | `selos` |
| `POST /api/sair` | `{}` | encerra o servidor depois de responder |

- Recusa do domínio não é erro HTTP: volta 200 com `ok: false`, `resultado` `BLOQUEADO` e o mesmo
  `motivo` da interface textual; estado e histórico ficam intactos (§1, P2).
- `resultado` é `ACEITO`, `BLOQUEADO` ou `OBJETIVO`; `aviso` traz "JÁ EXPLORADO" quando a
  dominância avisa (DEC-04).
- `saidas` lista as ações candidatas com `ok` e `motivo`, calculados por `validar` (a lista de
  saídas da §11.2). A tela não calcula saída nenhuma.
- `nome` do progresso: só letras minúsculas, algarismos e hífen, até 32 caracteres; o arquivo vai
  para `progresso/<nome>.json` na pasta de trabalho. Outro nome é recusado.
- `n` em `/api/ordenar` usa `gerar_registros(n, seed)`; sem `n`, valem os 12 registros da Fase 1.
  Eventos de ordenação só com até 16 registros.

### 11.5 Eventos para animação (DEC-25)

Algoritmos, estruturas e fases aceitam um observador opcional `ao_evento` (uma função; padrão
`None`). Sem observador nada é registrado; com ele, contadores, rotas e resultados são idênticos
(T-WEB-02). `estruturas/` continua sem importar nada do projeto: o observador é só um parâmetro.
Cada evento é um dicionário com `t` (o tipo) e os campos abaixo; `interface/web/eventos.py` só o
converte para JSON (tuplas viram listas).

| Origem | Eventos: `t` e campos | Invariante conferido em teste |
|---|---|---|
| Ordenação (§5.4) | `comparar {a, b}` e `mover {de, para}`, com posições `"v[3]"`, `"aux[0]"`, `"tmp"` ou `"pivo"` | nº de `comparar` = C e nº de `mover` = M; refazer os `mover` sobre o vetor inicial dá o vetor final (T-WEB-02) |
| Custódia (§6) | `transferir {item, de, para, frente}`, com `frente` verdadeiro só no `devolver_frente` do desfazer | refazer as transferências sobre o estado inicial dá o `estado` da resposta (T-WEB-06) |
| Busca (§7.5 a §7.7) | `descobrir {no, pai, acao, chave, profundidade}`, `visitar {no}`, `expandir {no}`, `duplicado {chave, de}`, `objetivo {no}` | contagem de cada tipo = descobertos, visitados, expandidos, duplicados; ordem dos `visitar` = `ordem_visita`; os `pai` reconstroem `arvore` (T-WEB-03) |
| AVL (§4.4) | `inserir {chave, caminho}`, `repetida {chave}`, `desbalanceado {no, fb}`, `rotacao {caso, no}`, `arvore {nos}` (retrato com `h` e `fb` depois de cada inserção) | `rotacao` por caso = `rotacoes`; primitivas = LL + RR + 2 × (LR + RL) (T-WEB-04) |
| Mapa jogado (§7.3) | `andar {de, para, energia}`, `pista {id}`, `porta {id}`, `mecanismo {id}` | refazer os eventos sobre o estado anterior dá o `estado` da resposta (T-WEB-01) |
| Progresso (§9) | `selo {i}`, `cofre {aberto}` | `selos` da resposta (T-WEB-07, T-WEB-08) |

A tela anima os eventos e, no fim, desenha o `estado` da resposta. Se a animação e o estado
discordarem, vale o estado, e a discordância é defeito (T-WEB-12). Eventos de ordenação só com até
16 registros (o jogo usa 12). A busca manda todos: S3 com BFS exata passa de 5 mil eventos, e a
tela agrupa passos (`identidade-visual.md`, seção 8).

### 11.6 Experiência e identidade (DEC-26, DEC-27)

Tokens, tipografia, componentes, movimento, ícones e o que cada tela mostra estão em
`identidade-visual.md`. O código respeita três regras: (1) a animação reproduz eventos e termina
no estado da API, e "pular para o fim" e o movimento reduzido dão a mesma tela; (2) o azul só marca
o algoritmo trabalhando, e a cor nunca é a única pista; (3) rotas reproduzíveis
(`#/fase/3?cenario=s1&jogadas=B,D`) pedem as jogadas à API, para a demonstração e as capturas.
A visualização animada da fila, da pilha, da lista, da AVL e da árvore de busca é o bônus do
§18 (p. 19) adotado pela DEC-27. Entra depois de o núcleo passar nos testes: interface sofisticada
não compensa algoritmo errado (§17, p. 19).

## 12. Complexidade

| Operação | Custo | Observação |
|---|---|---|
| Fila/Pilha (cada operação) | O(1) | encadeadas |
| Lista: extremidades / busca / posição i | O(1) / O(n) / O(i) | dupla com sentinelas |
| AVL: buscar, inserir, teto | O(h) = O(log n) | `h ≤ 1,44·log₂(n+2)` |
| Bubble | O(n²) pior/médio; O(n) melhor (com parada) | estável |
| Merge | Θ(n log n); memória Θ(n) | estável |
| Quick 3 vias | O(n log n) esperado; O(n²) pior; Θ(n) com todas as chaves iguais | instável; pilha O(log n) |
| Comparação com chave composta | O(c), c = nº de campos (≤ 4) | constante |
| BFS/DFS no mapa puro | O(V + E) | lista de adjacência |
| BFS/DFS no espaço de estados | O((nS + nT) · log nS) | nS = estados alcançáveis, nT ≤ nS · grau máx. (transições); o fator log vem da AVL |
| Geração de sucessores | O(grau · nº de portas na aresta) | portas por aresta ≤ 1 nos cenários |
| Reconstrução da rota | O(comprimento) | `inserir_inicio` |
| Desfazer: mapa / Fase 2 | O(1) / O(1) | estado anterior / operação inversa nas extremidades |

`|S| ≤ |V| · 2^p · 2^d · (m+1) · (E0+1)` (p pistas, d portas, m evidências na cadeia). Cada
pista ou porta independente pode dobrar o espaço; a energia o multiplica por até `E0+1`; a cadeia
por `m+1`. Na BFS com dominância cada configuração entra no máximo uma vez (a primeira chegada
tem a maior energia), o que remove o fator da energia: S3 tem 2 074 chaves alcançáveis e 304
configurações. Na DFS com dominância uma configuração pode reentrar com energia maior (S3: 331
descobertos), mas nunca duas vezes com a mesma energia.

## 13. Alternativas consideradas

| Decisão | Escolhida | Alternativa | O que se ganha | O que se perde |
|---|---|---|---|---|
| Direção do grafo | não dirigido | dirigido (análise anterior) | voltar atrás para buscar pistas; ciclos dão sentido ao controle de visitados; um erro não fecha o jogo | menos controle do projetista sobre a rota |
| Representação | lista de adjacência | matriz | O(V+E) e vizinhos O(grau) | teste de aresta O(1) da matriz (irrelevante com graus pequenos) |
| Portas | por pista + 1 mecanismo | derivadas só das pistas (análise anterior) | `portas_liberadas` vira informação própria do estado (§2.2 "ou ativar um mecanismo") | uma regra a mais para explicar |
| Chave | com energia (+ dominância opcional) | sem energia | completude da DFS com orçamento | mais estados na política exata |
| Visitados | AVL | tabela de dispersão | ordem, `teto`, exigência do curso | O(1) esperado |
| Teste de objetivo na BFS | ao retirar (DEC-18) | na descoberta (análise independente) | mesma noção de visita na BFS e na DFS; sem caso especial | descobre parte do último nível (S1: 17 contra 11) |
| Desfazer na Fase 2 | operação inversa | estado anterior (análise independente) | remoção na lista e na pilha dentro da Fase 2 (§10) | código de reversão por ação e `devolver_frente` |
| Desfazer no mapa | estado anterior | operação inversa | corretude por construção | O(tamanho do estado) por ação (5 inteiros) |
| Guardar na Fase 2 | qualquer evidência, capacidade 3 | só evidência pendente no alvo (análise anterior) | o jogador decide o que guardar; armadilha E3 sobre E1 além das de ordem LIFO | mais estados sem saída (18 de 32, contra 5 de 19) |
| Quick Sort | 3 vias + pivô central | mediana de três (análise independente); pivô aleatório com seed (CLRS §7.3; M&R cap. 1) | código igual ao do livro do curso; menos movimentações; sem o caso ruim da entrada já ordenada | de 5 % a 9 % mais comparações que a mediana de três em entradas embaralhadas; pior caso Θ(n²) em entradas construídas contra o pivô central |
| Movimentação | toda atribuição de registro (troca = 3) | só escritas no vetor (troca = 2; análise anterior) | convenção de Ziviani, citável | números maiores que a convenção de escritas |
| Custódia | prefixo do alvo, só no fim | trecho contínuo crescendo pelas duas pontas | regra fácil de explicar | usa só uma ponta da lista na Fase 2 |
| Integração da Fase 5 | cadeia de custódia vira restrição do mapa (`k` no estado) | validar custódia e rota em separado (análise anterior) | a rota depende dos dados do lote; mede o efeito de uma condição extra no espaço | estado maior (S3: 2 074 chaves) |
| Custo | unitário | pesos por aresta | BFS = menor energia, fácil de explicar | sem comparação de custo no jogo (fica em teste) |
| Interface | web local (servidor da biblioteca padrão e páginas estáticas), com a textual mantida | só texto; Tkinter; regras reescritas em JavaScript | estruturas animadas (bônus do §18), demonstração no projetor, a mesma regra para texto, web e solver | um servidor local e uma API para testar |

## 14. Riscos e limitações

1. Os números [oráculo] dependem de detalhes fixados aqui (ordem de vizinhos, teste de objetivo
   ao retirar, codificação da chave, contagem de métricas e de movimentações). Implementação
   diferente pode estar certa e dar números diferentes: comparar primeiro as **rotas** e os
   conjuntos alcançáveis, depois as contagens.
2. A ordem embaralhada da §5.2 vale para CPython (Mersenne Twister); em outra linguagem, gerar a
   tabela esperada de novo com a mesma rotina.
3. Sortear a partir de `set` ou `dict` não ordenado muda o resultado a cada processo (semente de
   hash do Python). O teste de propriedades desta análise passou de 307 para 315 mapas solúveis
   entre duas execuções antes da correção (DEC-21).
4. DFS com política exata produz rotas com idas e voltas (A-B-A-B…); é comportamento correto e
   deve ser explicado na demonstração, não "corrigido".
5. O espaço de estados cresce exponencialmente com pistas e portas independentes; mapas
   procedurais grandes (bônus) precisam de limite de tempo/estados no solver.
6. A Fase 5 é a mais longa para jogar e exige os selos 1–4; para a apresentação em sala, salvar o
   progresso de uma partida real antes e carregá-lo na hora (não é atalho: os selos vêm do jogo).
7. A interface web pode consumir o tempo do núcleo. Por isso ela só anima o que o domínio já faz
   (DEC-25), entra depois de o núcleo passar nos testes (DEC-27) e começa com dados de exemplo no
   formato da API (T16). Execuções grandes, como S3, geram milhares de eventos: a tela agrupa
   passos e oferece "pular para o fim".

## 15. Referências

Situação conferida no sumário oficial ou em material do autor (detalhes em `comparacao.md` §6).
Os números de CLRS e G&T vêm dos sumários das edições em inglês; as traduções (GEN LTC 2024 e
Bookman 2013) costumam manter a numeração, mas não foram conferidas.

| Obra | Onde (situação) | Uso nesta síntese |
|---|---|---|
| CLRS, 4ª ed. | §2.1 Insertion sort e §2.3 Merge (confirmados); Problema 2-2 bubblesort (não confirmado; numeração da 3ª ed.); cap. 5, RANDOMLY-PERMUTE (capítulo confirmado; seção não); cap. 7 e §7.3 (confirmados); §8.2–8.3 counting e radix sort (confirmados); §10.1 pilhas e filas, §10.2 listas ligadas (confirmados); cap. 12 (confirmado); Problema 13-3 AVL (problema do cap. 13 confirmado; título não visto); §20.1–20.3 representação, BFS, DFS (confirmados; número do teorema de corretude da BFS não confirmado, por isso só "§20.2"); cap. 22, §22.3 Dijkstra (confirmados) | invariantes, ordenação, estabilidade, BFS/DFS, caminhos com pesos |
| G&T, 5ª ed. | §3.2–3.3 listas simples e duplas, §3.5 recursão, cap. 5 (§5.1–5.3 pilhas, filas, deques), §10.1–10.2 árvores de busca e AVL, §11.1 Merge-Sort, §11.2 Quick-Sort, §11.3 limite inferior e ordenação linear, §13.2–13.3 estruturas de grafo e travessias (seções confirmadas; títulos de capítulo do registro consultado divergem) | implementação orientada a objetos |
| K&T | §3.2–3.3 BFS/DFS com fila e pilha; §4.4 caminhos mínimos; §5.1 Mergesort; §13.5 Quicksort aleatório (confirmados) | corretude e custo de travessias |
| M&R | cap. 1: RandQS e Teorema 1.1 (esperança de comparações ≤ 2nHₙ); §1.2 Las Vegas × Monte Carlo (confirmados); cap. 8: treaps e skip lists como alternativas de dicionário (confirmados). O livro não tem seção sobre geradores pseudoaleatórios: a semente é decisão de reprodutibilidade do projeto | pivô aleatório (alternativa) e papel da aleatoriedade |
| Ziviani | §1.3–1.4 análise; §2.1–2.4 indução, recursividade, tentativa e erro, divisão e conquista; §3.1–3.3 listas, pilhas, filas; cap. 4: C(n) e M(n) no início de §4.1, "método estável" na introdução, §4.1.1 Seleção com M(n) = 3(n − 1), §4.1.4 Quicksort com pivô `v[(i+j)/2]` e mediana de três como melhoria; §5.3.1–5.3.2 árvores sem balanceamento e SBB; §7.2–7.4 TAD grafo, DFS, BFS; §7.8 caminhos mais curtos (confirmados nos slides do autor da edição Java/C++). Ziviani **não** trata Mergesort nem Bolha em §4.1 (só intercalação externa em §4.2) **nem** AVL | métricas de ordenação, convenção de movimentações, pivô, TADs em português |
