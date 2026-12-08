// A casca: rotas com hash, teclado, troca de tela e erros. Não há regra de jogo no navegador: as
// telas desenham o que a API devolve.
import {api, ErroDaApi} from './api.js';
import {alternarProjetor, anunciar, atualizarCasca, casca, entrarEmCena, mostrarErro,
  movimentoReduzido, recompor, sairDeCena} from './palco.js';
import {lerRota} from './rotas.js';
import {abertura} from './telas/abertura.js';
import {desconhecida, telaDeEncerrado, telaDeFalha} from './telas/avisos.js';
import {fase1} from './telas/fase1.js';
import {fase2} from './telas/fase2.js';
import {fase3} from './telas/fase3.js';
import {fase4} from './telas/fase4.js';
import {cofre} from './telas/cofre.js';
import {fase5} from './telas/fase5.js';
import {jogar} from './telas/jogar.js';
import {instrucoes} from './telas/instrucoes.js';
import {resultados} from './telas/resultados.js';
import {resolver} from './telas/resolver.js';

const TELAS = {abertura, jogar, resolver, instrucoes, resultados, cofre, desconhecida};
const FASES = {1: fase1, 2: fase2, 3: fase3, 4: fase4, 5: fase5};
const telaDaRota = (rota) => (rota.tela === 'fase' ? FASES[rota.numero] : TELAS[rota.tela]);
const quadro = document.getElementById('quadro');
let atual = null; // {rota, tela, elemento}
let ultimoPedido = 0;
let encerrado = false;

const controles = {
  ir,
  gravarRota,
  trocar: (endereco) => {
    history.replaceState(null, '', endereco);
    navegar();
  },
  menu: () => ir('#/'),
  ajuda: () => ir(enderecoDaAjuda()),
  projetor: alternarProjetor,
  encerrar,
};

function ir(endereco) {
  if (location.hash === endereco) navegar();
  else location.hash = endereco; // o evento hashchange chama navegar
}

// A tela que muda sem trocar de rota (uma jogada) grava o endereço que a reproduz.
function gravarRota(endereco) {
  history.replaceState(null, '', endereco);
  if (atual) atual.rota = lerRota(endereco);
}

// ? abre as instruções da fase aberta; no Resolver, as da Fase 3 (identidade §10).
function enderecoDaAjuda() {
  const {tela, numero} = atual?.rota ?? {};
  if (tela === 'fase') return `#/instrucoes/${numero}`;
  return tela === 'resolver' ? '#/instrucoes/3' : '#/instrucoes/1';
}

async function navegar() {
  if (encerrado) return;
  const pedido = ++ultimoPedido; // uma troca mais nova abandona esta
  const rota = lerRota(location.hash);
  const tela = telaDaRota(rota);
  let estado;
  let dados;
  let recusa = '';
  try {
    const progresso = rota.parametros.get('progresso'); // carrega antes de qualquer outra chamada
    if (progresso !== null) recusa = (await api.progresso('carregar', progresso)).motivo;
    estado = await api.estado();
    if (pedido !== ultimoPedido) return;
    atualizarCasca(estado);
    dados = await tela.preparar?.(rota, estado); // o que a tela pede à API antes de aparecer
  } catch (erro) {
    if (!(erro instanceof ErroDaApi)) console.error(erro);
    if (pedido === ultimoPedido) falhar(erro.motivo ?? String(erro));
    return;
  }
  if (pedido !== ultimoPedido) return;
  const parada = rota.semMovimento || movimentoReduzido();
  // a tela anterior sai por inteiro antes de a nova começar a entrar
  if (atual && !parada && !atual.rota.semMovimento) await sairDeCena(atual.elemento);
  if (pedido !== ultimoPedido) return;
  mostrar(rota, tela, estado, !parada, dados);
  if (recusa) mostrarErro(recusa);
}

function mostrar(rota, tela, estado, animar, dados) {
  atual?.tela.sair?.();
  const elemento = tela.desenhar(rota, estado, controles, dados);
  elemento.dataset.tela = rota.tela;
  elemento.tabIndex = -1;
  elemento.classList.toggle('projetor', casca.projetor);
  quadro.classList.toggle('sem-movimento', !animar);
  quadro.replaceChildren(elemento);
  atual = {rota, tela, elemento};
  (elemento.querySelector('[data-foco]') ?? elemento).focus({preventScroll: true});
  anunciar(tela.anuncio?.() ?? elemento.querySelector('h1').textContent);
  // depois da entrada, se nada mais se mexe, o quadro é redesenhado (identidade §8.5)
  if (animar) {
    entrarEmCena(elemento).then(() => {
      const mexendo = elemento.getAnimations({subtree: true})
        .some((animacao) => animacao.playState === 'running');
      if (atual?.elemento === elemento && !mexendo) recompor();
    });
  }
  tela.montar?.(elemento);
  elemento.dataset.pronta = rota.tela;
}

function falhar(motivo) {
  if (!atual) {
    const elemento = telaDeFalha(motivo, controles);
    quadro.replaceChildren(elemento);
    elemento.querySelector('button').focus(); // Enter tenta de novo
    elemento.dataset.pronta = 'falha';
    anunciar(motivo);
    return;
  }
  atual.elemento.getAnimations().forEach((animacao) => animacao.cancel());
  // o endereço volta ao da tela que continua desenhada
  history.replaceState(null, '', atual.rota.hash);
  mostrarErro(motivo);
}

async function encerrar() {
  try {
    await api.sair();
  } catch (erro) {
    mostrarErro(erro.motivo);
    return;
  }
  encerrado = true;
  const elemento = telaDeEncerrado();
  quadro.replaceChildren(elemento);
  elemento.dataset.pronta = 'encerrado';
  anunciar(elemento.querySelector('h1').textContent);
}

document.addEventListener('keydown', (evento) => {
  // "?" pode vir com AltGr (no Windows, Ctrl+Alt); o resto com modificador é do navegador
  const doNavegador = evento.metaKey
    || ((evento.ctrlKey || evento.altKey) && evento.key !== '?');
  if (encerrado || !atual || doNavegador) return;
  if (evento.target.closest?.('input, textarea, select')) return; // num campo, só escreve
  if (!atual.tela.tecla?.(evento, controles)) {
    if (evento.key === '?') controles.ajuda();
    else if (evento.key === 'p' || evento.key === 'P') controles.projetor();
    else if (evento.key === 'Escape' && atual.rota.tela !== 'abertura') controles.menu();
    else return;
  }
  evento.preventDefault();
});

window.addEventListener('hashchange', navegar);
navegar();
