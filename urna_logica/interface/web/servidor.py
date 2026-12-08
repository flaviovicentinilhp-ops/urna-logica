"""Servidor local (design §11.4): http.server só em 127.0.0.1, com a API e os arquivos de static/.

Todo pedido passa pela mesma ordem de conferência: Host (403), rota (404), método (405),
Content-Type (415) e JSON (400). Toda resposta leva a CSP e o nosniff.
"""

import json
import os
import socketserver
import sys
import threading
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from urna_logica.interface.web.api import Api

ENDERECO = "127.0.0.1"  # nunca 0.0.0.0: o jogo não fica exposto na rede
PORTAS = range(8765, 8776)  # a 8765 e, se ocupada, as dez seguintes
ESTATICOS = Path(__file__).resolve().parent / "static"
CSP = "default-src 'self'; base-uri 'none'; frame-ancestors 'none'"
# Tabela fixa: o tipo não depende do registro do sistema (no Windows ele pode dar text/plain
# para .js, e o navegador recusa o módulo).
TIPOS = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".txt": "text/plain; charset=utf-8",
}
MOTIVOS = {
    403: "host não permitido",
    404: "não encontrado",
    405: "método não permitido",
    415: "envie Content-Type: application/json",
    500: "erro interno",
}
LIMITE_DO_CORPO = 64 * 1024  # nenhum pedido do jogo chega perto disso


class PortaOcupada(Exception):
    """Não há porta para escutar; a mensagem é o texto para o terminal."""


class Servidor(ThreadingHTTPServer):
    # No Windows, SO_REUSEADDR deixaria dois jogos escutarem na mesma porta.
    allow_reuse_address = os.name != "nt"

    def __init__(self, porta, api):
        self.api = api
        super().__init__((ENDERECO, porta), _Pedido)

    def server_bind(self):
        # Sem o getfqdn do HTTPServer, que consulta o DNS e pode demorar segundos.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = ENDERECO, self.server_address[1]

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            super().handle_error(request, client_address)


class _Pedido(BaseHTTPRequestHandler):
    server_version = "UrnaLogica"
    sys_version = ""
    timeout = 30  # o navegador abre conexões a mais e pode não usá-las

    def __getattr__(self, nome):
        # Todo método (GET, POST, PUT, OPTIONS...) passa pela mesma conferência.
        if nome.startswith("do_"):
            return self._atender
        raise AttributeError(nome)

    def _atender(self):
        corpo = self._ler_corpo()  # sempre antes de responder, senão a conexão cai
        try:
            self._responder(corpo)
        except (ConnectionError, TimeoutError):
            raise
        except Exception:
            traceback.print_exc()  # só no terminal
            self._recusar(500)

    def _responder(self, corpo):
        porta = self.server.server_port
        # um pedido HTTP/0.9 não tem cabeçalhos, logo não tem Host
        if self.request_version == "HTTP/0.9" or self.headers.get_all("Host", []) not in (
                [f"127.0.0.1:{porta}"], [f"localhost:{porta}"]):
            return self._recusar(403)
        caminho = self.path.split("?", 1)[0]
        arquivo = None
        if caminho.startswith("/api/"):
            metodo = self.server.api.metodo(caminho)
        else:
            arquivo = _arquivo_estatico(caminho)
            metodo = None if arquivo is None else "GET"
        if metodo is None:
            return self._recusar(404)
        if self.command != metodo:
            return self._recusar(405, permitido=metodo)
        if arquivo is not None:
            return self._enviar(200, TIPOS[arquivo.suffix], arquivo.read_bytes())
        dados = {}
        if metodo == "POST":
            if self.headers.get_content_type() != "application/json":
                return self._recusar(415)
            dados = _objeto_json(corpo)
            if dados is None:
                return self._json(400, {"ok": False, "motivo": "JSON malformado"})
        self._json(*self.server.api.tratar(metodo, caminho, dados))
        if self.server.api.encerrar:
            threading.Thread(target=self.server.shutdown).start()

    def _ler_corpo(self):
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return None
        return self.rfile.read(tamanho) if 0 <= tamanho <= LIMITE_DO_CORPO else None

    def _recusar(self, status, permitido=None):
        self._json(status, {"ok": False, "motivo": MOTIVOS[status]}, permitido)

    def _json(self, status, dados, permitido=None):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self._enviar(status, "application/json; charset=utf-8", corpo, permitido)

    def _enviar(self, status, tipo, corpo, permitido=None):
        if self.request_version == "HTTP/0.9":
            self.request_version = "HTTP/1.0"  # senão a resposta sai sem os cabeçalhos
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        if permitido is not None:
            self.send_header("Allow", permitido)
        if getattr(self, "path", "").startswith("/api/"):
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corpo)

    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        # Os erros do próprio http.server (pedido malformado) também saem em JSON.
        self._json(code, {"ok": False, "motivo": "pedido inválido"})

    def log_message(self, formato, *argumentos):
        pass  # o terminal mostra só o endereço e os erros internos


def _arquivo_estatico(caminho):
    """O arquivo servido em `caminho`, ou None: só "/" e o que está dentro de static/."""
    if caminho == "/":
        return ESTATICOS / "index.html"
    if not caminho.startswith("/static/"):
        return None
    partes = unquote(caminho[len("/static/"):]).split("/")
    if any(parte in ("", ".", "..") or "\\" in parte or "\0" in parte for parte in partes):
        return None
    arquivo = ESTATICOS.joinpath(*partes)
    if arquivo.suffix not in TIPOS or not arquivo.is_file():
        return None
    return arquivo if arquivo.resolve().is_relative_to(ESTATICOS) else None


def _objeto_json(corpo):
    """O objeto JSON em UTF-8 do corpo, ou None."""
    if corpo is None:
        return None
    try:
        dados = json.loads(corpo.decode("utf-8"))
    except (ValueError, RecursionError):
        return None
    return dados if isinstance(dados, dict) else None


def abrir(porta=None, api=None):
    """O servidor já escutando: na porta pedida ou na primeira livre de 8765 a 8775."""
    api = Api() if api is None else api
    for candidata in PORTAS if porta is None else (porta,):
        try:
            return Servidor(candidata, api)
        except OSError:
            pass
    if porta is not None:
        raise PortaOcupada(f"porta {porta} ocupada")
    raise PortaOcupada(f"nenhuma porta livre entre {PORTAS[0]} e {PORTAS[-1]}; use --porta N")


def servir(porta=None, navegador=True):
    """`python3 -m urna_logica`: serve até Ctrl+C ou "Sair". Devolve o código de saída."""
    try:
        servidor = abrir(porta)
    except PortaOcupada as erro:
        print(erro, file=sys.stderr)
        return 1
    endereco = f"http://{ENDERECO}:{servidor.server_port}/"
    try:
        print(f"Urna Lógica em {endereco} (Ctrl+C para sair)", flush=True)
        if navegador:
            webbrowser.open(endereco)
        servidor.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        servidor.server_close()
    return 0
