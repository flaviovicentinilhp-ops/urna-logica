// Uma resposta de /api/resolver vista passo a passo. Nada é buscado de novo aqui: o quadro k é o
// que os k primeiros eventos contam, e o último quadro bate com a árvore e as métricas da resposta.

const PASSOS_MAXIMOS = 120; // execuções grandes agrupam eventos por passo (identidade §8.7)

export function criarModelo(resposta) {
  const {eventos, arvore} = resposta;
  const idDaChave = new Map(arvore.map((no) => [JSON.stringify(no.chave), no.id]));
  const grupo = Math.max(1, Math.ceil(eventos.length / PASSOS_MAXIMOS));
  const alvo = eventos.findLast((evento) => evento.t === 'objetivo')?.no ?? null;
  const modelo = {...resposta, idDaChave, grupo, passos: Math.ceil(eventos.length / grupo)};
  modelo.rotaNaArvore = caminhoAte(modelo, alvo); // da raiz ao objetivo
  modelo.nome = resposta.algoritmo === 'bfs' ? 'BFS' : 'DFS';
  return modelo;
}

// Da raiz até o nó, pelos pais: na DFS, é a pilha de chamadas.
export function caminhoAte(modelo, id) {
  const ids = [];
  for (let no = id; no !== null && no !== undefined; no = modelo.arvore[no].pai) ids.unshift(no);
  return ids;
}

// No duplicado, o evento fala do nó já registrado com aquela chave.
export const noDoEvento = (modelo, evento) => (evento.t === 'duplicado'
  ? modelo.idDaChave.get(JSON.stringify(evento.chave)) : evento.no);

export function quadro(modelo, passo) {
  const feitos = Math.min(passo * modelo.grupo, modelo.eventos.length);
  const q = {passo, feitos, descobertos: [], visitados: [], duplicados: [], expandidos: 0,
    passoDe: [], visitado: [], descoberto: [], maiorFila: 0, maiorProfundidade: 0};
  let naFila = 0;
  for (let i = 0; i < feitos; i += 1) {
    const evento = modelo.eventos[i];
    if (evento.t === 'descobrir') {
      q.descobertos.push(evento.no);
      q.descoberto[evento.no] = true;
      q.passoDe[evento.no] = i + 1; // o número do evento em que entrou
      naFila += 1;
      q.maiorFila = Math.max(q.maiorFila, naFila);
    } else if (evento.t === 'visitar') {
      q.visitados.push(evento.no);
      q.visitado[evento.no] = true;
      naFila -= 1;
      q.maiorProfundidade = Math.max(q.maiorProfundidade,
        modelo.arvore[evento.no].profundidade);
    } else if (evento.t === 'expandir') q.expandidos += 1;
    else if (evento.t === 'duplicado') q.duplicados.push(noDoEvento(modelo, evento));
  }
  q.evento = feitos ? modelo.eventos[feitos - 1] : null;
  q.atual = q.evento ? noDoEvento(modelo, q.evento) : null;
  q.proximo = modelo.eventos[feitos] ?? null;
  q.fim = feitos === modelo.eventos.length;
  q.fila = q.descobertos.filter((id) => !q.visitado[id]); // na BFS, a ordem é a da fila
  q.caminho = caminhoAte(modelo, q.atual);
  return q;
}
