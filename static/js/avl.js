// O desenho da árvore AVL da Fase 4 (identidade §6 e §9.6). Só desenha o retrato que a API manda:
// `nos` em pré-ordem, com {chave, h, fb, esq, dir}. Quem diz o que desbalanceou e que rotação houve
// são os eventos; aqui só se escolhe o lugar de cada nó.
import {larguraDoTexto, svg} from './dom.js';
import {icone} from './mapa.js';
import {token} from './palco.js';

const LARGURA = 600;
const ALTURA = 470;
const DURACAO = 600;
// Com até três chaves numéricas (as sequências de uma rotação), o desenho das telas de referência:
// o afastamento horizontal de cada nível e o lugar da subárvore vazia.
const AFASTAMENTOS = [170, 140, 100, 70];
const NIVEL = 176;
const VAZIO = [130, 136];

export const idDaChave = (chave) => (Array.isArray(chave) ? `(${chave.join(',')})` : String(chave));
export const fatorEscrito = (fb) => (fb > 0 ? `+${fb}` : fb < 0 ? `−${-fb}` : '0');

// Onde fica cada nó e cada subárvore vazia desenhada.
function posicoes(nos) {
  const pontos = new Map();
  const vazios = [];
  if (!nos.length) return {pontos, vazios, miudo: false};
  const porId = new Map(nos.map((no) => [idDaChave(no.chave), no]));
  const filho = (chave) => (chave === null ? null : porId.get(idDaChave(chave)));
  const miudo = nos.some((no) => Array.isArray(no.chave)) || nos.length > 3;
  const raiz = nos[0]; // o retrato vem em pré-ordem
  if (miudo) { // chaves compridas: uma coluna por nó, na ordem da árvore de busca
    let coluna = 0;
    const descer = (no, nivel) => {
      if (!no) return;
      descer(filho(no.esq), nivel + 1);
      pontos.set(idDaChave(no.chave), [((coluna + 0.5) * LARGURA) / nos.length, 40 + nivel * 122]);
      coluna += 1;
      descer(filho(no.dir), nivel + 1);
    };
    descer(raiz, 0);
    return {pontos, vazios, miudo};
  }
  const descer = (no, x, nivel) => {
    const y = 74 + nivel * NIVEL;
    pontos.set(idDaChave(no.chave), [x, y]);
    [[filho(no.esq), -1], [filho(no.dir), 1]].forEach(([proximo, lado], i) => {
      if (proximo) descer(proximo, x + lado * AFASTAMENTOS[nivel], nivel + 1);
      else if (filho(i ? no.esq : no.dir)) {
        vazios.push({pai: idDaChave(no.chave), x: x + lado * VAZIO[0], y: y + VAZIO[1]});
      }
    });
  };
  descer(raiz, 0, 0);
  // centraliza o conjunto; o aviso "desbalanceado" ocupa o lado esquerdo do nó
  const xs = [...pontos.values()].map(([x]) => x).concat(vazios.map(({x}) => x));
  const torto = nos.some((no) => Math.abs(no.fb) > 1);
  const desvio = LARGURA / 2 - (Math.min(...xs) + Math.max(...xs)) / 2 + (torto ? 35 : 0);
  for (const ponto of pontos.values()) ponto[0] += desvio;
  for (const vazio of vazios) vazio.x += desvio;
  return {pontos, vazios, miudo};
}

const texto = (classe, x, y, conteudo, ancora = 'start') => svg('text', {class: classe, x, y,
  'text-anchor': ancora, 'dominant-baseline': 'central'}, conteudo);

// `valores` dá o h e o fb escritos (durante a inserção, os de antes dela); `marcas` diz quem está
// comparado, girando, desbalanceado ou já estava na árvore.
function desenharNo(no, [x, y], miudo, valores, marcas) {
  const id = idDaChave(no.chave);
  const {h, fb} = valores.get(id) ?? no;
  const torto = marcas.desbalanceado === id;
  const classes = ['f4-avl-no', torto && 'f4-avl-no-desbalanceado',
    marcas.comparados.includes(id) && 'f4-avl-no-comparado',
    marcas.girando.includes(id) && 'f4-avl-no-girando',
    marcas.repetida === id && 'f4-avl-no-repetida'].filter(Boolean).join(' ');
  const recusa = torto ? 'f4-avl-fb f4-avl-fb-recusa' : 'f4-avl-fb';
  const grupo = svg('g', {transform: `translate(${x}, ${y})`, 'data-chave': id});
  if (miudo) {
    grupo.append(svg('rect', {class: classes, x: -53, y: -20, width: 106, height: 40, rx: 8}),
      texto('f4-avl-chave f4-avl-chave-miuda', 0, 0,
        Array.isArray(no.chave) ? no.chave.join(',') : String(no.chave), 'middle'),
      svg('text', {class: 'f4-avl-miudo', x: 0, y: 42, 'text-anchor': 'middle',
        'dominant-baseline': 'central'},
        svg('tspan', {class: 'f4-avl-h'}, `h ${h}`), ' ',
        svg('tspan', {class: recusa}, `fb ${fatorEscrito(fb)}`)));
    if (torto) grupo.append(texto('f4-avl-alerta', 0, -32, 'desbalanceado', 'middle'));
    return grupo;
  }
  const circulo = svg('circle', {class: torto && marcas.pulsar ? `${classes} f4-avl-pulsa` : classes,
    cx: 0, cy: 0, r: 44});
  grupo.append(circulo, texto('f4-avl-chave', 0, 0, id, 'middle'),
    texto('f4-avl-h', 60, -17, `h ${h}`), texto(recusa, 60, 17, `fb ${fatorEscrito(fb)}`));
  if (torto) {
    const fim = -58;
    const largura = larguraDoTexto('desbalanceado', 22);
    grupo.append(icone('recusa', fim - largura - 32, -12, {classe: 'f4-avl-icone-recusa'}),
      texto('f4-avl-alerta', fim, 0, 'desbalanceado', 'end'));
  }
  return grupo;
}

function descricao(nos, desbalanceado) {
  if (!nos.length) return 'Árvore AVL vazia.';
  const linhas = nos.map((no) => `${idDaChave(no.chave)} com h ${no.h} e fb `
    + `${fatorEscrito(no.fb)}${idDaChave(no.chave) === desbalanceado ? ', desbalanceado' : ''}`);
  return `Árvore AVL com raiz ${idDaChave(nos[0].chave)}: ${linhas.join('; ')}.`;
}

// O desenho de um quadro. Devolve o <svg> e os pontos, para a próxima transição partir deles.
export function desenharArvore(quadro) {
  const {nos} = quadro;
  const {pontos, vazios, miudo} = posicoes(nos);
  const valores = new Map((quadro.valores ?? nos).map((no) => [idDaChave(no.chave), no]));
  const marcas = {comparados: [], girando: [], desbalanceado: null, repetida: null, pulsar: false,
    ...quadro.marcas};
  const conexoes = [];
  for (const no of nos) {
    for (const chave of [no.esq, no.dir]) {
      if (chave === null) continue;
      const [pai, filho] = [idDaChave(no.chave), idDaChave(chave)];
      const [[x1, y1], [x2, y2]] = [pontos.get(pai), pontos.get(filho)];
      conexoes.push(svg('line', {class: 'f4-avl-aresta', 'data-aresta': `${pai}>${filho}`, x1, y1,
        x2, y2}));
    }
  }
  const ocos = vazios.map(({pai, x, y}) => {
    const [x1, y1] = pontos.get(pai);
    return svg('g', {class: 'f4-avl-oco'},
      svg('line', {class: 'f4-avl-aresta f4-avl-aresta-vazia', x1, y1, x2: x, y2: y}),
      svg('circle', {class: 'f4-avl-vazio', cx: x, cy: y, r: 22}),
      texto('f4-avl-h-vazio', x, y + 44, 'h 0', 'middle'));
  });
  const desenho = svg('svg', {class: miudo ? 'f4-avl f4-avl-densa' : 'f4-avl',
    viewBox: `0 0 ${LARGURA} ${ALTURA}`, width: LARGURA, height: ALTURA, role: 'img',
    'aria-label': descricao(nos, marcas.desbalanceado)}, conexoes, ocos,
  nos.map((no) => desenharNo(no, pontos.get(idDaChave(no.chave)), miudo, valores, marcas)));
  if (!nos.length) {
    desenho.append(texto('f4-avl-h-vazio', LARGURA / 2, 74, 'árvore vazia', 'middle'));
  }
  return {desenho, pontos};
}

const animar = (elemento, quadros, opcoes) => elemento.animate(quadros,
  {duration: DURACAO, easing: token('--curva-troca'), ...opcoes});

// FLIP: cada nó parte de onde estava no quadro anterior; o novo desce pelo caminho; as conexões
// que mudaram são desenhadas depois (stroke-dashoffset). Devolve as animações.
export function transicao({desenho, pontos}, anteriores, {novo = null, caminho = []} = {}) {
  const animacoes = [];
  const em = ([x, y]) => `translate(${x}px, ${y}px)`;
  for (const grupo of desenho.querySelectorAll('[data-chave]')) {
    const id = grupo.dataset.chave;
    const destino = pontos.get(id);
    const origem = anteriores.pontos.get(id);
    if (origem && (origem[0] !== destino[0] || origem[1] !== destino[1])) {
      animacoes.push(animar(grupo, [{transform: em(origem)}, {transform: em(destino)}]));
    } else if (!origem && id === novo && caminho.length) {
      const passos = caminho.map((chave) => pontos.get(chave)).filter(Boolean);
      animacoes.push(animar(grupo, [...passos, destino].map((ponto) => ({transform: em(ponto)})),
        {duration: DURACAO + 200}));
    }
  }
  const antigas = new Set(anteriores.desenho
    ? [...anteriores.desenho.querySelectorAll('[data-aresta]')].map((l) => l.dataset.aresta) : []);
  for (const linha of desenho.querySelectorAll('[data-aresta]')) {
    if (antigas.has(linha.dataset.aresta)) continue;
    const comprimento = Math.hypot(linha.x2.baseVal.value - linha.x1.baseVal.value,
      linha.y2.baseVal.value - linha.y1.baseVal.value);
    linha.style.strokeDasharray = `${comprimento}`;
    animacoes.push(animar(linha, [{strokeDashoffset: comprimento}, {strokeDashoffset: 0}],
      {delay: DURACAO / 2, fill: 'backwards'}));
  }
  return animacoes;
}
