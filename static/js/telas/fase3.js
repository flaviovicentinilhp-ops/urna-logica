// Fase 3 (identidade §9.4): o mapa jogado à mão. A tela manda a ação à API e desenha o estado que
// volta; os eventos da resposta só dizem o que animar. Nenhuma regra de jogo é decidida aqui.
import {api, ErroDaApi} from '../api.js';
import {el, larguraDoTexto, svg} from '../dom.js';
import {COR_DO_REQUISITO, caixa, carregarCenario, desenharPapel, direcao, escolherLugar, icone,
  larguraDoPapel, ligam, linhasDoMapa, papeis, pontosDoMapa, texto} from '../mapa.js';
import {anunciar, casca, controle, faixa, mostrarErro, movimentoReduzido, recompor,
  token} from '../palco.js';
import {reproduzir} from '../reprodutor.js';
import {ESCOLHA_DO_MAPA, ABERTURA, LEGENDAS, chaveEscrita, lista, partesDoEstado} from '../textos.js';

const MAPAS = ['s0', 's1', 's2'];
const DURACAO = 600;
const COMANDOS = {desfazer: 'DESFAZER', reiniciar: 'REINICIAR'};
const ICONE_DO_RESULTADO = {ACEITO: 'icone-check', BLOQUEADO: 'icone-recusa',
  OBJETIVO: 'icone-alvo'};
// Onde o id da porta fica em relação ao cadeado, e a ordem de preferência por direção da conexão.
const DESLOCAMENTOS = {baixo: [0, 38, 'middle'], cima: [0, -38, 'middle'],
  cimaDireita: [18, -27, 'start'], cimaEsquerda: [-18, -27, 'end'],
  baixoDireita: [20, 44, 'middle'], baixoEsquerda: [-20, 44, 'middle'],
  direita: [24, 0, 'start'], esquerda: [-24, 0, 'end']};
const ESPARSO = {deitada: ['baixo', 'cimaDireita', 'cima'],
  subindo: ['baixoDireita', 'baixo', 'cimaEsquerda'],
  descendo: ['baixoEsquerda', 'baixo', 'cimaDireita'], empe: ['direita', 'esquerda']};
const DENSO = {deitada: ['cima', 'baixo', 'cimaDireita'], subindo: ['baixo', 'cima', 'baixoDireita'],
  descendo: ['cima', 'baixo', 'cimaDireita'], empe: ['esquerda', 'direita']};

let vista = null; // a tela aberta

// --- A API ---

async function iniciarMapa(id) {
  return {...await api.fase(3, 'iniciar', {cenario: id}), acao: null};
}

// Uma ficha da rota (ou uma jogada): a letra do vértice, "desfazer" ou "reiniciar".
async function enviar(ficha) {
  if (Object.hasOwn(COMANDOS, ficha)) {
    return {...await api.fase(3, ficha), acao: {tipo: COMANDOS[ficha]}};
  }
  const acao = {tipo: 'MOVER', destino: ficha};
  return {...await api.fase(3, 'acao', {acao}), acao};
}

// --- O que a tela diz ---

const nomeDoLocal = (id) => vista.cenario.vertices.find((v) => v.id === id)?.nome ?? id;

const portaFechada = (estado, a, b) => vista.cenario.portas.find(
  (porta) => ligam(porta.aresta, a, b) && !estado.portas.includes(porta.id));

const portaRecusada = ({estado, resultado, acao}) => (resultado === 'BLOQUEADO'
  && acao?.tipo === 'MOVER' ? portaFechada(estado, estado.pos, acao.destino)?.id : null) ?? null;

const ehMecanismo = (requisito) => vista.cenario.vertices.some((v) => v.mecanismo === requisito);

function mancheteDaRecusa(estado, acao) {
  if (acao?.tipo !== 'MOVER') return 'A jogada foi recusada.';
  const porta = portaFechada(estado, estado.pos, acao.destino);
  if (porta) {
    const meio = ehMecanismo(porta.requisito) ? 'o mecanismo' : 'a pista';
    return `${acao.destino} só abre com ${meio} ${porta.requisito}.`;
  }
  return vista.cenario.arestas.some((par) => ligam(par, estado.pos, acao.destino))
    ? 'A jogada foi recusada.' : `Não há passagem de ${estado.pos} para ${acao.destino}.`;
}

// "as portas de F" quando todas chegam ao mesmo local; senão os ids.
function quaisPortas(ids) {
  const arestas = ids.map((id) => vista.cenario.portas.find((porta) => porta.id === id).aresta);
  const comum = arestas[0].find((v) => arestas.every((aresta) => aresta.includes(v)));
  if (ids.length > 1 && comum) return `as portas de ${comum}`;
  return ids.length === 1 ? `a porta ${ids[0]}` : `as portas ${lista(ids)}`;
}

// A regra do mapa, montada das portas dele (identidade §5: o callout "REGRA").
function regra() {
  const {portas, vertices, destino} = vista.cenario;
  const primeiras = portas.filter(
    (porta, i) => portas.findIndex((outra) => outra.requisito === porta.requisito) === i);
  if (primeiras.length === 1 && !ehMecanismo(primeiras[0].requisito)) {
    return 'A rota final precisa passar por um ponto de autenticação, a pista '
      + `${primeiras[0].requisito}, antes do ${nomeDoLocal(destino)}.`;
  }
  const exemplo = (porta) => (ehMecanismo(porta.requisito)
    ? `${porta.id}, o mecanismo ${porta.requisito} de `
      + vertices.find((v) => v.mecanismo === porta.requisito).id
    : `${porta.id}, a pista ${porta.requisito}`);
  const emOrdem = [...primeiras.filter((porta) => !ehMecanismo(porta.requisito)),
    ...primeiras.filter((porta) => ehMecanismo(porta.requisito))];
  return `Cada porta pede o que vem antes do @: ${emOrdem.map(exemplo).join('; ')}.`;
}

// O fecho de uma rota: que pista (ou mecanismo) abriu cada porta atravessada, na ordem do percurso,
// como "SEQ, coletada em E, abriu a entrada de G; AUT, coletada em D, abriu a de F."
function comoAbriu(percurso) {
  const {portas, vertices} = vista.cenario;
  const feitos = [];
  percurso.slice(1).forEach((para, i) => {
    const porta = portas.find((p) => ligam(p.aresta, percurso[i], para));
    if (!porta || feitos.some((feito) => feito.requisito === porta.requisito)) return;
    const origem = vertices.find(
      (v) => v.pista === porta.requisito || v.mecanismo === porta.requisito);
    feitos.push({requisito: porta.requisito, para, onde: origem.id,
      verbo: ehMecanismo(porta.requisito) ? 'acionado' : 'coletada'});
  });
  return feitos.map(({requisito, para, onde, verbo}, i) =>
    `${requisito}, ${verbo} em ${onde}, abriu ${i ? 'a de' : 'a entrada de'} ${para}`).join('; ');
}

// Manchete e frase de apoio, a partir da resposta: resultado, ação mandada, eventos e estado.
function narrar({estado, resultado, acao, eventos, aviso}) {
  const {cenario} = vista;
  const um = (tipo) => eventos.find((evento) => evento.t === tipo);
  const andar = um('andar');
  const percurso = [cenario.inicio, ...estado.trilha];
  const parado = `A ficha continua em ${estado.pos}, com ${estado.energia} de energia: jogada `
    + 'recusada não gasta energia nem entra no histórico.';
  if (estado.concluida) {
    let narracao = `${cenario.destino} é o destino. ${estado.conclusao}`;
    if (resultado === 'BLOQUEADO') {
      narracao = 'A partida terminou: reinicie ou troque de mapa para jogar de novo.';
    } else if (um('selo')) {
      const causas = comoAbriu(percurso);
      narracao = causas ? `${causas}.` : `${cenario.destino} é o destino: trilha reconstruída.`;
    }
    return {narracao,
      manchete: ['Rota concluída: ', el('span', {class: 'f3-sem-quebra'}, percurso.join(' → '))]};
  }
  if (resultado === 'BLOQUEADO') {
    return {manchete: mancheteDaRecusa(estado, acao), narracao: parado};
  }
  if (!resultado) {
    if (!estado.trilha.length) return {manchete: ABERTURA.manchete, abertura: true};
    return {manchete: `Você está em ${estado.pos}, ${nomeDoLocal(estado.pos)}.`,
      narracao: 'Partida retomada de onde parou.'};
  }
  if (acao.tipo === 'DESFAZER') {
    return {manchete: `Você voltou para ${estado.pos}.`, narracao:
      `A ficha voltou de ${andar.de} para ${andar.para}, com ${andar.energia} de energia.`};
  }
  const pista = um('pista')?.id;
  const mecanismo = um('mecanismo')?.id;
  const abertas = eventos.filter((evento) => evento.t === 'porta').map((evento) => evento.id);
  const feitos = [`foi de ${andar.de} para ${andar.para}`];
  if (pista) feitos.push(`coletou a pista ${pista}`);
  if (mecanismo) feitos.push(`acionou o mecanismo ${mecanismo}`);
  if (abertas.length) {
    feitos.push(`liberou ${abertas.length === 1 ? 'a porta' : 'as portas'} ${lista(abertas)}`);
  }
  let manchete = `Você está em ${estado.pos}, ${nomeDoLocal(estado.pos)}.`;
  if (abertas.length) {
    const causa = pista ? `A pista ${pista}` : `O mecanismo ${mecanismo}`;
    manchete = `${causa} abriu ${quaisPortas(abertas)}.`;
  } else if (pista) manchete = `Você coletou a pista ${pista}.`;
  else if (aviso) {
    const verbo = percurso.slice(0, -1).includes(estado.pos) ? 'voltou' : 'foi';
    return {manchete: `Voltar a ${estado.pos} não trouxe nada novo.`, narracao:
      `A ficha ${verbo} de ${andar.de} para ${andar.para}. A jogada vale, mas esta configuração `
      + 'já foi vista com energia maior ou igual.'};
  }
  return {manchete, narracao: `A ficha ${lista(feitos)}.`};
}

function textoDoAnuncio(resposta) {
  const {resultado, motivo, aviso, eventos} = resposta;
  if (!resultado) return vista.elemento.querySelector('.manchete')?.textContent ?? '';
  const selo = eventos.find((evento) => evento.t === 'selo');
  if (selo) return `${resultado}. Selo ${selo.i} recuperado: ${casca.nomesSelos[selo.i - 1]}`;
  return motivo || aviso ? `${resultado}: ${motivo || aviso}` : resultado;
}

// --- A coluna lateral ---

function resultadoDaJogada({resultado, motivo, aviso, eventos}) {
  const selo = eventos.find((evento) => evento.t === 'selo');
  return [
    el('p', {class: resultado === 'BLOQUEADO' ? 'resultado resultado-bloqueado f3-resultado'
      : 'resultado f3-resultado'},
    el('span', {class: `icone ${ICONE_DO_RESULTADO[resultado]}`, 'aria-hidden': 'true'}),
    el('span', {class: 'resultado-rotulo'}, resultado),
    aviso && [el('span', {class: 'f3-separador', 'aria-hidden': 'true'}, '·'),
      el('span', {class: 'icone icone-ja-explorado', 'aria-hidden': 'true'}),
      el('span', {class: 'resultado-rotulo'}, aviso)]),
    selo && el('p', {class: 'f3-selo-anuncio'},
      el('span', {class: 'icone icone-escudo', 'aria-hidden': 'true'}),
      `Selo ${selo.i} recuperado: ${casca.nomesSelos[selo.i - 1]}`),
    resultado === 'BLOQUEADO' && el('div', {class: 'callout f3-motivo'},
      el('p', {class: 'sobretitulo'}, 'Por que foi recusado'),
      el('p', {class: 'callout-texto'}, motivo)),
  ];
}

function ultimasAcoes(historico) {
  if (!historico.length) return null;
  return el('section', {class: 'f3-bloco projetor-oculto', 'aria-labelledby': 'titulo-historico'},
    el('h2', {class: 'sobretitulo', id: 'titulo-historico'}, 'Últimas ações'),
    el('ol', {class: 'f3-historico'}, historico.slice(0, 5).map((acao, i) => el('li',
      {class: 'f3-acao'},
      el('span', {class: 'icone icone-commit', 'aria-hidden': 'true'}),
      el('span', {class: 'f3-acao-texto'}, `${acao.de} → ${acao.destino}`),
      i === 0 && el('span', {class: 'ponteiro'}, '← topo')))));
}

// Uma linha por ação candidata, na ordem da API, com o veredito de validar sem mudança.
function saidasDoLocal({estado, saidas}) {
  return el('section', {class: 'f3-bloco', 'aria-labelledby': 'titulo-saidas'},
    el('h2', {class: 'sobretitulo', id: 'titulo-saidas'}, `Saídas de ${estado.pos}`),
    el('ul', {class: 'f3-saidas'}, saidas.map(({acao, ok, motivo}) => el('li', {},
      el('button', {class: 'f3-saida', type: 'button', 'aria-keyshortcuts': acao.destino,
        'aria-disabled': ok ? null : 'true', 'data-destino': acao.destino,
        aoClicar: () => jogar(acao.destino)},
      el('kbd', {class: 'tecla'}, acao.destino),
      el('span', {class: 'f3-saida-nome'}, nomeDoLocal(acao.destino)),
      el('span', {class: 'f3-saida-situacao'},
        !ok && el('span', {class: 'icone icone-cadeado', 'aria-hidden': 'true'}),
        ok ? 'livre' : motivo))))));
}

function lateral() {
  const {resposta} = vista;
  const secao = el('section', {class: 'lateral lateral-5 f3-lateral',
    'aria-label': 'Manchete, resultado, últimas ações e saídas'});
  if (!resposta) {
    secao.append(el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'},
      'Escolha o mapa.'),
    el('p', {class: 'lede f3-lede'}, ESCOLHA_DO_MAPA));
    return secao;
  }
  const fala = narrar(resposta);
  const partes = [
    el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, fala.manchete),
    fala.abertura && el('p', {class: 'lede f3-lede projetor-oculto'}, ABERTURA.lede),
    fala.abertura && el('div', {class: 'callout f3-regra projetor-oculto'},
      el('p', {class: 'sobretitulo'}, 'Regra'),
      el('p', {class: 'callout-texto'}, regra())),
    resposta.resultado && resultadoDaJogada(resposta),
    fala.narracao
      && el('p', {class: 'corpo corpo-apoio f3-narracao projetor-oculto'}, fala.narracao),
    el('div', {class: 'f3-escolhas'}, ultimasAcoes(resposta.estado.historico),
      saidasDoLocal(resposta)),
  ];
  secao.append(...partes.flat().filter(Boolean));
  return secao;
}

// --- O mapa ---

function marcasDaFicha(ids, [cx, cy], embaixo) {
  const largura = Math.max(0, ...ids.map((id) => 38 + larguraDoTexto(id, 22)));
  return ids.map((id, i) => {
    const y = cy + (embaixo ? 56 + 30 * i : -56 - 30 * i);
    const x = cx - largura / 2;
    return svg('g', {class: 'f3-ficha-pista'},
      svg('rect', {class: 'mapa-halo', x, y: y - 14, width: largura, height: 28}),
      icone('chave', x + 4, y - 12, {classe: COR_DO_REQUISITO[id]}), texto(id, x + 34, y));
  });
}

const trecho = ([x1, y1], [x2, y2]) => svg('path', {class: 'mapa-trilha',
  d: `M ${x1} ${y1} L ${x2} ${y2}`});

function desenharMapa(estado, recusada) {
  const {cenario} = vista;
  const denso = cenario.vertices.length > 6; // no S2 cabem só os papéis, sem o nome dos locais
  const pontos = pontosDoMapa(cenario, 0.9, -48, -160);
  const xs = Object.values(pontos).map(([x]) => x);
  const ys = Object.values(pontos).map(([, y]) => y);
  const meio = (Math.min(...ys) + Math.max(...ys)) / 2;
  const emCima = (id) => pontos[id][1] <= meio;
  const rotulos = [];
  const ocupadas = Object.values(pontos).map(([x, y]) => caixa(x - 32, y, 64, 'start', 64));
  for (const vertice of cenario.vertices) {
    const [cx, cy] = pontos[vertice.id];
    const lado = emCima(vertice.id) ? -1 : 1;
    const ancora = cx === Math.min(...xs) ? 'start' : cx === Math.max(...xs) ? 'end' : 'middle';
    const borda = cx + {start: -30, middle: 0, end: 30}[ancora];
    let y = cy + lado * (denso ? 60 : 66);
    if (!denso) {
      rotulos.push(texto(vertice.nome, borda, y, {classe: 'mapa-nome', ancora}));
      ocupadas.push(caixa(borda, y, larguraDoTexto(vertice.nome, 24), ancora));
      y += lado * 32;
    }
    const ligado = cenario.portas.some((porta) => porta.requisito === vertice.mecanismo
      && estado.portas.includes(porta.id));
    for (const papel of papeis(cenario, vertice)) {
      // a engrenagem só ganha a cor depois de acionada (a porta dela está aberta no estado)
      if (papel.icone === 'engrenagem' && !ligado) delete papel.cor;
      const largura = larguraDoPapel(papel);
      const x = borda - largura * {start: 0, middle: 0.5, end: 1}[ancora];
      rotulos.push(...desenharPapel(papel, x, y));
      ocupadas.push(caixa(x, y, largura));
      y += lado * 30;
    }
  }
  const segmentos = cenario.arestas.map(([a, b]) => [pontos[a], pontos[b]]);
  const grupos = {};
  for (const porta of cenario.portas) {
    const [p, q] = porta.aresta.map((id) => pontos[id]);
    const [mx, my] = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    const marcada = porta.id === recusada;
    const largura = larguraDoTexto(porta.id, 22) + (marcada ? 32 : 0);
    const lugar = escolherLugar((denso ? DENSO : ESPARSO)[direcao(p, q)].map((nome) => {
      const [dx, dy, ancora] = DESLOCAMENTOS[nome];
      return {x: mx + dx, y: my + dy, ancora, caixa: caixa(mx + dx, my + dy, largura, ancora)};
    }), ocupadas, segmentos);
    ocupadas.push(lugar.caixa);
    const aberta = estado.portas.includes(porta.id);
    grupos[porta.id] = svg('g', {class: 'porta', 'data-porta': porta.id,
      'data-aberta': aberta ? 'sim' : 'nao'},
    svg('circle', {class: marcada ? 'f3-porta-recusada' : 'mapa-halo', cx: mx, cy: my,
      r: marcada ? 22 : 18}),
    icone(aberta ? 'cadeado-aberto' : 'cadeado', mx - 12, my - 12, {classe: 'porta-cadeado'}),
    marcada ? [icone('recusa', lugar.caixa.x1, lugar.y - 12, {classe: 'f3-recusa-icone'}),
      texto(porta.id, lugar.caixa.x1 + 32, lugar.y, {classe: 'mapa-nota-forte f3-recusa-id'})]
      : texto(porta.id, lugar.x, lugar.y, {ancora: lugar.ancora}));
  }
  const percurso = [cenario.inicio, ...estado.trilha];
  const trilha = svg('g', {class: 'f3-trilha-no-mapa'},
    percurso.slice(1).map((id, i) => trecho(pontos[percurso[i]], pontos[id])));
  const vertices = cenario.vertices.map((v) => {
    const [cx, cy] = pontos[v.id];
    return svg('g', {class: 'vertice f3-vertice', 'data-vertice': v.id, aoClicar: () => jogar(v.id)},
      svg('circle', {class: 'vertice-disco', cx, cy, r: 30}),
      svg('text', {class: 'vertice-letra', x: cx, y: cy}, v.id));
  });
  const [fx, fy] = pontos[estado.pos];
  const ficha = svg('g', {class: 'ficha'},
    svg('circle', {class: 'ficha-halo', cx: fx, cy: fy, r: 38}),
    svg('circle', {class: 'ficha-disco', cx: fx, cy: fy, r: 34}),
    icone('pessoa', fx - 10, fy - 27, {lado: 20}),
    svg('text', {class: 'f3-ficha-letra', x: fx, y: fy + 13}, estado.pos));
  const marcas = svg('g', {class: 'f3-marcas'},
    marcasDaFicha(estado.pistas, [fx, fy], emCima(estado.pos)));
  const altura = Math.max(400, Math.max(...ys) + 72);
  const desenho = svg('svg', {class: 'mapa f3-mapa', viewBox: `0 0 984 ${altura}`, width: 984,
    height: altura, role: 'img', 'aria-label': `Mapa ${cenario.id.toUpperCase()}, `
      + `${cenario.vertices.length} locais e ${cenario.arestas.length} conexões. A ficha está em `
      + `${estado.pos}, ${nomeDoLocal(estado.pos)}; a trilha foi ${percurso.join(', ')}.`},
  linhasDoMapa(cenario, pontos), trilha, Object.values(grupos), vertices, rotulos, ficha, marcas);
  return {desenho, pontos, emCima, ficha, marcas, trilha, grupos};
}

function palcoDaFase() {
  const {cenario, resposta} = vista;
  const secao = el('section', {class: 'palco-principal palco-7 f3-palco',
    'aria-label': 'Mapa, energia, trilha e estado', 'data-entrada': 'visual'});
  if (!resposta) return secao;
  const {estado} = resposta;
  const mapa = desenharMapa(estado, portaRecusada(resposta));
  const numero = el('span', {class: 'placar-menor-numero'}, estado.energia);
  const segmentos = Array.from({length: cenario.energia_inicial}, (_, i) => el('li',
    {class: i < estado.energia ? 'f3-segmento f3-segmento-cheio' : 'f3-segmento'}));
  vista.refs = {...mapa, numero, segmentos};
  secao.append(
    el('figure', {class: 'f3-figura'},
      el('figcaption', {class: 'f3-mapa-legenda'},
        el('span', {class: 'sobretitulo'}, LEGENDAS[cenario.id]),
        el('span', {class: 'nota'},
          `${cenario.vertices.length} locais e ${cenario.arestas.length} conexões`)),
      mapa.desenho),
    el('div', {class: 'f3-painel'},
      el('div', {class: 'f3-energia'},
        el('p', {class: 'sobretitulo'}, 'Energia'),
        el('div', {class: 'f3-energia-linha'},
          el('p', {class: 'placar-menor'}, numero,
            el('span', {class: 'placar-legenda'}, `de ${cenario.energia_inicial}`)),
          el('ol', {class: 'f3-segmentos', 'aria-hidden': 'true'}, segmentos)),
        el('p', {class: 'nota'}, 'cada movimento gasta 1')),
      el('div', {class: 'f3-trilha'},
        el('p', {class: 'sobretitulo'}, 'Trilha'),
        el('p', {class: 'f3-trilha-texto'}, [cenario.inicio, ...estado.trilha].join(' → ')))),
    el('dl', {class: 'decodificado f3-estado'},
      el('dt', {class: 'sobretitulo'}, 'Estado'),
      el('dd', {class: 'decodificado-estado'},
        el('span', {class: 'estado'}, estado.rotulo), ' · chave ',
        el('span', {class: 'chave-estado'}, chaveEscrita(estado.chave))),
      el('dd', {class: 'decodificado-linha'}, partesDoEstado(estado).join(' · '))));
  return secao;
}

// --- Faixa, rodapé e a tela inteira ---

const abasDeMapa = () => el('div', {class: 'abas'},
  el('span', {class: 'abas-rotulo', id: 'rotulo-mapa'}, 'mapa:'),
  el('div', {class: 'abas', role: 'tablist', 'aria-labelledby': 'rotulo-mapa'},
    MAPAS.map((id) => el('button', {class: 'aba', type: 'button', role: 'tab', 'data-mapa': id,
      'aria-selected': String(vista.cenario?.id === id), aoClicar: () => escolherMapa(id)},
    id.toUpperCase()))));

function rodape() {
  const pe = el('footer', {class: 'rodape f3-rodape', 'aria-label': 'Ações da fase'});
  if (!vista.resposta) return pe;
  pe.append(
    el('div', {class: 'controles'},
      controle([el('span', {class: 'icone icone-estorno', 'aria-hidden': 'true'}), 'Desfazer'],
        'U', 'U', () => jogar('desfazer')),
      controle('Reiniciar', 'R', 'R', pedirReinicio)),
    el('p', {class: 'nota'}, 'mover: a letra do local, ou as setas e Enter numa saída'));
  return pe;
}

function pintar() {
  const {elemento, controles} = vista;
  const focada = [...elemento.querySelectorAll('.f3-saida')].indexOf(document.activeElement);
  const comFoco = elemento.contains(document.activeElement);
  vista.confirmacao = null;
  vista.refs = null;
  elemento.dataset.mapa = vista.cenario?.id ?? '';
  elemento.replaceChildren(faixa('Fase 3 · O Mapa das Seções', controles, {abas: abasDeMapa()}),
    lateral(), palcoDaFase(), rodape());
  const saidas = elemento.querySelectorAll('.f3-saida');
  if (focada >= 0 && saidas.length) saidas[Math.min(focada, saidas.length - 1)].focus();
  else if (comFoco) elemento.focus({preventScroll: true});
}

// --- Animação: reproduz os eventos; o último quadro sai do estado da resposta ---

const semAnimacao = () => vista.semMovimento || movimentoReduzido();

const animar = (elemento, quadros) => elemento.animate(quadros,
  {duration: DURACAO, easing: token('--curva-troca'), fill: 'both'}).finished.catch(() => {});

// A ficha anda pela conexão, um segmento de energia esvazia e a trilha se desenha atrás.
async function andar({pontos, ficha, marcas, trilha, numero, segmentos}, evento, antes) {
  const [de, para] = [pontos[evento.de], pontos[evento.para]];
  ficha.querySelector('.f3-ficha-letra').textContent = evento.para;
  const comprimento = Math.hypot(para[0] - de[0], para[1] - de[1]);
  const volta = evento.energia > antes; // o desfazer devolve a energia
  const desloca = [{transform: 'translate(0px, 0px)'},
    {transform: `translate(${para[0] - de[0]}px, ${para[1] - de[1]}px)`}];
  const animacoes = [animar(ficha, desloca), animar(marcas, desloca)];
  const risco = volta ? trilha.lastElementChild : trecho(de, para);
  if (!volta) trilha.append(risco);
  if (risco) {
    risco.style.strokeDasharray = `${comprimento} ${comprimento + 40}`;
    const quadros = [{strokeDashoffset: comprimento + 20}, {strokeDashoffset: 0}];
    animacoes.push(animar(risco, volta ? quadros.reverse() : quadros));
  }
  const segmento = segmentos[volta ? antes : evento.energia];
  if (segmento) {
    const tinta = el('span', {class: 'f3-segmento-tinta'});
    segmento.classList.remove('f3-segmento-cheio');
    segmento.append(tinta);
    const quadros = [{opacity: 1}, {opacity: 0}];
    animacoes.push(animar(tinta, volta ? quadros.reverse() : quadros));
  }
  await Promise.all(animacoes);
  numero.textContent = evento.energia;
}

function coletar({pontos, emCima, desenho}, ids, local) {
  const nova = marcasDaFicha(ids, pontos[local], emCima(local)).at(-1);
  desenho.append(nova);
  return animar(nova, [{opacity: 0, transform: 'translateY(-16px)'},
    {opacity: 1, transform: 'translateY(0px)'}]);
}

// Cresce ou gira em torno do próprio centro (no <use>, o transform-box não vale).
function centrar(desenho) {
  const [x, y] = ['x', 'y'].map((eixo) => Number(desenho.getAttribute(eixo)) + 12);
  desenho.style.transformOrigin = `${x}px ${y}px`;
  return desenho;
}

function abrirPorta({grupos}, id) {
  const grupo = grupos[id];
  const fechado = grupo.querySelector('.porta-cadeado');
  const aberto = centrar(icone('cadeado-aberto', Number(fechado.getAttribute('x')),
    Number(fechado.getAttribute('y')), {classe: 'porta-cadeado'}));
  grupo.append(aberto);
  grupo.dataset.aberta = 'sim';
  return Promise.all([animar(fechado, [{opacity: 1}, {opacity: 0}]),
    animar(aberto, [{opacity: 0, transform: 'scale(1.8)'}, {opacity: 1, transform: 'scale(1)'}])]);
}

// A engrenagem gira e ganha a cor do mecanismo acionado, que a legenda já escreve ao lado.
function girar({desenho}, id) {
  const engrenagem = desenho.querySelector('use[href$="#engrenagem"]');
  engrenagem?.classList.add(COR_DO_REQUISITO[id]);
  return engrenagem && animar(centrar(engrenagem),
    [{transform: 'rotate(0deg)'}, {transform: 'rotate(180deg)'}]);
}

async function animarEventos(eventos, anterior) {
  const atual = vista;
  const {geracao, refs} = atual;
  const vivo = () => vista === atual && atual.geracao === geracao;
  const juntos = []; // pista, mecanismo e portas acontecem juntos, depois do passo
  const carregadas = [...anterior.pistas];
  let energia = anterior.energia;
  let local = anterior.pos;
  await reproduzir(eventos, {
    andar: async (evento) => {
      if (!vivo()) return;
      await andar(refs, evento, energia);
      energia = evento.energia;
      local = evento.para;
    },
    pista: (evento) => {
      carregadas.push(evento.id);
      if (vivo()) juntos.push(coletar(refs, carregadas, local));
    },
    porta: (evento) => { if (vivo()) juntos.push(abrirPorta(refs, evento.id)); },
    mecanismo: (evento) => { if (vivo()) juntos.push(girar(refs, evento.id)); },
  });
  await Promise.all(juntos);
}

async function apresentar(resposta) {
  const atual = vista;
  const anterior = atual.resposta?.estado;
  const anima = anterior && !semAnimacao() && resposta.eventos.length > 0;
  if (anima) await animarEventos(resposta.eventos, anterior);
  if (vista !== atual) return;
  atual.resposta = resposta;
  casca.selos = resposta.selos;
  pintar();
  if (anima) recompor();
}

// --- Fila de jogadas, interrupção e rota ---

// As jogadas entram em fila; a tela fica marcada como ocupada até a última terminar.
function emFila(operacao) {
  const atual = vista;
  atual.ocupacao += 1;
  atual.elemento.dataset.ocupado = '';
  atual.fila = atual.fila.then(async () => {
    if (vista === atual) await operacao(atual);
  }).catch((erro) => {
    if (!(erro instanceof ErroDaApi)) console.error(erro);
    if (vista === atual) mostrarErro(erro.motivo ?? String(erro));
  }).finally(() => {
    atual.ocupacao -= 1;
    if (!atual.ocupacao) delete atual.elemento.dataset.ocupado;
  });
}

function pausa(ms) {
  const atual = vista;
  return new Promise((pronto) => {
    const relogio = setTimeout(pronto, ms);
    atual.acordar = () => { clearTimeout(relogio); pronto(); };
  });
}

// Pula para o fim o que está sendo animado (End ou uma nova jogada).
function interromper() {
  vista.geracao += 1;
  vista.acordar?.();
  for (const animacao of vista.elemento.getAnimations({subtree: true})) animacao.finish();
}

// A rota grava as fichas mandadas, para reproduzir a tela atual (identidade §4).
function gravarRota() {
  if (!location.hash.startsWith('#/fase/3')) return; // a pessoa já está saindo daqui
  const consulta = [`cenario=${vista.cenario.id}`,
    vista.jogadas.length ? `jogadas=${vista.jogadas.join(',')}` : '',
    vista.semMovimento ? 'movimento=0' : ''].filter(Boolean).join('&');
  vista.controles.gravarRota(`#/fase/3?${consulta}`);
}

function jogar(ficha) {
  if (!vista?.cenario || vista.confirmacao) return;
  interromper();
  emFila(async (atual) => {
    const resposta = await enviar(ficha);
    if (vista !== atual) return;
    atual.jogadas = ficha === 'reiniciar' ? [] : [...atual.jogadas, ficha];
    gravarRota();
    await apresentar(resposta);
    if (vista === atual) anunciar(textoDoAnuncio(resposta));
  });
}

function iniciar(id) {
  interromper();
  emFila(async (atual) => {
    const resposta = await iniciarMapa(id);
    const cenario = await carregarCenario(id);
    if (vista !== atual) return;
    Object.assign(atual, {cenario, resposta, jogadas: []});
    casca.selos = resposta.selos;
    pintar();
    gravarRota();
    anunciar(textoDoAnuncio(resposta));
  });
}

// --- Confirmações ---

function fecharConfirmacao() {
  const aberta = vista.confirmacao;
  if (!aberta) return;
  vista.confirmacao = null;
  aberta.pe.replaceChildren(...aberta.antes);
}

function confirmar(tipo, pergunta, rotulo, tecla, acao) {
  fecharConfirmacao();
  const pe = vista.elemento.querySelector('.f3-rodape');
  const confirmado = () => { fecharConfirmacao(); acao(); };
  const painel = el('div', {class: 'f3-confirmacao', role: 'alertdialog', 'aria-label': pergunta},
    el('p', {class: 'rotulo'}, pergunta),
    controle(rotulo, tecla, tecla, confirmado, {principal: true}),
    controle('Voltar', 'Esc', 'Escape', fecharConfirmacao));
  vista.confirmacao = {tipo, confirmado, pe, antes: [...pe.childNodes]};
  pe.replaceChildren(painel);
  // no reinício, o Enter volta: só R de novo (ou o clique) apaga a partida
  painel.querySelectorAll('button')[tipo === 'trocar' ? 0 : 1].focus();
  anunciar(`${pergunta} ${tecla} confirma, Esc volta.`);
}

function pedirReinicio() {
  if (vista.cenario) {
    confirmar('reiniciar', 'Reiniciar a Fase 3? O histórico desta partida se perde.', 'Reiniciar',
      'R', () => jogar('reiniciar'));
  }
}

function escolherMapa(id) {
  if (vista.cenario?.id === id) return;
  if (!vista.resposta) iniciar(id);
  else {
    confirmar('trocar', 'Trocar de mapa reinicia a Fase 3.', 'Trocar', 'Enter',
      () => iniciar(id));
  }
}

function focarSaida(passo) {
  const saidas = [...vista.elemento.querySelectorAll('.f3-saida')];
  if (!saidas.length) return false;
  const atual = saidas.indexOf(document.activeElement);
  const primeira = passo > 0 ? 0 : saidas.length - 1;
  saidas[atual < 0 ? primeira : (atual + passo + saidas.length) % saidas.length].focus();
  return true;
}

export const fase3 = {
  // Com cenário ou jogadas na rota, começa e repete as fichas; sem eles, retoma a partida.
  async preparar(rota, estado) {
    const pedido = rota.parametros.get('cenario');
    const jogadas = (rota.parametros.get('jogadas') ?? '').split(',').filter(Boolean);
    const andamento = estado.fases['3'];
    if (pedido || jogadas.length) {
      const id = pedido ?? andamento?.estado.cenario ?? 's1';
      const respostas = [await iniciarMapa(id)];
      for (const ficha of jogadas) respostas.push(await enviar(ficha));
      return {respostas, jogadas, cenario: await carregarCenario(id)};
    }
    if (!andamento) return {respostas: [], jogadas: [], cenario: null};
    const retomada = {...andamento, resultado: null, motivo: '', aviso: '', eventos: [],
      selos: estado.selos, acao: null};
    return {respostas: [retomada], jogadas: andamento.estado.trilha,
      cenario: await carregarCenario(andamento.estado.cenario)};
  },

  desenhar(rota, estado, controles, dados) {
    const elemento = el('main', {class: 'palco tela-fase tela-f3', 'aria-labelledby': 'manchete'});
    const anima = !rota.semMovimento && !movimentoReduzido() && dados.respostas.length > 1;
    const ultima = dados.respostas.at(-1) ?? null;
    vista = {elemento, controles, semMovimento: rota.semMovimento, cenario: dados.cenario,
      jogadas: dados.jogadas, resposta: anima ? dados.respostas[0] : ultima,
      depois: anima ? dados.respostas.slice(1) : [], geracao: 0, ocupacao: 0,
      fila: Promise.resolve(), acordar: null, confirmacao: null, refs: null};
    if (ultima) casca.selos = ultima.selos;
    pintar();
    return elemento;
  },

  // Com movimento, a rota com jogadas é reproduzida uma a uma depois da entrada da tela.
  montar() {
    const {depois} = vista;
    if (!depois.length) return;
    emFila(async (atual) => {
      const {geracao} = atual;
      await pausa(900);
      for (const resposta of depois) {
        if (vista !== atual || atual.geracao !== geracao) break;
        await apresentar(resposta);
        if (atual.geracao === geracao) await pausa(300);
      }
      if (vista !== atual) return;
      atual.resposta = depois.at(-1);
      pintar();
      recompor();
      anunciar(textoDoAnuncio(atual.resposta));
    });
  },

  anuncio() {
    if (vista.depois.length) return '';
    return vista.resposta?.resultado ? textoDoAnuncio(vista.resposta) : null;
  },

  tecla(evento) {
    const nome = evento.key;
    const letra = nome.length === 1 ? nome.toUpperCase() : '';
    const aberta = vista.confirmacao;
    if (aberta) {
      if (nome === 'Escape') fecharConfirmacao();
      else if (aberta.tipo === 'reiniciar' && letra === 'R') aberta.confirmado();
      else return letra !== '' && letra !== '?' && letra !== 'P'; // o resto espera a resposta
      return true;
    }
    if (nome === 'End') {
      interromper();
      return true;
    }
    if (!vista.cenario || evento.repeat) return false;
    if (letra === 'U') jogar('desfazer');
    else if (letra === 'R') pedirReinicio();
    else if (nome === 'ArrowDown' || nome === 'ArrowRight') return focarSaida(1);
    else if (nome === 'ArrowUp' || nome === 'ArrowLeft') return focarSaida(-1);
    else if (letra && vista.cenario.vertices.some((v) => v.id === letra)) jogar(letra);
    else return false;
    return true;
  },

  sair() {
    if (!vista) return;
    interromper();
    vista = null;
  },
};
