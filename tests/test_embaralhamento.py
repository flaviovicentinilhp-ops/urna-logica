"""T06 (S10): o embaralhamento de Fisher–Yates e o gerador de registros, só com random()."""

import random
import sys
import unittest

from tests.apoio_codigo import texto_do_modulo, textos_proibidos
from tests.apoio_registros import ARQUIVO, ORDEM_DO_ARQUIVO, ORDEM_REGV05, ids
from tests.test_estrutura import nomes_importados
from urna_logica.algoritmos.embaralhamento import embaralhar
from urna_logica.dominio.registro import Registro, carregar_registros, gerar_registros


class SoRandom:
    """Gerador que só oferece random(): qualquer outro método lança erro."""

    def __init__(self, seed):
        self._rng = random.Random(seed)

    def random(self):
        return self._rng.random()

    def __getattr__(self, nome):
        raise AssertionError(f"só random() é permitido, não {nome}")


class Roteiro:
    """Gerador que devolve valores combinados e conta quantos foram pedidos."""

    def __init__(self, *valores):
        self.valores = list(valores)
        self.pedidos = 0

    def __call__(self, seed):
        self.seed = seed
        return self

    def random(self):
        self.pedidos += 1
        return self.valores.pop(0)


class TestEmbaralhamento(unittest.TestCase):
    # C165: a semente 2026 sobre a ordem do arquivo dá sempre a ordem de T-REGV-05
    def test_c165(self):
        registros = carregar_registros(ARQUIVO)
        self.assertEqual(ids(registros), ORDEM_DO_ARQUIVO)
        mesmo = registros
        devolvido = embaralhar(registros, 2026)
        self.assertIs(devolvido, mesmo)
        self.assertEqual(ids(registros), ORDEM_REGV05)
        with self.subTest(caso="outra cópia, mesma semente"):
            self.assertEqual(ids(embaralhar(carregar_registros(ARQUIVO), 2026)), ORDEM_REGV05)
        with self.subTest(caso="semente 2027"):
            self.assertEqual(ids(embaralhar(carregar_registros(ARQUIVO), 2027))[:4],
                             ["VR-0045", "VR-0038", "VR-0014", "VR-0026"])
        with self.subTest(caso="embaralhar de novo a lista já embaralhada"):
            de_novo = ids(embaralhar(registros, 2026))
            self.assertEqual(de_novo[:4], ["VR-0045", "VR-0033", "VR-0019", "VR-0038"])
            self.assertNotEqual(de_novo, ORDEM_REGV05)
        for caso, lista in (("vazia", []), ("um item", [7])):
            with self.subTest(caso=caso):
                self.assertEqual(embaralhar(list(lista), 1), lista)

    # C166: sete sorteios por registro, na ordem zona, seção, hora, minuto, segundo, opção, situação
    def test_c166(self):
        esperado = [
            Registro("VR-0001", "01", "014", "OPC-3", "18:15:20", "CONFERIDO"),
            Registro("VR-0002", "03", "031", "OPC-4", "17:50:20", "PENDENTE"),
            Registro("VR-0003", "02", "023", "OPC-1", "17:56:50", "PENDENTE"),
        ]
        self.assertEqual(gerar_registros(3, 1), esperado)
        self.assertEqual(gerar_registros(0, 5), [])
        self.assertEqual(ids(gerar_registros(1000, 9))[-1], "VR-1000")
        with self.subTest(caso="a ordem dos sorteios"):
            roteiro = Roteiro(0.4, 0.9, 0.9, 0.5, 0.34, 0.0, 0.5,
                              0.99, 0.99, 0.0, 0.99, 0.99, 0.99, 0.99)
            gerados = gerar_registros(2, 77, fabrica_rng=roteiro)
            self.assertEqual(gerados, [
                Registro("VR-0001", "02", "024", "OPC-1", "18:30:20", "CONFERIDO"),
                Registro("VR-0002", "03", "034", "OPC-5", "17:59:50", "DIVERGENTE"),
            ])
            self.assertEqual((roteiro.seed, roteiro.pedidos), (77, 14))
        with self.subTest(caso="zonas e seções por parâmetro"):
            roteiro = Roteiro(0.99, 0.99, 0.0, 0.0, 0.0, 0.0, 0.0)
            gerado, = gerar_registros(1, 1, zonas=5, secoes=7, fabrica_rng=roteiro)
            self.assertEqual((gerado.zona, gerado.secao), ("05", "057"))

    # C167: com um gerador que só tem random(), o resultado é o mesmo de random.Random
    def test_c167(self):
        arquivo = carregar_registros(ARQUIVO)
        self.assertEqual(embaralhar(list(arquivo), 1, fabrica_rng=SoRandom),
                         embaralhar(list(arquivo), 1, fabrica_rng=random.Random))
        self.assertEqual(gerar_registros(50, 1, fabrica_rng=SoRandom),
                         gerar_registros(50, 1, fabrica_rng=random.Random))
        with self.assertRaises(AssertionError):
            SoRandom(1).shuffle  # o próprio dublê recusa o resto

    # C168: só biblioteca padrão e nenhum atalho de sorteio ou de ordenação
    def test_c168(self):
        exemplo = "random.shuffle(v)\nsorted(v)\nfrom collections import deque\n"
        self.assertEqual(textos_proibidos(exemplo), ["sorted(", "shuffle", "deque"])
        for caminho in ("dominio/registro.py", "algoritmos/embaralhamento.py"):
            with self.subTest(modulo=caminho):
                texto = texto_do_modulo(caminho)
                self.assertEqual(textos_proibidos(texto), [])
                fora = [nome for nome in nomes_importados(texto, caminho)
                        if nome.split(".")[0] not in sys.stdlib_module_names]
                self.assertEqual(fora, [])
        embaralhamento = texto_do_modulo("algoritmos/embaralhamento.py")
        self.assertNotIn("urna_logica.dominio", embaralhamento)


if __name__ == "__main__":
    unittest.main()
