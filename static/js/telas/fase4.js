// Fase 4 (identidade §9.6): o estado que parece igual (Parte A) e a AVL que se reorganiza (Parte B).
// A tela manda a ação e desenha o estado que volta; os eventos da AVL são reproduzidos passo a
// passo. Chaves, movimentos, rotações e recusas são do domínio.
import {api} from '../api.js';
import {desenharArvore, idDaChave, transicao} from '../avl.js';
import {criarControles, marcarExecucao} from '../controles.js';
import {el, larguraDoTexto, svg} from '../dom.js';
import {caixa, carregarCenario, desenharPapel, direcao, escolherLugar, icone, larguraDoPapel,
  ligam, linhasDoMapa, papeis, pontosDoMapa, sobrepoe, texto} from '../mapa.js';
import {anunciar, casca, controle, faixa, movimentoReduzido, recompor} from '../palco.js';
import {caberNaColuna, criarFila, perguntarNoRodape} from '../partida.js';
import {criarReproducao} from '../reprodutor.js';
import {FALTA_A_PARTE_B, IR_PARA_A_PARTE_B, lista, partesDoEstado} from '../textos.js';

const INTERVALO = 900;
const DA_AVL = ['inserir', 'desbalanceado', 'rotacao', 'arvore', 'repetida'];
// o texto de cada caso no quadro ao lado da árvore (design §4.4)
const CASOS = [['LL', 'fb +2 e fb(esq) > 0'], ['RR', 'fb −2 e fb(dir) < 0'],
  ['LR', 'fb +2 e fb(esq) < 0'], ['RL', 'fb −2 e fb(dir) > 0']];
// a resposta de cada botão da Parte A: rótulo, tecla e ficha
const BOTOES = {mesma: ['Mesma chave', 'S', 'mesma'], diferente: ['Chaves diferentes', 'N', 'diferente'],
  1: ['Estado 1', '1', 'qual:1'], 2: ['Estado 2', '2', 'qual:2']};
// onde procurar lugar para cada rótulo do mapa pequeno, em volta do local
const LUGARES = {casa: [[0, -42], [75, -42]], alvo: [[0, 42], [-75, 42]],
  alto: [[-75, -42], [90, -36], [0, -42], [75, -42], [-65, 28]],
  baixo: [[0, 55], [-75, 42], [75, 42]]};
const DE_RESERVA = [[0, -32], [0, 32], [-82, 0], [82, 0], [-75, -32], [75, 32], [-105, -42],
  [105, -42]];

let vista = null; // a tela aberta

const marca = (nome) => el('span', {class: `icone icone-${nome}`, 'aria-hidden': 'true'});
const forte = (conteudo) => el('span', {class: 'forte'}, conteudo);
const semAnimacao = () => vista.semMovimento || movimentoReduzido();

// --- A API ---

// As fichas da rota (identidade §4) viram as ações da Fase 4.
function acaoDaFicha(ficha) {
  const [nome, valor] = ficha.split(':');
  if (nome === 'parte') return {tipo: 'ESCOLHER_PARTE', parte: (valor ?? '').toUpperCase()};
  if (nome === 'mesma' || nome === 'diferente') return {tipo: 'RESPONDER_CHAVE', resposta: nome};
  if (nome === 'qual') return {tipo: 'RESPONDER_F', estado: Number(valor)};
  if (nome === 'proximo') return {tipo: 'PROXIMO_PAR'};
  if (nome === 'inserir') return {tipo: 'INSERIR_PROXIMA'};
  return {tipo: 'IDENTIFICAR_ROTACAO', caso: nome.toUpperCase()};
}

// `antes` é o estado de que a jogada partiu: a árvore dele é o primeiro quadro da reprodução.
async function enviar(ficha, antes) {
  if (ficha === 'desfazer' || ficha === 'reiniciar') {
    return {...await api.fase(4, ficha), acao: {tipo: ficha.toUpperCase()}, antes};
  }
  const acao = acaoDaFicha(ficha);
  return {...await api.fase(4, 'acao', {acao}), acao, antes};
}

// --- A coluna lateral ---

function descreverAcao(acao) {
  if (acao.tipo === 'INSERIR_PROXIMA') return [forte(`Inserir ${idDaChave(acao.chave)}`)];
  if (acao.tipo === 'IDENTIFICAR_ROTACAO') return [forte(acao.caso), ` · nó ${idDaChave(acao.no)}`];
  if (acao.tipo === 'RESPONDER_F') {
    return [forte(`Estado ${acao.estado}`), ` · entra em ${acao.destino}`];
  }
  if (acao.tipo === 'PROXIMO_PAR') return [forte('Próximo par'), ` · par ${acao.par}`];
  return [forte(BOTOES[acao.resposta][0]), ` · par ${acao.par}`];
}

function peDaLateral(progresso, historico) {
  return el('div', {class: 'f4-pe projetor-oculto'},
    el('dl', {class: 'decodificado'},
      el('dt', {class: 'sobretitulo'}, 'Progresso'),
      el('dd', {class: 'decodificado-linha'}, progresso)),
    el('section', {class: 'f4-bloco', 'aria-labelledby': 'titulo-historico'},
      el('h2', {class: 'sobretitulo', id: 'titulo-historico'}, 'Últimas ações'),
      historico.length ? el('ol', {class: 'f4-historico', 'data-historico': true},
        historico.slice(0, 5).map((acao, i) => el('li', {class: 'f4-acao'}, marca('commit'),
          el('span', {class: 'f4-acao-texto'}, descreverAcao(acao)),
          i === 0 && el('span', {class: 'ponteiro'}, '← topo'))))
        : el('p', {class: 'nota f4-historico-vazio'}, 'nenhuma ação ainda')));
}

function resultadoDaJogada({resultado, aviso, eventos, acao}) {
  // trocar de aba ou de par não é resposta do jogador: sem veredito, a menos que seja recusado
  const navegou = ['PROXIMO_PAR', 'ESCOLHER_PARTE'].includes(acao?.tipo);
  if (!resultado || (navegou && resultado === 'ACEITO')) return null;
  const selo = eventos.find((evento) => evento.t === 'selo');
  const icones = {ACEITO: 'check', BLOQUEADO: 'recusa', OBJETIVO: 'alvo'};
  return [
    el('p', {class: `resultado f4-resultado f4-depois-manchete${resultado === 'BLOQUEADO'
      ? ' resultado-bloqueado' : ''}`}, marca(icones[resultado]),
    el('span', {class: 'resultado-rotulo'}, resultado)),
    selo && el('p', {class: 'f4-selo-anuncio'}, marca('escudo'),
      `Selo ${selo.i} recuperado: ${casca.nomesSelos[selo.i - 1]}`),
    aviso && el('p', {class: 'corpo corpo-apoio'}, aviso),
  ];
}

const recusa = (motivo) => el('div', {class: 'callout f4-motivo'},
  el('p', {class: 'sobretitulo'}, 'Por que foi recusado'),
  el('p', {class: 'callout-texto'}, motivo));
// "A = 0 … F = 5" e "posição (pos)" não quebram no meio da linha
const inteira = (frase) => frase.replace(/ (=|…) /g, '\u00a0$1\u00a0')
  .replace(/ \((?=\w+\))/g, '\u00a0(').replace('O caminho', 'O\u00a0caminho');
const regra = (frase) => el('div', {class: 'callout projetor-oculto'},
  el('p', {class: 'sobretitulo'}, 'Regra'), el('p', {class: 'callout-texto'}, inteira(frase)));
const apoio = (frase) => el('p', {class: 'corpo corpo-apoio projetor-oculto'}, frase);
const proximoPasso = (frase) => el('p', {class: 'proximo-passo projetor-oculto'}, marca('seta'),
  `próximo passo: ${frase}`);

function coluna(manchete, ...partes) {
  return el('section', {class: 'lateral f4-lateral',
    'aria-label': 'Manchete, resultado, progresso e últimas ações'},
  el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, manchete),
  partes.flat().filter(Boolean));
}

const respondeu = (acao) => ['RESPONDER_CHAVE', 'RESPONDER_F'].includes(acao?.tipo);

function mancheteDaParteA({estado, resultado, acao}) {
  const parte = estado.parte_a;
  const topo = estado.historico[0];
  if (resultado === 'BLOQUEADO') {
    return respondeu(acao) && !estado.concluida ? 'Ainda não é essa.' : 'A jogada foi recusada.';
  }
  if (estado.concluida) return 'Memória organizada.';
  if (!parte.revelado) return 'Dois estados que parecem iguais.';
  if (parte.pergunta) return `Qual deles entra em ${vista.cenarios[parte.cenario].destino}?`;
  if (topo?.tipo === 'RESPONDER_F') {
    return `Só o estado\u00a0${topo.estado} entra em ${topo.destino}.`;
  }
  return parte.difere.length ? 'Parecem iguais, mas não são.' : 'Caminhos diferentes, mesma chave.';
}

function lateralDaParteA(resposta) {
  const {estado, resultado, motivo} = resposta;
  const parte = estado.parte_a;
  const [um, outro] = parte.estados;
  const recusada = resultado === 'BLOQUEADO';
  const energia = um.energia === outro.energia ? `energia ${um.energia}`
    : `energias ${um.energia} e ${outro.energia}`;
  const faltaB = !estado.concluida && !parte.pergunta && parte.acertos.length === parte.total;
  return coluna(mancheteDaParteA(resposta),
    !parte.revelado && !recusada && el('p', {class: 'lede f4-depois-manchete projetor-oculto'},
      `Nos dois, o personagem está em ${um.pos}, com ${energia}. Eles recebem a mesma chave?`),
    resultadoDaJogada(resposta),
    recusada && recusa(motivo),
    recusada && respondeu(resposta.acao) && !estado.concluida
      && proximoPasso('compare as chaves e responda de novo'),
    estado.concluida && apoio(estado.conclusao),
    faltaB && apoio(FALTA_A_PARTE_B),
    !recusada && parte.explicacao && apoio(parte.explicacao),
    !recusada && regra(parte.regra_da_chave ?? 'A chave reúne posição (pos), pistas (P), portas '
      + 'liberadas (L), cadeia (k) e energia (e). O caminho até o estado não entra nela.'),
    peDaLateral(`par ${parte.indice} de ${parte.total} · cenário ${parte.cenario.toUpperCase()} · `
      + `pares certos: ${parte.acertos.length} de ${parte.total}`, estado.historico));
}

// Por onde a última chave desceu a partir do nó desbalanceado, lido nas ligações do retrato.
function porOndeDesceu(parte, caso) {
  const porId = new Map(parte.arvore.map((no) => [idDaChave(no.chave), no]));
  const nova = idDaChave(parte.chaves[parte.inseridas - 1]);
  const contem = (chave) => {
    if (chave === null) return false;
    const no = porId.get(idDaChave(chave));
    return idDaChave(chave) === nova || contem(no.esq) || contem(no.dir);
  };
  const ladoDe = (no) => (contem(no.esq) ? ['esquerda', no.esq] : ['direita', no.dir]);
  const topo = porId.get(idDaChave(parte.pendente.no));
  const [primeiro, filho] = ladoDe(topo);
  const [segundo] = ladoDe(porId.get(idDaChave(filho)));
  return `A chave ${nova} desceu à ${primeiro} do ${idDaChave(topo.chave)} e depois à ${segundo} do `
    + `${idDaChave(filho)}: ${primeiro} e ${segundo}, ${caso}.`;
}

// Durante a reprodução a coluna conta o passo, sem adiantar o que ainda vai aparecer.
function lateralDaReproducao(estado) {
  const [primeiro] = vista.reproducao.eventos;
  const parte = estado.parte_b;
  const insercao = primeiro.t === 'inserir';
  const comparados = insercao ? primeiro.caminho.map(idDaChave) : [];
  let frase = 'Os nós em azul trocam de lugar e as conexões se redesenham.';
  if (insercao) {
    frase = comparados.length
      ? `Ela é comparada, de cima para baixo, com ${lista(comparados)} (contorno azul).`
      : 'A árvore está vazia: ela vira a raiz.';
  }
  return coluna(insercao ? `A chave ${idDaChave(primeiro.chave)} desce a árvore.`
    : `Rotação ${primeiro.caso} no nó ${idDaChave(primeiro.no)}.`,
  el('p', {class: 'lede f4-depois-manchete projetor-oculto'}, frase),
  peDaLateral(`sequência ${parte.sequencia} de ${parte.total} · reproduzindo os eventos`,
    estado.historico));
}

function lateralDaParteB(resposta) {
  const {estado, resultado, motivo, acao, eventos} = resposta;
  if (vista.emCurso) return lateralDaReproducao(estado);
  const parte = estado.parte_b;
  const rotacao = eventos.find((evento) => evento.t === 'rotacao');
  const recusada = resultado === 'BLOQUEADO';
  const todas = parte.sequencia === parte.total && parte.inseridas === parte.chaves.length;
  const certo = recusada && acao?.tipo === 'IDENTIFICAR_ROTACAO'
    ? motivo.match(/caso (\w+)$/)?.[1] : null;
  const pendente = parte.pendente && idDaChave(parte.pendente.no);
  let manchete = `Sequência ${parte.sequencia}: ${parte.inseridas} de ${parte.chaves.length} chaves.`;
  if (recusada) {
    manchete = certo ? `Não é ${acao.caso}: o caso é ${certo}.` : 'A jogada foi recusada.';
  } else if (estado.concluida) manchete = 'Memória organizada.';
  else if (pendente) manchete = `O nó ${pendente} desbalanceou.`;
  else if (rotacao) manchete = `Rotação ${rotacao.caso} no nó ${idDaChave(rotacao.no)}.`;
  else if (eventos.some((evento) => evento.t === 'repetida')) {
    manchete = 'Essa chave já estava na árvore.';
  } else if (resultado && acao?.tipo === 'INSERIR_PROXIMA') {
    manchete = `A chave ${idDaChave(parte.chaves[parte.inseridas - 1])} entrou.`;
  } else if (!parte.inseridas) manchete = 'O cofre se reorganiza.';
  let seguinte = todas ? 'todas as sequências já entraram' : 'insira a próxima chave (I)';
  if (pendente) seguinte = recusada ? 'escolha de novo a rotação' : 'escolha a rotação (1 a 4)';
  return coluna(manchete,
    !parte.inseridas && !resultado && el('p', {class: 'lede f4-depois-manchete projetor-oculto'},
      'Insira as chaves uma a uma. Quando um nó ficar com fb +2 ou −2, diga qual rotação o '
      + 'conserta.'),
    resultadoDaJogada(resposta),
    recusada && recusa(motivo),
    certo && pendente && apoio(porOndeDesceu(parte, certo)),
    !recusada && pendente && apoio(`O fb do nó ${pendente} chegou a `
      + `${parte.pendente.fb > 0 ? '+2' : '−2'}: antes de seguir, diga que rotação o conserta.`),
    estado.concluida && apoio(estado.conclusao),
    !parte.inseridas && regra('h é a altura (folha 1, vazio 0) e fb = h(esquerda) − h(direita). '
      + 'A AVL mantém |fb| ≤ 1 em todos os nós.'),
    !estado.concluida && proximoPasso(seguinte),
    peDaLateral(`sequência ${parte.sequencia} de ${parte.total} · ${pendente
      ? `rotação pendente no nó ${pendente}`
      : `${parte.inseridas} de ${parte.chaves.length} chaves inseridas`}`, estado.historico));
}

// --- Parte A: os dois cartões ---

function chaveEmGrade(parte, i) {
  const chave = parte.revelado ? parte.chaves[i] : null;
  const digitos = chave ?? ['?', '?', '?', '?', '?'];
  const difere = parte.difere ?? [];
  const celulas = ['(', ...digitos.flatMap((digito) => [digito, ',']).slice(0, -1), ')'];
  const aceso = (classe, destaque, sim) => (sim ? `${classe} ${destaque}` : classe);
  return el('div', {class: 'f4-chave', role: 'img',
    'aria-label': chave ? `chave ${idDaChave(chave)}` : 'chave oculta até a resposta'},
  el('span', {class: 'f4-chave-rotulo', 'aria-hidden': 'true'}, 'chave'),
  el('span', {class: [
    'f4-chave-grade', !chave && 'f4-chave-oculta',
    // L pode ter dois algarismos (S2): a coluna alarga nos dois cartões do par
    parte.revelado && parte.chaves.some(([, , portas]) => portas > 9) && 'f4-chave-larga',
  ].filter(Boolean).join(' '), 'aria-hidden': 'true'},
  difere.map((d) => el('span', {class: `f4-difere f4-col-${2 * d + 2}`})),
  celulas.map((conteudo, j) => el('span', {class: aceso(`chave-estado f4-col-${j + 1}`,
    'f4-digito-difere', difere.includes((j - 1) / 2))}, conteudo)),
  ['pos', 'P', 'L', 'k', 'e'].map((letra, d) => el('span', {class: aceso(
    `f4-letra f4-col-${2 * d + 2}`, 'f4-letra-difere', difere.includes(d))}, letra))));
}

function leitura(parte, i) {
  const atributos = {class: 'decodificado-linha f4-leitura'};
  if (!parte.revelado) return el('p', atributos, 'a chave aparece depois da resposta');
  const partes = partesDoEstado({...parte.estados[i], k: parte.chaves[i][3]});
  return el('p', atributos, partes.map((frase, d) => [
    el('span', {class: parte.difere.includes(d) ? 'f4-parte-difere' : 'f4-parte'}, frase),
    d < partes.length - 1 && ' · ']));
}

// Seta da borda da ficha até a borda do vizinho: um movimento válido.
function seta([x1, y1], [x2, y2], destino) {
  const comprimento = Math.hypot(x2 - x1, y2 - y1);
  const [ux, uy] = [(x2 - x1) / comprimento, (y2 - y1) / comprimento];
  const [ax, ay] = [x1 + ux * 40, y1 + uy * 40];
  const [bx, by] = [x2 - ux * 29, y2 - uy * 29];
  const asa = (lado) => `${bx - ux * 11 - uy * 7 * lado} ${by - uy * 11 + ux * 7 * lado}`;
  return svg('path', {class: 'f4-movimento', 'data-destino': destino,
    d: `M ${ax} ${ay} L ${bx} ${by} M ${asa(1)} L ${bx} ${by} L ${asa(-1)}`});
}

// O mapa do cenário no estado do cartão: a rota em cinza, a ficha, os cadeados do estado e, depois
// da resposta, uma seta por movimento válido.
function mapaPequeno(cenario, parte, i) {
  const estado = parte.estados[i];
  const rota = parte.rotas[i].split('-');
  const denso = cenario.vertices.length > 6;
  const pontos = pontosDoMapa(cenario, 0.45, 0, -78);
  const segmentos = cenario.arestas.map(([a, b]) => [pontos[a], pontos[b]]);
  const [fx, fy] = pontos[estado.pos];
  const ocupadas = Object.values(pontos).map(([x, y]) => caixa(x - 24, y, 48, 'start', 48));
  ocupadas.push(caixa(fx - 36, fy, 72, 'start', 72));
  const cadeados = [];
  const nomes = [];
  for (const porta of cenario.portas) {
    const [p, q] = porta.aresta.map((id) => pontos[id]);
    const [mx, my] = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    const aberta = estado.portas.includes(porta.id);
    cadeados.push(svg('circle', {class: 'mapa-halo', cx: mx, cy: my, r: denso ? 14 : 18}),
      icone(aberta ? 'cadeado-aberto' : 'cadeado', mx - 12, my - 12));
    ocupadas.push(caixa(mx - 14, my, 28, 'start', 28));
    if (denso) continue; // com muitas portas, o id fica na leitura da chave
    const acima = direcao(p, q) === 'subindo' ? 34 : -34;
    const largura = larguraDoTexto(porta.id, 22);
    ocupadas.push(caixa(mx, my + acima, largura, 'middle'));
    nomes.push(texto(porta.id, mx, my + acima, {ancora: 'middle'}));
  }
  const rotulos = [];
  const doMapa = cenario.vertices.flatMap((vertice) => papeis(cenario, vertice)
    .map((papel) => ({vertice, papel})));
  const ponta = ({papel}) => ['casa', 'alvo'].includes(papel.icone);
  // início e destino escolhem o lugar primeiro; um rótulo nunca cobre outro nem um local
  for (const {vertice, papel} of [...doMapa.filter(ponta), ...doMapa.filter((p) => !ponta(p))]) {
    const [cx, cy] = pontos[vertice.id];
    if (denso && papel.icone === 'chave') papel.texto = vertice.pista;
    if (denso && papel.icone === 'engrenagem') papel.texto = vertice.mecanismo;
    const largura = larguraDoPapel(papel);
    const preferidos = LUGARES[papel.icone] ?? LUGARES[cy < 100 ? 'alto' : 'baixo'];
    const candidatos = [...preferidos, ...DE_RESERVA].map(([ox, oy]) => {
      const x = Math.min(549 - largura, Math.max(3, cx + ox - largura / 2));
      const y = Math.min(203, Math.max(13, cy + oy));
      return {x, y, caixa: caixa(x, y, largura)};
    });
    const livres = candidatos.filter(
      (candidato) => !ocupadas.some((outra) => sobrepoe(candidato.caixa, outra)));
    const lugar = escolherLugar(livres.length ? livres : candidatos, ocupadas, segmentos);
    ocupadas.push(lugar.caixa);
    rotulos.push(...desenharPapel(papel, lugar.x, lugar.y));
  }
  const trilha = svg('path', {class: 'mapa-trilha', d: rota.slice(1).map((id, k) =>
    `M ${pontos[rota[k]].join(' ')} L ${pontos[id].join(' ')}`).join(' ') || 'M 0 0'});
  const setas = (parte.movimentos?.[i] ?? []).filter((destino) =>
    cenario.arestas.some((par) => ligam(par, estado.pos, destino)))
    .map((destino) => seta([fx, fy], pontos[destino], destino));
  const vertices = cenario.vertices.map((v) => {
    const [cx, cy] = pontos[v.id];
    return svg('g', {class: 'vertice'}, svg('circle', {class: 'vertice-disco', cx, cy, r: 24}),
      svg('text', {class: 'vertice-letra', x: cx, y: cy}, v.id));
  });
  const ficha = svg('g', {class: 'ficha'},
    svg('circle', {class: 'ficha-halo', cx: fx, cy: fy, r: 38}),
    svg('circle', {class: 'ficha-disco', cx: fx, cy: fy, r: 34}),
    icone('pessoa', fx - 10, fy - 27, {lado: 20}),
    svg('text', {class: 'f4-ficha-letra', x: fx, y: fy + 13}, estado.pos));
  const abertas = estado.portas.length ? `portas ${lista(estado.portas)} liberadas`
    : 'nenhuma porta liberada';
  return svg('svg', {class: 'mapa f4-mapa', viewBox: '0 0 552 216', width: 552, height: 216,
    role: 'img', 'aria-label': `Mapa do cenário ${cenario.id.toUpperCase()} no estado ${i + 1}: `
      + `rota ${parte.rotas[i]} em cinza; personagem em ${estado.pos}; ${abertas}.`},
  linhasDoMapa(cenario, pontos), trilha, setas, cadeados, nomes, vertices, rotulos, ficha);
}

function movimentos(parte, i) {
  if (!parte.revelado) return null;
  return el('ul', {class: 'f4-movimentos'},
    el('li', {class: 'f4-movimento-item'}, marca('seta'), 'movimentos válidos: ',
      forte(`[${parte.movimentos[i].join(', ')}]`)),
    parte.recusas[i].map(({destino, motivo}) => el('li', {class: 'f4-movimento-item'},
      marca('cadeado'), `${destino}: ${motivo}`)));
}

function palcoDaParteA(parte) {
  const cenario = vista.cenarios[parte.cenario];
  return el('section', {class: 'palco-principal f4-palco-a', 'data-entrada': 'visual',
    'aria-label': `Par ${parte.indice} de ${parte.total}: dois estados do cenário `
      + `${parte.cenario.toUpperCase()}`},
  el('div', {class: 'f4-palco-topo'},
    el('p', {class: 'sobretitulo'},
      `Parte A · O estado que parece igual · par ${parte.indice} de ${parte.total}`),
    el('p', {class: 'nota'}, 'cada estado aparece como (posição, pistas, energia)')),
  el('div', {class: 'f4-cartoes'}, parte.estados.map((estado, i) => el('article',
    {class: 'f4-cartao', 'aria-labelledby': `estado-${i + 1}`},
    el('div', {class: 'f4-cartao-texto'},
      el('p', {class: 'sobretitulo'}, `Estado ${i + 1}`),
      el('p', {class: estado.rotulo.length > 24 ? 'f4-estado-rotulo f4-estado-longo'
        : 'f4-estado-rotulo', id: `estado-${i + 1}`},
        el('span', {class: 'so-leitor'}, `Estado ${i + 1}: `),
        el('span', {class: 'estado'}, estado.rotulo)),
      el('p', {class: 'f4-rota'}, 'pela rota ', forte(parte.rotas[i].split('-').join(' → '))),
      chaveEmGrade(parte, i),
      leitura(parte, i)),
    el('div', {class: 'f4-cartao-mapa'}, mapaPequeno(cenario, parte, i), movimentos(parte, i))))));
}

// --- Parte B: a sequência, a árvore e os casos ---

function sequencia(parte) {
  const miuda = parte.chaves.some(Array.isArray);
  const total = parte.chaves.length;
  let nota = `${parte.inseridas} de ${total} já entraram; a próxima é `
    + `${idDaChave(parte.chaves[parte.inseridas] ?? '')}`;
  if (!parte.inseridas) nota = `nenhuma entrou ainda; a primeira é ${idDaChave(parte.chaves[0])}`;
  if (parte.inseridas === total) {
    nota = `${total === 3 ? 'as três' : `as ${total}`} já entraram, nessa ordem; a última foi `
      + `${idDaChave(parte.chaves[total - 1])}`;
  }
  return el('div', {class: miuda ? 'f4-sequencia f4-sequencia-miuda' : 'f4-sequencia'},
    el('p', {class: 'sobretitulo', id: 'sequencia-titulo'},
      `Parte B · O cofre se reorganiza · sequência ${parte.sequencia} de ${parte.total}`),
    el('div', {class: 'f4-sequencia-linha'},
      el('ol', {class: 'f4-seq-itens', 'aria-labelledby': 'sequencia-titulo'},
        parte.chaves.map((chave, i) => el('li', {class: ['f4-seq-item',
          i === parte.inseridas - 1 && 'f4-seq-ultima', i >= parte.inseridas && 'f4-seq-falta']
          .filter(Boolean).join(' ')}, idDaChave(chave)))),
      el('p', {class: 'nota'}, nota)));
}

// O último quadro sai sempre do estado da resposta.
function quadroFinal(resposta) {
  const parte = resposta.estado.parte_b;
  const repetida = resposta.eventos.find((evento) => evento.t === 'repetida');
  return {nos: parte.arvore, marcas: {
    desbalanceado: parte.pendente ? idDaChave(parte.pendente.no) : null,
    repetida: repetida ? idDaChave(repetida.chave) : null,
    pulsar: !semAnimacao() && !vista.semPulso}};
}

// Os nós que giram, lidos pelas letras do caso a partir do nó desbalanceado.
function nosDaRotacao(nos, {caso, no}) {
  const porId = new Map(nos.map((n) => [idDaChave(n.chave), n]));
  const filho = (id, letra) => {
    const chave = porId.get(id)?.[letra === 'L' ? 'esq' : 'dir'] ?? null;
    return chave === null ? null : idDaChave(chave);
  };
  const topo = idDaChave(no);
  const meio = filho(topo, caso[0]);
  return [topo, meio, meio && filho(meio, caso[1])].filter(Boolean);
}

function quadroDoPasso(modelo, k) {
  const [primeiro] = modelo.eventos;
  if (primeiro.t === 'rotacao') {
    return {nos: modelo.base, marcas: k
      ? {girando: nosDaRotacao(modelo.base, primeiro)}
      : {desbalanceado: idDaChave(primeiro.no)}};
  }
  if (!k) return {nos: modelo.base};
  // a folha nova já vem no retrato do evento seguinte; h e fb ainda são os de antes dela
  const nos = modelo.eventos.find((e) => e.nos)?.nos ?? modelo.base;
  const antes = new Map(modelo.base.map((no) => [idDaChave(no.chave), no]));
  const caminho = primeiro.caminho.map(idDaChave);
  return {nos, valores: nos.map((no) => antes.get(idDaChave(no.chave)) ?? no),
    marcas: {comparados: caminho}, novo: idDaChave(primeiro.chave), caminho};
}

function palcoDaParteB(resposta) {
  const parte = resposta.estado.parte_b;
  const rotacao = resposta.eventos.find((evento) => evento.t === 'rotacao');
  let legenda = 'Árvore AVL';
  if (parte.pendente) legenda = 'Árvore AVL · antes da rotação';
  else if (rotacao) legenda = `Árvore AVL · rotação ${rotacao.caso}`;
  if (vista.emCurso && !rotacao) legenda = 'Árvore AVL';
  const arvore = desenharArvore(vista.emCurso ? quadroDoPasso(vista.reproducao, vista.k)
    : quadroFinal(resposta));
  vista.refs.arvore = arvore;
  const selo = vista.reproducao && !vista.emCurso && el('span', {class: 'execucao'});
  if (selo) marcarExecucao(selo, true, false);
  return el('section', {class: 'palco-principal f4-palco-b algoritmo', 'data-entrada': 'visual',
    'aria-label': `Sequência ${parte.sequencia} de ${parte.total} na árvore AVL`},
  sequencia(parte),
  el('figure', {class: 'f4-arvore'},
    el('figcaption', {class: 'f4-arvore-legenda'},
      el('span', {class: 'sobretitulo'}, legenda), selo),
    arvore.desenho,
    el('p', {class: 'nota f4-arvore-nota'},
      'h: altura (folha 1, vazio 0) · fb = h(esquerda) − h(direita)')),
  el('section', {class: 'f4-casos', 'aria-labelledby': 'casos-titulo'},
    el('h2', {class: 'sobretitulo', id: 'casos-titulo'}, 'Casos de rotação'),
    el('p', {class: 'nota'}, 'pelo fb do nó desbalanceado e do filho do lado mais alto'),
    el('ol', {class: 'f4-casos-lista'}, CASOS.map(([nome, quando]) => {
      const feito = parte.identificadas.includes(nome);
      return el('li', {class: 'f4-caso'}, el('span', {class: 'f4-caso-nome'}, nome),
        el('span', {class: 'f4-caso-regra'}, quando),
        el('span', {class: feito ? 'f4-caso-estado' : 'f4-caso-estado f4-caso-falta'},
          feito && marca('check'), feito ? 'identificado' : 'falta'));
    })),
    el('p', {class: 'nota f4-casos-selo'},
      'selo 4: um acerto de cada caso e a Parte A toda certa')));
}

// --- Faixa, rodapé e a tela inteira ---

function abrirParte(parte) {
  if (parte !== vista.resposta.estado.parte) jogar(`parte:${parte.toLowerCase()}`);
}

// Cada aba com a tecla ao lado, como os outros comandos (identidade §5).
const abas = (atual) => el('div', {class: 'abas', role: 'tablist', 'aria-label': 'Parte da Fase 4'},
  ['A', 'B'].map((parte) => el('span', {class: 'f4-aba'},
    el('button', {class: 'aba', type: 'button', role: 'tab', 'data-parte': parte,
      'aria-selected': String(parte === atual), 'aria-keyshortcuts': parte,
      aoClicar: () => abrirParte(parte)}, `Parte ${parte}`),
    el('kbd', {class: 'tecla'}, parte))));

function botao(rotulo, tecla, atalho, ficha, dados = {}, principal = true) {
  const peca = controle(rotulo, tecla, atalho, () => jogar(ficha), {principal});
  Object.assign(peca.querySelector('button').dataset, dados);
  return peca;
}

function acoesDaParteA({estado, saidas}) {
  const parte = estado.parte_a;
  if (parte.pergunta && !estado.concluida) {
    return [el('p', {class: 'f4-pergunta', id: 'pergunta'}, parte.pergunta),
      saidas.map(({acao}) => {
        const [rotulo, tecla, ficha] = BOTOES[acao.resposta ?? acao.estado];
        return botao(rotulo, tecla, tecla, ficha);
      })];
  }
  if (parte.indice < parte.total && !estado.concluida) {
    return botao([marca('seta'), 'Próximo par'], '→', 'ArrowRight', 'proximo', {proximo: ''});
  }
  const feito = el('p', {class: 'nota'}, 'Todos os pares foram respondidos.');
  return estado.concluida ? feito
    : [feito, botao(IR_PARA_A_PARTE_B, 'B', 'B', 'parte:b')];
}

function acoesDaParteB({estado, saidas}) {
  const parte = estado.parte_b;
  const todas = parte.sequencia === parte.total && parte.inseridas === parte.chaves.length;
  const parado = Boolean(parte.pendente) || todas || estado.concluida;
  const inserir = botao('Inserir próxima', 'I', 'I', 'inserir', {inserir: ''}, !parado);
  if (parado) inserir.querySelector('button').setAttribute('aria-disabled', 'true');
  if (!parte.pendente || estado.concluida) return inserir;
  return [el('p', {class: 'f4-pergunta', id: 'pergunta'}, 'qual rotação?'),
    saidas.map(({acao}, i) => botao(acao.caso, `${i + 1}`, `${i + 1}`, acao.caso.toLowerCase(),
      {caso: acao.caso})), inserir];
}

function atualizarContador() {
  const {refs, reproducao, k} = vista;
  refs.contador.textContent = `passo ${k} de ${reproducao.passos}`;
  marcarExecucao(refs.selo, k >= reproducao.passos, vista.repro.tocando());
  refs.controles.atualizar(k);
}

function rodape(resposta) {
  const pe = el('footer', {class: 'rodape f4-rodape', 'aria-label': 'Respostas e ações da fase'});
  if (vista.emCurso) {
    pe.classList.add('f4-rodape-passos');
    const controles = criarControles(vista.reproducao.passos, () => vista.repro,
      {comAjuste: false});
    const contador = el('span', {class: 'passo-contador'});
    const selo = el('span', {class: 'execucao'});
    Object.assign(vista.refs, {controles, contador, selo});
    pe.append(el('div', {class: 'f4-progresso'}, contador, selo),
      el('div', {class: 'controles f4-passos'}, controles.principal, controles.avancar,
        controles.pular, controles.velocidade));
    atualizarContador();
    return pe;
  }
  pe.append(
    el('div', {class: 'controles f4-comandos'},
      controle([marca('estorno'), 'Desfazer'], 'U', 'U', () => jogar('desfazer')),
      controle('Reiniciar', 'R', 'R', pedirReinicio)),
    el('div', {class: 'controles f4-acoes'}, [resposta.estado.parte === 'A'
      ? acoesDaParteA(resposta) : acoesDaParteB(resposta)].flat(2)));
  return pe;
}

function pintar() {
  const {elemento, controles, resposta} = vista;
  const comFoco = elemento.contains(document.activeElement);
  const naA = resposta.estado.parte === 'A';
  vista.confirmacao = null;
  vista.refs = {};
  elemento.replaceChildren(
    faixa('Fase 4 · O Cofre dos Estados', controles, {abas: abas(resposta.estado.parte)}),
    naA ? lateralDaParteA(resposta) : lateralDaParteB(resposta),
    naA ? palcoDaParteA(resposta.estado.parte_a) : palcoDaParteB(resposta),
    rodape(resposta));
  caberNaColuna(elemento.querySelector('.lateral'));
  if (comFoco) elemento.focus({preventScroll: true});
}

// --- A reprodução dos eventos da AVL ---

function modeloDaReproducao(resposta) {
  const eventos = resposta.eventos.filter((evento) => DA_AVL.includes(evento.t));
  if (!eventos.length || resposta.estado.parte !== 'B') return null;
  const antes = resposta.antes?.parte_b;
  // uma sequência nova começa com a árvore vazia
  const base = antes?.sequencia === resposta.estado.parte_b.sequencia ? antes.arvore : [];
  return {eventos, passos: eventos.length, base};
}

function liberar() {
  const pronto = vista.aoParar;
  vista.aoParar = null;
  pronto?.();
}

function trocarArvore(quadro, anima) {
  const anterior = vista.refs.arvore;
  const nova = desenharArvore(quadro);
  anterior.desenho.replaceWith(nova.desenho);
  vista.refs.arvore = nova;
  return anima ? transicao(nova, anterior, quadro) : [];
}

// O fim da reprodução: o último quadro (com o FLIP, se for o caso) e o rodapé de volta às ações.
function encerrar(anima) {
  const atual = vista;
  const terminar = () => {
    if (vista !== atual) return;
    if (atual.emCurso) {
      atual.emCurso = false;
      casca.selos = atual.resposta.selos;
      pintar();
      if (anima) recompor(); // o último quadro sai igual ao sem movimento (identidade §8.5)
    }
    liberar();
  };
  if (!atual.emCurso || !anima) {
    terminar();
    return;
  }
  const final = quadroFinal(atual.resposta);
  const rotacao = atual.reproducao.eventos.find((evento) => evento.t === 'rotacao');
  if (rotacao) final.marcas.girando = nosDaRotacao(atual.reproducao.base, rotacao);
  const animacoes = trocarArvore(final, true);
  atualizarContador();
  Promise.all(animacoes.map((animacao) => animacao.finished)).catch(() => {}).then(terminar);
}

// Chamada pela reprodução a cada passo, tocando ou parada.
function mostrar(k, {anima, parou}) {
  vista.k = k;
  if (k >= vista.reproducao.passos) {
    encerrar(anima);
    return;
  }
  if (!vista.emCurso) {
    vista.emCurso = true;
    pintar();
  } else {
    trocarArvore(quadroDoPasso(vista.reproducao, k), anima);
    atualizarContador();
  }
  if (parou) liberar();
}

const novaReproducao = () => criarReproducao({passos: vista.reproducao.passos, mostrar,
  intervalo: INTERVALO});

// Toca do começo; a promessa se resolve quando a reprodução para.
const tocar = (atraso) => new Promise((pronto) => {
  vista.aoParar = pronto;
  vista.repro.tocar(atraso);
});

async function apresentar(resposta) {
  vista.repro?.destruir();
  vista.repro = null;
  vista.resposta = resposta;
  vista.reproducao = modeloDaReproducao(resposta);
  vista.emCurso = Boolean(vista.reproducao) && !semAnimacao();
  vista.k = 0;
  if (vista.reproducao) vista.repro = novaReproducao();
  if (!vista.emCurso) casca.selos = resposta.selos;
  pintar();
  if (vista.emCurso) await tocar();
}

// --- Jogadas, rota e confirmação ---

function textoDoAnuncio({estado, resultado, motivo, aviso, eventos}) {
  const selo = eventos.find((evento) => evento.t === 'selo');
  if (selo) return `${resultado}. Selo ${selo.i} recuperado: ${casca.nomesSelos[selo.i - 1]}`;
  if (!resultado) return `Fase 4, Parte ${estado.parte}.`;
  const frase = motivo || aviso ? `${resultado}: ${motivo || aviso}` : resultado;
  const pendente = estado.parte === 'B' && resultado !== 'BLOQUEADO' && estado.parte_b.pendente;
  return pendente
    ? `${frase}. Nó ${idDaChave(pendente.no)} desbalanceado, à espera da rotação.` : frase;
}

// A rota grava as fichas mandadas, para reproduzir a tela atual (identidade §4).
function gravarRota() {
  if (!location.hash.startsWith('#/fase/4') || !vista.jogadas) return;
  const consulta = [vista.jogadas.length ? `jogadas=${vista.jogadas.join(',')}` : '',
    vista.semMovimento ? 'movimento=0' : ''].filter(Boolean).join('&');
  vista.controles.gravarRota(`#/fase/4${consulta ? `?${consulta}` : ''}`);
}

function jogar(ficha) {
  if (!vista) return;
  vista.fila.interromper();
  vista.repro?.fim(); // uma nova jogada pula a reprodução para o fim
  vista.semPulso = false;
  const atual = vista;
  atual.fila.emFila(async () => {
    const resposta = await enviar(ficha, atual.resposta.estado);
    if (vista !== atual) return;
    if (atual.jogadas) atual.jogadas = ficha === 'reiniciar' ? [] : [...atual.jogadas, ficha];
    gravarRota();
    anunciar(textoDoAnuncio(resposta));
    await apresentar(resposta);
  });
}

function pedirReinicio() {
  vista.confirmacao = perguntarNoRodape(vista.elemento.querySelector('.rodape'), {
    pergunta: 'Reiniciar a Fase 4? O histórico desta partida se perde.', rotulo: 'Reiniciar',
    tecla: 'R', confirmar: () => jogar('reiniciar')});
}

export const fase4 = {
  // Com jogadas na rota, começa e repete as fichas; sem elas, retoma a partida da sessão.
  async preparar(rota, estado) {
    const jogadas = (rota.parametros.get('jogadas') ?? '').split(',').filter(Boolean);
    const andamento = estado.fases['4'];
    const cenarios = {s1: await carregarCenario('s1'), s2: await carregarCenario('s2')};
    if (!jogadas.length && andamento) {
      return {cenarios, jogadas: null, ultima: {...andamento, resultado: null, motivo: '',
        aviso: '', eventos: [], selos: estado.selos, acao: null}};
    }
    let ultima = {...await api.fase(4, 'iniciar'), acao: null};
    for (const ficha of jogadas) ultima = await enviar(ficha, ultima.estado);
    return {cenarios, jogadas, ultima};
  },

  desenhar(rota, estado, controles, dados) {
    const elemento = el('main', {class: 'palco tela-fase tela-f4', 'aria-labelledby': 'manchete'});
    const passo = Number.parseInt(rota.parametros.get('passo'), 10);
    vista = {elemento, controles, semMovimento: rota.semMovimento, passo, cenarios: dados.cenarios,
      jogadas: dados.jogadas, resposta: dados.ultima, reproducao: modeloDaReproducao(dados.ultima),
      repro: null, emCurso: false, k: 0, aoParar: null, confirmacao: null,
      fila: criarFila(elemento), refs: {}};
    if (vista.reproducao) {
      vista.repro = novaReproducao();
      vista.emCurso = Number.isNaN(passo) ? !semAnimacao() : passo < vista.reproducao.passos;
      vista.k = Number.isNaN(passo) ? 0 : Math.max(0, passo);
    }
    casca.selos = dados.ultima.selos;
    pintar();
    return elemento;
  },

  // Com passo=k para depois de k; sem movimento, o último quadro; senão, toca do começo.
  montar() {
    caberNaColuna(vista.elemento.querySelector('.lateral'));
    if (!vista.repro) return;
    if (!Number.isNaN(vista.passo)) vista.repro.ir(vista.passo);
    else if (vista.emCurso) vista.fila.emFila(() => tocar(900));
  },

  anuncio: () => textoDoAnuncio(vista.resposta),

  tecla(evento) {
    const nome = evento.key;
    const letra = nome.length === 1 ? nome.toUpperCase() : '';
    if (vista.confirmacao?.aberta()) {
      if (nome === 'Escape') vista.confirmacao.fechar();
      else if (letra === 'R') vista.confirmacao.confirmado();
      else return letra !== '' && letra !== '?' && letra !== 'P'; // o resto espera a resposta
      return true;
    }
    const passando = vista.repro && vista.resposta.estado.parte === 'B';
    if (nome === 'End') { // o último quadro parado, sem o pulso do nó que espera a rotação
      vista.semPulso = true;
      if (passando) vista.repro.fim();
      vista.elemento.querySelectorAll('.f4-avl-pulsa')
        .forEach((no) => no.classList.remove('f4-avl-pulsa'));
      recompor();
      return true;
    }
    if (passando && [' ', 'ArrowRight', 'ArrowLeft'].includes(nome)) {
      if (nome === ' ') {
        if (evento.target.closest?.('button')) return false; // o próprio botão responde
        vista.repro.alternar();
      } else if (nome === 'ArrowRight') vista.repro.avancar();
      else vista.repro.voltar();
      return true;
    }
    if (evento.repeat) return false;
    if (letra === 'U') jogar('desfazer');
    else if (letra === 'R') pedirReinicio();
    else if (letra === 'A' || letra === 'B') abrirParte(letra);
    else {
      const alvo = [...vista.elemento.querySelectorAll('.f4-acoes button:not([aria-disabled])')]
        .find((peca) => peca.getAttribute('aria-keyshortcuts') === (letra || nome));
      if (!alvo) return false;
      alvo.click();
    }
    return true;
  },

  sair() {
    if (!vista) return;
    vista.repro?.destruir();
    vista.fila.fechar();
    vista = null;
  },
};
