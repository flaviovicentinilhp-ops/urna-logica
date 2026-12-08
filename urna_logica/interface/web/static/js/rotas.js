// A gramática das rotas reproduzíveis: #/<tela>?<parâmetro>=<valor>&...

const TELAS = {'': 'abertura', jogar: 'jogar', resolver: 'resolver', resultados: 'resultados',
  cofre: 'cofre'};
const PARAMETROS = ['movimento', 'progresso', 'cenario', 'algoritmo', 'politica', 'jogadas',
  'passo'];

export function lerRota(endereco) {
  const hash = endereco === '' || endereco === '#' ? '#/' : endereco;
  const [caminho, consulta = ''] = hash.slice(2).split('?');
  const parametros = new URLSearchParams(consulta);
  const rota = {hash, parametros, semMovimento: parametros.get('movimento') === '0'};
  const dentro = hash.startsWith('#/')
    && [...parametros.keys()].every((nome) => PARAMETROS.includes(nome));
  const numerada = caminho.match(/^(fase|instrucoes)\/([1-5])$/);
  if (dentro && numerada) return {...rota, tela: numerada[1], numero: Number(numerada[2])};
  if (dentro && Object.hasOwn(TELAS, caminho)) return {...rota, tela: TELAS[caminho]};
  return {...rota, tela: 'desconhecida'};
}
