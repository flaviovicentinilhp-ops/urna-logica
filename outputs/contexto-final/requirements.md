# Requisitos — EP Urna Lógica (síntese final)

> Síntese de duas análises: a **anterior** (`contexto-urna/`,
> idêntica a `contexto-urna/` na raiz do projeto) e a **independente** (`outputs/analise-independente/`).
> Fonte única de obrigações: `EP/EP Urna Lógica.pdf` ("Prática Urna Lógica: O Enigma da Eleição de
> Verídia", 20 páginas; a página impressa coincide com a página do arquivo). Referências no formato
> **§seção, p. página**. Solução lógica e fundamentação: `design.md`. Ordem de trabalho e testes:
> `tasks.md`. O que mudou em relação a cada análise, e por quê: `comparacao.md`.
> Interface web e identidade visual, decididas pelo usuário depois da síntese (§10.2):
> `identidade-visual.md`.

## 0. Como ler este documento

| Prefixo | Significado | Peso para o implementador |
|---|---|---|
| `REQ-*` e `RF01`–`RF12` | **Exigência** do enunciado (verbos "deve", "deverá", "obrigatório", "mínimo"). | Não negociável. |
| `SUG-*` | **Sugestão** do enunciado (marcada como "sugerido", "recomendado", "pode"). | Adotada salvo justificativa. |
| `AMB-*` | **Ambiguidade** ou contradição encontrada no texto. | Resolvida por uma `DEC-*`. |
| `DEC-*` | **Decisão de projeto** da síntese ou do usuário (§10.2). | Vinculante para a implementação, revisável. |

Verificação: **T** = teste automatizado, **D** = demonstração no jogo, **R** = evidência no relatório
técnico. Origem das decisões: **(A)** análise anterior, **(I)** análise independente, **(S)** nova
na síntese (surgiu do confronto ou da conferência por enumeração), **(U)** decisão do usuário
depois da síntese (06/12/2026: interface web e identidade visual, §10.2).

---

## 1. Exigências gerais

| ID | Exigência (paráfrase) | Fonte | Verificação |
|---|---|---|---|
| REQ-GER-01 | Narrativa, locais, registros, códigos e candidatos **inteiramente fictícios**; nada de nomes, imagens, slogans, partidos, números ou resultados de eleições reais. | Quadro "IMPORTANTE", p. 1; §14.3, p. 16; §19, p. 20 | R, revisão de dados |
| REQ-GER-02 | Entregar: modo manual com feedback; modo automático (solver) para ≥1 desafio; camada de visualização (registros, fila, pilhas, listas, mapa/grafo, pistas, progresso); relatório técnico; relatório de uso de IAG. | §1.1, p. 1–2 | D, R |
| REQ-GER-03 | **No mínimo cinco fases**, correspondentes às etapas do documento. | §3, p. 3; §19, p. 20 | D |
| REQ-GER-04 | Cada fase tem **objetivo verificável, regras claras, condição de sucesso e ≥1 feedback para jogada inválida**. | §3, p. 3 | T, D |
| REQ-GER-05 | Reiniciar uma fase **sem** reiniciar necessariamente o jogo todo. | §3, p. 3; RF02, p. 12 | T, D |
| REQ-GER-06 | Registrar histórico de ações relevantes e **desfazer ≥1 tipo de ação usando pilha**. | §3, p. 3; §6.2, p. 6 | T |
| REQ-GER-07 | Solver encontra solução de ≥1 desafio de **busca**; justificar a escolha de BFS ou DFS para aquele desafio. | §3, p. 3; §16, p. 18 | T, R |
| REQ-GER-08 | Dados de entrada reproduzíveis; havendo aleatoriedade, **semente fixa** para repetir testes. | §3, p. 3; §5.2, p. 5; §12, p. 13 | T |
| REQ-GER-09 | Interface textual bem organizada **ou** gráfica/web; gráfica é opcional, **clareza é obrigatória**. Adotadas as duas, sobre o mesmo domínio (DEC-24). | §3, p. 3; §17, p. 19 | D (agente só com as Instruções, T18; pessoa externa, T12); T-WEB-11/12 |
| REQ-GER-10 | Sem dependência de serviços pagos ou APIs proprietárias. | §3, p. 3; §12, p. 13 | Revisão |
| REQ-GER-11 | Personagem: Analista de Integridade de Dados; missão: recuperar **cinco selos**, resolver os enigmas e chegar ao **Cofre de Verificação** (estado final que reúne os selos e valida a trilha). | §2.1–2.2, p. 3 | D |
| REQ-GER-12 | Cada selo é liberado quando o jogador demonstra ter compreendido uma regra e executa uma ação válida. | §2.1, p. 3 | T, D |

## 2. Fase 1 — O Arquivo Embaralhado (§5, p. 4–5)

| ID | Exigência | Fonte | Verificação |
|---|---|---|---|
| REQ-F1-01 | Registro com, no mínimo: `id_registro` (único), `zona`, `secao`, `opcao` (código fictício), `timestamp`, `status`. Campos extras só com explicação. | §5.1, p. 4–5 | T |
| REQ-F1-02 | Estrutura própria para o registro (classe, struct, dicionário tipado ou equivalente). | §5.2, p. 5 | Revisão |
| REQ-F1-03 | Armazenar os registros inicialmente em **vetor/array** (acesso indexado). | §5.2, p. 5; §19, p. 20 | Revisão |
| REQ-F1-04 | Rotina que gera **ou** carrega registros fictícios e outra que os **embaralha**; registrar a semente usada. | §5.2, p. 5; RF03, p. 12 | T |
| REQ-F1-05 | Implementar **Bubble, Merge e Quick Sort**; usuário escolhe **algoritmo e critério**. | §5.2, p. 5; RF04, p. 12 | T, D |
| REQ-F1-06 | Testes: ordem correta, **nenhum registro perdido ou duplicado**, critério respeitado. | §5.2, p. 5 | T |
| REQ-F1-07 | Comparar tempo e **número de comparações/movimentações** em tamanhos diferentes. | §5.2, p. 5; §15.1, p. 18 | T, R |
| REQ-F1-08 | Transformar a pista em **chave composta** (zona → seção → horário); não basta o primeiro campo; responder "qual algoritmo e qual critério garantem a ordem". | §5.3, p. 5 | T |
| REQ-F1-09 | Tela: lista embaralhada; escolha do critério; escolha do algoritmo; lista final com contagem de comparações/movimentações; **sucesso ou primeiro ponto em que a ordem está incorreta**. | §5.4, p. 5 | T, D |

## 3. Fase 2 — A Central de Triagem (§6, p. 6–7)

| ID | Exigência | Fonte | Verificação |
|---|---|---|---|
| REQ-F2-01 | **Fila** (enqueue, dequeue, front/peek, isEmpty) para solicitações em espera. | §6.2, p. 6 | T |
| REQ-F2-02 | **Pilha** (push, pop, peek/top, isEmpty) para histórico e desfazer. | §6.2, p. 6 | T |
| REQ-F2-03 | **Lista ligada** (inserir, remover, buscar, percorrer, consultar início/fim) para a trilha de evidências; a remoção precisa aparecer **na Fase 2** (tabela do §10). | §6.2, p. 6; §10, p. 11 | T |
| REQ-F2-04 | Estruturas em módulos/classes **próprios**; biblioteca pronta só com autorização. | §6.2, p. 6; RF05, p. 12 | Revisão |
| REQ-F2-05 | Fila processa na ordem de chegada; pilha desfaz primeiro a ação mais recente. | §6.2, p. 6 | T |
| REQ-F2-06 | Lista insere/remove em posições relevantes ao jogo; **justificar simples × dupla**. | §6.2, p. 6 | R |
| REQ-F2-07 | Regras de movimentação entre estruturas; movimentação só ocorre se respeitar as condições. | §6.2, p. 6 | T |
| REQ-F2-08 | Exibir o estado das estruturas após cada ação importante. | §6.2, p. 6 | D |
| REQ-F2-09 | Regras explícitas de transferência e de desfazer para o enigma de custódia (E1…E6 na fila; alvo E2 → E4 → E1 → E6). | §6.3, p. 6 | T |
| REQ-F2-10 | O enigma **não** pode ser resolvido por sequência fixa escondida no código. | §6.3, p. 7 | Revisão, T |
| REQ-F2-11 | Regras verificadas por **funções que recebem a estrutura e o elemento** e retornam verdadeiro/falso ou mensagem explicativa. | §6.3, p. 7 | T |
| REQ-F2-12 | Tentativa inválida não apaga nem corrompe dados; remoção em estrutura vazia sem falha inesperada; informar **por que** a movimentação foi recusada; desfazer ao menos as últimas operações válidas. | §6.4, p. 7 | T |
| REQ-F2-13 | Testes: estrutura vazia, um elemento, vários elementos, remoção do início/fim, tentativas inválidas. | §6.4, p. 7 | T |

## 4. Fase 3 — O Mapa das Seções (§7, p. 7–9)

| ID | Exigência | Fonte | Verificação |
|---|---|---|---|
| REQ-F3-01 | Mapa como **grafo** (vértice = local/unidade/ponto de verificação; aresta = conexão); dirigido ou não, **com justificativa**. | §7.1, p. 7 | R |
| REQ-F3-02 | Protótipo inicial de exemplo: vértices A–F (A Central de Auditoria, B Arquivo Norte, C Arquivo Sul, D Unidade Leste com pista de autenticação, E Unidade Oeste com pista de sequência, F Centro de Validação) e conexões A–B, A–C, B–D, C–D, C–E, D–F, E–F. | §7.1, p. 7 | T |
| REQ-F3-03 | **Mapa final próprio com ≥8 vértices e ≥10 conexões**, ≥1 bifurcação e ≥1 caminho alternativo. | §7.1, p. 7 | T |
| REQ-F3-04 | Lista **ou** matriz de adjacência, com explicação da escolha; grafo explícito ou implícito documentado. | §7.2, p. 8 | R |
| REQ-F3-05 | **BFS com fila**; **DFS com pilha ou recursão**. | §7.2, p. 8; RF07, p. 12 | T |
| REQ-F3-06 | Exibir **ordem de visita** e **caminho** encontrado. | §7.2, p. 8; RF07, p. 12 | T, D |
| REQ-F3-07 | Comparar BFS × DFS: ordem de exploração, estados visitados, tempo. | §7.2, p. 8 | R |
| REQ-F3-08 | Explicar **em que condições** a BFS encontra o caminho com menor número de arestas; **não** afirmar menor custo em grafo ponderado sem considerar pesos. | §7.2, p. 8 | R, T |
| REQ-F3-09 | Estado com, no mínimo, `(posição_atual, pistas_coletadas, portas_liberadas, energia_ou_custo)`; mesma posição com pistas diferentes ⇒ estados diferentes; cada ação válida é uma transição. | §7.3, p. 8; §19, p. 20 | T |
| REQ-F3-10 | Mecânicas: pistas coletadas ao visitar vértices; portas que exigem pista; rotas alternativas; custo/energia por movimento; feedback **aceito / bloqueado / estado já explorado**. | §7.4, p. 8 | T, D |
| REQ-F3-11 | Formalizar: (a) passar por um ponto de autenticação antes do Centro de Validação; (b) passar pelo "Arquivo Oeste" só após a pista de sequência; (c) o caminho mais curto em arestas pode ser inválido por causa das portas. | §7.5, p. 9 | T |
| REQ-F3-12 | Demonstrar, com **≥2 cenários de teste**, que o solver rejeita caminhos que violam as condições. | §7.5, p. 9 | T |

## 5. Fase 4 — O Cofre dos Estados (§8, p. 9–10)

| ID | Exigência | Fonte | Verificação |
|---|---|---|---|
| REQ-F4-01 | **AVL** para estados visitados, evidências indexadas **ou** configurações; escolher uma aplicação e justificar. A tabela do §10 associa a AVL ao controle de estados visitados. | §8.1, p. 9; §10, p. 12; RF09, p. 12 | R |
| REQ-F4-02 | **Chave única e comparável** que represente todos os elementos que tornam o estado distinto. | §8.1, p. 9 | T |
| REQ-F4-03 | Busca e inserção na AVL. | §8.1, p. 9 | T |
| REQ-F4-04 | Rotações simples à esquerda, simples à direita e duplas. | §8.1, p. 9 | T |
| REQ-F4-05 | Exibir/registrar **altura e fator de balanceamento** dos nós relevantes nos testes. | §8.1, p. 9 | T, R |
| REQ-F4-06 | Demonstrar que estados repetidos são identificados e **não são reexpandidos** pelo solver. | §8.1, p. 9; RF08, p. 12 | T |
| REQ-F4-07 | Explicar a complexidade de busca e inserção **em função da altura**. | §8.1, p. 9 | R |
| REQ-F4-08 | Mostrar que duas configurações no mesmo vértice, com e sem a pista de autenticação, têm chaves diferentes; e que configurações realmente equivalentes não são exploradas em duplicidade. | §8.2, p. 9 | T |
| REQ-F4-09 | Relatório: ≥1 sequência de inserções que provoca rotação, **desenhos antes e depois**, busca de chave existente e inexistente. | §8.3, p. 10 | R |

## 6. Fase 5 — A Auditoria Final (§9, p. 10–11)

| ID | Exigência | Fonte | Verificação |
|---|---|---|---|
| REQ-F5-01 | Integrar: selecionar lote de registros → organizar a sequência → processar evidências → percorrer o mapa → chegar ao Centro de Validação com as pistas necessárias. | §9.1, p. 10 | D, T |
| REQ-F5-02 | **Relatório de encerramento** indicando se a trilha é consistente segundo as regras fictícias. | §9.1, p. 10 | T, D |
| REQ-F5-03 | Solução **encontrada ou validada pelo solver**, nunca sequência fixa. | §9.1, p. 10; §14.3, p. 16 | T |
| REQ-F5-04 | Apresentar caminho, custo/energia, quantidade de estados explorados e tempo. | §9.1, p. 10; RF10, p. 12 | T, D |
| REQ-F5-05 | Comparar BFS × DFS em **≥2 cenários** de tamanho ou dificuldade diferentes. | §9.1, p. 10 | R |
| REQ-F5-06 | Discutir o efeito da quantidade de estados e das condições adicionais sobre o espaço de busca. | §9.1, p. 10 | R |
| REQ-F5-07 | Demonstrar o jogo manualmente **e** executar o solver. | §9.1, p. 10; §16, p. 18 | D |
| REQ-F5-08 | DFS recursiva com caso-base, chamadas recursivas e condição de retorno identificados. | §9.2, p. 10; §10, p. 11 | R, T |
| REQ-F5-09 | Visualizar ou registrar a **árvore de busca** (nó = estado; aresta = ação). | §9.2, p. 10; §19, p. 20 | T, D |
| REQ-F5-10 | Explicar como a árvore cresce e por que a exploração fica cara; justificar se o solver para na primeira solução. | §9.2, p. 10 | R |
| REQ-F5-11 | Usar ≥1 algoritmo de ordenação numa etapa do relatório final (evidências, estados ou resultados); Bubble/Merge/Quick continuam disponíveis e testáveis. | §9.3, p. 11 | T |

## 7. Cobertura, requisitos funcionais e não funcionais

**Regra de cobertura (§10, p. 11–12):** cada item da tabela deve aparecer no código, ser
demonstrado e explicado; alternativa só com validação da professora. Itens: vetores/registros;
aleatoriedade/embaralhamento com seed; Bubble; Merge; Quick; recursão (DFS recursiva ou solver
recursivo, caso-base e rastreamento); pilha (histórico/desfazer e/ou DFS iterativa); fila (triagem e
BFS); lista ligada (Fase 2: inserção, remoção e percurso); grafos (vértices, arestas, representação,
geração de vizinhos); BFS; DFS; árvore de busca; AVL (busca, inserção, rotações, controle de
visitados); testes e complexidade; modularização e interface. → `REQ-COB-01`.

| ID | Requisito funcional (§11, p. 12–13) | Prioridade no PDF |
|---|---|---|
| RF01 | Menu inicial: **Jogar, Resolver, Instruções, Resultados, Sair**. | Obrigatório |
| RF02 | Iniciar/reiniciar fase e consultar o estado atual. | Obrigatório |
| RF03 | Carregar ou gerar registros fictícios reproduzíveis. | Obrigatório |
| RF04 | Executar Bubble, Merge e Quick Sort por escolha do usuário. | Obrigatório |
| RF05 | Fila, pilha e lista ligada com operações implementadas pela equipe. | Obrigatório |
| RF06 | Mapa como grafo; percorrer conexões válidas. | Obrigatório |
| RF07 | BFS e DFS registrando **ordem de visita** e caminho. | Obrigatório |
| RF08 | Estados completos; impedir expansão repetida de visitados. | Obrigatório |
| RF09 | AVL para indexar estados ou evidências. | Obrigatório |
| RF10 | Métricas do solver: tempo, **estados visitados**, caminho, custo. | Obrigatório |
| RF11 | Ações manuais com feedback. | Obrigatório |
| RF12 | Registrar relatório/log do uso de IAG. | Obrigatório |

| ID | Requisito não funcional (§12, p. 13) |
|---|---|
| RNF-01 | Código modular, legível, indentado e documentado. |
| RNF-02 | Separar regras do jogo, estruturas, algoritmos, interface e dados de entrada. |
| RNF-03 | Tratar entradas inválidas e estruturas vazias. |
| RNF-04 | Testes reprodutíveis, inclusive com geração aleatória. |
| RNF-05 | Tempo razoável para instâncias pequenas e médias, com limitações observadas registradas. |
| RNF-06 | Linguagem livre (Python, Java, C++, JS/TS ou outra aprovada); sem banco, servidor ou serviço externo obrigatório. O servidor da DEC-24 é local, da biblioteca padrão, e dispensável para jogar (`--texto`). |

## 8. Testes, métricas, entregáveis e IAG

| ID | Exigência | Fonte |
|---|---|---|
| REQ-TST-01 | Registros/vetor: vazio, um registro, ids repetidos (rejeitar ou tratar), carga válida, seed reproduzível. | §15, p. 17 |
| REQ-TST-02 | Ordenação: já ordenado, inverso, repetidos, chave composta, vazio, um elemento; **comparar o resultado dos três algoritmos**. | §15, p. 17; Etapa 6, p. 14 |
| REQ-TST-03 | Pilha: vazia, um elemento, múltiplos push/pop, topo, pop vazio. | §15, p. 17 |
| REQ-TST-04 | Fila: vazia, um elemento, múltiplos enqueue/dequeue, ordem FIFO, dequeue vazio. | §15, p. 17 |
| REQ-TST-05 | Lista: inserção e remoção no início/meio/fim, busca, lista vazia, elemento inexistente. | §15, p. 17 |
| REQ-TST-06 | Grafo: vértice isolado, destino inalcançável, ciclos, caminhos alternativos, vizinhos repetidos. | §15, p. 17 |
| REQ-TST-07 | BFS/DFS: grafo pequeno com ordem de visita conhecida; verificar caminho e estados visitados. | §15, p. 17 |
| REQ-TST-08 | Estados/AVL: mesma posição com pistas diferentes; chave duplicada; busca existente/inexistente; inserções que provocam rotações. | §15, p. 17 |
| REQ-TST-09 | Regras: jogada válida, inválida, porta bloqueada, pista coletada, energia insuficiente, reinício, conclusão. | §15, p. 17 |
| REQ-TST-10 | Integração: jogar uma fase manualmente e resolvê-la com o solver; ambos respeitam as mesmas regras. | §15, p. 17; Etapa 11, p. 14 |
| REQ-MET-01 | Medir: tempo (ms), comparações e movimentações, vértices/estados visitados, tamanho máximo de fila/pilha, altura da AVL e rotações, comprimento do caminho e custo; registrar ambiente, tamanho e repetições; combinar teoria e experimento. | §15.1, p. 18 |
| REQ-ENT-01 | Código completo modular com instruções; dados fictícios ou rotina reproduzível; jogo executável (a professora joga ≥1 fase); solver funcional com demonstração da busca; relatório técnico em PDF; relatório de IAG; demonstração em sala (partida manual + solver). | §16, p. 18 |
| REQ-IAG-01 | Tabela com **≥5 interações relevantes**: ferramenta e data, objetivo do prompt, trecho aproveitado, alterações feitas, como foi validado. | §14.4, p. 17; RF12 |
| REQ-IAG-02 | Não entregar código de IAG sem compreensão e validação; não ocultar uso; não usar dados reais. | §14, p. 15; §14.3, p. 16 |

## 9. Sugestões do enunciado (não obrigatórias, adotadas salvo indicação)

| ID | Sugestão | Fonte | Situação |
|---|---|---|---|
| SUG-01 | Ordem narrativa das fases 1→5 (módulos podem ser feitos em outra ordem). | §4, p. 4 | Adotada na narrativa; implementação segue `tasks.md`. |
| SUG-02 | Enigma da chave composta (zona → seção → horário). | §5.3, p. 5 | Adotado (vira `REQ-F1-08`). |
| SUG-03 | Enigma da sequência de custódia E1…E6 → E2 → E4 → E1 → E6. | §6.3, p. 6 | Adotado com regras próprias (`DEC-05`, design §6). |
| SUG-04 | Enigma "o estado que parece igual". | §8.2, p. 9 | Adotado como parte jogável da Fase 4. |
| SUG-05 | Roteiro em 12 etapas (entender, especificar, dados, protótipo mínimo, estruturas, ordenações, grafo/estados, BFS/DFS, AVL, interface, solver, testes com pessoa externa). | §13, p. 13–15 | Adotado como espinha de `tasks.md`. |
| SUG-06 | Estrutura do relatório em 10 seções. | §16.1, p. 18 | Adotada. |
| SUG-07 | Energia/orçamento como recurso opcional. | §2.2, p. 3; §7.4, p. 8 | Adotada (`DEC-08`). |
| SUG-08 | Bônus (+30): editor de fases, geração procedural com seed, níveis, heurísticas, animação, cooperativo, gerador com verificador, fila de prioridade. | §18, p. 19–20 | Animação das estruturas adotada (DEC-27), depois do núcleo verde; os demais candidatos ficam em `tasks.md` §7. |

## 10. Ambiguidades e decisões

| ID | Ambiguidade (evidência) | Decisão |
|---|---|---|
| AMB-01 | §7.5 (p. 9) fala em **"Arquivo Oeste"**, que não existe na tabela de vértices (§7.1, p. 7). A pista de sequência fica na **Unidade Oeste (E)**; ler "Arquivo Oeste" como E torna a regra circular (só entra em E quem já tem a pista que está em E). | **DEC-01** (A+I): o mapa final ganha um vértice **Arquivo Oeste** (G) cuja entrada exige `SEQ` (coletada em E). As duas análises chegaram à mesma leitura. No protótipo de 6 vértices a regra (b) não se aplica; só vale a regra de autenticação. |
| AMB-02 | §9 (p. 10) abre a Fase 5 dizendo que "Todos os selos foram recuperados", mas há cinco selos e cinco fases (§2.1, p. 3). | **DEC-02** (A+I): selo *i* ao concluir a fase *i*; **os selos 1–4 liberam a Fase 5**, de modo que a mensagem de abertura é verdadeira para os selos das fases anteriores (texto exibido: "Os quatro selos das fases anteriores foram recuperados"); o 5º selo sai na própria auditoria; o Cofre exige os cinco. |
| AMB-03 | `portas_liberadas` (§7.3, p. 8) é redundante se toda porta depender só de pista (§7.4, p. 8); §2.2 (p. 3) admite porta liberada "após coletar uma pista **ou ativar um mecanismo**". | **DEC-03** (I): portas por pista são liberadas automaticamente ao coletar a pista; o mapa final tem **uma porta por mecanismo** (Sala de Controle), o que torna `portas_liberadas` informação própria do estado. A análise anterior derivava as portas das pistas; nesse caso o componente é redundante na chave. |
| AMB-04 | Com energia na chave e custo ≥1 por movimento, o jogador **nunca** repete um estado idêntico sem desfazer, logo um aviso "estado já explorado" (§7.4, p. 8) baseado na chave exata nunca dispara. | **DEC-04** (I): chave completa (com energia) no controle de visitados do solver; o aviso manual usa **dominância**: "mesma posição, pistas, portas e progresso já vistos com energia ≥ atual". A proposta da análise anterior (avisar quando o estado completo reaparece) foi conferida no mapa dela: zero avisos numa partida com idas e voltas. |
| AMB-05 | "Algumas ações podem ser desfeitas; outras obedecem à ordem de chegada" (§6, p. 6) e o desfazer precisa da pilha (§6.2, p. 6); a lista ligada precisa de remoção na Fase 2 (§10, p. 11). | **DEC-05** (A, revisa I): desfazer por **pilha de histórico** em todas as fases. Mapa e Fase 4 guardam o **estado anterior** (estados imutáveis). Na Fase 2 o registro guarda a transferência `(ação, evidência, origem, destino)` e desfazer aplica a **operação inversa**: remove pela extremidade do destino (`remover_fim` da lista, `desempilhar` da pilha) e devolve à origem (`empilhar`, ou `devolver_frente` da fila). A fila continua FIFO nos comandos do jogador; `devolver_frente` é operação interna do desfazer. |
| AMB-06 | Solver "para pelo menos um desafio" (§3) × Fase 5 exige solver e BFS/DFS em ≥2 cenários (§9.1). | **DEC-06** (I): solver obrigatório para os desafios de mapa (S0, S1, S2, S3); solver da Fase 2 é opcional (dica "há saída?"). |
| AMB-07 | RF12 (p. 13) chama de requisito **funcional** o "relatório/log do uso de IAG". | **DEC-07** (I): arquivo versionado `docs/uso_iag.md` (formato do §14.4) **e** opção em *Resultados* que o exibe. Primeiras entradas: as duas análises que geraram este contexto. |
| AMB-08 | Custo/energia "uma unidade ou custo definido por você" (§7.4); BFS só minimiza arestas. | **DEC-08** (A+I): custo unitário por movimento no jogo (BFS = menor energia); grafo ponderado aparece só em teste que mostra BFS ≠ menor custo. |
| AMB-09 | Grafo dirigido ou não (§7.1). | **DEC-09** (I): não dirigido. Voltar atrás para buscar pista é parte do enigma e cria ciclos que tornam o controle de visitados necessário. Na alternativa dirigida da análise anterior, o primeiro movimento A→B do mapa-base torna F inalcançável com **qualquer** energia (conferido por enumeração): o jogador perde sem aviso. |
| AMB-10 | "Comparar resultado dos três algoritmos" (§15) com Quick Sort instável: empates podem sair em ordem diferente. | **DEC-10** (I): critério de jogo = (zona, seção, horário); comparação entre algoritmos usa a **chave total** (zona, seção, horário, id), que é ordem total; com chave parcial compara-se a sequência de chaves. |
| AMB-11 | "Estados visitados" (§7.2, RF10, §15.1) não define o que conta. | **DEC-11** (I+A): reportar `descobertos` (inseridos na AVL), `visitados` (testados como objetivo — é o número do RF10), `expandidos`, `duplicados`, `max_fronteira` (BFS) e `prof_max` (DFS). |
| AMB-12 | A Fase 4 só traz requisitos técnicos e um enigma; não define a jogabilidade. | **DEC-12** (I+A): Fase 4 = pares de estados ("mesma chave?" e "qual deles permite entrar em F?") + identificação do caso de rotação (LL/RR/LR/RL) em inserções reais. |
| AMB-13 | O exemplo de §8.2 (mesmo vértice com/sem autenticação) não acontece em D, pois chegar a D coleta a pista. | **DEC-13** (I): usar E no protótipo (`(E,{SEQ},e2)` × `(E,{AUT,SEQ},e2)`) e H no mapa S2. |
| AMB-14 | "Selecionar um lote" (§9.1) sem dizer como. | **DEC-14** (I): o cenário oferece lotes pré-definidos; um deles tem id repetido e deve ser recusado. |
| AMB-15 | Ordem das fases é sugestão (§4); a professora precisa conseguir jogar ≥1 fase (§16). | **DEC-15** (A+I): Fases 1–4 jogáveis em qualquer ordem pelo menu; Fase 5 só com os selos 1–4 (DEC-02); o Cofre só abre com os cinco selos; `Resolver` roda o solver em qualquer cenário sem exigir selos; o progresso pode ser salvo em arquivo para retomar a campanha na demonstração. |
| AMB-16 | Códigos de opção numéricos de dois dígitos (ex.: "24", §5.1) podem coincidir com números reais de partidos. | **DEC-16** (I): códigos alfanuméricos neutros `OPC-1`…`OPC-5`. |
| AMB-17 | Itens dos "enigmas sugeridos" usam "deverá" (§5.3, §6.3, §8.2). | **DEC-17** (I): tratar essas frases como exigências; os enigmas são implementados. |

### 10.1 Decisões técnicas da síntese (sem ambiguidade no PDF)

| ID | Decisão | Requisito servido | Origem |
|---|---|---|---|
| DEC-18 | BFS testa o objetivo ao **retirar** o estado da fila; DFS testa ao **entrar** na chamada; as duas marcam o estado como visto na descoberta. "Ordem de visita" = ordem dos testes de objetivo. A rota devolvida é a mesma do teste na descoberta (a fila retira na ordem em que descobre). | RF07, RF10, §7.2 | A (revisa I) |
| DEC-19 | Contagem de Ziviani (cap. 4): **comparação** = 1 chamada ao comparador; **movimentação** = toda atribuição de registro (posição do vetor, do auxiliar ou variável temporária). Troca = 3; troca de uma posição consigo mesma não é feita; cópia do pivô = 1. | REQ-F1-07, REQ-MET-01 | I (confirmado nos slides de Ziviani §4.1.1: M(n) = 3(n−1) na Seleção) |
| DEC-20 | Quick Sort com partição em **três vias** e **pivô central** `v[(lo+hi) div 2]`, recursão na parte menor. | REQ-F1-05 | A (pivô, como Ziviani §4.1.4) + I (três vias) |
| DEC-21 | Reprodutibilidade: geradores e embaralhamento consomem **só `random()`**; nunca iterar `set`/`dict` sem ordenar antes de sortear (a ordem muda com a semente de hash do Python). | REQ-GER-08, RNF-04 | S |
| DEC-22 | A AVL conta rotações **por caso** (LL, RR, LR, RL) e em **rotações primitivas** (dupla = 2). | REQ-F4-05, REQ-MET-01 | A+I |
| DEC-23 | Cenário **S0** de 4 vértices como primeiro mapa de teste: exige voltar a B depois de D, e a marcação só por vértice falha nele (no protótipo S1 não falha). | Etapa 4, p. 14; REQ-TST-07 | A |

### 10.2 Decisões do usuário depois da síntese (interface)

Tomadas em 06/12/2026, depois de conferida a síntese. Não mudam regra de jogo nem número
[oráculo]; mudam como o jogo é mostrado.

| ID | Decisão | Requisito servido | Origem |
|---|---|---|---|
| DEC-24 | Interface **web local**: servidor da biblioteca padrão (`http.server`) só em `127.0.0.1`, API JSON e páginas estáticas em HTML, CSS, SVG e JavaScript, sem bibliotecas, sem etapa de build e sem CDN (funciona sem internet). `python3 -m urna_logica` abre o navegador; a interface textual continua (`--texto`) sobre o mesmo domínio. | REQ-GER-09, REQ-GER-10, RNF-02, RNF-06, RF01 | U |
| DEC-25 | A interface **não decide regras**: desenha o estado que o domínio devolve e anima os **eventos** que ele emite (comparar, mover, transferir, descobrir, visitar, rotação). Emitir eventos não muda contadores nem resultados, e a animação termina no estado devolvido pela API. | REQ-TST-10, REQ-MET-01, REQ-F2-08 | U |
| DEC-26 | **Identidade visual** adaptada da apresentação de referência do usuário: fundo branco, tinta e cinzas, um único azul que significa "o algoritmo", fonte do sistema e ícones de traço derivados do Lucide (ISC). Nenhum nome, logotipo ou marca de terceiros (`identidade-visual.md`). | REQ-GER-01, REQ-GER-09 | U |
| DEC-27 | **Visualização animada** da fila, da pilha, da lista ligada, da AVL e da árvore de busca entra no escopo (bônus do §18, p. 19), depois de o núcleo passar nos testes: interface sofisticada não compensa algoritmo errado (§17, p. 19). | SUG-08, REQ-GER-02, REQ-F5-09 | U |

## 11. Rastreabilidade resumida

| Requisito | Onde é resolvido (`design.md`) | Onde é provado (`tasks.md`) |
|---|---|---|
| REQ-GER-04/05/06, REQ-GER-11/12, RF02, RF11 | §3 (contrato de fase e desfazer), §9 (selos), §11 (interface) | T-SES-*, T-INT-*, T-F5-14 |
| REQ-F1-*, RF03, RF04, REQ-TST-01/02, DEC-19/20/21 | §5 | T-ORD-*, T-REGV-*, T-BEN-* |
| REQ-F2-*, RF05, REQ-TST-03/04/05, DEC-05 | §4, §6 | T-PIL-*, T-FIL-*, T-LIS-*, T-F2-* |
| REQ-F3-*, RF06, RF07, REQ-TST-06/07/09, DEC-18/23 | §7 | T-GRA-*, T-MAP-*, T-S0-*, T-S1-*, T-S2-* |
| REQ-F4-*, RF08, RF09, REQ-TST-08, DEC-04/22 | §4.4, §8 | T-AVL-*, T-F4-* |
| REQ-F5-*, RF10, REQ-TST-10, DEC-02/15 | §9, §10 | T-F5-*, T-INT-* |
| REQ-MET-01, REQ-F1-07 | §5.6, §7.8 | T-BEN-* |
| RF01, REQ-GER-09, DEC-24…27 | §11; identidade em `identidade-visual.md` | T-MEN-01, T-WEB-*; jogabilidade por agente (T18) e com pessoa externa (T12) |
| RF12, REQ-IAG-* | §11.3 | Tarefa T13 |
