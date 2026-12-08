# Urna Lógica

Na cidade fictícia de Verídia, o arquivo de uma urna chegou embaralhado e algumas seções divergem.
Você faz a auditoria: ordena os registros, move as evidências sem quebrar a ordem de chegada,
reconstrói a trilha entre os locais e organiza a memória dos estados já visitados. Cada fase vencida
dá um selo; com os quatro primeiros abre a Auditoria Final, e com os cinco abre o Cofre de
Verificação. Registros, locais e nomes são todos inventados. É o jogo do EP de Estruturas de Dados e
Algoritmos: fila, pilha, lista duplamente ligada, grafo, BFS, DFS, AVL e três ordenações feitas à mão.

## Requisitos

Só o Python 3 (3.10 ou mais novo). Nada para instalar: nenhum pacote, build ou internet. Rode os
comandos a partir da pasta do projeto.

## Comandos

- `python3 -m urna_logica`: abre o jogo no navegador, com um servidor só em 127.0.0.1 (porta de 8765
  a 8775; `--sem-navegador` não abre a página e `--porta N` fixa a porta). Ctrl+C encerra.
- `python3 -m urna_logica --texto`: joga no terminal, com o menu Jogar, Resolver, Instruções e Resultados.
- `python3 -m urna_logica resolver s1 bfs`: resolve o mapa S1 com a busca em largura e mostra a rota.
- `python3 -m urna_logica benchmark`: mede Bubble, Merge e Quick e grava o relatório de tempos.
- `python3 -m unittest`: roda a suíte de testes inteira.

## Jogar no navegador

A abertura tem o menu do jogo: `1` Jogar, `2` Resolver, `3` Instruções, `4` Resultados e `0` Sair
(que para o servidor). Em qualquer tela, `Esc` volta à abertura, `?` abre as Instruções da fase e `P`
liga o modo projetor. Tudo funciona só com o teclado.

- Em Jogar: `1` a `4` são as fases (em qualquer ordem), `5` a Auditoria Final (abre com os selos 1 a
  4), `C` o Cofre, `S` salva e `L` carrega o progresso.
- Nas fases, cada botão mostra a própria tecla; `U` desfaz, `R` reinicia (e `R` de novo confirma) e
  `End` pula a animação.
- Resolver anima a BFS e a DFS passo a passo nos cenários S0 a S3 e na custódia; Instruções mostra
  as regras com a resposta do jogo e um exemplo; Resultados compara as buscas e os algoritmos de
  ordenação e mostra o registro de uso de IA (`E` mostra as execuções e o relatório da Fase 5).

## Jogar no terminal

`python3 -m urna_logica --texto` abre o menu. Em `1 Jogar`:

- `1` a `4` são as fases (em qualquer ordem) e `5` é a Auditoria Final, que só abre com os selos 1 a 4;
- `6` consulta o Cofre de Verificação; `s` salva e `c` carrega o progresso (`progresso/<nome>.json`,
  com nome de letras minúsculas, algarismos ou hífen).

Em cada fase, `ajuda` mostra o objetivo, os comandos, as regras e um exemplo; `desfazer`,
`reiniciar`, `estado` e `voltar` valem em todas. `3 Instruções` mostra o mesmo texto sem abrir a
fase, e `4 Resultados`, as execuções do Resolver, os benchmarks, a comparação BFS × DFS, o relatório
da Auditoria Final e o registro de uso de IA.

## Resolver

`python3 -m urna_logica resolver <cenário> <algoritmo>` roda a busca e mostra rota, ordem de visita,
métricas, a AVL dos visitados e o tempo (mediana de 3 execuções).

- cenários: `s0`, `s1`, `s2`, `s3` (a cadeia vem do lote "Verídia-Centro") e `custodia`;
- algoritmos: `bfs`, `dfs` e `dfs_iterativa`;
- `--politica dominancia` poda por energia (não vale para a custódia nem para a DFS iterativa);
- `--arvore` mostra a árvore de busca (em S3, só os nós por profundidade).

Exemplos: `python3 -m urna_logica resolver s3 dfs --arvore` e
`python3 -m urna_logica resolver s2 bfs --politica dominancia`.

## Benchmark

`python3 -m urna_logica benchmark` mede 100, 1000, 2000 e 5000 registros (cerca de meio minuto) e
regrava `docs/relatorio/benchmark.json`, lido por Resultados. Para uma rodada rápida em outro arquivo:
`python3 -m urna_logica benchmark --tamanhos 100,500 --repeticoes 3 --saida bench.json`.

## Testes

`python3 -m unittest` roda tudo (pouco mais de 1 min); `python3 -m unittest -v` lista cada teste. Os
testes das telas usam o Google Chrome sem janela e são pulados se ele não estiver instalado.
`python3 tests/web/capturas.py` refaz as 28 telas de conferência (precisa do Chrome).

O enunciado da disciplina não está neste repositório; os três testes que comparam o jogo com o
texto dele aparecem como pulados.

## Pastas

| Pasta | O que há |
|---|---|
| `urna_logica/estruturas/` | fila, pilha, lista duplamente ligada, AVL e árvore de busca |
| `urna_logica/algoritmos/` | BFS e DFS, visitados, ordenações e embaralhamento |
| `urna_logica/dominio/` | as regras de cada fase, o progresso e as Instruções |
| `urna_logica/relatorios/` | o benchmark e o que Resultados mostra |
| `urna_logica/interface/` | o terminal e a versão no navegador (`web/`) |
| `urna_logica/dados/` | registros, lotes e mapas, todos fictícios |
| `tests/` | os testes |
| `docs/` | notas por tarefa, uso de IA e o relatório de tempos |
| `progresso/` | criada na pasta de onde o jogo roda: os progressos salvos |
| `.specs/`, `contexto-urna/`, `outputs/` | planos e análises do trabalho |
