// Telas de aviso: endereço desconhecido, servidor sem resposta na abertura e jogo encerrado.
import {el} from '../dom.js';
import {controle, faixa} from '../palco.js';

function aviso(frase, ...resto) {
  return el('main', {class: 'palco tela-fase', 'aria-labelledby': 'manchete'},
    el('section', {class: 'aviso-corpo'},
      el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'}, frase),
      resto));
}

export const desconhecida = {
  desenhar(rota, estado, controles) {
    const tela = aviso(`Endereço desconhecido: ${rota.hash}`,
      el('div', {'data-entrada': 'visual'},
        controle('Voltar ao menu', 'Esc', 'Escape', controles.menu, {principal: true})));
    tela.prepend(faixa('Urna Lógica', controles));
    return tela;
  },
};

export const telaDeFalha = (motivo, controles) => aviso(motivo,
  controle('Tentar de novo', 'Enter', 'Enter', controles.menu, {principal: true}));

export const telaDeEncerrado = () => aviso('Servidor encerrado. Pode fechar esta aba.');
