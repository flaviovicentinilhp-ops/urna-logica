// #/jogar: as cinco fases, o Cofre e o progresso em arquivo (RF01; D20). Tudo o que se diz de
// cada item vem da API.
import {api, ErroDaApi} from '../api.js';
import {el} from '../dom.js';
import {anunciar, controle, faixa, mostrarErro} from '../palco.js';
import {perguntarNoRodape} from '../partida.js';
import {FASES} from '../textos.js';

let vista = null;
let pendente = ''; // a mensagem que sobrevive à tela redesenhada depois de carregar

// O selo diz que a fase foi vencida; uma partida aberta, que está em andamento.
function situacao(estado, numero) {
  if (estado.selos.includes(Number(numero))) return 'concluída';
  return estado.fases[numero] ? 'em andamento' : '';
}

function itens(estado, controles) {
  const fases = FASES.map((nome, posicao) => {
    const numero = String(posicao + 1);
    return el('li', {class: 'fases-item', 'data-fase': numero},
      controle(`Fase ${numero} · ${nome}`, numero, numero,
        () => controles.ir(`#/fase/${numero}`)),
      situacao(estado, numero)
        && el('span', {class: 'nota fases-situacao'}, situacao(estado, numero)),
      posicao === 4 && estado.fase5_motivo
        && el('span', {class: 'selos-falta'}, estado.fase5_motivo));
  });
  const outro = (rotulo, tecla, papel, acao) => {
    const item = el('li', {class: 'fases-item'}, controle(rotulo, tecla, tecla, acao));
    item.querySelector('button').dataset.papel = papel;
    return item;
  };
  return [...fases,
    outro('Cofre de Verificação', 'C', 'cofre', () => controles.ir('#/cofre')),
    outro('Salvar progresso', 'S', 'salvar', () => perguntar('salvar')),
    outro('Carregar progresso', 'L', 'carregar', () => perguntar('carregar'))];
}

function mostrar(mensagem) {
  const visual = vista.elemento.querySelector('.jogar-visual');
  visual.querySelector('.jogar-mensagem')?.remove();
  if (!mensagem) return;
  visual.append(el('p', {class: 'jogar-mensagem', role: 'status'}, mensagem));
  anunciar(mensagem);
}

async function confirmar(operacao, nome) {
  const atual = vista;
  atual.elemento.dataset.ocupado = '';
  try {
    const resposta = await api.progresso(operacao, nome);
    if (vista !== atual) return;
    const mensagem = resposta.ok ? resposta.aviso : resposta.motivo;
    if (operacao === 'carregar' && resposta.ok) {
      pendente = mensagem;
      // a tela redesenha com os selos novos; sem o progresso= da rota, que carregaria o antigo
      atual.controles.trocar(atual.semMovimento ? '#/jogar?movimento=0' : '#/jogar');
      return;
    }
    mostrar(mensagem);
  } catch (erro) {
    if (!(erro instanceof ErroDaApi)) throw erro;
    mostrarErro(erro.motivo);
  }
  delete atual.elemento.dataset.ocupado;
}

function perguntar(operacao) {
  mostrar('');
  vista.confirmacao?.fechar();
  const campo = el('input', {class: 'campo', type: 'text', maxlength: 40, autocomplete: 'off',
    spellcheck: 'false', value: vista.nome});
  const verbo = operacao === 'salvar' ? 'Salvar' : 'Carregar';
  vista.confirmacao = perguntarNoRodape(vista.elemento.querySelector('.rodape'), {
    pergunta: `${verbo} progresso. Nome:`, campo, rotulo: verbo, tecla: 'Enter',
    confirmar: () => {
      vista.nome = campo.value;
      confirmar(operacao, campo.value);
    }});
}

export const jogar = {
  desenhar(rota, estado, controles) {
    const elemento = el('main', {class: 'palco tela-fase', 'aria-labelledby': 'manchete'},
      faixa('Jogar', controles),
      el('section', {class: 'lateral lateral-5'},
        el('h1', {class: 'manchete', id: 'manchete', 'data-entrada': 'manchete'},
          'Cada fase vencida dá um selo.'),
        el('p', {class: 'lede provisoria-lede projetor-oculto', 'data-entrada': 'manchete'},
          'As quatro primeiras são livres. A quinta abre com os selos de 1 a 4.')),
      el('section', {class: 'palco-principal palco-7 jogar-visual', 'data-entrada': 'visual'},
        el('ol', {class: 'fases'}, itens(estado, controles))),
      el('footer', {class: 'rodape'},
        controle('Voltar ao menu', 'Esc', 'Escape', controles.menu, {principal: true})));
    vista = {elemento, controles, confirmacao: null, nome: 'partida',
      semMovimento: rota.semMovimento};
    if (pendente) mostrar(pendente);
    pendente = '';
    return elemento;
  },

  tecla(evento, controles) {
    if (vista.confirmacao?.aberta()) {
      if (evento.key === 'Escape') vista.confirmacao.fechar();
      else if (evento.key === 'Enter') return false; // o botão focado responde
      else return false;
      return true;
    }
    const letra = evento.key.length === 1 ? evento.key.toUpperCase() : '';
    if (/^[1-5]$/.test(letra)) controles.ir(`#/fase/${letra}`);
    else if (letra === 'C') controles.ir('#/cofre');
    else if (letra === 'S') perguntar('salvar');
    else if (letra === 'L') perguntar('carregar');
    else return false;
    return true;
  },

  sair() {
    vista = null;
  },
};
