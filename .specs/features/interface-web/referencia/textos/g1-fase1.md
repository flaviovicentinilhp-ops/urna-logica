# Textos de tela do grupo g1-fase1 (Fase 1, O Arquivo Embaralhado)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento, do sistema comum ou do domínio e estão aqui só para rastrear. Os textos do
domínio (motivos de recusa, aviso de sucesso, "fase concluída") são literais do catálogo `MENSAGENS`
da Fase 1 (decisão D18; T06 no plano do núcleo) e nunca mudam na tela (AD-008). Os números
(ordens, C e M, posição do erro) saem de `tasks.md` (T-REGV-05, T-ORD-03, T-ORD-04, T-ORD-09), do
design §5.5 e do plano (critérios 137 a 139), refeitos pelo rascunho do grupo e conferidos no
oráculo. Telas: `inicial` = fase1-inicial, `erro-zona` = fase1-erro-zona, `comparar` =
fase1-comparar, `sucesso` = fase1-sucesso.

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| inicial, erro-zona, comparar, sucesso | Fase 1 · O Arquivo Embaralhado | sobretítulo da faixa (versal) | EP §5 (ep.txt, linha 215); plano, critério 136 |
| inicial, erro-zona, comparar | 0 de 5 selos | contagem dos selos | sistema (g0) |
| sucesso | 1 de 5 selos | contagem dos selos | sistema (g0), com `selos` [1] |
| inicial, erro-zona, comparar | Selos: 0 de 5. Cofre fechado. | rótulo dos selos para leitor de tela | sistema (g0) |
| sucesso | Selos: 1 de 5. Cofre fechado. | rótulo dos selos para leitor de tela | sistema (g0), com `selos` [1] |
| inicial, erro-zona, comparar, sucesso | menu · ajuda · projetor (teclas Esc, ? e P) | comandos da faixa | sistema (g0); identidade §10 |
| inicial | O arquivo chegou fora de ordem. | manchete | novo, adaptado da 1ª frase da abertura (ep.txt, linha 217) |
| inicial | A sequência original foi perdida. Antes de investigar, precisamos organizar os dados sem perder nenhum registro. | lede | EP, abertura da Fase 1 (ep.txt, linhas 218 e 219), sem alteração |
| inicial | Regra | sobretítulo do callout | identidade §5 ("REGRA") |
| inicial | A auditoria só aceita o lote quando os registros estiverem ordenados por zona, depois por seção e, em caso de empate, por horário. | texto do callout Regra | EP §5.3, enigma (ep.txt, linhas 263 e 264), 1ª frase sem alteração |
| inicial | próximo passo: escolha o critério antes de ordenar | próximo passo (ícone seta) | "próximo passo:" do sistema (enxerto da B) + `motivo` da saída ORDENAR (domínio) |
| comparar | próximo passo: escolha o algoritmo antes de ordenar | próximo passo (ícone seta) | "próximo passo:" do sistema (enxerto da B) + `motivo` da saída ORDENAR (domínio) |
| inicial, erro-zona, comparar, sucesso | Estado | sobretítulo do bloco do estado | sistema (g0), como na Fase 3 |
| inicial | semente 2026 · critério nenhum · algoritmo nenhum | linha do estado | novo, com `estado`; "nenhum" como na tela de texto (T06 no plano do núcleo) |
| erro-zona | semente 2026 · critério zona · algoritmo Merge | linha do estado | novo, com `estado` |
| comparar | semente 2026 · critério zona, seção, horário · algoritmo nenhum | linha do estado | novo, com `estado` |
| sucesso | semente 2026 · critério zona, seção, horário · algoritmo Merge | linha do estado | novo, com `estado` |
| sucesso | fase concluída | nota na ponta direita do rodapé depois do OBJETIVO: o `motivo` das saídas recusadas, que as ações com aria-disabled citam em aria-describedby | domínio (AD-014; catálogo `MENSAGENS`; núcleo, critério 112), lido das saídas (plano, critério 26) |
| inicial, erro-zona, comparar, sucesso | Últimas ações | sobretítulo do histórico | fases 2 e 3 (g2 e g3); plano, L26 |
| inicial, comparar | nenhuma ação ainda | histórico vazio | Fase 3 (g3) |
| erro-zona, sucesso | Ordenar | item do histórico (topo) | a ação empilhada (`ORDENAR`, design §5.7), sem parâmetros |
| (regra; não aparece nestas capturas) | Reembaralhar · semente 2027 | item do histórico de um `REEMBARALHAR` | novo: a ação empilhada com a semente dela |
| erro-zona, sucesso | ← topo | ponteiro do topo da pilha do desfazer | sistema (`.ponteiro`), como na Fase 3 |
| inicial, erro-zona, comparar, sucesso | Critério | rótulo versal das abas do critério | novo (design §5.7; EP §5.2: "permitir escolher o algoritmo e o critério") |
| inicial, erro-zona, comparar, sucesso | Algoritmo | rótulo versal das abas do algoritmo | novo (design §5.7; EP §5.2) |
| inicial, erro-zona, comparar, sucesso | zona · zona, seção · zona, seção, horário | abas do critério (opções prontas) | design §5.7 ("opções prontas"); campos do design §5.1 em português (`secao` = seção, `timestamp` = horário) |
| inicial, erro-zona, comparar, sucesso | montar… | aba do critério personalizado | novo (design §5.7, "personalizado"; plano, critério 127) |
| inicial, erro-zona, comparar, sucesso | Bubble · Merge · Quick | abas do algoritmo | design §5.4; EP §5.2 |
| inicial, erro-zona, sucesso | posição · registro · zona · seção · horário · opção · situação | cabeçalho do vetor | novo; campos do design §5.1 (`id_registro`, `zona`, `secao`, `timestamp`, `opcao`, `status`) em português |
| inicial, erro-zona, sucesso | v[0] … v[11] | posição de cada cartão no vetor | notação de posição dos eventos (`"v[3]"`; plano, P2) |
| comparar | registro · zona · seção · horário | cabeçalho dos mini-cartões das raias | novo, como o cabeçalho do vetor |
| erro-zona | A seção quebra a ordem. | manchete | novo, a partir do `campo` de `fora_de_ordem` |
| erro-zona (regra; não aparece nestas capturas) | A zona quebra a ordem. · O horário quebra a ordem. | manchete do BLOQUEADO de Validar para os outros campos | novo, no molde da anterior |
| erro-zona | BLOQUEADO | rótulo do resultado (ícone recusa, carmim) | domínio (`resultado`); identidade §5 |
| erro-zona | Por que foi recusado | sobretítulo do callout | identidade §5 e §9.2 ("POR QUE FOI RECUSADO") |
| erro-zona | VR-0061 (02/014) antes de VR-0033 (02/009): seção | motivo da recusa | domínio, literal (identidade §9.2; T-ORD-04; plano, critério 123) |
| erro-zona | Primeiro ponto fora de ordem: v[5] e v[6]. | frase do par do erro | novo, com `a` e `b` do evento `fora_de_ordem` |
| erro-zona, sucesso | comparações · movimentações | legendas do placar (128 px) | EP §5.2 ("número de comparações/movimentações"); identidade §5 |
| comparar | Mesma entrada, três custos. | manchete | novo |
| comparar | Bubble, Merge e Quick ordenaram cópias do vetor atual. O vetor do jogo não mudou. | lede (2 linhas, para os controles de passo caberem na lateral) | novo (comparar não muda o vetor: T06 no plano do núcleo) |
| comparar | ACEITO | rótulo do resultado (ícone check) | domínio (`resultado`); identidade §5 |
| comparar | passo 81 de 81 | contador de passos no último quadro, na lateral | identidade §8.4; plano, critérios 100 e 210: a raia mais longa, a do Bubble, tem 63 + 99 = 162 eventos (T-WEB-02), agrupados 2 por passo |
| comparar | eventos da API · resultado final | selo de execução vazado, ao lado do contador | sistema (g0); plano, critério 115 |
| comparar | Reproduzir do início (Espaço) · Avançar (→) · Pular para o fim (End) · Velocidade · 0,5× · 1× · 2× · 4× | controles de passo na lateral, no último quadro (Avançar e Pular para o fim inativos; 1× marcado) | sistema (g0), como no rodapé do Resolver; identidade §8.4; plano, critério 100 |
| (regra; não aparece nestas capturas) | Pausar (Espaço) · Reproduzir (Espaço) | o mesmo botão enquanto reproduz e quando parada | plano, critério 100 |
| comparar | Bubble · Merge · Quick | nome de cada raia | design §5.4; identidade §9.2 |
| comparar | comparações · movimentações | legendas dos números de 44 px das raias | identidade §9.2; AD-012 |
| sucesso | Selo 1 recuperado: Arquivo | manchete do fecho | plano, critério 39 ("Selo N recuperado: Nome"), com o nome de `nomes_selos` (design §9) |
| sucesso | OBJETIVO | rótulo do resultado (ícone alvo) | domínio (`resultado`); identidade §5 |
| sucesso | Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado. | aviso do sucesso | domínio, catálogo `MENSAGENS` (D18; T06 no plano do núcleo) |
| inicial, erro-zona, comparar, sucesso | Desfazer (U) · Reiniciar (R) · Reembaralhar… (S) | comandos do rodapé, sob a lateral | design §5.7; plano, L24 (teclas) e critério 133 ("Reembaralhar" pede a semente); a tecla S é nova (critério 40: atalho ao lado de todo botão) e espera um AD na L24 |
| inicial, erro-zona, comparar, sucesso | Ordenar (O) · Validar (V) · Comparar algoritmos (C) | ações do rodapé, sob o palco | design §5.7; plano, L24 e critérios 129, 130 e 132 |
| inicial, erro-zona, comparar, sucesso | Ações da fase | rótulo do rodapé para leitor de tela | novo, como na Fase 3 |
| inicial | Fase 1, O Arquivo Embaralhado. Alerta: o arquivo de registros chegou fora de ordem. A sequência original foi perdida. Antes de investigar, precisamos organizar os dados sem perder nenhum registro. | região `aria-live` | EP, abertura (ep.txt, linhas 217 a 219), com o nome da fase antes |
| erro-zona | BLOQUEADO: VR-0061 (02/014) antes de VR-0033 (02/009): seção | região `aria-live` | identidade §10 (resultado e motivo) |
| comparar | ACEITO: Bubble com 63 comparações e 99 movimentações; Merge com 27 e 88; Quick com 54 e 95. | região `aria-live` | novo, com `ultima_comparacao` (T-ORD-09) |
| sucesso | OBJETIVO: Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. Selo 1 recuperado. | região `aria-live` | identidade §10 (resultado e aviso) |
| inicial | Abertura da fase, regra e estado | rótulo da lateral para leitor de tela | novo |
| erro-zona, sucesso | Resultado da validação, contadores e estado | rótulo da lateral para leitor de tela | novo |
| comparar | Resultado da comparação e estado | rótulo da lateral para leitor de tela | novo |
| inicial | Escolhas e vetor de registros embaralhado com a semente 2026 | rótulo do palco para leitor de tela | novo |
| erro-zona | Vetor ordenado pelo Merge só por zona, com o primeiro par fora da regra de auditoria | rótulo do palco para leitor de tela | novo |
| comparar | Comparar algoritmos: três raias sobre o mesmo vetor | rótulo do palco para leitor de tela | novo |
| sucesso | Vetor na ordem de auditoria: zona, seção e horário | rótulo do palco para leitor de tela | novo |
| inicial, erro-zona, sucesso | Vetor v com 12 registros, de v[0] a v[11] | rótulo da lista do vetor | novo |
| inicial, erro-zona, sucesso | v[i]: VR-…, zona …, seção …, horário …, opção …, SITUAÇÃO | rótulo de cada cartão para leitor de tela | novo, com os campos do registro (design §5.1) |
| erro-zona | …, primeiro par fora de ordem | final do rótulo dos cartões v[5] e v[6] | novo |
| comparar | Três raias: Bubble, Merge e Quick ordenaram cópias do mesmo vetor | rótulo do grupo das raias | novo |
| comparar | Vetor final do Bubble · do Merge · do Quick | rótulo da lista de cada raia | novo |
| comparar | VR-…, zona …, seção …, horário … | rótulo de cada mini-cartão para leitor de tela (os quatro campos também estão escritos no cartão) | novo, com os campos do registro (design §5.1) |
