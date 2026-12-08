// Fase 1 (identidade §9.2): os cartões de registro, o critério, o algoritmo e as três raias de
// "Comparar algoritmos". A tela manda a ação, desenha o estado que volta e reproduz os eventos da
// resposta; quem ordena e quem confere a ordem é o domínio.
import {api} from '../api.js';
import {criarControles, marcarExecucao} from '../controles.js';
import {el} from '../dom.js';
import {caberNaColuna, criarFila, perguntarNoRodape} from '../partida.js';
import {anunciar, casca, controle, faixa, mostrarErro, movimentoReduzido, recompor,
  token} from '../palco.js';
import {criarReproducao} from '../reprodutor.js';

const ALGORITMOS = [['bubble', 'Bubble'], ['merge', 'Merge'], ['quick', 'Quick']];
const NOME_DO_ALGORITMO = Object.fromEntries(ALGORITMOS);
// os campos do registro, na ordem das colunas do cartão
const CAMPOS = {id_registro: 'registro', zona: 'zona', secao: 'seção', timestamp: 'horário',
  opcao: 'opção', status: 'situação'};
const PRONTOS = [['zona'], ['zona', 'secao']]; // a ordem de auditoria não vem pronta (AD-019)
const QUEBRA = {zona: 'A zona', secao: 'A seção', timestamp: 'O horário'};
const ABERTURA = {manchete: 'O arquivo chegou fora de ordem.', lede: 'A sequência original foi '
  + 'perdida. Antes de investigar, precisamos organizar os dados sem perder nenhum registro.'};
const REGRA = 'A auditoria só aceita o lote quando os registros estiverem ordenados por zona, '
  + 'depois por seção e, em caso de empate, por horário.';
const ICONE_DO_RESULTADO = {ACEITO: 'icone-check', BLOQUEADO: 'icone-recusa',
  OBJETIVO: 'icone-alvo'};
const FICHAS = {ordenar: 'ORDENAR', validar: 'VALIDAR', comparar: 'COMPARAR_ALGORITMOS'};
const PASSOS_MAXIMOS = 120; // execuções grandes agrupam eventos por passo (identidade §8.7)
const INTERVALO = 500; // ms por passo a 1×
const LINHA = 52; // distância entre duas linhas do vetor, em px (cartão de 48 + 4)
const MINI = 40; // a mesma distância nas raias (cartão de 36 + 4)

let vista = null; // a tela aberta

const icone = (nome) => el('span', {class: `icone icone-${nome}`, 'aria-hidden': 'true'});
const camposEscritos = (campos) => campos.map((campo) => CAMPOS[campo]).join(', ');
const semAnimacao = () => vista.semMovimento || movimentoReduzido();

// --- A API ---

// Uma ficha da rota (ou uma jogada), como "criterio:zona.secao" ou "ordenar".
function acaoDaFicha(ficha) {
  const [nome, valor = ''] = ficha.split(/:(.*)/);
  if (nome === 'criterio') {
    return {tipo: 'ESCOLHER_CRITERIO', campos: valor ? valor.split('.') : []};
  }
  if (nome === 'algoritmo') return {tipo: 'ESCOLHER_ALGORITMO', algoritmo: valor};
  if (nome === 'reembaralhar') { // quem diz se a semente serve é o domínio
    return {tipo: 'REEMBARALHAR', seed: /^\d+$/.test(valor) ? Number(valor) : valor};
  }
  return {tipo: FICHAS[nome] ?? nome.toUpperCase()};
}

async function iniciar() {
  return {...await api.fase(1, 'iniciar'), acao: null};
}

async function enviar(ficha, antes) {
  if (ficha === 'desfazer' || ficha === 'reiniciar') {
    return {...await api.fase(1, ficha), acao: {tipo: ficha.toUpperCase()}, antes};
  }
  const acao = acaoDaFicha(ficha);
  return {...await api.fase(1, 'acao', {acao}), acao, antes};
}

// --- A reprodução dos eventos ---

// O que uma resposta de ORDENAR ou de COMPARAR_ALGORITMOS tem para reproduzir: uma raia por
// algoritmo, todas a partir do vetor de antes.
function modeloDaReproducao(resposta) {
  const tipo = resposta.acao?.tipo;
  if (resposta.resultado !== 'ACEITO' || !['ORDENAR', 'COMPARAR_ALGORITMOS'].includes(tipo)) {
    return null;
  }
  const {vetor} = resposta.antes;
  const dosPassos = resposta.eventos.filter((e) => e.t === 'comparar' || e.t === 'mover');
  const raias = tipo === 'ORDENAR'
    ? [{algoritmo: resposta.estado.algoritmo, eventos: dosPassos, vetor}]
    : ALGORITMOS.map(([algoritmo]) => ({algoritmo, vetor,
      eventos: dosPassos.filter((e) => e.raia === algoritmo)}));
  const maior = Math.max(...raias.map((raia) => raia.eventos.length));
  const grupo = Math.max(1, Math.ceil(maior / PASSOS_MAXIMOS));
  return {tipo, raias, grupo, passos: Math.ceil(maior / grupo)};
}

// A raia depois de `feitos` eventos. Cada cartão é o registro i do vetor de antes: em que linha
// está, o par em comparação, o placar e o vetor do momento. Quando um registro entra numa linha,
// o cartão que estava nela vai para a que ficou vaga: nunca há dois cartões no mesmo lugar.
function quadro(raia, feitos) {
  const celulas = new Map(raia.vetor.map((_, i) => [`v[${i}]`, i]));
  const linha = raia.vetor.map((_, i) => i);
  let par = [];
  let comparacoes = 0;
  let movimentacoes = 0;
  for (const evento of raia.eventos.slice(0, feitos)) {
    if (evento.t === 'comparar') {
      comparacoes += 1;
      par = [celulas.get(evento.a), celulas.get(evento.b)];
      continue;
    }
    movimentacoes += 1;
    const quem = celulas.get(evento.de);
    celulas.set(evento.para, quem);
    const destino = evento.para.match(/^v\[(\d+)\]$/);
    if (!destino) continue; // para a temporária, o pivô ou o vetor auxiliar: nada se mexe
    const k = Number(destino[1]);
    linha[linha.indexOf(k)] = linha[quem];
    linha[quem] = k;
  }
  const atual = raia.vetor.map((_, i) => raia.vetor[celulas.get(`v[${i}]`)]);
  return {linha, par, comparacoes, movimentacoes, atual};
}

// O cartão desliza do lugar em que estava para o do quadro (FLIP).
function deslizar(cartao, q, i, altura, duracao) {
  const destino = `translate(0px, ${(q.linha[i] - i) * altura}px)`;
  const antes = cartao.style.transform || 'translate(0px, 0px)';
  cartao.style.transform = destino;
  cartao.classList.toggle('cartao-comparado', q.par.includes(i));
  if (duracao && antes !== destino) {
    cartao.animate([{transform: antes}, {transform: destino}],
      {duration: duracao, easing: token('--curva-troca')});
  }
}

// Redesenha só o que muda de um passo para o outro.
function atualizarQuadro(k, anima = false) {
  const {reproducao, refs} = vista;
  if (!refs.contador) return; // no "montar…" não há controles de passo desenhados
  const fim = k >= reproducao.passos;
  refs.contador.textContent = `passo ${k} de ${reproducao.passos}`;
  marcarExecucao(refs.selo, fim, vista.repro.tocando());
  refs.controles.atualizar(k);
  if (fim) return; // o último quadro já saiu do estado da resposta
  const duracao = anima ? Math.min(600, Math.max(300, 450 / vista.repro.velocidade())) : 0;
  reproducao.raias.forEach((raia, i) => {
    const q = quadro(raia, k * reproducao.grupo);
    const sozinha = reproducao.tipo === 'ORDENAR';
    const {cartoes, numeros} = sozinha ? {cartoes: refs.cartoes, numeros: refs.placar}
      : refs.raias[i];
    if (numeros) {
      numeros[0].textContent = q.comparacoes;
      numeros[1].textContent = q.movimentacoes;
    }
    cartoes.forEach((cartao, j) => deslizar(cartao, q, j, sozinha ? LINHA : MINI, duracao));
  });
}

// Chamada pela reprodução a cada passo; o rodapé troca quando ela começa ou acaba.
function mostrar(k, {anima, parou}) {
  if ((k < vista.reproducao.passos) !== vista.emCurso) pintar();
  atualizarQuadro(k, anima && !semAnimacao());
  if (parou && !vista.emCurso) {
    anunciar(textoDoAnuncio(vista.resposta));
    // depois de animar, o último quadro sai igual ao sem movimento (identidade §8.5)
    if (anima && !semAnimacao()) recompor();
  }
}

// --- O que a tela diz ---

function narrar(resposta, emCurso) {
  const {estado, resultado, acao, eventos} = resposta;
  const tipo = acao?.tipo;
  if (estado.concluida) {
    return {manchete: `Selo 1 recuperado: ${casca.nomesSelos[0]}`,
      apoio: resultado === 'BLOQUEADO' ? null : estado.conclusao};
  }
  if (resultado === 'BLOQUEADO') {
    const erro = eventos.find((e) => e.t === 'fora_de_ordem');
    return {manchete: erro ? `${QUEBRA[erro.campo]} quebra a ordem.` : 'A jogada foi recusada.'};
  }
  if (tipo === 'COMPARAR_ALGORITMOS') {
    return {manchete: 'Mesma entrada, três custos.', lede: 'Bubble, Merge e Quick ordenaram '
      + 'cópias do vetor atual. O vetor do jogo não mudou.'};
  }
  if (tipo === 'ORDENAR') {
    const nome = NOME_DO_ALGORITMO[estado.algoritmo];
    return emCurso ? {manchete: `O ${nome} está ordenando.`}
      : {manchete: `O ${nome} terminou.`, apoio: 'Valide para a auditoria conferir o lote.'};
  }
  if (tipo === 'REEMBARALHAR') {
    return {manchete: `Vetor reembaralhado com a semente ${estado.seed}.`};
  }
  if (tipo === 'DESFAZER') return {manchete: 'O vetor voltou ao que era.'};
  if (tipo === 'ESCOLHER_CRITERIO' || tipo === 'ESCOLHER_ALGORITMO') {
    if (!estado.criterio) return {manchete: 'Agora escolha o critério.'};
    return {manchete: estado.algoritmo ? 'Tudo pronto para ordenar.'
      : 'Agora escolha o algoritmo.'};
  }
  if (!estado.criterio && !estado.algoritmo && !estado.historico.length) {
    return {...ABERTURA, abertura: true};
  }
  return {manchete: 'Partida retomada de onde parou.'};
}

function textoDoAnuncio(resposta) {
  const {resultado, motivo, aviso, acao, estado} = resposta;
  if (!resultado) {
    return aviso ? `Fase 1, O Arquivo Embaralhado. ${aviso}` : narrar(resposta).manchete;
  }
  if (acao?.tipo === 'COMPARAR_ALGORITMOS' && resultado === 'ACEITO') {
    const frases = estado.ultima_comparacao.map((p) => `${NOME_DO_ALGORITMO[p.algoritmo]} com `
      + `${p.comparacoes} comparações e ${p.movimentacoes} movimentações`);
    return `ACEITO: ${frases.join('; ')}.`;
  }
  return motivo || aviso ? `${resultado}: ${motivo || aviso}` : resultado;
}

// --- A coluna lateral ---

function controlesDePasso() {
  const controles = criarControles(vista.reproducao.passos, () => vista.repro, {comAjuste: false});
  const contador = el('span', {class: 'passo-contador'});
  const selo = el('span', {class: 'execucao'});
  Object.assign(vista.refs, {controles, contador, selo});
  return {progresso: el('div', {class: 'f1-progresso'}, contador, selo), ...controles};
}

function reproducaoNaLateral() {
  const {progresso, principal, avancar, pular, velocidade} = controlesDePasso();
  return el('div', {class: 'f1-reproducao projetor-oculto'}, progresso,
    el('div', {class: 'controles'}, principal, avancar),
    el('div', {class: 'controles'}, pular, velocidade));
}

function placar(ordenacao) {
  const numeros = [ordenacao.comparacoes, ordenacao.movimentacoes]
    .map((numero) => el('dd', {class: 'placar-numero'}, numero));
  vista.refs.placar = numeros;
  return el('dl', {class: 'placar', 'data-entrada': 'numeros'},
    ['comparações', 'movimentações'].map((nome, i) => el('div', {class: 'placar-item'},
      el('dt', {class: 'placar-legenda'}, nome), numeros[i])));
}

function peDaLateral(estado) {
  const criterio = estado.criterio ? camposEscritos(estado.criterio) : 'nenhum';
  const algoritmo = NOME_DO_ALGORITMO[estado.algoritmo] ?? 'nenhum';
  return el('div', {class: 'f1-pe projetor-oculto'},
    el('dl', {class: 'decodificado'},
      el('dt', {class: 'sobretitulo'}, 'Estado'),
      el('dd', {class: 'decodificado-linha'},
        `semente ${estado.seed} · critério ${criterio} · algoritmo ${algoritmo}`)),
    el('section', {class: 'f1-bloco', 'aria-labelledby': 'titulo-historico'},
      el('h2', {class: 'sobretitulo', id: 'titulo-historico'}, 'Últimas ações'),
      estado.historico.length
        ? el('ol', {class: 'f1-historico', 'data-historico': true},
          estado.historico.slice(0, 5).map((acao, i) => el('li', {class: 'f1-acao'},
            icone('commit'),
            el('span', {class: 'f1-acao-texto'}, acao.tipo === 'REEMBARALHAR'
              ? `Reembaralhar · semente ${acao.seed}` : 'Ordenar'),
            i === 0 && el('span', {class: 'ponteiro'}, '← topo'))))
        : el('p', {class: 'nota f1-historico-vazio'}, 'nenhuma ação ainda')));
}

// O painel do "montar…": os campos são clicados no cabeçalho, na ordem de prioridade.
function painelDeMontar() {
  return el('div', {class: 'f1-montar'},
    el('div', {class: 'callout'},
      el('p', {class: 'sobretitulo'}, 'Montar o critério'),
      el('p', {class: 'callout-texto'}, 'Clique nos rótulos do cabeçalho, do mais importante '
        + 'para o desempate.')),
    el('p', {class: 'corpo f1-escolhidos'}, vista.montando.length
      ? camposEscritos(vista.montando) : 'nenhum campo ainda'),
    el('div', {class: 'controles'},
      controle('Confirmar', 'Enter', 'Enter', confirmarCriterio, {principal: true}),
      controle('Cancelar', 'Esc', 'Escape', fecharMontagem)));
}

function lateral(resposta) {
  const {estado, motivo, saidas, eventos} = resposta;
  const {emCurso, montando, reproducao} = vista;
  const fala = narrar(resposta, emCurso);
  const resultado = resposta.resultado ?? (estado.concluida ? 'OBJETIVO' : null);
  const erro = eventos.find((e) => e.t === 'fora_de_ordem');
  const ordenar = saidas.find((saida) => saida.acao.tipo === 'ORDENAR');
  const partes = montando ? [painelDeMontar()] : [
    fala.lede && el('p', {class: 'lede f1-lede projetor-oculto'}, fala.lede),
    fala.abertura && el('div', {class: 'callout projetor-oculto'},
      el('p', {class: 'sobretitulo'}, 'Regra'), el('p', {class: 'callout-texto'}, REGRA)),
    resultado && el('p', {class: resultado === 'BLOQUEADO'
      ? 'resultado resultado-bloqueado f1-resultado projetor-oculto'
      : 'resultado f1-resultado projetor-oculto'},
    el('span', {class: `icone ${ICONE_DO_RESULTADO[resultado]}`, 'aria-hidden': 'true'}),
    el('span', {class: 'resultado-rotulo'}, resultado)),
    resultado === 'BLOQUEADO' && el('div', {class: 'callout projetor-oculto'},
      el('p', {class: 'sobretitulo'}, 'Por que foi recusado'),
      el('p', {class: 'callout-texto'}, motivo)),
    erro && el('p', {class: 'corpo f1-ponto projetor-oculto'},
      `Primeiro ponto fora de ordem: v[${erro.a}] e v[${erro.b}].`),
    fala.apoio && el('p', {class: 'corpo f1-aviso projetor-oculto'}, fala.apoio),
    reproducao && !emCurso && reproducaoNaLateral(),
    estado.ultima_ordenacao && reproducao?.tipo !== 'COMPARAR_ALGORITMOS'
      && placar(estado.ultima_ordenacao),
    !estado.concluida && !emCurso && resultado !== 'BLOQUEADO' && ordenar && !ordenar.ok
      && el('p', {class: 'proximo-passo projetor-oculto'}, icone('seta'),
        `próximo passo: ${ordenar.motivo}`),
  ];
  return el('section', {class: 'lateral lateral-5 f1-lateral',
    'aria-label': 'Manchete, resultado, contadores e estado'},
  el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, fala.manchete),
  partes.filter(Boolean), peDaLateral(estado));
}

// --- O palco: as escolhas, o vetor e as raias ---

function escolhas(estado) {
  const igual = (campos) => estado.criterio?.join('.') === campos.join('.');
  const montado = estado.criterio && !PRONTOS.some(igual);
  const aba = (rotulo, ativa, atributos) => el('button', {class: 'aba', type: 'button',
    role: 'tab', 'aria-selected': String(Boolean(ativa)), 'data-rotulo': rotulo,
    'aria-disabled': estado.concluida ? 'true' : null, ...atributos}, rotulo);
  const grupo = (titulo, id, abas) => el('div', {class: 'f1-escolha'},
    el('p', {class: 'sobretitulo', id}, titulo),
    el('div', {class: 'abas', role: 'tablist', 'aria-labelledby': id}, abas));
  return el('div', {class: 'f1-escolhas'},
    grupo('Critério', 'rotulo-criterio', [
      ...PRONTOS.map((campos) => aba(camposEscritos(campos), igual(campos),
        {'data-criterio': campos.join('.'), 'data-papel': `criterio-${campos.join('.')}`,
          aoClicar: () => jogar(`criterio:${campos.join('.')}`)})),
      aba(montado ? `montar… ${camposEscritos(estado.criterio)}` : 'montar…', montado,
        {'data-criterio': 'montar', 'data-papel': 'montar', aoClicar: abrirMontagem}),
    ]),
    grupo('Algoritmo', 'rotulo-algoritmo', ALGORITMOS.map(([id, nome]) => aba(nome,
      estado.algoritmo === id, {'data-algoritmo': id, 'data-papel': `algoritmo-${id}`,
        aoClicar: () => jogar(`algoritmo:${id}`)}))));
}

function cabecalho(estado) {
  const classes = (campo) => [campo === 'id_registro' && 'f1-col-registro',
    estado.criterio?.includes(campo) && 'f1-no-criterio'].filter(Boolean).join(' ') || null;
  if (!vista.montando) {
    return el('div', {class: 'f1-cabecalho', 'aria-hidden': 'true'},
      el('span', {}, 'posição'),
      Object.entries(CAMPOS).map(([campo, nome]) => el('span', {class: classes(campo)}, nome)));
  }
  return el('div', {class: 'f1-cabecalho f1-montando'},
    el('span', {}, 'posição'),
    Object.entries(CAMPOS).map(([campo, nome]) => {
      const ordem = vista.montando.indexOf(campo);
      return el('button', {class: campo === 'id_registro' ? 'f1-campo f1-col-registro'
        : 'f1-campo', type: 'button', 'data-campo': campo, 'data-papel': `campo-${campo}`,
      'aria-pressed': String(ordem >= 0),
      aoClicar: (evento) => alternarCampo(campo, evento.detail > 0)},
      nome, ordem >= 0 && el('span', {class: 'f1-ordem'}, ordem + 1));
    }));
}

const valor = (texto, classe = '') => el('span', {class: `f1-valor${classe}`}, texto);

function cartaoDoVetor(registro, i, erro) {
  const doPar = Boolean(erro) && (erro.a === i || erro.b === i);
  const quebra = (campo) => (doPar && erro.campo === campo ? ' f1-valor-quebra' : '');
  const cartao = el('article', {class: `cartao cartao-zona-${registro.zona} f1-registro${doPar
    ? ' cartao-erro' : ''}`, 'data-id': registro.id_registro,
  'aria-label': `v[${i}]: ${registro.id_registro}, zona ${registro.zona}, seção `
    + `${registro.secao}, horário ${registro.timestamp}, opção ${registro.opcao}, `
    + `${registro.status}${doPar ? ', primeiro par fora de ordem' : ''}`},
  icone('documento'), el('span', {class: 'cartao-id'}, registro.id_registro),
  valor(registro.zona, quebra('zona')), valor(registro.secao, quebra('secao')),
  valor(registro.timestamp, quebra('timestamp')), valor(registro.opcao, ' f1-valor-apoio'),
  el('span', {class: 'f1-ultima'}, valor(registro.status, ' f1-valor-apoio'),
    doPar && el('span', {class: 'icone icone-recusa f1-marca-erro', 'aria-hidden': 'true'})));
  return {cartao, linha: el('li', {class: 'f1-linha'},
    el('span', {class: doPar ? 'f1-indice f1-indice-erro' : 'f1-indice'}, `v[${i}]`), cartao)};
}

function tabela({estado, eventos}) {
  // enquanto reproduz, os cartões partem do vetor de antes e deslizam
  const vetor = vista.emCurso ? vista.reproducao.raias[0].vetor : estado.vetor;
  const erro = vista.emCurso ? null : eventos.find((e) => e.t === 'fora_de_ordem');
  const linhas = vetor.map((registro, i) => cartaoDoVetor(registro, i, erro));
  vista.refs.cartoes = linhas.map(({cartao}) => cartao);
  return el('div', {class: 'f1-tabela'}, cabecalho(estado),
    el('ol', {class: 'f1-vetor', 'aria-label': `Vetor v com ${vetor.length} registros, de v[0] `
      + `a v[${vetor.length - 1}]`}, linhas.map(({linha}) => linha)));
}

function miniCartao(registro) {
  return el('article', {class: `cartao cartao-zona-${registro.zona} f1-mini`,
    'data-id': registro.id_registro, 'aria-label': `${registro.id_registro}, zona `
      + `${registro.zona}, seção ${registro.secao}, horário ${registro.timestamp}`},
  el('span', {class: 'cartao-id'}, registro.id_registro), valor(registro.zona),
  valor(registro.secao), valor(registro.timestamp));
}

// Cada raia termina no vetor que os eventos dela montam sobre a cópia do vetor do jogo.
function tresRaias({estado}) {
  vista.refs.raias = [];
  const classe = (base, campo) => (estado.criterio?.includes(campo)
    ? `${base} f1-no-criterio` : base);
  return el('div', {class: 'f1-raias', role: 'group', 'aria-label': 'Três raias: Bubble, Merge e '
    + 'Quick ordenaram cópias do mesmo vetor'},
  vista.reproducao.raias.map((raia, k) => {
    const nome = NOME_DO_ALGORITMO[raia.algoritmo];
    const total = estado.ultima_comparacao.find((p) => p.algoritmo === raia.algoritmo);
    const numeros = [total.comparacoes, total.movimentacoes]
      .map((numero) => el('span', {class: 'placar-menor-numero'}, numero));
    const cartoes = (vista.emCurso ? raia.vetor : quadro(raia, raia.eventos.length).atual)
      .map(miniCartao);
    vista.refs.raias[k] = {numeros, cartoes};
    return el('section', {class: 'f1-raia', 'data-algoritmo': raia.algoritmo,
      'aria-labelledby': `raia-${raia.algoritmo}`},
    el('h2', {class: 'f1-raia-nome', id: `raia-${raia.algoritmo}`}, nome),
    el('div', {class: 'f1-raia-placar'}, ['comparações', 'movimentações'].map((legenda, i) => el(
      'p', {class: 'placar-menor'}, numeros[i], el('span', {class: 'placar-legenda'}, legenda)))),
    el('div', {class: 'f1-raia-cabecalho', 'aria-hidden': 'true'},
      el('span', {class: 'f1-rc-registro'}, 'registro'),
      el('span', {class: classe('f1-rc-zona', 'zona')}, 'zona'),
      el('span', {class: classe('f1-rc-secao', 'secao')}, 'seção'),
      el('span', {class: classe('f1-rc-horario', 'timestamp')}, 'horário')),
    el('ol', {class: 'f1-raia-vetor', 'aria-label': `Vetor final do ${nome}`},
      cartoes.map((cartao) => el('li', {}, cartao))));
  }));
}

function palco(resposta) {
  const raias = !vista.montando && vista.reproducao?.tipo === 'COMPARAR_ALGORITMOS';
  return el('section', {class: 'palco-principal palco-7 f1-palco algoritmo',
    'data-entrada': 'visual', 'aria-label': raias ? 'Comparar algoritmos: três raias'
      : 'Escolhas e vetor de registros'},
  escolhas(resposta.estado), raias ? tresRaias(resposta) : tabela(resposta));
}

// --- O rodapé ---

function rodape({estado, saidas}) {
  if (vista.emCurso) {
    const {progresso, principal, avancar, pular, velocidade} = controlesDePasso();
    return el('footer', {class: 'rodape f1-rodape-passos', 'aria-label': 'Controles de passo'},
      progresso, el('div', {class: 'controles'}, principal, avancar, pular, velocidade));
  }
  const {concluida} = estado;
  const acao = (rotulo, tecla, aoClicar, {nome = null, principal = false, sempre = false} = {}) => {
    const conjunto = controle([nome && icone(nome), rotulo], tecla, tecla, aoClicar, {principal});
    const botao = conjunto.querySelector('button');
    botao.dataset.papel = tecla;
    if (concluida && !sempre) { // continua apertável: quem recusa é o domínio
      botao.setAttribute('aria-disabled', 'true');
      botao.setAttribute('aria-describedby', 'situacao-fase');
    }
    return conjunto;
  };
  const ordenar = saidas.find((saida) => saida.acao.tipo === 'ORDENAR');
  return el('footer', {class: 'rodape f1-rodape', 'aria-label': 'Ações da fase'},
    el('div', {class: 'controles'},
      acao('Desfazer', 'U', () => jogar('desfazer'), {nome: 'estorno'}),
      acao('Reiniciar', 'R', pedirReinicio, {sempre: true}),
      acao('Reembaralhar…', 'S', pedirSemente)),
    el('div', {class: 'controles'},
      acao('Ordenar', 'O', () => jogar('ordenar'), {principal: ordenar?.ok && !concluida}),
      acao('Validar', 'V', () => jogar('validar'), {nome: 'check'}),
      acao('Comparar algoritmos', 'C', () => jogar('comparar'), {nome: 'grafico'}),
      concluida && el('p', {class: 'nota f1-situacao', id: 'situacao-fase'},
        saidas.find((saida) => !saida.ok)?.motivo)));
}

function pintar() {
  const {elemento, controles, resposta} = vista;
  const focado = elemento.contains(document.activeElement) ? document.activeElement : null;
  vista.emCurso = Boolean(vista.repro) && vista.repro.passo() < vista.reproducao.passos;
  vista.confirmacao = null;
  vista.refs = {};
  elemento.replaceChildren(faixa('Fase 1 · O Arquivo Embaralhado', controles), lateral(resposta),
    palco(resposta), rodape(resposta));
  if (focado) {
    const papel = focado.dataset.papel;
    const novo = papel && elemento.querySelector(`[data-papel="${papel}"]`);
    (novo || elemento).focus({preventScroll: true});
  }
  if (elemento.isConnected) caberNaColuna(elemento.querySelector('.f1-lateral'));
}

// Redesenha mantendo o passo em que a reprodução estava.
function repintar() {
  pintar();
  if (vista.repro) atualizarQuadro(vista.repro.passo());
}

// --- As jogadas ---

// Um vetor que muda sem eventos (desfazer, reembaralhar, reiniciar) também desliza.
function reordenar(antes) {
  if (!antes) return;
  const linha = new Map(antes.map((registro, i) => [registro.id_registro, i]));
  vista.refs.cartoes.forEach((cartao, i) => {
    const distancia = (linha.get(cartao.dataset.id) - i) * LINHA;
    if (distancia) {
      cartao.animate([{transform: `translateY(${distancia}px)`}, {transform: 'translateY(0px)'}],
        {duration: 600, easing: token('--curva-troca')});
    }
  });
}

function apresentar(resposta) {
  const anterior = vista.resposta.estado.vetor;
  vista.repro?.destruir();
  vista.repro = null;
  vista.resposta = resposta;
  casca.selos = resposta.selos;
  vista.reproducao = modeloDaReproducao(resposta);
  if (!vista.reproducao) {
    pintar();
    if (!semAnimacao() && vista.refs.cartoes) reordenar(anterior);
    return;
  }
  vista.repro = criarReproducao({passos: vista.reproducao.passos, mostrar, intervalo: INTERVALO});
  pintar();
  if (semAnimacao()) vista.repro.fim();
  else vista.repro.tocar();
}

// A rota grava as fichas mandadas, para reproduzir a tela atual (identidade §4).
function gravarRota() {
  if (!location.hash.startsWith('#/fase/1') || !vista.jogadas) return;
  const consulta = [vista.jogadas.length ? `jogadas=${vista.jogadas.join(',')}` : '',
    vista.semMovimento ? 'movimento=0' : ''].filter(Boolean).join('&');
  vista.controles.gravarRota(`#/fase/1${consulta ? `?${consulta}` : ''}`);
}

function jogar(ficha) {
  if (!vista) return;
  vista.fila.interromper();
  vista.repro?.fim(); // uma nova jogada pula a reprodução para o fim
  vista.montando = null;
  const atual = vista;
  atual.fila.emFila(async () => {
    const resposta = await enviar(ficha, atual.resposta.estado);
    if (vista !== atual) return;
    if (!resposta.estado) { // o servidor recomeçou e a partida não existe mais
      mostrarErro(resposta.motivo);
      return;
    }
    if (ficha === 'reiniciar') atual.jogadas = [];
    else if (atual.jogadas && !/[,&#]/.test(ficha)) atual.jogadas = [...atual.jogadas, ficha];
    gravarRota();
    apresentar(resposta);
    if (!atual.emCurso) anunciar(textoDoAnuncio(resposta));
  });
}

function abrirMontagem() {
  vista.repro?.fim();
  vista.montando = [];
  repintar();
  vista.elemento.querySelector('[data-campo="zona"]').focus();
}

function alternarCampo(campo, peloMouse = false) {
  const {montando} = vista;
  vista.montando = montando.includes(campo) ? montando.filter((outro) => outro !== campo)
    : [...montando, campo];
  repintar();
  // pelo mouse, o foco vai a Confirmar: o Enter que a tela anuncia não desmarca o campo (T18)
  if (peloMouse) vista.elemento.querySelector('.f1-montar .botao-principal').focus();
}

function fecharMontagem() {
  vista.montando = null;
  repintar();
}

function confirmarCriterio() {
  jogar(`criterio:${vista.montando.join('.')}`);
}

function perguntar(pergunta) {
  vista.repro?.fim();
  vista.confirmacao?.fechar();
  vista.confirmacao = perguntarNoRodape(vista.elemento.querySelector('.rodape'), pergunta);
}

function pedirReinicio() {
  perguntar({pergunta: 'Reiniciar a Fase 1? O histórico desta partida se perde.',
    rotulo: 'Reiniciar', tecla: 'R', confirmar: () => jogar('reiniciar')});
}

function pedirSemente() {
  const campo = el('input', {class: 'f1-semente', type: 'text', inputmode: 'numeric', size: 10,
    autocomplete: 'off', placeholder: 'ex.: 2027'});
  perguntar({pergunta: 'Semente do embaralhamento:', campo, rotulo: 'Reembaralhar',
    tecla: 'Enter', confirmar: () => jogar(`reembaralhar:${campo.value.trim()}`)});
}

export const fase1 = {
  // Com jogadas na rota, começa e repete as fichas; sem elas, retoma a partida da sessão.
  async preparar(rota, estado) {
    const jogadas = (rota.parametros.get('jogadas') ?? '').split(',').filter(Boolean);
    const andamento = estado.fases['1'];
    if (!jogadas.length && andamento) {
      return {jogadas: null, ultima: {...andamento, resultado: null, motivo: '', aviso: '',
        eventos: [], selos: estado.selos, acao: null, antes: andamento.estado}};
    }
    let ultima = await iniciar();
    for (const ficha of jogadas) ultima = await enviar(ficha, ultima.estado);
    return {jogadas, ultima};
  },

  desenhar(rota, estado, controles, dados) {
    const elemento = el('main', {class: 'palco tela-fase tela-f1', 'aria-labelledby': 'manchete'});
    vista = {elemento, controles, semMovimento: rota.semMovimento,
      passo: Number.parseInt(rota.parametros.get('passo'), 10), jogadas: dados.jogadas,
      resposta: dados.ultima, reproducao: modeloDaReproducao(dados.ultima), repro: null,
      emCurso: false, montando: null, confirmacao: null, fila: criarFila(elemento), refs: {}};
    if (vista.reproducao) {
      vista.repro = criarReproducao({passos: vista.reproducao.passos, mostrar,
        intervalo: INTERVALO});
    }
    casca.selos = dados.ultima.selos;
    pintar();
    return elemento;
  },

  // Com passo=k para depois de k; sem movimento, o último quadro; senão, toca do começo.
  montar() {
    if (vista.repro) {
      if (!Number.isNaN(vista.passo)) vista.repro.ir(vista.passo);
      else if (semAnimacao()) vista.repro.fim();
      else vista.repro.tocar(900);
    }
    caberNaColuna(vista.elemento.querySelector('.f1-lateral'));
  },

  anuncio: () => (vista.repro && !semAnimacao() ? '' : textoDoAnuncio(vista.resposta)),

  tecla(evento) {
    const nome = evento.key;
    const letra = nome.length === 1 ? nome.toUpperCase() : '';
    const noBotao = Boolean(evento.target.closest?.('button'));
    if (vista.confirmacao?.aberta()) {
      if (nome === 'Escape') vista.confirmacao.fechar();
      else if (letra === 'R') vista.confirmacao.confirmado();
      else return letra !== '' && letra !== '?' && letra !== 'P'; // o resto espera a resposta
      return true;
    }
    if (vista.montando) {
      if (nome === 'Escape') fecharMontagem();
      else if (nome === 'Enter' && !noBotao) confirmarCriterio();
      else return false;
      return true;
    }
    if (vista.repro && [' ', 'ArrowRight', 'ArrowLeft', 'End'].includes(nome)) {
      if (nome === ' ') {
        if (noBotao) return false; // no botão, o próprio botão responde
        vista.repro.alternar();
      } else if (nome === 'ArrowRight') vista.repro.avancar();
      else if (nome === 'ArrowLeft') vista.repro.voltar();
      else vista.repro.fim();
      return true;
    }
    if (nome === 'End') {
      vista.fila.interromper();
      return true;
    }
    if (evento.repeat) return false;
    const ficha = {U: 'desfazer', O: 'ordenar', V: 'validar', C: 'comparar'}[letra];
    if (ficha) jogar(ficha);
    else if (letra === 'R') pedirReinicio();
    else if (letra === 'S') pedirSemente();
    else return false;
    return true;
  },

  sair() {
    if (!vista) return;
    vista.repro?.destruir();
    vista.fila.fechar();
    vista = null;
  },
};
