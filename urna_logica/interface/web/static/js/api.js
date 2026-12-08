// O único módulo que fala com o servidor. Toda falha vira ErroDaApi, com o motivo para a tela.

export class ErroDaApi extends Error {
  constructor(motivo) {
    super(motivo);
    this.motivo = motivo;
  }
}

async function pedir(caminho, corpo) {
  const opcoes = corpo === undefined ? {} : {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(corpo),
  };
  let resposta;
  try {
    resposta = await fetch(caminho, opcoes);
  } catch {
    throw new ErroDaApi('Sem resposta do servidor local. Rode python3 -m urna_logica.');
  }
  const dados = await resposta.json().catch(() => null);
  if (!resposta.ok || dados === null) {
    throw new ErroDaApi(dados?.motivo ?? `erro ${resposta.status}`);
  }
  return dados;
}

export const api = {
  estado: () => pedir('/api/estado'),
  sair: () => pedir('/api/sair', {}),
  cenario: (id) => pedir(`/api/cenario/${encodeURIComponent(id)}`),
  fase: (numero, comando, corpo = {}) => pedir(`/api/fase/${numero}/${comando}`, corpo),
  resolver: (corpo) => pedir('/api/resolver', corpo),
  progresso: (operacao, nome) => pedir(`/api/progresso/${operacao}`, {nome}),
  instrucoes: (numero) => pedir(`/api/instrucoes/${numero}`),
  resultados: () => pedir('/api/resultados'),
};
