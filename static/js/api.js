// Versão online: não há servidor. O Python do jogo roda no próprio navegador (Pyodide) e este
// módulo atende as mesmas chamadas, com o mesmo ErroDaApi. Gerado por entrega/montar_online.py.

export class ErroDaApi extends Error {
  constructor(motivo) {
    super(motivo);
    this.motivo = motivo;
  }
}

const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.29.4/full/';
const PACOTE = new URL('../../pacote.json', import.meta.url);
const RAIZ = '/jogo';
const CHAVE = 'urna-logica:progresso';
const SEM_PYTHON = 'O Python não carregou. Verifique a conexão e recarregue a página.';

// Num quadro isolado o localStorage pode lançar erro: o jogo segue, só não guarda.
function noArmazenamento(operacao) {
  try {
    return operacao(window.localStorage);
  } catch {
    return null;
  }
}

export const guardaProgresso = noArmazenamento((armazenamento) => {
  armazenamento.setItem(`${CHAVE}:teste`, '1');
  armazenamento.removeItem(`${CHAVE}:teste`);
  return true;
}) === true;

function incluirScript(endereco) {
  return new Promise((pronto, falha) => {
    const script = document.createElement('script');
    script.src = endereco;
    script.onload = pronto;
    script.onerror = () => {
      script.remove();
      falha(new Error(`não carregou ${endereco}`));
    };
    document.head.append(script);
  });
}

// Baixa o Python, grava os arquivos de pacote.json no sistema de arquivos dele, cria a Api e repõe
// o progresso guardado.
async function iniciarPython() {
  if (!globalThis.loadPyodide) await incluirScript(`${PYODIDE}pyodide.js`);
  const [pyodide, pacote] = await Promise.all([
    globalThis.loadPyodide({indexURL: PYODIDE}),
    fetch(PACOTE).then((resposta) => {
      if (!resposta.ok) throw new Error(`pacote.json: ${resposta.status}`);
      return resposta.json();
    }),
  ]);
  for (const [caminho, texto] of Object.entries(pacote.arquivos)) {
    const destino = `${RAIZ}/${caminho}`;
    pyodide.FS.mkdirTree(destino.slice(0, destino.lastIndexOf('/')));
    pyodide.FS.writeFile(destino, texto);
  }
  pyodide.runPython(`
import importlib, os, sys
os.chdir('${RAIZ}')
sys.path.insert(0, '${RAIZ}')
importlib.invalidate_caches()`);
  const ponte = pyodide.pyimport('ponte_online');
  const guardado = noArmazenamento((armazenamento) => armazenamento.getItem(CHAVE));
  const motivo = guardado ? ponte.restaurar(guardado) : '';
  if (motivo) console.warn(`o progresso guardado não foi reposto: ${motivo}`);
  console.info(`Urna Lógica: Python ${pyodide.runPython('sys.version.split()[0]')} no navegador `
    + `(Pyodide ${pyodide.version})`);
  return ponte;
}

let carga = null;

function python() {
  carga ??= iniciarPython().catch((erro) => {
    carga = null; // "Tentar de novo" recomeça a carga
    console.error(erro);
    throw new ErroDaApi(SEM_PYTHON);
  });
  return carga;
}

function guardar(ponte) {
  if (!guardaProgresso) return;
  try {
    const texto = ponte.instantaneo();
    noArmazenamento((armazenamento) => armazenamento.setItem(CHAVE, texto));
  } catch (erro) {
    console.warn(erro);
  }
}

async function pedir(caminho, corpo) {
  const ponte = await python();
  // devolve a vez ao navegador antes de calcular, como num pedido de rede: a tela pinta
  await new Promise((vez) => setTimeout(vez, 0));
  const metodo = corpo === undefined ? 'GET' : 'POST';
  let resposta;
  try {
    resposta = JSON.parse(ponte.atender(metodo, caminho,
      corpo === undefined ? '' : JSON.stringify(corpo)));
  } catch (erro) {
    console.error(erro);
    throw new ErroDaApi('erro interno');
  }
  if (metodo === 'POST') guardar(ponte);
  const {status, dados} = resposta;
  if (status < 200 || status > 299) throw new ErroDaApi(dados?.motivo ?? `erro ${status}`);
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
