# Oráculo de verificação — EP Urna Lógica

Scripts em Python escritos durante a análise (etapas 1 a 3) para recalcular, por enumeração, os
números marcados **[oráculo]** em `../contexto-final/` e conferir a consistência dos documentos
de lá.

> **Não é o código do EP.** Os scripts usam `deque`, `dict`, `set` e `list` nativos, que o EP não
> aceita no lugar das estruturas exigidas (`tasks.md` §0, regra 2). Servem para conferir
> resultados; não copie trechos deles para o jogo.

## Como rodar

Só biblioteca padrão; testado com Python 3.14.6 no macOS. Os comandos abaixo partem da raiz do
projeto. Cada script acha a própria pasta, então só os caminhos dos documentos dependem da pasta
atual.

Conferência completa, em cerca de 3 s:

```bash
python3 -I -B outputs/oraculo/conferencia_final.py
```

Saída esperada: `verificacoes: 255  ok: 255  falhas: 0`. Cada falha aparece antes do total, como
`FALHA: <documento>: «texto esperado»`.

Referências cruzadas (todo ID citado está definido):

```bash
python3 -I -B outputs/oraculo/xref_final.py outputs/contexto-final/requirements.md outputs/contexto-final/design.md outputs/contexto-final/tasks.md outputs/contexto-final/comparacao.md outputs/contexto-final/identidade-visual.md
```

Saída esperada: `definidos: 298  citados: 298  faltando: 0`, seguida de uma linha informativa
(eram 282 antes das decisões DEC-24 a DEC-27 e dos testes T-WEB-01 a T-WEB-12, de 06/12/2026).

Tabelas (toda linha tem o número de células do cabeçalho):

```bash
python3 -I -B outputs/oraculo/tabelas_md.py outputs/contexto-final/*.md
```

Saída esperada: `erros: 0`.

Páginas citadas (cada "§X … p. N" cai nas páginas da seção no PDF):

```bash
python3 -I -B outputs/oraculo/paginas.py outputs/contexto-final/*.md
```

Saída esperada: `citacoes conferidas: 168  divergencias: 0`.

`-I` (modo isolado) faz o Python ignorar as variáveis `PYTHON*` e não pôr a pasta atual nem a do
script em `sys.path`; por isso os scripts inserem a própria pasta. `-B` evita criar `__pycache__`.

## O que a conferência final cobre

- **Números de referência.** Rotas, contagens, ordens de visita, AVL, ordenações e Fases 2 e 5
  são recalculados e procurados nos documentos. O texto esperado é montado a partir do valor
  calculado: se o documento divergir, o texto não é encontrado e a verificação falha.
- **Reprodutibilidade (T-F4-11).** Os 400 mapas de `propriedades_final.py` rodam também em dois
  processos, com `PYTHONHASHSEED=0` e `1`. Esses processos rodam sem `-I`; com ele, a variável
  seria ignorada.
- **Arquivos preservados.** Os três arquivos da etapa 1 (`../analise-independente/`) são
  comparados com os hashes gravados no congelamento (`snapshot-etapa1/SHA256SUMS`). As duas
  cópias da análise anterior têm de ser iguais: `contexto-urna/`, na raiz do projeto, e a cópia
  original, cujo caminho está em `EXTERNA`, no início de `conferencia_final.py`. Se a cópia
  original não existir, essas 3 comparações são puladas com um aviso, e o total cai para 252.

## Arquivos

Situação: **síntese** = regras finais de `../contexto-final/`; **etapa 1** = rascunho da análise
independente, guardado como registro; **análise anterior** = reproduz as regras dela;
**conferência** = confere os documentos.

| Arquivo | O que faz | Situação |
|---|---|---|
| `conferencia_final.py` | as 255 verificações descritas acima | conferência |
| `xref_final.py` | todo ID citado (REQ, AMB, DEC, T-…) está definido | conferência |
| `tabelas_md.py` | toda linha de tabela tem o número de células do cabeçalho | conferência |
| `paginas.py` | as citações de página batem com o PDF, lido de `ep.txt` | conferência |
| `mapa.py` | modelo do mapa (`Cenario`: estado, pistas, portas, mecanismo, energia, cadeia), `validar_rota`, enumeração de rotas e de estados alcançáveis, DFS iterativa; a BFS daqui testa o objetivo na descoberta | etapa 1, base da síntese |
| `mapa_final.py` | BFS com teste ao retirar e DFS recursiva com teste ao entrar, visitados exatos ou por dominância, métricas; mapa S0 | síntese |
| `run_mapa.py`, `run_s2.py`, `run_s3.py` | cenários S1, S2 e S3; executados, imprimem relatórios da etapa 1 | etapa 1; os cenários valem na síntese |
| `avl.py` | AVL de referência (inserção, busca e teto) com registro de rotações | síntese |
| `bst.py` | altura de uma árvore de busca sem balanceamento, para comparar com a AVL; importa `integra.py` | síntese |
| `integra.py` | AVL alimentada pela ordem das buscas; estados alcançáveis | etapa 1 |
| `numeros_avl.py` | números da AVL em S0 a S3 (chaves, altura, rotações por caso, primitivas, altura sem balanceamento) e DFS iterativa × recursiva | auxiliar |
| `ordenacao.py` | Bubble, Merge, Quick de 3 vias com mediana de três, comparadores, `embaralhar`, gerador e `primeiro_erro`; `ordenacao_final.py` reaproveita o Bubble, o Merge e os auxiliares | etapa 1 |
| `ordenacao_final.py` | contagem de Ziviani, Quick de 3 vias com pivô central e gerador só com `random()` | síntese |
| `dados.py` | os 12 registros curados da Fase 1 e o lote da Fase 5 (cadeia E2, E4, E1, E6) | síntese |
| `fase2_final.py` | Fase 2 com estruturas mutáveis e desfazer por operação inversa; confere aplicar + desfazer em todos os pares (estado, ação válida) | síntese |
| `fase2.py` | Fase 2 por estado canônico, com as regras da etapa 1 | etapa 1 |
| `propriedades_final.py` | T-F4-11: 400 mapas do gerador do design §8.2 e as propriedades das políticas de visitados | síntese |
| `propriedades.py` | versão da etapa 1; monta a lista de arestas percorrendo um `set`, por isso o resultado muda entre execuções (motivo da DEC-21) | etapa 1 |
| `previa.py` | regras da análise anterior (grafo dirigido, ordem de vizinhos declarada, portas derivadas das pistas), para conferir as afirmações dela (`comparacao.md` §6) | análise anterior |
| `conferencia_etapa1.py` | 53 verificações dos casos prometidos nos arquivos da etapa 1 | etapa 1 |
| `xref.py` | primeira versão de `xref_final.py`; não reconhece definições no formato `**DEC-xx** (origem):` | substituído |
| `ep.txt` | texto de `EP/EP Urna Lógica.pdf` gerado com `pdftotext -layout` (poppler 26.08.0), páginas separadas por `\f`; gerado de novo em 2026-12-06, saiu idêntico | dado |
| `snapshot-etapa1/SHA256SUMS` | hashes dos três arquivos da etapa 1 no congelamento | dado |

## Cuidados ao ler as saídas

- `fase2_final.py`, executado, faz um GUARDAR + desfazer antes da partida de referência; por isso
  o contador mostra 2 devoluções à frente da fila. A partida sozinha (design §6.2) tem 1, que é o
  número conferido.
- `integra.py` (e `bst.py`, que o importa), `run_*.py` e `ordenacao.py` imprimem números da etapa
  1. Nos mapas, a BFS de lá testa o objetivo na descoberta (S1 dá 11 chaves, e não 17); na
  ordenação, o Quick usa mediana de três e o gerador é o da etapa 1. Os números da síntese saem de
  `mapa_final.py`, `ordenacao_final.py` e da conferência final.
- Ao comparar a implementação com estes números, confira primeiro a rota e o conjunto de estados
  alcançáveis; depois as contagens (`tasks.md` §0, regra 7).

## Origem e diferenças em relação aos originais

Os scripts foram escritos numa pasta temporária da sessão e copiados para cá em 2026-12-06; os
originais não foram alterados. As cópias diferem deles só nestes pontos:

1. `conferencia_final.py`: a pasta do oráculo e a raiz do projeto são calculadas a partir do
   próprio arquivo; o snapshot é lido de `snapshot-etapa1/`; a comparação com a cópia original da
   análise anterior é pulada, com aviso, se ela não existir.
2. `propriedades_final.py`, `conferencia_etapa1.py` e `propriedades.py`: a pasta inserida em
   `sys.path` é a do próprio arquivo; antes era um caminho fixo ou a pasta atual.
3. `paginas.py`: lê o `ep.txt` desta pasta.
4. `numeros_avl.py`: a comparação com a DFS iterativa lia a ordem na posição errada da tupla
   (`ri[2]`, que é a profundidade máxima) e parava com erro; agora lê `ri[1]`.

## Quando rodar de novo

Depois de qualquer mudança em `../contexto-final/`. Se uma regra do design mudar, mude o oráculo
junto: a conferência final falha até o documento e o oráculo concordarem.
