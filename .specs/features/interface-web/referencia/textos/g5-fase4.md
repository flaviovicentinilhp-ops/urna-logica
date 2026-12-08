# Textos de tela do grupo g5-fase4 (Fase 4, O Cofre dos Estados)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento, do sistema comum ou do domínio e estão aqui só para rastrear. Telas:
`a-inicial` = fase4-a-inicial (captura 18), `a-resposta` = fase4-a-resposta (captura 19) e `b-rl` =
fase4-b-rl (captura 20). Os motivos de recusa são literais do domínio e a tela nunca os escreve por
conta própria (AD-008): vêm de `motivo` e de `saidas[].motivo` na resposta da API. Os números saem
de `tasks.md` (T-F4-01, T-F4-09, T-AVL-04), do `design.md` (§4.4, §7.2 a §7.4, §8.3 e §8.4) e do
plano (critérios 182 a 196); o que não está escrito neles foi recalculado num rascunho do grupo
pelas regras do design e conferido com o oráculo (ver o comentário de cada HTML).

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| a-inicial, a-resposta, b-rl | Fase 4 · O Cofre dos Estados | sobretítulo da faixa (o CSS põe em versal) | EP §8, título (ep.txt, linha 456), com o "·" das decisões do orquestrador §3 |
| a-inicial, a-resposta, b-rl | Parte A · Parte B | abas sublinhadas da faixa | `design.md` §8.4; identidade §5 ("partes A e B da Fase 4"); AD-015 (abas livres) |
| a-inicial, a-resposta, b-rl | Parte da Fase 4 | rótulo do grupo de abas (leitor de tela) | novo |
| a-inicial, a-resposta, b-rl | 0 de 5 selos · Selos: 0 de 5. Cofre fechado. | selos da faixa | sistema (g0) |
| a-inicial, a-resposta, b-rl | Esc menu · ? ajuda · P projetor | comandos da faixa | sistema (g0) |
| a-inicial, a-resposta, b-rl | Desfazer (U) · Reiniciar (R) | controles do rodapé | sistema (g0); identidade §10 |
| a-inicial, a-resposta, b-rl | Progresso | sobretítulo do pé da coluna | novo (no lugar de "Estado", que na Fase 4 se confundiria com os estados do par) |
| a-inicial, a-resposta, b-rl | Últimas ações | sobretítulo do histórico | Fases 1 a 3; plano L26 |
| a-inicial | Urna Lógica · Fase 4, Parte A, par 1 de 6 | título da página | novo |
| a-inicial | Dois estados que parecem iguais. | manchete | novo, com o enigma "O estado que parece igual" (EP §8.2; `design.md` §8.3) |
| a-inicial | Nos dois, o personagem está em E, com energia 2. Eles recebem a mesma chave? | lede | novo, com o par 1 do `design.md` §8.3 (T-F4-01) |
| a-inicial, a-resposta | Regra | sobretítulo do callout | identidade §5 |
| a-inicial | A chave reúne posição (pos), pistas (P), portas liberadas (L), cadeia (k) e energia (e). O caminho até o estado não entra nela. | texto do callout antes da resposta | novo, com `s = (pos, P, L, k, e)` e a chave do `design.md` §7.4 e o "caminho não entra na chave" do §8.3 |
| a-resposta | Na chave, pos é o índice do local (A = 0 … F = 5); P soma AUT = 1 e SEQ = 2; L soma AUT@DF = 1 e AUT@EF = 2. O caminho não entra nela. | texto do callout depois da resposta: como a chave vira número | novo (correção do juiz de design, rodada 1); pesos pela chave do `design.md` §7.4 com D15 (`indice(pos)` = posição na lista ordenada de vértices; bit 2^i para o i-ésimo valor de pista ou id de porta, em ordem crescente), refeitos no rascunho do grupo e conferidos no oráculo; "o caminho não entra na chave" do §8.3 |
| a-inicial | par 1 de 6 · cenário S1 · pares certos: 0 de 6 | linha do progresso | novo; seis pares no `design.md` §8.3; `parte_a.acertos` (plano, Surface) |
| a-inicial | nenhuma ação ainda | histórico vazio | mesmo texto da Fase 1 (g1) |
| a-inicial, a-resposta | Par 1 de 6: dois estados do cenário S1 | rótulo do palco (leitor de tela) | novo |
| a-inicial, a-resposta | Parte A · O estado que parece igual · par 1 de 6 | sobretítulo do palco | `design.md` §8.4 (nome da Parte A) e §8.3 (seis pares) |
| a-inicial, a-resposta | cada estado aparece como (posição, pistas, energia) | nota do palco | enxerto da C (AD-011) |
| a-inicial, a-resposta | Estado 1 · Estado 2 | sobretítulo de cada cartão | novo; os nomes dos botões de RESPONDER_F (critério 189) |
| a-inicial, a-resposta | (E,{SEQ},e2) · (E,{AUT,SEQ},e2) | rótulos dos estados | tasks.md T-F4-01; `design.md` §8.3; critério 194 |
| a-inicial, a-resposta | pela rota A → B → A → C → E · pela rota A → B → D → C → E | rota de cada estado | critérios 182 e 194 (rotas A-B-A-C-E e A-B-D-C-E) |
| a-inicial, a-resposta | chave | rótulo da chave | novo |
| a-inicial, a-resposta | pos · P · L · k · e | letras sob os dígitos da chave | `design.md` §7.4 (`s = (pos, P, L, k, e)`) |
| a-inicial | (?,?,?,?,?) | chave oculta | novo; critério 194 ("as chaves ocultas") |
| a-inicial | a chave aparece depois da resposta | nota sob a chave oculta | novo |
| a-inicial | chave oculta até a resposta | rótulo da chave oculta (leitor de tela) | novo |
| a-inicial, a-resposta | início · destino · pista AUT · pista SEQ · AUT@DF · AUT@EF · A a F | rótulos do mapa pequeno | sistema (README, mapa S1); cenário S1 (`design.md` §7.2) |
| a-inicial | Mapa do cenário S1 no estado 1: rota A-B-A-C-E em cinza; personagem em E; portas AUT@DF e AUT@EF fechadas. | rótulo do mapa 1 (leitor de tela) | novo |
| a-inicial | Mapa do cenário S1 no estado 2: rota A-B-D-C-E em cinza; personagem em E; portas AUT@DF e AUT@EF liberadas. | rótulo do mapa 2 (leitor de tela) | novo |
| a-inicial | mesma chave? | pergunta do rodapé | critério 194 |
| a-inicial | Mesma chave (S) · Chaves diferentes (N) | botões de resposta | critério 189 |
| a-inicial | Respostas e ações da fase | rótulo do rodapé (leitor de tela) | novo |
| a-inicial | Fase 4, Parte A, par 1 de 6. Estado 1: (E,{SEQ},e2), pela rota A-B-A-C-E. Estado 2: (E,{AUT,SEQ},e2), pela rota A-B-D-C-E. Mesma chave? | região `aria-live` | novo |
| a-resposta | Urna Lógica · Fase 4, Parte A, resposta do par 1 | título da página | novo |
| a-resposta | Só o estado 2 entra em F. | manchete | novo, com "qual dos dois permite entrar em F" (`design.md` §8.4) e os sucessores [C] × [C, F] (§8.3) |
| a-resposta | ACEITO | resultado da última resposta | domínio (identidade §5) |
| a-resposta | As chaves diferem em P e L: a pista AUT, coletada em D, liberou as portas AUT@DF e AUT@EF. | explicação | novo, com a regra de S1 (`design.md` §7.2 e §7.3) e o par do §8.3 |
| a-resposta | par 1 de 6 · cenário S1 · pares certos: 1 de 6 | linha do progresso | novo; as duas respostas do par 1 estão certas na rota |
| a-resposta | Estado 2 · entra em F ← topo | última ação (RESPONDER_F 2) | novo; o verbo é o do botão (critério 189); "← topo" das Fases 1 e 3 |
| a-resposta | Chaves diferentes · par 1 | penúltima ação (RESPONDER_CHAVE diferente) | novo; o verbo é o do botão (critério 189) |
| a-resposta | (4,2,0,0,2) · (4,3,3,0,2) | chaves reveladas | tasks.md T-F4-01; critério 195 |
| a-resposta | chave (4,2,0,0,2): P e L diferem da chave do outro estado | rótulo da chave 1 (leitor de tela) | novo |
| a-resposta | chave (4,3,3,0,2): P e L diferem da chave do outro estado | rótulo da chave 2 (leitor de tela) | novo |
| a-resposta | posição E · pistas {SEQ} · nenhuma porta liberada · cadeia 0 · energia 2 | chave lida parte por parte, estado 1 | novo, no padrão do estado decodificado (enxerto da B) e da Fase 3 |
| a-resposta | posição E · pistas {AUT,SEQ} · portas AUT@DF e AUT@EF liberadas · cadeia 0 · energia 2 | chave lida parte por parte, estado 2 | idem |
| a-resposta | movimentos válidos: [C] · movimentos válidos: [C, F] | movimentos de cada estado | critério 195; `design.md` §8.3 |
| a-resposta | F: porta AUT@EF fechada (requer AUT) | motivo do vizinho recusado no estado 1 | literal do domínio (AD-008), conferido no oráculo |
| a-resposta | Mapa do cenário S1 no estado 1: rota A-B-A-C-E em cinza; personagem em E; portas AUT@DF e AUT@EF fechadas. Movimentos válidos: C. | rótulo do mapa 1 (leitor de tela) | novo |
| a-resposta | Mapa do cenário S1 no estado 2: rota A-B-D-C-E em cinza; personagem em E; portas AUT@DF e AUT@EF liberadas. Movimentos válidos: C e F. | rótulo do mapa 2 (leitor de tela) | novo |
| a-resposta | Próximo par (→) | botão principal | novo, com PROXIMO_PAR (plano, Surface; D19) e a tecla → da identidade §10 |
| a-resposta | Ações da fase | rótulo do rodapé (leitor de tela) | novo |
| a-resposta | ACEITO. Chaves diferentes: (4,2,0,0,2) e (4,3,3,0,2), que diferem em P e L. Movimentos válidos: [C] no estado 1 e [C, F] no estado 2; só o estado 2 entra em F. | região `aria-live` | novo |
| b-rl | Urna Lógica · Fase 4, Parte B, caso RL recusado como LL | título da página | novo |
| b-rl | Não é LL: o caso é RL. | manchete | novo, com os critérios 183 e 196 |
| b-rl | BLOQUEADO | resultado da última resposta | domínio (identidade §5) |
| b-rl | Por que foi recusado | sobretítulo do callout | identidade §5 |
| b-rl | fb(10) = −2 e fb(30) = +1 → caso RL | motivo da recusa | literal do domínio: tasks.md T-F4-09; critérios 183 e 196 |
| b-rl | A chave 20 desceu à direita do 10 e depois à esquerda do 30: direita e esquerda, RL. | explicação | novo, com o caminho [10, 30] da inserção de 20 (`design.md` §4.4, refeito no rascunho do grupo) |
| b-rl | próximo passo: escolha de novo a rotação | próximo passo | novo, com "tentativas ilimitadas" (`design.md` §8.4); componente do sistema (enxerto da B) |
| b-rl | sequência 4 de 5 · rotação pendente no nó 10 | linha do progresso | novo; cinco sequências: as quatro do `design.md` §4.4 e as chaves da BFS de S0 (§8.4; plano L4) |
| b-rl | Inserir 20 ← topo · Inserir 30 · Inserir 10 · LR · nó 30 · Inserir 20 | últimas ações (as 5 primeiras do histórico) | novo; verbos dos botões; plano L26; a resposta recusada (LL) não entra no histórico |
| b-rl | Sequência 4 de 5 na árvore AVL, antes da rotação | rótulo do palco (leitor de tela) | novo |
| b-rl | Parte B · O cofre se reorganiza · sequência 4 de 5 | sobretítulo do palco | `design.md` §8.4 (nome da Parte B) |
| b-rl | 10 → 30 → 20 | chaves da sequência, na ordem | `design.md` §4.4; critério 196 |
| b-rl | as três já entraram, nessa ordem; a última foi 20 | nota da sequência | novo |
| b-rl | Árvore AVL · antes da rotação | legenda da árvore | novo; o retrato de `desbalanceado.nos` (AD-005) |
| b-rl | h 3 · fb −2 · h 2 · fb +1 · h 1 · fb 0 · h 0 | altura e fator de cada nó e das subárvores vazias | fb(10) e fb(30): tasks.md T-AVL-04 e T-F4-09; os demais refeitos no rascunho do grupo pelo `design.md` §4.4 e conferidos no oráculo |
| b-rl | desbalanceado | alerta do nó 10, com o ícone recusa | novo, com identidade §6 e §9.6 |
| b-rl | h: altura (folha 1, vazio 0) · fb = h(esquerda) − h(direita) | nota da árvore | `design.md` §4.4 |
| b-rl | Árvore AVL antes da rotação: raiz 10 com h 3 e fb −2, desbalanceada; filho direito 30 com h 2 e fb +1; 20, filho esquerdo de 30, com h 1 e fb 0. A subárvore esquerda de 10 e a direita de 30 estão vazias, com h 0. | rótulo da árvore (leitor de tela) | novo |
| b-rl | Casos de rotação | título do painel | novo |
| b-rl | pelo fb do nó desbalanceado e do filho do lado mais alto | nota do painel | novo, com a regra pelo filho do `design.md` §4.4 |
| b-rl | LL fb +2 e fb(esq) > 0 · RR fb −2 e fb(dir) < 0 · LR fb +2 e fb(esq) < 0 · RL fb −2 e fb(dir) > 0 | casos e regra pelo filho | `design.md` §4.4 |
| b-rl | identificado · falta | situação de cada caso | novo, com `parte_b.identificadas` (plano, Surface) |
| b-rl | selo 4: um acerto de cada caso e a Parte A toda certa | nota do selo | AD-015; `design.md` §8.4 |
| b-rl | qual rotação? | pergunta do rodapé | novo |
| b-rl | LL (1) · RR (2) · LR (3) · RL (4) | botões de resposta | critério 193 (teclas 1 a 4); `design.md` §8.4 |
| b-rl | Inserir próxima (I) | botão inativo durante o desbalanceamento | novo, com INSERIR_PROXIMA (plano, Surface) e L4 (durante um desbalanceamento só IDENTIFICAR_ROTACAO é aceita) |
| b-rl | Identificação da rotação e ações da fase | rótulo do rodapé (leitor de tela) | novo |
| b-rl | BLOQUEADO: fb(10) = −2 e fb(30) = +1 → caso RL. Sequência 4 de 5: 10, 30 e 20 inseridas; nó 10 desbalanceado, à espera da rotação. | região `aria-live` | novo, no formato da identidade §10 |
