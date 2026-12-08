// O Cofre de Verificação (identidade §9.8): o cadeado com os cinco selos dentro. Aberto ou fechado,
// e as palavras, vêm da API.
import {el} from '../dom.js';
import {casca, classeDoSelo, movimentoReduzido, recompor, textoDosSelos, token} from '../palco.js';
import {telaTrancada} from './fase5.js';

const SIMBOLOS = '/static/icones/simbolos.svg#';
const FRASE = 'Um selo por fase. O Cofre de Verificação só abre com os cinco.';

let vista = null;

// Os pontos viajam da faixa até o cadeado, a alça sobe e só então a manchete aparece.
async function abrir() {
  const atual = vista;
  const {elemento} = atual;
  const cadeado = elemento.querySelector('.trava-cadeado use');
  const texto = elemento.querySelector('.trava-texto');
  const escala = elemento.getBoundingClientRect().width / elemento.offsetWidth || 1;
  const animar = (alvo, quadros, opcoes) => alvo.animate(quadros, {easing: token('--curva-troca'),
    fill: 'backwards', ...opcoes, duration: atual.pulado ? 0 : opcoes.duration,
    delay: atual.pulado ? 0 : opcoes.delay ?? 0}).finished.catch(() => {});
  elemento.dataset.ocupado = '';
  cadeado.setAttribute('href', `${SIMBOLOS}cadeado`);
  texto.style.visibility = 'hidden';
  const naFaixa = elemento.querySelectorAll('.selos [data-selo]');
  await Promise.all([...elemento.querySelectorAll('.trava-selos .selo')].map((ponto, i) => {
    const de = naFaixa[i].getBoundingClientRect();
    const para = ponto.getBoundingClientRect();
    const dx = (de.left + de.width / 2 - para.left - para.width / 2) / escala;
    const dy = (de.top + de.height / 2 - para.top - para.height / 2) / escala;
    return animar(ponto, [{transform: `translate(${dx}px, ${dy}px) scale(${de.width / para.width})`},
      {transform: 'translate(0px, 0px) scale(1)'}], {duration: 800, delay: i * 160});
  }));
  cadeado.setAttribute('href', `${SIMBOLOS}cadeado-aberto`);
  await animar(cadeado, [{transform: 'translateY(2px)'}, {transform: 'translateY(0px)'}],
    {duration: 500});
  texto.style.visibility = '';
  await animar(texto, [{opacity: 0, transform: 'translateY(24px)'},
    {opacity: 1, transform: 'none'}], {duration: 700});
  delete elemento.dataset.ocupado;
  if (vista === atual) recompor();
}

export const cofre = {
  desenhar(rota, estado, controles) {
    const aberto = estado.cofre_aberto;
    const mostrador = el('div', {class: 'trava-mostrador', 'aria-hidden': 'true'},
      el('span', {class: 'trava-selos'},
        [1, 2, 3, 4, 5].map((numero) => el('span', {class: classeDoSelo(numero)}))),
      el('span', {class: 'trava-contagem'}, textoDosSelos()));
    // aberto: o texto do domínio, dividido nos dois-pontos em manchete e frase de apoio
    const [titulo, ...resto] = aberto ? estado.cofre_texto.split(': ') : [estado.cofre_motivo];
    const entrada = aberto ? {} : {'data-entrada': 'manchete'};
    const elemento = telaTrancada('Cofre de Verificação', controles, {aberto, mostrador, texto: [
      el('h1', {class: 'manchete', id: 'manchete', ...entrada}, titulo),
      el('p', {class: 'lede trava-lede', ...entrada}, aberto ? resto.join(': ') : FRASE)]});
    vista = {elemento, aberto, pulado: false, semMovimento: rota.semMovimento,
      anuncio: aberto ? estado.cofre_texto
        : `Cofre de Verificação fechado: ${estado.cofre_motivo}`};
    return elemento;
  },

  montar() {
    if (vista.aberto && casca.cofreAberto && !vista.semMovimento && !movimentoReduzido()) abrir();
  },

  anuncio: () => vista.anuncio,

  tecla(evento) {
    if (evento.key !== 'End') return false;
    vista.pulado = true;
    vista.elemento.getAnimations({subtree: true}).forEach((animacao) => animacao.finish());
    return true;
  },

  sair() {
    vista = null;
  },
};
