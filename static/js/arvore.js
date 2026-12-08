// A árvore de busca em SVG: uma coluna por profundidade, os nós na ordem em que foram descobertos,
// ligados ao pai (identidade §9.5). Se os rótulos completos não cabem, cada nó mostra só posição e
// pistas; com mais de 40 nós, viram pontos, com rótulo só na rota (L14).
import {larguraDoTexto, svg} from './dom.js';
import {arredondar, texto} from './mapa.js';

const LIMITE_DE_NOS = 40;
const LINHA = 36;

export function rotuloCurto(no) {
  const {estado} = no;
  if (!estado.pos) return no.rotulo; // custódia
  return estado.pistas.length ? `${estado.pos}{${estado.pistas.join(',')}}` : estado.pos;
}

const mostrar = (elemento, visivel) => {
  elemento.style.visibility = visivel ? 'visible' : 'hidden';
};

const animar = (elemento, quadros, duracao) =>
  elemento.animate(quadros, {duration: duracao, easing: 'ease-out', fill: 'backwards'});

// Desenha o elo como um fio que vai do pai ao filho.
function desenharFio(elo, duracao) {
  const comprimento = elo.getTotalLength();
  elo.style.strokeDasharray = `${comprimento}`;
  animar(elo, [{strokeDashoffset: comprimento}, {strokeDashoffset: 0}], duracao)
    .finished.then(() => { elo.style.strokeDasharray = ''; }).catch(() => {});
}

function piscar(marca, duracao) {
  animar(marca, [{opacity: 0}, {opacity: 1, offset: 0.35}, {opacity: 0}], duracao);
}

// O elo do pai ao nó atual (ou o caminho inteiro, na DFS) e, no fim, a rota.
function destaques(modelo, q) {
  if (q.fim) return {classe: 'elo elo-rota', ids: modelo.rotaNaArvore};
  const ids = modelo.algoritmo === 'bfs' ? [q.atual] : q.caminho;
  return {classe: 'elo elo-atual', ids};
}

export function criarArvore(modelo, {largura, compacta = false}) {
  const colunas = [];
  for (const no of modelo.arvore) {
    if (!colunas[no.profundidade]) colunas[no.profundidade] = [];
    colunas[no.profundidade].push(no.id); // na ordem de descoberta
  }
  if (modelo.arvore.length <= LIMITE_DE_NOS) {
    for (const curta of compacta ? [true] : [false, true]) {
      const medidas = medir(modelo, colunas, curta);
      if (medidas.largura <= largura + 8) {
        return arvoreComRotulos(modelo, colunas, medidas, largura);
      }
    }
  }
  return arvoreDePontos(modelo, colunas, largura);
}

// Cada coluna começa depois do rótulo mais largo da anterior.
function medir(modelo, colunas, curta) {
  const rotulos = modelo.arvore.map((no) => (curta ? rotuloCurto(no) : no.rotulo));
  const larguras = rotulos.map((rotulo) => larguraDoTexto(rotulo, 24));
  const maiores = colunas.map((ids) => Math.max(...ids.map((id) => larguras[id])));
  const alvo = modelo.rotaNaArvore.at(-1);
  const x = [0];
  for (let d = 1; d < colunas.length; d += 1) {
    // a caixa do objetivo pede 8 px a mais dos dois lados da coluna dele
    const caixa = curta && (colunas[d].includes(alvo) || colunas[d - 1].includes(alvo)) ? 8 : 0;
    x.push(x[d - 1] + 24 + maiores[d - 1] + (curta ? 45.3 : 52.6) + caixa);
  }
  return {curta, rotulos, larguras, maiores, x, largura: x.at(-1) + 24 + maiores.at(-1)};
}

function arvoreComRotulos(modelo, colunas, {curta, rotulos, larguras, maiores, x}, largura) {
  const primeira = curta ? 46 : 52;
  const linhas = Math.max(...colunas.map((ids) => ids.length));
  const altura = primeira + LINHA * (linhas - 1) + (curta ? 16 : 20);
  const posicao = [];
  colunas.forEach((ids, d) => ids.forEach((id, i) => {
    posicao[id] = {x: x[d], y: primeira + LINHA * i};
  }));

  const cabecalhos = colunas.map((_, d) => {
    const titulo = curta ? `${d}` : `profundidade ${d}`;
    const rotulo = curta
      ? texto(titulo, x[d] + 8, 11, {classe: 'arvore-prof', ancora: 'middle'})
      : svg('text', {class: 'arvore-prof', x: arredondar(x[d]), y: 20}, titulo);
    const onda = curta ? null : svg('line', {class: 'arvore-onda', x1: x[d], y1: 30,
      x2: x[d] + larguraDoTexto(titulo, 22), y2: 30});
    return {rotulo, onda};
  });

  // do fim do rótulo do pai até pouco antes do filho
  const caminhoDoElo = (id, antes = 6) => {
    const {pai, profundidade} = modelo.arvore[id];
    const de = posicao[pai];
    const para = posicao[id];
    const inicio = de.x + 24 + larguras[pai] + (curta ? 4 : 8);
    const saida = curta ? de.x + 24 + maiores[profundidade - 1] + 4 : inicio;
    const fim = para.x - antes;
    const meio = (saida + fim) / 2;
    const reta = saida > inicio ? ` L ${arredondar(saida)} ${de.y}` : '';
    return `M ${arredondar(inicio)} ${de.y}${reta} C ${arredondar(meio)} ${de.y}, `
      + `${arredondar(meio)} ${para.y}, ${arredondar(fim)} ${para.y}`;
  };

  const elos = modelo.arvore.map((no) => (no.pai === null ? null
    : svg('path', {class: 'elo', d: caminhoDoElo(no.id)})));
  const camadaDeElos = svg('g', {}, elos.filter(Boolean));

  const nos = modelo.arvore.map((no) => {
    const {x: nx, y} = posicao[no.id];
    const caixa = svg('rect', {class: 'no-caixa-atual', x: arredondar(nx - 8), y: y - 16,
      width: arredondar(larguras[no.id] + 40), height: 32, rx: 8});
    const piscada = svg('circle', {class: 'no-piscada', cx: arredondar(nx + 8), cy: y, r: 14});
    const marca = svg('circle', {class: 'no-marca-fila', cx: arredondar(nx + 8), cy: y, r: 6.5});
    marca.style.transformOrigin = `${arredondar(nx + 8)}px ${y}px`;
    const rotulo = texto(rotulos[no.id], nx + 24, y, {classe: 'no-rotulo'});
    const grupo = svg('g', {'data-no': no.id}, caixa, piscada, marca, rotulo);
    return {grupo, caixa, marca, piscada};
  });

  const desenho = svg('svg', {class: 'arvore', viewBox: `0 0 ${largura} ${altura}`, width: largura,
    height: altura, role: 'img'},
    cabecalhos.map(({rotulo, onda}) => [rotulo, onda]), camadaDeElos,
    nos.map(({grupo}) => grupo));

  function atualizar(q, {anima = false, duracao = 600} = {}) {
    const destaque = destaques(modelo, q);
    nos.forEach(({grupo, caixa, marca, piscada}, id) => {
      const visivel = Boolean(q.descoberto[id]);
      const novo = visivel && grupo.style.visibility === 'hidden';
      const recemVisitado = q.visitado[id] && marca.getAttribute('class') === 'no-marca-fila';
      mostrar(grupo, visivel);
      mostrar(caixa, visivel && id === q.atual);
      marca.setAttribute('class', q.visitado[id] ? 'no-marca-visitado' : 'no-marca-fila');
      marca.setAttribute('r', q.visitado[id] ? 8 : 6.5);
      const elo = elos[id];
      if (elo) {
        mostrar(elo, visivel);
        const destacado = destaque.ids.includes(id);
        elo.setAttribute('class', destacado ? destaque.classe : 'elo');
        elo.setAttribute('d', caminhoDoElo(id, id === q.atual ? 10 : 6));
        if (destacado) camadaDeElos.append(elo); // por cima dos outros
      }
      if (!anima) return;
      if (novo) {
        animar(grupo, [{opacity: 0, transform: 'translateX(-16px)'},
          {opacity: 1, transform: 'translateX(0px)'}], duracao);
        if (elo) desenharFio(elo, duracao);
      }
      if (recemVisitado) animar(marca, [{transform: 'scale(0.2)'}, {transform: 'scale(1)'}],
        duracao);
      if (q.evento?.t === 'duplicado' && q.evento.de === id) piscar(piscada, duracao);
    });
    const atual = q.atual === null ? -1 : modelo.arvore[q.atual].profundidade;
    const fundo = Math.max(-1, ...q.descobertos.map((id) => modelo.arvore[id].profundidade));
    cabecalhos.forEach(({rotulo, onda}, d) => {
      mostrar(rotulo, d <= fundo);
      if (!onda) return; // na árvore compacta as colunas não acendem
      rotulo.setAttribute('class', d === atual ? 'arvore-prof arvore-prof-atual' : 'arvore-prof');
      mostrar(onda, d === atual);
    });
  }

  return {desenho, atualizar, altura, curta, modo: curta ? 'curta' : 'completa'};
}

// Muitos nós: um ponto por estado, em colunas de profundidade; a rota ganha rótulo no fim.
function arvoreDePontos(modelo, colunas, largura) {
  const altura = 236;
  const dosRotulos = 68; // as três linhas de rótulos da rota, presas no pé do desenho
  const coluna = largura / colunas.length;
  const maior = Math.max(...colunas.map((ids) => ids.length));
  const passo = Math.max(3, Math.min(14,
    Math.floor(Math.sqrt(((coluna - 8) * (altura - 50 - dosRotulos)) / maior))));
  const porLinha = Math.max(1, Math.floor((coluna - 8) / passo));
  const posicao = [];
  colunas.forEach((ids, d) => ids.forEach((id, i) => {
    posicao[id] = {x: arredondar(d * coluna + (i % porLinha) * passo + passo / 2),
      y: arredondar(50 + Math.floor(i / porLinha) * passo + passo / 2)};
  }));
  // em cima de cada coluna, a profundidade e quantos estados há nela
  const cabecalhos = colunas.map((ids, d) => [
    texto(`${d}`, d * coluna + passo / 2, 11, {classe: 'arvore-prof'}),
    texto(`${ids.length}`, d * coluna + passo / 2, 33, {classe: 'no-rotulo arvore-contagem'})]);
  const pontos = modelo.arvore.map((no) => svg('circle', {class: 'no-marca-fila no-ponto',
    cx: posicao[no.id].x, cy: posicao[no.id].y, r: arredondar(passo * 0.36)}));
  const rota = modelo.rotaNaArvore;
  const fio = svg('path', {class: 'elo elo-rota', d: rota.map((id, i) =>
    `${i ? 'L' : 'M'} ${posicao[id].x} ${posicao[id].y}`).join(' ')});
  // os rótulos da rota formam um eixo no pé; cada um vai para a primeira linha em que não cobre
  // o anterior
  const fins = [-Infinity, -Infinity, -Infinity];
  const nomes = rota.map((id) => {
    const rotulo = rotuloCurto(modelo.arvore[id]);
    const largo = larguraDoTexto(rotulo, 20);
    const x = Math.min(posicao[id].x - 4, largura - largo - 4);
    const livre = fins.findIndex((fim) => x > fim + 8);
    const linha = livre >= 0 ? livre : fins.indexOf(Math.min(...fins));
    fins[linha] = x + largo;
    return texto(rotulo, x, altura - 52 + 21 * linha, {classe: 'no-rotulo no-rotulo-da-rota'});
  });
  const anel = svg('circle', {class: 'no-caixa-atual', r: arredondar(passo * 0.8)});
  const marcaAtual = svg('circle', {class: 'no-marca-visitado', r: arredondar(passo * 0.36)});
  const desenho = svg('svg', {class: 'arvore', viewBox: `0 0 ${largura} ${altura}`, width: largura,
    height: altura, role: 'img'},
    cabecalhos, anel, marcaAtual, pontos, fio, nomes);

  function atualizar(q, {anima = false, duracao = 600} = {}) {
    pontos.forEach((ponto, id) => {
      const novo = q.descoberto[id] && ponto.style.visibility === 'hidden';
      mostrar(ponto, Boolean(q.descoberto[id]));
      ponto.setAttribute('class', `${q.visitado[id] ? 'no-marca-visitado' : 'no-marca-fila'} `
        + 'no-ponto');
      if (anima && novo) animar(ponto, [{opacity: 0}, {opacity: 1}], duracao);
    });
    mostrar(anel, q.atual !== null);
    mostrar(marcaAtual, q.atual !== null);
    if (q.atual !== null) {
      for (const marca of [anel, marcaAtual]) {
        marca.setAttribute('cx', posicao[q.atual].x);
        marca.setAttribute('cy', posicao[q.atual].y);
      }
    }
    const fim = q.fim && modelo.sucesso;
    mostrar(fio, fim);
    nomes.forEach((nome) => mostrar(nome, fim));
  }

  return {desenho, atualizar, altura, curta: true, modo: 'pontos'};
}
