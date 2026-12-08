// O mapa em SVG nas coordenadas que vêm do cenário (identidade §9.4; AD-010). Aqui só há desenho:
// o que está aberto, visitado ou recusado vem do estado que a API devolve.
import {api} from './api.js';
import {larguraDoTexto, svg} from './dom.js';

const SIMBOLOS = '/static/icones/simbolos.svg#';
export const COR_DO_REQUISITO = {AUT: 'svg-icone-aut', SEQ: 'svg-icone-seq',
  PAINEL: 'svg-icone-painel'};

const guardados = new Map();

export function carregarCenario(id) {
  if (!guardados.has(id)) {
    guardados.set(id, api.cenario(id).then((resposta) => resposta.cenario).catch((erro) => {
      guardados.delete(id);
      throw erro;
    }));
  }
  return guardados.get(id);
}

export const arredondar = (numero) => Math.round(numero * 10) / 10;

export const ligam = ([u, v], a, b) => (u === a && v === b) || (u === b && v === a);

export const pontosDoMapa = (cenario, escala, dx, dy) => Object.fromEntries(cenario.vertices.map(
  (v) => [v.id, [arredondar(v.x * escala + dx), arredondar(v.y * escala + dy)]]));

export const icone = (nome, x, y, {lado = 24, classe = ''} = {}) => svg('use', {
  class: `svg-icone ${classe}`.trim(), href: `${SIMBOLOS}${nome}`, x: arredondar(x),
  y: arredondar(y), width: lado, height: lado});

export const texto = (conteudo, x, y, {classe = 'mapa-nota-forte', ancora = 'start'} = {}) =>
  svg('text', {class: classe, x: arredondar(x), y: arredondar(y), 'text-anchor': ancora,
    'dominant-baseline': 'central'}, conteudo);

export const linhasDoMapa = (cenario, pontos) => cenario.arestas.map(([a, b]) => svg('line', {
  class: 'mapa-aresta', x1: pontos[a][0], y1: pontos[a][1], x2: pontos[b][0], y2: pontos[b][1]}));

// Início, destino, pista e mecanismo: ícone e texto, nunca só a cor.
export function papeis(cenario, vertice) {
  const achados = [];
  if (vertice.id === cenario.inicio) achados.push({icone: 'casa', texto: 'início'});
  if (vertice.id === cenario.destino) achados.push({icone: 'alvo', texto: 'destino'});
  if (vertice.pista) {
    achados.push({icone: 'chave', texto: `pista ${vertice.pista}`,
      cor: COR_DO_REQUISITO[vertice.pista]});
  }
  if (vertice.mecanismo) {
    achados.push({icone: 'engrenagem', texto: `mecanismo ${vertice.mecanismo}`,
      cor: COR_DO_REQUISITO[vertice.mecanismo]});
  }
  return achados;
}

export const larguraDoPapel = (papel) => 30 + larguraDoTexto(papel.texto, 22);

export const desenharPapel = (papel, x, y) => [
  icone(papel.icone, x, y - 12, {classe: papel.cor ?? ''}), texto(papel.texto, x + 30, y)];

// --- Onde pôr um rótulo sem cobrir conexão, local ou outro rótulo ---

export function caixa(x, y, largura, ancora = 'start', altura = 24) {
  const x1 = x - (ancora === 'middle' ? largura / 2 : ancora === 'end' ? largura : 0);
  return {x1, y1: y - altura / 2, x2: x1 + largura, y2: y + altura / 2};
}

export const sobrepoe = (a, b) => a.x1 < b.x2 && b.x1 < a.x2 && a.y1 < b.y2 && b.y1 < a.y2;

function cruza(alvo, [x1, y1], [x2, y2]) {
  const trechos = Math.ceil(Math.hypot(x2 - x1, y2 - y1) / 3);
  for (let i = 0; i <= trechos; i += 1) {
    const x = x1 + ((x2 - x1) * i) / trechos;
    const y = y1 + ((y2 - y1) * i) / trechos;
    if (x > alvo.x1 && x < alvo.x2 && y > alvo.y1 && y < alvo.y2) return true;
  }
  return false;
}

const colisoes = (alvo, ocupadas, segmentos) =>
  ocupadas.filter((outra) => sobrepoe(alvo, outra)).length
  + segmentos.filter(([p, q]) => cruza(alvo, p, q)).length;

// O primeiro candidato livre; sem nenhum, o que menos colide.
export function escolherLugar(candidatos, ocupadas, segmentos = []) {
  let melhor = null;
  for (const candidato of candidatos) {
    const total = colisoes(candidato.caixa, ocupadas, segmentos);
    if (total === 0) return candidato;
    if (!melhor || total < melhor.total) melhor = {...candidato, total};
  }
  return melhor;
}

// A direção de uma conexão na tela, para escolher o lado do rótulo da porta.
export function direcao([x1, y1], [x2, y2]) {
  if (Math.abs(y2 - y1) < 2) return 'deitada';
  if (Math.abs(x2 - x1) < 2) return 'empe';
  return (x2 - x1) * (y2 - y1) < 0 ? 'subindo' : 'descendo';
}
