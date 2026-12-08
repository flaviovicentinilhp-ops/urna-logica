# Urna Lógica — roteiro e critérios de verificação

Rascunho para discussão. Use [requirements.md](requirements.md) para verificar a origem de cada obrigação e [design.md](design.md) para entender as regras propostas. Os itens abaixo descrevem trabalho futuro. As rotas foram conferidas na modelagem, com enumeração independente dos movimentos legais. As contagens e os tempos da aplicação serão medidos após a implementação.

## Ordem de trabalho e entregas entre agentes

| Passo | Trabalho e dependências | Critério para avançar |
| --- | --- | --- |
| 0. Revisar as regras | A equipe percorre no papel um lote, a custódia e a rota-base. Verificar ligações entre lote, evidências e cenário e revisar as decisões destacadas nos outros arquivos. | Explicar por que a volta a B é legal e necessária, quando a pilha de desfazer muda e o que libera cada selo. |
| 1. Dados e ordenações — RF03, RF04 | Modelar registros e lotes, implementar carga, embaralhamento com seed e três ordenações com comparador e métricas comuns. Pode avançar em paralelo com os passos 2 e 3. | Os três algoritmos respeitam a chave composta e preservam exatamente os registros. O caso fora de ordem aponta o primeiro par incorreto. |
| 2. Estruturas lineares e triagem — RF05, RF11 | Implementar e testar fila, pilha e lista ligada. Depois ligar regras de transferência, desfazer e exibição. Entregar a fila isolada ao responsável pela busca assim que sua interface estiver testada. | O traço de custódia é jogável. Desfazer restaura a frente da fila e ações recusadas preservam os dados. |
| 3. Mapa, estado e AVL — RF06, RF08, RF09 | Implementar regras do mapa e validação de cenários. Em paralelo, implementar e testar a AVL com chaves pequenas. Entregar ao solver o contrato de sucessores, objetivo, chave e deduplicação. | As duas portas recusam ações pelos motivos propostos. A AVL passa pelos quatro padrões de rotação e preserva a descoberta inicial em caso de duplicata. |
| 4. Primeira integração manual e solver — RF06–RF11 | Após os passos 2 e 3, usar um mapa pequeno e depois o mapa-base. Ligar manual, BFS com fila própria, DFS recursiva, AVL, árvore de descoberta e métricas. | Executar a mesma fase manualmente e com as duas estratégias. Reaplicar as rotas e conferir o mínimo da BFS, a validade do caminho da DFS e o caso inalcançável. |
| 5. Campanha e Auditoria Final — RF01–RF11 | Integrar as cinco fases, a fase jogável da AVL, o menu, reinício, seleção de lote e relatório de encerramento com Merge Sort. Depende dos passos 1–4. | O jogador completa e reinicia fases, o quinto selo depende da validação integrada e a tela final apresenta os resultados com os rótulos corretos. |
| 6. Experimentos e entrega — RF01–RF12 e §§14–16 | Medir ordenações em entradas equivalentes de tamanhos diferentes e BFS/DFS nos dois cenários. Preparar instruções, PDF técnico, dados reproduzíveis, IAG e demonstrações. Registrar contribuições de IAG desde o início. | Uma pessoa que não participou do desenvolvimento executa a instrução, joga uma fase sem auxílio oral e consegue acionar o solver. |

**Primeiro recorte da busca** — usar quatro locais, `A → B`, `B → D,F`, `D → B`, com autenticação obtida em D e exigida em F. Com energia 4, a jogada direta `B → F` na primeira visita é recusada. A solução para manual, BFS e DFS é `A → B → D → B → F`, custo 4. Com energia 3, F é inalcançável. Esse recorte valida a regra de transição, a integração manual/solver e a necessidade da chave completa antes de introduzir o cenário maior.

## Casos manuais de referência

### Ordenação e integridade — RF03, RF04

Usar nesta ordem `VR4(02,001,08:00:00)`, `VR3(01,002,08:00:00)`, `VR2(01,001,09:00:00)`, `VR1(01,001,08:00:00)`. Cada registro também recebe opção fictícia e situação válidas. Na auditoria (`zona, seção, horário`), o resultado é `VR1, VR2, VR3, VR4`. Antes de ordenar, o primeiro par invertido é `VR4, VR3`. Acrescentar `VR5(01,001,08:00:00)` para testar empate real de chaves com IDs diferentes. O par `VR1`/`VR5` pode aparecer em qualquer ordem e o conteúdo de todos os IDs continua igual. Em cada caso, comparar com a expectativa independente e conferir a conservação por ID.

### Custódia — RF05, RF11

1. Com a fila original, aceitar E1 diretamente falha, pois a próxima evidência é E2. Conferir fila, pilha de evidências, lista, arquivo e histórico idênticos após a recusa.
2. Aplicar as transferências propostas até aceitar E6, antes de confirmar. Custódia `E2, E4, E1, E6`, arquivo `E3, E5`, fila e pilha temporária vazias.
3. Desfazer. Esperar `E6` na frente da fila, custódia `E2, E4, E1`, arquivo intacto e confirmação recusada. Em separado, guardar E1 logo no início e desfazer: a fila precisa voltar a `E1, E2, E3, E4, E5, E6`. Esse segundo caso captura uma implementação que devolve o item ao fim.
4. Retomar o traço válido e confirmar. Exercitar reinício e refazer a fase desde sua entrada original.

### Mapas propostos — RF06–RF11

Usar a ordem de vizinhos de [design.md](design.md), testando o objetivo ao retirar o estado (BFS) ou entrar na chamada (DFS).

| Cenário | BFS esperada | DFS esperada |
| --- | --- | --- |
| Base, 8 locais, 11 arcos, energia 8 | `A → C → E → B → D → B → O → F`. Custo 7, saldo 1. | `A → C → E → B → D → B → O → P → F`. Custo 8, saldo 0. |
| Ampliado, 10 locais, 15 arcos, energia 12 | `A → C → E → B → D → B → O → Q → R → P → F`. Custo 10, saldo 2. | `A → C → E → B → D → B → D → B → O → Q → R → P → F`. Custo 12, saldo 0. |
| Base com energia 6, ampliado com energia 9 | Inalcançável em ambos. | Inalcançável em ambos. |

Contar o comprimento em arcos. A rota exata da DFS depende da ordem de vizinhos. No ampliado também há uma rota mínima via `R → O → F`. A ordem declarada de R testa P primeiro e fixa o desempate exibido pela BFS.

| Controle negativo | Sequência e condição esperada |
| --- | --- |
| Sem sequência | Depois de `A → B`, recusar `B → O` por falta da pista em E, mesmo com energia disponível. |
| Sem autenticação | Após `A → C → E → B → O` no cenário-base, recusar `O → F` por falta de passagem em D, mesmo com sequência e saldo disponível. O solver jamais apresenta essa trilha como solução. |
| Sem conferência | No ampliado, após coletar sequência e autenticação, recusar `O → F` enquanto faltar a visita a Q. |
| Sem energia | Com orçamento 1, fazer `A → B`. `B → D` é um arco livre e deve ser recusado por energia insuficiente. A última ação válida continua no histórico, com estado em B e saldo 0. |
| Visitados somente por posição | Usar como simulação de erro o descarte da segunda visita a B. A primeira chave em B de uma rota candidata carece de autenticação. Esse descarte torna o mapa-base incorretamente insolúvel. |
| Autorização examinada depois da coleta | Em um mapa de teste com uma pista atrás da porta que a exige, tentar entrar partindo sem essa pista. A ação deve ser recusada, com energia, posição e pistas preservadas. |

Nos controles de porta, verificar tanto a recusa direta pelo motor quanto a ausência da transição na geração de sucessores. Uma solução retornada deve passar pela reaplicação de todas as ações pelo motor.

### Grafos pequenos, chaves e AVL — RF07–RF09

- **Ordem conhecida e convergência.** No diamante `A → B,C`, `B → D`, `C → D`, `D → ∅`, com movimentos unitários, sem pistas, energia 2 e ordem B antes de C, D tem a mesma chave pelos dois caminhos. Para verificar a exploração completa, usar um alvo isolado Z. Ordem da BFS `A,B,C,D`, ordem da DFS `A,B,D,C`, uma só descoberta e um só pai para D (`B`), em ambas. Com D como objetivo, o caminho esperado é `A → B → D`, com custo 2.
- **Diferença de pistas.** Construir duas configurações em B com o mesmo saldo e portas coerentes, uma com sequência e outra sem. As chaves diferem e a autorização para O muda. Adicionar dois estados com mesmas pistas e saldo, construídos em ordens diferentes de coleta, para conferir representação canônica.
- **Diferença de energia.** Chegar a B após a primeira visita a D e voltar a D e B mais uma vez, com orçamento suficiente. Mesmas pistas e portas, energia menor, chave distinta. Testar também que, com saldo 0, uma ação antes disponível fica bloqueada.
- **Rotações.** Inserir em árvores novas `30,20,10` (simples à direita), `10,20,30` (simples à esquerda), `30,10,20` (esquerda-direita) e `10,30,20` (direita-esquerda). Cada árvore termina com raiz `20`, filhos `10` e `30`, altura `2` e fator `0` na raiz. Após cada inserção, checar ordem em percurso, alturas e equilíbrio. Buscar `20` e `99`. Reinserir `20` e verificar tamanho, valor associado e rotações inalterados. Registrar ao menos um desenho antes/depois para o relatório.

### Integração — RF01, RF02, RF10–RF12

- Selecionar lote, ordenar e concluir custódia, percorrer o mapa manualmente e reproduzir uma solução de busca a partir das mesmas entradas. Validar os dois casos e verificar o relatório, incluindo Merge Sort sobre uma cópia das evidências e ordem de custódia preservada.
- Trocar o ID do lote das evidências, remover uma evidência da custódia ou alterar um movimento para quebrar uma porta. Em cada execução, o relatório deve apontar a inconsistência e manter o quinto selo pendente, mesmo quando o restante da trilha estiver correto.
- Reiniciar a fase ativa e verificar posição, pistas, portas, energia ou estruturas conforme a fase, histórico da sessão e selos anteriores. Conferir os comandos do menu, os motivos de recusas e a exibição de progresso. Executar `Resolver` fora da campanha para conferir uma execução isolada.

## Cobertura restante da seção 15

| Módulo | Casos a adicionar aos traços acima |
| --- | --- |
| Registro e vetor | Carga válida, vazio e unitário como operações de vetor, IDs repetidos na carga, horários inválidos. Mesmos dados, seed e ambiente produzem o mesmo vetor inicial. |
| Ordenação | Vazio, unitário, já ordenado, ordem inversa, repetidos e chave composta em cada algoritmo. Conferir resultados pelas chaves e preservação por conteúdo. Com dois elementos em ordem inversa, Bubble realiza uma comparação e duas escritas na convenção proposta. |
| Fila | Vazio, item único, várias entradas e saídas intercaladas, frente, isEmpty, retirada da fila vazia e reuso após esvaziar. |
| Pilha | Vazio, item único, vários push/pop com LIFO, topo, isEmpty e retirada da pilha vazia. |
| Lista ligada | Inserir e remover no início, meio e fim, consultar extremos, buscar e percorrer. Conferir lista vazia, item inexistente e transições entre zero, um e vários nós. |
| Grafo | Vértice isolado, alvo inalcançável, ciclo, rota alternativa e vizinho repetido. Proposta de carga: rejeitar arco idêntico repetido com diagnóstico e aceitar a definição após eliminar a duplicata. |
| Busca, AVL e regras | Testar objetivo inicial, fila/fronteira vazia no término sem solução, duplicata exata, rotações, energia insuficiente, portas, coleta, reinício e puzzle concluído. Conferir métricas estruturais em um mapa pequeno antes de cronometrar. |

## Protocolo de métricas para o relatório

- **Ordenação.** Comparar, para cada tamanho e padrão definidos, cópias idênticas de vetores já ordenados, reversos, embaralhados com seed e com muitas chaves repetidas. Usar os mesmos tamanhos quando os tempos permitirem e documentar a condição experimental do Bubble. Registrar tempo, comparações, escritas e versões das variantes. Medir com relógio monotônico de alta resolução, fora da interface. Repetir, reportar número de repetições e mediana em milissegundos, e identificar máquina e versão da linguagem. Comparações e escritas seguem as definições de [design.md](design.md).
- **Busca.** Para cada cenário, estratégia e repetição, usar a mesma configuração, estado inicial, orçamento e ordem de vizinhos, com um índice AVL novo. Registrar tempo da busca, estados descobertos (inclui o inicial e os que ainda estão na fronteira), estados visitados/processados (testados como objetivo), estados expandidos (tiveram vizinhos examinados), duplicatas descartadas, ordem de visita e tamanho máximo da fila (BFS) ou profundidade máxima da pilha ativa (DFS). Registrar altura final da AVL, rotações e caminho encontrado, medido em número de arcos, custo e saldo. Na ausência de solução, indicar caminho e custo como indisponíveis. Apresentar pico da fila e profundidade com suas próprias unidades de interpretação.
- **Análise.** Confrontar os crescimentos observados com as variantes implementadas, incluindo o efeito da repetição de chaves no Quick de três partições e o custo de busca/inserção da AVL no solver. Discutir separadamente o tamanho do mapa físico e o espaço de configurações alcançáveis. Manter a evidência do teste e o ambiente que a produziu.

## Curadoria de IAG — primeira entrada para revisão

| Ferramenta e data | Objetivo | Ideia aproveitável | Alterações pela equipe | Validação |
| --- | --- | --- | --- | --- |
| Codex, 06/12/2026 | Ler o enunciado, relacionar livros e preparar contexto para implementação. | Motor comum manual/solver, chave completa, mapas de referência e casos de controle. | A registrar pela equipe após a revisão. | Rotas da proposta conferidas por enumeração de movimentos. Revisão humana, implementação e testes da aplicação pendentes. |

Completar o registro com pelo menos cinco interações reais até a entrega, conforme §14.4. Para a primeira revisão em equipe, percorrer manualmente o mapa-base e a triagem e conferir com o PDF as decisões que ficam na fronteira entre exigência e projeto.

Situação — roteiro proposto para revisão da equipe.
