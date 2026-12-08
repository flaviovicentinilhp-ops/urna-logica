// O que as telas das fases 1 e 2 têm em comum: as jogadas em fila (uma de cada vez), a interrupção
// da animação em curso, a confirmação no rodapé e as últimas ações que cabem na coluna lateral.
import {ErroDaApi} from './api.js';
import {el} from './dom.js';
import {anunciar, controle, mostrarErro} from './palco.js';

export function criarFila(elemento) {
  let anterior = Promise.resolve();
  let ocupacao = 0;
  let geracao = 0;
  let aberta = true;
  let acordar = null;
  // Pula para o fim o que está sendo animado (End, uma nova jogada ou a troca de tela).
  const interromper = () => {
    geracao += 1;
    acordar?.();
    for (const animacao of elemento.getAnimations({subtree: true})) {
      // o selo que pulsa não tem fim: fica como está
      if (animacao.effect.getTiming().iterations !== Infinity) animacao.finish();
    }
  };
  return {
    interromper,
    geracao: () => geracao,
    // A tela fica marcada como ocupada até a última jogada da fila terminar.
    emFila(operacao) {
      ocupacao += 1;
      elemento.dataset.ocupado = '';
      anterior = anterior.then(async () => {
        if (aberta) await operacao();
      }).catch((erro) => {
        if (!(erro instanceof ErroDaApi)) console.error(erro);
        if (aberta) mostrarErro(erro.motivo ?? String(erro));
      }).finally(() => {
        ocupacao -= 1;
        if (!ocupacao) delete elemento.dataset.ocupado;
      });
    },
    pausa: (ms) => new Promise((pronto) => {
      const relogio = setTimeout(pronto, ms);
      acordar = () => { clearTimeout(relogio); pronto(); };
    }),
    fechar() {
      aberta = false;
      interromper();
    },
  };
}

// A pergunta toma o rodapé até a resposta; Esc volta ao que estava.
export function perguntarNoRodape(rodape, {pergunta, campo = null, rotulo, tecla, confirmar}) {
  const antes = [...rodape.childNodes];
  const classe = rodape.className;
  const fechar = () => {
    rodape.className = classe;
    rodape.replaceChildren(...antes);
  };
  const confirmado = () => {
    fechar();
    confirmar();
  };
  const painel = el('form', {class: 'confirmacao', role: 'alertdialog', 'aria-label': pergunta},
    el('label', {class: 'rotulo'}, pergunta, campo),
    controle(rotulo, tecla, tecla, confirmado, {principal: true}),
    controle('Voltar', 'Esc', 'Escape', fechar));
  painel.addEventListener('submit', (evento) => {
    evento.preventDefault();
    confirmado();
  });
  campo?.addEventListener('keydown', (evento) => {
    if (evento.key !== 'Escape') return;
    evento.preventDefault();
    fechar();
  });
  rodape.className = 'rodape';
  rodape.replaceChildren(painel);
  // sem campo, o foco vai para "Voltar": só a tecla de novo (ou o clique) confirma
  (campo ?? painel.querySelectorAll('button')[1]).focus();
  campo?.select(); // digitar troca o nome sugerido em vez de grudar nele (T18)
  anunciar(`${pergunta} ${tecla} confirma, Esc volta.`);
  return {fechar, confirmado, aberta: () => painel.isConnected};
}

// As últimas ações encolhem até a coluna lateral não passar por cima do rodapé.
export function caberNaColuna(coluna) {
  const lista = coluna.querySelector('[data-historico]');
  while (lista && lista.children.length > 1 && coluna.scrollHeight > coluna.clientHeight) {
    lista.lastElementChild.remove();
  }
  // nem com uma ação cabe: o bloco sai inteiro, para não cobrir o rodapé
  if (lista && coluna.scrollHeight > coluna.clientHeight) {
    lista.parentElement.remove();
    return 0;
  }
  return lista?.children.length ?? 0;
}
