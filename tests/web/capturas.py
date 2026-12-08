"""Refaz as 28 telas de conferência (critério 256), cada uma num servidor novo.

    python3 tests/web/capturas.py [nome ...]

Sem nomes, grava as 28 em .specs/features/interface-web/captures/<nome>.running.png, com o
comando do Chrome da identidade §11. Os progressos são jogados numa pasta temporária
(preparar_capturas.py). Fica fora do jogo: precisa do Chrome instalado.
"""

import os
import struct
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from tests.web.chrome import caminho_do_chrome  # noqa: E402
from tests.web.preparar_capturas import preparar  # noqa: E402
from urna_logica.interface.web import servidor as web  # noqa: E402

CAPTURAS = RAIZ / ".specs" / "features" / "interface-web" / "captures"
JANELA = (1920, 1080)
TENTATIVAS = 3
_AUDITORIA = ("lote:Ver%C3%ADdia-Centro,ordenar:merge:zona.secao.timestamp,guardar,aceitar,"
              "arquivar,aceitar,arquivar,retirar,aceitar,C,E,C,J,I,J,K,L,G,D,F")
# nome da captura -> rota do critério dela (a mesma de checks.md)
ROTAS = {
    "abertura": "#/?movimento=0",
    "fase3-s1-inicial": "#/fase/3?cenario=s1&movimento=0",
    "fase3-s1-bd": "#/fase/3?cenario=s1&jogadas=B,D&movimento=0",
    "fase3-s0-recusa": "#/fase/3?cenario=s0&jogadas=B,F&movimento=0",
    "resolver-s1-bfs": "#/resolver?cenario=s1&algoritmo=bfs&politica=exata&movimento=0",
    "resolver-s1-bfs-passo19":
        "#/resolver?cenario=s1&algoritmo=bfs&politica=exata&passo=19&movimento=0",
    "resolver-s1-lado-a-lado":
        "#/resolver?cenario=s1&algoritmo=bfs,dfs&politica=exata&movimento=0",
    "fase1-inicial": "#/fase/1?movimento=0",
    "fase1-erro-zona":
        "#/fase/1?jogadas=criterio:zona,algoritmo:merge,ordenar,validar&movimento=0",
    "fase1-comparar": "#/fase/1?jogadas=criterio:zona.secao.timestamp,comparar&movimento=0",
    "fase1-sucesso": "#/fase/1?jogadas=criterio:zona.secao.timestamp,algoritmo:merge,"
                     "ordenar,validar&movimento=0",
    "fase2-inicial": "#/fase/2?movimento=0",
    "fase2-armadilha": "#/fase/2?jogadas=guardar,aceitar,guardar,retirar&movimento=0",
    "fase2-vitoria": "#/fase/2?jogadas=guardar,aceitar,arquivar,aceitar,arquivar,retirar,"
                     "aceitar&movimento=0",
    "fase3-s2-inicial": "#/fase/3?cenario=s2&movimento=0",
    "fase3-s2-ja-explorado": "#/fase/3?cenario=s2&jogadas=B,A&movimento=0",
    "fase3-s2-objetivo": "#/fase/3?cenario=s2&jogadas=C,E,G,D,F&movimento=0",
    "fase4-a-inicial": "#/fase/4?movimento=0",
    "fase4-a-resposta": "#/fase/4?jogadas=diferente,qual:2&movimento=0",
    "fase4-b-rl": "#/fase/4?jogadas=parte:b,inserir,inserir,inserir,ll,inserir,inserir,inserir,"
                  "rr,inserir,inserir,inserir,lr,inserir,inserir,inserir,ll&movimento=0",
    "fase5-travada": "#/fase/5?progresso=selos-123&movimento=0",
    "fase5-inicial": "#/fase/5?progresso=selos-1234&movimento=0",
    "fase5-lote-recusado":
        "#/fase/5?progresso=selos-1234&jogadas=lote:Ver%C3%ADdia-Norte&movimento=0",
    "fase5-consistente": f"#/fase/5?progresso=selos-1234&jogadas={_AUDITORIA}&movimento=0",
    "cofre-fechado": "#/cofre?progresso=selos-1234&movimento=0",
    "cofre-aberto": "#/cofre?progresso=cinco-selos&movimento=0",
    "resultados": "#/resultados?movimento=0",
    "instrucoes-3": "#/instrucoes/3?movimento=0",
}


def tamanho_do_png(arquivo):
    """(largura, altura) lidas do cabeçalho IHDR."""
    return struct.unpack(">II", Path(arquivo).read_bytes()[16:24])


def _fotografar(url, arquivo, janela):
    """O comando do Chrome da identidade §11, com um perfil descartável."""
    with tempfile.TemporaryDirectory(prefix="urna-foto-", ignore_cleanup_errors=True) as perfil:
        subprocess.run(
            [caminho_do_chrome(), "--headless=new", "--hide-scrollbars",
             f"--window-size={janela[0]},{janela[1]}", "--virtual-time-budget=8000",
             f"--user-data-dir={perfil}", "--no-first-run", "--disable-background-networking",
             "--disable-component-update", f"--screenshot={arquivo}", url],
            check=True, capture_output=True, timeout=45)


def capturar(rota, arquivo, janela=JANELA):
    """Sobe um servidor novo, fotografa a rota com o Chrome sem janela e derruba o servidor."""
    servidor = web.abrir(0)
    fio = threading.Thread(target=servidor.serve_forever, kwargs={"poll_interval": 0.05},
                           daemon=True)
    fio.start()
    try:
        for tentativa in range(1, TENTATIVAS + 1):
            try:
                _fotografar(f"http://127.0.0.1:{servidor.server_port}/{rota}", arquivo, janela)
                break
            except subprocess.TimeoutExpired:  # o Chrome sem janela às vezes não fecha
                if tentativa == TENTATIVAS:
                    raise
    finally:
        servidor.shutdown()
        servidor.server_close()
        fio.join(5)


def gerar(destino=CAPTURAS, nomes=None, sufixo=".running.png"):
    """Fotografa as rotas pedidas (todas, sem `nomes`) e devolve os arquivos gravados."""
    destino = Path(destino).resolve()
    nomes = list(ROTAS) if not nomes else list(nomes)
    arquivos = {nome: destino / f"{nome}{sufixo}" for nome in nomes}
    anterior = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="urna-capturas-") as pasta:
        preparar(pasta)
        os.chdir(pasta)  # o progresso é relativo à pasta de trabalho
        try:
            with ThreadPoolExecutor(max_workers=4) as turma:
                list(turma.map(lambda nome: capturar(ROTAS[nome], arquivos[nome]), nomes))
        finally:
            os.chdir(anterior)
    return arquivos


if __name__ == "__main__":
    for nome, arquivo in gerar(nomes=sys.argv[1:]).items():
        largura, altura = tamanho_do_png(arquivo)
        print(f"{nome}: {largura}x{altura}")
