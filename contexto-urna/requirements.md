# Urna Lógica — requisitos e leitura do enunciado

Rascunho para discussão. Comece por este arquivo, siga para o [desenho lógico](design.md) e use o [roteiro de implementação e verificação](tasks.md) para dividir o trabalho entre agentes.

**Fonte acadêmica** — `EP/EP Urna Lógica.pdf`, do IPT, 20 páginas. As seções e páginas abaixo usam a numeração impressa. O print indica a bibliografia da disciplina. **Escopo desta rodada** — analisar e planejar a solução lógica, com arquivos de contexto para os futuros implementadores.

## Objetivo do jogo

Em Verídia, o jogador recupera a trilha de uma auditoria simulada. A pergunta computacional é se um lote pode ser organizado e ligado a uma sequência válida de evidências e a uma rota que satisfaça as restrições do cenário. O resultado da auditoria é a consistência da trilha. Registros, locais, opções, imagens e demais elementos eleitorais devem ser inteiramente fictícios e apartidários (§1, p. 1).

## Requisitos funcionais oficiais

| ID do PDF | Comportamento verificável | Fonte |
| --- | --- | --- |
| RF01 | O menu inicial exibe `Jogar`, `Resolver`, `Instruções`, `Resultados` e `Sair`. | §11, p. 12 |
| RF02 | O jogador pode iniciar, reiniciar e consultar o estado da fase. Reinício local é possível (§3). | §§3, 11, pp. 3 e 12 |
| RF03 | O jogo carrega ou gera registros fictícios, com embaralhamento reproduzível por seed. A seed é registrada quando houver aleatoriedade. | §§3, 5.2, 11, 19 |
| RF04 | O jogador escolhe algoritmo e critério. Bubble Sort, Merge Sort e Quick Sort próprios podem ser executados e testados. | §§5.2–5.4, 11 |
| RF05 | Triagem usa fila FIFO, pilha LIFO e lista ligada com operações próprias. A fila também participa da BFS. | §§6, 10–11 |
| RF06 | O jogador percorre conexões válidas de um grafo e recebe feedback quando a passagem é recusada. | §§7, 11 |
| RF07 | O sistema executa BFS e DFS, mostra ou registra ordem de visita e apresenta caminho quando encontrado. | §§7.2, 9, 11 |
| RF08 | O estado distingue os fatos que afetam as próximas jogadas. Um estado equivalente já descoberto fica fora de uma segunda expansão. | §§7.3, 8, 11 |
| RF09 | O sistema implementa busca, inserção e rotações de uma AVL, usando-a no jogo. A tabela obrigatória do §10 associa a AVL ao controle de visitados. | §§8, 10–11 |
| RF10 | O resultado do solver mostra tempo, estados visitados, caminho e custo. | §§9.1, 11 |
| RF11 | O jogador pode agir manualmente, inspecionar dados e receber feedback de jogadas válidas e inválidas. | §§1.1, 3, 11 |
| RF12 | A equipe mantém relatório ou log de uso da IAG, com pelo menos cinco interações relevantes e validação humana. | §§11, 14.4, 16 |

## Critérios por fase

| Fase | Regras, condições e evidências explícitas |
| --- | --- |
| 1. Arquivo Embaralhado — §§5.1–5.4, pp. 4–5 | Registro próprio com identificador único, zona, seção, código da opção fictícia, horário e situação, inicialmente em vetor ou equivalente indexado. Carregar/gerar e embaralhar. Permitir escolha de algoritmo e critério. Formalizar a pista por chave composta. Mostrar o vetor inicial e final, comparações/movimentações e o primeiro ponto fora da ordem exigida. Testar ordenação e preservação dos registros. Comparar tempo e contagens em tamanhos diferentes. |
| 2. Central de Triagem — §6, pp. 6–7 | Fila com inserção, retirada, consulta da frente e teste de vazio. Pilha com empilhar, desempilhar, topo e vazio. Lista ligada com inserção, remoção, busca, percurso e acesso ao início/fim, em posições relevantes. Estruturas próprias. Preservar FIFO e LIFO, exibir estado após ações importantes, permitir desfazer operações válidas e apresentar motivos para recusas. Vazio e operação inválida preservam os dados. Validações dependem da estrutura e da evidência. |
| 3. Mapa das Seções — §7, pp. 7–9 | Mapa final autoral com pelo menos oito vértices, dez conexões, uma bifurcação e um caminho alternativo. Justificar direção e representação. O estado contempla posição, pistas, portas e energia ou custo. Formalizar passagem por autenticação antes do Centro de Validação e liberação do Arquivo Oeste após a pista de sequência. Demonstrar pelo menos dois testes negativos dessas regras. Implementar e comparar BFS e DFS, com fila própria para BFS. |
| 4. Cofre dos Estados — §8, pp. 9–10 | Definir chave completa, única e comparável. A AVL faz busca, inserção e rotações simples e duplas. Demonstrar busca existente e ausente, deduplicação pelo solver, altura e fatores de balanceamento relevantes. Incluir no relatório pelo menos uma sequência de inserções e desenhos antes/depois de uma rotação. |
| 5. Auditoria Final — §9, pp. 10–11 | Selecionar lote, ordenar registros, processar evidências, reconstruir rota com as pistas exigidas e produzir relatório de consistência. O solver encontra ou valida a solução com as regras do jogo. Registrar árvore de busca ou representação equivalente da exploração. Comparar BFS e DFS em pelo menos dois cenários de tamanho ou dificuldade diferentes. Executar ao menos um dos algoritmos de ordenação em uma etapa do relatório final. |

## Transversais e critérios de entrega

- **Cobertura da disciplina** (§§3, 10, 12 e 19). Pelo menos cinco fases integradas com objetivo verificável, sucesso, feedback e reinício. Algoritmos e estruturas devem aparecer no código, na demonstração e no relatório. A recursão precisa de caso-base e rastreamento. O solver usa os mesmos estados e regras do manual (§13, etapa 11). A visualização pode ser textual e deve mostrar dados, estruturas, mapa, pistas e progresso. A linguagem é livre e a execução deve funcionar sem APIs proprietárias nem serviços pagos. Para alternativas à cobertura do §10, consultar a professora conforme o enunciado.
- **Testes mínimos** (§15, p. 17). Cobrir carga e IDs repetidos, vetores vazios e unitários, todas as estruturas, grafos com ciclos e casos inalcançáveis, chaves duplicadas e distintas, rotações AVL, portas e pistas, energia insuficiente, reinício e conclusão. Jogar e resolver automaticamente a mesma fase e conferir ambos pelas mesmas regras. O catálogo no roteiro liga cada caso ao respectivo módulo.
- **Métricas** (§15.1, p. 18). Tempo em milissegundos quando mensurável, comparações/movimentações, quantidade de estados visitados, pico da fila/pilha de busca, altura e rotações AVL, comprimento do caminho e custo/energia. Registrar ambiente, tamanhos e repetições, relacionando teoria e resultados observados.
- **Pacote de entrega** (§16, p. 18). Código modular e instruções de execução, dados de teste ou gerador reproduzível, jogo que a professora consiga executar e jogar, demonstração do solver, relatório técnico em PDF, registro de IAG e demonstração manual e automática em sala.
- **Curadoria humana** (§14, pp. 15–17). A equipe deve entender, testar e justificar as decisões. Para cada interação relevante, registrar ferramenta/data, objetivo, ideia aproveitada, alterações feitas e validação. Usar casos preparados independentemente para conferir as sugestões.

## Decisões abertas para a equipe

| Ponto | Leitura inicial proposta |
| --- | --- |
| Progressão e selos | As §§2.1–2.2 descrevem cinco selos vinculados às fases e a abertura da Fase 5 já menciona selos recuperados. Usar quatro para habilitar a Auditoria Final e conceder o quinto depois da validação. |
| Energia | A energia aparece como opcional em §2.2, o estado mínimo admite energia ou custo e §15 pede testar energia insuficiente. Adotar energia finita e movimentos unitários. |
| Alcance do solver | A obrigação geral é resolver pelo menos um desafio de busca. Planejar busca real no mapa e validação da trilha integrada na Auditoria Final. |
| Enigmas e ambiente | A custódia E1–E6 é sugerida, o mapa A–F é um protótipo do PDF e a linguagem é livre. Usar Python em terminal, o alvo de custódia sugerido e mapas próprios, sujeitos à revisão da equipe. |

Situação — rascunho inicial para revisão da equipe.
