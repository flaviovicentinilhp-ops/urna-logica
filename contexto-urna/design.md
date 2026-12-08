# Urna Lógica — desenho lógico proposto

Rascunho para discussão. Requisitos e referências ao PDF estão em [requirements.md](requirements.md). Os casos verificáveis e o recorte de implementação estão em [tasks.md](tasks.md).

## Decisão central

Modelar o mapa físico como um grafo dirigido e o jogo como um grafo implícito de **estados completos**. O modo manual, a geração de sucessores e a reprodução da rota usam a mesma regra de transição. BFS e DFS usam uma AVL própria por execução para deduplicar chaves completas. A interface inicial proposta é um menu de terminal em Python. Essa escolha cabe no enunciado e dá acesso direto aos dados e às estruturas durante a demonstração.

| Abordagem considerada | Consequência para o EP |
| --- | --- |
| Buscar apenas por vértice | É suficiente para um mapa sem memória. No mapa-base, a volta a B depois da autenticação é obrigatória. Uma marca por vértice eliminaria uma jogada necessária. |
| Buscar sobre todas as fases de uma vez | Exigiria gerar também combinações de escolhas de lote, ordenação e triagem, com um estado e uma fronteira maiores. Pode ser estudado como extensão. |
| **Buscar no mapa e validar o encadeamento completo** | Permite usar o estado completo onde as escolhas ramificam, expor a diferença entre BFS e DFS e verificar a auditoria com os mesmos predicados do modo manual. É a proposta inicial para atender §§7–10. |

### Fronteiras entre módulos

| Parte | Responsabilidade e dados |
| --- | --- |
| Cenários e carga | `Cenário` contém ID, vértices, arcos em ordem declarada, pré-condições, recompensas, vértice inicial, orçamento inicial e objetivo. `Lote` contém ID, referência ao cenário, registros de origem, evidências vinculadas ao lote e alvo de custódia. Carregar também a seed quando houver embaralhamento. Validar IDs, referências, tipos e arcos duplicados. |
| Estruturas próprias | Fila, pilha, lista ligada e AVL testáveis isoladamente. A triagem e a BFS compartilham a implementação da fila com instâncias distintas. |
| Regras de domínio | Validadores de lote, custódia e trilha. O mapa tem operações conceituais `aplicar_ação(cenário, estado, ação)`, `sucessores(cenário, estado)` e `objetivo(cenário, estado)`. Sucessores submetem cada arco candidato à mesma transição do manual. |
| Algoritmos | Ordenações com um comparador comum. BFS/DFS retornam um resultado com situação, rota de ações, estados correspondentes, ordem de visita, árvore de descoberta e métricas. Um resultado de busca começa com uma AVL vazia e o cenário em seu estado inicial, salvo quando o ponto de partida é declarado. |
| Sessão e interface | Controlar fase ativa, selos, resultados e entrada/saída. Apresentar a situação atual e a razão de cada recusa. As decisões sobre validade vêm do domínio. |

## Fase 1 — lote e ordenação

- **Registro** — ID imutável e único no lote, zona e seção numéricas (zeros à esquerda na exibição), código fictício como `OP-A` ou `OP-B`, horário válido normalizado para comparação cronológica e situação do registro. A entrada do cenário contém ao menos um registro. Ordenações isoladas aceitam vetor vazio. Registros com IDs repetidos são rejeitados na carga, mesmo com conteúdo idêntico.
- **Critérios oferecidos** — `zona, seção, horário`, `horário` e `ID`. A regra de aceitação do lote usa `zona, seção, horário`, em ordem lexicográfica crescente. Um critério alternativo só passa se seu resultado também satisfizer a regra do lote; a validação usa o vetor resultante. Empate nos três campos permite qualquer ordem entre aqueles registros. A preservação do conteúdo é checada por ID, e uma inversão é indicada pelo primeiro par adjacente em que a chave diminui.
- **Reprodutibilidade** — Manter a entrada original. Embaralhar uma cópia com uma instância local de gerador pseudoaleatório e Fisher–Yates, trocando cada posição `i`, de trás para diante, por uma posição sorteada no intervalo `0..i`. Registrar seed, versão do ambiente e identificação do conjunto. Medir os três algoritmos sobre cópias do mesmo vetor de entrada. [Fisher–Yates no NIST](https://xlinux.nist.gov/dads/HTML/fisherYatesShuffle.html)

| Algoritmo proposto | Invariante e limite |
| --- | --- |
| Bubble com parada antecipada | A cada passada, mais um máximo chega ao sufixo final. Sem trocas, o vetor está em ordem. Trocar apenas para chave estritamente maior dá estabilidade, espaço extra `O(1)`, melhor caso `Θ(n)` e pior `Θ(n²)`. |
| Merge com auxiliar reaproveitado | Intercalar duas metades já ordenadas, tomando a esquerda em caso de empate. O prefixo do auxiliar reúne os menores elementos já emitidos; tempo `Θ(n log n)` nesta variante sem atalho para metades em ordem. Espaço extra `Θ(n)`, com profundidade de recursão `O(log n)`. |
| Quick com partição em três partes | Separar chaves menores, iguais e maiores que a do pivô. Usar a chave da posição central do intervalo como pivô. Recorrer no lado menor e continuar pelo maior em laço, mantendo a pilha auxiliar em `O(log n)`. Partições balanceadas dão `Θ(n log n)`, o pior caso é `Θ(n²)` e um vetor de chaves todas iguais termina em `Θ(n)`. Estabilidade fica fora do contrato desta variante. |

Contar uma comparação por chamada ao comparador de chaves, inclusive no Quick. Contar uma movimentação por escrita de um registro em célula de vetor de trabalho ou auxiliar. Uma troca entre duas posições distintas vale duas escritas, variáveis escalares ficam fora. Geração, cópia inicial e validação ficam fora do cronômetro da ordenação.

## Fase 2 — custódia e desfazer

**Configuração inicial sugerida** — fila `E1, E2, E3, E4, E5, E6`. Alvo da lista de custódia `E2, E4, E1, E6`. Cada evidência tem ID próprio e vínculo com o lote selecionado. A pilha temporária guarda evidências do alvo para uso posterior. Uma lista de arquivo preserva evidências fora do alvo. A pilha do histórico guarda operações reversíveis.

| Comando | Pré-condição e efeito |
| --- | --- |
| Consultar | Exibir frente da fila, topo da pilha, custódia, arquivo e próximo item alvo. A consulta mantém o histórico. |
| Guardar | Mover a frente da fila para o topo da pilha temporária se a evidência ainda estiver pendente no alvo. |
| Aceitar | Mover a frente da fila ou o topo da pilha, conforme a origem escolhida, para o fim da custódia se a evidência for exatamente a próxima no alvo. |
| Arquivar | Mover a frente da fila para o fim do arquivo se a evidência estiver fora do alvo. |
| Desfazer | Usar a pilha de histórico para inverter a transferência válida mais recente. Remover pela extremidade onde o item foi incluído. Restaurar a origem exata, incluindo a frente da fila para uma retirada FIFO. |
| Confirmar | Concluir quando a custódia for igual ao alvo, a fila e a pilha temporária estiverem vazias e todas as outras evidências estiverem no arquivo. |

**Invariantes** — cada evidência ocupa exatamente um lugar entre fila, pilha temporária, custódia e arquivo. A custódia é sempre um prefixo do alvo. Uma ação recusada conserva dados e histórico; o resultado explica a condição que falhou. Validar antes de remover da origem. Registrar apenas transferências aceitas no histórico reversível. A confirmação fecha a fase. Antes de confirmar, o jogador ainda pode desfazer.

**Estruturas** — fila de nós com frente e fim, pilhas com topo e lista duplamente ligada com início/fim, útil para anexar e desfazer pela cauda em `O(1)`. Busca, remoção por ID e acesso ao meio custam `O(n)` sem uma referência prévia ao nó. A reinserção na frente é uma operação interna de reversão, preservando a semântica FIFO dos comandos normais. Transferências e seu desfazer usam extremidades e custam `O(1)` se a pertinência ao alvo for indexada na configuração. Mostrar a coleção completa custa `O(n)`.

**Traço de referência** — guardar E1, aceitar E2, arquivar E3, aceitar E4, aceitar E1 a partir da pilha, arquivar E5, aceitar E6 e confirmar. O alvo é um dado de cenário. Qualquer sequência de ações que satisfaça suas regras deve ser aceita.

## Fase 3 — mapa e estado de jogo

O mapa explicita conexões dirigidas, representando fluxos autorizados entre locais. A lista de adjacência guarda `Θ(V + E)` para `V` locais e `E` arcos e permite percorrer apenas os vizinhos de cada local. A ordem abaixo faz parte dos cenários e é comum a BFS e DFS. Todo movimento aceito gasta uma unidade de energia.

| ID | Local em Verídia | Saídas do mapa-base em ordem | Efeito ao entrar |
| --- | --- | --- | --- |
| A | Central de Auditoria | B, C | Ponto inicial |
| B | Posto de Distribuição | D, O | Bifurcação e ponto de retorno |
| C | Arquivo Sul | B, E | — |
| D | Unidade de Autenticação | B | Coleta autenticação |
| E | Sala de Sequenciamento | B | Coleta pista de sequência |
| O | Arquivo Oeste | P, F | Acesso requer sequência |
| P | Corredor de Conferência | F | Caminho alternativo |
| F | Centro de Validação | — | Acesso requer autenticação no cenário-base |

- **Base** — 8 locais, 11 arcos, energia inicial 8 e destino F. `A → C → E → B → D → B → O → F` é uma rota de 7 movimentos. A variante `… → O → P → F` tem 8. A passagem em B precede a visita a D e ocorre de novo com autenticação. O acesso a O requer a pista obtida em E.
- **Ampliado** — conservar os arcos e acrescentar Q, Laboratório de Conferência, e R, Ponto de Remessa. Em O, acrescentar Q ao final da lista. Em Q, a única saída é R. Em R, as saídas são P e O nessa ordem. Total de 10 locais e 15 arcos, energia inicial 12. Entrar em Q coleta conferência adicional. Para entrar em F, agora são necessárias autenticação e conferência. A rota `A → C → E → B → D → B → O → Q → R → P → F` tem 10 movimentos. Vale a regra de sequência para toda entrada em O, inclusive `R → O`.

**Estado imutável e chave canônica** — `(posição, pistas, portas_liberadas, energia_restante)`. Pistas e portas podem ser máscaras de bits com IDs fixos por cenário. As portas nesta proposta são autorizações: sequência libera O, autenticação libera F no cenário-base e autenticação mais conferência libera F no ampliado. Manter portas explícitas no estado e recalculá-las a partir das pistas para garantir consistência. Os resultados de coleta independem da ordem anterior. O custo é `energia_inicial − energia_restante` e o histórico serve à explicação da rota. Cada execução tem seu cenário fixo e sua própria AVL. Se houver regras posteriores dependentes de outros fatos (por exemplo, ação obrigatória fora do mapa), acrescentar esses fatos à chave ou justificá-los como derivados antes de reutilizar a busca.

**Aplicar movimento**

1. Verificar se a ação identifica um arco que sai da posição atual. Checar energia e autorização usando apenas o estado de origem, com motivo específico quando houver recusa.
2. Em caso de sucesso, debitar uma unidade, entrar no destino, coletar sua pista, se houver, e recalcular as portas liberadas. A coleta é idempotente e o estado anterior continua disponível para o histórico.
3. Avaliar o objetivo declarado no cenário. Nos mapas base e ampliado ele é chegar legalmente a F. É possível terminar com saldo zero. No manual, permitir revisitar e informar quando um estado completo já apareceu na sessão. No solver, pular sua segunda descoberta.

**Por que a chave importa** — no mapa-base, o primeiro B após E tem sequência, mas a autenticação só aparece depois de passar por D. Uma marca por vértice cortaria o retorno a B. Com pistas e portas iguais, saldos diferentes também podem permitir ações diferentes. Já um diamante de caminhos com o mesmo custo e as mesmas pistas e portas chega a uma única chave. Incluir na chave a sequência inteira de ações criaria duplicatas artificiais nesse diamante.

## Fases 3 e 4 — busca e AVL

- **Índice AVL** — guardar a chave completa com referência à descoberta. Ao aceitar o estado inicial e cada sucessor legal, consultar/inserir no momento da descoberta, antes de enfileirar ou de chamar a DFS. Uma chave já presente conserva o primeiro pai e a ação correspondente. Altura do vazio `0`, da folha `1`, fator `altura(esquerda) − altura(direita)`. Verificar invariante de árvore de busca, alturas atualizadas e fator entre `−1` e `1`. Busca e inserção custam `O(h)`, com `h = O(log R)` sob o invariante para `R` chaves. Contar rotações primitivas, de modo que a dupla conta duas.
- **BFS** — usar a fila própria. Retirar um estado, testar objetivo e, se precisar expandir, descobrir os sucessores válidos na ordem declarada. Parar no primeiro objetivo retirado. A fila processa profundidades crescentes. Logo, a primeira solução minimiza o número de movimentos legais e, como todo movimento custa uma unidade, também o custo nestes cenários. Um cenário com pesos distintos exige outro argumento para demonstrar custo ótimo.
- **DFS** — implementar chamada recursiva sobre o próximo sucessor novo, na mesma ordem de vizinhos. Primeiro testar objetivo. Retornar falha local ao esgotar alternativas ou energia, e propagar sucesso ao encontrar um objetivo. Registrar a profundidade ativa. A DFS busca uma solução válida, com custo dependente da ordem. O orçamento finito limita a profundidade ao número de movimentos possíveis mais a chamada inicial.
- **Árvore de descoberta** — cada nó registra estado, referência ao primeiro predecessor e ação tomada. Reconstruir a rota do objetivo ao início e inverter a sequência uma vez. Árvore de descoberta, histórico manual e formato da AVL têm finalidades distintas. O manual revisita, o solver expande uma vez por chave, e o relatório pode mostrar as duas árvores separadamente.
- **Fase 4 jogável** — apresentar duas configurações alcançáveis em B, antes e depois de D, ambas com a pista de sequência. Pedir ao jogador que indique qual permite seguir ao Centro de Validação após passar por O. A segunda tem a autenticação obtida em D e a autorização para F no cenário-base. Inserir as duas chaves com a AVL da busca e repetir a segunda inserção, com tamanho final 2. A resposta correta e a verificação das duas chaves e da duplicata liberam o selo. Mostrar chaves, tamanho, altura e fatores relevantes. Para rotações, usar também casos isolados do roteiro.

### Corretude e custo do solver

Cada aresta descoberta é um movimento aceito pelas regras. A cadeia de predecessores corresponde, portanto, a uma rota executável. Se duas chaves são iguais, o objetivo e as transições futuras coincidem no cenário fixo, o que preserva a alcançabilidade ao descartar a duplicata. Como o mapa é finito e a energia decresce a cada transição, as buscas terminam. Se a fronteira se esgota, todos os estados alcançáveis a partir da origem dentro do orçamento foram considerados.

Com `V` locais, `p` pistas binárias e orçamento `b`, o limite superior é `V × 2^p × (b + 1)` neste desenho, pois as portas derivam das pistas. Portas independentes acrescentariam combinações. Para medir a execução, usar `R` estados descobertos e `A` arcos candidatos examinados, incluindo bloqueados. Com comparação de chaves e transições de custo constante, o limite de tempo com AVL é `O((R + A) log(R + 1))`. O `O(V + E)` clássico de travessia se refere ao grafo efetivamente explorado com marcação de custo constante. A memória inclui mapa, AVL, árvore, rastros armazenados e fronteira. Sem guardar todos os arcos candidatos no rastro, fica em `O(V + E + R)` além da entrada da sessão. A fila pode chegar a `O(R)` e a pilha ativa da DFS a `O(min(R, b + 1))`.

## Fase 5 — auditoria e campanha

Os quatro primeiros selos habilitam a Auditoria Final. A fase final começa pela seleção de um lote e percorre novamente as regras de organização e custódia para os dados daquele lote. O mapa selecionado corresponde ao cenário do lote. O modo manual percorre a rota e o solver a encontra pela mesma transição. Ambos passam pelo validador de auditoria.

1. Verificar que o lote ordenado é uma permutação válida do lote de origem, com a chave exigida. Consumir a confirmação emitida pela própria sessão ao concluir a triagem pelas regras de fila, pilha e custódia. Conferir o ID do lote e os dados de evidência e alvo dessa confirmação. Uma trilha de triagem fornecida externamente exigiria reaplicar as ações a partir das entradas originais para verificar a custódia.
2. Reaplicar as ações da rota a partir do estado inicial do cenário. Rejeitar a primeira falha ou uma rota que termine sem alcançar o objetivo. A busca automática pode iniciar após a etapa de custódia, com os produtos válidos já disponíveis, e produzir a rota para essa verificação.
3. Usar Merge Sort próprio em uma cópia das evidências para exibição no relatório final, por ID. Manter a custódia operacional em sua ordem. Apresentar diagnóstico, caminho, custo, energia restante e, quando houver busca, as métricas e a estratégia usada. Conceder o quinto selo e abrir o Cofre de Verificação somente após o resultado consistente.

O modo de demonstração em `Resolver` pode rodar o mapa isolado sem alterar a campanha. O reinício local recria a fase ativa com as entradas originais, limpando seu histórico e preservando selos de fases anteriores. Tratar exercícios de benchmark como execuções independentes. Separar a rota manual, que tem custo e comprimento próprios, das métricas obtidas numa execução de BFS ou DFS.

## Leituras para justificar as decisões

- **Cormen, Leiserson, Rivest e Stein**, *Algoritmos: Teoria e Prática*, 4ª edição. Usar o cap. 2 para corretude por invariantes e Merge, com Bubble no problema 2-2, os caps. 3–4 para crescimento e recorrências, o cap. 7 para Quick Sort e §§20.1–20.3 para representação e travessia. Aplicação direta no EP: demonstrar a ordem do merge, estudar o pior caso do Quick e justificar a fila por camadas. [GEN LTC](https://www.grupogen.com.br/e-book-algoritmos-thomas-cormen-9788595159914) · [Sumário MIT Press](https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/11599/4e_toc.pdf) · [Soluções selecionadas da edição](https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/11599/selected_solutions.pdf)
- **Goodrich e Tamassia**, *Estruturas de Dados e Algoritmos em Java*, 5ª edição. Caps. 3, 5 e 6 para arranjos, recursão e contratos de fila, pilha e lista. Seção 10.2 da 5ª edição em inglês para AVL. Aplicação direta: separar a interface do TAD e a representação em nós, e demonstrar alturas e rotações com sequências pequenas. [Bookman](https://loja.grupoa.com.br/estruturas-de-dados-algoritmos-em-java-p992404) · [Sumário Wiley](https://bcs.wiley.com/he-bcs/Books?action=contents&bcsId=5449&itemId=0470383267) · [Sumário detalhado da edição em inglês](https://unidel.edu.ng/focelibrary/books/226190829-Data-Structures-Algorithms-in-Java-5th-Edition.pdf#page=16)
- **Kleinberg e Tardos**, *Algorithm Design*, 1ª edição. §§3.2–3.3 para travessias com fila e pilha, §4.4 para o problema de caminhos com pesos e §5.1 para a recorrência do Merge Sort. Aplicação direta: explicar no relatório por que a BFS minimiza arestas legais e por que o custo unitário permite concluir o mínimo de energia. [Pearson](https://www.pearson.com/en-us/subject-catalog/p/Kleinberg-Algorithm-Design/P200000003259?view=educator)
- **Motwani e Raghavan**, *Randomized Algorithms*, 1995. Consultar §1.2 para distinguir algoritmos de resultado sempre correto com custo aleatório de algoritmos que admitem erro. Aplicação direta: a proposta usa aleatoriedade no embaralhamento reproduzível e mantém determinísticas as regras de aceitação. Se a equipe experimentar pivô aleatório no Quick, deve registrar a seed desse experimento e continuar verificando a ordenação e a permutação. [Cambridge University Press](https://www.cambridge.org/core/books/randomized-algorithms/6A3E5CD760B0DDBA3794A100EE2843E8)
- **Nívio Ziviani**, *Projeto de Algoritmos com Implementações em Java e C++*. Caps. 1–5 e 7 para tipos abstratos, recursão, estruturas básicas, ordenação, busca e grafos. Aplicação direta: justificar contratos de módulos e confrontar as projeções de custo com as medições. O print indica 2006 e o registro bibliográfico do autor informa 2007. Conferir os dados da edição no exemplar usado para o relatório final. [Sumário do autor na UFMG](https://homepages.dcc.ufmg.br/~nivio/livros/algoritmos-java/capitulos.php) · [Bibliografia do autor](https://homepages.dcc.ufmg.br/~nivio/br/publications.php)

Situação — proposta inicial para revisão da equipe.
