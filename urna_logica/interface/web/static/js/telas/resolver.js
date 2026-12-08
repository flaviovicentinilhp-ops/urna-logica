// Resolver (identidade §9.5): a escolha do cenário, a reprodução de uma busca e as duas lado a
// lado. A busca roda no domínio (POST /api/resolver); a tela só reproduz os eventos que voltam.
import {api} from '../api.js';
import {criarArvore} from '../arvore.js';
import {criarControles, marcarExecucao} from '../controles.js';
import {criarModelo, noDoEvento, quadro} from '../busca.js';
import {el, larguraDoTexto, svg} from '../dom.js';
import {carregarCenario, texto} from '../mapa.js';
import {criarEstruturas, criarMapaDaBusca} from '../mapa-busca.js';
import {anunciar, controle, faixa, movimentoReduzido} from '../palco.js';
import {criarReproducao} from '../reprodutor.js';
import {LEGENDAS, chaveEscrita, entreChaves, partesDoEstado} from '../textos.js';

const OPCOES = [['s0', 'S0', 'mapa mínimo de teste'], ['s1', 'S1', 'protótipo do PDF'],
  ['s2', 'S2', 'mapa final da Fase 3'], ['s3', 'S3', 'mapa ampliado da auditoria'],
  ['custodia', 'Custódia', 'a central de triagem da Fase 2']];

let vista = null; // a tela aberta

const icone = (nome) => el('span', {class: `icone icone-${nome}`, 'aria-hidden': 'true'});
const estado = (rotulo) => el('span', {class: 'estado'}, rotulo);

// --- A escolha do cenário ---

function irPara(id) {
  const parado = vista.rota.semMovimento ? '&movimento=0' : '';
  vista.controles.ir(
    `#/resolver?cenario=${id}&algoritmo=${vista.lado ? 'bfs,dfs' : 'bfs'}&politica=exata${parado}`);
}

function alternarLado() {
  vista.lado = !vista.lado;
  const botao = vista.elemento.querySelector('[data-lado]');
  botao.setAttribute('aria-pressed', String(vista.lado));
  botao.querySelector('.resolver-lado-estado').textContent = vista.lado ? 'ligado' : 'desligado';
  anunciar(`BFS e DFS lado a lado ${vista.lado ? 'ligado' : 'desligado'}`);
}

function telaDeEscolha(controles) {
  const opcoes = OPCOES.map(([id, nome, apoio], i) => el('li', {},
    el('button', {class: 'resolver-opcao', type: 'button', 'aria-keyshortcuts': `${i + 1}`,
      'data-cenario': id, aoClicar: () => irPara(id)},
    el('kbd', {class: 'tecla'}, `${i + 1}`),
    el('span', {class: 'resolver-opcao-nome'}, nome),
    el('span', {class: 'nota'}, apoio))));
  const lado = el('button', {class: 'resolver-opcao', type: 'button', 'aria-keyshortcuts': 'L',
    'aria-pressed': 'false', 'data-lado': true, aoClicar: alternarLado},
  el('kbd', {class: 'tecla'}, 'L'),
  el('span', {class: 'resolver-opcao-nome'}, 'BFS e DFS lado a lado'),
  el('span', {class: 'nota resolver-lado-estado'}, 'desligado'));
  return el('main', {class: 'palco tela-fase tela-escolha', 'aria-labelledby': 'manchete'},
    faixa('Resolver', controles),
    el('section', {class: 'lateral lateral-5'},
      el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'},
        'BFS e DFS, passo a passo.'),
      el('p', {class: 'lede provisoria-lede projetor-oculto', 'data-entrada': 'manchete'},
        'Escolha o cenário: a busca roda no domínio e a tela reproduz cada evento dela.')),
    el('section', {class: 'palco-principal palco-7', 'data-entrada': 'visual',
      'aria-label': 'Cenários'},
    el('ol', {class: 'resolver-cenarios'}, opcoes), lado),
    el('footer', {class: 'rodape'},
      controle('Voltar ao menu', 'Esc', 'Escape', controles.menu)));
}

// --- Peças comuns às duas telas de busca ---

// Troca de aba: pede a busca de novo e reproduz do passo 1 (C100).
function trocar(mudanca) {
  const atual = {algoritmo: vista.modelos.map((m) => m.algoritmo).join(','),
    politica: vista.politica};
  const novo = {...atual, ...mudanca};
  if (novo.politica === 'dominancia') {
    novo.algoritmo = novo.algoritmo.replace('dfs_iterativa', 'dfs');
  }
  if (novo.algoritmo === atual.algoritmo && novo.politica === atual.politica) return;
  const parado = vista.rota.semMovimento ? '&movimento=0' : '';
  vista.controles.trocar(`#/resolver?cenario=${vista.id}&algoritmo=${novo.algoritmo}`
    + `&politica=${novo.politica}${parado}`);
}

function abasDaBusca() {
  const algoritmos = vista.modelos.map((m) => m.algoritmo);
  const aba = (rotulo, ativa, dados) => el('button', {class: 'aba', type: 'button', role: 'tab',
    'aria-selected': String(ativa), ...dados}, rotulo);
  const politicas = [['exata', 'exata'], ['dominancia', 'dominância']];
  return [
    el('div', {class: 'abas', role: 'tablist', 'aria-label': 'Busca'},
      aba('BFS', algoritmos.includes('bfs'),
        {'data-algoritmo': 'bfs', aoClicar: () => trocar({algoritmo: 'bfs'})}),
      aba('DFS', algoritmos.some((a) => a.startsWith('dfs')),
        {'data-algoritmo': 'dfs', aoClicar: () => trocar({algoritmo: 'dfs'})})),
    // a custódia não tem energia: não há política a escolher
    vista.id !== 'custodia' && el('div', {class: 'abas'},
      el('span', {class: 'abas-rotulo', id: 'rotulo-politica'}, 'visitados:'),
      el('div', {class: 'abas', role: 'tablist', 'aria-labelledby': 'rotulo-politica'},
        politicas.map(([id, rotulo]) => aba(rotulo, vista.politica === id,
          {'data-politica': id, aoClicar: () => trocar({politica: id})})))),
  ];
}

const sobretitulo = () => `Resolver · ${vista.id === 'custodia' ? 'Custódia'
  : `Cenário ${vista.id.toUpperCase()}`}`;

function criarRegua(passos) {
  const marcas = Array.from({length: passos}, () => el('li', {class: 'regua-marca'}));
  const elemento = el('div', {class: 'regua', role: 'img'},
    el('ol', {class: 'regua-marcas'}, marcas));
  return {elemento, atualizar(k) {
    marcas.forEach((marca, i) => {
      const maior = (i + 1) % 5 === 0 ? ' regua-marca-maior' : '';
      if (i + 1 === k) marca.className = 'regua-marca regua-cursor';
      else marca.className = `regua-marca${i + 1 < k ? ' regua-marca-feita' : ''}${maior}`;
    });
    elemento.setAttribute('aria-label', `passo ${k} de ${passos}`);
  }};
}

// Contador, régua e selo de execução de uma busca (identidade §5).
function criarProgresso(modelo, classe) {
  const contador = el('span', {class: 'passo-contador'});
  const regua = criarRegua(modelo.passos);
  const selo = el('span', {class: 'execucao'});
  return {
    elemento: el('div', {class: classe}, contador, regua.elemento, selo),
    atualizar(k) {
      contador.textContent = `passo ${k} de ${modelo.passos}`;
      regua.atualizar(k);
      marcarExecucao(selo, k >= modelo.passos, vista.repro.tocando());
    },
  };
}

// Os controles de passo do rodapé, numa linha só.
function controlesDoRodape(passos) {
  const controles = criarControles(passos, () => vista.repro);
  const elemento = el('div', {class: 'controles'}, controles.principal, controles.avancar,
    controles.pular, controles.velocidade);
  return {elemento, atualizar: controles.atualizar};
}

// --- O que a tela diz ---

const transferencias = (modelo) => `${modelo.acoes.length} transferências`;

// a rota fica inteira numa linha (se couber na coluna)
const inteira = (rota) => el('span', {class: rota.length < 24 ? 'resolver-inteira' : null}, rota);

function conclusao(modelo) {
  const {nome, sucesso, rota, metricas} = modelo;
  const quantos = `visitando ${metricas.visitados} estados`;
  if (!sucesso) return [`A ${nome} não achou rota ${quantos}`];
  const achado = vista.id === 'custodia' ? transferencias(modelo) : inteira(rota.join('-'));
  return [`A ${nome} achou `, achado, ` ${quantos}`];
}

// Manchete e lede do quadro, a partir do evento dele (C107).
function narrar(modelo, q) {
  if (q.fim) return {manchete: conclusao(modelo), lede: []};
  const bfs = modelo.nome === 'BFS';
  const manchete = [bfs ? 'A BFS visita uma profundidade por vez.' : 'A DFS mergulha e volta.'];
  if (!q.evento) return {manchete, lede: []};
  const no = modelo.arvore[q.atual];
  const este = estado(no.rotulo);
  const pai = no.pai === null ? null : estado(modelo.arvore[no.pai].rotulo);
  const dominado = modelo.politica === 'dominancia';
  const frases = {
    visitar: () => (bfs ? ['Sai da frente da fila ', este, `, o ${q.visitados.length}º visitado.`]
      : ['Visita ', este, `: o ${q.visitados.length}º visitado, na profundidade `
        + `${no.profundidade}.`]),
    descobrir: () => [este, bfs ? ' entra no fim da fila' : ' é descoberto',
      pai ? [', filho de ', pai] : ': a raiz', '.'],
    expandir: () => ['Expande ', este, ': os sucessores saem na ordem das ações.'],
    duplicado: () => [este, dominado ? ' está dominado por um estado da AVL e não entra.'
      : ' já estava na AVL e não entra.'],
    objetivo: () => [este, ' é o objetivo.'],
  };
  return {manchete, lede: frases[q.evento.t]().flat()};
}

const partesDaCustodia = (e) => [['fila', e.fila], ['pilha', e.pilha], ['custódia', e.lista],
  ['arquivo', e.arquivo]].map(([nome, itens]) => `${nome} ${entreChaves(itens)}`);

// "Passo 19 · visitar": o estado, a chave lida parte por parte, o pai e o que vem depois.
function detalheDoPasso(modelo, q) {
  if (!q.evento) return [el('dt', {class: 'sobretitulo'}, 'Antes do primeiro passo')];
  const no = modelo.arvore[q.atual];
  const pai = no.pai === null ? null : modelo.arvore[no.pai];
  const partes = no.estado.pos ? partesDoEstado(no.estado) : partesDaCustodia(no.estado);
  if (no.estado.portas?.length > 4) partes[2] = `${no.estado.portas.length} portas liberadas`;
  const aresta = pai && (no.estado.pos ? `${pai.estado.pos} → ${no.estado.pos}` : no.acao.tipo);
  let depois = [icone('alvo'), no.estado.pos
    ? `objetivo: ${no.estado.pos} é o destino, fim da busca`
    : 'objetivo: custódia completa, fim da busca']; // a frase cabe na coluna
  if (!q.fim) {
    const alvo = modelo.arvore[noDoEvento(modelo, q.proximo)];
    depois = [icone('seta'), `próximo passo: ${q.proximo.t} ${alvo.rotulo}`];
  } else if (!modelo.sucesso) depois = ['fim da busca: nenhum caminho leva ao objetivo'];
  return [
    el('dt', {class: 'sobretitulo'}, `Passo ${q.passo} · ${q.evento.t}`),
    el('dd', {class: 'decodificado-estado'}, estado(no.rotulo), ' · chave ',
      el('span', {class: 'chave-estado'}, chaveEscrita(no.chave))),
    el('dd', {class: 'decodificado-linha'}, partes.flatMap((parte, i) => [i > 0 && '\u00a0· ',
      el('span', {class: parte.length > 34 ? 'parte parte-longa' : 'parte'}, parte)])),
    el('dd', {class: 'decodificado-linha'},
      pai ? ['filho de ', estado(pai.rotulo), `, por ${aresta}`] : 'raiz da busca'),
    el('dd', {class: 'proximo-passo'}, depois),
  ];
}

function textoDoAnuncio(modelo, passo) {
  const q = quadro(modelo, passo);
  const placar = `${q.descobertos.length} descobertos, ${q.visitados.length} visitados, `
    + `${q.expandidos} expandidos, ${q.duplicados.length} duplicados.`;
  if (q.fim) {
    const achado = !modelo.sucesso ? 'sem rota'
      : vista.id === 'custodia' ? transferencias(modelo) : `rota ${modelo.rota.join('-')}`;
    return `Fim da ${modelo.nome} em ${modelo.passos} passos: ${achado}; ${placar}`;
  }
  const evento = q.evento ? `${q.evento.t} ${modelo.arvore[q.atual].rotulo}` : 'início';
  return `Passo ${passo} de ${modelo.passos}: ${evento}. ${placar}`;
}

// --- Uma busca ---

// Os itens de uma sequência (visitados, fila ou pilha), cortados quando não cabem.
function itens(modelo, q, ids, classe) {
  return ids.map((id) => {
    if (id === null) return el('li', {class: 'item item-corte'}, '…');
    const atual = id === q.atual;
    return el('li', {class: `item ${classe}${atual ? ' item-atual' : ''}`, 'data-no': id,
      'aria-current': atual ? 'step' : null},
    el('span', {class: 'item-estado'}, resumido(modelo.arvore[id])),
    el('span', {class: 'item-passo'}, q.passoDe[id]));
  });
}

// Nos mapas grandes o rótulo traz as portas abertas por mecanismo (L={...}): nas listas elas
// ficam de fora, e a chave lida no passo as mostra.
const resumido = (no) => (no.rotulo.length > 24
  ? no.rotulo.replace(/,L=\{[^}]*\}/, '') : no.rotulo);

const larguraDoItem = (modelo) => (id) =>
  24 + larguraDoTexto(resumido(modelo.arvore[id]), 22) + 20;

const soma = (valores) => valores.reduce((total, valor) => total + valor, 0);

// Uma linha; se não couber, duas com o número ao lado; se nem assim, os últimos.
function visitadosQueCabem(modelo, q) {
  const larguras = q.visitados.map(larguraDoItem(modelo));
  if (soma(larguras) <= 1710) return {ids: q.visitados, curta: false};
  let ids = q.visitados;
  let total = soma(larguras) + 28 * ids.length;
  if (total > 3300) {
    let inicio = ids.length;
    for (total = 0; total < 3100; inicio -= 1) total += larguras[inicio - 1] + 28;
    ids = [null, ...ids.slice(inicio)];
  }
  return {ids, curta: true};
}

// Do começo e do fim quando a fila ou a pilha passam da largura.
function cortar(modelo, ids, limite, peloComeco = false) {
  const larguras = ids.map(larguraDoItem(modelo));
  if (soma(larguras) <= limite) return ids;
  const ficam = peloComeco ? [...ids].reverse() : ids;
  const cabem = [];
  let total = 0;
  for (const id of ficam) {
    total += larguraDoItem(modelo)(id);
    if (total > limite - 160) break;
    cabem.push(id);
  }
  return peloComeco ? [null, ...cabem.reverse()] : [...cabem, null, ids.at(-1)];
}

function notaDosDuplicados(modelo, q) {
  const n = q.duplicados.length;
  const um = n === 1;
  const motivo = modelo.politica === 'dominancia'
    ? `${um ? 'dominado' : 'dominados'} por um estado da AVL`
    : `${um ? 'já estava' : 'já estavam'} na AVL`;
  if (!q.fim && n > 0 && n <= 2) {
    return [q.duplicados.map((id, i) => [i > 0 && ' e ', estado(modelo.arvore[id].rotulo)]),
      ` ${motivo}`];
  }
  const onde = modelo.nome === 'BFS' ? 'fila' : 'pilha';
  return [`${motivo} e não ${um ? 'entrou' : 'entraram'} na ${onde}`];
}

// Encolhe a letra até a frase caber nas linhas previstas, para o placar não pular.
function ajustar(elemento, classes, linhas) {
  const base = elemento.dataset.base;
  for (const classe of ['', ...classes]) {
    elemento.className = `${base} ${classe}`.trim();
    const altura = parseFloat(getComputedStyle(elemento).lineHeight);
    if (elemento.offsetHeight <= altura * (linhas + 0.5)
      && elemento.scrollWidth <= elemento.clientWidth + 1) return;
  }
}

function telaDeUmaBusca() {
  const [modelo] = vista.modelos;
  const bfs = modelo.nome === 'BFS';
  const manchete = el('h1', {class: 'manchete', id: 'manchete', 'data-base': 'manchete',
    'data-entrada': 'manchete'});
  const lede = el('p', {class: 'lede resolver-lede projetor-oculto',
    'data-base': 'lede resolver-lede projetor-oculto', 'data-entrada': 'manchete'});
  const numeros = ['descobertos', 'visitados', 'expandidos'].map((nome) =>
    [nome, el('dd', {class: 'placar-numero'})]);
  const pontos = el('ol', {class: 'grade-pontos-lista', 'aria-hidden': 'true'});
  const frase = el('figcaption', {class: 'grade-pontos-frase'});
  const mapa = vista.cenario ? criarMapaDaBusca(vista.cenario, modelo) : criarEstruturas(modelo);
  // na custódia não há rota no mapa: no último quadro, as ações da solução ficam escritas
  const solucao = vista.id === 'custodia'
    && el('ol', {class: 'resolver-solucao', 'aria-label': 'Ações da solução'});
  const passo = el('dl', {class: 'decodificado resolver-passo'});
  const arvore = criarArvore(modelo, {largura: 984});
  const energia = vista.cenario?.energia_inicial;
  const legenda = {
    completa: vista.cenario ? ['cada nó é um estado: ',
      el('span', {class: 'tupla'}, '(posição, pistas, energia)')]
      : 'cada nó é um estado: (tirados da fila, pilha, custódia)',
    curta: `no nó, posição e pistas · energia = ${energia} − profundidade`,
    pontos: 'em cima: profundidade e quantos estados',
  }[arvore.modo];
  const visitados = el('ol', {class: 'sequencia-itens'});
  const estrutura = el('ol', {class: 'sequencia-itens'});
  const duplicados = el('span', {class: 'placar-menor-numero'});
  const palavra = el('span', {class: 'placar-legenda'});
  const nota = el('p', {class: 'nota'});
  const progresso = criarProgresso(modelo, 'resolver-progresso');
  const controles = controlesDoRodape(modelo.passos);

  const elemento = el('main', {class: 'palco tela-fase tela-resolver algoritmo',
    'aria-labelledby': 'manchete'},
  faixa(sobretitulo(), vista.controles, {abas: abasDaBusca()}),
  el('section', {class: 'lateral lateral-5 resolver-lateral',
    'aria-label': 'Conclusão e contadores'},
  manchete, lede, solucao,
  el('dl', {class: 'placar resolver-placar', 'data-entrada': 'numeros'}, numeros.map(
    ([nome, numero]) => el('div', {class: 'placar-item'},
      el('dt', {class: 'placar-legenda'}, nome), numero))),
  el('figure', {class: 'grade-pontos resolver-grade projetor-oculto'}, pontos, frase)),
  el('section', {class: 'palco-principal palco-7 resolver-palco', 'data-entrada': 'visual',
    'aria-label': `${LEGENDAS[vista.id]} e árvore de busca`},
  el('div', {class: 'resolver-topo'}, mapa.desenho, passo),
  el('figure', {class: `resolver-arvore resolver-arvore-${arvore.modo}`}, arvore.desenho,
    el('figcaption', {class: 'resolver-arvore-legenda'},
      el('span', {class: 'sobretitulo'}, 'Árvore de busca'),
      el('span', {class: 'nota'}, legenda)))),
  el('footer', {class: 'rodape resolver-rodape', 'data-entrada': 'visual'},
    el('figure', {class: 'sequencia-grupo'},
      el('figcaption', {class: 'colchete'}, el('b', {}, 'visitados'),
        `, na ordem; embaixo, o passo em que cada um ${bfs ? 'entrou na fila'
          : 'foi descoberto'}`),
      visitados),
    el('div', {class: 'resolver-fila-linha'},
      el('figure', {class: 'sequencia-grupo'},
        el('figcaption', {class: 'colchete'},
          el('b', {}, bfs ? 'fila' : 'pilha de chamadas'),
          bfs ? ': entra pelo fim, sai pela frente' : ': entra e sai pelo topo'),
        el('div', {class: 'resolver-fila'},
          el('span', {class: 'ponteiro'}, bfs ? 'frente →' : 'base →'),
          estrutura,
          el('span', {class: 'ponteiro'}, bfs ? '← fim' : '← topo'))),
      el('div', {class: 'resolver-duplicados'},
        el('p', {class: 'placar-menor'}, duplicados, palavra), nota)),
    progresso.elemento, controles.elemento));

  function atualizar(k, opcoes) {
    const q = quadro(modelo, k);
    const fala = narrar(modelo, q);
    manchete.replaceChildren(...fala.manchete);
    lede.replaceChildren(...fala.lede);
    ajustar(manchete, ['resolver-manchete-menor'], 2);
    ajustar(lede, ['resolver-lede-media', 'resolver-lede-menor'], 1);
    const valores = {descobertos: q.descobertos, visitados: q.visitados};
    for (const [nome, numero] of numeros) {
      numero.textContent = nome === 'expandidos' ? q.expandidos : valores[nome].length;
      // quatro algarismos (S3) não cabem a 128 px na coluna
      // com três algarismos os três números a 128 px já não cabem na coluna
      numero.classList.toggle('resolver-numero-grande', modelo.arvore.length > 99);
    }
    pontos.replaceChildren(...(q.descobertos.length > 100 ? [] : q.descobertos.map((id) =>
      el('li', {class: `ponto ${q.visitado[id] ? 'ponto-visitado' : 'ponto-fila'}`}))));
    frase.textContent = `${q.visitados.length} de ${q.descobertos.length} estados descobertos `
      + 'foram visitados';
    mapa.atualizar(q, opcoes);
    if (solucao) {
      solucao.replaceChildren(...(q.fim ? modelo.rota : []).map(
        (tipo) => el('li', {class: 'estruturas-acao'}, tipo)));
    }
    passo.replaceChildren(...detalheDoPasso(modelo, q));
    for (const linha of passo.querySelectorAll('dd')) {
      linha.dataset.base = linha.className;
      const linhas = linha.querySelector('.parte') ? 3 : 1;
      ajustar(linha, ['resolver-passo-menor', 'resolver-passo-minimo'], linhas);
    }
    arvore.atualizar(q, opcoes);
    const {ids, curta} = visitadosQueCabem(modelo, q);
    visitados.className = curta ? 'sequencia-itens sequencia-curta' : 'sequencia-itens';
    visitados.replaceChildren(...itens(modelo, q, ids, 'item-visitado'));
    const guardados = bfs ? cortar(modelo, q.fila, 1060) : cortar(modelo, q.caminho, 1060, true);
    estrutura.replaceChildren(...itens(modelo, q, guardados,
      bfs ? 'item-fila' : 'item-visitado'));
    if (!guardados.length) estrutura.append(el('li', {class: 'item item-corte'}, 'vazia'));
    duplicados.textContent = q.duplicados.length;
    palavra.textContent = q.duplicados.length === 1 ? 'duplicado' : 'duplicados';
    nota.replaceChildren(...notaDosDuplicados(modelo, q).flat(2).filter(Boolean));
    progresso.atualizar(k);
    controles.atualizar(k);
    entrar([visitados, estrutura], opcoes.anima, opcoes.duracao);
  }

  return {elemento, atualizar, passos: modelo.passos,
    anuncio: (k) => textoDoAnuncio(modelo, k)};
}

// O item que acabou de entrar numa sequência aparece suavemente.
function entrar(listas, anima, duracao) {
  for (const lista of listas) {
    const ultimo = lista.lastElementChild;
    const novo = ultimo?.dataset.no;
    if (anima && novo !== undefined && novo !== lista.dataset.ultimo) {
      ultimo.animate([{opacity: 0, transform: 'translateX(16px)'},
        {opacity: 1, transform: 'translateX(0px)'}], {duration: duracao, easing: 'ease-out'});
    }
    lista.dataset.ultimo = novo ?? '';
  }
}

// --- Lado a lado ---

// "● visitado · ○ ficou na fila ao parar · energia = 6 − profundidade", no canto livre da árvore.
function chaveDaArvore(modelo, arvore) {
  const base = 154; // embaixo das colunas 0 e 1, na mesma altura nas duas árvores
  const todos = modelo.metricas.visitados === modelo.metricas.descobertos;
  const linhas = [['no-marca-visitado', todos ? 'visitado: todos os descobertos' : 'visitado']];
  if (!todos) {
    linhas.push(['no-marca-fila',
      `ficou na ${modelo.nome === 'BFS' ? 'fila' : 'pilha'} ao parar`]);
  }
  if (vista.cenario) {
    linhas.push([null, `energia = ${vista.cenario.energia_inicial} − profundidade`]);
  }
  arvore.desenho.append(...linhas.flatMap(([marca, frase], i) => [
    marca && svg('circle', {class: marca, cx: 8, cy: base + 36 * i,
      r: marca === 'no-marca-visitado' ? 8 : 6.5}),
    texto(frase, marca ? 24 : 0, base + 36 * i, {classe: 'resolver-chave-texto'}),
  ]).filter(Boolean));
}

function colunaDoLado(modelo, classe) {
  const bfs = modelo.nome === 'BFS';
  const mapa = vista.cenario ? criarMapaDaBusca(vista.cenario, modelo) : criarEstruturas(modelo);
  // a rota comprida (S3) quebra dentro da largura do mapa, sem empurrar o placar
  const rota = el('figcaption', {class: modelo.rota.length > 8 ? 'rotulo lado-rota lado-rota-longa'
    : 'rotulo lado-rota'});
  const extra = el('span', {class: 'placar-menor-numero'});
  const numeros = ['descobertos', 'visitados', 'expandidos', 'duplicados'].map((nome) =>
    [nome, el('dd', {class: 'placar-menor-numero'})]);
  const arvore = criarArvore(modelo, {largura: 816, compacta: true});
  if (arvore.modo !== 'pontos') chaveDaArvore(modelo, arvore);
  const progresso = criarProgresso(modelo, 'lado-progresso');
  const titulo = modelo.algoritmo === 'dfs_iterativa' ? 'DFS iterativa' : modelo.nome;
  const elemento = el('section', {class: `lado-coluna ${classe}`,
    'aria-labelledby': `titulo-${classe}`},
  el('div', {class: 'lado-cabeca'},
    el('h2', {class: 'titulo-painel', id: `titulo-${classe}`}, titulo),
    el('p', {class: 'lado-estrutura'}, icone(bfs ? 'fila' : 'pilha'),
      el('span', {class: 'nota'}, el('b', {}, bfs ? 'fila' : 'pilha de chamadas'), ':',
        el('span', {class: 'lado-regra'},
          bfs ? 'entra pelo fim, sai pela frente' : 'entra e sai pelo topo'))),
    el('p', {class: 'placar-menor lado-extra'}, extra,
      el('span', {class: 'placar-legenda'}, bfs ? 'fronteira máxima' : 'profundidade máxima'))),
  el('div', {class: 'lado-meio'},
    el('figure', {class: 'lado-mapa'}, mapa.desenho, rota),
    el('dl', {class: modelo.arvore.length > 99 ? 'lado-placar lado-placar-longo' : 'lado-placar'},
      numeros.map(([nome, numero]) => el('div',
      {class: 'placar-menor'}, el('dt', {class: 'placar-legenda'}, nome), numero)))),
  el('figure', {class: 'lado-arvore'},
    el('figcaption', {class: 'lado-arvore-legenda'},
      el('span', {class: 'sobretitulo'}, 'Árvore de busca'),
      el('span', {class: 'nota'}, 'uma coluna por profundidade, de 0 a '
        + `${Math.max(...modelo.arvore.map((no) => no.profundidade))}; no nó, `
        + `${vista.cenario ? 'posição e pistas' : 'o estado'}`)),
    arvore.desenho),
  progresso.elemento);

  function atualizar(k, opcoes) {
    const q = quadro(modelo, k);
    const valores = {descobertos: q.descobertos.length, visitados: q.visitados.length,
      expandidos: q.expandidos, duplicados: q.duplicados.length};
    for (const [nome, numero] of numeros) numero.textContent = valores[nome];
    extra.textContent = bfs ? q.maiorFila : q.maiorProfundidade;
    const passos = modelo.acoes.length;
    if (!q.fim) rota.textContent = 'rota: procurando…';
    else if (!modelo.sucesso) rota.textContent = 'sem rota';
    else if (!vista.cenario) rota.textContent = transferencias(modelo);
    else rota.textContent = `rota ${modelo.rota.join('-')} · ${passos} movimentos`;
    mapa.atualizar(q, opcoes);
    arvore.atualizar(q, opcoes);
    progresso.atualizar(k);
  }

  return {elemento, atualizar, modelo};
}

function telaLadoALado() {
  const manchete = el('h1', {class: 'manchete lado-manchete', id: 'manchete',
    'data-base': 'manchete lado-manchete', 'data-entrada': 'manchete'});
  const colunas = vista.modelos.map((modelo, i) =>
    colunaDoLado(modelo, i === 0 ? 'lado-bfs' : 'lado-dfs'));
  const passos = Math.max(...vista.modelos.map((m) => m.passos));
  const controles = controlesDoRodape(passos);
  const [primeira, segunda] = vista.modelos;
  const elemento = el('main', {class: 'palco tela-fase tela-resolver tela-lado algoritmo',
    'aria-labelledby': 'manchete'},
  faixa(sobretitulo(), vista.controles, {abas: abasDaBusca()}),
  manchete,
  colunas.map((coluna) => coluna.elemento),
  el('footer', {class: 'rodape lado-rodape', 'data-entrada': 'visual'}, controles.elemento));

  function atualizar(k, opcoes) {
    colunas.forEach((coluna) => coluna.atualizar(Math.min(k, coluna.modelo.passos), opcoes));
    const achado = (m) => (!m.sucesso ? 'nada'
      : vista.cenario ? m.rota.join('-') : transferencias(m));
    manchete.textContent = k >= passos
      ? `A ${primeira.nome} achou ${achado(primeira)}; a ${segunda.nome}, ${achado(segunda)}.`
      : 'A BFS vai em ondas; a DFS mergulha e volta.';
    ajustar(manchete, ['resolver-manchete-menor'], 1);
    controles.atualizar(k);
  }

  return {elemento, atualizar, passos, anuncio: (k) => vista.modelos.map(
    (m) => textoDoAnuncio(m, Math.min(k, m.passos))).join(' ')};
}

// --- A tela ---

function mostrarQuadro(k, {anima, parou}) {
  const duracao = Math.min(1400, Math.max(300, 600 / vista.repro.velocidade()));
  vista.tela.atualizar(k, {anima, duracao});
  if (parou) anunciar(vista.tela.anuncio(k));
}

export const resolver = {
  async preparar(rota) {
    const id = rota.parametros.get('cenario');
    if (!id) return null;
    const algoritmos = (rota.parametros.get('algoritmo') || 'bfs').split(',').slice(0, 2);
    const politica = rota.parametros.get('politica') || 'exata';
    const modelos = [];
    for (const algoritmo of algoritmos) { // um pedido por algoritmo, na ordem
      modelos.push(criarModelo(
        await api.resolver({cenario: id, algoritmo, politica, eventos: true})));
    }
    const cenario = id === 'custodia' ? null : await carregarCenario(id);
    return {id, politica, modelos, cenario};
  },

  desenhar(rota, estadoDaCampanha, controles, dados) {
    if (!dados) {
      vista = {escolha: true, rota, controles, lado: false};
      vista.elemento = telaDeEscolha(controles);
      return vista.elemento;
    }
    vista = {escolha: false, rota, controles, ...dados};
    vista.tela = dados.modelos.length > 1 ? telaLadoALado() : telaDeUmaBusca();
    vista.elemento = vista.tela.elemento;
    vista.repro = criarReproducao({passos: vista.tela.passos, mostrar: mostrarQuadro});
    return vista.elemento;
  },

  // Com passo=k para depois de k; sem movimento, o último quadro; senão, toca do passo 1.
  montar() {
    if (vista.escolha) return;
    const pedido = Number.parseInt(vista.rota.parametros.get('passo'), 10);
    if (!Number.isNaN(pedido)) vista.repro.ir(pedido);
    else if (vista.rota.semMovimento || movimentoReduzido()) vista.repro.fim();
    else vista.repro.tocar(900);
  },

  anuncio: () => (vista.escolha ? null : ''),

  tecla(evento) {
    if (vista.escolha) {
      const opcao = OPCOES[Number(evento.key) - 1];
      if (opcao) irPara(opcao[0]);
      else if (evento.key === 'l' || evento.key === 'L') alternarLado();
      else return false;
      return true;
    }
    if (evento.key === ' ') vista.repro.alternar();
    else if (evento.key === 'ArrowRight') vista.repro.avancar();
    else if (evento.key === 'ArrowLeft') vista.repro.voltar();
    else if (evento.key === 'End') vista.repro.fim();
    else return false;
    return true;
  },

  sair() {
    vista?.repro?.destruir();
    vista = null;
  },
};
