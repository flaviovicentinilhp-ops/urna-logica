# W1 da interface web: servidor local, API base, arquivos estáticos e a casca. test_cNNN prova o
# critério NNN de .specs/features/interface-web/checks.md. Os servidores sobem com a porta 0 numa
# thread; os testes de portas fixas se pulam se a máquina já as usa.

import contextlib
import http.client
import io
import json
import mimetypes
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import unittest
from unittest import mock

from tests.apoio_cli import pasta_de_trabalho
from tests.apoio_docs import RAIZ
from tests.web.chrome import Chrome, caminho_do_chrome
from urna_logica.interface import cli
from urna_logica.interface.web import servidor as web
from urna_logica.interface.web.api import Api

ESTATICOS = RAIZ / "urna_logica" / "interface" / "web" / "static"
IDENTIDADE = RAIZ / "outputs" / "identidade"
FIXTURES = RAIZ / "tests" / "web" / "fixtures"
# fixture -> rota da API que ela imita
ROTAS_DAS_FIXTURES = {"estado.json": ("GET", "/api/estado")}
CSP = "default-src 'self'; base-uri 'none'; frame-ancestors 'none'"
TIPOS = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml",
         ".txt": "text/plain; charset=utf-8"}
NAMESPACE_SVG = "http://www.w3.org/2000/svg"
TEM_CHROME = unittest.skipUnless(caminho_do_chrome(), "precisa do Chrome sem janela")
SO_NA_PRINCIPAL = unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"),
                                  "roda só na suíte principal")


def nova_ponta():
    # Como o servidor: em POSIX, uma conexão recém-fechada (TIME_WAIT) não conta como ocupada.
    ponta = socket.socket()
    if os.name == "posix":
        ponta.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    return ponta


def porta_livre(porta):
    with nova_ponta() as ponta:
        try:
            ponta.bind(("127.0.0.1", porta))
        except OSError:
            return False
    return True


@contextlib.contextmanager
def porta_presa(porta):
    # Se outro programa já a usa, ela está presa do mesmo jeito.
    with nova_ponta() as ponta:
        try:
            ponta.bind(("127.0.0.1", porta))
            ponta.listen()
        except OSError:
            pass
        yield


@contextlib.contextmanager
def no_ar(api=None):
    servidor = web.abrir(0, api)
    fio = threading.Thread(target=servidor.serve_forever, kwargs={"poll_interval": 0.02},
                           daemon=True)
    fio.start()
    try:
        yield servidor
    finally:
        servidor.shutdown()
        servidor.server_close()
        fio.join(5)


def pedir(porta, metodo, caminho, corpo=None, host=True, cabecalhos=()):
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=10)
    try:
        conexao.putrequest(metodo, caminho, skip_host=True, skip_accept_encoding=True)
        if host is True:
            conexao.putheader("Host", f"127.0.0.1:{porta}")
        elif host:
            conexao.putheader("Host", host)
        for nome, valor in cabecalhos:
            conexao.putheader(nome, valor)
        if corpo is not None:
            conexao.putheader("Content-Length", str(len(corpo)))
        conexao.endheaders(corpo)
        resposta = conexao.getresponse()
        return resposta.status, resposta.headers, resposta.read()
    finally:
        conexao.close()


def comando(*argumentos):
    # cli.principal com o navegador e o laço do servidor trocados por dublês
    escutou, saida, erros = [], io.StringIO(), io.StringIO()

    def laco(servidor, *_):
        escutou.append(servidor.server_address)

    with mock.patch("webbrowser.open") as navegador, \
            mock.patch.object(web.Servidor, "serve_forever", autospec=True, side_effect=laco), \
            contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erros):
        codigo = cli.principal(list(argumentos))
    return codigo, saida.getvalue(), erros.getvalue(), navegador, escutou


def arquivos_estaticos(*sufixos):
    for arquivo in sorted(ESTATICOS.rglob("*")):
        if arquivo.is_file() and (not sufixos or arquivo.suffix in sufixos):
            yield arquivo.relative_to(ESTATICOS).as_posix(), arquivo


def textos_estaticos(*sufixos):
    for nome, arquivo in arquivos_estaticos(*sufixos):
        yield nome, arquivo.read_text(encoding="utf-8")


def sem_comentarios_css(texto):
    return re.sub(r"/\*.*?\*/", "", texto, flags=re.S)


class ApiQueFalhaUmaVez(Api):
    falhou = False

    def tratar(self, metodo, caminho, corpo):
        if not self.falhou:
            self.falhou = True
            raise RuntimeError("defeito simulado na API")
        return super().tratar(metodo, caminho, corpo)


class ApiQueRecusaDepoisDaPrimeira(Api):
    pedidos = 0

    def tratar(self, metodo, caminho, corpo):
        self.pedidos += 1
        if self.pedidos > 1:
            return 400, {"ok": False, "motivo": "campo inválido: politica"}
        return super().tratar(metodo, caminho, corpo)


class TestWebServidor(unittest.TestCase):
    # C1: porta 8765 livre: escuta nela, abre o navegador e escreve o endereço
    def test_c001(self):
        if not porta_livre(8765):
            self.skipTest("a porta 8765 está em uso nesta máquina")
        codigo, saida, _, navegador, escutou = comando()
        self.assertEqual(codigo, 0)
        self.assertEqual(escutou, [("127.0.0.1", 8765)])
        navegador.assert_called_once_with("http://127.0.0.1:8765/")
        self.assertIn("Urna Lógica em http://127.0.0.1:8765/ (Ctrl+C para sair)",
                      saida.splitlines())

    # C2: 8765 presa: a primeira livre de 8766 a 8775
    def test_c002(self):
        if not porta_livre(8766):
            self.skipTest("a porta 8766 está em uso nesta máquina")
        with porta_presa(8765):
            codigo, saida, _, navegador, escutou = comando()
        self.assertEqual(codigo, 0)
        self.assertEqual(escutou, [("127.0.0.1", 8766)])
        self.assertIn("http://127.0.0.1:8766/", saida)
        navegador.assert_called_once_with("http://127.0.0.1:8766/")

    # C4: --porta 9000 livre: só 127.0.0.1:9000
    def test_c004(self):
        if not porta_livre(9000):
            self.skipTest("a porta 9000 está em uso nesta máquina")
        codigo, saida, _, _, escutou = comando("--porta", "9000")
        self.assertEqual((codigo, escutou), (0, [("127.0.0.1", 9000)]))
        self.assertIn("http://127.0.0.1:9000/", saida)

    # C5: --porta 9000 ocupada: avisa, sai com 1 e não tenta outra
    def test_c005(self):
        with porta_presa(9000):
            codigo, saida, erros, navegador, escutou = comando("--porta", "9000")
        self.assertEqual(codigo, 1)
        self.assertEqual((saida + erros).strip(), "porta 9000 ocupada")
        self.assertEqual(escutou, [])
        navegador.assert_not_called()

    # C6: --sem-navegador não chama webbrowser.open
    def test_c006(self):
        codigo, _, _, navegador, escutou = comando("--sem-navegador", "--porta", "0")
        self.assertEqual((codigo, len(escutou)), (0, 1))
        navegador.assert_not_called()

    # C8: Ctrl+C fecha o socket e sai com 0, sem traceback
    @unittest.skipUnless(os.name == "posix", "o sinal de Ctrl+C só se manda assim em POSIX")
    def test_c008(self):
        ambiente = {**os.environ, "PYTHONPATH": str(RAIZ), "PYTHONIOENCODING": "utf-8"}
        with pasta_de_trabalho() as pasta:
            processo = subprocess.Popen(
                [sys.executable, "-m", "urna_logica", "--sem-navegador", "--porta", "0"],
                cwd=pasta, env=ambiente, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8",
                preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
            vigia = threading.Timer(20, processo.kill)
            vigia.start()
            try:
                linha = processo.stdout.readline()
                porta = int(re.search(r"127\.0\.0\.1:(\d+)/", linha).group(1))
                self.assertEqual(pedir(porta, "GET", "/api/estado")[0], 200)
                processo.send_signal(signal.SIGINT)
                _, erros = processo.communicate(timeout=10)
            finally:
                vigia.cancel()
                processo.kill()
                processo.wait()
        self.assertEqual(processo.returncode, 0, erros)
        self.assertNotIn("Traceback", erros)
        with self.assertRaises(ConnectionRefusedError):
            socket.create_connection(("127.0.0.1", porta), timeout=2)

    # C9: ligado só a 127.0.0.1; o IPv4 da máquina fora do loopback recusa
    def test_c009(self):
        with no_ar() as servidor:
            self.assertEqual(servidor.server_address[0], "127.0.0.1")
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sonda:
                try:
                    sonda.connect(("10.255.255.255", 1))  # não envia nada: só escolhe a rota
                except OSError:
                    self.skipTest("máquina sem IPv4 fora do loopback")
                externo = sonda.getsockname()[0]
            if externo.startswith("127."):
                self.skipTest("máquina sem IPv4 fora do loopback")
            with self.assertRaises(OSError):
                socket.create_connection((externo, servidor.server_port), timeout=2)

    # C11: CSP e nosniff em toda resposta
    def test_c011(self):
        with no_ar(ApiQueFalhaUmaVez()) as servidor, contextlib.redirect_stderr(io.StringIO()):
            porta = servidor.server_port
            pedidos = [("GET", "/api/estado", True, 500), ("GET", "/", True, 200),
                       ("GET", "/static/css/tokens.css", True, 200),
                       ("GET", "/api/estado", True, 200), ("GET", "/nada", True, 404),
                       ("POST", "/api/estado", True, 405), ("GET", "/", "outro.invalid", 403),
                       ("BREW", "/", True, 405)]
            for metodo, caminho, host, esperado in pedidos:
                with self.subTest(metodo=metodo, caminho=caminho, status=esperado):
                    status, cabecalhos, _ = pedir(porta, metodo, caminho, host=host)
                    self.assertEqual(status, esperado)
                    self.assertEqual(cabecalhos.get_all("Content-Security-Policy"), [CSP])
                    self.assertEqual(cabecalhos.get_all("X-Content-Type-Options"), ["nosniff"])

    # C12: /api/ sem cache, JSON em UTF-8 sem escapar acentos
    def test_c012(self):
        with no_ar() as servidor:
            for caminho in ("/api/estado", "/api/nada"):
                with self.subTest(caminho=caminho):
                    _, cabecalhos, corpo = pedir(servidor.server_port, "GET", caminho)
                    self.assertEqual(cabecalhos["Cache-Control"], "no-store")
                    self.assertEqual(cabecalhos["Content-Type"],
                                     "application/json; charset=utf-8")
                    self.assertNotIn(b"\\u", corpo)
                    json.loads(corpo.decode("utf-8"))
            _, _, corpo = pedir(servidor.server_port, "GET", "/api/estado")
        self.assertIn("Custódia".encode("utf-8"), corpo)

    # C13: GET / devolve static/index.html
    def test_c013(self):
        with no_ar() as servidor:
            status, cabecalhos, corpo = pedir(servidor.server_port, "GET", "/")
        self.assertEqual(status, 200)
        self.assertEqual(cabecalhos["Content-Type"], "text/html; charset=utf-8")
        self.assertEqual(corpo, (ESTATICOS / "index.html").read_bytes())

    # C14: tipo pela tabela fixa, mesmo com mimetypes devolvendo text/plain
    def test_c014(self):
        arquivos = list(arquivos_estaticos())
        self.assertGreaterEqual({a.suffix for _, a in arquivos}, set(TIPOS))
        with mock.patch.object(mimetypes, "guess_type", return_value=("text/plain", None)), \
                no_ar() as servidor:
            for nome, arquivo in arquivos:
                with self.subTest(arquivo=nome):
                    status, cabecalhos, corpo = pedir(servidor.server_port, "GET",
                                                      f"/static/{nome}")
                    self.assertEqual(status, 200)
                    self.assertEqual(cabecalhos["Content-Type"], TIPOS[arquivo.suffix])
                    self.assertEqual(corpo, arquivo.read_bytes())

    # C15: Host diferente de 127.0.0.1:<porta> e localhost:<porta> é 403
    def test_c015(self):
        with no_ar() as servidor:
            porta = servidor.server_port
            recusados = ("outro.invalid:8765", f"outro.invalid:{porta}", "127.0.0.1:9999",
                         "127.0.0.1.outro.invalid:8765", f"127.0.0.1.outro.invalid:{porta}", None)
            for host in recusados:
                for caminho in ("/", "/api/estado"):
                    with self.subTest(host=host, caminho=caminho):
                        status, _, corpo = pedir(porta, "GET", caminho, host=host or False)
                        self.assertEqual(status, 403)
                        self.assertEqual(json.loads(corpo),
                                         {"ok": False, "motivo": "host não permitido"})
            for host in (f"127.0.0.1:{porta}", f"localhost:{porta}"):
                with self.subTest(host=host):
                    self.assertEqual(pedir(porta, "GET", "/", host=host)[0], 200)

    # C16: rota desconhecida, caminho fora de static/ ou pasta é 404, sem listar nada
    def test_c016(self):
        caminhos = ("/static/../dominio/mapa.py", "/static/../servidor.py",
                    "/static/../../../dominio/mapa.py", "/static/%2e%2e/servidor.py",
                    "/static/..%2fservidor.py", "/static/css/", "/api/fase/6/iniciar",
                    "/static/css", "/static/", "/static", "/css/tokens.css", "/api",
                    "/static/css/../../servidor.py", "/static/%5c..%5cservidor.py")
        with no_ar() as servidor:
            for caminho in caminhos:
                with self.subTest(caminho=caminho):
                    status, _, corpo = pedir(servidor.server_port, "GET", caminho)
                    self.assertEqual(status, 404)
                    self.assertEqual(json.loads(corpo),
                                     {"ok": False, "motivo": "não encontrado"})

    # C17: método errado é 405 com Allow; OPTIONS sem Access-Control-*
    def test_c017(self):
        casos = (("POST", "/api/estado"), ("PUT", "/"), ("DELETE", "/"), ("PATCH", "/"),
                 ("OPTIONS", "/api/estado"), ("POST", "/static/css/tokens.css"))
        with no_ar() as servidor:
            for metodo, caminho in casos:
                with self.subTest(metodo=metodo, caminho=caminho):
                    status, cabecalhos, corpo = pedir(servidor.server_port, metodo, caminho)
                    self.assertEqual(status, 405)
                    self.assertEqual(json.loads(corpo),
                                     {"ok": False, "motivo": "método não permitido"})
                    self.assertEqual(cabecalhos["Allow"], "GET")
                    self.assertEqual([nome for nome in cabecalhos.keys()
                                      if nome.lower().startswith("access-control")], [])

    # C18: exceção na Api vira 500 sem traceback no corpo, e o servidor segue
    def test_c018(self):
        erros = io.StringIO()
        with no_ar(ApiQueFalhaUmaVez()) as servidor, contextlib.redirect_stderr(erros):
            primeiro = pedir(servidor.server_port, "GET", "/api/estado")
            segundo = pedir(servidor.server_port, "GET", "/api/estado")
        self.assertEqual(primeiro[0], 500)
        self.assertEqual(json.loads(primeiro[2]), {"ok": False, "motivo": "erro interno"})
        self.assertIn("Traceback", erros.getvalue())
        self.assertIn("defeito simulado na API", erros.getvalue())
        self.assertEqual(segundo[0], 200)

    # C19: o estado de um servidor novo
    def test_c019(self):
        with no_ar() as servidor:
            status, _, corpo = pedir(servidor.server_port, "GET", "/api/estado")
        estado = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual((estado["ok"], estado["motivo"], estado["selos"]), (True, "", []))
        self.assertEqual(estado["nomes_selos"],
                         ["Arquivo", "Custódia", "Rota", "Estados", "Auditoria"])
        self.assertEqual(estado["fases"], {n: None for n in ("1", "2", "3", "4", "5")})

    # C20: nada de fora de 127.0.0.1
    def test_c020(self):
        referencias = (r"""(?:\bsrc|\bhref)\s*=\s*["']?([^"'\s>]+)""",
                       r"""url\(\s*["']?([^"')]+)""", r"""@import\s+(?:url\()?["']([^"']+)""",
                       r"""\b(?:from|import)\s*\(?\s*["']([^"']+)["']""",
                       r"""fetch\(\s*["'`]([^"'`]+)""")
        for nome, texto in textos_estaticos():
            with self.subTest(arquivo=nome):
                for padrao in referencias:
                    for alvo in re.findall(padrao, texto):
                        self.assertNotRegex(alvo, r"(?i)^\s*(?:[a-z][a-z0-9+.-]*:|//)")
                if nome == "icones/LICENSE-lucide.txt":
                    continue
                if nome.endswith(".svg"):
                    texto = texto.replace(NAMESPACE_SVG, "")
                self.assertNotRegex(texto, r"(?i)https?://")
        scripts = "".join(texto for _, texto in textos_estaticos(".js"))
        self.assertIn("namespaceURI", scripts)
        self.assertNotRegex(scripts, r"""createElementNS\(\s*["'`]""")

    # C21: no navegador, só pedidos a 127.0.0.1 e nenhum erro de console ou de CSP
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c021(self):
        with no_ar() as servidor:
            navegador = Chrome()
            try:
                base = f"http://127.0.0.1:{servidor.server_port}/"
                navegador.abrir(f"{base}#/?movimento=0", "abertura")
                navegador.avaliar("new Promise(pronto => setTimeout(pronto, 300))")
                pedidos, erros = navegador.pedidos(), navegador.erros()
            finally:
                navegador.fechar()
        self.assertIn(f"{base}static/js/app.js", pedidos)
        self.assertIn(f"{base}api/estado", pedidos)
        self.assertEqual([url for url in pedidos if not url.startswith(base)], [])
        self.assertEqual(erros, [])

    # C22: no máximo 1 500 000 bytes em static/
    def test_c022(self):
        self.assertLessEqual(sum(a.stat().st_size for _, a in arquivos_estaticos()), 1_500_000)

    # C23: ícones e tokens da identidade byte a byte; ícone novo com a origem num comentário
    def test_c023(self):
        originais = sorted((IDENTIDADE / "icones").iterdir())
        self.assertEqual(len([a for a in originais if a.suffix == ".svg"]), 15)
        pares = [(IDENTIDADE / "tokens.css", ESTATICOS / "css" / "tokens.css")]
        pares += [(a, ESTATICOS / "icones" / a.name) for a in originais]
        for original, copia in pares:
            with self.subTest(arquivo=original.name):
                self.assertEqual(copia.read_bytes(), original.read_bytes())
        nomes = [a.name for a in originais]
        for novo in sorted((ESTATICOS / "icones").glob("*.svg")):
            if novo.name not in nomes:
                with self.subTest(novo=novo.name):
                    self.assertIn("<!--", novo.read_text(encoding="utf-8"))

    # C24: nada embutido, nada de eval nem innerHTML
    def test_c024(self):
        proibidos = (r"(?i)<script(?![^>]*\ssrc=)", r"(?i)<style\b", r"""(?i)\sstyle\s*=\s*["']""",
                     r"""(?i)<[^>]*\son[a-z]+\s*=""", r"""setAttribute\(\s*["'`](?:style|on)""",
                     r"\beval\(", r"new Function\(", r"innerHTML", r"insertAdjacentHTML",
                     r"outerHTML")
        for nome, texto in textos_estaticos(".html", ".svg", ".js", ".css"):
            for padrao in proibidos:
                with self.subTest(arquivo=nome, padrao=padrao):
                    self.assertNotRegex(texto, padrao)

    # C25: só as pilhas de fonte dos tokens
    def test_c025(self):
        self.assertEqual([nome for nome, a in arquivos_estaticos()
                          if a.suffix in (".woff", ".woff2", ".ttf", ".otf", ".eot")], [])
        for nome, texto in textos_estaticos():
            with self.subTest(arquivo=nome):
                self.assertNotRegex(texto, r"@font-face|\bInter\b|\bRoboto\b|Space Grotesk")
        for nome, texto in textos_estaticos(".css"):
            for valor in re.findall(r"font-family\s*:\s*([^;}]+)", sem_comentarios_css(texto)):
                with self.subTest(arquivo=nome, valor=valor):
                    self.assertIn(valor.strip(), ("var(--fonte)", "var(--fonte-mono)", "inherit"))
            for valor in re.findall(r"[\s;{]font\s*:\s*([^;}]+)", sem_comentarios_css(texto)):
                with self.subTest(arquivo=nome, valor=valor):
                    self.assertEqual(valor.strip(), "inherit")

    # C26: o JavaScript não ordena, não escreve recusas nem guarda dados do jogo
    def test_c026(self):
        recusas = ("fechada (requer", "não é a esperada", "nada a desfazer",
                   "pilha temporária cheia", "fase concluída", "falta: selo", "repetido")
        for nome, texto in textos_estaticos(".js"):
            with self.subTest(arquivo=nome):
                self.assertNotIn(".sort(", texto)
                self.assertNotIn(".toSorted(", texto)
                for recusa in recusas:
                    self.assertNotIn(recusa, texto)
                self.assertNotRegex(texto, r"(?i)\b(?:arestas|portas|pistas|registros)\s*[:=]\s*\[")
                self.assertNotRegex(texto, r"VR-\d|\b(?:AUT|SEQ|PAINEL)@")

    # C27: "Lucide" só na licença. As cópias byte a byte dos ícones (C23) trazem a atribuição num
    # comentário do SVG, que nenhuma tela mostra; fora desses comentários, nada.
    def test_c027(self):
        achados = []
        for nome, texto in textos_estaticos():
            if nome == "icones/LICENSE-lucide.txt":
                self.assertIn("Lucide", texto)
                continue
            if nome.startswith("icones/") and nome.endswith(".svg"):
                texto = re.sub(r"<!--.*?-->", "", texto, flags=re.S)
            if "lucide" in texto.lower():
                achados.append(nome)
        self.assertEqual(achados, [])

    # C28: o azul só em regras com a classe .algoritmo
    def test_c028(self):
        usos = 0
        for nome, texto in textos_estaticos(".css"):
            for seletores, corpo in re.findall(r"([^{}]*)\{([^{}]*)\}",
                                               sem_comentarios_css(texto)):
                if "var(--algoritmo" not in corpo:
                    continue
                usos += 1
                for seletor in seletores.split(","):
                    with self.subTest(arquivo=nome, seletor=" ".join(seletor.split())):
                        self.assertRegex(seletor, r"\.algoritmo(?![\w-])")
        self.assertGreater(usos, 0)
        for nome, texto in textos_estaticos(".js", ".html"):
            with self.subTest(arquivo=nome):
                self.assertNotIn("--algoritmo", texto)

    # C29: a abertura no navegador
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c029(self):
        with no_ar() as servidor:
            navegador = Chrome()
            try:
                navegador.abrir(f"http://127.0.0.1:{servidor.server_port}/#/?movimento=0",
                                "abertura")
                tela = navegador.avaliar("""(() => {
                    const texto = (s) => [...document.querySelectorAll(s)]
                        .map((n) => n.innerText.replace(/\\s+/g, ' ').trim());
                    const azuis = ['rgb(0, 102, 204)', 'rgb(0, 74, 153)', 'rgb(179, 205, 239)'];
                    return {
                        tudo: document.querySelector('main').innerText.replace(/\\s+/g, ' '),
                        titulo: texto('h1'), nomes: texto('.selo-nome'),
                        menu: texto('.sumario-nome'), teclas: texto('.sumario-item .tecla'),
                        comandos: texto('.faixa-comandos button'),
                        pontos: document.querySelectorAll('.abertura-selos .selo').length,
                        cheios: document.querySelectorAll('.abertura-selos .selo-ganho').length,
                        cadeado: !!document.querySelector('.abertura-selos .icone-cadeado'),
                        foco: document.activeElement.innerText.split('\\n')[0],
                        azul: [...document.querySelectorAll('*')].filter((n) => {
                            const e = getComputedStyle(n);
                            return azuis.some((cor) => [e.color, e.backgroundColor,
                                e.borderTopColor, e.outlineColor, e.fill, e.stroke].includes(cor));
                        }).length,
                    };
                })()""")
            finally:
                navegador.fechar()
        textos = ("Verídia, 2042 · Comissão Independente de Verificação", "Urna Lógica",
                  "O Enigma da Eleição de Verídia", "0 de 5 selos",
                  "Um selo por fase. O Cofre de Verificação só abre com os cinco.",
                  "Cinco selos. Um cofre. Nenhum palpite.",
                  "Verídia, seus locais, registros e candidatos são fictícios.")
        for texto in textos:
            with self.subTest(texto=texto):
                self.assertIn(texto.lower(), tela["tudo"].lower())
        self.assertEqual(tela["titulo"], ["Urna Lógica"])
        self.assertEqual(tela["nomes"][:5],
                         ["Arquivo", "Custódia", "Rota", "Estados", "Auditoria"])
        self.assertEqual((tela["pontos"], tela["cheios"], tela["cadeado"]), (5, 0, True))
        self.assertEqual(tela["menu"], ["Jogar", "Resolver", "Instruções", "Resultados", "Sair"])
        self.assertEqual(tela["teclas"], ["1", "2", "3", "4", "0"])
        self.assertEqual(tela["comandos"], ["? ajuda", "P projetor"])
        self.assertEqual(tela["foco"], "Jogar")
        self.assertEqual(tela["azul"], 0)

    # C41: erro da API aparece na tela, que continua a mesma
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c041(self):
        with no_ar(ApiQueRecusaDepoisDaPrimeira()) as servidor:
            navegador = Chrome()
            try:
                navegador.abrir(f"http://127.0.0.1:{servidor.server_port}/#/?movimento=0",
                                "abertura")
                navegador.tecla("2")
                navegador.esperar("document.querySelector('.erro-api')")
                tela = navegador.avaliar("""({
                    erro: document.querySelector('.erro-api').innerText,
                    tela: document.querySelector('main.palco').dataset.tela,
                    visivel: getComputedStyle(document.querySelector('main.palco')).opacity,
                    menu: document.querySelectorAll('.sumario-item').length,
                    anuncio: document.getElementById('anuncio').textContent,
                    endereco: location.hash,
                })""")
            finally:
                navegador.fechar()
        self.assertIn("campo inválido: politica", tela["erro"])
        self.assertIn("campo inválido: politica", tela["anuncio"])
        self.assertEqual((tela["tela"], tela["menu"], tela["visivel"]), ("abertura", 5, "1"))
        self.assertEqual(tela["endereco"], "#/?movimento=0")

    # C42: cada fixture é igual à resposta real da rota, menos tempo_ms
    def test_c042(self):
        def sem_tempo(valor):
            if isinstance(valor, dict):
                return {c: sem_tempo(v) for c, v in valor.items() if c != "tempo_ms"}
            return [sem_tempo(v) for v in valor] if isinstance(valor, list) else valor

        fixtures = sorted(FIXTURES.glob("*.json"))
        self.assertEqual([a.name for a in fixtures], sorted(ROTAS_DAS_FIXTURES))
        for fixture in fixtures:
            metodo, rota = ROTAS_DAS_FIXTURES[fixture.name]
            with self.subTest(fixture=fixture.name), no_ar() as servidor:
                status, _, corpo = pedir(servidor.server_port, metodo, rota)
                self.assertEqual(status, 200)
                self.assertEqual(sem_tempo(json.loads(fixture.read_text(encoding="utf-8"))),
                                 sem_tempo(json.loads(corpo)))


if __name__ == "__main__":
    unittest.main()
