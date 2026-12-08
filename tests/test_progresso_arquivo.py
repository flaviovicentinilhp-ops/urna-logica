"""T11: o progresso com log, a trava da Fase 5 e o arquivo salvo e carregado (design §9)."""

import io
import json
import os
import re
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from functools import partial
from pathlib import Path
from unittest import mock

from tests.apoio_cli import pasta_de_trabalho, rodar_python
from tests.apoio_fase5 import (ACEITO, auditoria, bloqueado, jogar, mover, progresso_com,
                               transferir)
from urna_logica.dominio import progresso as dominio_progresso
from urna_logica.dominio.fase1 import Fase1
from urna_logica.dominio.fase2 import carregar_custodia
from urna_logica.dominio.fase4 import Fase4
from urna_logica.dominio.mapa import carregar_cenario
from urna_logica.dominio.progresso import Progresso, caminho_progresso
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.interface import cli

NOME_INVALIDO = "nome inválido: use de 1 a 32 letras minúsculas, algarismos ou hífen"
CORROMPIDO = "progresso não carregado: progresso/demo.json está corrompido ("
INSTANTE = datetime(2026, 12, 6, 22, 15, 3)
ENTRADA = {"fase": 2, "acao": "GUARDAR", "resultado": "ACEITO", "instante": "2026-12-06T22:15:03"}


def retrato(progresso):
    return list(progresso.selos), list(progresso.log.iterar())


def documento(**trocas):
    dados = {"versao": 1, "selos": [1, 2, 3, 4], "log": [ENTRADA], **trocas}
    return json.dumps(dados, ensure_ascii=False)


def gravar(texto, nome="demo"):
    """Põe `texto` em progresso/<nome>.json, na pasta atual."""
    caminho = Path("progresso") / f"{nome}.json"
    caminho.parent.mkdir(exist_ok=True)
    caminho.write_text(texto, encoding="utf-8")
    return caminho


class TestProgressoArquivo(unittest.TestCase):
    # C418: um progresso novo não tem nada
    def test_c418(self):
        progresso = Progresso()
        self.assertEqual(progresso.selos, [])
        self.assertIs(progresso.fase5_liberada(), False)
        self.assertIs(progresso.cofre_aberto(), False)
        self.assertIsInstance(progresso.log, ListaDupla)
        self.assertEqual(progresso.log.tamanho(), 0)

    # C419: a Fase 5 libera com os selos 1 a 4; sem eles, diz o que falta
    def test_c419(self):
        casos = (((), "faltam: selos 1, 2, 3, 4"), ((1, 2), "faltam: selos 3, 4"),
                 ((1, 2, 3), "falta: selo 4"), ((1, 2, 3, 4), None),
                 ((4, 2, 1, 3), None))
        for selos, motivo in casos:
            with self.subTest(selos=selos):
                progresso = progresso_com(*selos)
                self.assertIs(progresso.fase5_liberada(), motivo is None)
                self.assertEqual(progresso.motivo_da_trava(), motivo)

    # C420: o selo 5 não é concedido sem os selos 1 a 4
    def test_c420(self):
        for selos in ((), (1, 2, 3), (2, 3, 4)):
            with self.subTest(selos=selos):
                progresso = progresso_com(*selos)
                self.assertIs(progresso.conceder(5), False)
                self.assertEqual(progresso.selos, list(selos))
        progresso = progresso_com(1, 2, 3, 4)
        self.assertIs(progresso.conceder(5), True)
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])

    # C421: os nomes dos selos, na ordem de 1 a 5
    def test_c421(self):
        self.assertEqual(tuple(dominio_progresso.NOMES_SELOS),
                         ("Arquivo", "Custódia", "Rota", "Estados", "Auditoria"))

    # C422: toda jogada, desfazer e reinício entra no log, com o instante
    def test_c422(self):
        progresso = Progresso(relogio=lambda: INSTANTE)

        def partida(numero, fase):
            return SessaoManual(fase, progresso, ao_registrar=partial(progresso.registrar, numero))

        def ultima():
            return tuple(progresso.log.ultimo())

        quando = "2026-12-06T22:15:03"
        custodia = partida(2, carregar_custodia())
        custodia.jogar(transferir("ACEITAR"))
        self.assertEqual(ultima(), (2, "ACEITAR", "BLOQUEADO", quando))
        custodia.desfazer()
        self.assertEqual(ultima(), (2, "DESFAZER", "BLOQUEADO", quando))
        arquivo = partida(1, Fase1())
        arquivo.jogar({"tipo": "REEMBARALHAR", "seed": 2027})
        self.assertEqual(ultima(), (1, "REEMBARALHAR 2027", "ACEITO", quando))
        arquivo.jogar({"tipo": "ESCOLHER_CRITERIO", "campos": ["zona", "secao"]})
        self.assertEqual(ultima(), (1, "ESCOLHER_CRITERIO zona,secao", "ACEITO", quando))
        mapa = partida(3, carregar_cenario("s0"))
        for destino in "BDBF":
            mapa.jogar(mover(destino))
        self.assertEqual(ultima(), (3, "MOVER F", "OBJETIVO", quando))
        mapa.reiniciar()
        self.assertEqual(ultima(), (3, "REINICIAR", "ACEITO", quando))
        partida(4, Fase4()).jogar({"tipo": "INSERIR_PROXIMA"})
        self.assertEqual(ultima(), (4, "INSERIR_PROXIMA", "BLOQUEADO", quando))
        final = auditoria("ROTA", ao_registrar=partial(progresso.registrar, 5))
        final.jogar(mover("C"))
        self.assertEqual(ultima(), (5, "MOVER C", "ACEITO", quando))
        self.assertEqual(progresso.log.primeiro().acao, "ACEITAR")
        relogio_real = Progresso()
        relogio_real.registrar(2, {"tipo": "GUARDAR"}, "ACEITO")
        self.assertRegex(relogio_real.log.ultimo().instante,
                         r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$")

    # C423: a Fase 5 chama o gancho uma vez por jogada, desfazer e reinício
    def test_c423(self):
        chamadas = []
        sessao = auditoria(ao_registrar=lambda acao, resultado: chamadas.append((acao, resultado)))
        jogar(sessao, {"tipo": "SELECIONAR", "lote": "Verídia-Centro"})
        self.assertEqual(chamadas, [({"tipo": "SELECIONAR", "lote": "Verídia-Centro"}, "ACEITO")])
        chamadas.clear()
        sessao.jogar(mover("C"))  # fora da etapa
        sessao.desfazer()
        sessao.reiniciar()
        self.assertEqual(chamadas, [(mover("C"), "BLOQUEADO"), ({"tipo": "DESFAZER"}, "BLOQUEADO"),
                                    ({"tipo": "REINICIAR"}, "ACEITO")])
        sessao = auditoria("CUSTODIA", ao_registrar=lambda a, r: chamadas.append((a, r)))
        chamadas.clear()
        jogar(sessao, transferir("GUARDAR"))
        sessao.desfazer()
        self.assertEqual(chamadas, [(transferir("GUARDAR"), "ACEITO"),
                                    ({"tipo": "DESFAZER"}, "ACEITO")])
        chamadas.clear()
        completa = auditoria("ENCERRADA", ao_registrar=lambda a, r: chamadas.append((a, r)))
        self.assertTrue(completa.concluida)
        self.assertEqual(len(chamadas), 20)  # 1 lote, 1 ordenação, 7 da custódia e 11 da rota
        self.assertEqual(chamadas[-1], (mover("F"), "OBJETIVO"))
        self.assertEqual(auditoria("ENCERRADA").estado, completa.estado)

        # e a interface liga as duas sessões ao log do progresso
        progresso = progresso_com(1, 2, 3, 4)
        entrada = io.StringIO("1\n2\naceitar\nvoltar\n0\n")
        with mock.patch("sys.stdin", entrada), redirect_stdout(io.StringIO()):
            cli.modo_texto(progresso=progresso)
        registradas = [(item.fase, item.acao, item.resultado) for item in progresso.log.iterar()]
        self.assertEqual(registradas, [(2, "ACEITAR", "BLOQUEADO")])

    # C424: salvo em demo e carregado noutro processo, com o log e a trava abertos
    @unittest.skipIf(os.environ.get("URNA_SUITE_ANINHADA"), "roda só na suíte principal")
    def test_c424(self):
        progresso = progresso_com(1, 2, 3, 4)
        progresso.registrar(2, transferir("GUARDAR"), "ACEITO")
        progresso.registrar(1, {"tipo": "REEMBARALHAR", "seed": 2027}, "ACEITO")
        with pasta_de_trabalho() as pasta:
            self.assertFalse(Path("progresso").exists())
            progresso.salvar_como("demo")
            texto = Path("progresso/demo.json").read_text(encoding="utf-8")
            dados = json.loads(texto)
            self.assertEqual(list(dados), ["versao", "selos", "log"])
            self.assertEqual((dados["versao"], dados["selos"]), (1, [1, 2, 3, 4]))
            self.assertEqual([entrada["acao"] for entrada in dados["log"]],
                             ["GUARDAR", "REEMBARALHAR 2027"])
            self.assertEqual(list(dados["log"][0]), ["fase", "acao", "resultado", "instante"])
            self.assertEqual(texto, json.dumps(dados, ensure_ascii=False, indent=2) + "\n")
            codigo = ("from urna_logica.dominio.progresso import Progresso\n"
                      "p = Progresso()\n"
                      "p.carregar_como('demo')\n"
                      "print(p.selos, [tuple(e) for e in p.log.iterar()], p.fase5_liberada())\n")
            processo = rodar_python(codigo, pasta=pasta)
            self.assertEqual(processo.returncode, 0, processo.stderr)
            esperado = f"[1, 2, 3, 4] {[tuple(e) for e in progresso.log.iterar()]} True\n"
            self.assertEqual(processo.stdout, esperado)
            outro = progresso_com(2)
            outro.salvar_como("demo")
            self.assertEqual(json.loads(Path("progresso/demo.json").read_text("utf-8"))["selos"],
                             [2])

    # C425: arquivo corrompido ou inexistente é recusado e nada muda
    def test_c425(self):
        sem_chave = json.dumps({"versao": 1, "selos": []})
        a_mais = json.dumps({"versao": 1, "selos": [], "log": [], "extra": 0})
        sem_instante = {k: v for k, v in ENTRADA.items() if k != "instante"}
        casos = {
            "{": "JSON inválido",
            sem_chave: None,
            a_mais: None,
            documento(versao=2): None,
            documento(selos=[1, 6]): None,
            documento(selos=[2, 1]): None,
            documento(selos=[3, 3]): None,
            documento(selos=[5]): None,
            documento(selos="1234"): None,
            documento(log=[sem_instante]): None,
            documento(log=[{**ENTRADA, "resultado": "TALVEZ"}]): None,
            documento(log={}): None,
            "[]": None,
        }
        atual = progresso_com(1, 3)
        atual.registrar(3, mover("B"), "ACEITO")
        antes = retrato(atual)
        with pasta_de_trabalho():
            for texto, motivo in casos.items():
                with self.subTest(texto=texto):
                    gravar(texto)
                    ok, mensagem = atual.carregar_como("demo")
                    self.assertIs(ok, False)
                    self.assertTrue(mensagem.startswith(CORROMPIDO), mensagem)
                    self.assertRegex(mensagem[len(CORROMPIDO):], r"^.+\)$")
                    if motivo:
                        self.assertEqual(mensagem, f"{CORROMPIDO}{motivo})")
                    self.assertEqual(retrato(atual), antes)
            Path("progresso/demo.json").unlink()
            self.assertEqual(atual.carregar_como("demo"),
                             (False, "progresso não carregado: progresso/demo.json não existe"))
            self.assertEqual(retrato(atual), antes)

    # C426: nome fora do padrão não abre nem cria arquivo
    def test_c426(self):
        invalidos = ("../x", "a/b", "Demo", "..", "", "a" * 33, "ação", "demo.json", "x\n")
        atual = progresso_com(1)
        with pasta_de_trabalho():
            gravar(documento(), "x")  # um "../x" ou um "x\n" não pode chegar a ele
            Path("progresso/a").mkdir()
            gravar(documento(), "a/b")
            antes = sorted(str(caminho) for caminho in Path(".").rglob("*"))
            for nome in invalidos:
                with self.subTest(nome=nome):
                    self.assertEqual(caminho_progresso(nome), (False, NOME_INVALIDO))
                    self.assertEqual(atual.carregar_como(nome), (False, NOME_INVALIDO))
                    self.assertEqual(atual.salvar_como(nome), (False, NOME_INVALIDO))
                    self.assertEqual(retrato(atual), ([1], []))
                    self.assertEqual(sorted(str(c) for c in Path(".").rglob("*")), antes)
            for nome in ("demo", "partida-1", "a", "a" * 32):
                with self.subTest(nome=nome):
                    self.assertEqual(caminho_progresso(nome),
                                     (True, Path("progresso") / f"{nome}.json"))
                    self.assertTrue(atual.salvar_como(nome)[0])
                    self.assertTrue(atual.carregar_como(nome)[0])

    # C427: as mensagens de salvar e carregar
    def test_c427(self):
        progresso = progresso_com(1, 2, 3, 4)
        with pasta_de_trabalho():
            self.assertEqual(progresso.salvar_como("demo"),
                             (True, "progresso salvo em progresso/demo.json"))
            self.assertEqual(Progresso().carregar_como("demo"), (
                True, "progresso carregado de progresso/demo.json: selos 1, 2, 3, 4"))
            Progresso().salvar_como("x")
            self.assertEqual(Progresso().carregar_como("x"),
                             (True, "progresso carregado de progresso/x.json: nenhum selo"))
            progresso_com(2).salvar_como("um")
            self.assertEqual(Progresso().carregar_como("um"),
                             (True, "progresso carregado de progresso/um.json: selo 2"))
            self.assertEqual(progresso.salvar(Path("progresso") / "demo.json"),
                             (True, "progresso salvo em progresso/demo.json"))

    # C428: reiniciar nunca tira selo; só carregar outro arquivo troca o conjunto
    def test_c428(self):
        progresso = progresso_com(1, 2, 4)
        mapa = SessaoManual(carregar_cenario("s2"), progresso)
        jogar_s2 = [mover(destino) for destino in "HABDF"]
        for acao in jogar_s2:
            mapa.jogar(acao)
        self.assertEqual(progresso.selos, [1, 2, 3, 4])
        self.assertEqual(mapa.reiniciar(), ACEITO)
        self.assertEqual(progresso.selos, [1, 2, 3, 4])
        for sessao in (SessaoManual(Fase1(), progresso),
                       SessaoManual(carregar_custodia(), progresso),
                       SessaoManual(Fase4(), progresso)):
            sessao.reiniciar()
        final = auditoria("ENCERRADA", progresso=progresso)
        self.assertEqual(final.reiniciar(), ACEITO)
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])
        self.assertEqual(mapa.jogar(mover("Z")), bloqueado("sem conexão"))
        with pasta_de_trabalho():
            progresso_com(1).salvar_como("outro")
            self.assertTrue(progresso.carregar_como("outro")[0])
        self.assertEqual(progresso.selos, [1])


if __name__ == "__main__":
    unittest.main()
