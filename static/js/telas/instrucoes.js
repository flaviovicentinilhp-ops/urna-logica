// Instruções (identidade §9.10): título, objetivo, selo, regras com a resposta do jogo e o exemplo
// jogado numa partida temporária. Tudo vem de GET /api/instrucoes/<n>; daqui são só as teclas.
import {api} from '../api.js';
import {criarControles} from '../controles.js';
import {el, svg} from '../dom.js';
import {carregarCenario, desenharPapel, icone, larguraDoPapel, ligam, linhasDoMapa, papeis,
  pontosDoMapa, texto} from '../mapa.js';
import {anunciar, casca, classeDoSelo, faixa, movimentoReduzido} from '../palco.js';
import {criarReproducao} from '../reprodutor.js';
import {ASSUNTOS, TECLAS_DAS_FASES, lista} from '../textos.js';

const ICONES = {ACEITO: 'icone-check', BLOQUEADO: 'icone-recusa', OBJETIVO: 'icone-alvo'};
// como cada ação do exemplo se escreve (as que não estão aqui usam o nome em minúsculas)
const ACOES = {
  ESCOLHER_CRITERIO: (acao) => `critério: ${acao.campos.join(', ')}`,
  ESCOLHER_ALGORITMO: (acao) => `algoritmo: ${acao.algoritmo}`,
  INSERIR_PROXIMA: () => 'inserir a próxima chave',
  ESCOLHER_PARTE: (acao) => `abrir a Parte ${acao.parte}`,
  SELECIONAR: (acao) => `lote ${acao.lote}`,
  MOVER: (acao) => `mover para ${acao.destino}`,
};

let vista = null;

const topo = (titulo, nota, id) => el('div', {class: 'g7-topo'},
  el('h2', {class: 'sobretitulo', id}, titulo), el('p', {class: 'nota'}, nota));

const resultado = (nome, classe, ...mais) => el('p', {class: nome === 'BLOQUEADO'
  ? `resultado resultado-bloqueado ${classe}` : `resultado ${classe}`},
el('span', {class: `icone ${ICONES[nome]}`, 'aria-hidden': 'true'}),
el('span', {class: 'resultado-rotulo'}, nome), mais);

// Uma recusa mostra o motivo; uma jogada aceita, o aviso ou a frase que o jogo dá.
function resposta(regra) {
  if (regra.resultado === 'BLOQUEADO') {
    return resultado(regra.resultado, 'g7-resposta',
      el('span', {class: 'resultado-motivo'}, regra.exemplo));
  }
  // em maiúsculas, o exemplo é o aviso do jogo (JÁ EXPLORADO), com o mesmo ícone da Fase 3
  const aviso = regra.exemplo === regra.exemplo.toUpperCase();
  return resultado(regra.resultado, 'g7-resposta',
    el('span', {class: 'g7-separador', 'aria-hidden': 'true'}, '·'),
    aviso && el('span', {class: 'icone icone-ja-explorado', 'aria-hidden': 'true'}),
    el('span', {class: aviso ? 'resultado-rotulo' : 'resultado-motivo'}, regra.exemplo));
}

// Com muitas regras, duas colunas: a regra em cima e a resposta embaixo.
function regras(ficha) {
  const muitas = ficha.regras.length > 8;
  const corpo = muitas
    ? el('ul', {class: 'g7-regras-densas'}, ficha.regras.map((regra) => el('li', {},
      el('p', {}, regra.regra), resposta(regra))))
    : el('table', {class: ficha.regras.length > 6 ? 'g7-regras g7-regras-justas' : 'g7-regras'},
      el('colgroup', {}, el('col', {class: 'g7-col-regra'}), el('col', {class: 'g7-col-resposta'})),
      el('tbody', {}, ficha.regras.map((regra) => el('tr', {},
        el('th', {scope: 'row'}, regra.regra), el('td', {}, resposta(regra))))));
  return el('section', {class: 'g7-regras-bloco', 'aria-labelledby': 'titulo-regras'},
    topo('Regras', 'com a resposta que o jogo mostra', 'titulo-regras'), corpo);
}

// --- O exemplo do mapa (Fase 3) ---

function mapaDoExemplo(cenario, estado) {
  const pontos = pontosDoMapa(cenario, 0.45, 1, -71);
  const percurso = [cenario.inicio, ...estado.trilha];
  const meio = Math.min(...Object.values(pontos).map(([, y]) => y));
  const portas = cenario.portas.map((porta) => {
    const [p, q] = porta.aresta.map((id) => pontos[id]);
    const [mx, my] = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    return svg('g', {},
      svg('circle', {class: 'mapa-halo', cx: mx, cy: my, r: 18}),
      icone(estado.portas.includes(porta.id) ? 'cadeado-aberto' : 'cadeado', mx - 12, my - 12),
      texto(porta.id, mx - 13, my + 36, {ancora: 'middle'}));
  });
  const rotulos = cenario.vertices.flatMap((vertice) => {
    const [cx, cy] = pontos[vertice.id];
    return papeis(cenario, vertice).map((papel) => {
      const largura = larguraDoPapel(papel);
      const x = cx === Math.min(...Object.values(pontos).map(([v]) => v)) ? cx - 24
        : Math.min(cx - largura / 2, 552 - largura);
      return desenharPapel(papel, x, cy === meio ? cy - 52 : cy + 44);
    });
  });
  const [fx, fy] = pontos[estado.pos];
  return svg('svg', {class: 'mapa', viewBox: '0 0 552 212', width: 552, height: 212, role: 'img',
    'aria-label': `Mapa ${cenario.id.toUpperCase()}: a ficha está em ${estado.pos}; a trilha foi `
      + `${percurso.join(', ')}.`},
  linhasDoMapa(cenario, pontos),
  percurso.length > 1 && svg('path', {class: 'mapa-trilha',
    d: percurso.map((id, i) => `${i ? 'L' : 'M'} ${pontos[id].join(' ')}`).join(' ')}),
  portas,
  cenario.vertices.map((v) => svg('g', {class: 'vertice'},
    svg('circle', {class: 'vertice-disco', cx: pontos[v.id][0], cy: pontos[v.id][1], r: 24}),
    svg('text', {class: 'vertice-letra', x: pontos[v.id][0], y: pontos[v.id][1]}, v.id))),
  rotulos,
  svg('g', {class: 'ficha'},
    svg('circle', {class: 'ficha-halo', cx: fx, cy: fy, r: 34}),
    svg('circle', {class: 'ficha-disco', cx: fx, cy: fy, r: 30}),
    icone('pessoa', fx - 9, fy - 24, {lado: 18}),
    svg('text', {class: 'g7-ficha-letra', x: fx, y: fy + 11}, estado.pos)),
  estado.pistas.length > 0 && estado.pos !== 'D'
    && desenharPapel({icone: 'chave', texto: estado.pistas.join(','), cor: 'svg-icone-aut'},
      Math.min(fx - 36, 480), fy + 52));
}

// o que a jogada coletou e liberou, pelos eventos da resposta
function narracao(eventos) {
  const de = (tipo) => eventos.filter((evento) => evento.t === tipo).map((evento) => evento.id);
  const feitos = [];
  if (de('pista').length) feitos.push(`coletou a pista ${lista(de('pista'))}`);
  if (de('porta').length) {
    feitos.push(`liberou ${de('porta').length === 1 ? 'a porta' : 'as portas'} `
      + lista(de('porta')));
  }
  return lista(feitos);
}

function jogada(respostas, i) {
  const r = respostas[i];
  const antes = i ? respostas[i - 1].estado.pos : vista.cenario.inicio;
  const destino = vista.ficha.exemplo.acoes[i].destino;
  const segunda = r.motivo || r.aviso || narracao(r.eventos);
  return el('li', {class: 'g7-jogada'},
    el('span', {class: 'g7-jogada-numero'}, i + 1), ' ',
    el('span', {class: 'g7-jogada-movimento'}, `${antes} → ${destino}`), ' ',
    resultado(r.resultado, ''), ' ',
    el('span', {class: 'estado'}, r.estado.rotulo),
    segunda && el('span', {class: r.motivo ? 'g7-jogada-linha2 resultado-motivo'
      : 'g7-jogada-linha2 g7-jogada-eventos'}, ' ', segunda));
}

function exemploDoMapa(k) {
  const {ficha: {exemplo}, cenario} = vista;
  const {estado} = exemplo.respostas[k - 1];
  const percurso = [cenario.inicio, ...estado.trilha];
  return [
    el('div', {class: 'g7-exemplo-mapa'}, mapaDoExemplo(cenario, estado),
      el('div', {class: 'g7-energia'},
        el('p', {class: 'sobretitulo'}, 'Energia'),
        el('p', {class: 'placar-menor'}, el('span', {class: 'placar-menor-numero'}, estado.energia),
          el('span', {class: 'placar-legenda'}, `de ${cenario.energia_inicial}`)),
        el('ol', {class: 'g7-segmentos', 'aria-hidden': 'true'},
          Array.from({length: cenario.energia_inicial}, (_, i) => el('li', {class:
            i < estado.energia ? 'g7-segmento g7-segmento-cheio' : 'g7-segmento'}))))),
    el('div', {class: 'g7-exemplo-lado'},
      el('ol', {class: 'g7-jogadas', 'aria-label': 'Jogadas do exemplo'},
        exemplo.respostas.slice(0, k).map((_, i) => jogada(exemplo.respostas, i))),
      el('div', {class: 'g7-trilha'}, el('p', {class: 'sobretitulo'}, 'Trilha'),
        el('p', {class: 'g7-trilha-texto'}, percurso.join(' → '))))];
}

// --- O exemplo das outras fases: uma linha por jogada ---

const acaoEscrita = (acao) => ACOES[acao.tipo]?.(acao) ?? acao.tipo.toLowerCase();

function exemploEmLinhas(k) {
  return el('ol', {class: 'g7-passos'}, vista.ficha.exemplo.respostas.slice(0, k).map((r, i) =>
    el('li', {class: 'g7-jogada g7-passo'},
      el('span', {class: 'g7-jogada-numero'}, i + 1),
      el('span', {class: 'g7-jogada-movimento'}, acaoEscrita(vista.ficha.exemplo.acoes[i])),
      resultado(r.resultado, ''),
      el('span', {class: 'resultado-motivo'}, r.motivo || r.aviso))));
}

const nomeDoExemplo = ({cenario}) => (cenario.length === 2 ? cenario.toUpperCase() : cenario);

function notaDoExemplo(ficha, passo) {
  if (!vista.cenario) return 'numa partida à parte, que não mexe na sua';
  const jogadas = `jogadas ${lista(ficha.exemplo.acoes.map((a) => a.destino))}`;
  return passo === ficha.exemplo.respostas.length ? `último quadro das ${jogadas}` : jogadas;
}

function mostrar(k) {
  const {ficha, elemento} = vista;
  const passo = Math.max(1, k);
  const corpo = elemento.querySelector('.g7-exemplo-corpo');
  corpo.replaceChildren(...[vista.cenario ? exemploDoMapa(passo) : exemploEmLinhas(passo)].flat());
  elemento.querySelector('.passo-contador').textContent = `jogada ${passo} de ${
    ficha.exemplo.respostas.length}`;
  elemento.querySelector('.g7-exemplo .nota').textContent = notaDoExemplo(ficha, passo);
  const r = ficha.exemplo.respostas[passo - 1];
  if (vista.pronta) anunciar(`Exemplo, jogada ${passo}: ${r.resultado}. ${r.motivo || r.aviso}`);
}

function comandos(numero) {
  return el('section', {class: 'g7-comandos-bloco projetor-oculto'},
    el('h2', {class: 'sobretitulo'}, 'Comandos'),
    el('dl', {class: 'g7-comandos'}, TECLAS_DAS_FASES[numero].map(([teclas, faz]) => el('div',
      {class: 'g7-comando'},
      el('dt', {}, teclas.map((tecla) => el('kbd', {class: 'tecla'}, tecla))), el('dd', {}, faz)))));
}

const endereco = (numero) => `#/instrucoes/${numero}${vista.semMovimento ? '?movimento=0' : ''}`;

export const instrucoes = {
  async preparar(rota) {
    const ficha = await api.instrucoes(rota.numero);
    const cenario = rota.numero === 3 ? await carregarCenario(ficha.exemplo.cenario) : null;
    return {ficha, cenario};
  },

  desenhar(rota, estado, controles, {ficha, cenario}) {
    const n = rota.numero;
    const total = ficha.exemplo.respostas.length;
    const abas = el('div', {class: 'abas', role: 'tablist', 'aria-label': 'Fase'},
      [1, 2, 3, 4, 5].map((numero) => el('button', {class: 'aba', type: 'button', role: 'tab',
        'aria-selected': String(numero === n), aoClicar: () => controles.ir(endereco(numero))},
      `Fase ${numero}`)));
    const passos = criarControles(total, () => vista.repro);
    const contador = el('p', {class: 'passo-contador'});
    const aperto = ficha.regras.length > 8 ? ' tela-g7-densa'
      : ficha.regras.length > 6 ? ' tela-g7-justa' : '';
    const elemento = el('main', {class: `palco tela-fase tela-g7${aperto}`,
      'aria-labelledby': 'manchete'},
    faixa('Instruções', controles, {abas, comAjuda: false}),
    el('section', {class: 'lateral', 'aria-label': `Título, objetivo, selo e comandos da Fase ${n}`},
      el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, ficha.titulo),
      el('p', {class: 'lede g7-objetivo', 'data-entrada': 'manchete'}, ficha.objetivo),
      el('section', {class: 'g7-selo-bloco'},
        el('h2', {class: 'sobretitulo'}, `Selo ${n}`),
        el('p', {class: 'g7-selo-linha'},
          el('span', {class: classeDoSelo(n), 'aria-hidden': 'true'}),
          el('span', {class: 'selo-nome'}, casca.nomesSelos[n - 1]),
          el('span', {class: 'selo-estrutura'}, ASSUNTOS[n - 1])),
        el('p', {class: 'g7-selo-condicao'}, ficha.selo)),
      comandos(n)),
    el('section', {class: 'palco-principal', 'data-entrada': 'visual',
      'aria-label': `Regras e exemplo da Fase ${n}`},
    regras(ficha),
    el('section', {class: 'g7-exemplo'},
      topo(`Exemplo em ${nomeDoExemplo(ficha.exemplo)}`, '', 'titulo-exemplo'),
      el('div', {class: 'g7-exemplo-corpo'}))),
    el('footer', {class: 'rodape g7-rodape'},
      el('div', {class: 'controles'}, passos.principal, passos.avancar, passos.pular,
        passos.velocidade), contador));
    vista = {elemento, controles, ficha, cenario, semMovimento: rota.semMovimento, pronta: false};
    vista.repro = criarReproducao({passos: total, intervalo: 1200, mostrar: (k) => {
      mostrar(k);
      passos.atualizar(k);
    }});
    return elemento;
  },

  montar() {
    if (vista.semMovimento || movimentoReduzido()) vista.repro.fim();
    else vista.repro.tocar(1800);
    vista.pronta = true;
  },

  anuncio: () => `Instruções da fase: ${vista.ficha.titulo}`,

  tecla(evento, controles) {
    if (/^[1-5]$/.test(evento.key)) controles.ir(endereco(Number(evento.key)));
    else if (evento.key === 'End') vista.repro.fim();
    else if (evento.key === 'ArrowRight') vista.repro.avancar();
    else if (evento.key === 'ArrowLeft') vista.repro.voltar();
    else if (evento.key === ' ' && !evento.target.closest?.('button')) vista.repro.alternar();
    else return false;
    return true;
  },

  sair() {
    vista?.repro.destruir();
    vista = null;
  },
};
