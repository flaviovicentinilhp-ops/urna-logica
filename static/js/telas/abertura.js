// Abertura (identidade §9.1): o título, os cinco selos com nome e o menu do RF01.
import {guardaProgresso} from '../api.js';
import {el} from '../dom.js';
import {anunciar, casca, classeDoSelo, controle, faixa, iconeDoCofre, textoDoCofre,
  textoDosSelos, token} from '../palco.js';
import {ASSUNTOS} from '../textos.js';

const MENU = [
  {tecla: '1', nome: 'Jogar', apoio: 'As cinco fases; a quinta abre com quatro selos.',
    rota: '#/jogar'},
  {tecla: '2', nome: 'Resolver', apoio: 'BFS e DFS nos cenários do jogo, passo a passo.',
    rota: '#/resolver'},
  {tecla: '3', nome: 'Instruções', apoio: 'As regras de cada fase e os motivos de recusa.',
    rota: '#/instrucoes/1'},
  {tecla: '4', nome: 'Resultados', apoio: 'Execuções, comparações e o uso de IA.',
    rota: '#/resultados'},
  {tecla: '0', nome: 'Sair', apoio: 'Na versão online, basta fechar a aba.'},
];

function selosComNome() {
  return el('ol', {class: 'selos-nomeados abertura-selos', 'data-entrada': 'visual',
    'aria-label': `Selos: ${casca.selos.length} de 5. ${textoDoCofre()}`},
  casca.nomesSelos.map((nome, posicao) => el('li', {class: 'selo-nomeado'},
    el('span', {class: classeDoSelo(posicao + 1)}),
    el('span', {class: 'selo-nome'}, nome),
    el('span', {class: 'selo-estrutura'}, ASSUNTOS[posicao]))),
  el('li', {class: 'selo-nomeado'},
    el('span', {class: iconeDoCofre(), 'aria-hidden': 'true'}),
    el('span', {class: 'selo-nome'}, 'Cofre'),
    el('span', {class: 'selo-estrutura'}, textoDosSelos())));
}

function sumario(controles) {
  const itens = MENU.map(({tecla, nome, apoio}, posicao) => el('li', {},
    el('button', {class: posicao === 0 ? 'sumario-item botao-principal' : 'sumario-item',
      type: 'button', 'aria-keyshortcuts': tecla, 'data-opcao': tecla, 'data-foco': posicao === 0,
      aoClicar: () => escolher(tecla, controles)},
    el('span', {class: 'sumario-nome'}, nome),
    el('kbd', {class: 'tecla tecla-g'}, tecla),
    el('span', {class: 'sumario-apoio'}, apoio))));
  return el('nav', {class: 'sumario', 'aria-labelledby': 'sumario-titulo',
    'data-entrada': 'visual'},
  el('div', {class: 'sumario-cabeca'},
    el('p', {class: 'sobretitulo', id: 'sumario-titulo'}, 'Menu'),
    el('p', {class: 'sobretitulo', 'aria-hidden': 'true'}, 'Tecla')),
  el('ul', {class: 'sumario-lista'}, itens));
}

function confirmarSaida(controles) {
  const menu = document.querySelector('.sumario');
  const lista = menu.querySelector('.sumario-lista');
  const voltar = () => {
    painel.remove();
    lista.hidden = false;
    menu.querySelector('[data-opcao="0"]').focus();
  };
  const painel = el('div', {class: 'confirmar-saida', role: 'alertdialog',
    'aria-labelledby': 'confirmar-titulo'},
  el('p', {class: 'titulo-painel', id: 'confirmar-titulo'}, 'Para sair, feche a aba.'),
  el('p', {class: 'corpo'}, guardaProgresso
    ? 'Na versão online não há servidor para encerrar. O progresso fica neste navegador.'
    : 'Na versão online não há servidor para encerrar. Este navegador não guarda o progresso.'),
  el('div', {class: 'confirmar-acoes'},
    controle('Voltar', 'Esc', 'Escape', voltar, {principal: true})));
  lista.hidden = true;
  menu.append(painel);
  painel.querySelector('button').focus();
  anunciar('Para sair, basta fechar a aba. Esc volta.');
}

function escolher(tecla, controles) {
  const opcao = MENU.find((item) => item.tecla === tecla);
  if (!opcao) anunciar('opção inválida: escolha 1, 2, 3, 4 ou 0');
  else if (opcao.rota) controles.ir(opcao.rota);
  else confirmarSaida(controles);
}

export const abertura = {
  anuncio: () => `Urna Lógica. ${textoDosSelos()}. ${textoDoCofre()}`,

  desenhar(rota, estado, controles) {
    return el('main', {class: 'palco tela-abertura', 'aria-labelledby': 'titulo-jogo'},
      faixa('Verídia, 2042 · Comissão Independente de Verificação', controles,
        {comSelos: false, comMenu: false}),
      el('section', {class: 'abertura-corpo', 'aria-label': 'Apresentação'},
        el('h1', {class: 't-heroi', id: 'titulo-jogo', 'data-entrada': 'manchete'},
          'Urna Lógica'),
        el('p', {class: 'abertura-subtitulo', 'data-entrada': 'manchete'},
          'O Enigma da Eleição de Verídia'),
        selosComNome(),
        el('p', {class: 'corpo corpo-apoio abertura-selos-frase', 'data-entrada': 'visual'},
          'Um selo por fase. O Cofre de Verificação só abre com os cinco.'),
        el('p', {class: 'manchete abertura-manchete', 'data-entrada': 'manchete'},
          'Cinco selos. Um cofre.', el('br'), 'Nenhum palpite.')),
      sumario(controles),
      el('footer', {class: 'abertura-rodape'},
        el('p', {class: 'nota'}, 'Verídia, seus locais, registros e candidatos são fictícios.')));
  },

  // Os selos ganhos enchem um a um, 0,6 s cada (identidade §9.1).
  montar(elemento) {
    if (elemento.parentElement.classList.contains('sem-movimento')) return;
    elemento.querySelectorAll('.abertura-selos .selo-ganho').forEach((ponto, i) => ponto.animate(
      [{transform: 'scale(0)'}, {transform: 'scale(1)'}], {pseudoElement: '::after',
        duration: 600, delay: i * 600, easing: token('--curva-troca'), fill: 'backwards'}));
  },

  tecla(evento, controles) {
    const confirmacao = document.querySelector('.confirmar-saida');
    if (confirmacao) {
      if (evento.key === 'Escape') {
        confirmacao.querySelector('[aria-keyshortcuts="Escape"]').click();
        return true;
      }
      return /^\d$/.test(evento.key);
    }
    if (!/^\d$/.test(evento.key)) return false;
    escolher(evento.key, controles);
    return true;
  },
};
