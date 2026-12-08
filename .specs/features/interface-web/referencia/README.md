# Telas de referência da Urna Lógica

HTML e CSS estáticos, sem JavaScript, que viram as capturas que obrigam o plano `interface-web`
(`../captures/<nome>.png`). A tela real de T17 será comparada com elas pixel a pixel, então cada
número visível é real e cada estado é exatamente o da tabela de capturas. Direção visual: A, com os
enxertos de B e C (AD-011). Regras: `outputs/contexto-final/identidade-visual.md` e AD-010 a AD-017
em `.specs/STATE.md`.

## Pastas e donos

| Caminho | O que é | Dono |
|---|---|---|
| `css/tokens.css` | cópia idêntica de `outputs/identidade/tokens.css` (conferida com `diff`) | sistema (não editar) |
| `css/sistema.css` | palco, grade, tipografia e componentes comuns (catálogo abaixo) | sistema (não editar) |
| `css/<grupo>.css` | o que é só das telas de um grupo | o grupo |
| `icones/` | os 15 ícones de `outputs/identidade/icones/` com `LICENSE-lucide.txt`, os ícones próprios e o sprite `simbolos.svg` | sistema |
| `coordenadas/<cenario>.json` | coordenadas do mapa, `{"A": [x, y], ...}`, na caixa 0 0 1200 800 (AD-010) | quem desenhou o cenário primeiro |
| `textos/<grupo>.md` | textos novos de tela (sobretítulo, manchete, lede, rótulo), uma linha por texto, com a tela | o grupo |
| `<nome>.html` | uma tela de referência por captura | o grupo da tela |

Coordenadas já gravadas: `coordenadas/s1.json` (S1, pelo sistema). Quem desenhar S1 lê esse arquivo.

## Esqueleto de toda tela

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; base-uri 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Urna Lógica · <tela></title>
<link rel="stylesheet" href="css/tokens.css">
<link rel="stylesheet" href="css/sistema.css">
<link rel="stylesheet" href="css/<grupo>.css">
</head>
<body>
<!-- Rota reproduzível: #/... ; estado exato: ... ; números: de onde vêm -->
<main class="palco tela-fase" aria-labelledby="manchete"> ... </main>
</body>
</html>
```

- Sem atributo `style`, sem `<style>` e sem `<script>`. Nada de fora: só a fonte do sistema.
- O palco tem 1920 × 1080, padding de 72 px (alto e baixo) e 108 px (lados) e é uma grade de 12
  colunas de 120 px com calha de 24 px: a coluna *n* começa em x = 108 + (n − 1) × 144. A área
  segura vai de 96 a 1824 em x e de 72 a 1008 em y.
- Tamanhos de texto: só os dos tokens (220, 128, 68, 44, 34, 28, 24, 22, 20). Abaixo de 26 px a cor
  de apoio é `--ink-2`; `--mut` só com 26 px ou mais. Piso de 20 px.
- Uma manchete por tela (até 2 linhas a 68 px). Até 3 números de 128 px; os demais a 44 px.
- Azul (`--algoritmo*`) só no que o algoritmo faz. Carmim (`--recusa`) só na recusa. Cor sempre
  com ícone, forma ou texto. No máximo três cores de dado por tela.
- Todo controle é `<button>` e ganha o anel de foco do sistema (3 px em tinta, afastado 3 px).

## Catálogo de classes (`css/sistema.css`)

Uma linha por componente, com o HTML mínimo. Os modificadores vêm depois da barra.

| Componente | HTML mínimo | Modificadores e notas |
|---|---|---|
| Palco | `<main class="palco tela-fase">…</main>` | `.tela-fase`: linhas faixa / corpo / rodapé, respiro de 32 px. `.projetor` no palco liga o modo projetor |
| Colunas | `<section class="c-5-12">…</section>` | `.c-1-12`, `.c-1-4`, `.c-1-5`, `.c-1-6`, `.c-1-7`, `.c-1-8`, `.c-5-12`, `.c-6-12`, `.c-7-12`, `.c-9-12` |
| Lateral e palco principal | `<section class="lateral">…</section><section class="palco-principal">…</section>` | 4 + 8 colunas (§4). Variante `.lateral-5` + `.palco-7` só quando a manchete não cabe em 2 linhas de 552 px |
| Rodapé | `<footer class="rodape">…</footer>` | colunas 1 a 12 |
| Número-herói | `<p class="t-heroi">11</p>` | 220 px; um por tela, no fecho de fase |
| Manchete-conclusão | `<h1 class="manchete" id="manchete">A BFS achou A-B-D-F visitando 11 estados</h1>` | 68 px, até 2 linhas, uma por tela |
| Título de painel | `<h2 class="titulo-painel">Fila</h2>` | 44 px |
| Lede | `<p class="lede">…</p>` | 34 px, `--ink-2` |
| Corpo | `<p class="corpo">…</p>` | 28 px, até 60 caracteres por linha; `.corpo-apoio` em `--ink-2` |
| Rótulo direto | `<span class="rotulo">VR-0026</span>` | 24 px, 600 |
| Nota | `<p class="nota">…</p>` | 22 px, `--ink-2` |
| Sobretítulo | `<p class="sobretitulo">Fase 3 · O mapa das seções</p>` | 20 px versal (o CSS põe em maiúsculas) |
| Ênfase | `<span class="forte">…</span>` · `<span class="apoio-mut">…</span>` | `.apoio-mut` só com 26 px ou mais |
| Rótulo de estado | `<span class="estado">(D,{AUT},e4)</span>` | fonte normal, sem quebra |
| Chave de estado (mono) | `<span class="chave-estado">(3,1,3,0,4)</span>` | o único texto mono da tela |
| Ícone em HTML | `<span class="icone icone-cadeado" aria-hidden="true"></span>` | 24 px em `currentColor`; `.icone-32`, `.icone-40`, `.icone-espelhado`. Nomes: ajuste, alvo, banco, cadeado, cadeado-aberto, casa, chave, check, commit, documento, engrenagem, escudo, estorno, fila, fim, grafico, ja-explorado, pausar, pessoa, pilha, recusa, relogio, reproduzir, seta |
| Ícone em SVG | `<use class="svg-icone" href="icones/simbolos.svg#chave" x="0" y="0" width="24" height="24"/>` | traço 2 em `currentColor`; `.svg-icone-aut` (vermilhão), `.svg-icone-seq` (verde), `.svg-icone-painel` (ameixa) |
| Tecla | `<kbd class="tecla">Esc</kbd>` | 40 px; `.tecla-g` 56 px (menu). Dentro de `.botao-principal` se inverte |
| Botão principal | `<button class="botao botao-principal" type="button">Jogar</button>` | cheio em tinta, 56 px de altura mínima, raio 8 |
| Botão secundário | `<button class="botao botao-texto" type="button">Avançar</button>` | só texto; `disabled` deixa o texto em `--ink-2` e peso 400 |
| Controle (botão + tecla) | `<span class="controle"><button class="botao botao-texto" type="button" aria-keyshortcuts="U"><span class="icone icone-estorno" aria-hidden="true"></span>Desfazer</button><kbd class="tecla">U</kbd></span>` | o atalho escrito ao lado |
| Comando da faixa | `<button class="comando" type="button" aria-keyshortcuts="Escape"><kbd class="tecla">Esc</kbd>menu</button>` | Esc menu, ? ajuda, P projetor; 56 px |
| Faixa superior | `<header class="faixa"><p class="sobretitulo">Fase 3 · O mapa das seções</p><div class="faixa-direita"><div class="selos">…</div><div class="faixa-comandos">…comandos…</div></div></header>` | uma linha de 56 px sobre fio de 2 px; `.faixa-titulo` (28 px, 600) e `.faixa-abas` (abas que assentam no fio) entre o sobretítulo e a direita |
| Abas sublinhadas | `<div class="abas" role="tablist" aria-label="Algoritmo"><button class="aba" type="button" role="tab" aria-selected="true">BFS</button><button class="aba" type="button" role="tab" aria-selected="false">DFS</button></div>` | `.abas-rotulo` ("visitados:"); fora da faixa, o contêiner leva `.abas-fio` |
| Selos | `<div class="selos" role="img" aria-label="Selos: 0 de 5. Cofre fechado."><span class="selo"></span>×5<span class="icone icone-cadeado" aria-hidden="true"></span><span class="selos-texto">0 de 5 selos</span></div>` | `.selo-ganho` cheio; `.icone-cadeado-aberto` no Cofre aberto; `.selos-falta` ("falta: selo 4") |
| Selos com nome | `<ol class="selos-nomeados"><li class="selo-nomeado"><span class="selo"></span><span class="selo-nome">Arquivo</span><span class="selo-estrutura">três ordenações</span></li>…</ol>` | o Cofre leva `<span class="icone icone-cadeado"></span>` no lugar do ponto |
| Placar | `<dl class="placar"><div class="placar-item"><dt class="placar-legenda">descobertos</dt><dd class="placar-numero">17</dd></div>…</dl>` | até 3 itens de 128 px, fios de 2 px entre eles; legenda de 28 px em `--mut` |
| Número menor | `<p class="placar-menor"><span class="placar-menor-numero">7</span><span class="placar-legenda">duplicados</span></p>` | 44 px (o 4º número e os de raias e lado a lado, AD-012) |
| Callout de tinta | `<div class="callout"><p class="sobretitulo">Por que foi recusado</p><p class="callout-texto">VR-0061 (02/014) antes de VR-0033 (02/009): seção</p></div>` | fio esquerdo de 6 px; também "Regra" |
| Cartão de registro ou evidência | `<article class="cartao cartao-zona-02"><span class="icone icone-documento" aria-hidden="true"></span><span class="cartao-id">VR-0061</span><p class="cartao-campos">zona 02 · seção 014</p></article>` | `.cartao-zona-01/02/03` (faixa de 6 px); `.cartao-comparado` (azul 3 px); `.cartao-erro` (carmim 3 px) |
| Resultado da jogada | `<p class="resultado resultado-bloqueado" role="status"><span class="icone icone-recusa" aria-hidden="true"></span><span class="resultado-rotulo">BLOQUEADO</span><span class="resultado-motivo">porta AUT@BF fechada (requer AUT)</span></p>` | ícones: ACEITO `check`, BLOQUEADO `recusa` (só ele em carmim), JÁ EXPLORADO `ja-explorado`, OBJETIVO `alvo`; motivo = literal do domínio |
| Selo de execução | `<span class="execucao">reprodução pausada</span>` | ponto cheio; `.execucao-final` vazado no resultado final |
| Colchete de grupo | `<figcaption class="colchete"><b>visitados</b>, na ordem</figcaption>` | fio de 2 px com as pontas descendo sobre o grupo |
| Sequência de estados | `<figure class="sequencia-grupo"><figcaption class="colchete">…</figcaption><ol class="sequencia-itens"><li class="item item-visitado"><span class="item-estado">(A,∅,e6)</span><span class="item-passo">1</span></li>…</ol></figure>` | `.item-visitado` (disco azul), `.item-fila` (anel azul), `.item-atual` (caixa clara com contorno de 3 px; quando é o último item, a lista guarda 11 px à direita e o colchete cobre a caixa); `.item-passo` = passo em que o estado entrou |
| Ponteiro de estrutura | `<span class="ponteiro">frente →</span>` | "← fim", "topo" |
| Régua de passos | `<div class="regua" role="img" aria-label="passo 19 de 46"><ol class="regua-marcas"><li class="regua-marca regua-marca-feita regua-marca-maior"><span class="regua-rotulo">1</span></li>…<li class="regua-marca regua-cursor"><span class="regua-rotulo">19</span></li>…</ol></div>` | uma marca por evento; `.regua-marca-feita` (tinta), `.regua-marca-maior` (a cada 5), `.regua-cursor` (passo atual) |
| Controles de reprodução | `<div class="controles">controles + <fieldset class="velocidade"><legend class="so-leitor">Velocidade</legend><span class="velocidade-rotulo"><span class="icone icone-ajuste" aria-hidden="true"></span>Velocidade</span><button class="opcao" type="button" aria-pressed="true">1×</button>…</fieldset></div>` | Reproduzir (Espaço), Avançar (→), Pular para o fim (End), 0,5× 1× 2× 4× |
| Contador e próximo passo | `<span class="passo-contador">passo 19 de 46</span>` · `<span class="proximo-passo"><span class="icone icone-seta" aria-hidden="true"></span>próximo passo: expandir (D,{AUT},e4)</span>` | |
| Estado decodificado | `<dl class="decodificado"><dt class="sobretitulo">Estado atual</dt><dd class="decodificado-estado"><span class="estado">(D,{AUT},e4)</span> · chave <span class="chave-estado">(3,1,3,0,4)</span></dd><dd class="decodificado-linha">posição D · pistas {AUT} · …</dd></dl>` | a chave lida parte por parte (enxerto da B) |
| Mapa (SVG) | `<svg class="mapa" viewBox="0 0 W H" width="W" height="H" role="img" aria-label="…"><line class="mapa-aresta" …/><g class="vertice vertice-visitado"><circle class="vertice-disco" cx cy r="24"/><text class="vertice-letra" x y>A</text></g></svg>` | 1 unidade = 1 px. Vértices: `.vertice` (neutro), `.vertice-visitado`, `.vertice-fila`, `.vertice-atual`, `.vertice-oculto` (não descoberto). `.mapa-rota` (azul 6 px), `.mapa-trilha` (cinza 10 px), `.mapa-nome` (24 px), `.mapa-nota` e `.mapa-nota-forte` (22 px), `.mapa-halo` (fundo branco sob ícone) |
| Porta, pista e ficha no mapa | porta: `<circle class="mapa-halo" r="18"/><use class="svg-icone" href="icones/simbolos.svg#cadeado" …/>` + id em `.mapa-nota-forte`; pista: `<use class="svg-icone svg-icone-aut" href="icones/simbolos.svg#chave" …/>` + "pista AUT"; ficha: `<g class="ficha"><circle class="ficha-halo" r="22"/><circle class="ficha-disco" r="18"/><use class="svg-icone" href="icones/simbolos.svg#pessoa" …/></g>` | porta liberada: `#cadeado-aberto`. Início: `#casa` + "início"; destino: `#alvo` + "destino" |
| Árvore de busca (SVG) | `<svg class="arvore" …><text class="arvore-prof">profundidade 0</text><path class="elo" d="…"/><circle class="no-marca-visitado" r="9"/><text class="no-rotulo">(A,∅,e6)</text></svg>` | colunas por profundidade, linhas de 36 px, rótulos de 24 px. `.no-marca-fila` (anel), `.no-caixa-atual` (caixa clara com contorno de 3 px), `.elo-atual` (azul de 4 px), `.elo-rota` (azul de 6 px), `.arvore-prof-atual` + `.arvore-onda` (a onda em visita) |
| Grade de pontos | `<figure class="grade-pontos"><ol class="grade-pontos-lista" aria-hidden="true"><li class="ponto ponto-visitado"></li>…<li class="ponto ponto-fila"></li></ol><figcaption class="grade-pontos-frase">11 de 17 estados descobertos foram visitados</figcaption></figure>` | um ponto por estado, até 10 por linha (AD-017) |
| Só para leitor de tela | `<p class="so-leitor" aria-live="polite">…</p>` | a região que anuncia cada feedback |
| Modo projetor | `<main class="palco tela-fase projetor">` | fios de 3 px, `--mut` → `--ink-2`; `.projetor-oculto` some |

Classes de uma tela só (menu da abertura, posições do Resolver) ficam em `css/g0-sistema.css`, que é
do grupo do sistema e serve de exemplo.

## Mapa: coordenadas e escala

- O arquivo `coordenadas/<cenario>.json` guarda `{"A": [x, y], ...}` na caixa 0 0 1200 800.
- A tela desenha o SVG com 1 unidade = 1 px e converte cada vértice com uma escala uniforme `s` e
  um deslocamento: `x' = ox + s·x`, `y' = oy + s·y`. Assim o mapa tem a mesma forma em todas as
  telas, e textos, raios e traços ficam no tamanho certo (24 px é 24 px).
- S1 (`coordenadas/s1.json`): A (100, 300), B (433, 300), D (767, 300) e F (1100, 300) numa linha,
  C (267, 500) e E (600, 500) embaixo, com C–D paralela a E–F. No Resolver: `s = 0,45`, `ox = 0`,
  `oy = −78` (o mapa ocupa 552 × 202 px e deixa 400 px para o passo decodificado ao lado).
- Rótulos do mapa a 22 px: o id da porta fica do lado livre do cadeado (no Resolver, AUT@DF em cima
  e AUT@EF embaixo); "início" em cima de A, "destino" embaixo de F, "pista AUT" em cima, entre B e
  D (no Resolver, a chave em x = 205,5 e o texto em x = 235,5, y = 15: o texto termina 42 px antes
  de AUT@DF) e "pista SEQ" embaixo de E. Dois rótulos na mesma altura ficam a 40 px ou mais, para
  não se lerem como um só. Escala maior (Fase 3) dá mais folga; confira sobreposições no DOM.

## Servir e capturar

Cada grupo serve a pasta inteira na sua porta e captura com o Chrome sem janela:

```bash
python3 -m http.server <porta> --bind 127.0.0.1 --directory '<raiz do projeto>/.specs/features/interface-web/referencia'

"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
  --window-size=1920,1080 --virtual-time-budget=8000 \
  --screenshot='<raiz do projeto>/.specs/features/interface-web/captures/<nome>.png' \
  "http://127.0.0.1:<porta>/<nome>.html"
```

- Para medir o DOM em escala 1 com `--dump-dom`, use `--window-size=1920,1167` (a janela sem
  cabeça mostra 87 px a menos de altura útil).
- Abra cada PNG gerado e encerre o servidor no fim.

| Porta | Grupo |
|---|---|
| 8811 | g0, sistema |
| 8812 | grupo 1 |
| 8813 | grupo 2 |
| 8814 | grupo 3 |
| 8815 | grupo 4 |
| 8816 | grupo 5 |
| 8817 | grupo 6 |
| 8818 | grupo 7 |

## Telas do sistema

| Tela | Captura | Rota no produto |
|---|---|---|
| `abertura.html` | `abertura.png` | `#/?movimento=0` |
| `resolver-s1-bfs-passo19.html` | `resolver-s1-bfs-passo19.png` | `#/resolver?cenario=s1&algoritmo=bfs&politica=exata&passo=19&movimento=0` |
| `resolver-s1-bfs.html` | `resolver-s1-bfs.png` | `#/resolver?cenario=s1&algoritmo=bfs&politica=exata&movimento=0` |
