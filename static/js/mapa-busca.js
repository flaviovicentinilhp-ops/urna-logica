// O mapa do Resolver (identidade §6 e §9.5): cada local mostra o que a busca já fez com ele, os
// cadeados são os do estado atual e, no fim, a rota acende em azul e a ficha a percorre. Na
// custódia não há mapa: aparecem as quatro estruturas do estado atual.
import {el, larguraDoTexto, svg} from './dom.js';
import {arredondar, caixa, desenharPapel, direcao, escolherLugar, icone, larguraDoPapel,
  linhasDoMapa, papeis, pontosDoMapa, sobrepoe, texto} from './mapa.js';

const DESLOCAMENTOS = {baixo: [0, 34, 'middle'], cima: [0, -34, 'middle'],
  cimaDireita: [18, -25, 'start'], baixoDireita: [20, 38, 'middle'],
  cimaEsquerda: [-18, -25, 'end'], baixoEsquerda: [-20, 38, 'middle'],
  direita: [22, 0, 'start'], esquerda: [-22, 0, 'end']};
const PREFERENCIAS = {deitada: ['baixo', 'cima', 'cimaDireita'],
  subindo: ['baixo', 'baixoDireita', 'cimaEsquerda'],
  descendo: ['cima', 'baixo', 'cimaDireita'], empe: ['direita', 'esquerda']};
// Onde pôr "início", "destino" e as pistas em volta de cada local.
const VOLTA = [[0, -42], [-75, -42], [75, -42], [0, 42], [-75, 42], [75, 42],
  [0, -32], [0, 32], [-82, 0], [82, 0]];
const LARGURA = 552;
const ALTURA = 202;

const mostrar = (elemento, visivel) => {
  elemento.style.visibility = visivel ? 'visible' : 'hidden';
};

// Escala e deslocamento das telas de referência; um mapa maior é encolhido até caber.
function projetar(cenario) {
  const xs = cenario.vertices.map((v) => v.x);
  const ys = cenario.vertices.map((v) => v.y);
  const raio = cenario.vertices.length > 8 ? 14 : cenario.vertices.length > 6 ? 18 : 24;
  const cabe = xs.every((x) => x * 0.45 >= raio && x * 0.45 <= LARGURA - raio)
    && ys.every((y) => y * 0.45 - 78 >= raio && y * 0.45 - 78 <= ALTURA - raio / 2);
  if (cabe && cenario.vertices.length <= 8) return [0.45, 0, -78, raio];
  const [menorX, maiorX, menorY, maiorY] = [Math.min(...xs), Math.max(...xs), Math.min(...ys),
    Math.max(...ys)];
  const escala = Math.min(0.45, (LARGURA - 4 * raio) / (maiorX - menorX),
    (ALTURA - 3 * raio) / (maiorY - menorY));
  return [escala, 2 * raio - menorX * escala, 1.5 * raio - menorY * escala, raio];
}

export function criarMapaDaBusca(cenario, modelo) {
  const [escala, dx, dy, raio] = projetar(cenario);
  // com mais de 6 locais, os ids das portas ficam só no passo decodificado (o cadeado continua);
  // no S3, dos papéis cabem só o início e o destino
  const denso = cenario.vertices.length > 6;
  const cheio = cenario.vertices.length > 8;
  const pontos = pontosDoMapa(cenario, escala, dx, dy);
  const segmentos = cenario.arestas.map(([a, b]) => [pontos[a], pontos[b]]);
  const fim = modelo.sucesso ? modelo.rota.at(-1) : null;
  const ocupadas = Object.values(pontos).map(([x, y]) => caixa(x - raio, y, 2 * raio, 'start',
    2 * raio));
  if (fim) ocupadas.push(caixa(pontos[fim][0], pontos[fim][1] - 22, 44, 'start', 44));

  const portas = cenario.portas.map((porta) => {
    const [p, q] = porta.aresta.map((id) => pontos[id]);
    const [mx, my] = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    const largura = larguraDoTexto(porta.id, 22);
    const lugar = escolherLugar(PREFERENCIAS[direcao(p, q)].map((nome) => {
      const [ox, oy, ancora] = DESLOCAMENTOS[nome];
      return {x: mx + ox, y: my + oy, ancora, caixa: caixa(mx + ox, my + oy, largura, ancora)};
    }), ocupadas, segmentos);
    // no mapa denso o id da porta não aparece, mas o cadeado ocupa lugar
    ocupadas.push(denso ? caixa(mx - 14, my, 28, 'start', 28) : lugar.caixa);
    const fechado = icone('cadeado', mx - 12, my - 12);
    const aberto = icone('cadeado-aberto', mx - 12, my - 12);
    const grupo = svg('g', {class: 'porta', 'data-porta': porta.id},
      svg('circle', {class: 'mapa-halo', cx: mx, cy: my, r: 18}), fechado, aberto);
    return {id: porta.id, grupo, fechado, aberto,
      rotulo: denso ? null : texto(porta.id, lugar.x, lugar.y, {ancora: lugar.ancora})};
  });

  const rotulos = [];
  const doMapa = cenario.vertices.flatMap((vertice) => papeis(cenario, vertice)
    .map((papel) => ({vertice, papel})));
  const pontas = doMapa.filter(({papel}) => ['casa', 'alvo'].includes(papel.icone));
  const resto = doMapa.filter(({papel}) => !['casa', 'alvo'].includes(papel.icone));
  // no mapa denso, início e destino escolhem o lugar primeiro, e a pista e o mecanismo ficam só
  // com o id ao lado do ícone, para caber
  if (denso) {
    for (const {vertice, papel} of resto) {
      papel.texto = papel.icone === 'chave' ? vertice.pista : vertice.mecanismo;
    }
  }
  for (const {vertice, papel} of cheio ? pontas : denso ? [...pontas, ...resto] : doMapa) {
    const [cx, cy] = pontos[vertice.id];
    const largura = larguraDoPapel(papel);
    const candidatos = VOLTA.map(([ox, oy]) => {
      const x = Math.min(LARGURA - 3 - largura, Math.max(3, cx + ox - largura / 2));
      const y = Math.min(ALTURA - 13, Math.max(13, cy + oy));
      return {x, y, caixa: caixa(x, y, largura)};
    });
    // um rótulo cobrir uma conexão é tolerável; cobrir outro rótulo ou um local, não
    const livres = candidatos.filter(
      (candidato) => !ocupadas.some((outra) => sobrepoe(candidato.caixa, outra)));
    const lugar = escolherLugar(livres.length ? livres : candidatos, ocupadas, segmentos);
    ocupadas.push(lugar.caixa);
    rotulos.push(...desenharPapel(papel, lugar.x, lugar.y));
  }

  const vertices = cenario.vertices.map((v) => {
    const [cx, cy] = pontos[v.id];
    return {id: v.id, grupo: svg('g', {class: 'vertice', 'data-vertice': v.id},
      svg('circle', {class: 'vertice-disco', cx, cy, r: raio}),
      svg('text', {class: 'vertice-letra', x: cx, y: cy}, v.id))};
  });

  const percurso = modelo.sucesso ? modelo.rota.map((id) => pontos[id]) : [];
  const rota = svg('path', {class: 'mapa-rota',
    d: percurso.map(([x, y], i) => `${i ? 'L' : 'M'} ${x} ${y}`).join(' ') || 'M 0 0'});
  const [fx, fy] = fim ? [arredondar(pontos[fim][0] + 22), arredondar(pontos[fim][1] - 22)]
    : [0, 0];
  const ficha = svg('g', {class: 'ficha'},
    svg('circle', {class: 'ficha-halo', cx: fx, cy: fy, r: 22}),
    svg('circle', {class: 'ficha-disco', cx: fx, cy: fy, r: 18}),
    icone('pessoa', fx - 9, fy - 9, {lado: 18}));

  const desenho = svg('svg', {class: denso ? 'mapa mapa-miudo' : 'mapa', viewBox: `0 0 ${LARGURA} ${ALTURA}`, width: LARGURA,
    height: ALTURA, role: 'img'},
  linhasDoMapa(cenario, pontos), rota, portas.map(({grupo}) => grupo),
  portas.map(({rotulo}) => rotulo).filter(Boolean), vertices.map(({grupo}) => grupo), rotulos,
  ficha);

  const pos = (id) => modelo.arvore[id].estado.pos;
  let acabado = false;

  function atualizar(q, {anima = false} = {}) {
    const atual = q.atual === null ? null : pos(q.atual);
    const visitados = q.visitados.map(pos);
    const naFila = q.fila.map(pos);
    for (const {id, grupo} of vertices) {
      let classe = 'vertice-oculto';
      if (id === atual) classe = 'vertice-atual';
      else if (visitados.includes(id)) classe = 'vertice-visitado';
      else if (naFila.includes(id)) classe = 'vertice-fila';
      grupo.setAttribute('class', `vertice ${classe}`);
    }
    const liberadas = q.atual === null ? [] : modelo.arvore[q.atual].estado.portas;
    for (const {id, grupo, fechado, aberto} of portas) {
      const abriu = liberadas.includes(id);
      grupo.dataset.aberta = abriu ? 'sim' : 'nao';
      mostrar(fechado, !abriu);
      mostrar(aberto, abriu);
    }
    const chegou = q.fim && modelo.sucesso;
    mostrar(rota, chegou);
    mostrar(ficha, chegou);
    if (chegou && !acabado && anima) {
      const comprimento = rota.getTotalLength();
      rota.style.strokeDasharray = `${comprimento}`;
      rota.animate([{strokeDashoffset: comprimento}, {strokeDashoffset: 0}],
        {duration: 1000, fill: 'backwards'});
      ficha.animate(percurso.map(([x, y]) => ({transform:
        `translate(${x + 22 - fx}px, ${y - 22 - fy}px)`})), {duration: 1400, fill: 'backwards'});
    }
    acabado = chegou;
    desenho.setAttribute('aria-label', `Mapa do cenário ${cenario.id.toUpperCase()}: `
      + `${vertices.map(({id}) => `${id} ${visitados.includes(id) ? 'visitado'
        : naFila.includes(id) ? 'na fila' : 'não descoberto'}`).join('; ')}.`);
  }

  return {desenho, atualizar};
}

// Custódia: as quatro estruturas do estado atual, no lugar do mapa.
export function criarEstruturas(modelo) {
  const linhas = [['fila', 'frente → fim'], ['pilha', 'base → topo'], ['lista', 'custódia'],
    ['arquivo', 'arquivo']].map(([campo, apoio]) => {
    const itens = el('ol', {class: 'estruturas-itens'});
    return {campo, itens, linha: el('div', {class: 'estruturas-linha'},
      el('span', {class: 'estruturas-nome'}, campo === 'lista' ? 'custódia' : campo),
      itens, el('span', {class: 'nota'}, apoio === 'custódia' || apoio === 'arquivo' ? '' : apoio))};
  });
  const desenho = el('div', {class: 'estruturas'}, linhas.map(({linha}) => linha));

  function atualizar(q) {
    const estado = q.atual === null ? null : modelo.arvore[q.atual].estado;
    for (const {campo, itens} of linhas) {
      const guardados = estado?.[campo] ?? [];
      itens.replaceChildren(...guardados.map((item) => el('li', {class: 'estruturas-item'}, item)));
      if (!guardados.length) itens.append(el('li', {class: 'nota'}, 'vazia'));
    }
  }

  return {desenho, atualizar};
}
