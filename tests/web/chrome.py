# Chrome sem janela comandado pelo protocolo de depuração em pipe, só com a biblioteca padrão:
# os testes abrem as telas, apertam teclas e leem a rede, o console e o DOM. Sem Chrome (ou fora
# de um sistema POSIX), quem usa deve pular o teste.

import base64
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time

# O Chrome lê os comandos no descritor 3 e responde no 4; este intermediário põe os pipes lá.
_PONTE = ("import fcntl, os, sys\n"
          "r, w = [fcntl.fcntl(int(n), fcntl.F_DUPFD, 10) for n in sys.argv[1:3]]\n"
          "os.dup2(r, 3)\n"
          "os.dup2(w, 4)\n"
          "os.execv(sys.argv[3], sys.argv[3:])\n")
_TECLAS = {"Escape": 27, "Enter": 13, "Tab": 9, " ": 32}


def caminho_do_chrome():
    if os.name != "posix":
        return None
    candidatos = (os.environ.get("URNA_CHROME"),
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  shutil.which("google-chrome"), shutil.which("chromium"),
                  shutil.which("chromium-browser"))
    return next((c for c in candidatos if c and os.path.isfile(c)), None)


class Chrome:
    def __init__(self, largura=1920, altura=1080):
        comandos_r, self._entrada = os.pipe()
        self._saida, eventos_w = os.pipe()
        self._perfil = tempfile.mkdtemp(prefix="urna-chrome-")
        self._processo = subprocess.Popen(
            [sys.executable, "-I", "-c", _PONTE, str(comandos_r), str(eventos_w),
             caminho_do_chrome(), "--headless=new", "--remote-debugging-pipe",
             f"--user-data-dir={self._perfil}", "--no-first-run", "--no-default-browser-check",
             "--disable-background-networking", "--disable-component-update", "--hide-scrollbars",
             "about:blank"],
            pass_fds=(comandos_r, eventos_w), stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        os.close(comandos_r)
        os.close(eventos_w)
        self._sobra = bytearray()
        self._numero = 0
        self._sessao = None
        self.eventos = []
        try:
            alvo = self._pagina_inicial()
            self._sessao = self._chamar("Target.attachToTarget", targetId=alvo,
                                        flatten=True)["sessionId"]
            for dominio in ("Page", "Runtime", "Network", "Log"):
                self.pagina(f"{dominio}.enable")
            self.janela(largura, altura)
            # como a janela em foco do usuário: sem isto o anel de foco não aparece
            self.pagina("Emulation.setFocusEmulationEnabled", enabled=True)
        except BaseException:
            self.fechar()
            raise

    def _pagina_inicial(self):
        for _ in range(100):
            for alvo in self._chamar("Target.getTargets")["targetInfos"]:
                if alvo["type"] == "page":
                    return alvo["targetId"]
            time.sleep(0.05)
        raise RuntimeError("o Chrome não abriu nenhuma página")

    def _ler(self, prazo=20):
        fim = time.monotonic() + prazo
        while 0 not in self._sobra:
            resta = fim - time.monotonic()
            if resta <= 0 or not select.select([self._saida], [], [], resta)[0]:
                raise TimeoutError("o Chrome não respondeu")
            pedaco = os.read(self._saida, 1 << 16)
            if not pedaco:
                raise RuntimeError("o Chrome encerrou")
            self._sobra += pedaco
        fim_da_mensagem = self._sobra.index(0)
        mensagem = bytes(self._sobra[:fim_da_mensagem])
        del self._sobra[:fim_da_mensagem + 1]
        return json.loads(mensagem)

    def _chamar(self, metodo, sessao=None, **parametros):
        self._numero += 1
        mensagem = {"id": self._numero, "method": metodo, "params": parametros}
        if sessao:
            mensagem["sessionId"] = sessao
        dados = json.dumps(mensagem).encode() + b"\0"
        while dados:
            dados = dados[os.write(self._entrada, dados):]
        while True:
            resposta = self._ler()
            if resposta.get("id") == self._numero:
                if "error" in resposta:
                    raise RuntimeError(f"{metodo}: {resposta['error']}")
                return resposta.get("result", {})
            self.eventos.append(resposta)

    def pagina(self, metodo, **parametros):
        return self._chamar(metodo, self._sessao, **parametros)

    def janela(self, largura, altura):
        self.pagina("Emulation.setDeviceMetricsOverride", width=largura, height=altura,
                    deviceScaleFactor=1, mobile=False)

    def emular(self, nome, valor):
        self.pagina("Emulation.setEmulatedMedia", features=[{"name": nome, "value": valor}])

    def avaliar(self, expressao):
        resultado = self.pagina("Runtime.evaluate", expression=expressao, returnByValue=True,
                                awaitPromise=True)
        if "exceptionDetails" in resultado:
            raise RuntimeError(resultado["exceptionDetails"]["exception"].get("description"))
        return resultado["result"].get("value")

    def esperar(self, expressao, prazo=10):
        fim = time.monotonic() + prazo
        while True:
            try:
                valor = self.avaliar(f"!!({expressao})")  # um elemento viraria {}
            except RuntimeError:
                valor = None  # a página ainda está trocando de documento
            if valor:
                return valor
            if time.monotonic() > fim:
                raise TimeoutError(f"não aconteceu: {expressao}")
            time.sleep(0.03)

    def abrir(self, url, tela=None):
        """Carrega o documento do zero e espera a tela ficar pronta."""
        self.pagina("Page.navigate", url="about:blank")
        self.esperar("location.href === 'about:blank'")
        self.eventos.clear()
        self.pagina("Page.navigate", url=url)
        self.esperar_tela(tela)

    def esperar_tela(self, tela=None):
        nome = f'="{tela}"' if tela else ""
        self.esperar(f"document.querySelector('main.palco[data-pronta{nome}]')")

    def tecla(self, tecla):
        imprimivel = len(tecla) == 1 and tecla != " "
        codigo = _TECLAS.get(tecla, ord(tecla.upper()) if len(tecla) == 1 else 0)
        texto = "\r" if tecla == "Enter" else tecla if imprimivel else ""
        dados = {"key": tecla, "windowsVirtualKeyCode": codigo}
        self.pagina("Input.dispatchKeyEvent", type="keyDown" if texto else "rawKeyDown",
                    text=texto, **dados)
        self.pagina("Input.dispatchKeyEvent", type="keyUp", **dados)

    def foto(self):
        return base64.b64decode(self.pagina("Page.captureScreenshot", format="png")["data"])

    def pedidos(self):
        """As URLs pedidas pela página desde o último `abrir`."""
        self.avaliar("0")
        return [e["params"]["request"]["url"] for e in self.eventos
                if e.get("method") == "Network.requestWillBeSent"]

    def erros(self):
        """Erros de console, exceções e violações de CSP desde o último `abrir`."""
        self.avaliar("0")
        achados = []
        for evento in self.eventos:
            metodo, parametros = evento.get("method"), evento.get("params", {})
            if metodo == "Runtime.exceptionThrown":
                achados.append(parametros["exceptionDetails"].get("text"))
            elif metodo == "Runtime.consoleAPICalled" and parametros["type"] in ("error", "assert"):
                achados.append(str(parametros["args"]))
            elif metodo == "Log.entryAdded":
                entrada = parametros["entry"]
                if entrada["level"] == "error" or entrada["source"] in ("security", "violation"):
                    achados.append(entrada["text"])
        return achados

    def fechar(self):
        try:
            self._chamar("Browser.close")
        except (OSError, RuntimeError, TimeoutError):
            pass
        try:
            self._processo.wait(10)
        except subprocess.TimeoutExpired:
            self._processo.kill()
            self._processo.wait()
        for descritor in (self._entrada, self._saida):
            try:
                os.close(descritor)
            except OSError:
                pass
        shutil.rmtree(self._perfil, ignore_errors=True)
