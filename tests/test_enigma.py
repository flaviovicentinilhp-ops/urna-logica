"""T06 (S12): o enigma — só a chave composta ou passadas estáveis dão a ordem de auditoria."""

import unittest

from tests.apoio_codigo import texto_do_modulo, textos_proibidos
from tests.apoio_registros import (ORDEM_ORD03, embaralhados, ids, registro)
from tests.test_estrutura import nomes_importados
from urna_logica.algoritmos.ordenacao import Contadores, ordenar, primeiro_erro
from urna_logica.dominio.fase1 import diagnosticar
from urna_logica.dominio.registro import CHAVE_TOTAL, REGRA_AUDITORIA, gerar_registros

COMPOSTA = ("zona", "secao", "timestamp")
PASSADAS = (("timestamp",), ("secao",), ("zona",))
ERRO_DA_ZONA = {"posicao": 5, "antes": "VR-0061", "depois": "VR-0033", "campo": "secao",
                "mensagem": "VR-0061 (02/014) antes de VR-0033 (02/009): seção"}


def ordenado(algoritmo, *criterios, registros=None):
    """Aplica cada critério, um de cada vez, sobre o vetor atual (como a fase faz)."""
    vetor = embaralhados() if registros is None else list(registros)
    for criterio in criterios:
        ordenar(vetor, criterio, algoritmo)
    return vetor


def falha(vetor):
    """Posição do primeiro erro pela regra de auditoria, ou None."""
    return primeiro_erro(vetor, REGRA_AUDITORIA)


class TestEnigma(unittest.TestCase):
    # C187: só a chave composta ou as passadas estáveis resolvem o enigma
    def test_c187(self):
        self.assertEqual(REGRA_AUDITORIA, COMPOSTA)
        vetor = embaralhados()
        contadores = Contadores()
        ordenar(vetor, ("zona",), "merge", contadores)
        self.assertEqual(ids(vetor), [
            "VR-0072", "VR-0052", "VR-0090", "VR-0007", "VR-0026", "VR-0061", "VR-0033",
            "VR-0038", "VR-0014", "VR-0019", "VR-0081", "VR-0045"])
        self.assertEqual((contadores.comparacoes, contadores.movimentacoes), (29, 88))
        self.assertEqual(falha(vetor), 5)
        self.assertEqual(diagnosticar(vetor), ERRO_DA_ZONA)

        estrategias = {  # (algoritmo, critérios em sequência) -> primeiro erro esperado
            ("merge", ("zona",)): 5,
            ("bubble", COMPOSTA): None, ("merge", COMPOSTA): None, ("quick", COMPOSTA): None,
            ("bubble",) + PASSADAS: None, ("merge",) + PASSADAS: None,
            ("quick",) + PASSADAS: 5,
            ("merge", ("secao",)): 1, ("merge", ("timestamp",)): 1,
            ("merge", ("zona", "secao")): 4, ("merge", ("zona", "timestamp")): 1,
            ("merge", ("timestamp", "secao", "zona")): 2,
            ("merge", ("zona",), ("secao",), ("timestamp",)): 2,
        }
        resolveram = []
        for (algoritmo, *criterios), esperado in estrategias.items():
            with self.subTest(algoritmo=algoritmo, criterios=criterios):
                vetor = ordenado(algoritmo, *criterios)
                self.assertEqual(falha(vetor), esperado)
                if falha(vetor) is None:
                    resolveram.append((algoritmo, *criterios))
                    self.assertEqual(ids(vetor), ORDEM_ORD03)
        self.assertEqual(resolveram, [
            ("bubble", COMPOSTA), ("merge", COMPOSTA), ("quick", COMPOSTA),
            ("bubble",) + PASSADAS, ("merge",) + PASSADAS])

    # C188: a mensagem cita os dois registros, os valores até o campo que quebrou e o rótulo
    def test_c188(self):
        casos = (
            ("ordem embaralhada", embaralhados(),
             (1, "zona", "VR-0014 (03) antes de VR-0061 (02): zona")),
            ("merge por zona e seção", ordenado("merge", ("zona", "secao")),
             (4, "timestamp",
              "VR-0026 (02/009/18:30:00) antes de VR-0033 (02/009/17:15:00): horário")),
            ("merge por zona", ordenado("merge", ("zona",)),
             (5, "secao", ERRO_DA_ZONA["mensagem"])),
        )
        for nome, vetor, (posicao, campo, mensagem) in casos:
            with self.subTest(caso=nome):
                erro = diagnosticar(vetor)
                self.assertEqual(erro["posicao"], posicao)
                self.assertEqual(erro["campo"], campo)
                self.assertEqual(erro["mensagem"], mensagem)
                self.assertEqual((erro["antes"], erro["depois"]),
                                 tuple(ids(vetor)[posicao:posicao + 2]))
                self.assertTrue(campo.isascii())
        for nome, vetor in (("ordem de auditoria", ordenado("merge", COMPOSTA)),
                            ("vazio", []), ("um registro", embaralhados()[:1])):
            with self.subTest(sem_erro=nome):
                self.assertIsNone(diagnosticar(vetor))
        with self.subTest(caso="horário em dois registros de mesma zona e seção"):
            par = [registro(2, "01", "009", "18:00:00"), registro(1, "01", "009", "17:00:00")]
            self.assertEqual(diagnosticar(par)["mensagem"],
                             "VR-0002 (01/009/18:00:00) antes de VR-0001 (01/009/17:00:00): "
                             "horário")

    # C189: outros critérios, com o Merge, falham cada um num ponto conhecido
    def test_c189(self):
        merge = {("secao",): 1, ("timestamp",): 1, ("zona", "secao"): 4,
                 ("zona", "timestamp"): 1, ("timestamp", "secao", "zona"): 2}
        for criterio, esperado in merge.items():
            with self.subTest(algoritmo="merge", criterio=criterio):
                self.assertEqual(falha(ordenado("merge", criterio)), esperado)
        quick = {("zona",): 0, ("secao",): 2, ("zona", "secao"): 0}
        for criterio, esperado in quick.items():
            with self.subTest(algoritmo="quick", criterio=criterio):
                self.assertEqual(falha(ordenado("quick", criterio)), esperado)

    # C190: passadas do último critério ao primeiro funcionam com algoritmo estável
    def test_c190(self):
        for algoritmo in ("bubble", "merge"):
            with self.subTest(algoritmo=algoritmo):
                vetor = ordenado(algoritmo, *PASSADAS)
                self.assertIsNone(falha(vetor))
                self.assertEqual(ids(vetor), ORDEM_ORD03)

    # C191: as mesmas passadas com o Quick, que não é estável, erram
    def test_c191(self):
        vetor = ordenado("quick", *PASSADAS)
        self.assertEqual(falha(vetor), 5)
        self.assertEqual(ids(vetor)[5:7], ["VR-0061", "VR-0033"])

    # C192: passadas na ordem errada erram mesmo com algoritmo estável
    def test_c192(self):
        vetor = ordenado("merge", ("zona",), ("secao",), ("timestamp",))
        self.assertEqual(falha(vetor), 2)
        self.assertEqual(diagnosticar(vetor)["mensagem"],
                         "VR-0014 (03) antes de VR-0038 (02): zona")

    # C193: em 200 lotes gerados, o Quick falha sempre e os estáveis nunca
    def test_c193(self):
        falhas = {"bubble": 0, "merge": 0, "quick": 0}
        for semente in range(1, 201):
            lote = gerar_registros(16, semente)
            for algoritmo in falhas:
                if falha(ordenado(algoritmo, *PASSADAS, registros=lote)) is not None:
                    falhas[algoritmo] += 1
        self.assertEqual(falhas, {"bubble": 0, "merge": 0, "quick": 200})

    # C194: Bubble e Merge mantêm a ordem dos empatados
    def test_c194(self):
        quatro = [registro(4, "02", "001", "08:00:00"), registro(2, "01", "001", "08:00:00"),
                  registro(3, "02", "001", "08:00:00"), registro(1, "01", "001", "08:00:00")]
        for algoritmo in ("bubble", "merge"):
            with self.subTest(estavel=algoritmo):
                self.assertEqual(ids(ordenado(algoritmo, ("zona",), registros=quatro)),
                                 ["VR-0002", "VR-0001", "VR-0004", "VR-0003"])
        por_id = ["VR-0001", "VR-0002", "VR-0003", "VR-0004"]
        with self.subTest(caso="Quick"):
            self.assertEqual(ids(ordenado("quick", ("zona",), registros=quatro)), por_id)
        for algoritmo in ("bubble", "merge", "quick"):
            with self.subTest(chave_total=algoritmo):
                self.assertEqual(ids(ordenado(algoritmo, CHAVE_TOTAL, registros=quatro)), por_id)

    # C195: a Fase 1 não importa a interface nem os relatórios e não usa atalhos de ordenação
    def test_c195(self):
        caminho = "dominio/fase1.py"
        texto = texto_do_modulo(caminho)
        self.assertEqual(textos_proibidos(texto), [])
        importados = nomes_importados(texto, caminho)
        proibidos = [nome for nome in importados
                     if nome.startswith(("urna_logica.interface", "urna_logica.relatorios"))]
        self.assertEqual(proibidos, [])


if __name__ == "__main__":
    unittest.main()
