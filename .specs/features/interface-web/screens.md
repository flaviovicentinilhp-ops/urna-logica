# Interface web screens

**Verifier**: independent sub-agent (author != verifier)
**Round**: 2
**HEAD**: 3824aaa

Método: cada `<nome>.running.png` foi aberta ao lado da captura aprovada e, antes, comparada pixel a
pixel (diferença por canal acima de 40). Fora das regiões listadas abaixo as duas imagens são iguais;
dentro delas o inventário diz o que muda. As 28 imagens foram refeitas com `python3 tests/web/capturas.py`
em 3824aaa, todas com 1920 × 1080, e comparadas de novo: só `instrucoes-3` (o conserto) e `resultados`
(o registro de IA passou a 35 linhas) mudaram. `## Differences from the source` do plano foi aplicado
(AD-012, AD-013, AD-017, AD-019, AD-036, AD-037).

Rodada 1 (eafa435): `instrucoes-3` divergia numa linha (o aviso JÁ EXPLORADO sem o ícone de olho);
consertado em 3824aaa. Rodada 2 (3824aaa): a linha reaberta está igual e nenhuma linha que passou
regrediu.

| Screen | Compared with | Verdict | Finding |
| --- | --- | --- | --- |
| `captures/abertura.running.png` | `captures/abertura.png` | matches | igual pixel a pixel |
| `captures/fase1-inicial.running.png` | `captures/fase1-inicial.png` | matches | abas de critério pelo AD-019 |
| `captures/fase1-erro-zona.running.png` | `captures/fase1-erro-zona.png` | matches | abas de critério pelo AD-019 |
| `captures/fase1-comparar.running.png` | `captures/fase1-comparar.png` | matches | aba "montar…" sublinhada pelo AD-019 |
| `captures/fase1-sucesso.running.png` | `captures/fase1-sucesso.png` | matches | aba "montar…" sublinhada pelo AD-019 |
| `captures/fase2-inicial.running.png` | `captures/fase2-inicial.png` | matches | igual pixel a pixel |
| `captures/fase2-armadilha.running.png` | `captures/fase2-armadilha.png` | matches | igual pixel a pixel |
| `captures/fase2-vitoria.running.png` | `captures/fase2-vitoria.png` | matches | só antialias de um selo |
| `captures/fase3-s0-recusa.running.png` | `captures/fase3-s0-recusa.png` | matches | igual pixel a pixel |
| `captures/fase3-s1-inicial.running.png` | `captures/fase3-s1-inicial.png` | matches | rótulo "pista AUT" a poucos px |
| `captures/fase3-s1-bd.running.png` | `captures/fase3-s1-bd.png` | matches | rótulo "pista AUT" a poucos px |
| `captures/fase3-s2-inicial.running.png` | `captures/fase3-s2-inicial.png` | matches | rótulos de porta a poucos px |
| `captures/fase3-s2-ja-explorado.running.png` | `captures/fase3-s2-ja-explorado.png` | matches | rótulos de porta a poucos px |
| `captures/fase3-s2-objetivo.running.png` | `captures/fase3-s2-objetivo.png` | matches | rótulos de porta a poucos px |
| `captures/resolver-s1-bfs.running.png` | `captures/resolver-s1-bfs.png` | matches | só antialias |
| `captures/resolver-s1-bfs-passo19.running.png` | `captures/resolver-s1-bfs-passo19.png` | matches | só antialias |
| `captures/resolver-s1-lado-a-lado.running.png` | `captures/resolver-s1-lado-a-lado.png` | matches | só antialias |
| `captures/fase4-a-inicial.running.png` | `captures/fase4-a-inicial.png` | matches | teclas A e B nas abas pelo AD-037 |
| `captures/fase4-a-resposta.running.png` | `captures/fase4-a-resposta.png` | matches | teclas A e B nas abas pelo AD-037 |
| `captures/fase4-b-rl.running.png` | `captures/fase4-b-rl.png` | matches | teclas A e B nas abas pelo AD-037 |
| `captures/fase5-travada.running.png` | `captures/fase5-travada.png` | matches | só antialias dos selos |
| `captures/fase5-inicial.running.png` | `captures/fase5-inicial.png` | matches | botão do lote 3 px acima |
| `captures/fase5-lote-recusado.running.png` | `captures/fase5-lote-recusado.png` | matches | botão do lote 3 px acima |
| `captures/fase5-consistente.running.png` | `captures/fase5-consistente.png` | matches | botão "Abrir o Cofre" pelo AD-037 |
| `captures/cofre-fechado.running.png` | `captures/cofre-fechado.png` | matches | só antialias dos selos |
| `captures/cofre-aberto.running.png` | `captures/cofre-aberto.png` | matches | só antialias dos selos |
| `captures/resultados.running.png` | `captures/resultados.png` | matches | "E execuções" e páginas do registro pelo AD-036 |
| `captures/instrucoes-3.running.png` | `captures/instrucoes-3.png` | matches | rodada 1: aviso sem o olho; consertado em 3824aaa |

Linhas comuns a todas as telas de jogo, iguais em todas as imagens: faixa do topo com o sobretítulo da
tela à esquerda, os cinco selos com o cadeado e "N de 5 selos", `Esc` menu, `?` ajuda e `P` projetor à
direita, e o fio cinza embaixo; manchete em duas linhas na coluna esquerda; rodapé com os controles e as
teclas em caixa.

### `captures/abertura.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| sobretítulo "Verídia, 2042 · Comissão independente de verificação"; `?` ajuda e `P` projetor | same | |
| título "Urna Lógica" e subtítulo "O Enigma da Eleição de Verídia" | same | |
| seis marcos (Arquivo, Custódia, Rota, Estados, Auditoria, Cofre com cadeado) e "0 de 5 selos" | same | |
| frase "Um selo por fase…" e manchete "Cinco selos. Um cofre. Nenhum palpite." | same | |
| menu à direita: Jogar em tinta (1), Resolver (2), Instruções (3), Resultados (4), Sair (0), com descrição | same | |
| nota de rodapé "Verídia, seus locais, registros e candidatos são fictícios." | same | |

### `captures/fase1-inicial.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "O arquivo chegou fora de ordem.", lede e callout REGRA | same | |
| "próximo passo: escolha o critério antes de ordenar" | same | |
| ESTADO "semente 2026 · critério nenhum · algoritmo nenhum" e ÚLTIMAS AÇÕES vazio | same | |
| abas de CRITÉRIO | same | "zona", "zona, seção" e "montar…", sem "zona, seção, horário" pronta (AD-019, aprovado) |
| abas de ALGORITMO Bubble, Merge, Quick | same | |
| tabela v[0]…v[11] com faixa de cor por zona, ícone, registro, zona, seção, horário, opção, situação | same | |
| rodapé Desfazer U, Reiniciar R, Reembaralhar… S, Ordenar O, Validar V, Comparar algoritmos C | same | |

### `captures/fase1-erro-zona.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "A seção quebra a ordem.", BLOQUEADO e callout "VR-0061 (02/014) antes de VR-0033 (02/009): seção" | same | |
| "Primeiro ponto fora de ordem: v[5] e v[6]." e placar 29 / 88 | same | |
| aba "zona" sublinhada, Merge sublinhado | same | sem a aba pronta "zona, seção, horário" (AD-019) |
| linhas v[5] e v[6] com contorno vermelho, seção em negrito e ⊗ | same | |
| ESTADO, ÚLTIMAS AÇÕES "Ordenar ← topo" e rodapé com Ordenar em tinta | same | |

### `captures/fase1-comparar.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "Mesma entrada, três custos.", lede, ACEITO | same | |
| "passo 81 de 81", selo de execução, Reproduzir do início, Avançar, Pular para o fim, Velocidade | same | |
| aba de critério sublinhada | same | "montar… zona, seção, horário" sublinhada (AD-019, aprovado) |
| três raias Bubble 63/99, Merge 27/88, Quick 54/95 a 44 px com as 12 linhas de cada | same | |
| ESTADO, ÚLTIMAS AÇÕES e rodapé | same | |

### `captures/fase1-sucesso.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| "1 de 5 selos" com o primeiro selo cheio | same | |
| manchete "Selo 1 recuperado: Arquivo", OBJETIVO, frase do lote aceito, placar 27 / 88 | same | |
| aba de critério sublinhada | same | "montar… zona, seção, horário" (AD-019); Merge sublinhado |
| tabela em ordem de auditoria com zona, seção e horário em negrito no cabeçalho | same | |
| rodapé esmaecido com Reiniciar ativo e "fase concluída" | same | |

### `captures/fase2-inicial.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "Os registros foram organizados.", lede e callout REGRA | same | |
| FILA DE ENTRADA frente → E1…E6 ← fim | same | |
| PILHA TEMPORÁRIA com três vagas tracejadas, topo e base | same | |
| LISTA DE CUSTÓDIA vazia e o alvo E2 (esperada) → E4 → E1 → E6 | same | |
| ARQUIVO vazio | same | |
| ESTADO, ÚLTIMAS AÇÕES e as quatro transferências com origem → destino e motivo; Guardar em tinta | same | |

### `captures/fase2-armadilha.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "A pilha só devolve o topo.", BLOQUEADO e callout "topo E3 não é a esperada (E4)" | same | |
| pilha com E3 no topo em vermelho e E1 embaixo; lista com E2; alvo com E2 conferido e E4 esperada | same | |
| ÚLTIMAS AÇÕES com três ações e rodapé com Aceitar e Guardar em tinta | same | |

### `captures/fase2-vitoria.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| faixa "1 de 5 selos" com o selo 2 cheio | same | antialias de um ponto |
| manchete "Selo 2 recuperado: Custódia", OBJETIVO e frase | same | |
| fila vazia, pilha com três vagas, lista E2 ⇄ E4 ⇄ E1 ⇄ E6 com o alvo conferido, arquivo E3, E5 | same | |
| ESTADO "fila vazia · pilha vazia · esperada: nenhuma (cadeia completa)" e ÚLTIMAS AÇÕES · 5 DE 7 | same | |
| rodapé com as quatro transferências em "fase concluída" | same | |

### `captures/fase3-s0-recusa.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| abas de mapa S0 (sublinhada), S1, S2 | same | |
| manchete "F só abre com a pista AUT.", BLOQUEADO, callout "porta AUT@BF fechada (requer AUT)" e frase da energia | same | |
| mapa S0 com A–B percorrido, ficha em B, cadeado vermelho AUT@BF, D com pista AUT | same | |
| ÚLTIMAS AÇÕES, SAÍDAS DE B (A e D livres, F com cadeado e motivo) | same | |
| ENERGIA 3 de 4 com barras, TRILHA A → B, ESTADO (B,∅,e3) com a chave decodificada | same | |
| rodapé Desfazer, Reiniciar e a dica de teclado | same | |

### `captures/fase3-s1-inicial.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| abas de mapa com S1 sublinhada | same | |
| manchete "Reconstrua a rota sem se perder no mapa.", lede e callout REGRA | same | |
| mapa S1 com os seis locais e nomes, ficha em A, início, destino, pistas AUT e SEQ, portas AUT@DF e AUT@EF fechadas | same | rótulo "pista AUT" a poucos px (espaçamento) |
| SAÍDAS DE A (B e C livres), ENERGIA 6 de 6, TRILHA A, ESTADO (A,∅,e6) com a chave | same | |
| rodapé Desfazer, Reiniciar e a dica de teclado | same | |

### `captures/fase3-s1-bd.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "A pista AUT abriu as portas de F.", ACEITO e frase | same | |
| mapa com A–B–D percorrido, ficha em D, cadeados abertos AUT@DF e AUT@EF, AUT em D | same | rótulo "pista AUT" a poucos px |
| ÚLTIMAS AÇÕES, SAÍDAS DE D, ENERGIA 4 de 6, TRILHA, ESTADO (D,{AUT},e4) com a chave (3,1,3,0,4) | same | |

### `captures/fase3-s2-inicial.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| mapa S2 com mecanismo PAINEL, pistas AUT e SEQ, cinco portas fechadas | same | rótulos de porta a poucos px |
| coluna esquerda, energia 8 de 8, saídas de A, estado | same | |

### `captures/fase3-s2-ja-explorado.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "Voltar a A não trouxe nada novo.", ACEITO · olho JÁ EXPLORADO e frase | same | |
| mapa com A–B percorrido e ficha em A | same | rótulos de porta a poucos px |
| ÚLTIMAS AÇÕES, SAÍDAS DE A, ENERGIA 6 de 8, TRILHA A → B → A, ESTADO (A,∅,e6) | same | |

### `captures/fase3-s2-objetivo.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| "1 de 5 selos" com o selo 3 cheio | same | |
| manchete "Rota concluída: A → C → E → G → D → F", OBJETIVO, "Selo 3 recuperado: Rota" com escudo | same | |
| mapa com a rota percorrida, cadeados abertos e a ficha em F com AUT e SEQ | same | rótulo AUT@FH a poucos px |
| ÚLTIMAS AÇÕES com cinco jogadas, SAÍDAS DE F com "fase concluída", ENERGIA 3 de 8, TRILHA, ESTADO | same | |

### `captures/resolver-s1-bfs.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| composição 5 + 7 (AD-020): manchete "A BFS achou A-B-D-F visitando 11 estados" | same | |
| placar 17 / 11 / 10 a 128 px, "7 duplicados" a 44 px e a frase | same | |
| grade de pontos (AD-017) e "11 de 17 estados descobertos foram visitados" | same | |
| mapa com a rota em azul, ficha em F e cadeados abertos | same | |
| painel "Passo 46 · objetivo" com o estado, a chave e "filho de (D,{AUT},e4), por D → F" | same | |
| árvore de busca em 5 profundidades com o nó (F,{AUT},e3) destacado | same | |
| visitados com o passo de entrada, fila, controles e "passo 46 de 46" | same | |

### `captures/resolver-s1-bfs-passo19.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "A BFS visita uma profundidade por vez." e lede "Sai da frente da fila (D,{AUT},e4), o 5º visitado." (AD-032) | same | |
| placar 8 / 5 / 4, duplicados e grade de 8 pontos | same | |
| mapa com A, B, C visitados, D atual, E na fila, F não descoberto | same | |
| painel "Passo 19 · visitar", árvore até a profundidade 3, visitados 1, 4, 5, 8, 9 e fila 14, 17, 18 | same | |
| controles e "passo 19 de 46", "eventos da API · pausado" | same | |

### `captures/resolver-s1-lado-a-lado.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| duas colunas BFS e DFS no mesmo mapa, com fila e pilha nomeadas | same | |
| números a 44 px: 17/11/10/7 e 16/16/15/5; rotas A-B-D-F · 3 e A-B-A-B-D-F · 5 movimentos | same | |
| árvores por profundidade (0 a 4 e 0 a 6) com o objetivo destacado e as notas embaixo | same | |

### `captures/fase4-a-inicial.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| abas Parte A (sublinhada) e Parte B | same | com as teclas A e B ao lado (AD-037, aprovado) |
| manchete "Dois estados que parecem iguais.", lede e callout REGRA da chave | same | |
| PARTE A · par 1 de 6: ESTADO 1 (E,{SEQ},e2) e ESTADO 2 (E,{AUT,SEQ},e2), rota, chave em "?" e mini-mapa | same | |
| PROGRESSO "par 1 de 6 · cenário S1 · pares certos: 0 de 6" e ÚLTIMAS AÇÕES vazio | same | |
| rodapé Desfazer, Reiniciar, "mesma chave?" com Mesma chave (S) e Chaves diferentes (N) | same | |

### `captures/fase4-a-resposta.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| abas Parte A e Parte B | same | teclas A e B (AD-037) |
| manchete "Só o estado 2 entra em F.", ACEITO, frase e callout REGRA | same | |
| cartões ESTADO 1 (E,{SEQ},e2) e ESTADO 2 (E,{AUT,SEQ},e2) com P e L destacados e mini-mapas | same | |
| PROGRESSO, ÚLTIMAS AÇÕES, Desfazer, Reiniciar e "Próximo par" em tinta | same | |

### `captures/fase4-b-rl.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| abas com Parte B sublinhada | same | teclas A e B ao lado (AD-037) |
| manchete "Não é LL: o caso é RL.", BLOQUEADO e callout "fb(10) = −2 e fb(30) = +1 → caso RL" | same | |
| sequência 10 → 30 → 20 e "as três já entraram, nessa ordem; a última foi 20" | same | |
| árvore AVL antes da rotação: 10 desbalanceado (h 3, fb −2), 30 (fb +1), 20 e os vazios tracejados | same | |
| CASOS DE ROTAÇÃO LL, RR, LR identificados e RL em falta, com a regra do selo 4 | same | |
| PROGRESSO, ÚLTIMAS AÇÕES e rodapé "qual rotação?" LL 1, RR 2, LR 3, RL 4 e Inserir próxima | same | |

### `captures/fase5-travada.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| faixa "3 de 5 selos" com três selos cheios e o cadeado | same | antialias dos selos |
| cadeado grande e manchete "falta: selo 4", sem pipeline | same | |

### `captures/fase5-inicial.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "Os quatro selos das fases anteriores foram recuperados." e lede à direita | same | |
| pipeline LOTE (etapa atual) → ORDENAÇÃO → CUSTÓDIA → ROTA com mini-mapa S3 → RELATÓRIO | same | |
| botões Verídia-Centro (1) e Verídia-Norte (2) com a nota | same | 3 px acima |
| rodapé e ESTADO | same | |

### `captures/fase5-lote-recusado.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "Um id repetido barra o lote.", BLOQUEADO, callout "id VR-0107 repetido" e frase | same | |
| pipeline com LOTE atual, ⊗ "id VR-0107 repetido" sob Verídia-Norte | same | 3 px acima |
| rodapé e ESTADO "etapa lote · nenhum lote escolhido" | same | |

### `captures/fase5-consistente.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| cinco selos cheios e cadeado aberto | same | |
| OBJETIVO, "Cofre de Verificação aberto" e frase | same | com o botão "Abrir o Cofre" (C) ao lado (AD-037, aprovado) |
| pipeline com a rota de S3, a cadeia e o RELATÓRIO com os 7 itens conferidos e "consistente" | same | itens 4 px mais juntos |

### `captures/cofre-fechado.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| cadeado grande com 4 selos cheios e 1 vazio, "4 de 5 selos" | same | antialias dos selos |
| manchete "falta: selo 5" e frase | same | |

### `captures/cofre-aberto.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| sobretítulo "Cofre de Verificação" e "5 de 5 selos" | same | antialias dos selos |
| cadeado aberto com os cinco selos e "5 de 5 selos" dentro | same | |
| manchete "Cofre de Verificação aberto" e lede "Os cinco selos estão reunidos e a trilha é consistente." | same | |

### `captures/resultados.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| manchete "A dominância poda sem perder a rota." e lede com 241 e 1 145 | same | |
| POLÍTICAS DE VISITADOS exata e dominância | same | |
| barras BFS × DFS em S2 e S3 na ordem do Merge Sort, com os números | same | com a tecla E "execuções" (AD-036, aprovado) |
| ORDENAÇÃO com abas aleatória/ordenada/inversa/poucos valores e a tabela C e M por n | same | |
| USO DE IA GENERATIVA com três linhas | same | com "1 a 3 de 35" e setas de página (AD-036) |

### `captures/instrucoes-3.running.png`

| Element | Result | Picture draws |
| --- | --- | --- |
| abas Fase 1…Fase 5 com Fase 3 sublinhada | same | |
| manchete "O Mapa das Seções", objetivo, SELO 3 Rota e COMANDOS | same | |
| REGRAS com a resposta do jogo | same | 8 regras em linhas menores (AD-036, aprovado) |
| resposta da regra de revisita: ACEITO · olho JÁ EXPLORADO | same | rodada 1: sem o olho (differs - drawing); rodada 2 em 3824aaa: com o olho |
| EXEMPLO EM S0: mapa, energia 0 de 4, as cinco jogadas com o resultado e TRILHA | same | |
| controles Reproduzir do início, Avançar, Pular para o fim, Velocidade e "jogada 5 de 5" | same | |
