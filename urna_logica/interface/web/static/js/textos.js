// Textos de casca (L20): o que a tela escreve por conta própria, a partir do que a API devolve.

export const FASES = ['O Arquivo Embaralhado', 'A Central de Triagem', 'O Mapa das Seções',
  'O Cofre dos Estados', 'A Auditoria Final'];

export const LEGENDAS = {
  s0: 'S0 · mapa mínimo de teste',
  s1: 'S1 · protótipo do PDF',
  s2: 'S2 · mapa final da Fase 3',
  s3: 'S3 · mapa ampliado da auditoria',
  custodia: 'Custódia · a Fase 2',
};

export const ABERTURA = {
  manchete: 'Reconstrua a rota sem se perder no mapa.',
  lede: 'Há caminhos alternativos, conexões interrompidas e passagens que dependem de pistas já '
    + 'coletadas.',
};

// "A", "A e B", "A, B e C"
export function lista(itens) {
  if (itens.length < 2) return itens.join('');
  return `${itens.slice(0, -1).join(', ')} e ${itens[itens.length - 1]}`;
}

export const entreChaves = (itens) => (itens.length ? `{${itens.join(',')}}` : '∅');

// (3,1,3,0,4) no mapa; (6,[E1 E3],2) na custódia, com a pilha entre colchetes.
export const chaveEscrita = (chave) => `(${chave.map(
  (parte) => (Array.isArray(parte) ? `[${parte.join(' ')}]` : parte)).join(',')})`;

function liberadas(ids) {
  if (!ids.length) return 'nenhuma porta liberada';
  return ids.length === 1 ? `porta ${ids[0]} liberada` : `portas ${lista(ids)} liberadas`;
}

// A chave lida parte por parte (enxerto da B).
export const partesDoEstado = (estado) => [`posição ${estado.pos}`,
  `pistas ${entreChaves(estado.pistas)}`, liberadas(estado.portas), `cadeia ${estado.k}`,
  `energia ${estado.energia}`];

// O que se pratica em cada fase, na ordem dos selos.
export const ASSUNTOS = ['três ordenações', 'fila, pilha e lista', 'grafo com portas',
  'árvore AVL', 'as fases juntas'];

// Ajustes do T18 (docs/jogabilidade/T18.md): o que travou quem jogou sem conhecer o jogo.
export const ESCOLHA_DO_MAPA = 'Abra uma das abas S0, S1 ou S2 para começar a partida. O Selo 3 '
  + 'vem do S2; S0 e S1 são treino.';
export const FALTA_A_PARTE_B = 'Para o selo, faltam as rotações da Parte B: tecla B.';
export const IR_PARA_A_PARTE_B = 'Ir para a Parte B';
export const ABRIR_O_COFRE = 'Abrir o Cofre';

// Onde estão as pistas e o mecanismo, lidos dos locais do cenário que a API devolve.
export function pistasNoMapa(vertices) {
  const onde = vertices.flatMap(({id, pista, mecanismo}) => [pista && `pista ${pista} em ${id}`,
    mecanismo && `mecanismo ${mecanismo} em ${id}`]).filter(Boolean);
  return onde.length ? `No mapa: ${lista(onde)}.` : '';
}

// As teclas de cada fase no navegador (L24): [teclas, o que fazem].
const DESFAZER = [['U'], 'desfaz a última jogada aceita'];
export const TECLAS_DAS_FASES = {
  1: [[['O'], 'ordena com o critério e o algoritmo escolhidos'],
    [['V'], 'pede à auditoria que confira o lote'], [['C'], 'compara os três algoritmos'],
    [['S'], 'reembaralha com uma semente'], DESFAZER,
    [['R'], 'reinicia o arquivo; R de novo confirma']],
  2: [[['A'], 'aceita a frente da fila na custódia'], [['G'], 'guarda a frente na pilha'],
    [['T'], 'retira o topo da pilha'], [['Q'], 'arquiva a frente da fila'], [['H'], 'pede uma dica'],
    DESFAZER, [['R'], 'reinicia a fase; R de novo confirma']],
  3: [[['A–H'], 'move a ficha para o local'], [['↑', '↓', 'Enter'], 'escolhe uma saída e move'],
    DESFAZER, [['R'], 'reinicia o mapa; R de novo confirma']],
  4: [[['A', 'B'], 'abre a Parte A ou a Parte B'], [['S', 'N'], 'Parte A: mesma chave ou diferentes'], [['1', '2'], 'qual estado entra'],
    [['→'], 'vai ao próximo par'], [['I'], 'Parte B: insere a próxima chave'],
    [['1–4'], 'diz a rotação: LL, RR, LR, RL'], DESFAZER,
    [['R'], 'reinicia a fase; R de novo confirma']],
  5: [[['1', '2'], 'escolhe o lote'], [['1–3', 'O'], 'critério e ordenar'],
    [['B', 'M', 'Q'], 'escolhe o algoritmo'], [['A', 'G', 'T', 'Q'], 'custódia, como na Fase 2'],
    [['A–L'], 'rota: vai para o local'], DESFAZER,
    [['R'], 'volta ao lote; R de novo confirma']],
};
