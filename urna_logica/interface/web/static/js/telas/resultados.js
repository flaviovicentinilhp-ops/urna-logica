// Resultados (identidade §9.9): as barras de BFS × DFS na ordem que a API manda, as contagens do
// benchmark e o registro de IA; E mostra as execuções do Resolver e o relatório da Fase 5.
import {api} from '../api.js';
import {el} from '../dom.js';
import {faixa, movimentoReduzido, token} from '../palco.js';

const POLITICAS = {exata: 'exata', dominancia: 'dominância'};
const ENTRADAS = [['aleatoria', 'aleatória'], ['ordenada', 'ordenada'], ['inversa', 'inversa'],
  ['poucos_valores', 'poucos valores']];
const ALGORITMOS = [['bubble', 'Bubble'], ['merge', 'Merge'], ['quick', 'Quick']];
const TAMANHOS = [100, 1000, 2000, 5000];
const POR_PAGINA = 3;

let vista = null;

const milhar = (numero) => String(numero).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
const nomeDaBusca = (nome) => nome.toUpperCase().replace('_ITERATIVA', ' iterativa');
const nomeDoCenario = (nome) => (nome === 'custodia' ? 'custódia' : nome.toUpperCase());
const topo = (titulo, nota, id, ...mais) => el('div', {class: 'g7-topo'},
  el('h2', {class: 'sobretitulo', id}, titulo), el('p', {class: 'nota'}, nota), mais);

function conclusao(linhas) {
  const de = (politica) => linhas.find((linha) => linha.cenario === 'S3'
    && linha.algoritmo === 'bfs' && linha.politica === politica);
  const [poda, exata] = [de('dominancia'), de('exata')];
  const rota = poda.movimentos === exata.movimentos
    ? `acha a mesma rota de ${poda.movimentos} movimentos`
    : `acha uma rota de ${poda.movimentos} movimentos, não de ${exata.movimentos}`;
  return `Na S3, a BFS com dominância expande ${milhar(poda.expandidos)} estados, não `
    + `${milhar(exata.expandidos)}, e ${rota}.`;
}

// A tela nunca reordena: as linhas saem como chegaram.
function barras(linhas) {
  const maior = Math.max(...linhas.map((linha) => linha.expandidos));
  const lista = el('ol', {class: 'g7-barras'}, linhas.map((linha) => {
    const barra = el('span', {class: `g7-barra g7-barra-${linha.politica}`, 'aria-hidden': 'true'});
    barra.style.width = `${(640 * linha.expandidos) / maior}px`;
    return el('li', {class: 'g7-barra-linha'},
      el('span', {class: 'g7-barra-cenario'}, linha.cenario), ' ',
      el('span', {class: 'g7-barra-busca'}, nomeDaBusca(linha.algoritmo)), ' ',
      el('span', {class: 'g7-barra-politica'}, POLITICAS[linha.politica]), ' ',
      el('span', {class: 'g7-barra-trilho'}, barra,
        el('span', {class: 'g7-barra-valor'}, milhar(linha.expandidos))));
  }));
  return [topo('BFS × DFS em S2 e S3', 'estados expandidos, na ordem do Merge Sort do domínio',
    'titulo-barras', botaoDoPainel('execuções')), lista];
}

const botaoDoPainel = (rotulo) => el('button', {class: 'comando g7-painel-troca',
  type: 'button', 'aria-keyshortcuts': 'E', 'data-papel': 'painel', aoClicar: trocarPainel},
el('kbd', {class: 'tecla'}, 'E'), rotulo);

function execucoes({execucoes: feitas, relatorio_final: relatorio}) {
  const mostradas = feitas.slice(0, 7);
  return [topo('Execuções do Resolver', feitas.length
    ? `por expandidos (Merge Sort) · ${mostradas.length} de ${feitas.length}`
    : 'nenhuma ainda: rode uma busca em Resolver', 'titulo-barras',
  botaoDoPainel('barras')),
  feitas.length > 0 && el('table', {class: 'g7-tabela g7-tabela-execucoes'},
    el('thead', {}, el('tr', {}, ['cenário', 'busca', 'visitados', 'expandidos', 'movimentos',
      'tempo (ms)', 'execução'].map((titulo) => el('th', {scope: 'col'}, titulo)))),
    el('tbody', {}, mostradas.map((e) => el('tr', {},
      [nomeDoCenario(e.cenario), `${nomeDaBusca(e.algoritmo)} · ${POLITICAS[e.politica]}`,
        milhar(e.visitados), milhar(e.expandidos), e.comprimento ?? 'sem solução',
        e.tempo_ms.toFixed(2).replace('.', ','), e.numero]
        .map((valor) => el('td', {}, valor)))))),
  topo('Relatório de encerramento', relatorio.aviso
    || `rota ${relatorio.jogador.rota} · ${relatorio.jogador.movimentos} movimentos`,
  'titulo-relatorio'),
  relatorio.itens && el('ul', {class: 'g7-itens'}, relatorio.itens.map(([item, certo, motivo]) =>
    el('li', {}, el('span', {class: `icone ${certo ? 'icone-check' : 'icone-recusa'}`,
      'aria-hidden': 'true'}), `${certo ? '' : '✗ '}${item}${motivo ? `: ${motivo}` : ''}`)))];
}

function contagens({benchmarks, aviso}) {
  const corpo = [topo('Ordenação', 'C comparações · M movimentações', 'titulo-ordenacao')];
  if (!benchmarks) return [...corpo, el('p', {class: 'corpo'}, aviso)];
  const abas = el('div', {class: 'abas abas-fio', role: 'tablist', 'aria-label': 'Entrada'},
    ENTRADAS.map(([id, nome]) => el('button', {class: 'aba', type: 'button', role: 'tab',
      'aria-selected': String(vista.entrada === id), 'data-papel': `entrada-${id}`,
      aoClicar: () => {
        vista.entrada = id;
        pintar();
      }}, nome)));
  const medida = (algoritmo, n, campo) => {
    const linha = benchmarks.linhas.find((l) => l.algoritmo === algoritmo && l.n === n
      && l.entrada === vista.entrada);
    return linha ? milhar(linha[campo]) : '—';
  };
  const tabela = el('table', {class: 'g7-tabela g7-tabela-cm'},
    el('colgroup', {}, ['algoritmo', 'medida', 'n100', 'n1000', 'n2000', 'n5000']
      .map((nome) => el('col', {class: `g7-col-${nome}`}))),
    el('thead', {}, el('tr', {}, el('td', {}), el('td', {}),
      TAMANHOS.map((n) => el('th', {scope: 'col'}, `n = ${milhar(n)}`)))),
    ALGORITMOS.map(([id, nome]) => el('tbody', {}, [['C', 'comparacoes'], ['M', 'movimentacoes']]
      .map(([letra, campo], i) => el('tr', {},
        i === 0 ? el('th', {class: 'g7-algoritmo', scope: 'rowgroup', rowspan: 2}, nome) : null,
        el('th', {class: 'g7-medida', scope: 'row'}, letra),
        TAMANHOS.map((n) => el('td', {}, medida(id, n, campo))))))));
  return [...corpo, abas, tabela];
}

const paginas = () => Math.max(1, Math.ceil(vista.dados.uso_iag.linhas.length / POR_PAGINA));

function mudarPagina(passo) {
  vista.pagina = Math.min(paginas() - 1, Math.max(0, vista.pagina + passo));
  pintar();
}

// Quatro das seis colunas do §14.4; o texto inteiro e as outras duas ficam no arquivo.
function usoDeIa({uso_iag: uso}) {
  const inicio = vista.pagina * POR_PAGINA;
  const linhas = uso.linhas.slice(inicio, inicio + POR_PAGINA);
  const virar = (rotulo, atalho, passo, nome) => el('button', {class: 'comando', type: 'button',
    'aria-label': nome, 'aria-keyshortcuts': atalho, 'data-papel': atalho,
    disabled: passo < 0 ? vista.pagina === 0 : vista.pagina >= paginas() - 1,
    aoClicar: () => mudarPagina(passo)}, el('kbd', {class: 'tecla'}, rotulo));
  const cabeca = topo('Uso de IA generativa', uso.aviso
    || `docs/uso_iag.md · ${linhas[0]?.[0] ?? 0} a ${linhas.at(-1)?.[0] ?? 0} de `
      + `${uso.linhas.length}`, 'titulo-iag',
  el('span', {class: 'g7-paginas'}, virar('←', 'ArrowLeft', -1, 'linhas anteriores'),
    virar('→', 'ArrowRight', 1, 'próximas linhas')));
  if (!uso.linhas.length) return [cabeca];
  const celula = (texto, classe = '') => el('td', {class: classe},
    el('span', {class: 'g7-recorte'}, texto.replaceAll('`', '')));
  return [cabeca, el('table', {class: 'g7-tabela g7-tabela-iag'},
    el('colgroup', {}, ['numero', 'ferramenta', 'objetivo', 'validado']
      .map((nome) => el('col', {class: `g7-col-${nome}`}))),
    el('thead', {}, el('tr', {}, ['#', 'Ferramenta e data', 'Objetivo do prompt',
      'Como foi validado'].map((titulo) => el('th', {scope: 'col'}, titulo)))),
    el('tbody', {}, linhas.map((linha) => el('tr', {}, celula(linha[0], 'g7-numero'), ' ',
      celula(linha[1]), ' ', celula(linha[2]), ' ', celula(linha[5])))))];
}

function trocarPainel() {
  vista.painel = vista.painel === 'barras' ? 'execucoes' : 'barras';
  pintar();
}

function pintar() {
  const {elemento, controles, dados} = vista;
  const focado = elemento.contains(document.activeElement) ? document.activeElement : null;
  elemento.replaceChildren(
    faixa('Resultados', controles),
    el('section', {class: 'lateral lateral-5', 'aria-label': 'Conclusão e políticas de visitados'},
      el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'},
        'A dominância poda sem perder a rota.'),
      el('p', {class: 'lede g7-lede', 'data-entrada': 'manchete'}, conclusao(dados.bfs_dfs)),
      el('section', {class: 'g7-politicas projetor-oculto'},
        el('h2', {class: 'sobretitulo'}, 'Políticas de visitados'),
        el('dl', {class: 'g7-politicas-lista'},
          el('dt', {}, 'exata'), el('dd', {}, 'descarta o estado cuja chave já está na AVL'),
          el('dt', {}, 'dominância'), el('dd', {}, 'descarta o estado se posição, pistas, portas '
            + 'e cadeia já foram vistas com energia igual ou maior')))),
    el('section', {class: 'palco-principal palco-7 g7-barras-bloco', 'data-entrada': 'visual',
      'aria-labelledby': 'titulo-barras'},
    vista.painel === 'barras' ? barras(dados.bfs_dfs) : execucoes(dados)),
    el('section', {class: 'c-1-5 g7-painel', 'data-entrada': 'numeros',
      'aria-labelledby': 'titulo-ordenacao'}, contagens(dados)),
    el('section', {class: 'c-6-12 g7-painel', 'data-entrada': 'numeros',
      'aria-labelledby': 'titulo-iag'}, usoDeIa(dados)));
  if (focado) {
    const novo = elemento.querySelector(`[data-papel="${focado.dataset.papel}"]`);
    (novo && !novo.disabled ? novo : elemento).focus({preventScroll: true});
  }
}

export const resultados = {
  preparar: () => api.resultados(),

  desenhar(rota, estado, controles, dados) {
    const elemento = el('main', {class: 'palco tela-fase tela-g7', 'aria-labelledby': 'manchete'});
    vista = {elemento, controles, dados, painel: 'barras', entrada: 'aleatoria', pagina: 0,
      semMovimento: rota.semMovimento};
    pintar();
    return elemento;
  },

  // As barras crescem do zero até o tamanho já desenhado (FLIP), uma depois da outra.
  montar(elemento) {
    if (vista.semMovimento || movimentoReduzido()) return;
    elemento.querySelectorAll('.g7-barra').forEach((barra, i) => barra.animate(
      [{transform: 'scaleX(0)'}, {transform: 'scaleX(1)'}],
      {duration: 800, delay: 400 + i * 120, easing: token('--curva-troca'), fill: 'backwards'}));
  },

  tecla(evento) {
    if (evento.key === 'e' || evento.key === 'E') trocarPainel();
    else if (evento.key === 'ArrowLeft') mudarPagina(-1);
    else if (evento.key === 'ArrowRight') mudarPagina(1);
    else if (evento.key === 'End') {
      vista.elemento.getAnimations({subtree: true}).forEach((animacao) => animacao.finish());
    } else return false;
    return true;
  },

  sair() {
    vista = null;
  },
};
