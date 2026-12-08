# Comparação das análises — EP Urna Lógica

> Registro do confronto entre a **análise anterior** (A), em
> `contexto-urna/`, e a **análise
> independente** (I), em `outputs/analise-independente/`, e de como cada diferença entrou na síntese
> (`requirements.md`, `design.md`, `tasks.md` desta pasta). Origem das decisões: (A), (I) ou (S),
> nova na síntese. Números marcados [oráculo] foram obtidos por enumeração.

## 1. Método

1. **Análise cega primeiro.** A análise I foi escrita só com o enunciado (`EP/EP Urna Lógica.pdf`)
   e as referências bibliográficas, salva e conferida antes de abrir A. Ao congelar, foram
   registrados os hashes SHA-256 dos três arquivos; eles não mudaram desde então:
   `requirements.md` 5ad15d42…e43a, `design.md` d87fbd16…7ef9, `tasks.md` 4749626b…f3be.
2. **Análise anterior intacta.** Os três arquivos de A foram lidos só depois disso e não foram
   alterados. A cópia em `contexto-urna/`, na raiz do projeto, é idêntica byte a byte à da pasta
   do Codex (mesmos hashes: `requirements.md` f9da9fe4…b4e3, `design.md` 0def6c4c…0aa4,
   `tasks.md` 72ffd360…5b59).
3. **Duas comparações.** Por requisito (o que cada análise cobre do PDF, §3) e por decisão (onde
   as duas resolvem o mesmo problema de modos diferentes, §4).
4. **Critério de desempate.** Obrigação se resolve pelo PDF (seção e página). Divergência de
   projeto se resolve pela consequência num caso concreto: um traço jogado à mão ou a enumeração
   completa dos estados. Só depois pesam cobertura, corretude, simplicidade e clareza.
5. **Ferramentas.** Dois oráculos em Python escritos para esta comparação, guardados em
   `outputs/oraculo/` (ver o `README.md` de lá): um com as regras de I e da síntese (`mapa.py` e
   `mapa_final.py`; grafo não dirigido, portas por pista e mecanismo, cadeia) e outro que reproduz
   as regras de A (`previa.py`; grafo dirigido, ordem de vizinhos declarada, portas derivadas das
   pistas). As afirmações de A foram conferidas no oráculo de A, e as decisões de I e da síntese
   no oráculo da síntese.
6. **Limites.** Nada do EP foi implementado; não há tempos medidos. As citações de livros foram
   conferidas em sumários e material do autor, não no texto completo das traduções (§7).

## 2. O que cada análise trouxe

| Aspecto | Análise anterior (A) | Análise independente (I) |
|---|---|---|
| Tamanho | compacta (55 + 118 + 94 linhas) | detalhada (219 + 764 + 262 linhas) |
| Pontos fortes | motor único manual/solver; chave completa; marcação na descoberta; **BFS com teste ao retirar**; rotações contadas como primitivas; **desfazer da custódia por operação inversa com devolução à frente da fila**; **trava da Fase 5 pelos selos 1–4**; confirmação de custódia emitida pela sessão e casos de inconsistência no relatório final; **mapa mínimo** e **diamante**; controles negativos; métricas com "visitados"; primeira entrada de IAG | rastreabilidade por IDs com seção e página; porta por mecanismo; dominância (com `teto` da AVL); cenários S1/S2/S3 com números de referência; dados e enigma da Fase 1 com estabilidade; regras da Fase 2 com capacidade e enumeração do espaço; teste de propriedades em 400 mapas; contraexemplo da chave sem energia; Fase 5 com a cadeia derivada dos dados e `k` no estado |
| Pontos fracos | grafo dirigido faz do mapa-base uma armadilha sem volta; portas derivadas das pistas tornam `portas_liberadas` redundante; aviso "já explorado" por chave exata nunca dispara; números da aplicação deixados para depois | erros corrigidos na §5 (teste da BFS, desfazer da Fase 2, Fase 5 sempre disponível, pivô, contagem de movimentações, reprodutibilidade, citações) |

## 3. Comparação por requisito

| Requisito do PDF | A | I | Síntese |
|---|---|---|---|
| Menu, reinício, instruções, resultados (§3, RF01–RF02) | descreve | descreve com IDs | I + trava da Fase 5 de A (DEC-15) |
| Desfazer com pilha (§3, p. 3; §6.4, p. 7) | operação inversa na custódia; estado anterior no mapa | estado anterior (Memento) em todas as fases | A na Fase 2, I no mapa e na Fase 4 (DEC-05) |
| Selos e Fase 5 (§2.1–2.2, p. 3; §9, p. 10) | 4 selos liberam a Fase 5 | Fase 5 sempre disponível | A (DEC-02, DEC-15) |
| Fase 1: registro, embaralhamento, três ordenações, enigma (§5, p. 4–5) | regras e casos VR1…VR5 | dados curados, enigma com passadas estáveis, números de referência | I + casos de A (T-ORD-11) |
| Métricas de ordenação (§5.2, p. 5; §15.1, p. 18) | escritas em vetor (troca = 2) | "posição de vetor" com troca = 3 (inconsistente) | convenção de Ziviani, troca = 3 (DEC-19) |
| Fase 2: fila, pilha, lista, regras, enigma (§6, p. 6–7) | traço de referência, `Confirmar`, guardar só pendente | regras com capacidade 3, vitória automática, enumeração | regras de I, desfazer de A, casos de teste de A (T-F2-03, T-F2-10) |
| Lista ligada com remoção (§6.2, p. 6; §10, p. 11) | remoção no desfazer | remoção só fora da Fase 2 | atendida na Fase 2 pelo desfazer de A |
| Fase 3: grafo, estado, BFS, DFS, regras (§7, p. 7–9) | dirigido, mapas base e ampliado | não dirigido, S1/S2 | I + S0 de A (DEC-09, DEC-23) |
| Arquivo Oeste (§7.5, p. 9) | vértice O exige sequência | vértice G exige `SEQ` | mesma leitura (DEC-01) |
| Fase 4: AVL e enigma (§8, p. 9–10) | duas configurações em B e duplicata | quiz de pares e identificação de rotações | I + pergunta de A (DEC-12) |
| Fase 5: lote, custódia, rota, relatório (§9, p. 10–11) | validações separadas e checagens de inconsistência | cadeia derivada dos dados vira restrição do mapa | I + checagens de A (T-F5-11…13) |
| Testes mínimos (§15, p. 17–18) | casos manuais e controles negativos | catálogo com IDs e resultados esperados | catálogo de I com os casos de A |
| Métricas de busca (§15.1, p. 18) | descobertos, visitados, expandidos, duplicatas, pico | descobertos, expandidos, duplicados, pico | união (DEC-11) |
| IAG (§14.4, p. 17) | primeira entrada (Codex) | formato e exibição em Resultados | as duas entradas (DEC-07) |

## 4. Comparação por decisão, com o caso que decidiu

| # | Decisão | A | I | Caso concreto e resultado | Síntese |
|---|---|---|---|---|---|
| 1 | Direção do grafo | dirigido | não dirigido | No mapa-base de A, depois de A→B não há como chegar a E (pista de sequência), logo nem a O nem a F: F fica inalcançável com E0 = 8, 20 ou 50 [oráculo]. O PDF usa a notação A–B (§7.1, p. 7). | não dirigido (I), DEC-09 |
| 2 | Portas | derivadas das pistas | pista + um mecanismo | §2.2 (p. 3): porta liberada "após coletar uma pista ou ativar um mecanismo". Com portas derivadas, `portas_liberadas` é função das pistas e não acrescenta informação à chave (A reconhece isso). Em S2, `(A,∅,L=∅,e6)` e `(A,∅,L={PAINEL@BD},e6)` só diferem pela porta. | mecanismo (I), DEC-03 |
| 3 | Aviso "já explorado" | estado completo repetido | dominância | A energia cai a cada movimento: sem desfazer, o estado completo não se repete. Na partida A-C-E-B-D-B-D-B do mapa-base de A: 0 repetições exatas, 2 configurações dominadas [oráculo]. | dominância (I), DEC-04 |
| 4 | Teste de objetivo da BFS | ao retirar | na descoberta | RF07 pede "ordem de visita" e RF10 "estados visitados"; testando ao retirar, visitar é o mesmo evento na BFS e na DFS. A rota não muda (a fila retira na ordem em que descobre): igual em S1, S2, S3 e nos 400 mapas aleatórios. Custo: S1 descobre 17 e visita 11 (antes, 11 descobertos); S3 1 444 e 1 146. | ao retirar (A), DEC-18 |
| 5 | Marcação e chave | descoberta; chave completa | descoberta; chave completa + `k` | iguais na essência; `k` (progresso na cadeia) é necessário para a integração da Fase 5 adotada (linha 17). | I |
| 6 | Progressão | selos 1–4 liberam a Fase 5 | Fase 5 sempre disponível | §9 (p. 10) abre a fase com "Todos os selos foram recuperados", frase falsa se a fase abrir sem eles. | trava (A), DEC-02/15 |
| 7 | Desfazer na Fase 2 | operação inversa, devolve à frente da fila | estado anterior | §6.2 (p. 6) e a tabela do §10 (p. 11) pedem remoção na lista ligada da Fase 2; restaurando o estado anterior, a lista nunca remove. Com a operação inversa: os 40 pares (estado, ação) dos 32 estados alcançáveis voltam exatamente ao estado anterior, e uma partida com dois desfazer faz 2 remoções na lista [oráculo]. | operação inversa (A), DEC-05 |
| 8 | Desfazer no mapa | estado anterior | estado anterior | iguais. | estado anterior |
| 9 | O que se pode guardar na pilha | só evidência pendente no alvo | qualquer, capacidade 3 | Regras de A: 19 estados alcançáveis, 5 sem saída; regras de I: 32 e 18; as duas têm solução mínima de 7 ações e 2 soluções mínimas [oráculo]. O PDF deixa a regra ao projeto (§6.3, p. 6). As duas mostram armadilhas LIFO; a de I também deixa o jogador enterrar E1 sob E3 e decide o que guardar. | I |
| 10 | Fim da Fase 2 | comando `Confirmar` | vitória automática | O PDF não pede confirmação. A confirmação de A volta como **registro** emitido pela sessão ao vencer, usado na Fase 5. | vitória automática (I) + registro de confirmação (A) |
| 11 | Contagem de movimentações | escrita em célula de vetor; troca = 2 | troca = 3, definida como "posição de vetor" | A definição de I não produzia troca = 3. Ziviani (cap. 4) conta a temporária: Seleção com M(n) = 3(n − 1). | toda atribuição de registro, troca = 3 (DEC-19) |
| 12 | Pivô do Quick Sort | central, 3 vias | mediana de três, 3 vias | Ziviani §4.1.4 usa `v[(i+j)/2]` e cita a mediana de três como melhoria. No oráculo, em entradas embaralhadas a mediana de três de I fez menos comparações e mais movimentações: permutações de 1 000 e 5 000 chaves distintas, −5 % de comparações; 5 000 registros do jogo com a chave de auditoria, 67 102 contra 73 661 comparações e 171 948 contra 156 307 movimentações; com a chave `zona`, empate. Em entrada já ordenada (n = 1 000) ela fez 21 371 comparações contra 9 375: a partição de três vias deixa o menor elemento do trecho direito no fim, e a mediana de três passa a escolher o segundo menor como pivô. Venceu o pivô central pela fidelidade ao livro do curso, pelo código mais simples e pela ausência desse caso ruim; a diferença em entradas embaralhadas é pequena. As duas versões são instáveis: as passadas LSD com Quick falham em 200 de 200 sementes. | central (A), DEC-20 |
| 13 | Rotações | primitivas (dupla = 2) | por caso (LL, RR, LR, RL) | não conflitam; o quiz precisa do caso, o relatório de custo precisa das primitivas. | as duas (DEC-22) |
| 14 | Métricas de busca | com "visitados" | sem "visitados" | RF10 fala em estados visitados. | união (DEC-11) |
| 15 | Primeiro mapa | micro de 4 locais | protótipo S1 | Em S1 a marcação só por vértice ainda acha A-B-D-F; no micro (S0, aqui sem direção) ela devolve "sem solução" porque a rota precisa voltar a B [oráculo]. | S0 antes de S1 (A), DEC-23 |
| 16 | Cenários de referência | base (8 locais) e ampliado (10), dirigidos | S1 (PDF), S2 (8 vértices), S3 (12, com cadeia) | Os de A dependem da direção (linha 1). | S0 + S1 + S2 + S3 |
| 17 | Integração da Fase 5 | lote, custódia e rota validados em separado | cadeia derivada do lote vira restrição do mapa (`k`) | Com a cadeia no mapa, a rota depende dos dados do lote e a condição extra do §9.1 aparece no espaço de estados (S3: 2 074 chaves). As checagens de A (id do lote, evidência removida, movimento alterado) testam o relatório. | I + checagens de A (T-F5-11…13) |
| 18 | Fase 4 jogável | duas configurações em B; "qual permite seguir a F?"; duplicata | pares "mesma chave?" + rotações | A pergunta de A cobre o enigma do §8.2 (p. 9) pelo efeito do estado; os pares de I, pela chave. | I + pergunta de A (DEC-12) |
| 19 | Merge Sort na Fase 5 | cópia das evidências por id, para exibição | ordem da cadeia por (horário, id) e tabela BFS × DFS | Em I o Merge Sort decide a cadeia, não só a exibição. | I |
| 20 | Reprodutibilidade | semente registrada | semente registrada | O teste de propriedades de I mudava de resultado entre processos (307 e 315 mapas solúveis) porque sorteava de um conjunto; `choice` também não tem sequência garantida entre versões do Python. | só `random()` e listas ordenadas (S), DEC-21 |

## 5. O que foi corrigido na análise independente e por quê

A análise I continua congelada em `outputs/analise-independente/`; as correções valem só para esta
síntese.

| # | Em I | Problema | Correção na síntese |
|---|---|---|---|
| 1 | BFS testava o objetivo na descoberta | "visitados" deixava de ser o mesmo evento na BFS e na DFS | DEC-18; T-S1-09 passa a 17/11/10/7 |
| 2 | desfazer da Fase 2 restaurava o estado anterior | a lista ligada não fazia remoção na Fase 2 | DEC-05; T-F2-06, T-F2-10…12 |
| 3 | "Fase 5 sempre disponível" | contradiz a mensagem de abertura do §9 | DEC-02/15; T-F5-14 |
| 4 | Quick com mediana de três | o livro do curso usa pivô central; a variante economiza poucas comparações em entradas embaralhadas e degrada em entrada ordenada com a partição de três vias | DEC-20; T-ORD-07 passa a 5; T-ORD-10 |
| 5 | movimentação = "atribuição a posição de vetor" com troca = 3 | a definição não gera o número; troca consigo mesma era contada | DEC-19; T-ORD-12 |
| 6 | geradores com `choice` e teste de propriedades sorteando de um conjunto | números mudavam entre processos (307 mapas solúveis e 15 falhas da DFS sem energia numa execução; 315 e 13 na seguinte) | DEC-21; gerador exato no design §5.1 e §8.2; T-F4-11 passa a 313 solúveis, 245 conferidos por força bruta e 11 falhas; T-ORD-10 passa a 10 057 × 48 469 comparações (antes 8 317 × 48 652) |
| 7 | "a partição de Lomuto em duas vias degenera" | correto, mas a frase sugeria que toda partição em duas vias degenera; a de Hoare (Ziviani) lida com repetidos | texto refeito no design §5.4 |
| 8 | Ziviani cap. 5 citado para AVL | o capítulo trata árvores sem balanceamento e SBB | design §4.4 e §15 |
| 9 | Ziviani cap. 4 citado para Merge e Bolha | §4.1 não traz Mergesort nem Bolha (só intercalação externa em §4.2) | design §15 |
| 10 | M&R citado para o papel da semente | o livro não tem seção sobre geradores pseudoaleatórios | a semente fica como decisão do projeto (design §15) |
| 11 | CLRS §5.3, número do teorema da BFS, Problema 2-2; G&T para Bubble | não confirmados nos sumários consultados | citados só no nível confirmado (cap. 5; §20.2) ou marcados como não confirmados (design §15) |
| 12 | métricas sem "visitados" e AVL sem rotações primitivas | RF10 e a contagem de A | DEC-11, DEC-22 |

## 6. Afirmações da análise anterior conferidas

Todas conferidas no oráculo com as regras de A; nenhuma divergência.

| Afirmação de A | Resultado [oráculo] |
|---|---|
| Mapa-base (E0 = 8): BFS `A → C → E → B → D → B → O → F` (7), DFS `… → O → P → F` (8) | confirmado; 2 rotas válidas |
| Ampliado (E0 = 12): BFS com 10 movimentos, DFS com 12; outra mínima via `R → O → F` | confirmado (mínimas ACEBDBOQROF e ACEBDBOQRPF) |
| Base com E0 = 6 e ampliado com E0 = 9: inalcançáveis | confirmado |
| Marcação só por posição torna o mapa-base insolúvel | confirmado |
| Recorte micro: E0 = 4 → `A → B → D → B → F`; E0 = 3 → inalcançável | confirmado (também na versão sem direção, S0) |
| Diamante: BFS A, B, C, D; DFS A, B, D, C; D descoberto uma vez, pai B | confirmado; 1 duplicado |
| Controles negativos (sem sequência, sem autenticação, sem conferência, sem energia, pista atrás da porta) | todos recusados com o motivo esperado |
| Custódia: aceitar E1 no início é recusado; traço de referência vence; guardar E1 e desfazer devolve E1 à frente | confirmado (o traço é a 2ª solução mínima, T-F2-03) |
| O PDF tem 20 páginas | confirmado |

## 7. Referências: situação de cada citação

Conferência pelos sumários oficiais das edições em inglês (CLRS 4ª ed., G&T 5ª ed., K&T, M&R) e
pelos slides do autor da edição Java/C++ de Ziviani. A numeração das traduções (GEN LTC 2024,
Bookman 2013, Cengage) não foi conferida.

| Obra | Confirmado | Corrigido | Não confirmado |
|---|---|---|---|
| CLRS | §2.1, §2.3, cap. 5 (RANDOMLY-PERMUTE), cap. 7 e §7.3, §8.2–8.3, §10.1–10.2, cap. 12, Problema 13-3 (do cap. 13), §20.1–20.3, cap. 22 e §22.3 | — | Problema 2-2 (bubblesort) na 4ª ed.; seção de RANDOMLY-PERMUTE; número do teorema de corretude da BFS (citado só "§20.2") |
| G&T | §3.2–3.3, §3.5, cap. 5 (§5.1–5.3), §10.1–10.2, §11.1–11.3, §13.2–13.3 | — | Bubble sort (citado por A e I); títulos de capítulo divergem entre registros |
| K&T | §3.2–3.3, §4.4, §5.1, §13.5 | — | — |
| M&R | cap. 1 (RandQS, Teorema 1.1), §1.2 (Las Vegas × Monte Carlo, citado por A), cap. 8 | papel da semente (não há seção) | — |
| Ziviani | §1.3–1.4, §2.1–2.4, §3.1–3.3, cap. 4 (C(n), M(n), estabilidade, §4.1.1, §4.1.4), §5.3.1–5.3.2, §7.2–7.4, §7.8 | AVL (não está no livro); Merge e Bolha (não estão em §4.1) | ano: 2006 no material e 2007 no registro do autor (nota de A) |

## 8. Testes afetados pela combinação

| Teste | Mudança | Motivo |
|---|---|---|
| T-FIL-06 | novo (`devolver_frente`) | DEC-05 |
| T-REGV-06 | novo (gerador só com `random()`) | DEC-21 |
| T-ORD-07 | Quick nas passadas LSD: posição 2 → 5 | pivô central (DEC-20) |
| T-ORD-09/10 | novas contagens (Merge, Quick, 12 registros, n = 5 000) | DEC-19, DEC-20, DEC-21 |
| T-ORD-11 | novo (casos VR de A) | A |
| T-ORD-12 | novo (contagens pequenas) | DEC-19 |
| T-F2-03 | marcado como traço de A | A |
| T-F2-04 | mensagem exata da recusa | conferência |
| T-F2-06 | desfazer por operação inversa | DEC-05 |
| T-F2-10…12 | novos (devolução à frente, enumeração, contadores) | A + DEC-05 |
| T-GRA-08 | novo (diamante dirigido de A pelo adaptador) | A |
| T-MAP-01…03 | novos (controles negativos de A) | A |
| T-S0-01…07 | novos | DEC-23 |
| T-S1-09/10/13 | visitados, novas contagens da BFS e da AVL | DEC-18, DEC-22 |
| T-S1-14 | novo (dominância em S1) | conferência |
| T-S2-06/07/11 | visitados e AVL | DEC-18, DEC-22 |
| T-F4-08 | pergunta "qual permite entrar em F?" | A (DEC-12) |
| T-F4-11 | 313/245/11; DFS iterativa; duas sementes de hash | DEC-21 |
| T-F4-12 | novo (rotações com chaves de S0) | DEC-23 |
| T-F5-04 | 1 444/1 146/1 145 e 985/985/984 (antes 1 146 descobertos e 867 expandidos) | DEC-18, DEC-11 |
| T-F5-11…14 | novos (inconsistências do relatório, trava da Fase 5) | A |
| T-F5-15 | novo (dominância em S3) | conferência |
| T-INT-01 | inclui S0 e S2 | DEC-23 |
| T-MEN-02 | novo (progresso salvo) | DEC-15 |

Ao combinar as ideias, as combinações foram conferidas juntas no oráculo: BFS com teste ao retirar
sobre o grafo não dirigido com mecanismo e cadeia (S0–S3, 400 mapas); desfazer por operação
inversa com as regras de guarda de I (40 pares); trava da Fase 5 com o progresso salvo (regra do
design §9); contagem de Ziviani com o pivô central (T-ORD-09…12).

## 9. Dúvidas que a evidência não resolve

| Dúvida | Leitura adotada | Como resolver |
|---|---|---|
| "Todos os selos" (§9, p. 10) quer dizer 4 ou 5? | 4 (os das fases anteriores), DEC-02 | perguntar à professora |
| Códigos de opção numéricos (§5.1, p. 4) ou neutros | `OPC-1`…`OPC-5`, DEC-16 | perguntar; o número de opções é o mesmo, então os sorteios não mudam |
| A professora espera solver também na Fase 2? | opcional (dica), DEC-06 | perguntar; o solver da §6.1 já está especificado |
| Desfazer também nas Fases 1, 3 e 4? | sim, com estado anterior | o PDF exige "pelo menos um tipo de ação" (§3, p. 3); não custa manter |
| Numeração de seções nas traduções | citações pelas edições em inglês | conferir nos exemplares da biblioteca |
| CLRS Problemas 2-2 e 13-3 e número do teorema da BFS na 4ª ed. | citados só no nível confirmado | conferir no livro |
| Bubble sort em G&T | não citado como fonte | conferir no livro |
| Ano da edição de Ziviani (2006 × 2007) | sem impacto no conteúdo | conferir a ficha catalográfica |
| Tempos de execução | dependem da máquina; só contagens são oráculo | medir na entrega com o ambiente registrado (design §5.6) |
