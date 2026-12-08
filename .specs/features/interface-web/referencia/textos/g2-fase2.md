# Textos de tela do grupo g2-fase2 (Fase 2, A Central de Triagem)

Uma linha por texto, com a tela onde aparece. "Novo" é texto escrito para estas telas; os outros
vêm de um documento ou do domínio e estão aqui só para rastrear. Telas: `fase2-inicial` (I),
`fase2-armadilha` (A) e `fase2-vitoria` (V). Os motivos de recusa são os literais do catálogo
`MENSAGENS` da Fase 2 (plano `nucleo`, critério 3.22); a tela nunca os escreve por conta própria:
eles vêm de `motivo` e de `saidas[].motivo` na resposta da API.

| Tela | Texto | Papel | Origem |
|---|---|---|---|
| I, A, V | Fase 2 · A Central de Triagem | sobretítulo da faixa | EP §6, título (ep.txt, linha 289), com o "·" das decisões do orquestrador §3 |
| I, A | 0 de 5 selos | contagem dos selos | sistema (g0) |
| V | 1 de 5 selos | contagem dos selos, com o 2º ponto cheio | sistema (g0); `selos [2]` |
| I | Os registros foram organizados. | manchete | EP §6, abertura (ep.txt, linha 291); 1ª frase do `aviso` de `iniciar` |
| I | Agora precisamos movimentar as evidências sem quebrar a sequência de processamento. Atenção: algumas ações podem ser desfeitas; outras obedecem à ordem de chegada. | lede | EP §6, abertura (ep.txt, linhas 292 e 293) |
| I | Regra | sobretítulo do callout | identidade §5 |
| I | Montar a custódia na sequência E2 → E4 → E1 → E6 e terminar com a fila e a pilha vazias. | callout | novo, com o EP §6.3 (ep.txt, linha 328) e a vitória do design §6.1 |
| A | A pilha só devolve o topo. | manchete da recusa de Retirar | novo (LIFO; design §6.1, "a pilha mostra o LIFO na prática") |
| A | BLOQUEADO | resultado | sistema (identidade §9.4) |
| A | Por que foi recusado | sobretítulo do callout | identidade §5 |
| A | topo E3 não é a esperada (E4) | callout e situação de Retirar | domínio (design §6.1; plano `nucleo`, 3.7 e 3.22; T-F2-04; capturas-28, linha 7) |
| A | E3 entrou por último e ficou por cima de E1. | corpo de apoio | novo, com o design §6.1 ("guardar E3 por cima de E1 enterra E1") |
| V | Selo 2 recuperado: Custódia | manchete | plano `interface-web`, critério 39 ("Selo <i> recuperado: <nome>"); nome do selo 2 no design §9 |
| V | OBJETIVO | resultado | sistema (identidade §9.4) |
| V | A lista de custódia ficou igual ao alvo, com a fila e a pilha vazias. | corpo de apoio | novo, com a vitória do design §6.1 |
| I, A, V | Estado | sobretítulo | sistema e Fase 1 (g1) |
| I | frente E1 · pilha vazia · esperada E2 | consulta da fase | novo formato do que `consultar` mostra (plano `nucleo`, 3.56); "pilha vazia" é literal do domínio |
| A | frente E4 · topo E3 · esperada E4 | consulta da fase | novo formato (plano `nucleo`, 3.56) |
| V | fila vazia · pilha vazia · esperada: nenhuma (cadeia completa) | consulta da fase | literais do domínio (plano `nucleo`, 3.22 e 3.55) |
| I, A | Últimas ações | sobretítulo do histórico | novo, com a identidade §4 ("últimas ações") |
| V | Últimas ações · 5 de 7 | sobretítulo do histórico | novo; as 5 primeiras de `historico` (L26) de 7 registros |
| I | nenhuma ação ainda | histórico vazio | novo |
| I, A, V | topo → | ponteiro do topo da pilha (na base quando ela está vazia) | sistema (`.ponteiro`, "topo") |
| A, V | ← topo | ponteiro depois da ação mais recente do histórico | Fases 1 e 3 (g1 e g3) |
| A | Guardar E3 · fila → pilha / Aceitar E2 · fila → lista / Guardar E1 · fila → pilha | itens do histórico, do topo para a base | novo formato: verbo do botão, item, `de` → `para` do registro |
| V | Aceitar E6 · fila → lista / Retirar E1 · pilha → lista / Arquivar E5 · fila → arquivo / Aceitar E4 · fila → lista / Arquivar E3 · fila → arquivo | itens do histórico, do topo para a base | novo formato, como acima |
| I, A, V | Fila de entrada | nome da estrutura | EP §6.3 (ep.txt, linha 327) |
| I, A, V | entra pelo fim, sai pela frente | regra da fila | sistema (g0, Resolver: "fila: entra pelo fim, sai pela frente") |
| I, A, V | frente → · ← fim | ponteiros da fila | identidade §9.3 |
| I, A, V | Pilha temporária | nome da estrutura | design §6.1; "pilha temporária cheia" do domínio |
| I, A, V | entra e sai pelo topo | regra da pilha | novo |
| I, A, V | vaga | vaga livre da pilha | novo, com a identidade §9.3 ("três vagas") |
| I, A, V | base | fundo da pilha | novo |
| I, A, V | Lista de custódia | nome da estrutura | EP §6.3 (ep.txt, linha 328) |
| I, A, V | duplamente ligada: cada nó liga ao próximo e ao anterior | regra da lista | novo; o EP §6.2 pede dizer se a lista é simples ou duplamente ligada |
| I, A, V | início → · ← fim | ponteiros da lista | identidade §9.3 ("início e fim marcados") |
| I, V | vazia | fila ou lista sem itens | plano `nucleo`, 3.55 (lista "vazia") |
| I, A, V | alvo | rótulo do alvo | design §6.1 (alvo `T`) |
| I, A | esperada | legenda do item esperado do alvo | design §6.1 (`esperada`) |
| I, A, V | Arquivo | nome da estrutura | design §6.1 |
| I, A, V | só evidências fora da cadeia, na ordem de entrada | regra do arquivo | novo, com o design §6.1 (ARQUIVAR exige frente fora do alvo; `inserir_fim`) |
| I, A | vazio | arquivo sem itens | plano `nucleo`, 3.55 (arquivo "vazio") |
| I, A, V | Desfazer · Reiniciar | botões, teclas U e R | sistema e Fase 1 (g1) |
| I, A, V | Há saída? | botão da dica, tecla H | identidade §9.3; plano `interface-web`, critério 158 |
| I, A, V | Aceitar · Guardar · Arquivar · Retirar | botões das ações, teclas A, G, Q e T | ações do design §6.1; teclas do plano `interface-web`, critério 159 |
| I, A, V | fila → lista · fila → pilha · fila → arquivo · pilha → lista | efeito de cada ação | design §6.1 (efeito), com os nomes `de` e `para` do evento `transferir` |
| I, A | livre | situação de uma saída aceita | novo, como as saídas "livres" da Fase 3 (capturas-28, linha 9) |
| I | E1 não é a próxima da cadeia (esperada: E2) | situação de Aceitar | domínio (design §6.1; plano `nucleo`, 3.22) |
| I | E1 pertence à cadeia; não pode ser arquivada | situação de Arquivar | domínio (design §6.1; plano `nucleo`, 3.22) |
| I | pilha vazia | situação de Retirar | domínio (plano `nucleo`, 3.22) |
| A | E4 pertence à cadeia; não pode ser arquivada | situação de Arquivar | domínio (design §6.1; plano `nucleo`, 3.22) |
| V | fase concluída | situação das quatro ações | domínio (AD-014; plano `nucleo`, 3.50) |
| I | Fase 2, A Central de Triagem. Os registros foram organizados. Agora precisamos movimentar as evidências sem quebrar a sequência de processamento. Atenção: algumas ações podem ser desfeitas; outras obedecem à ordem de chegada. | anúncio `aria-live` | EP §6, abertura, no molde da Fase 1 (g1) |
| A | BLOQUEADO: topo E3 não é a esperada (E4) | anúncio `aria-live` | plano `interface-web`, critério 80 |
| V | OBJETIVO | anúncio `aria-live` | plano `interface-web`, critério 80 (sem motivo nem aviso) |
| I | Abertura, regra e estado | rótulo da lateral (leitor de tela) | novo |
| A, V | Conclusão, resultado e estado | rótulo da lateral (leitor de tela) | Fase 1 (g1) |
| I, A, V | Estruturas da Central de Triagem · Ações da fase | rótulos do palco e do rodapé (leitor de tela) | novo; "Ações da fase" da Fase 1 (g1) |
| I, A, V | Fila, da frente para o fim · Lista de custódia, do início para o fim · Arquivo, na ordem de entrada | rótulos das listas (leitor de tela) | novo |
| I, V | Pilha temporária, do topo para a base: 3 vagas livres | rótulo da pilha (leitor de tela) | novo |
| A | Pilha temporária, do topo para a base: 1 vaga livre, E3 no topo, E1 na base · E3, recusado | rótulos da pilha e do cartão em jogo (leitor de tela) | novo |
