// Os controles de passo de uma reprodução (identidade §8.4), os mesmos no Resolver e na Fase 1:
// pausar ou reproduzir, avançar, pular para o fim, a velocidade e o selo de execução.
import {el} from './dom.js';

const VELOCIDADES = [[0.5, '0,5×'], [1, '1×'], [2, '2×'], [4, '4×']];

const icone = (nome) => el('span', {class: `icone icone-${nome}`, 'aria-hidden': 'true'});
const comTecla = (botao, tecla) => el('span', {class: 'controle'}, botao,
  el('kbd', {class: 'tecla'}, tecla));

// `repro` é uma função: a reprodução nasce depois dos botões. Quem chama põe os quatro pedaços
// onde quiser e chama `atualizar(k)` a cada passo.
export function criarControles(passos, repro, {comAjuste = true} = {}) {
  const principal = el('button', {class: 'botao botao-principal', type: 'button',
    'aria-keyshortcuts': 'Space', 'data-papel': 'passo-principal',
    aoClicar: () => repro().alternar()});
  const avancar = el('button', {class: 'botao botao-texto resolver-avancar', type: 'button',
    'aria-keyshortcuts': 'ArrowRight', 'data-papel': 'passo-avancar',
    aoClicar: () => repro().avancar()}, icone('seta'), 'Avançar');
  const pular = el('button', {class: 'botao botao-texto resolver-fim', type: 'button',
    'aria-keyshortcuts': 'End', 'data-papel': 'passo-fim', aoClicar: () => repro().fim()},
  icone('fim'), 'Pular para o fim');
  const velocidades = VELOCIDADES.map(([valor, rotulo]) => el('button', {class: 'opcao',
    type: 'button', 'data-velocidade': valor, 'data-papel': `velocidade-${valor}`,
    aoClicar: () => repro().mudarVelocidade(valor)}, rotulo));
  const velocidade = el('fieldset', {class: 'velocidade'},
    el('legend', {class: 'so-leitor'}, 'Velocidade'),
    el('span', {class: 'velocidade-rotulo', 'aria-hidden': 'true'}, comAjuste && icone('ajuste'),
      'Velocidade'),
    velocidades);
  let rotuloAtual = null;
  return {
    principal: comTecla(principal, 'Espaço'),
    avancar: comTecla(avancar, '→'),
    pular: comTecla(pular, 'End'),
    velocidade,
    atualizar(k) {
      const fim = k >= passos;
      const tocando = repro().tocando();
      const rotulo = tocando ? 'Pausar' : fim ? 'Reproduzir do início' : 'Reproduzir';
      if (rotulo !== rotuloAtual) {
        principal.replaceChildren(icone(tocando ? 'pausar' : 'reproduzir'), rotulo);
        rotuloAtual = rotulo;
      }
      avancar.disabled = fim;
      pular.disabled = fim;
      velocidades.forEach((botao) => botao.setAttribute('aria-pressed',
        String(Number(botao.dataset.velocidade) === repro().velocidade())));
    },
  };
}

// O selo de execução: cheio e pulsando enquanto reproduz, cheio e parado na pausa, vazado no fim.
export function marcarExecucao(selo, fim, tocando) {
  selo.className = `execucao${fim ? ' execucao-final' : tocando ? ' execucao-reproduzindo' : ''}`;
  selo.textContent = `eventos da API · ${fim ? 'resultado final'
    : tocando ? 'reproduzindo' : 'pausado'}`;
}
