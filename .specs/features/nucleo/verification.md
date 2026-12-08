# Núcleo verification

**Verdict**: PASS
**Proofs**: `proofs.md` at HEAD (check_proofs.py rodado depois do último commit; 461 checks e o Build)
**Verifier**: independent sub-agent (author != verifier)

Escopo: o plano `nucleo` inteiro (461 checks), da base `361ceb0` até HEAD. A tabela traz todo check com
o teste que a prova seleciona; 22 foram julgados um a um (abrindo o teste e conferindo se ele falharia
com a regra errada), escolhidos onde um erro custa mais: contagens das ordenações, estabilidade, regras e
recusas da custódia, dominância e o aviso JÁ EXPLORADO, números e recusas de S3 e o limite de energia.
Os outros mostram "not sampled": a prova deles está verde em `proofs.md`.

Defeitos plantados numa cópia descartável (fora do repositório), cada um pego pelos testes do módulo:
Bubble trocando empatados (`test_ordenacao`, 2 falhas), AVL LR sem a rotação interna (`test_avl`, 1),
dominância com energia estrita (`test_dominancia` e `test_visitados`, 11), mover com energia 0
(`test_mapa`, 6), pilha com uma vaga a mais (`test_custodia`, 5) e BFS com pilha no lugar da fila
(`test_busca`, 15). Exemplos próprios, fora do plano: as três ordenações num vetor vazio (C 0, M 0, sem
erro), `primeiro_erro([])` = None, `conservado([], [])` verdadeiro e `pode_guardar` com capacidade 0
(recusa com o texto da regra). `python3 -I -B outputs/oraculo/conferencia_final.py`: 255 ok.

## Checks

| Check | Test | Holds |
| --- | --- | --- |
| C1 | `tests/test_estrutura.py` `test_c001` | not sampled - proof green in proofs.md |
| C2 | `tests/test_estrutura.py` `test_c002` | not sampled - proof green in proofs.md |
| C3 | `tests/test_estrutura.py` `test_c003` | not sampled - proof green in proofs.md |
| C4 | `tests/test_estrutura.py` `test_c004` | not sampled - proof green in proofs.md |
| C5 | `tests/test_estrutura.py` `test_c005` | not sampled - proof green in proofs.md |
| C6 | `tests/test_estrutura.py` `test_c006` | not sampled - proof green in proofs.md |
| C7 | `tests/test_estrutura.py` `test_c007` | not sampled - proof green in proofs.md |
| C8 | `tests/test_fila.py` `test_c008` | not sampled - proof green in proofs.md |
| C9 | `tests/test_fila.py` `test_c009` | not sampled - proof green in proofs.md |
| C10 | `tests/test_fila.py` `test_c010` | not sampled - proof green in proofs.md |
| C11 | `tests/test_fila.py` `test_c011` | not sampled - proof green in proofs.md |
| C12 | `tests/test_fila.py` `test_c012` | not sampled - proof green in proofs.md |
| C13 | `tests/test_fila.py` `test_c013` | not sampled - proof green in proofs.md |
| C14 | `tests/test_fila.py` `test_c014` | not sampled - proof green in proofs.md |
| C15 | `tests/test_fila.py` `test_c015` | not sampled - proof green in proofs.md |
| C16 | `tests/test_fila.py` `test_c016` | not sampled - proof green in proofs.md |
| C17 | `tests/test_fila.py` `test_c017` | not sampled - proof green in proofs.md |
| C18 | `tests/test_pilha.py` `test_c018` | not sampled - proof green in proofs.md |
| C19 | `tests/test_pilha.py` `test_c019` | not sampled - proof green in proofs.md |
| C20 | `tests/test_pilha.py` `test_c020` | not sampled - proof green in proofs.md |
| C21 | `tests/test_pilha.py` `test_c021` | not sampled - proof green in proofs.md |
| C22 | `tests/test_pilha.py` `test_c022` | not sampled - proof green in proofs.md |
| C23 | `tests/test_lista_dupla.py` `test_c023` | not sampled - proof green in proofs.md |
| C24 | `tests/test_lista_dupla.py` `test_c024` | not sampled - proof green in proofs.md |
| C25 | `tests/test_lista_dupla.py` `test_c025` | not sampled - proof green in proofs.md |
| C26 | `tests/test_lista_dupla.py` `test_c026` | not sampled - proof green in proofs.md |
| C27 | `tests/test_lista_dupla.py` `test_c027` | not sampled - proof green in proofs.md |
| C28 | `tests/test_lista_dupla.py` `test_c028` | not sampled - proof green in proofs.md |
| C29 | `tests/test_lista_dupla.py` `test_c029` | not sampled - proof green in proofs.md |
| C30 | `tests/test_lista_dupla.py` `test_c030` | not sampled - proof green in proofs.md |
| C31 | `tests/test_estruturas.py` `test_c031` | not sampled - proof green in proofs.md |
| C32 | `tests/test_estruturas.py` `test_c032` | not sampled - proof green in proofs.md |
| C33 | `tests/test_estruturas.py` `test_c033` | not sampled - proof green in proofs.md |
| C34 | `tests/test_estruturas.py` `test_c034` | not sampled - proof green in proofs.md |
| C35 | `tests/test_estruturas.py` `test_c035` | not sampled - proof green in proofs.md |
| C36 | `tests/test_uso_iag.py` `test_c036` | not sampled - proof green in proofs.md |
| C37 | `tests/test_uso_iag.py` `test_c037` | not sampled - proof green in proofs.md |
| C38 | `tests/test_uso_iag.py` `test_c038` | not sampled - proof green in proofs.md |
| C39 | `tests/test_mapa.py` `test_c039` | not sampled - proof green in proofs.md |
| C40 | `tests/test_mapa.py` `test_c040` | not sampled - proof green in proofs.md |
| C41 | `tests/test_mapa.py` `test_c041` | not sampled - proof green in proofs.md |
| C42 | `tests/test_mapa.py` `test_c042` | not sampled - proof green in proofs.md |
| C43 | `tests/test_mapa.py` `test_c043` | not sampled - proof green in proofs.md |
| C44 | `tests/test_mapa.py` `test_c044` | not sampled - proof green in proofs.md |
| C45 | `tests/test_mapa.py` `test_c045` | not sampled - proof green in proofs.md |
| C46 | `tests/test_mapa.py` `test_c046` | not sampled - proof green in proofs.md |
| C47 | `tests/test_mapa.py` `test_c047` | not sampled - proof green in proofs.md |
| C48 | `tests/test_mapa.py` `test_c048` | not sampled - proof green in proofs.md |
| C49 | `tests/test_mapa.py` `test_c049` | not sampled - proof green in proofs.md |
| C50 | `tests/test_mapa.py` `test_c050` | not sampled - proof green in proofs.md |
| C51 | `tests/test_mapa.py` `test_c051` | not sampled - proof green in proofs.md |
| C52 | `tests/test_mapa.py` `test_c052` | not sampled - proof green in proofs.md |
| C53 | `tests/test_mapa.py` `test_c053` | not sampled - proof green in proofs.md |
| C54 | `tests/test_mapa.py` `test_c054` | not sampled - proof green in proofs.md |
| C55 | `tests/test_mapa.py` `test_c055` | not sampled - proof green in proofs.md |
| C56 | `tests/test_mapa.py` `test_c056` | not sampled - proof green in proofs.md |
| C57 | `tests/test_mapa.py` `test_c057` | not sampled - proof green in proofs.md |
| C58 | `tests/test_mapa.py` `test_c058` | not sampled - proof green in proofs.md |
| C59 | `tests/test_mapa.py` `test_c059` | not sampled - proof green in proofs.md |
| C60 | `tests/test_mapa.py` `test_c060` | not sampled - proof green in proofs.md |
| C61 | `tests/test_mapa.py` `test_c061` | not sampled - proof green in proofs.md |
| C62 | `tests/test_mapa.py` `test_c062` | not sampled - proof green in proofs.md |
| C63 | `tests/test_mapa.py` `test_c063` | not sampled - proof green in proofs.md |
| C64 | `tests/test_mapa.py` `test_c064` | not sampled - proof green in proofs.md |
| C65 | `tests/test_mapa.py` `test_c065` | not sampled - proof green in proofs.md |
| C66 | `tests/test_mapa.py` `test_c066` | not sampled - proof green in proofs.md |
| C67 | `tests/test_mapa.py` `test_c067` | not sampled - proof green in proofs.md |
| C68 | `tests/test_mapa.py` `test_c068` | not sampled - proof green in proofs.md |
| C69 | `tests/test_busca.py` `test_c069` | not sampled - proof green in proofs.md |
| C70 | `tests/test_busca.py` `test_c070` | not sampled - proof green in proofs.md |
| C71 | `tests/test_busca.py` `test_c071` | not sampled - proof green in proofs.md |
| C72 | `tests/test_busca.py` `test_c072` | not sampled - proof green in proofs.md |
| C73 | `tests/test_busca.py` `test_c073` | not sampled - proof green in proofs.md |
| C74 | `tests/test_busca.py` `test_c074` | not sampled - proof green in proofs.md |
| C75 | `tests/test_busca.py` `test_c075` | not sampled - proof green in proofs.md |
| C76 | `tests/test_busca.py` `test_c076` | not sampled - proof green in proofs.md |
| C77 | `tests/test_busca.py` `test_c077` | not sampled - proof green in proofs.md |
| C78 | `tests/test_busca.py` `test_c078` | not sampled - proof green in proofs.md |
| C79 | `tests/test_busca.py` `test_c079` | not sampled - proof green in proofs.md |
| C80 | `tests/test_busca.py` `test_c080` | not sampled - proof green in proofs.md |
| C81 | `tests/test_busca.py` `test_c081` | not sampled - proof green in proofs.md |
| C82 | `tests/test_busca.py` `test_c082` | not sampled - proof green in proofs.md |
| C83 | `tests/test_busca.py` `test_c083` | not sampled - proof green in proofs.md |
| C84 | `tests/test_busca.py` `test_c084` | not sampled - proof green in proofs.md |
| C85 | `tests/test_busca.py` `test_c085` | not sampled - proof green in proofs.md |
| C86 | `tests/test_busca.py` `test_c086` | not sampled - proof green in proofs.md |
| C87 | `tests/test_busca.py` `test_c087` | not sampled - proof green in proofs.md |
| C88 | `tests/test_busca.py` `test_c088` | not sampled - proof green in proofs.md |
| C89 | `tests/test_busca.py` `test_c089` | not sampled - proof green in proofs.md |
| C90 | `tests/test_busca.py` `test_c090` | not sampled - proof green in proofs.md |
| C91 | `tests/test_busca.py` `test_c091` | not sampled - proof green in proofs.md |
| C92 | `tests/test_busca.py` `test_c092` | not sampled - proof green in proofs.md |
| C93 | `tests/test_busca.py` `test_c093` | not sampled - proof green in proofs.md |
| C94 | `tests/test_busca.py` `test_c094` | not sampled - proof green in proofs.md |
| C95 | `tests/test_busca.py` `test_c095` | not sampled - proof green in proofs.md |
| C96 | `tests/test_busca.py` `test_c096` | not sampled - proof green in proofs.md |
| C97 | `tests/test_busca.py` `test_c097` | not sampled - proof green in proofs.md |
| C98 | `tests/test_busca.py` `test_c098` | not sampled - proof green in proofs.md |
| C99 | `tests/test_busca.py` `test_c099` | not sampled - proof green in proofs.md |
| C100 | `tests/test_busca.py` `test_c100` | not sampled - proof green in proofs.md |
| C101 | `tests/test_busca.py` `test_c101` | not sampled - proof green in proofs.md |
| C102 | `tests/test_sessao.py` `test_c102` | not sampled - proof green in proofs.md |
| C103 | `tests/test_sessao.py` `test_c103` | not sampled - proof green in proofs.md |
| C104 | `tests/test_sessao.py` `test_c104` | not sampled - proof green in proofs.md |
| C105 | `tests/test_sessao.py` `test_c105` | not sampled - proof green in proofs.md |
| C106 | `tests/test_sessao.py` `test_c106` | not sampled - proof green in proofs.md |
| C107 | `tests/test_sessao.py` `test_c107` | not sampled - proof green in proofs.md |
| C108 | `tests/test_sessao.py` `test_c108` | not sampled - proof green in proofs.md |
| C109 | `tests/test_sessao.py` `test_c109` | not sampled - proof green in proofs.md |
| C110 | `tests/test_sessao.py` `test_c110` | not sampled - proof green in proofs.md |
| C111 | `tests/test_sessao.py` `test_c111` | not sampled - proof green in proofs.md |
| C112 | `tests/test_sessao.py` `test_c112` | not sampled - proof green in proofs.md |
| C113 | `tests/test_sessao.py` `test_c113` | not sampled - proof green in proofs.md |
| C114 | `tests/test_sessao.py` `test_c114` | not sampled - proof green in proofs.md |
| C115 | `tests/test_sessao.py` `test_c115` | not sampled - proof green in proofs.md |
| C116 | `tests/test_sessao.py` `test_c116` | not sampled - proof green in proofs.md |
| C117 | `tests/test_sessao.py` `test_c117` | not sampled - proof green in proofs.md |
| C118 | `tests/test_sessao.py` `test_c118` | not sampled - proof green in proofs.md |
| C119 | `tests/test_sessao.py` `test_c119` | not sampled - proof green in proofs.md |
| C120 | `tests/test_sessao.py` `test_c120` | not sampled - proof green in proofs.md |
| C121 | `tests/test_avl.py` `test_c121` | not sampled - proof green in proofs.md |
| C122 | `tests/test_avl.py` `test_c122` | not sampled - proof green in proofs.md |
| C123 | `tests/test_avl.py` `test_c123` | not sampled - proof green in proofs.md |
| C124 | `tests/test_avl.py` `test_c124` | not sampled - proof green in proofs.md |
| C125 | `tests/test_avl.py` `test_c125` | not sampled - proof green in proofs.md |
| C126 | `tests/test_avl.py` `test_c126` | not sampled - proof green in proofs.md |
| C127 | `tests/test_avl.py` `test_c127` | not sampled - proof green in proofs.md |
| C128 | `tests/test_avl.py` `test_c128` | not sampled - proof green in proofs.md |
| C129 | `tests/test_avl.py` `test_c129` | not sampled - proof green in proofs.md |
| C130 | `tests/test_avl.py` `test_c130` | not sampled - proof green in proofs.md |
| C131 | `tests/test_avl.py` `test_c131` | not sampled - proof green in proofs.md |
| C132 | `tests/test_avl.py` `test_c132` | not sampled - proof green in proofs.md |
| C133 | `tests/test_avl.py` `test_c133` | not sampled - proof green in proofs.md |
| C134 | `tests/test_avl.py` `test_c134` | not sampled - proof green in proofs.md |
| C135 | `tests/test_avl.py` `test_c135` | not sampled - proof green in proofs.md |
| C136 | `tests/test_avl.py` `test_c136` | not sampled - proof green in proofs.md |
| C137 | `tests/test_avl.py` `test_c137` | not sampled - proof green in proofs.md |
| C138 | `tests/test_avl.py` `test_c138` | not sampled - proof green in proofs.md |
| C139 | `tests/test_avl.py` `test_c139` | not sampled - proof green in proofs.md |
| C140 | `tests/test_avl.py` `test_c140` | not sampled - proof green in proofs.md |
| C141 | `tests/test_avl.py` `test_c141` | not sampled - proof green in proofs.md |
| C142 | `tests/test_avl.py` `test_c142` | not sampled - proof green in proofs.md |
| C143 | `tests/test_avl.py` `test_c143` | not sampled - proof green in proofs.md |
| C144 | `tests/test_avl.py` `test_c144` | not sampled - proof green in proofs.md |
| C145 | `tests/test_avl.py` `test_c145` | not sampled - proof green in proofs.md |
| C146 | `tests/test_avl.py` `test_c146` | not sampled - proof green in proofs.md |
| C147 | `tests/test_arvore_busca.py` `test_c147` | not sampled - proof green in proofs.md |
| C148 | `tests/test_arvore_busca.py` `test_c148` | not sampled - proof green in proofs.md |
| C149 | `tests/test_arvore_busca.py` `test_c149` | not sampled - proof green in proofs.md |
| C150 | `tests/test_arvore_busca.py` `test_c150` | not sampled - proof green in proofs.md |
| C151 | `tests/test_arvore_busca.py` `test_c151` | not sampled - proof green in proofs.md |
| C152 | `tests/test_arvore_busca.py` `test_c152` | not sampled - proof green in proofs.md |
| C153 | `tests/test_arvore_busca.py` `test_c153` | not sampled - proof green in proofs.md |
| C154 | `tests/test_arvore_busca.py` `test_c154` | not sampled - proof green in proofs.md |
| C155 | `tests/test_registros.py` `test_c155` | not sampled - proof green in proofs.md |
| C156 | `tests/test_registros.py` `test_c156` | not sampled - proof green in proofs.md |
| C157 | `tests/test_registros.py` `test_c157` | not sampled - proof green in proofs.md |
| C158 | `tests/test_registros.py` `test_c158` | not sampled - proof green in proofs.md |
| C159 | `tests/test_registros.py` `test_c159` | not sampled - proof green in proofs.md |
| C160 | `tests/test_registros.py` `test_c160` | not sampled - proof green in proofs.md |
| C161 | `tests/test_registros.py` `test_c161` | not sampled - proof green in proofs.md |
| C162 | `tests/test_registros.py` `test_c162` | not sampled - proof green in proofs.md |
| C163 | `tests/test_registros.py` `test_c163` | not sampled - proof green in proofs.md |
| C164 | `tests/test_registros.py` `test_c164` | not sampled - proof green in proofs.md |
| C165 | `tests/test_embaralhamento.py` `test_c165` | not sampled - proof green in proofs.md |
| C166 | `tests/test_embaralhamento.py` `test_c166` | not sampled - proof green in proofs.md |
| C167 | `tests/test_embaralhamento.py` `test_c167` | not sampled - proof green in proofs.md |
| C168 | `tests/test_embaralhamento.py` `test_c168` | not sampled - proof green in proofs.md |
| C169 | `tests/test_ordenacao.py` `test_c169` | not sampled - proof green in proofs.md |
| C170 | `tests/test_ordenacao.py` `test_c170` | not sampled - proof green in proofs.md |
| C171 | `tests/test_ordenacao.py` `test_c171` | not sampled - proof green in proofs.md |
| C172 | `tests/test_ordenacao.py` `test_c172` | not sampled - proof green in proofs.md |
| C173 | `tests/test_ordenacao.py` `test_c173` | yes - confere ids na ordem de T-ORD-03 e o par (C, M) exato dos três algoritmos; o defeito plantado M1 (Bubble troca empatados) fez test_ordenacao falhar |
| C174 | `tests/test_ordenacao.py` `test_c174` | not sampled - proof green in proofs.md |
| C175 | `tests/test_ordenacao.py` `test_c175` | yes - C 99/M 0 na ordenada e C 4 950/M 14 850 na inversa, valores exatos |
| C176 | `tests/test_ordenacao.py` `test_c176` | yes - M do Merge em n = 10 a 5 000, nas três entradas, igual ao valor fixo do critério |
| C177 | `tests/test_ordenacao.py` `test_c177` | yes - C e M exatos do Quick e do Merge em 5 000 e um adversário de 600 com limite de recursão apertado prova a pilha O(log n) |
| C178 | `tests/test_ordenacao.py` `test_c178` | not sampled - proof green in proofs.md |
| C179 | `tests/test_ordenacao.py` `test_c179` | not sampled - proof green in proofs.md |
| C180 | `tests/test_ordenacao.py` `test_c180` | not sampled - proof green in proofs.md |
| C181 | `tests/test_ordenacao.py` `test_c181` | not sampled - proof green in proofs.md |
| C182 | `tests/test_ordenacao.py` `test_c182` | not sampled - proof green in proofs.md |
| C183 | `tests/test_ordenacao.py` `test_c183` | not sampled - proof green in proofs.md |
| C184 | `tests/test_ordenacao.py` `test_c184` | not sampled - proof green in proofs.md |
| C185 | `tests/test_ordenacao.py` `test_c185` | not sampled - proof green in proofs.md |
| C186 | `tests/test_ordenacao.py` `test_c186` | not sampled - proof green in proofs.md |
| C187 | `tests/test_enigma.py` `test_c187` | not sampled - proof green in proofs.md |
| C188 | `tests/test_enigma.py` `test_c188` | not sampled - proof green in proofs.md |
| C189 | `tests/test_enigma.py` `test_c189` | not sampled - proof green in proofs.md |
| C190 | `tests/test_enigma.py` `test_c190` | not sampled - proof green in proofs.md |
| C191 | `tests/test_enigma.py` `test_c191` | yes - posição 5 e o par VR-0061, VR-0033 exatos |
| C192 | `tests/test_enigma.py` `test_c192` | not sampled - proof green in proofs.md |
| C193 | `tests/test_enigma.py` `test_c193` | yes - conta as 200 sementes: Quick 200, Bubble e Merge 0 |
| C194 | `tests/test_enigma.py` `test_c194` | yes - ordem relativa exata de Bubble e Merge por zona; Quick e chave total conferidos à parte |
| C195 | `tests/test_enigma.py` `test_c195` | not sampled - proof green in proofs.md |
| C196 | `tests/test_fase1.py` `test_c196` | not sampled - proof green in proofs.md |
| C197 | `tests/test_fase1.py` `test_c197` | not sampled - proof green in proofs.md |
| C198 | `tests/test_fase1.py` `test_c198` | not sampled - proof green in proofs.md |
| C199 | `tests/test_fase1.py` `test_c199` | not sampled - proof green in proofs.md |
| C200 | `tests/test_fase1.py` `test_c200` | not sampled - proof green in proofs.md |
| C201 | `tests/test_fase1.py` `test_c201` | not sampled - proof green in proofs.md |
| C202 | `tests/test_fase1.py` `test_c202` | not sampled - proof green in proofs.md |
| C203 | `tests/test_fase1.py` `test_c203` | not sampled - proof green in proofs.md |
| C204 | `tests/test_fase1.py` `test_c204` | not sampled - proof green in proofs.md |
| C205 | `tests/test_fase1.py` `test_c205` | not sampled - proof green in proofs.md |
| C206 | `tests/test_fase1.py` `test_c206` | not sampled - proof green in proofs.md |
| C207 | `tests/test_fase1.py` `test_c207` | not sampled - proof green in proofs.md |
| C208 | `tests/test_fase1.py` `test_c208` | not sampled - proof green in proofs.md |
| C209 | `tests/test_fase1.py` `test_c209` | not sampled - proof green in proofs.md |
| C210 | `tests/test_fase1.py` `test_c210` | not sampled - proof green in proofs.md |
| C211 | `tests/test_fase1.py` `test_c211` | not sampled - proof green in proofs.md |
| C212 | `tests/test_fase1.py` `test_c212` | not sampled - proof green in proofs.md |
| C213 | `tests/test_fase1.py` `test_c213` | not sampled - proof green in proofs.md |
| C214 | `tests/test_fase1.py` `test_c214` | not sampled - proof green in proofs.md |
| C215 | `tests/test_fase1.py` `test_c215` | not sampled - proof green in proofs.md |
| C216 | `tests/test_fase1.py` `test_c216` | not sampled - proof green in proofs.md |
| C217 | `tests/test_fase1.py` `test_c217` | not sampled - proof green in proofs.md |
| C218 | `tests/test_fase1.py` `test_c218` | not sampled - proof green in proofs.md |
| C219 | `tests/test_fase1.py` `test_c219` | not sampled - proof green in proofs.md |
| C220 | `tests/test_fase1.py` `test_c220` | not sampled - proof green in proofs.md |
| C221 | `tests/test_texto_fase1.py` `test_c221` | not sampled - proof green in proofs.md |
| C222 | `tests/test_texto_fase1.py` `test_c222` | not sampled - proof green in proofs.md |
| C223 | `tests/test_texto_fase1.py` `test_c223` | not sampled - proof green in proofs.md |
| C224 | `tests/test_texto_fase1.py` `test_c224` | not sampled - proof green in proofs.md |
| C225 | `tests/test_texto_fase1.py` `test_c225` | not sampled - proof green in proofs.md |
| C226 | `tests/test_texto_fase1.py` `test_c226` | not sampled - proof green in proofs.md |
| C227 | `tests/test_texto_fase1.py` `test_c227` | not sampled - proof green in proofs.md |
| C228 | `tests/test_texto_fase1.py` `test_c228` | not sampled - proof green in proofs.md |
| C229 | `tests/test_texto_fase1.py` `test_c229` | not sampled - proof green in proofs.md |
| C230 | `tests/test_texto_fase1.py` `test_c230` | not sampled - proof green in proofs.md |
| C231 | `tests/test_texto_fase1.py` `test_c231` | not sampled - proof green in proofs.md |
| C232 | `tests/test_texto_fase1.py` `test_c232` | not sampled - proof green in proofs.md |
| C233 | `tests/test_texto_fase1.py` `test_c233` | not sampled - proof green in proofs.md |
| C234 | `tests/test_texto_fase1.py` `test_c234` | not sampled - proof green in proofs.md |
| C235 | `tests/test_texto_fase1.py` `test_c235` | not sampled - proof green in proofs.md |
| C236 | `tests/test_texto_fase1.py` `test_c236` | not sampled - proof green in proofs.md |
| C237 | `tests/test_benchmark.py` `test_c237` | not sampled - proof green in proofs.md |
| C238 | `tests/test_benchmark.py` `test_c238` | not sampled - proof green in proofs.md |
| C239 | `tests/test_benchmark.py` `test_c239` | not sampled - proof green in proofs.md |
| C240 | `tests/test_benchmark.py` `test_c240` | not sampled - proof green in proofs.md |
| C241 | `tests/test_benchmark.py` `test_c241` | not sampled - proof green in proofs.md |
| C242 | `tests/test_benchmark.py` `test_c242` | not sampled - proof green in proofs.md |
| C243 | `tests/test_benchmark.py` `test_c243` | not sampled - proof green in proofs.md |
| C244 | `tests/test_benchmark.py` `test_c244` | not sampled - proof green in proofs.md |
| C245 | `tests/test_benchmark.py` `test_c245` | not sampled - proof green in proofs.md |
| C246 | `tests/test_benchmark.py` `test_c246` | not sampled - proof green in proofs.md |
| C247 | `tests/test_custodia.py` `test_c247` | not sampled - proof green in proofs.md |
| C248 | `tests/test_custodia.py` `test_c248` | not sampled - proof green in proofs.md |
| C249 | `tests/test_custodia.py` `test_c249` | not sampled - proof green in proofs.md |
| C250 | `tests/test_custodia.py` `test_c250` | not sampled - proof green in proofs.md |
| C251 | `tests/test_custodia.py` `test_c251` | yes - percorre os 32 estados alcançáveis x 4 ações, 88 recusas, e compara o retrato antes e depois |
| C252 | `tests/test_custodia.py` `test_c252` | yes - pilha [E1, E2, E3] e o texto exato "pilha temporária cheia (capacidade 3)"; o defeito plantado M5 (capacidade + 1) fez test_custodia falhar |
| C253 | `tests/test_custodia.py` `test_c253` | yes - topo E3, esperada E4, texto exato da recusa e as duas ações que continuam valendo |
| C254 | `tests/test_custodia.py` `test_c254` | yes - fila vazia com pilha e lista não vazias: as três ações recusadas com "fila vazia" antes de qualquer outra regra |
| C255 | `tests/test_custodia.py` `test_c255` | yes - cadeia completa com o texto exato, também com o alvo trocado |
| C256 | `tests/test_custodia.py` `test_c256` | not sampled - proof green in proofs.md |
| C257 | `tests/test_custodia.py` `test_c257` | not sampled - proof green in proofs.md |
| C258 | `tests/test_custodia.py` `test_c258` | not sampled - proof green in proofs.md |
| C259 | `tests/test_custodia.py` `test_c259` | not sampled - proof green in proofs.md |
| C260 | `tests/test_custodia.py` `test_c260` | not sampled - proof green in proofs.md |
| C261 | `tests/test_custodia.py` `test_c261` | not sampled - proof green in proofs.md |
| C262 | `tests/test_custodia.py` `test_c262` | not sampled - proof green in proofs.md |
| C263 | `tests/test_custodia.py` `test_c263` | yes - três casos falsos: lista completa com pilha [E5], estado inicial e lista incompleta |
| C264 | `tests/test_custodia.py` `test_c264` | not sampled - proof green in proofs.md |
| C265 | `tests/test_custodia.py` `test_c265` | not sampled - proof green in proofs.md |
| C266 | `tests/test_custodia.py` `test_c266` | yes - cinco casos e a contagem de 9 estados sem jogada entre os 32 alcançáveis |
| C267 | `tests/test_custodia.py` `test_c267` | not sampled - proof green in proofs.md |
| C268 | `tests/test_custodia.py` `test_c268` | not sampled - proof green in proofs.md |
| C269 | `tests/test_custodia_desfazer.py` `test_c269` | not sampled - proof green in proofs.md |
| C270 | `tests/test_custodia_desfazer.py` `test_c270` | not sampled - proof green in proofs.md |
| C271 | `tests/test_custodia_desfazer.py` `test_c271` | not sampled - proof green in proofs.md |
| C272 | `tests/test_custodia_desfazer.py` `test_c272` | not sampled - proof green in proofs.md |
| C273 | `tests/test_custodia_desfazer.py` `test_c273` | not sampled - proof green in proofs.md |
| C274 | `tests/test_custodia_desfazer.py` `test_c274` | not sampled - proof green in proofs.md |
| C275 | `tests/test_custodia_desfazer.py` `test_c275` | not sampled - proof green in proofs.md |
| C276 | `tests/test_custodia_desfazer.py` `test_c276` | not sampled - proof green in proofs.md |
| C277 | `tests/test_custodia_desfazer.py` `test_c277` | not sampled - proof green in proofs.md |
| C278 | `tests/test_custodia_desfazer.py` `test_c278` | not sampled - proof green in proofs.md |
| C279 | `tests/test_custodia_solver.py` `test_c279` | not sampled - proof green in proofs.md |
| C280 | `tests/test_custodia_solver.py` `test_c280` | not sampled - proof green in proofs.md |
| C281 | `tests/test_custodia_solver.py` `test_c281` | not sampled - proof green in proofs.md |
| C282 | `tests/test_custodia_solver.py` `test_c282` | not sampled - proof green in proofs.md |
| C283 | `tests/test_custodia_solver.py` `test_c283` | not sampled - proof green in proofs.md |
| C284 | `tests/test_custodia_solver.py` `test_c284` | not sampled - proof green in proofs.md |
| C285 | `tests/test_custodia_solver.py` `test_c285` | not sampled - proof green in proofs.md |
| C286 | `tests/test_custodia_solver.py` `test_c286` | not sampled - proof green in proofs.md |
| C287 | `tests/test_custodia_solver.py` `test_c287` | not sampled - proof green in proofs.md |
| C288 | `tests/test_custodia_solver.py` `test_c288` | not sampled - proof green in proofs.md |
| C289 | `tests/test_fase2.py` `test_c289` | not sampled - proof green in proofs.md |
| C290 | `tests/test_fase2.py` `test_c290` | not sampled - proof green in proofs.md |
| C291 | `tests/test_fase2.py` `test_c291` | not sampled - proof green in proofs.md |
| C292 | `tests/test_fase2.py` `test_c292` | not sampled - proof green in proofs.md |
| C293 | `tests/test_fase2.py` `test_c293` | not sampled - proof green in proofs.md |
| C294 | `tests/test_fase2.py` `test_c294` | not sampled - proof green in proofs.md |
| C295 | `tests/test_fase2.py` `test_c295` | not sampled - proof green in proofs.md |
| C296 | `tests/test_fase2.py` `test_c296` | not sampled - proof green in proofs.md |
| C297 | `tests/test_fase2.py` `test_c297` | not sampled - proof green in proofs.md |
| C298 | `tests/test_fase2.py` `test_c298` | not sampled - proof green in proofs.md |
| C299 | `tests/test_fase2.py` `test_c299` | not sampled - proof green in proofs.md |
| C300 | `tests/test_fase2.py` `test_c300` | not sampled - proof green in proofs.md |
| C301 | `tests/test_fase2.py` `test_c301` | not sampled - proof green in proofs.md |
| C302 | `tests/test_fase2.py` `test_c302` | not sampled - proof green in proofs.md |
| C303 | `tests/test_fase2.py` `test_c303` | not sampled - proof green in proofs.md |
| C304 | `tests/test_fase2.py` `test_c304` | not sampled - proof green in proofs.md |
| C305 | `tests/test_fase2.py` `test_c305` | not sampled - proof green in proofs.md |
| C306 | `tests/test_fase2.py` `test_c306` | not sampled - proof green in proofs.md |
| C307 | `tests/test_fase2.py` `test_c307` | not sampled - proof green in proofs.md |
| C308 | `tests/test_visitados.py` `test_c308` | not sampled - proof green in proofs.md |
| C309 | `tests/test_visitados.py` `test_c309` | not sampled - proof green in proofs.md |
| C310 | `tests/test_visitados.py` `test_c310` | not sampled - proof green in proofs.md |
| C311 | `tests/test_visitados.py` `test_c311` | not sampled - proof green in proofs.md |
| C312 | `tests/test_visitados.py` `test_c312` | not sampled - proof green in proofs.md |
| C313 | `tests/test_visitados.py` `test_c313` | not sampled - proof green in proofs.md |
| C314 | `tests/test_visitados.py` `test_c314` | not sampled - proof green in proofs.md |
| C315 | `tests/test_visitados.py` `test_c315` | not sampled - proof green in proofs.md |
| C316 | `tests/test_visitados.py` `test_c316` | not sampled - proof green in proofs.md |
| C317 | `tests/test_visitados.py` `test_c317` | not sampled - proof green in proofs.md |
| C318 | `tests/test_visitados.py` `test_c318` | not sampled - proof green in proofs.md |
| C319 | `tests/test_visitados.py` `test_c319` | not sampled - proof green in proofs.md |
| C320 | `tests/test_visitados.py` `test_c320` | not sampled - proof green in proofs.md |
| C321 | `tests/test_mapa_s2.py` `test_c321` | not sampled - proof green in proofs.md |
| C322 | `tests/test_mapa_s2.py` `test_c322` | not sampled - proof green in proofs.md |
| C323 | `tests/test_mapa_s2.py` `test_c323` | not sampled - proof green in proofs.md |
| C324 | `tests/test_mapa_s2.py` `test_c324` | not sampled - proof green in proofs.md |
| C325 | `tests/test_mapa_s2.py` `test_c325` | not sampled - proof green in proofs.md |
| C326 | `tests/test_mapa_s2.py` `test_c326` | not sampled - proof green in proofs.md |
| C327 | `tests/test_mapa_s2.py` `test_c327` | not sampled - proof green in proofs.md |
| C328 | `tests/test_mapa_s2.py` `test_c328` | not sampled - proof green in proofs.md |
| C329 | `tests/test_mapa_s2.py` `test_c329` | not sampled - proof green in proofs.md |
| C330 | `tests/test_mapa_s2.py` `test_c330` | not sampled - proof green in proofs.md |
| C331 | `tests/test_mapa_s2.py` `test_c331` | not sampled - proof green in proofs.md |
| C332 | `tests/test_mapa_s2.py` `test_c332` | not sampled - proof green in proofs.md |
| C333 | `tests/test_texto_fase3.py` `test_c333` | not sampled - proof green in proofs.md |
| C334 | `tests/test_texto_fase3.py` `test_c334` | not sampled - proof green in proofs.md |
| C335 | `tests/test_texto_fase3.py` `test_c335` | not sampled - proof green in proofs.md |
| C336 | `tests/test_texto_fase3.py` `test_c336` | not sampled - proof green in proofs.md |
| C337 | `tests/test_texto_fase3.py` `test_c337` | not sampled - proof green in proofs.md |
| C338 | `tests/test_texto_fase3.py` `test_c338` | not sampled - proof green in proofs.md |
| C339 | `tests/test_dominancia.py` `test_c339` | not sampled - proof green in proofs.md |
| C340 | `tests/test_dominancia.py` `test_c340` | yes - rota, (descobertos, visitados, expandidos, duplicados) e max_fronteira exatos em S0, S1 e S2; o defeito plantado M3 (energia estrita) derrubou 11 testes |
| C341 | `tests/test_dominancia.py` `test_c341` | not sampled - proof green in proofs.md |
| C342 | `tests/test_dominancia.py` `test_c342` | not sampled - proof green in proofs.md |
| C343 | `tests/test_dominancia.py` `test_c343` | yes - B aceito sem aviso e A com JÁ EXPLORADO em S2 e S1; B, D, B em S0 sem aviso; a CLI confere as duas linhas Resultado |
| C344 | `tests/test_dominancia.py` `test_c344` | yes - C, desfazer, B, A, C: o segundo C só sai JÁ EXPLORADO se o desfazer guardou a memória; depois de reiniciar B volta sem aviso e a consulta usa a chave do estado |
| C345 | `tests/test_dominancia.py` `test_c345` | yes - Fase 4 e um problema sem dominancia_manual nunca avisam; o mesmo vaivém com a bandeira avisa |
| C346 | `tests/test_dominancia.py` `test_c346` | not sampled - proof green in proofs.md |
| C347 | `tests/test_dominancia.py` `test_c347` | not sampled - proof green in proofs.md |
| C348 | `tests/test_dominancia.py` `test_c348` | not sampled - proof green in proofs.md |
| C349 | `tests/test_dominancia.py` `test_c349` | not sampled - proof green in proofs.md |
| C350 | `tests/test_dominancia.py` `test_c350` | not sampled - proof green in proofs.md |
| C351 | `tests/test_fase4.py` `test_c351` | not sampled - proof green in proofs.md |
| C352 | `tests/test_fase4.py` `test_c352` | not sampled - proof green in proofs.md |
| C353 | `tests/test_fase4.py` `test_c353` | not sampled - proof green in proofs.md |
| C354 | `tests/test_fase4.py` `test_c354` | not sampled - proof green in proofs.md |
| C355 | `tests/test_fase4.py` `test_c355` | not sampled - proof green in proofs.md |
| C356 | `tests/test_fase4.py` `test_c356` | not sampled - proof green in proofs.md |
| C357 | `tests/test_fase4.py` `test_c357` | not sampled - proof green in proofs.md |
| C358 | `tests/test_fase4.py` `test_c358` | not sampled - proof green in proofs.md |
| C359 | `tests/test_fase4.py` `test_c359` | not sampled - proof green in proofs.md |
| C360 | `tests/test_fase4.py` `test_c360` | not sampled - proof green in proofs.md |
| C361 | `tests/test_fase4.py` `test_c361` | not sampled - proof green in proofs.md |
| C362 | `tests/test_fase4.py` `test_c362` | not sampled - proof green in proofs.md |
| C363 | `tests/test_fase4.py` `test_c363` | not sampled - proof green in proofs.md |
| C364 | `tests/test_fase4.py` `test_c364` | not sampled - proof green in proofs.md |
| C365 | `tests/test_fase4.py` `test_c365` | not sampled - proof green in proofs.md |
| C366 | `tests/test_fase4.py` `test_c366` | not sampled - proof green in proofs.md |
| C367 | `tests/test_fase4.py` `test_c367` | not sampled - proof green in proofs.md |
| C368 | `tests/test_fase4.py` `test_c368` | not sampled - proof green in proofs.md |
| C369 | `tests/test_fase4.py` `test_c369` | not sampled - proof green in proofs.md |
| C370 | `tests/test_fase4.py` `test_c370` | not sampled - proof green in proofs.md |
| C371 | `tests/test_lote.py` `test_c371` | not sampled - proof green in proofs.md |
| C372 | `tests/test_lote.py` `test_c372` | not sampled - proof green in proofs.md |
| C373 | `tests/test_lote.py` `test_c373` | not sampled - proof green in proofs.md |
| C374 | `tests/test_lote.py` `test_c374` | not sampled - proof green in proofs.md |
| C375 | `tests/test_lote.py` `test_c375` | not sampled - proof green in proofs.md |
| C376 | `tests/test_lote.py` `test_c376` | not sampled - proof green in proofs.md |
| C377 | `tests/test_lote.py` `test_c377` | not sampled - proof green in proofs.md |
| C378 | `tests/test_lote.py` `test_c378` | not sampled - proof green in proofs.md |
| C379 | `tests/test_lote.py` `test_c379` | not sampled - proof green in proofs.md |
| C380 | `tests/test_resolver_s3.py` `test_c380` | not sampled - proof green in proofs.md |
| C381 | `tests/test_resolver_s3.py` `test_c381` | yes - cada linha da saída do resolver de S3 BFS, com os sete números exatos |
| C382 | `tests/test_resolver_s3.py` `test_c382` | not sampled - proof green in proofs.md |
| C383 | `tests/test_resolver_s3.py` `test_c383` | not sampled - proof green in proofs.md |
| C384 | `tests/test_resolver_s3.py` `test_c384` | not sampled - proof green in proofs.md |
| C385 | `tests/test_resolver_s3.py` `test_c385` | not sampled - proof green in proofs.md |
| C386 | `tests/test_resolver_s3.py` `test_c386` | not sampled - proof green in proofs.md |
| C387 | `tests/test_resolver_s3.py` `test_c387` | yes - as duas recusas com o índice do movimento (None e 8) e o texto exato |
| C388 | `tests/test_resolver_s3.py` `test_c388` | yes - aviso exato da cadeia incompleta em três rotas, F sem concluir, e a rota sem F sem aviso |
| C389 | `tests/test_resolver_s3.py` `test_c389` | not sampled - proof green in proofs.md |
| C390 | `tests/test_resolver_s3.py` `test_c390` | not sampled - proof green in proofs.md |
| C391 | `tests/test_resolver_s3.py` `test_c391` | not sampled - proof green in proofs.md |
| C392 | `tests/test_resolver_s3.py` `test_c392` | not sampled - proof green in proofs.md |
| C393 | `tests/test_resolver_s3.py` `test_c393` | yes - E0 = 10 sem solução e E0 = 11 com a rota mínima, nas duas buscas (fronteira do limite de energia) |
| C394 | `tests/test_resolver_s3.py` `test_c394` | not sampled - proof green in proofs.md |
| C395 | `tests/test_resolver_s3.py` `test_c395` | not sampled - proof green in proofs.md |
| C396 | `tests/test_resolver_s3.py` `test_c396` | not sampled - proof green in proofs.md |
| C397 | `tests/test_fase5.py` `test_c397` | not sampled - proof green in proofs.md |
| C398 | `tests/test_fase5.py` `test_c398` | not sampled - proof green in proofs.md |
| C399 | `tests/test_fase5.py` `test_c399` | not sampled - proof green in proofs.md |
| C400 | `tests/test_fase5.py` `test_c400` | not sampled - proof green in proofs.md |
| C401 | `tests/test_fase5.py` `test_c401` | not sampled - proof green in proofs.md |
| C402 | `tests/test_fase5.py` `test_c402` | not sampled - proof green in proofs.md |
| C403 | `tests/test_fase5.py` `test_c403` | not sampled - proof green in proofs.md |
| C404 | `tests/test_fase5.py` `test_c404` | not sampled - proof green in proofs.md |
| C405 | `tests/test_fase5.py` `test_c405` | not sampled - proof green in proofs.md |
| C406 | `tests/test_fase5.py` `test_c406` | not sampled - proof green in proofs.md |
| C407 | `tests/test_fase5.py` `test_c407` | not sampled - proof green in proofs.md |
| C408 | `tests/test_fase5.py` `test_c408` | not sampled - proof green in proofs.md |
| C409 | `tests/test_fase5.py` `test_c409` | not sampled - proof green in proofs.md |
| C410 | `tests/test_fase5.py` `test_c410` | not sampled - proof green in proofs.md |
| C411 | `tests/test_fase5.py` `test_c411` | not sampled - proof green in proofs.md |
| C412 | `tests/test_fase5.py` `test_c412` | not sampled - proof green in proofs.md |
| C413 | `tests/test_fase5.py` `test_c413` | not sampled - proof green in proofs.md |
| C414 | `tests/test_fase5.py` `test_c414` | not sampled - proof green in proofs.md |
| C415 | `tests/test_fase5.py` `test_c415` | not sampled - proof green in proofs.md |
| C416 | `tests/test_fase5.py` `test_c416` | not sampled - proof green in proofs.md |
| C417 | `tests/test_fase5.py` `test_c417` | not sampled - proof green in proofs.md |
| C418 | `tests/test_progresso_arquivo.py` `test_c418` | not sampled - proof green in proofs.md |
| C419 | `tests/test_progresso_arquivo.py` `test_c419` | not sampled - proof green in proofs.md |
| C420 | `tests/test_progresso_arquivo.py` `test_c420` | not sampled - proof green in proofs.md |
| C421 | `tests/test_progresso_arquivo.py` `test_c421` | not sampled - proof green in proofs.md |
| C422 | `tests/test_progresso_arquivo.py` `test_c422` | not sampled - proof green in proofs.md |
| C423 | `tests/test_progresso_arquivo.py` `test_c423` | not sampled - proof green in proofs.md |
| C424 | `tests/test_progresso_arquivo.py` `test_c424` | not sampled - proof green in proofs.md |
| C425 | `tests/test_progresso_arquivo.py` `test_c425` | not sampled - proof green in proofs.md |
| C426 | `tests/test_progresso_arquivo.py` `test_c426` | not sampled - proof green in proofs.md |
| C427 | `tests/test_progresso_arquivo.py` `test_c427` | not sampled - proof green in proofs.md |
| C428 | `tests/test_progresso_arquivo.py` `test_c428` | not sampled - proof green in proofs.md |
| C429 | `tests/test_menu_texto.py` `test_c429` | not sampled - proof green in proofs.md |
| C430 | `tests/test_menu_texto.py` `test_c430` | not sampled - proof green in proofs.md |
| C431 | `tests/test_menu_texto.py` `test_c431` | not sampled - proof green in proofs.md |
| C432 | `tests/test_menu_texto.py` `test_c432` | not sampled - proof green in proofs.md |
| C433 | `tests/test_menu_texto.py` `test_c433` | not sampled - proof green in proofs.md |
| C434 | `tests/test_menu_texto.py` `test_c434` | not sampled - proof green in proofs.md |
| C435 | `tests/test_menu_texto.py` `test_c435` | not sampled - proof green in proofs.md |
| C436 | `tests/test_menu_texto.py` `test_c436` | not sampled - proof green in proofs.md |
| C437 | `tests/test_menu_texto.py` `test_c437` | not sampled - proof green in proofs.md |
| C438 | `tests/test_menu_texto.py` `test_c438` | not sampled - proof green in proofs.md |
| C439 | `tests/test_menu_texto.py` `test_c439` | not sampled - proof green in proofs.md |
| C440 | `tests/test_menu_texto.py` `test_c440` | not sampled - proof green in proofs.md |
| C441 | `tests/test_menu_texto.py` `test_c441` | not sampled - proof green in proofs.md |
| C442 | `tests/test_menu_texto.py` `test_c442` | not sampled - proof green in proofs.md |
| C443 | `tests/test_menu_texto.py` `test_c443` | not sampled - proof green in proofs.md |
| C444 | `tests/test_menu_texto.py` `test_c444` | not sampled - proof green in proofs.md |
| C445 | `tests/test_menu_texto.py` `test_c445` | not sampled - proof green in proofs.md |
| C446 | `tests/test_menu_texto.py` `test_c446` | not sampled - proof green in proofs.md |
| C447 | `tests/test_menu_texto.py` `test_c447` | not sampled - proof green in proofs.md |
| C448 | `tests/test_instrucoes_resultados.py` `test_c448` | not sampled - proof green in proofs.md |
| C449 | `tests/test_instrucoes_resultados.py` `test_c449` | not sampled - proof green in proofs.md |
| C450 | `tests/test_instrucoes_resultados.py` `test_c450` | not sampled - proof green in proofs.md |
| C451 | `tests/test_instrucoes_resultados.py` `test_c451` | not sampled - proof green in proofs.md |
| C452 | `tests/test_instrucoes_resultados.py` `test_c452` | not sampled - proof green in proofs.md |
| C453 | `tests/test_instrucoes_resultados.py` `test_c453` | not sampled - proof green in proofs.md |
| C454 | `tests/test_instrucoes_resultados.py` `test_c454` | not sampled - proof green in proofs.md |
| C455 | `tests/test_instrucoes_resultados.py` `test_c455` | not sampled - proof green in proofs.md |
| C456 | `tests/test_instrucoes_resultados.py` `test_c456` | not sampled - proof green in proofs.md |
| C457 | `tests/test_instrucoes_resultados.py` `test_c457` | not sampled - proof green in proofs.md |
| C458 | `tests/test_instrucoes_resultados.py` `test_c458` | not sampled - proof green in proofs.md |
| C459 | `tests/test_instrucoes_resultados.py` `test_c459` | not sampled - proof green in proofs.md |
| C460 | `tests/test_instrucoes_resultados.py` `test_c460` | not sampled - proof green in proofs.md |
| C461 | `tests/test_instrucoes_resultados.py` `test_c461` | not sampled - proof green in proofs.md |

## Findings

None - amostra de 22 testes de risco, 6 defeitos plantados (todos pegos), 4 exemplos fora do plano e a conferência do oráculo (255 ok); nada a corrigir no núcleo.
