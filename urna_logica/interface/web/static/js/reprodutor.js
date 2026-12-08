// Toca os eventos de uma resposta da API, um a um, na ordem (design §11.5). Quem chama desenha o
// último quadro a partir do estado da resposta, nunca do que a animação acumulou.
import {casca, ganharSelo} from './palco.js';

const TRATADORES = {selo: (evento) => ganharSelo(evento.i)};

// No modo projetor a reprodução começa mais devagar (identidade §10).
export const velocidadePadrao = () => (casca.projetor ? 0.75 : 1);

// `tratadores` diz, para cada tipo de evento, como a tela o anima (pode devolver uma promessa).
export async function reproduzir(eventos, tratadores = {}) {
  for (const evento of eventos) {
    const tratar = tratadores[evento.t] ?? TRATADORES[evento.t];
    if (tratar) await tratar(evento);
  }
}

// A reprodução passo a passo de um algoritmo (identidade §8.4): tocar, pausar, avançar, voltar,
// pular para o fim e mudar a velocidade. `mostrar(passo, {anima, parou})` desenha o quadro.
export function criarReproducao({passos, mostrar, intervalo = 800}) {
  let passo = 0;
  let relogio = null;
  let velocidade = 1;
  const tocando = () => relogio !== null;
  const parar = () => {
    clearTimeout(relogio);
    relogio = null;
  };
  const desenhar = (anima) => mostrar(passo, {anima, parou: !tocando()});

  function agendar(atraso = intervalo / (velocidade * velocidadePadrao())) {
    relogio = setTimeout(() => {
      passo += 1;
      if (passo >= passos) parar();
      else agendar();
      desenhar(true);
    }, atraso);
  }

  function ir(destino, anima = false) {
    parar();
    passo = Math.min(passos, Math.max(0, destino));
    desenhar(anima);
  }

  function tocar(atraso) {
    parar();
    const anima = passo === 0 || passo >= passos;
    if (anima) passo = Math.min(1, passos);
    if (passo < passos) agendar(atraso);
    desenhar(anima);
  }

  return {
    ir,
    tocar,
    passo: () => passo,
    tocando,
    velocidade: () => velocidade,
    alternar: () => (tocando() ? ir(passo) : tocar()),
    avancar: () => ir(passo + 1, passo < passos),
    voltar: () => ir(passo - 1),
    fim: () => ir(passos),
    mudarVelocidade(nova) {
      velocidade = nova;
      if (tocando()) {
        parar();
        agendar();
      }
      desenhar(false);
    },
    destruir: parar,
  };
}
