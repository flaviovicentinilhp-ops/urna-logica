# Interface web verification

**Verdict**: PASS
**Proofs**: `proofs.md` at HEAD (check_proofs.py rodado depois do último commit; 264 checks e o Build)
**Verifier**: independent sub-agent (author != verifier)

Escopo: o plano `interface-web` inteiro (264 checks: 125 por teste, 28 por captura e 111 por walk), do
primeiro commit da web até HEAD. A tabela traz todo check com a prova; 21 foram julgados um a um, com peso nos `walk`
(C105, C107, C109, C113 e C116 percorridos pelo Verifier no Chrome sem janela, porta 8781 em diante) e
nas telas (as 28 em `screens.md`). Os outros mostram "not sampled": a prova deles está verde em
`proofs.md`.

Conferências do Verifier: `python3 -m urna_logica --porta 8782 --sem-navegador` aberto no Chrome sem
janela em 11 rotas (menu, as cinco fases, Resolver de S2, Instruções, Resultados e Cofre): 41 pedidos,
nenhum fora de 127.0.0.1, nenhum erro de console; Ctrl+C sai com código 0 e nenhum processo do Verifier
ficou rodando. Defeito plantado na API (Cofre aberto com 4 selos): `test_web_fase5` falhou. Exemplo
próprio do C107, fora das capturas: S0, S2 e S3 (com eventos agrupados), 0 diferenças.

## Checks

| Check | Test | Holds |
| --- | --- | --- |
| C1 | `tests/test_web_servidor.py` `test_c001` | not sampled - proof green in proofs.md |
| C2 | `tests/test_web_servidor.py` `test_c002` | yes - 8765 presa por socket do teste, escuta exata em 127.0.0.1:8766, endereço escrito e navegador chamado com ele; pula se a 8766 estiver ocupada na máquina |
| C3 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C4 | `tests/test_web_servidor.py` `test_c004` | not sampled - proof green in proofs.md |
| C5 | `tests/test_web_servidor.py` `test_c005` | yes - texto exato "porta 9000 ocupada", código 1, nenhuma escuta e navegador não chamado |
| C6 | `tests/test_web_servidor.py` `test_c006` | not sampled - proof green in proofs.md |
| C7 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C8 | `tests/test_web_servidor.py` `test_c008` | not sampled - proof green in proofs.md |
| C9 | `tests/test_web_servidor.py` `test_c009` | not sampled - proof green in proofs.md |
| C10 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C11 | `tests/test_web_servidor.py` `test_c011` | not sampled - proof green in proofs.md |
| C12 | `tests/test_web_servidor.py` `test_c012` | not sampled - proof green in proofs.md |
| C13 | `tests/test_web_servidor.py` `test_c013` | not sampled - proof green in proofs.md |
| C14 | `tests/test_web_servidor.py` `test_c014` | not sampled - proof green in proofs.md |
| C15 | `tests/test_web_servidor.py` `test_c015` | not sampled - proof green in proofs.md |
| C16 | `tests/test_web_servidor.py` `test_c016` | not sampled - proof green in proofs.md |
| C17 | `tests/test_web_servidor.py` `test_c017` | not sampled - proof green in proofs.md |
| C18 | `tests/test_web_servidor.py` `test_c018` | not sampled - proof green in proofs.md |
| C19 | `tests/test_web_servidor.py` `test_c019` | not sampled - proof green in proofs.md |
| C20 | `tests/test_web_servidor.py` `test_c020` | not sampled - proof green in proofs.md |
| C21 | `tests/test_web_servidor.py` `test_c021` | not sampled - proof green in proofs.md |
| C22 | `tests/test_web_servidor.py` `test_c022` | not sampled - proof green in proofs.md |
| C23 | `tests/test_web_servidor.py` `test_c023` | not sampled - proof green in proofs.md |
| C24 | `tests/test_web_servidor.py` `test_c024` | not sampled - proof green in proofs.md |
| C25 | `tests/test_web_servidor.py` `test_c025` | not sampled - proof green in proofs.md |
| C26 | `tests/test_web_servidor.py` `test_c026` | not sampled - proof green in proofs.md |
| C27 | `tests/test_web_servidor.py` `test_c027` | not sampled - proof green in proofs.md |
| C28 | `tests/test_web_servidor.py` `test_c028` | not sampled - proof green in proofs.md |
| C29 | browser `abertura.running.png` (screens.md); `tests/test_web_servidor.py` `test_c029` | not sampled - proof green in proofs.md |
| C30 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C31 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C32 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C33 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C34 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C35 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C36 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C37 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C38 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C39 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C40 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C41 | `tests/test_web_servidor.py` `test_c041` | not sampled - proof green in proofs.md |
| C42 | `tests/test_web_servidor.py` `test_c042` | not sampled - proof green in proofs.md |
| C43 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C44 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C45 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C46 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C47 | `tests/test_web_fase3.py` `test_c047` | not sampled - proof green in proofs.md |
| C48 | `tests/test_web_fase3.py` `test_c048` | not sampled - proof green in proofs.md |
| C49 | `tests/test_web_fase3.py` `test_c049` | not sampled - proof green in proofs.md |
| C50 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C51 | `tests/test_web_fase3.py` `test_c051` | not sampled - proof green in proofs.md |
| C52 | `tests/test_web_fase3.py` `test_c052` | not sampled - proof green in proofs.md |
| C53 | `tests/test_web_fase3.py` `test_c053` | not sampled - proof green in proofs.md |
| C54 | `tests/test_web_fase3.py` `test_c054` | not sampled - proof green in proofs.md |
| C55 | `tests/test_web_fase3.py` `test_c055` | not sampled - proof green in proofs.md |
| C56 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C57 | `tests/test_web_fase3.py` `test_c057` | not sampled - proof green in proofs.md |
| C58 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C59 | `tests/test_web_fase3.py` `test_c059` | not sampled - proof green in proofs.md |
| C60 | `tests/test_web_fase3.py` `test_c060` | not sampled - proof green in proofs.md |
| C61 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C62 | `tests/test_web_fase3.py` `test_c062` | not sampled - proof green in proofs.md |
| C63 | `tests/test_web_fase3.py` `test_c063` | not sampled - proof green in proofs.md |
| C64 | `tests/test_web_fase3.py` `test_c064` | not sampled - proof green in proofs.md |
| C65 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C66 | `tests/test_web_fase3.py` `test_c066` | not sampled - proof green in proofs.md |
| C67 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C68 | `tests/test_web_fase3.py` `test_c068` | not sampled - proof green in proofs.md |
| C69 | `tests/test_web_fase3.py` `test_c069` | not sampled - proof green in proofs.md |
| C70 | `tests/test_web_fase3.py` `test_c070` | not sampled - proof green in proofs.md |
| C71 | `tests/test_web_fase3.py` `test_c071` | not sampled - proof green in proofs.md |
| C72 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C73 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C74 | `tests/test_web_fase3.py` `test_c074` | not sampled - proof green in proofs.md |
| C75 | `tests/test_web_fase3.py` `test_c075` | not sampled - proof green in proofs.md |
| C76 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C77 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C78 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C79 | `tests/test_web_fase3.py` `test_c079` | not sampled - proof green in proofs.md |
| C80 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C81 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C82 | `tests/test_web_fase3.py` `test_c082` | not sampled - proof green in proofs.md |
| C83 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C84 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C85 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C86 | browser `fase3-s1-inicial.running.png` (screens.md); `tests/test_web_telas.py` `test_c256` | yes - pela captura: screens.md matches (fase3-s1-inicial igual à aprovada fora do rótulo "pista AUT" 10 px ao lado); test_c256 só gera a tela; a prova de teste apontava test_web_fase3.test_c086, que não existe (achado 2) |
| C87 | browser `fase3-s1-bd.running.png` (screens.md); `tests/test_web_telas.py` `test_c256` | yes - pela captura: screens.md matches; a prova de teste apontava um teste inexistente (achado 2) |
| C88 | browser `fase3-s0-recusa.running.png` (screens.md); `tests/test_web_telas.py` `test_c256` | yes - pela captura: screens.md matches (pixel a pixel igual à aprovada); a prova de teste apontava um teste inexistente (achado 2) |
| C89 | `tests/test_web_resolver.py` `test_c089` | not sampled - proof green in proofs.md |
| C90 | `tests/test_web_resolver.py` `test_c090` | not sampled - proof green in proofs.md |
| C91 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C92 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C93 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C94 | `tests/test_web_resolver.py` `test_c094` | not sampled - proof green in proofs.md |
| C95 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C96 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C97 | `tests/test_web_resolver.py` `test_c097` | not sampled - proof green in proofs.md |
| C98 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C99 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C100 | `tests/test_web_resolver.py` `test_c100` | not sampled - proof green in proofs.md |
| C101 | `tests/test_web_resolver.py` `test_c101` | not sampled - proof green in proofs.md |
| C102 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C103 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C104 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C105 | walk (Handoff, **Walked:**) | yes - walk do Verifier: DFS de S1 no passo 7, pilha de chamadas (A,∅,e6) 1, (B,∅,e5) 4, (A,∅,e4) 7 entre base e topo, igual ao caminho pelos pais |
| C106 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C107 | walk (Handoff, **Walked:**) | yes - walk do Verifier no Chrome sem janela: manchete e lede de 186 quadros (S1 BFS e DFS e S0 DFS em todos os quadros; S2 BFS e DFS e S3 DFS por amostra, com o agrupamento de eventos) iguais à regra do critério com a manchete e o lede do AD-032; 0 diferenças. Faltava no **Walked:** (achado 3) |
| C108 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C109 | walk (Handoff, **Walked:**) | yes - walk do Verifier no passo 19 de S1: visitados 1, 4, 5, 8, 9 e fila 14, 17, 18, exatamente como o critério |
| C110 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C111 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C112 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C113 | walk (Handoff, **Walked:**) | yes - walk do Verifier: passo=19 mostra "passo 19 de 46" e "eventos da API · pausado"; sem passo, "resultado final" |
| C114 | `tests/test_web_resolver.py` `test_c114` | yes - lê as duas colunas no DOM: rota, os quatro números e o tamanho 44 px |
| C115 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C116 | walk (Handoff, **Walked:**) | yes - walk do Verifier: aria-live com o texto exato do passo 19 e do fim da BFS de S1 |
| C117 | browser `resolver-s1-bfs.running.png` (screens.md); `tests/test_web_telas.py` `test_c256` | yes - pela captura: resolver-s1-bfs igual à aprovada (diferença só de antialias); test_c256 só gera a tela; a prova de teste apontava um teste inexistente (achado 2) |
| C118 | browser `resolver-s1-bfs-passo19.running.png` (screens.md); `tests/test_web_telas.py` `test_c256` | yes - pela captura: resolver-s1-bfs-passo19 igual à aprovada, com a manchete e o lede do AD-032; prova de teste corrigida (achado 2) |
| C119 | browser `resolver-s1-lado-a-lado.running.png` (screens.md); `tests/test_web_telas.py` `test_c256` | yes - pela captura: lado a lado igual à aprovada; o número a 44 px também é lido por test_c114; prova de teste corrigida (achado 2) |
| C120 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C121 | `tests/test_web_fase1.py` `test_c121` | not sampled - proof green in proofs.md |
| C122 | `tests/test_web_fase1.py` `test_c122` | not sampled - proof green in proofs.md |
| C123 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C124 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C125 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C126 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C127 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C128 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C129 | `tests/test_web_fase1.py` `test_c129` | not sampled - proof green in proofs.md |
| C130 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C131 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C132 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C133 | `tests/test_web_fase1.py` `test_c133` | not sampled - proof green in proofs.md |
| C134 | `tests/test_web_fase1.py` `test_c134` | not sampled - proof green in proofs.md |
| C135 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C136 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C137 | `tests/test_web_fase1.py` `test_c137` | not sampled - proof green in proofs.md |
| C138 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C139 | browser `fase1-inicial.running.png` (screens.md); `tests/test_web_fase1.py` `test_c139` | not sampled - proof green in proofs.md |
| C140 | browser `fase1-erro-zona.running.png` (screens.md); `tests/test_web_fase1.py` `test_c140` | not sampled - proof green in proofs.md |
| C141 | browser `fase1-comparar.running.png` (screens.md); `tests/test_web_fase1.py` `test_c141` | not sampled - proof green in proofs.md |
| C142 | browser `fase1-sucesso.running.png` (screens.md); `tests/test_web_fase1.py` `test_c142` | not sampled - proof green in proofs.md |
| C143 | `tests/test_web_fase1.py` `test_c143` | not sampled - proof green in proofs.md |
| C144 | `tests/test_web_fase2.py` `test_c144` | not sampled - proof green in proofs.md |
| C145 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C146 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C147 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C148 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C149 | `tests/test_web_fase2.py` `test_c149` | not sampled - proof green in proofs.md |
| C150 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C151 | `tests/test_web_fase2.py` `test_c151` | not sampled - proof green in proofs.md |
| C152 | `tests/test_web_fase2.py` `test_c152` | not sampled - proof green in proofs.md |
| C153 | `tests/test_web_fase2.py` `test_c153` | not sampled - proof green in proofs.md |
| C154 | `tests/test_web_fase2.py` `test_c154` | not sampled - proof green in proofs.md |
| C155 | `tests/test_web_fase2.py` `test_c155` | not sampled - proof green in proofs.md |
| C156 | `tests/test_web_fase2.py` `test_c156` | not sampled - proof green in proofs.md |
| C157 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C158 | `tests/test_web_fase2.py` `test_c158` | not sampled - proof green in proofs.md |
| C159 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C160 | `tests/test_web_fase2.py` `test_c160` | not sampled - proof green in proofs.md |
| C161 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C162 | `tests/test_web_fase2.py` `test_c162` | not sampled - proof green in proofs.md |
| C163 | `tests/test_web_fase2.py` `test_c163` | not sampled - proof green in proofs.md |
| C164 | `tests/test_web_fase2.py` `test_c164` | not sampled - proof green in proofs.md |
| C165 | browser `fase2-inicial.running.png` (screens.md); `tests/test_web_fase2.py` `test_c165` | not sampled - proof green in proofs.md |
| C166 | browser `fase2-armadilha.running.png` (screens.md); `tests/test_web_fase2.py` `test_c166` | not sampled - proof green in proofs.md |
| C167 | browser `fase2-vitoria.running.png` (screens.md); `tests/test_web_fase2.py` `test_c167` | not sampled - proof green in proofs.md |
| C168 | `tests/test_web_s2.py` `test_c168` | not sampled - proof green in proofs.md |
| C169 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C170 | `tests/test_web_s2.py` `test_c170` | not sampled - proof green in proofs.md |
| C171 | `tests/test_web_s2.py` `test_c171` | not sampled - proof green in proofs.md |
| C172 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C173 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C174 | `tests/test_web_s2.py` `test_c174` | not sampled - proof green in proofs.md |
| C175 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C176 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C177 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C178 | browser `fase3-s2-inicial.running.png` (screens.md); `tests/test_web_s2.py` `test_c178` | not sampled - proof green in proofs.md |
| C179 | browser `fase3-s2-ja-explorado.running.png` (screens.md); `tests/test_web_s2.py` `test_c179` | not sampled - proof green in proofs.md |
| C180 | browser `fase3-s2-objetivo.running.png` (screens.md); `tests/test_web_s2.py` `test_c180` | not sampled - proof green in proofs.md |
| C181 | `tests/test_web_fase4.py` `test_c181` | not sampled - proof green in proofs.md |
| C182 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C183 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C184 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C185 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C186 | `tests/test_web_fase4.py` `test_c186` | not sampled - proof green in proofs.md |
| C187 | `tests/test_web_fase4.py` `test_c187` | not sampled - proof green in proofs.md |
| C188 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C189 | `tests/test_web_fase4.py` `test_c189` | not sampled - proof green in proofs.md |
| C190 | `tests/test_web_fase4.py` `test_c190` | not sampled - proof green in proofs.md |
| C191 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C192 | `tests/test_web_fase4.py` `test_c192` | not sampled - proof green in proofs.md |
| C193 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C194 | `tests/test_web_fase4.py` `test_c194` | not sampled - proof green in proofs.md |
| C195 | `tests/test_web_fase4.py` `test_c195` | not sampled - proof green in proofs.md |
| C196 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C197 | `tests/test_web_fase4.py` `test_c197` | not sampled - proof green in proofs.md |
| C198 | browser `fase4-a-inicial.running.png` (screens.md); `tests/test_web_fase4.py` `test_c198` | not sampled - proof green in proofs.md |
| C199 | browser `fase4-a-resposta.running.png` (screens.md); `tests/test_web_fase4.py` `test_c199` | not sampled - proof green in proofs.md |
| C200 | browser `fase4-b-rl.running.png` (screens.md); `tests/test_web_fase4.py` `test_c200` | not sampled - proof green in proofs.md |
| C201 | `tests/test_web_fase4.py` `test_c201` | not sampled - proof green in proofs.md |
| C202 | `tests/test_web_fase5.py` `test_c202` | yes - selos 1 a 3: BLOQUEADO, "falta: selo 4", sem estado nem saídas, selos [1, 2, 3] |
| C203 | `tests/test_web_fase5.py` `test_c203` | not sampled - proof green in proofs.md |
| C204 | `tests/test_web_fase5.py` `test_c204` | not sampled - proof green in proofs.md |
| C205 | `tests/test_web_fase5.py` `test_c205` | not sampled - proof green in proofs.md |
| C206 | `tests/test_web_fase5.py` `test_c206` | not sampled - proof green in proofs.md |
| C207 | `tests/test_web_fase5.py` `test_c207` | not sampled - proof green in proofs.md |
| C208 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C209 | `tests/test_web_fase5.py` `test_c209` | not sampled - proof green in proofs.md |
| C210 | `tests/test_web_fase5.py` `test_c210` | not sampled - proof green in proofs.md |
| C211 | `tests/test_web_fase5.py` `test_c211` | yes - rota completa: OBJETIVO, relatório com os 7 itens ok, eventos selo 5 e cofre aberto e /api/estado com cofre_aberto; o defeito plantado M6 (Cofre com 4 selos) fez test_web_fase5 falhar |
| C212 | `tests/test_web_fase5.py` `test_c212` | not sampled - proof green in proofs.md |
| C213 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C214 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C215 | `tests/test_web_fase5.py` `test_c215` | not sampled - proof green in proofs.md |
| C216 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C217 | `tests/test_web_fase5.py` `test_c217` | not sampled - proof green in proofs.md |
| C218 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C219 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C220 | `tests/test_web_fase5.py` `test_c220` | not sampled - proof green in proofs.md |
| C221 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C222 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C223 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C224 | `tests/test_web_fase5.py` `test_c224` | not sampled - proof green in proofs.md |
| C225 | `tests/test_web_fase5.py` `test_c225` | not sampled - proof green in proofs.md |
| C226 | `tests/test_web_fase5.py` `test_c226` | not sampled - proof green in proofs.md |
| C227 | `tests/test_web_fase5.py` `test_c227` | not sampled - proof green in proofs.md |
| C228 | `tests/test_web_fase5.py` `test_c228` | not sampled - proof green in proofs.md |
| C229 | `tests/test_web_fase5.py` `test_c229` | not sampled - proof green in proofs.md |
| C230 | `tests/test_web_fase5.py` `test_c230` | not sampled - proof green in proofs.md |
| C231 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C232 | browser `fase5-travada.running.png` (screens.md); `tests/test_web_fase5.py` `test_c232` | not sampled - proof green in proofs.md |
| C233 | browser `fase5-inicial.running.png` (screens.md); `tests/test_web_fase5.py` `test_c233` | not sampled - proof green in proofs.md |
| C234 | browser `fase5-lote-recusado.running.png` (screens.md); `tests/test_web_fase5.py` `test_c234` | not sampled - proof green in proofs.md |
| C235 | browser `fase5-consistente.running.png` (screens.md); `tests/test_web_fase5.py` `test_c235` | not sampled - proof green in proofs.md |
| C236 | browser `cofre-fechado.running.png` (screens.md); `tests/test_web_fase5.py` `test_c236` | yes - manchete exata "falta: selo 5", 4 selos cheios e o símbolo cadeado |
| C237 | browser `cofre-aberto.running.png` (screens.md); `tests/test_web_fase5.py` `test_c237` | yes - manchete exata, 5 selos e cadeado-aberto; o lede é comparado sem caixa (um pouco mais solto que a captura, sem efeito no texto) |
| C238 | `tests/test_web_resultados.py` `test_c238` | not sampled - proof green in proofs.md |
| C239 | `tests/test_web_resultados.py` `test_c239` | not sampled - proof green in proofs.md |
| C240 | `tests/test_web_resultados.py` `test_c240` | not sampled - proof green in proofs.md |
| C241 | `tests/test_web_resultados.py` `test_c241` | not sampled - proof green in proofs.md |
| C242 | `tests/test_web_resultados.py` `test_c242` | not sampled - proof green in proofs.md |
| C243 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C244 | `tests/test_web_resultados.py` `test_c244` | not sampled - proof green in proofs.md |
| C245 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C246 | `tests/test_web_resultados.py` `test_c246` | not sampled - proof green in proofs.md |
| C247 | `tests/test_web_resultados.py` `test_c247` | not sampled - proof green in proofs.md |
| C248 | `tests/test_web_resultados.py` `test_c248` | not sampled - proof green in proofs.md |
| C249 | `tests/test_web_resultados.py` `test_c249` | not sampled - proof green in proofs.md |
| C250 | `tests/test_web_resultados.py` `test_c250` | not sampled - proof green in proofs.md |
| C251 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C252 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C253 | browser `resultados.running.png` (screens.md); `tests/test_web_resultados.py` `test_c253` | not sampled - proof green in proofs.md |
| C254 | browser `instrucoes-3.running.png` (screens.md); `tests/test_web_resultados.py` `test_c254` | no at eafa435 - o teste lia só textos e não pegava a falta do olho no aviso JÁ EXPLORADO que a captura desenha (achado 1); agora confere o ícone e falha sem o conserto |
| C255 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C256 | `tests/test_web_telas.py` `test_c256` | yes - as 28 rotas dos checks, cada uma num servidor novo, em 1920 x 1080; o julgamento das telas está em screens.md |
| C257 | `tests/test_web_telas.py` `test_c257` | yes - nas 28 rotas, nenhum pedido fora da base 127.0.0.1 e nenhum erro de console; o Verifier repetiu com `python3 -m urna_logica` real (41 pedidos, 0 fora) |
| C258 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C259 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C260 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C261 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C262 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |
| C263 | `tests/test_web_teclado.py` `test_c263` | not sampled - proof green in proofs.md |
| C264 | walk (Handoff, **Walked:**) | not sampled - proof green in proofs.md |

## Findings

| Finding | Evidence | Fix | Closed |
| --- | --- | --- | --- |
| Instruções da Fase 3 desenhavam "ACEITO · JÁ EXPLORADO" sem o ícone de olho que a captura aprovada `instrucoes-3` e a Fase 3 desenham, e nenhum teste pegava | comparação de `instrucoes-3.running.png` com a captura em eafa435; `test_c254` só lia `textContent` | ícone `icone-ja-explorado` na resposta em maiúsculas de `instrucoes.js`; `test_c254` confere o ícone e falha sem o conserto | 3824aaa - C254 (teste e screens.md rodada 2) |
| 47 provas `run` do `checks.md` nomeavam testes que não existem (`test_web_progresso`, `test_web_instrucoes`, `test_web_teclado`; `test_c086`…`088` e `test_c117`…`119` da web), e `check_proofs.py` dava "no test ran" | `check_proofs.py interface-web` em eafa435: 75 linhas não verdes, 47 delas "no test ran" | provas apontadas aos módulos reais (`test_web_fase5`, `test_web_resultados`, `test_web_telas`); C86-C88 e C117-C119 ficam com a prova `browser` e `test_c256` (AD-038) | 201888f - C202-C257 verdes em proofs.md |
| C107 era prova `walk` e não constava no **Walked:**: a narração do Resolver nunca tinha sido percorrida | Handoff de `checks.md` em eafa435 | walk do Verifier em 186 quadros (S0, S1, S2 e S3, BFS e DFS), 0 diferenças; C107 entra no **Walked:** | 201888f - C107 |
