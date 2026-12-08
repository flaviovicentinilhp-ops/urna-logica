// Fase 5 (identidade §9.7): a auditoria em cinco etapas lado a lado. A tela manda a ação à API e
// desenha o estado que volta; as etapas, as recusas e o relatório vêm do domínio.
import {api} from '../api.js';
import {el, svg} from '../dom.js';
import {carregarCenario, icone as simbolo, linhasDoMapa, pontosDoMapa} from '../mapa.js';
import {anunciar, atualizarCasca, casca, controle, faixa, movimentoReduzido, recompor,
  token} from '../palco.js';
import {criarFila, perguntarNoRodape} from '../partida.js';
import {reproduzir} from '../reprodutor.js';
import {ABRIR_O_COFRE, pistasNoMapa, chaveEscrita, lista} from '../textos.js';

const ETAPAS = [['LOTE', 'lote', 'Lote', 'documento'],
  ['ORDENACAO', 'ordenacao', 'Ordenação', 'grafico'],
  ['CUSTODIA', 'custodia', 'Custódia', 'lista'], ['ROTA', 'rota', 'Rota', 'pessoa'],
  ['ENCERRADA', 'relatorio', 'Relatório', 'escudo']];
const NOMES_DAS_ETAPAS = {LOTE: 'lote', ORDENACAO: 'ordenação', CUSTODIA: 'custódia',
  ROTA: 'rota', ENCERRADA: 'encerrada'};
const COMANDOS = {desfazer: 'DESFAZER', reiniciar: 'REINICIAR'};
const CUSTODIA = {ACEITAR: ['Aceitar', 'A'], GUARDAR: ['Guardar', 'G'], RETIRAR: ['Retirar', 'T'],
  ARQUIVAR: ['Arquivar', 'Q']};
const CRITERIOS = [['zona', 'zona'], ['zona.secao', 'zona, seção'],
  ['zona.secao.timestamp', 'zona, seção, horário']];
const ALGORITMOS = [['bubble', 'Bubble Sort', 'B'], ['merge', 'Merge Sort', 'M'],
  ['quick', 'Quick Sort', 'Q']];
const NOMES_DOS_CAMPOS = {id_registro: 'id', zona: 'zona', secao: 'seção', opcao: 'opção',
  timestamp: 'horário', status: 'status'};
const DURACAO = 600;

let vista = null;

// --- A API ---

function acaoDaFicha(ficha) {
  const [nome, ...resto] = ficha.split(':');
  if (nome === 'lote') return {tipo: 'SELECIONAR', lote: resto.join(':')};
  if (nome === 'ordenar') {
    return {tipo: 'ORDENAR', algoritmo: resto[0] ?? '',
      criterio: (resto[1] ?? '').split('.').filter(Boolean)};
  }
  const tipo = nome.toUpperCase();
  return Object.hasOwn(CUSTODIA, tipo) ? {tipo} : {tipo: 'MOVER', destino: ficha};
}

async function enviar(ficha) {
  if (Object.hasOwn(COMANDOS, ficha)) {
    return {...await api.fase(5, ficha), acao: {tipo: COMANDOS[ficha]}};
  }
  const acao = acaoDaFicha(ficha);
  return {...await api.fase(5, 'acao', {acao}), acao};
}

// --- O que a tela diz ---

const indiceDaEtapa = (etapa) => ETAPAS.findIndex(([id]) => id === etapa);

function manchete({estado, resultado, acao}) {
  if (resultado === 'BLOQUEADO' && !estado.concluida) {
    if (acao?.tipo === 'SELECIONAR') {
      return estado.manchetes_dos_lotes[acao.lote] ?? 'O lote foi recusado.';
    }
    if (acao?.tipo === 'ORDENAR') return 'A ordem de auditoria ainda não foi atingida.';
    return 'A jogada foi recusada.';
  }
  if (estado.etapa === 'LOTE') return estado.abertura.split('\n')[0];
  if (estado.etapa === 'ORDENACAO') return 'Ordene o lote pela regra de auditoria.';
  if (estado.etapa === 'CUSTODIA') return 'Leve a cadeia à custódia, na ordem.';
  if (estado.etapa === 'ROTA') return 'Refaça a rota em S3 pela cadeia.';
  return estado.relatorio.consistente
    ? `Selo 5 recuperado: ${casca.nomesSelos[4]}` : estado.conclusao;
}

function apoio({estado, aviso, acao}) {
  if (aviso && estado.etapa !== 'LOTE') return aviso;
  const {etapa, cadeia, locais, custodia, rota} = estado;
  if (etapa === 'ORDENACAO') {
    return `Lote ${estado.lote.nome}, ${estado.lote.registros.length} registros: ordene por zona, `
      + 'seção e horário.';
  }
  if (etapa === 'CUSTODIA') {
    return `Os DIVERGENTE viraram evidências. A cadeia é ${lista(cadeia)}; agora é a vez de `
      + `${custodia.esperada ?? cadeia.at(-1)}.`;
  }
  if (etapa === 'ROTA') {
    return `Passe por ${lista(locais)}, nessa ordem, e chegue a F. Você está em `
      + `${rota.posicao}${acao?.tipo === 'DESFAZER' ? ', de volta' : ''}. ${pistasNoMapa(vista.cenario.vertices)}`;
  }
  return 'A ficha chegou a F com a cadeia completa, e o relatório de encerramento conferiu a '
    + 'trilha item a item.';
}

function textoDoAnuncio(resposta) {
  const {estado, resultado, motivo, aviso} = resposta;
  if (!resultado) return `Fase 5. ${manchete(resposta)} Etapa atual: ${
    NOMES_DAS_ETAPAS[estado.etapa]}.`;
  if (motivo) return `${resultado}: ${motivo}`;
  if (resultado === 'OBJETIVO') {
    return `OBJETIVO. ${manchete(resposta)}.${casca.cofreAberto
      ? ' Cofre de Verificação aberto.' : ''}`;
  }
  return `${resultado}${aviso && estado.etapa !== 'LOTE' ? `: ${aviso}` : ''}. ${
    manchete(resposta)}`;
}

function momento(resposta) {
  const {estado, resultado, motivo, acao} = resposta;
  const corpo = el('section', {class: 'f5-momento', 'aria-label': 'Resultado da jogada'});
  const rotulo = (icone, nome, classe = 'resultado') => el('p', {class: classe},
    el('span', {class: `icone ${icone}`, 'aria-hidden': 'true'}),
    el('span', {class: 'resultado-rotulo'}, nome));
  if (resultado === 'BLOQUEADO') {
    corpo.append(rotulo('icone-recusa', resultado, 'resultado resultado-bloqueado'),
      el('div', {class: 'callout'},
        el('p', {class: 'sobretitulo'}, 'Por que foi recusado'),
        el('p', {class: 'callout-texto'}, motivo)),
      motivo.length <= 44 && el('p', {class: 'corpo corpo-apoio projetor-oculto'},
        acao?.tipo === 'SELECIONAR' ? 'A etapa continua no lote, sem lote escolhido.'
          : `A etapa continua em ${NOMES_DAS_ETAPAS[estado.etapa]}: nada mudou.`)
        || '');
    return corpo;
  }
  if (estado.etapa === 'LOTE') {
    corpo.append(el('p', {class: 'lede projetor-oculto'}, estado.abertura.split('\n')[1]));
    return corpo;
  }
  if (estado.concluida) {
    corpo.append(rotulo('icone-alvo', 'OBJETIVO'));
    if (casca.cofreAberto) {
      const abrir = controle(ABRIR_O_COFRE, 'C', 'C', () => vista.controles.ir('#/cofre'),
        {principal: true});
      abrir.querySelector('button').dataset.papel = 'cofre';
      corpo.append(el('div', {class: 'f5-cofre'},
        el('p', {class: 'f5-anuncio'},
          el('span', {class: 'icone icone-cadeado-aberto', 'aria-hidden': 'true'}),
          'Cofre de Verificação aberto'), abrir));
    }
  } else if (resultado) corpo.append(rotulo('icone-check', resultado));
  corpo.append(el('p', {class: 'corpo corpo-apoio projetor-oculto'}, apoio(resposta)));
  return corpo;
}

// --- As peças de cada etapa, em tamanho compacto ---

const nota = (texto) => el('p', {class: 'nota'}, texto);
const bloco = (...filhos) => el('div', {class: 'f5-bloco'}, filhos);

function escolha(texto, tecla, ativo, acao, atributos = {}) {
  return el('span', {class: 'controle'},
    el('button', {class: ativo ? 'botao botao-principal' : 'botao botao-texto', type: 'button',
      'aria-pressed': String(ativo), 'aria-keyshortcuts': tecla, ...atributos, aoClicar: acao},
    texto),
    el('kbd', {class: 'tecla'}, tecla));
}

function etapaDoLote(estado, resposta, ativa) {
  if (!ativa) {
    return bloco(el('p', {class: 'f5-valor'}, estado.lote.nome),
      nota(`${estado.lote.registros.length} registros`));
  }
  const recusado = resposta.resultado === 'BLOQUEADO' ? resposta.acao?.lote : null;
  return [el('p', {class: 'f5-instrucao'}, 'Escolha o lote a auditar.'),
    el('ul', {class: 'f5-lotes'}, resposta.saidas.map(({acao, ok, motivo}, i) => el('li',
      {class: recusado === acao.lote ? 'f5-lote f5-lote-recusado' : 'f5-lote'},
      el('span', {class: 'controle'},
        el('button', {class: i === 0 ? 'botao botao-principal' : 'botao botao-texto',
          type: 'button', 'data-lote': acao.lote, 'data-papel': `lote-${i + 1}`,
          'aria-keyshortcuts': String(i + 1), 'aria-disabled': ok ? null : 'true',
          aoClicar: () => jogar(`lote:${acao.lote}`)}, acao.lote),
        el('kbd', {class: 'tecla'}, i + 1)),
      el('p', {class: 'f5-lote-situacao'},
        recusado === acao.lote && el('span', {class: 'icone icone-recusa', 'aria-hidden': 'true'}),
        ok ? 'livre' : motivo))))];
}

function vetor(registros, evidencias, {colunas = false, errado = null} = {}) {
  const rotulos = Object.fromEntries((evidencias ?? []).map((e) => [e.id_registro, e.rotulo]));
  return el('ol', {class: colunas ? 'f5-vetor f5-vetor-colunas' : 'f5-vetor'},
    registros.map((registro, i) => {
      const rotulo = rotulos[registro.id_registro] ?? '';
      const fora = errado !== null && (i === errado || i === errado + 1);
      return el('li', {class: [rotulo && 'f5-vetor-ev', fora && 'f5-vetor-fora']
        .filter(Boolean).join(' ') || false, 'data-item': registro.id_registro},
      el('span', {class: 'f5-vetor-rotulo'}, rotulo), ' ',
      el('span', {class: 'f5-vetor-id'}, registro.id_registro), ' ',
      el('span', {}, `${registro.zona}/${registro.secao}`));
    }));
}

function etapaDaOrdenacao(estado, ativa) {
  if (!ativa) {
    const {algoritmo, criterio, vetor: ordenado} = estado.ordenacao;
    const [, nome] = ALGORITMOS.find(([id]) => id === algoritmo);
    return [bloco(el('p', {class: 'f5-valor'}, nome),
      nota(criterio.map((campo) => NOMES_DOS_CAMPOS[campo] ?? campo).join(', '))),
    vetor(ordenado, estado.evidencias), nota('E1…E6: DIVERGENTE')];
  }
  const {criterio, algoritmo} = vista.escolha;
  const tentativa = estado.ordenacao;
  return [el('p', {class: 'f5-instrucao'}, 'Critério e algoritmo:'),
    el('div', {class: 'f5-escolhas f5-escolhas-linha'}, CRITERIOS.map(([id, nome], i) => escolha(nome,
      String(i + 1), criterio === id, () => escolher('criterio', id),
      {'data-criterio': id, 'data-papel': `criterio-${i + 1}`}))),
    el('div', {class: 'f5-escolhas f5-escolhas-linha'}, ALGORITMOS.map(([id, nome, tecla]) =>
      escolha(nome.split(' ')[0], tecla, algoritmo === id, () => escolher('algoritmo', id),
        {'data-algoritmo': id, 'data-papel': `algoritmo-${id}`}))),
    escolha('Ordenar', 'O', true, ordenarEscolhido, {'data-papel': 'ordenar'}),
    vetor(tentativa?.vetor ?? estado.lote.registros, null,
      {colunas: true, errado: tentativa?.primeiro_erro ?? null})];
}

const chip = (item, comIcone = false) => el('li', {class: 'f5-no', 'data-item': item},
  comIcone && el('span', {class: 'icone icone-documento', 'aria-hidden': 'true'}), item);

const grupo = (icone, nome, itens, vazio) => el('div', {class: 'f5-bloco f5-grupo'},
  el('p', {class: 'f5-rotulo'}, el('span', {class: `icone icone-${icone}`, 'aria-hidden': 'true'}),
    el('span', {class: 'sobretitulo'}, nome)),
  itens.length ? el('ol', {class: 'f5-nos-linha f5-nos-quebra'}, itens.map((item) => chip(item)))
    : nota(vazio));

// O elo da lista dupla: próximo (para baixo) e anterior (para cima).
const elo = () => el('li', {'aria-hidden': 'true'}, svg('svg', {class: 'f5-elo',
  viewBox: '0 0 28 24', width: 28, height: 24, focusable: 'false'},
svg('path', {d: 'M9 3v18M4 16l5 5 5-5'}), svg('path', {d: 'M19 21V3M14 8l5-5 5 5'})));

function etapaDaCustodia(estado, resposta, ativa) {
  const {fila, pilha, lista: custodia, arquivo, esperada, capacidade} = estado.custodia;
  if (!ativa) {
    return [el('div', {class: 'f5-bloco f5-grupo'},
      el('p', {class: 'f5-rotulo'}, el('span', {class: 'icone icone-lista', 'aria-hidden': 'true'}),
        el('span', {class: 'sobretitulo'}, 'Lista')),
      el('ol', {class: 'f5-lista'},
        custodia.flatMap((item, i) => [i > 0 && elo(), chip(item, true)]))),
    grupo('banco', 'Arquivo', arquivo, 'arquivo vazio'),
    nota(!fila.length && !pilha.length ? 'fila e pilha vazias' : '')];
  }
  return [el('p', {class: 'f5-instrucao'}, `Esperada: ${esperada ?? '—'}`),
    grupo('fila', 'Fila · frente à esquerda', fila, 'fila vazia'),
    grupo('pilha', `Pilha · topo à esquerda, até ${capacidade}`, [...pilha].reverse(),
      'pilha vazia'),
    el('div', {class: 'f5-lado-a-lado'},
      grupo('lista', 'Lista', custodia, 'lista vazia'),
      grupo('banco', 'Arquivo', arquivo, 'arquivo vazio')),
    el('ul', {class: 'f5-acoes'}, resposta.saidas.map(({acao, ok, motivo}) => {
      const [nome, tecla] = CUSTODIA[acao.tipo];
      return el('li', {class: 'f5-acao'},
        el('span', {class: 'controle'},
          el('button', {class: 'botao botao-texto', type: 'button', 'data-acao': acao.tipo,
            'data-papel': acao.tipo, 'aria-keyshortcuts': tecla,
            'aria-disabled': ok ? null : 'true',
            aoClicar: () => jogar(acao.tipo.toLowerCase())}, nome),
          el('kbd', {class: 'tecla'}, tecla)),
        el('p', {class: 'f5-lote-situacao'}, ok ? 'livre' : motivo));
    }))];
}

// O mapa S3 compacto: a prévia em cinza, ou a trilha e a ficha onde o estado diz.
function mapaCompacto(cenario, rota, escala) {
  // as medidas da referência (s = 0,32 dá 374 x 228 px); o primeiro local fica a 19 px da borda
  const pontos = pontosDoMapa(cenario, escala, 19 - 100 * escala, 19 - 100 * escala);
  const largura = Math.ceil(1000 * escala + 54);
  const altura = Math.ceil(600 * escala + 36);
  const percurso = rota ? [cenario.inicio, ...rota.trilha] : [];
  const desenho = svg('svg', {class: rota ? 'mapa f5-mapa' : 'mapa f5-mapa f5-mapa-previa',
    viewBox: `0 0 ${largura} ${altura}`, width: largura, height: altura, role: 'img',
    'aria-label': `Mapa S3, ${cenario.vertices.length} locais e ${cenario.arestas.length} `
      + `conexões${rota ? `. A trilha foi ${percurso.join(', ')}` : ''}.`},
  linhasDoMapa(cenario, pontos),
  rota && svg('path', {class: 'mapa-trilha',
    d: percurso.map((id, i) => `${i ? 'L' : 'M'} ${pontos[id].join(' ')}`).join(' ')}),
  cenario.vertices.map((v) => {
    const [cx, cy] = pontos[v.id];
    return svg('g', {class: 'vertice', 'data-vertice': v.id,
      aoClicar: rota && vista.resposta.estado.etapa === 'ROTA' ? () => jogar(v.id) : null},
    svg('circle', {class: 'vertice-disco', cx, cy, r: 15}),
    svg('text', {class: 'vertice-letra', x: cx, y: cy}, v.id));
  }));
  if (rota) {
    const [fx, fy] = pontos[rota.posicao];
    desenho.append(svg('g', {class: 'ficha f5-ficha'},
      svg('circle', {class: 'ficha-halo', cx: fx, cy: fy, r: 28}),
      svg('circle', {class: 'ficha-disco', cx: fx, cy: fy, r: 24}),
      simbolo('pessoa', fx - 8, fy - 19, {lado: 16}),
      svg('text', {class: 'f5-ficha-letra', x: fx, y: fy + 9}, rota.posicao)));
  }
  vista.pontos = pontos;
  return desenho;
}

const cadeiaComLocais = (cadeia, locais) => el('dl', {class: 'f5-cadeia'},
  el('dt', {}, 'cadeia'), cadeia.map((e) => el('dd', {}, e)),
  el('dt', {}, 'local'), locais.map((l) => el('dd', {}, l)));

function etapaDaRota(estado, resposta, ativa) {
  const {rota, cadeia, locais} = estado;
  const {cenario} = vista;
  const energia = `energia ${rota.energia} de ${cenario.energia_inicial}`;
  const pistas = rota.pistas.length ? `pistas ${lista(rota.pistas)}` : 'sem pistas';
  if (!ativa) {
    const percurso = [cenario.inicio, ...rota.trilha];
    return [mapaCompacto(cenario, rota, 0.32),
      bloco(el('p', {class: 'f5-valor'}, percurso.join('-')),
        nota(`${rota.trilha.length} movimentos · ${energia}`), nota(pistas)),
      cadeiaComLocais(cadeia, locais),
      el('p', {class: 'nota'}, 'chave ',
        el('span', {class: 'chave-estado'}, chaveEscrita(rota.chave)))];
  }
  return [mapaCompacto(cenario, rota, 0.45),
    nota(`${energia} · ${pistas}${rota.faltam.length ? ` · faltam ${lista(rota.faltam)}` : ''}`),
    cadeiaComLocais(cadeia, locais),
    el('ul', {class: 'f5-saidas'}, resposta.saidas.map(({acao, ok, motivo}) => el('li', {},
      el('button', {class: 'f5-saida', type: 'button', 'data-destino': acao.destino,
        'data-papel': `saida-${acao.destino}`, 'aria-keyshortcuts': acao.destino,
        'aria-disabled': ok ? null : 'true', title: ok ? 'livre' : motivo,
        'aria-label': `${acao.destino}: ${ok ? 'livre' : motivo}`,
        aoClicar: () => jogar(acao.destino)},
      !ok && el('span', {class: 'icone icone-cadeado', 'aria-hidden': 'true'}),
      acao.destino))))];
}

function relatorio(estado) {
  const {itens, veredito, consistente} = estado.relatorio;
  return [el('ol', {class: 'f5-itens', 'aria-label': 'Relatório de encerramento'},
    itens.map((item) => el('li', {class: 'f5-item'},
      el('span', {class: `icone ${item.ok ? 'icone-check' : 'icone-recusa'}`,
        'aria-hidden': 'true'}),
      el('span', {class: 'f5-item-nome'},
        el('span', {class: 'so-leitor'}, item.ok ? '✓ ' : '✗ '), item.item),
      el('span', {class: 'f5-item-motivo'}, item.detalhe)))),
  el('p', {class: 'f5-veredito'},
    el('span', {class: consistente ? 'selo selo-ganho' : 'selo', 'aria-hidden': 'true'}),
    el('span', {class: 'f5-veredito-texto'}, veredito),
    el('span', {class: 'nota'},
      consistente ? `os ${itens.length} itens conferem` : 'há itens que não conferem'))];
}

const PENDENTES = {
  ordenacao: ['aguardando o lote', 'ordena o lote por zona, seção e horário'],
  custodia: ['aguardando a ordenação', 'leva as evidências pela fila, pela pilha e pela lista dupla'],
  rota: ['aguardando a custódia'],
  relatorio: ['aguardando a rota', 'confere lote, ordenação, custódia e rota, item a item'],
};

function pendente(id) {
  const [titulo, descricao] = PENDENTES[id];
  if (id !== 'rota') return bloco(el('p', {class: 'f5-aguardando'}, titulo), nota(descricao));
  const {cenario} = vista;
  return [bloco(el('p', {class: 'f5-aguardando'}, titulo),
    nota(`mapa S3: ${cenario.vertices.length} locais, ${cenario.arestas.length} conexões e `
      + `energia ${cenario.energia_inicial}`)),
  mapaCompacto(cenario, null, 0.32)];
}

function etapas(resposta) {
  const {estado} = resposta;
  const atual = indiceDaEtapa(estado.etapa);
  return el('ol', {class: 'f5-pipeline', 'data-entrada': 'visual',
    'aria-label': 'Pipeline da auditoria: lote, ordenação, custódia, rota e relatório'},
  ETAPAS.map(([id, classe, nome, icone], i) => {
    const feita = i < atual;
    const ativa = i === atual;
    let corpo;
    if (i > atual) corpo = pendente(classe);
    else if (classe === 'lote') corpo = etapaDoLote(estado, resposta, ativa);
    else if (classe === 'ordenacao') corpo = etapaDaOrdenacao(estado, ativa);
    else if (classe === 'custodia') corpo = etapaDaCustodia(estado, resposta, ativa);
    else if (classe === 'rota') corpo = etapaDaRota(estado, resposta, ativa);
    else corpo = relatorio(estado);
    const item = el('li', {class: ['f5-etapa', `f5-etapa-${classe}`, feita && 'f5-etapa-feita',
      ativa && 'f5-etapa-ativa', i > atual && 'f5-etapa-pendente'].filter(Boolean).join(' '),
    'data-etapa': id, 'aria-current': ativa ? 'step' : null},
    el('div', {class: 'f5-etapa-cabeca'},
      el('span', {class: `icone icone-${feita ? 'check' : icone}`, 'aria-hidden': 'true'}),
      el('h2', {class: 'sobretitulo'}, nome),
      feita && el('span', {class: 'so-leitor'}, ', feita'),
      ativa && el('span', {class: 'f5-etapa-situacao'}, estado.situacao || 'etapa atual')),
    corpo);
    return [i > 0 && el('li', {class: 'f5-seta', 'aria-hidden': 'true'},
      el('span', {class: 'icone icone-seta'})), item];
  }));
}

function rodape(resposta) {
  const {estado} = resposta;
  const partes = [`etapa ${NOMES_DAS_ETAPAS[estado.etapa]}`,
    estado.lote ? `lote ${estado.lote.nome}` : 'nenhum lote escolhido',
    estado.relatorio && `relatório ${estado.relatorio.veredito}`].filter(Boolean);
  return el('footer', {class: 'rodape f5-rodape', 'aria-label': 'Ações e estado da fase'},
    el('div', {class: 'controles'},
      controle([el('span', {class: 'icone icone-estorno', 'aria-hidden': 'true'}), 'Desfazer'],
        'U', 'U', () => jogar('desfazer')),
      controle('Reiniciar', 'R', 'R', pedirReinicio)),
    el('dl', {class: 'f5-estado'},
      el('dt', {class: 'sobretitulo'}, 'Estado'),
      el('dd', {class: 'decodificado-linha'}, partes.join(' · '))));
}

function pintar() {
  const {elemento, controles, resposta} = vista;
  const focado = elemento.contains(document.activeElement) ? document.activeElement : null;
  vista.confirmacao = null;
  elemento.dataset.etapa = resposta.estado.etapa;
  elemento.replaceChildren(
    faixa('Fase 5 · A Auditoria Final', controles),
    el('section', {class: 'f5-cabeca', 'aria-label': 'Manchete'},
      el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'},
        manchete(resposta))),
    momento(resposta), etapas(resposta), rodape(resposta));
  if (focado) {
    const papel = focado.dataset.papel;
    const novo = papel && elemento.querySelector(`[data-papel="${papel}"]`);
    (novo || elemento).focus({preventScroll: true});
  }
}

// --- Animação: o que mudou desliza até o lugar novo; o último quadro sai do estado ---

const semAnimacao = () => vista.semMovimento || movimentoReduzido();

const lugares = () => new Map([...vista.elemento.querySelectorAll('[data-item]')]
  .map((no) => [no.dataset.item, no.getBoundingClientRect()]));

const animar = (elemento, quadros, opcoes = {}) => elemento.animate(quadros,
  {duration: DURACAO, easing: token('--curva-troca'), fill: 'backwards', ...opcoes})
  .finished.catch(() => {});

// Cada item sai de onde estava (FLIP); os 7 itens do relatório entram um a um.
function deslizar(antes, anterior, resposta) {
  const escala = vista.elemento.getBoundingClientRect().width / vista.elemento.offsetWidth || 1;
  const animacoes = [];
  for (const no of vista.elemento.querySelectorAll('[data-item]')) {
    const origem = antes.get(no.dataset.item);
    if (!origem) continue;
    const destino = no.getBoundingClientRect();
    const dx = (origem.left - destino.left) / escala;
    const dy = (origem.top - destino.top) / escala;
    if (dx || dy) {
      animacoes.push(animar(no, [{transform: `translate(${dx}px, ${dy}px)`},
        {transform: 'translate(0px, 0px)'}]));
    }
  }
  const andar = resposta.eventos.find((evento) => evento.t === 'andar');
  const ficha = vista.elemento.querySelector('.f5-ficha');
  if (andar && ficha && vista.pontos) {
    const [de, para] = [vista.pontos[andar.de], vista.pontos[andar.para]];
    animacoes.push(animar(ficha, [{transform: `translate(${de[0] - para[0]}px, ${
      de[1] - para[1]}px)`}, {transform: 'translate(0px, 0px)'}]));
  }
  if (resposta.estado.relatorio && !anterior.estado.relatorio) {
    [...vista.elemento.querySelectorAll('.f5-item, .f5-veredito')].forEach((item, i) => {
      animacoes.push(animar(item, [{opacity: 0, transform: 'translateY(12px)'},
        {opacity: 1, transform: 'none'}], {delay: i * 240, duration: 300}));
    });
  }
  return Promise.all(animacoes);
}

async function apresentar(resposta) {
  const anterior = vista.resposta;
  const antes = semAnimacao() ? null : lugares();
  vista.resposta = resposta;
  if (resposta.eventos.some((evento) => evento.t === 'cofre')) casca.cofreAberto = true;
  casca.selos = resposta.eventos.some((e) => e.t === 'selo') ? anterior.selos : resposta.selos;
  pintar();
  const atual = vista;
  await Promise.all([antes ? deslizar(antes, anterior, resposta) : null,
    reproduzir(resposta.eventos, {
      cofre: () => {
        const cadeado = atual.elemento.querySelector('.selos .icone');
        if (cadeado) cadeado.className = 'icone icone-cadeado-aberto';
      },
    })]);
  casca.selos = resposta.selos;
  if (vista === atual && antes) recompor();
}

// --- As jogadas ---

function gravarRota() {
  if (!location.hash.startsWith('#/fase/5') || !vista.jogadas) return;
  const consulta = [vista.jogadas.length
    ? `jogadas=${vista.jogadas.map((f) => f.replaceAll(' ', '%20')).join(',')}` : '',
  vista.semMovimento ? 'movimento=0' : ''].filter(Boolean).join('&');
  vista.controles.gravarRota(`#/fase/5${consulta ? `?${consulta}` : ''}`);
}

function jogar(ficha) {
  const atual = vista;
  atual.fila.interromper();
  atual.fila.emFila(async () => {
    const resposta = await enviar(ficha);
    if (vista !== atual) return;
    if (resposta.estado === null) { // a trava voltou (outro progresso foi carregado)
      atual.controles.trocar('#/fase/5');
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

function escolher(campo, valor) {
  vista.escolha[campo] = valor;
  pintar();
}

function ordenarEscolhido() {
  const {algoritmo, criterio} = vista.escolha;
  jogar(`ordenar:${algoritmo}:${criterio ?? ''}`);
}

function pedirReinicio() {
  vista.confirmacao?.fechar();
  vista.confirmacao = perguntarNoRodape(vista.elemento.querySelector('.rodape'), {
    pergunta: 'Reiniciar a Fase 5? A auditoria volta à escolha do lote.', rotulo: 'Reiniciar',
    tecla: 'R', confirmar: () => jogar('reiniciar')});
}

// --- A trava: sem os quatro selos não há pipeline ---

export function telaTrancada(sobretitulo, controles, {aberto = false, mostrador = null,
  texto}) {
  const figura = el('div', {class: 'trava-figura', 'data-entrada': 'visual', role: 'img',
    'aria-label': aberto ? 'Cadeado aberto' : 'Cadeado fechado'},
  svg('svg', {class: 'trava-cadeado', viewBox: '2.5 0.5 19 22', width: 323, height: 374,
    'aria-hidden': 'true', focusable: 'false'},
  svg('use', {class: 'svg-icone',
    href: `/static/icones/simbolos.svg#${aberto ? 'cadeado-aberto' : 'cadeado'}`,
    width: 24, height: 24})),
  mostrador);
  return el('main', {class: 'palco tela-trava', 'aria-labelledby': 'manchete'},
    faixa(sobretitulo, controles),
    el('section', {class: 'trava-corpo', 'aria-label': sobretitulo}, figura,
      el('div', {class: 'trava-texto'}, texto)));
}

export const fase5 = {
  // Com os selos, começa e repete as fichas da rota; sem fichas, retoma a auditoria aberta.
  async preparar(rota, estado) {
    if (estado.fase5_motivo) return {trava: estado.fase5_motivo};
    const jogadas = (rota.parametros.get('jogadas') ?? '').split(',').filter(Boolean);
    const andamento = estado.fases['5'];
    const cenario = await carregarCenario('s3');
    if (!jogadas.length && andamento) {
      return {cenario, jogadas: null, respostas: [{...andamento, resultado: null, motivo: '',
        aviso: '', eventos: [], selos: estado.selos, acao: null}]};
    }
    const respostas = [{...await api.fase(5, 'iniciar'), resultado: null, acao: null}];
    for (const ficha of jogadas) respostas.push(await enviar(ficha));
    if (respostas.some((r) => r.eventos.some((e) => e.t === 'cofre'))) {
      atualizarCasca(await api.estado());
    }
    return {cenario, jogadas, respostas};
  },

  desenhar(rota, estado, controles, dados) {
    if (dados.trava) {
      vista = {trava: dados.trava};
      return telaTrancada('Fase 5 · A Auditoria Final', controles, {texto: el('h1',
        {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, dados.trava)});
    }
    const elemento = el('main', {class: 'palco tela-fase tela-f5', 'aria-labelledby': 'manchete'});
    const anima = !rota.semMovimento && !movimentoReduzido() && dados.respostas.length > 1;
    const ultima = dados.respostas.at(-1);
    vista = {elemento, controles, semMovimento: rota.semMovimento, cenario: dados.cenario,
      jogadas: dados.jogadas, resposta: anima ? dados.respostas[0] : ultima,
      depois: anima ? dados.respostas.slice(1) : [], confirmacao: null,
      escolha: {algoritmo: 'merge', criterio: null}, fila: criarFila(elemento)};
    casca.selos = vista.resposta.selos;
    pintar();
    return elemento;
  },

  montar() {
    const atual = vista;
    if (!atual.depois?.length) return;
    atual.fila.emFila(async () => {
      const geracao = atual.fila.geracao();
      await atual.fila.pausa(900);
      for (const resposta of atual.depois) {
        if (vista !== atual || atual.fila.geracao() !== geracao) break;
        await apresentar(resposta);
        if (atual.fila.geracao() === geracao) await atual.fila.pausa(200);
      }
      if (vista !== atual) return;
      atual.resposta = atual.depois.at(-1);
      casca.selos = atual.resposta.selos;
      pintar();
      recompor();
      anunciar(textoDoAnuncio(atual.resposta));
    });
  },

  anuncio() {
    if (vista.trava) return `BLOQUEADO: ${vista.trava}`;
    return vista.depois.length ? '' : textoDoAnuncio(vista.resposta);
  },

  tecla(evento, controles) {
    if (vista.trava) return false;
    const nome = evento.key;
    const letra = nome.length === 1 ? nome.toUpperCase() : '';
    if (vista.confirmacao?.aberta()) {
      if (nome === 'Escape') vista.confirmacao.fechar();
      else if (letra === 'R') vista.confirmacao.confirmado();
      else return letra !== '' && letra !== '?' && letra !== 'P';
      return true;
    }
    if (nome === 'End') {
      vista.fila.interromper();
      return true;
    }
    if (evento.repeat) return false;
    if (letra === 'U') jogar('desfazer');
    else if (letra === 'R') pedirReinicio();
    else return teclaDaEtapa(letra, controles);
    return true;
  },

  sair() {
    vista?.fila?.fechar();
    vista = null;
  },
};

// Cada etapa tem as suas teclas; o que não é dela segue para a casca (P, ?, Esc).
function teclaDaEtapa(letra, controles) {
  const {estado, saidas} = vista.resposta;
  if (estado.etapa === 'LOTE' && /^[1-9]$/.test(letra) && saidas[letra - 1]) {
    jogar(`lote:${saidas[letra - 1].acao.lote}`);
  } else if (estado.etapa === 'ORDENACAO') {
    const algoritmo = ALGORITMOS.find(([, , tecla]) => tecla === letra);
    if (CRITERIOS[letra - 1]) escolher('criterio', CRITERIOS[letra - 1][0]);
    else if (algoritmo) escolher('algoritmo', algoritmo[0]);
    else if (letra === 'O') ordenarEscolhido();
    else return false;
  } else if (estado.etapa === 'CUSTODIA') {
    const tipo = Object.keys(CUSTODIA).find((t) => CUSTODIA[t][1] === letra);
    if (!tipo) return false;
    jogar(tipo.toLowerCase());
  } else if (estado.etapa === 'ROTA' && vista.cenario.vertices.some((v) => v.id === letra)) {
    jogar(letra);
  } else if (estado.etapa === 'ENCERRADA' && letra === 'C') {
    controles.ir('#/cofre');
  } else return false;
  return true;
}
