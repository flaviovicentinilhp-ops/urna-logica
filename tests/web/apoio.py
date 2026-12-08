# Apoio dos testes de navegador e de API da interface web: pedidos JSON, uma Api que anota o que
# recebe e um Chrome sem janela compartilhado pela classe de teste.

import json
import unittest

from tests.test_web_servidor import pedir
from tests.web.chrome import Chrome
from urna_logica.interface.web.api import Api

# A tela terminou de carregar, de pedir e de animar.
PARADA = "document.querySelector('main.palco[data-pronta]:not([data-ocupado])')"


def pedir_json(porta, metodo, caminho, dados=None, corpo=None, cabecalhos=None):
    if corpo is None and dados is not None:
        corpo = json.dumps(dados).encode("utf-8")
    if cabecalhos is None:
        cabecalhos = [] if corpo is None else [("Content-Type", "application/json")]
    status, _, resposta = pedir(porta, metodo, caminho, corpo, cabecalhos=cabecalhos)
    return status, json.loads(resposta)


class ApiEspia(Api):
    def __init__(self):
        super().__init__()
        self.pedidos = []

    def tratar(self, metodo, caminho, corpo):
        self.pedidos.append((metodo, caminho, corpo))
        return super().tratar(metodo, caminho, corpo)

    def posts(self):
        return [(caminho, corpo) for metodo, caminho, corpo in self.pedidos if metodo == "POST"]


class TesteNoNavegador(unittest.TestCase):
    _chrome = None

    @classmethod
    def tearDownClass(cls):
        if cls._chrome is not None:
            cls._chrome.fechar()
            cls._chrome = None

    def navegador(self):
        classe = type(self)
        if classe._chrome is None:
            classe._chrome = Chrome()
        return classe._chrome

    def abrir(self, servidor, rota):
        navegador = self.navegador()
        navegador.abrir(f"http://127.0.0.1:{servidor.server_port}/{rota}")
        self.parar()
        return navegador

    def parar(self, prazo=20):
        self.navegador().esperar(PARADA, prazo)

    def tecla(self, tecla):
        self.navegador().tecla(tecla)
        self.parar()

    def clicar(self, seletor):
        navegador = self.navegador()
        x, y = navegador.avaliar(f"""(() => {{
            const caixa = document.querySelector({json.dumps(seletor)}).getBoundingClientRect();
            return [caixa.x + caixa.width / 2, caixa.y + caixa.height / 2];
        }})()""")
        for tipo in ("mousePressed", "mouseReleased"):
            navegador.pagina("Input.dispatchMouseEvent", type=tipo, x=x, y=y, button="left",
                             clickCount=1)
        self.parar()

    def texto(self, seletor):
        return self.navegador().avaliar(
            f"document.querySelector({json.dumps(seletor)})?.textContent.trim() ?? null")

    def textos(self, seletor):
        return self.navegador().avaliar(
            f"[...document.querySelectorAll({json.dumps(seletor)})]"
            ".map((n) => n.textContent.replace(/\\s+/g, ' ').trim())")
