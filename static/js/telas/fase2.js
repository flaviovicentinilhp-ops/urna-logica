// Fase 2 (identidade §9.3): a fila, a pilha, a lista de custódia e o arquivo lado a lado. A tela
// manda a ação, desenha as estruturas que voltam e leva o cartão em arco pelo evento transferir;
// quem diz se a transferência vale é o domínio.
import {api} from '../api.js';
import {el, svg} from '../dom.js';
import {caberNaColuna, criarFila, perguntarNoRodape} from '../partida.js';
import {anunciar, casca, controle, faixa, mostrarErro, movimentoReduzido, recompor,
  token} from '../palco.js';

// rótulo, tecla e o efeito fixo (de onde sai e para onde vai)
const ACOES = {
  ACEITAR: ['Aceitar', 'A', 'fila', 'lista'],
  GUARDAR: ['Guardar', 'G', 'fila', 'pilha'],
  ARQUIVAR: ['Arquivar', 'Q', 'fila', 'arquivo'],
  RETIRAR: ['Retirar', 'T', 'pilha', 'lista'],
};
const ABERTURA = {manchete: 'Os registros foram organizados.', lede: 'Agora precisamos movimentar '
  + 'as evidências sem quebrar a sequência de processamento. Atenção: algumas ações podem ser '
  + 'desfeitas; outras obedecem à ordem de chegada.'};
const CHEGOU = {pilha: 'foi para a pilha', lista: 'entrou na custódia',
  arquivo: 'foi para o arquivo'};
const ICONE_DO_RESULTADO = {ACEITO: 'icone-check', BLOQUEADO: 'icone-recusa',
  OBJETIVO: 'icone-alvo'};
const DURACAO = 600;

let vista = null; // a tela aberta

const icone = (nome) => el('span', {class: `icone icone-${nome}`, 'aria-hidden': 'true'});
const forte = (texto) => el('span', {class: 'forte'}, texto);
const ponteiro = (texto) => el('span', {class: 'ponteiro'}, texto);
const semAnimacao = () => vista.semMovimento || movimentoReduzido();

// --- A API ---

// Uma ficha da rota (ou uma jogada): o nome da ação, "dica", "desfazer" ou "reiniciar".
async function enviar(ficha) {
  if (ficha === 'desfazer' || ficha === 'reiniciar' || ficha === 'dica') {
    return {...await api.fase(2, ficha), acao: {tipo: ficha.toUpperCase()}};
  }
  const acao = {tipo: ficha.toUpperCase()};
  return {...await api.fase(2, 'acao', {acao}), acao};
}

// --- O que a tela diz ---

const transferencia = (resposta) => resposta.eventos.find((e) => e.t === 'transferir');

// "E2: lista (fim) → fila (frente)", com as pontas por onde o item saiu e entrou
const pontas = ({item, de, sai, para, entra}) => `${item}: ${de} (${sai}) → ${para} (${entra})`;

// O item da jogada recusada: a frente da fila ou o topo da pilha.
function emJogo({resultado, acao, estado}) {
  const caminho = ACOES[acao?.tipo];
  if (resultado !== 'BLOQUEADO' || !caminho) return null;
  return (caminho[2] === 'fila' ? estado.fila[0] : estado.pilha.at(-1)) ?? null;
}

function narrar(resposta) {
  const {estado, resultado, acao, aviso} = resposta;
  const movido = transferencia(resposta);
  if (estado.concluida) {
    return {manchete: `Selo 2 recuperado: ${casca.nomesSelos[1]}`, apoio: resultado === 'BLOQUEADO'
      ? null : 'A lista de custódia ficou igual ao alvo, com a fila e a pilha vazias.'};
  }
  if (acao?.tipo === 'DICA') {
    return {manchete: `${aviso.charAt(0).toUpperCase()}${aviso.slice(1)}.`,
      apoio: 'A busca em largura testou, em cópias, tudo o que ainda dá para fazer daqui.'};
  }
  if (resultado === 'BLOQUEADO') {
    const topo = estado.pilha.at(-1);
    if (acao?.tipo !== 'RETIRAR' || !topo) return {manchete: 'A jogada foi recusada.'};
    const abaixo = estado.pilha.at(-2);
    return {manchete: 'A pilha só devolve o topo.',
      apoio: abaixo ? `${topo} entrou por último e ficou por cima de ${abaixo}.` : null};
  }
  if (movido && acao?.tipo === 'DESFAZER') {
    return {manchete: `${movido.item} voltou para a ${movido.para}.`, apoio: pontas(movido)};
  }
  if (movido) {
    return {manchete: `${movido.item} ${CHEGOU[movido.para]}.`, apoio: pontas(movido)};
  }
  if (!estado.historico.length) return {...ABERTURA, abertura: true};
  return {manchete: 'Partida retomada de onde parou.'};
}

function textoDoAnuncio(resposta) {
  const {resultado, motivo, aviso, acao, eventos} = resposta;
  if (!resultado) {
    if (acao?.tipo === 'DICA') return aviso;
    return aviso ? `Fase 2, A Central de Triagem. ${aviso.replaceAll('\n', ' ')}`
      : narrar(resposta).manchete;
  }
  const selo = eventos.find((e) => e.t === 'selo');
  if (selo) return `${resultado}. Selo ${selo.i} recuperado: ${casca.nomesSelos[selo.i - 1]}`;
  const movido = transferencia(resposta);
  const detalhe = motivo || aviso || (movido && pontas(movido));
  return detalhe ? `${resultado}: ${detalhe}` : resultado;
}

// --- A coluna lateral ---

function consulta(estado) {
  const frente = estado.fila.length ? ['frente ', forte(estado.fila[0])] : [forte('fila vazia')];
  const topo = estado.pilha.length ? ['topo ', forte(estado.pilha.at(-1))]
    : [forte('pilha vazia')];
  const esperada = estado.esperada ? ['esperada ', forte(estado.esperada)]
    : ['esperada: ', forte('nenhuma (cadeia completa)')];
  return el('dl', {class: 'decodificado f2-estado projetor-oculto'},
    el('dt', {class: 'sobretitulo'}, 'Estado'),
    el('dd', {class: 'f2-consulta'}, frente, ' · ', topo, ' · ', esperada));
}

function ultimasAcoes(historico) {
  const titulo = el('h2', {class: 'sobretitulo', id: 'historico-titulo'}, 'Últimas ações');
  return el('section', {class: 'f2-historico projetor-oculto',
    'aria-labelledby': 'historico-titulo'}, titulo,
  historico.length
    ? el('ol', {class: 'f2-historico-lista', 'data-historico': historico.length},
      historico.slice(0, 5).map(({tipo, item, de, para}, i) => el('li',
        {class: 'f2-historico-item'}, icone('commit'),
        el('span', {class: 'f2-historico-texto'}, `${ACOES[tipo][0]} ${item} · ${de} → ${para}`),
        i === 0 && ponteiro('← topo'))))
    : el('p', {class: 'nota f2-historico-vazio'}, 'nenhuma ação ainda'));
}

function lateral(resposta) {
  const {estado, motivo, aviso, acao} = resposta;
  const fala = narrar(resposta);
  const resultado = resposta.resultado
    ?? (estado.concluida && acao?.tipo !== 'DICA' ? 'OBJETIVO' : null);
  const partes = [
    fala.abertura && el('p', {class: 'lede f2-lede projetor-oculto'}, fala.lede),
    fala.abertura && el('div', {class: 'callout projetor-oculto'},
      el('p', {class: 'sobretitulo'}, 'Regra'),
      el('p', {class: 'callout-texto'}, 'Montar a custódia na sequência ',
        el('span', {class: 'f2-sequencia'}, estado.alvo.join(' → ')),
        ' e terminar com a fila e a pilha vazias.')),
    resultado && el('p', {class: resultado === 'BLOQUEADO'
      ? 'resultado resultado-bloqueado f2-resultado projetor-oculto'
      : 'resultado f2-resultado projetor-oculto'},
    el('span', {class: `icone ${ICONE_DO_RESULTADO[resultado]}`, 'aria-hidden': 'true'}),
    el('span', {class: 'resultado-rotulo'}, resultado)),
    resultado === 'BLOQUEADO' && el('div', {class: 'callout projetor-oculto'},
      el('p', {class: 'sobretitulo'}, 'Por que foi recusado'),
      el('p', {class: 'callout-texto'}, motivo)),
    resposta.resultado === 'ACEITO' && aviso && el('div', {class: 'callout projetor-oculto'},
      el('p', {class: 'sobretitulo'}, 'Atenção'), el('p', {class: 'callout-texto'}, aviso)),
    fala.apoio && el('p', {class: 'corpo corpo-apoio f2-apoio projetor-oculto'}, fala.apoio),
  ];
  return el('section', {class: 'lateral lateral-5 f2-lateral',
    'aria-label': 'Manchete, resultado e estado'},
  el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, fala.manchete),
  partes.filter(Boolean), consulta(estado), ultimasAcoes(estado.historico));
}

// --- As quatro estruturas ---

function cartao(item, recusado) {
  const marcado = item === recusado;
  return el('article', {class: marcado ? 'cartao f2-cartao cartao-erro' : 'cartao f2-cartao',
    'data-item': item, 'aria-label': marcado ? `${item}, recusado` : null},
  icone('documento'), el('span', {class: 'cartao-id'}, item));
}

function estrutura(classe, nome, titulo, regra, ...conteudo) {
  const id = `${nome}-titulo`;
  return el('section', {class: `f2-estrutura ${classe}`, 'aria-labelledby': id},
    el('header', {class: 'f2-cabeca'},
      el('div', {class: 'f2-cabeca-nome'}, icone(nome),
        el('h2', {class: 'sobretitulo', id}, titulo)),
      el('p', {class: 'nota'}, regra)),
    conteudo);
}

const enfileirados = (itens, rotulo, recusado) => el('ol', {class: 'f2-itens', 'aria-label': rotulo},
  itens.map((item) => el('li', {}, cartao(item, recusado))));

function fila(estado, recusado) {
  return estrutura('f2-fila', 'fila', 'Fila de entrada', 'entra pelo fim, sai pela frente',
    el('div', {class: 'f2-linha'}, ponteiro('frente →'),
      estado.fila.length ? enfileirados(estado.fila, 'Fila, da frente para o fim', recusado)
        : el('span', {class: 'f2-vazia'}, 'vazia'),
      ponteiro('← fim')));
}

// De cima para baixo: as vagas livres, os itens do topo para a base e a base.
function pilha(estado, recusado) {
  const vagas = Math.max(0, estado.capacidade - estado.pilha.length);
  const itens = estado.pilha.toReversed();
  return estrutura('f2-pilha', 'pilha', 'Pilha temporária', 'entra e sai pelo topo',
    el('ol', {class: 'f2-pilha-corpo', 'aria-label': 'Pilha temporária, do topo para a base: '
      + `${vagas} ${vagas === 1 ? 'vaga livre' : 'vagas livres'}`
      + `${itens.length ? `, ${itens.join(', ')}` : ''}`},
    Array.from({length: vagas}, () => el('li', {class: 'f2-pilha-linha'},
      el('span', {class: 'f2-vaga'}, 'vaga'))),
    itens.map((item, i) => el('li', {class: 'f2-pilha-linha'},
      i === 0 && ponteiro('topo →'), cartao(item, recusado),
      item === recusado && el('span', {class: 'icone icone-recusa f2-marca-recusa',
        'aria-hidden': 'true'}))),
    el('li', {class: 'f2-pilha-linha'}, !itens.length && ponteiro('topo →'),
      el('span', {class: 'f2-base', 'aria-hidden': 'true'}),
      el('span', {class: 'f2-base-rotulo'}, 'base'))));
}

// As duas setas entre dois nós: o próximo em cima, o anterior embaixo.
const elo = () => svg('svg', {class: 'f2-elo', viewBox: '0 0 40 24', width: 40, height: 24,
  'aria-hidden': 'true', focusable: 'false'},
svg('path', {d: 'M3 7.5h31M29 2.5l5 5-5 5'}), svg('path', {d: 'M37 16.5H6M11 11.5l-5 5 5 5'}));

function custodia(estado) {
  const nos = estado.lista.length
    ? el('ol', {class: 'f2-nos', 'aria-label': 'Lista de custódia, do início para o fim'},
      estado.lista.map((item, i) => el('li', {class: 'f2-no'}, cartao(item),
        i < estado.lista.length - 1 && elo())))
    : el('span', {class: 'f2-vazia'}, 'vazia');
  const alvo = el('ol', {class: 'f2-alvo', 'aria-labelledby': 'alvo-rotulo'},
    estado.alvo.map((item, i) => {
      const feito = i < estado.lista.length;
      const esperada = item === estado.esperada;
      const classe = `f2-alvo-item${feito ? ' f2-alvo-feito' : ''}${esperada
        ? ' f2-alvo-esperada' : ''}`;
      return el('li', {class: 'f2-alvo-posicao'},
        el('div', {class: 'f2-alvo-coluna'},
          el('span', {class: classe}, feito && icone('check'), item),
          esperada && el('span', {class: 'f2-alvo-legenda'}, 'esperada')),
        i < estado.alvo.length - 1 && el('span', {class: 'f2-alvo-seta',
          'aria-hidden': 'true'}, '→'));
    }));
  return estrutura('f2-lista', 'lista', 'Lista de custódia',
    'duplamente ligada: cada nó liga ao próximo e ao anterior',
    el('div', {class: 'f2-linha f2-lista-linha'}, ponteiro('início →'), nos, ponteiro('← fim')),
    el('div', {class: 'f2-alvo-linha'},
      el('span', {class: 'f2-alvo-rotulo', id: 'alvo-rotulo'}, 'alvo'), alvo));
}

function arquivo(estado) {
  return estrutura('f2-arquivo', 'banco', 'Arquivo',
    'só evidências fora da cadeia, na ordem de entrada',
    el('div', {class: 'f2-linha'}, estado.arquivo.length
      ? enfileirados(estado.arquivo, 'Arquivo, na ordem de entrada')
      : el('span', {class: 'f2-vazia'}, 'vazio')));
}

function palco(resposta) {
  const {estado} = resposta;
  const recusado = emJogo(resposta);
  return el('section', {class: 'palco-principal palco-7 f2-palco', 'data-entrada': 'visual',
    'aria-label': 'Estruturas da Central de Triagem'},
  fila(estado, recusado), pilha(estado, recusado), custodia(estado), arquivo(estado));
}

// --- Rodapé e a tela inteira ---

function rodape({saidas}) {
  const comando = (rotulo, tecla, ficha) => {
    const conjunto = controle(rotulo, tecla, tecla, ficha);
    conjunto.querySelector('button').dataset.papel = tecla;
    return conjunto;
  };
  return el('footer', {class: 'rodape f2-rodape', 'aria-label': 'Ações da fase'},
    el('div', {class: 'f2-comandos'},
      comando([icone('estorno'), 'Desfazer'], 'U', () => jogar('desfazer')),
      comando('Reiniciar', 'R', pedirReinicio),
      comando('Há saída?', 'H', () => jogar('dica'))),
    saidas.map(({acao, ok, motivo}) => {
      const [rotulo, tecla, de, para] = ACOES[acao.tipo];
      const id = `situacao-${acao.tipo.toLowerCase()}`;
      const conjunto = controle(rotulo, tecla, tecla, () => jogar(acao.tipo.toLowerCase()),
        {principal: ok});
      const botao = conjunto.querySelector('button');
      botao.dataset.papel = tecla;
      botao.setAttribute('aria-describedby', id);
      if (!ok) botao.setAttribute('aria-disabled', 'true'); // apertar mostra o motivo
      return el('div', {class: 'f2-acao'}, conjunto,
        el('p', {class: 'f2-acao-efeito'}, `${de} → ${para}`),
        el('p', {class: 'f2-acao-situacao', id}, ok ? 'livre' : motivo));
    }));
}

function caber() {
  const mostradas = caberNaColuna(vista.elemento.querySelector('.f2-lateral'));
  const total = vista.resposta.estado.historico.length;
  const titulo = vista.elemento.querySelector('#historico-titulo');
  titulo.textContent = total > mostradas ? `Últimas ações · ${mostradas} de ${total}`
    : 'Últimas ações';
}

function pintar() {
  const {elemento, controles, resposta} = vista;
  const focado = elemento.contains(document.activeElement) ? document.activeElement : null;
  vista.confirmacao = null;
  elemento.replaceChildren(faixa('Fase 2 · A Central de Triagem', controles), lateral(resposta),
    palco(resposta), rodape(resposta));
  if (focado) {
    const papel = focado.dataset.papel;
    const novo = papel && elemento.querySelector(`[data-papel="${papel}"]`);
    (novo || elemento).focus({preventScroll: true});
  }
  if (elemento.isConnected) caber();
}

// --- Animação: o cartão vai em arco; o último quadro é o que já está desenhado ---

const lugares = () => new Map([...vista.elemento.querySelectorAll('.f2-cartao')]
  .map((no) => [no.dataset.item, no.getBoundingClientRect()]));

// O item do evento sai de onde estava (a ponta `sai`) e pousa onde o estado o desenhou (`entra`);
// os outros cartões escorregam para os lugares novos.
function transferir(antes, evento) {
  const escala = vista.elemento.getBoundingClientRect().width / vista.elemento.offsetWidth || 1;
  const animacoes = [];
  for (const no of vista.elemento.querySelectorAll('.f2-cartao')) {
    const origem = antes.get(no.dataset.item);
    const destino = no.getBoundingClientRect();
    if (!origem) continue;
    const dx = (origem.left - destino.left) / escala;
    const dy = (origem.top - destino.top) / escala;
    const viaja = no.dataset.item === evento.item;
    if (!viaja && !dx && !dy) continue;
    const quadros = [{transform: `translate(${dx}px, ${dy}px)`},
      {transform: 'translate(0px, 0px)'}];
    if (viaja) { // o arco passa por cima da mais alta das duas pontas
      no.classList.add('f2-viajando');
      quadros.splice(1, 0, {transform: `translate(${dx / 2}px, ${Math.min(dy, 0) - 72}px)`});
    }
    animacoes.push(no.animate(quadros, {duration: DURACAO, easing: token('--curva-troca')})
      .finished.catch(() => {}));
  }
  return Promise.all(animacoes);
}

// A recusa balança o cartão em jogo por 0,3 s.
function balancar() {
  const no = vista.elemento.querySelector('.f2-cartao.cartao-erro');
  if (!no) return null;
  const quadros = [0, -12, 12, -8, 8, 0].map((x) => ({transform: `translateX(${x}px)`}));
  return no.animate(quadros, {duration: 300}).finished.catch(() => {});
}

async function apresentar(resposta) {
  const atual = vista;
  const anima = !semAnimacao();
  const antes = anima ? lugares() : null;
  atual.resposta = resposta;
  casca.selos = resposta.selos;
  pintar();
  if (!anima) return;
  const movido = transferencia(resposta);
  if (movido) {
    await transferir(antes, movido);
    if (vista === atual) recompor();
  } else if (resposta.resultado === 'BLOQUEADO') await balancar();
}

// --- As jogadas ---

// A rota grava as fichas mandadas, para reproduzir a tela atual (identidade §4).
function gravarRota() {
  if (!location.hash.startsWith('#/fase/2') || !vista.jogadas) return;
  const consulta = [vista.jogadas.length ? `jogadas=${vista.jogadas.join(',')}` : '',
    vista.semMovimento ? 'movimento=0' : ''].filter(Boolean).join('&');
  vista.controles.gravarRota(`#/fase/2${consulta ? `?${consulta}` : ''}`);
}

function jogar(ficha) {
  if (!vista) return;
  vista.fila.interromper();
  const atual = vista;
  atual.fila.emFila(async () => {
    const resposta = await enviar(ficha);
    if (vista !== atual) return;
    if (!resposta.estado) { // o servidor recomeçou e a partida não existe mais
      mostrarErro(resposta.motivo);
      return;
    }
    if (ficha === 'reiniciar') atual.jogadas = [];
    else if (atual.jogadas) atual.jogadas = [...atual.jogadas, ficha];
    gravarRota();
    const animacao = apresentar(resposta);
    anunciar(textoDoAnuncio(resposta));
    await animacao;
  });
}

function pedirReinicio() {
  vista.confirmacao?.fechar();
  vista.confirmacao = perguntarNoRodape(vista.elemento.querySelector('.rodape'), {
    pergunta: 'Reiniciar a Fase 2? O histórico desta partida se perde.', rotulo: 'Reiniciar',
    tecla: 'R', confirmar: () => jogar('reiniciar')});
}

export const fase2 = {
  // Com jogadas na rota, começa e repete as fichas; sem elas, retoma a partida da sessão.
  async preparar(rota, estado) {
    const jogadas = (rota.parametros.get('jogadas') ?? '').split(',').filter(Boolean);
    const andamento = estado.fases['2'];
    if (!jogadas.length && andamento) {
      return {jogadas: null, respostas: [{...andamento, resultado: null, motivo: '', aviso: '',
        eventos: [], selos: estado.selos, acao: null}]};
    }
    const respostas = [{...await api.fase(2, 'iniciar'), acao: null}];
    for (const ficha of jogadas) respostas.push(await enviar(ficha));
    return {jogadas, respostas};
  },

  desenhar(rota, estado, controles, dados) {
    const elemento = el('main', {class: 'palco tela-fase tela-f2', 'aria-labelledby': 'manchete'});
    const anima = !rota.semMovimento && !movimentoReduzido() && dados.respostas.length > 1;
    const ultima = dados.respostas.at(-1);
    vista = {elemento, controles, semMovimento: rota.semMovimento, jogadas: dados.jogadas,
      resposta: anima ? dados.respostas[0] : ultima,
      depois: anima ? dados.respostas.slice(1) : [], confirmacao: null,
      fila: criarFila(elemento)};
    casca.selos = vista.resposta.selos;
    pintar();
    return elemento;
  },

  // Com movimento, as jogadas da rota são reproduzidas uma a uma depois da entrada da tela.
  montar() {
    caber();
    const atual = vista;
    const {depois} = atual;
    if (!depois.length) return;
    atual.fila.emFila(async () => {
      const geracao = atual.fila.geracao();
      await atual.fila.pausa(900);
      for (const resposta of depois) {
        if (vista !== atual || atual.fila.geracao() !== geracao) break;
        await apresentar(resposta);
        if (atual.fila.geracao() === geracao) await atual.fila.pausa(300);
      }
      if (vista !== atual) return;
      atual.resposta = depois.at(-1);
      casca.selos = atual.resposta.selos;
      pintar();
      recompor();
      anunciar(textoDoAnuncio(atual.resposta));
    });
  },

  anuncio: () => (vista.depois.length ? '' : textoDoAnuncio(vista.resposta)),

  tecla(evento) {
    const nome = evento.key;
    const letra = nome.length === 1 ? nome.toUpperCase() : '';
    if (vista.confirmacao?.aberta()) {
      if (nome === 'Escape') vista.confirmacao.fechar();
      else if (letra === 'R') vista.confirmacao.confirmado();
      else return letra !== '' && letra !== '?' && letra !== 'P'; // o resto espera a resposta
      return true;
    }
    if (nome === 'End') {
      vista.fila.interromper();
      return true;
    }
    if (evento.repeat) return false;
    const ficha = {A: 'aceitar', G: 'guardar', Q: 'arquivar', T: 'retirar', H: 'dica',
      U: 'desfazer'}[letra];
    if (ficha) jogar(ficha);
    else if (letra === 'R') pedirReinicio();
    else return false;
    return true;
  },

  sair() {
    if (!vista) return;
    vista.fila.fechar();
    vista = null;
  },
};
