# EP Urna Lógica — regras permanentes do projeto

Jogo educacional do EP "Urna Lógica" (Estrutura de Dados e Algoritmos, IPT). Python só com
biblioteca padrão, com interface web local e interface textual sobre o mesmo domínio. Estas regras
valem para a sessão principal e para todo subagente.

## Fontes de verdade, nesta ordem

1. `EP/EP Urna Lógica.pdf` (texto em `outputs/oraculo/ep.txt`).
2. `outputs/contexto-final/`: `requirements.md`, `design.md`, `tasks.md` e
   `identidade-visual.md`. Esses documentos já resolvem as ambiguidades do PDF (AMB-01…17 e
   DEC-01…27). Não refaça a análise.
3. Os planos aprovados (`.specs/features/*/plan.md`) e as decisões em `.specs/STATE.md` (AD-NNN).

Se houver conflito ou erro num documento, siga a fonte de cima, registre um AD-NNN com a evidência
e continue.

## Somente leitura

`EP/`, `contexto-urna/` e tudo em `outputs/`: análises, oráculo e identidade. Copie de
`outputs/identidade/` o que for usar, mas não edite lá.

## Regras do EP que nenhuma tarefa quebra

- **Estruturas próprias.** Fila, pilha, lista duplamente ligada e AVL são do projeto. Não use
  `deque`, `heapq`, `bisect` nem `set` como conjunto de visitados. Onde o jogo ou o relatório
  mostram uma ordenação, `sorted` e `list.sort` não substituem Bubble, Merge e Quick (`tasks.md`
  §0).
- **Só biblioteca padrão**, também na web: sem pip, npm, build, CDN ou fonte baixada.
- **Regra de jogo só em `urna_logica/dominio/`.**
  - CLI, API e solver chamam `validar`, `aplicar` e `desfazer`.
  - O JavaScript só desenha o `estado` e anima os `eventos` que a API devolve (`design.md` §1 e
    §11.4–11.6).
- **Oráculo só para conferir.** `outputs/oraculo/` serve para conferir números. Nunca copie código
  de lá.
- **Dados fictícios.** Nenhum nome, logotipo ou marca de terceiros.

## Como trabalhar

- **Skills.** Planeje com a skill tlc-plan e implemente e prove com a skill tlc-implement.
  - Os scripts ficam em `~/.claude/skills/tlc-plan/scripts/` e
    `~/.claude/skills/tlc-implement/scripts/`.
  - Cada subagente lê só a referência da etapa dele.
- **Testes.**
  - Suíte inteira: `python3 -m unittest`.
  - Um teste nasce do critério, nunca da leitura do código.
  - Nunca afrouxe nem apague um teste para a suíte passar.
  - Não escreva código que reconheça a entrada de um teste.
  - Se um teste estiver errado, registre um AD-NNN e corrija-o com a justificativa, no mesmo
    commit.
- **Commits.**
  - São locais e seguem Conventional Commits; confira cada um com `check_commit.py`.
  - Um commit por fatia, com a suíte verde.
  - Nunca `git push`, nunca reescrever histórico.
- **Nota por tarefa.** Toda tarefa termina com a nota `docs/notas/<tarefa>.md` (`tasks.md` §0,
  regra 4). A nota tem uma seção "Para explicar na apresentação": a ideia, a complexidade e onde o
  código está. O EP exige que o aluno entenda e saiba defender o que entrega (REQ-IAG-02).
- **Registro de IA.** Registre o uso de IA em `docs/uso_iag.md`, no formato do EP §14.4:
  ferramenta e data, objetivo, trecho aproveitado, alterações e como foi validado.
- **Arquivos temporários** ficam fora do repositório e são apagados ao terminar.
- **Idioma.** Português do Brasil no jogo, nos documentos, nos comentários e nos commits.
  Identificadores sem acento.

## Quando parar e perguntar

Pare e pergunte só nestes casos:

- aprovação dos planos e das capturas de referência (a linha `**Approved**` da tlc-plan);
- T12, o teste com uma pessoa que não programou o jogo;
- ação destrutiva ou fora do projeto: apagar o que esta sessão não criou, `git push`, instalar
  pacote, mudar configuração do sistema.

Todo o resto você decide, registra e segue.

## Continuidade

- **Uma resposta sem chamada de ferramenta encerra o turno.** Não encerre:
  - porque fez uma parte do trabalho;
  - porque o contexto foi compactado;
  - porque um teste falhou e ainda dá para investigar;
  - para pedir confirmação de algo que este arquivo já autoriza.
- **Pode encerrar** quando:
  - há um workflow rodando em segundo plano (você será acordado quando ele terminar);
  - falta uma das decisões acima;
  - tudo o que foi pedido está feito e provado (`validate_verification.py` sai 0).
- **O estado vive em arquivos:** `.specs/STATE.md`, `.specs/features/*/` (`plan.md`, `checks.md`,
  `proofs.md`, `verification.md`) e o git. Ao retomar, leia-os antes de agir.

## Comandos

- `python3 -m unittest`: a suíte inteira.
- `python3 -m urna_logica`: o jogo no navegador.
  - `--texto` abre a interface no terminal.
  - `resolver s1 bfs` roda o solver no terminal.
- `python3 -I -B outputs/oraculo/conferencia_final.py`: confere os documentos (esperado: 255 ok).
