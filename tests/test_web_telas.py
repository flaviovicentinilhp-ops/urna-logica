# W10 da interface web: as 28 telas de conferência. test_cNNN prova o critério NNN de
# .specs/features/interface-web/checks.md.

import re
import tempfile
import unittest
from pathlib import Path

from tests.apoio_cli import pasta_de_trabalho
from tests.apoio_docs import RAIZ
from tests.test_web_servidor import SO_NA_PRINCIPAL, TEM_CHROME, no_ar
from tests.web.apoio import TesteNoNavegador
from tests.web.capturas import ROTAS, gerar, tamanho_do_png
from tests.web.preparar_capturas import preparar

CHECKS = RAIZ / ".specs" / "features" / "interface-web" / "checks.md"


def rotas_dos_checks():
    """nome da captura -> rota, como as provas 'browser' de checks.md as escrevem."""
    provas = re.findall(r"^Proof: browser - (#\S*) .*captures/([a-z0-9-]+)\.running\.png",
                        CHECKS.read_text(encoding="utf-8"), re.M)
    return {nome: rota for rota, nome in provas}


class TestWebTelas(TesteNoNavegador):
    # C256: as 28 rotas, cada uma num servidor novo, em imagens de 1920 x 1080
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c256(self):
        self.assertEqual(ROTAS, rotas_dos_checks())
        with tempfile.TemporaryDirectory() as destino:
            arquivos = gerar(destino)
            self.assertEqual(len(arquivos), 28)
            for nome, arquivo in arquivos.items():
                with self.subTest(tela=nome):
                    self.assertTrue((Path(destino) / f"{nome}.running.png").is_file())
                    self.assertEqual(tamanho_do_png(arquivo), (1920, 1080))

    # C257: nas 28 rotas, só pedidos a 127.0.0.1 e nenhum erro de console ou de CSP
    @TEM_CHROME
    @SO_NA_PRINCIPAL
    def test_c257(self):
        with pasta_de_trabalho() as pasta:
            preparar(pasta)
            for nome, rota in ROTAS.items():
                with self.subTest(tela=nome), no_ar() as servidor:
                    navegador = self.abrir(servidor, rota)
                    base = f"http://127.0.0.1:{servidor.server_port}/"
                    fora = [url for url in navegador.pedidos()
                            if not url.startswith((base, "data:", "about:"))]
                    self.assertEqual((fora, navegador.erros()), ([], []))


if __name__ == "__main__":
    unittest.main()
