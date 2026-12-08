// A casca comum das telas: o que a API diz da campanha, a faixa com os selos, os botões com o
// atalho, o anúncio para o leitor de tela, a entrada e a saída de cena e o modo projetor.
import {el} from './dom.js';

export const casca = {selos: [], nomesSelos: [], cofreAberto: false, projetor: false};

export function atualizarCasca(estado) {
  casca.selos = estado.selos;
  casca.nomesSelos = estado.nomes_selos;
  casca.cofreAberto = estado.cofre_aberto;
}

export const telaAtual = () => document.querySelector('main.palco');

// A região aria-live fica fora das telas, para o leitor de tela acompanhar as trocas.
export function anunciar(texto) {
  const regiao = document.getElementById('anuncio');
  // um espaço a mais faz o leitor de tela repetir a mesma frase
  regiao.textContent = regiao.textContent === texto ? `${texto} ` : texto;
}

export const textoDosSelos = () => `${casca.selos.length} de 5 selos`;

export const textoDoCofre = () =>
  `O Cofre de Verificação está ${casca.cofreAberto ? 'aberto' : 'fechado'}.`;

export const iconeDoCofre = () =>
  `icone ${casca.cofreAberto ? 'icone-cadeado-aberto' : 'icone-cadeado'}`;

export const classeDoSelo = (numero) =>
  casca.selos.includes(numero) ? 'selo selo-ganho' : 'selo';

const rotuloDosSelos = () => `Selos: ${casca.selos.length} de 5. ${textoDoCofre()}`;

function selosDaFaixa() {
  return el('div', {class: 'selos', role: 'img', 'aria-label': rotuloDosSelos()},
    [1, 2, 3, 4, 5].map((numero) =>
      el('span', {class: classeDoSelo(numero), 'data-selo': numero})),
    el('span', {class: iconeDoCofre(), 'aria-hidden': 'true'}),
    el('span', {class: 'selos-texto'}, textoDosSelos()));
}

function comando(tecla, nome, atalho, acao) {
  return el('button', {class: 'comando', type: 'button', 'aria-keyshortcuts': atalho,
    aoClicar: acao}, el('kbd', {class: 'tecla'}, tecla), nome);
}

export function faixa(sobretitulo, controles,
  {comSelos = true, comMenu = true, comAjuda = true, abas = null} = {}) {
  return el('header', {class: 'faixa'},
    el('p', {class: 'sobretitulo'}, sobretitulo),
    abas && el('div', {class: 'faixa-abas'}, abas),
    el('div', {class: 'faixa-direita'},
      comSelos && selosDaFaixa(),
      el('div', {class: 'faixa-comandos'},
        comMenu && comando('Esc', 'menu', 'Escape', controles.menu),
        comAjuda && comando('?', 'ajuda', '?', controles.ajuda),
        comando('P', 'projetor', 'P', controles.projetor))));
}

// Botão com o atalho escrito ao lado, como "U desfazer" (identidade §5).
export function controle(rotulo, tecla, atalho, acao, {principal = false} = {}) {
  return el('span', {class: 'controle'},
    el('button', {class: principal ? 'botao botao-principal' : 'botao botao-texto',
      type: 'button', 'aria-keyshortcuts': atalho, aoClicar: acao}, rotulo),
    el('kbd', {class: 'tecla'}, tecla));
}

// Movimento (identidade §8): tempos e curvas vêm de tokens.css.
export const movimentoReduzido = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

export const token = (nome) =>
  getComputedStyle(document.documentElement).getPropertyValue(nome).trim();

// Uma entrada orquestrada por tela: manchete, depois o visual e por fim os números.
export function entrarEmCena(tela) {
  const grupos = ['manchete', 'visual', 'numeros']
    .map((grupo) => [...tela.querySelectorAll(`[data-entrada="${grupo}"]`)])
    .filter((elementos) => elementos.length > 0);
  const escalonar = parseFloat(token('--escalonar'));
  const animacoes = grupos.flatMap((elementos, ordem) => elementos.map((elemento) =>
    elemento.animate([{opacity: 0, transform: 'translateY(24px)'},
      {opacity: 1, transform: 'none'}], {duration: 800, delay: ordem * escalonar,
      easing: token('--curva-entra'), fill: 'backwards'})));
  return Promise.all(animacoes.map((animacao) => animacao.finished.catch(() => {})));
}

export function sairDeCena(tela) {
  return tela.animate(
    [{opacity: 1, transform: 'none'}, {opacity: 0, transform: 'translateY(-24px)'}],
    {duration: 300, easing: token('--curva-sai'), fill: 'forwards'}).finished.catch(() => {});
}

// Depois de uma animação o navegador ainda compõe a tela em camadas e o antisserrilhado muda.
// Redesenhar o quadro do zero faz o último quadro sair igual, pixel a pixel, ao sem movimento
// (identidade §8.5). Nada pisca: é tudo no mesmo ciclo.
export function recompor() {
  const quadro = document.getElementById('quadro');
  const focado = document.activeElement;
  quadro.style.display = 'none';
  quadro.getBoundingClientRect(); // força o navegador a aplicar a mudança
  quadro.style.display = '';
  focado?.focus?.({preventScroll: true});
}

export function alternarProjetor() {
  casca.projetor = !casca.projetor;
  telaAtual()?.classList.toggle('projetor', casca.projetor);
  anunciar(casca.projetor ? 'modo projetor ligado' : 'modo projetor desligado');
}

// Um erro da API aparece sobre a última tela desenhada, que continua como estava.
export function mostrarErro(motivo) {
  const tela = telaAtual();
  tela.querySelector('.erro-api')?.remove();
  tela.append(el('div', {class: 'callout erro-api'},
    el('span', {class: 'icone icone-recusa', 'aria-hidden': 'true'}),
    el('p', {class: 'callout-texto'}, motivo)));
  anunciar(motivo);
}

// Evento {"t": "selo", "i": n}: o ponto enche em 0,6 s e a manchete anuncia (identidade §5).
export function ganharSelo(numero) {
  const tela = telaAtual();
  if (!casca.selos.includes(numero)) casca.selos = [...casca.selos, numero];
  tela.querySelector(`.selos [data-selo="${numero}"]`)?.classList.add('selo-ganho');
  tela.querySelector('.selos')?.setAttribute('aria-label', rotuloDosSelos());
  const contador = tela.querySelector('.selos-texto');
  if (contador) contador.textContent = textoDosSelos();
  const frase = `Selo ${numero} recuperado: ${casca.nomesSelos[numero - 1]}`;
  const manchete = tela.querySelector('.manchete');
  if (manchete) manchete.textContent = frase;
  anunciar(frase);
}
