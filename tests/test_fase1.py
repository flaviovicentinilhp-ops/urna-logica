"""T06 (S13): a Fase 1 no contrato de fase, sem sessão nem interface."""

import re
import unittest
from unittest import mock

from tests.apoio_registros import (ARQUIVO, ORDEM_DO_ARQUIVO, ORDEM_ORD03, ORDEM_REGV05,
                                   arquivo_csv, ids)
from urna_logica.algoritmos.ordenacao import primeiro_erro
from urna_logica.dominio.fase1 import MENSAGENS, Fase1, diagnosticar
from urna_logica.dominio.registro import ErroCarga, carregar_registros

ORDENAR = {"tipo": "ORDENAR"}
VALIDAR = {"tipo": "VALIDAR"}
COMPARAR = {"tipo": "COMPARAR_ALGORITMOS"}
AUDITORIA = ("zona", "secao", "timestamp")
ERRO_DA_ZONA = "VR-0061 (02/014) antes de VR-0033 (02/009): seção"
ERRO_DO_COMECO = "VR-0014 (03) antes de VR-0061 (02): zona"
SUCESSO = ("Lote aceito: ordem de auditoria confirmada e nenhum registro perdido. "
           "Selo 1 recuperado.")


def criterio(*campos):
    return {"tipo": "ESCOLHER_CRITERIO", "campos": list(campos)}


def algoritmo(nome):
    return {"tipo": "ESCOLHER_ALGORITMO", "algoritmo": nome}


def reembaralhar(seed):
    return {"tipo": "REEMBARALHAR", "seed": seed}


class TestFase1(unittest.TestCase):
    def setUp(self):
        self.fase = Fase1()

    def aplicar(self, estado, *acoes, ao_evento=None):
        """Aplica cada ação, conferindo que é aceita; devolve o estado e o último registro."""
        registro = None
        for acao in acoes:
            self.assertEqual(self.fase.validar(estado, acao), (True, None), acao)
            estado, registro = self.fase.aplicar(estado, acao, ao_evento=ao_evento)
        return estado, registro

    def depois_de(self, *acoes):
        return self.aplicar(self.fase.estado_inicial(), *acoes)[0]

    def recusa(self, estado, acao, motivo):
        antes = (estado, list(estado.vetor))
        self.assertEqual(self.fase.validar(estado, acao), (False, motivo))
        self.assertEqual((estado, list(estado.vetor)), antes)

    # C196: o começo é a ordem de T-REGV-05 com a semente 2026 e nada escolhido
    def test_c196(self):
        def conferir(estado):
            self.assertEqual(ids(estado.vetor), ORDEM_REGV05)
            self.assertEqual(len(estado.vetor), 12)
            self.assertEqual(estado.seed, 2026)
            self.assertIsNone(estado.criterio)
            self.assertIsNone(estado.algoritmo)
            self.assertIsNone(estado.ultima_ordenacao)
            self.assertIsNone(estado.ultima_comparacao)
            self.assertFalse(estado.concluida)

        conferir(self.fase.estado_inicial())
        outro = self.depois_de(reembaralhar(2027))
        self.assertNotEqual(ids(outro.vetor), ORDEM_REGV05)
        conferir(self.fase.estado_inicial())
        self.assertFalse(self.fase.objetivo(self.fase.estado_inicial()))

    # C197: as ações candidatas e o que cada uma responde no começo
    def test_c197(self):
        estado = self.fase.estado_inicial()
        candidatas = self.fase.acoes_candidatas(estado)
        self.assertEqual(candidatas, [ORDENAR, VALIDAR, COMPARAR])
        self.assertEqual([self.fase.validar(estado, acao) for acao in candidatas], [
            (False, "escolha o critério antes de ordenar"), (False, ERRO_DO_COMECO),
            (False, "escolha o critério antes de comparar")])

    # C198: de 1 a 4 campos distintos viram a tupla do critério, na ordem dada
    def test_c198(self):
        casos = (["zona", "secao", "timestamp"], ["timestamp"],
                 ["status", "opcao", "id_registro", "zona"], ["secao", "zona"])
        for campos in casos:
            with self.subTest(campos=campos):
                estado = self.depois_de(criterio(*campos))
                self.assertEqual(estado.criterio, tuple(campos))
                self.assertEqual(ids(estado.vetor), ORDEM_REGV05)

    # C199: lista inválida é recusada com o primeiro problema
    def test_c199(self):
        casos = (
            ([], "critério vazio"),
            (["zona", "secao", "timestamp", "opcao", "status"], "critério com mais de 4 campos"),
            (["zonas", "x", "zona", "zona", "y"], "critério com mais de 4 campos"),
            (["zonas"], "campo desconhecido: zonas"),
            (["zona", "zona"], "campo repetido: zona"),
            (["zona", "zonas", "zona"], "campo desconhecido: zonas"),
            (["zona", "zona", "zonas"], "campo repetido: zona"),
        )
        estado = self.depois_de(criterio("opcao"))
        for campos, motivo in casos:
            with self.subTest(campos=campos):
                self.recusa(estado, {"tipo": "ESCOLHER_CRITERIO", "campos": campos}, motivo)
        self.assertEqual(estado.criterio, ("opcao",))
        with self.subTest(caso="ação sem a lista"):
            self.recusa(estado, {"tipo": "ESCOLHER_CRITERIO"}, "critério vazio")

    # C200: os três algoritmos podem ser escolhidos
    def test_c200(self):
        for nome in ("bubble", "merge", "quick"):
            with self.subTest(algoritmo=nome):
                self.assertEqual(self.depois_de(algoritmo(nome)).algoritmo, nome)

    # C201: outro nome é recusado, e as maiúsculas também
    def test_c201(self):
        estado = self.fase.estado_inicial()
        for nome in ("heap", "Merge", "BUBBLE", "", None, ["merge"]):
            with self.subTest(algoritmo=nome):
                self.recusa(estado, algoritmo(nome),
                            f"algoritmo desconhecido: {nome} (use bubble, merge ou quick)")

    # C202: ordenar pede critério e algoritmo; comparar pede só o critério
    def test_c202(self):
        inicial = self.fase.estado_inicial()
        so_algoritmo = self.depois_de(algoritmo("merge"))
        so_criterio = self.depois_de(criterio("zona"))
        self.recusa(inicial, ORDENAR, "escolha o critério antes de ordenar")
        self.recusa(so_algoritmo, ORDENAR, "escolha o critério antes de ordenar")
        self.recusa(so_criterio, ORDENAR, "escolha o algoritmo antes de ordenar")
        self.recusa(inicial, COMPARAR, "escolha o critério antes de comparar")
        self.recusa(so_algoritmo, COMPARAR, "escolha o critério antes de comparar")
        self.assertEqual(self.fase.validar(so_criterio, COMPARAR), (True, None))

    # C203: ordena o vetor atual, guarda o placar e devolve o que havia antes
    def test_c203(self):
        escolhido = self.depois_de(algoritmo("merge"), criterio(*AUDITORIA))
        relogio = mock.patch("time.perf_counter", side_effect=[10.0, 10.005])
        with relogio:
            estado, registro = self.aplicar(escolhido, ORDENAR)
        self.assertEqual(ids(estado.vetor), ORDEM_ORD03)
        self.assertEqual(estado.ultima_ordenacao["comparacoes"], 27)
        self.assertEqual(estado.ultima_ordenacao["movimentacoes"], 88)
        self.assertAlmostEqual(estado.ultima_ordenacao["tempo_ms"], 5.0)
        self.assertEqual((ids(registro.vetor), registro.seed, registro.ultima_ordenacao),
                         (ORDEM_REGV05, 2026, None))
        self.assertEqual(ids(escolhido.vetor), ORDEM_REGV05)

        primeiro, _ = self.aplicar(escolhido, ORDENAR)
        segundo, registro = self.aplicar(primeiro, ORDENAR)
        self.assertEqual(registro.ultima_ordenacao, primeiro.ultima_ordenacao)
        self.assertEqual(ids(registro.vetor), ORDEM_ORD03)

        passadas = self.depois_de(algoritmo("bubble"), criterio("timestamp"), ORDENAR,
                                  criterio("secao"), ORDENAR, criterio("zona"), ORDENAR)
        self.assertEqual(ids(passadas.vetor), ORDEM_ORD03)

    # C204: só o VALIDAR conclui a fase
    def test_c204(self):
        ordenado = self.depois_de(algoritmo("merge"), criterio(*AUDITORIA), ORDENAR)
        self.assertEqual(ids(ordenado.vetor), ORDEM_ORD03)
        self.assertFalse(self.fase.objetivo(ordenado))
        concluido, _ = self.aplicar(ordenado, VALIDAR)
        self.assertTrue(concluido.concluida)
        self.assertTrue(self.fase.objetivo(concluido))
        self.assertEqual(concluido.vetor, ordenado.vetor)

    # C205: fora de ordem, o VALIDAR diz o primeiro par e nada muda
    def test_c205(self):
        estado = self.depois_de(algoritmo("merge"), criterio("zona"), ORDENAR)
        self.assertEqual(diagnosticar(estado.vetor)["mensagem"], ERRO_DA_ZONA)
        self.recusa(estado, VALIDAR, ERRO_DA_ZONA)
        self.assertFalse(self.fase.objetivo(estado))

    # C206: registro perdido ou duplicado é recusado antes de olhar a ordem
    def test_c206(self):
        arquivo = {r.id_registro: r for r in carregar_registros(ARQUIVO)}
        inicial = self.fase.estado_inicial()
        trocado = [arquivo["VR-0007"] if r.id_registro == "VR-0090" else r for r in inicial.vetor]
        em_ordem = [arquivo["VR-0007" if i == "VR-0090" else i] for i in ORDEM_ORD03]
        sem_um = [r for r in inicial.vetor if r.id_registro != "VR-0090"]
        casos = (
            ("fora de ordem", trocado, "VR-0007, VR-0090"),
            ("em ordem de auditoria", em_ordem, "VR-0007, VR-0090"),
            ("um a menos", sem_um, "VR-0090"),
            ("um a mais", inicial.vetor + [arquivo["VR-0081"]], "VR-0081"),
        )
        for nome, vetor, diferentes in casos:
            with self.subTest(caso=nome):
                self.recusa(inicial._replace(vetor=vetor), VALIDAR,
                            f"registros perdidos ou duplicados: {diferentes}")

    # C207: vale a regra de auditoria, não o critério do jogador
    def test_c207(self):
        estado = self.depois_de(algoritmo("merge"), criterio("zona"), ORDENAR)
        self.assertIsNone(primeiro_erro(estado.vetor, ("zona",)))
        self.assertFalse(self.fase.validar(estado, VALIDAR)[0])
        outro = self.depois_de(algoritmo("merge"), criterio("id_registro"), ORDENAR)
        self.assertIsNone(primeiro_erro(outro.vetor, ("id_registro",)))
        self.assertFalse(self.fase.validar(outro, VALIDAR)[0])

    # C208: passadas com o Quick não validam; com o Merge, concluem
    def test_c208(self):
        passadas = (criterio("timestamp"), ORDENAR, criterio("secao"), ORDENAR,
                    criterio("zona"), ORDENAR)
        quick = self.depois_de(algoritmo("quick"), *passadas)
        self.recusa(quick, VALIDAR, ERRO_DA_ZONA)
        merge = self.depois_de(algoritmo("merge"), *passadas, VALIDAR)
        self.assertTrue(self.fase.objetivo(merge))

    # C209: reembaralhar parte da ordem do arquivo e devolve o que havia antes
    def test_c209(self):
        ordenado = self.depois_de(algoritmo("merge"), criterio("zona"), ORDENAR)
        novo, registro = self.aplicar(ordenado, reembaralhar(2027))
        self.assertEqual(novo.seed, 2027)
        self.assertEqual(ids(novo.vetor)[:4], ["VR-0045", "VR-0038", "VR-0014", "VR-0026"])
        self.assertEqual(sorted(ids(novo.vetor)), sorted(ORDEM_DO_ARQUIVO))
        self.assertEqual((registro.vetor, registro.seed, registro.ultima_ordenacao),
                         (ordenado.vetor, 2026, ordenado.ultima_ordenacao))
        self.assertIsNone(novo.ultima_ordenacao)  # o placar era de outro vetor
        with self.subTest(caso="2026 depois de ordenar, duas vezes"):
            uma, _ = self.aplicar(ordenado, reembaralhar(2026))
            outra, _ = self.aplicar(uma, reembaralhar(2026))
            self.assertEqual(ids(uma.vetor), ORDEM_REGV05)
            self.assertEqual(ids(outra.vetor), ORDEM_REGV05)
        with self.subTest(caso="semente 0"):
            self.assertEqual(self.depois_de(reembaralhar(0)).seed, 0)

    # C210: semente tem de ser inteiro não negativo
    def test_c210(self):
        estado = self.fase.estado_inicial()
        for semente in ("abc", -1, 2.5, "2027", None, True):
            with self.subTest(semente=semente):
                self.recusa(estado, reembaralhar(semente),
                            "semente deve ser um inteiro maior ou igual a 0")

    # C211: desfazer devolve vetor, semente e placar; as escolhas ficam
    def test_c211(self):
        escolhido = self.depois_de(algoritmo("merge"), criterio("zona"))
        for nome, acao in (("ORDENAR", ORDENAR), ("REEMBARALHAR", reembaralhar(2027))):
            with self.subTest(acao=nome):
                estado, registro = self.aplicar(escolhido, acao)
                mudado, _ = self.aplicar(estado, criterio("secao"), algoritmo("quick"))
                volta = self.fase.desfazer(mudado, registro)
                self.assertEqual(ids(volta.vetor), ORDEM_REGV05)
                self.assertEqual((volta.seed, volta.ultima_ordenacao), (2026, None))
                self.assertEqual((volta.criterio, volta.algoritmo), (("secao",), "quick"))
        primeiro, _ = self.aplicar(escolhido, ORDENAR)
        segundo, registro = self.aplicar(primeiro, criterio("secao"), ORDENAR)
        volta = self.fase.desfazer(segundo, registro)
        self.assertEqual((volta.vetor, volta.ultima_ordenacao),
                         (primeiro.vetor, primeiro.ultima_ordenacao))

    # C212: escolher, comparar e validar não entram no histórico
    def test_c212(self):
        estado = self.fase.estado_inicial()
        for acao in (criterio(*AUDITORIA), algoritmo("merge"), COMPARAR):
            with self.subTest(acao=acao["tipo"]):
                estado, registro = self.aplicar(estado, acao)
                self.assertIsNone(registro)
        ordenado, registro = self.aplicar(estado, ORDENAR)
        self.assertIsNotNone(registro)
        self.assertIsNone(self.aplicar(ordenado, VALIDAR)[1])
        self.assertIsNotNone(self.aplicar(estado, reembaralhar(1))[1])

    # C213: comparar roda os três em cópias do vetor, sem mexer nele
    def test_c213(self):
        estado = self.depois_de(criterio(*AUDITORIA), COMPARAR)
        self.assertEqual([medida["algoritmo"] for medida in estado.ultima_comparacao],
                         ["bubble", "merge", "quick"])
        self.assertEqual([medida["comparacoes"] for medida in estado.ultima_comparacao],
                         [63, 27, 54])
        self.assertEqual([medida["movimentacoes"] for medida in estado.ultima_comparacao],
                         [99, 88, 95])
        self.assertTrue(all(medida["tempo_ms"] >= 0 for medida in estado.ultima_comparacao))
        self.assertEqual(ids(estado.vetor), ORDEM_REGV05)
        self.assertIsNone(estado.ultima_ordenacao)
        ordenado = self.depois_de(algoritmo("merge"), criterio("zona"), ORDENAR)
        comparado, _ = self.aplicar(ordenado, COMPARAR)
        self.assertEqual((comparado.vetor, comparado.ultima_ordenacao),
                         (ordenado.vetor, ordenado.ultima_ordenacao))

    # C214: a comparação some quando o vetor muda
    def test_c214(self):
        comparado = self.depois_de(algoritmo("merge"), criterio("zona"), COMPARAR)
        self.assertIsNotNone(comparado.ultima_comparacao)
        for acao in (ORDENAR, reembaralhar(7)):
            with self.subTest(acao=acao["tipo"]):
                mudado, registro = self.aplicar(comparado, acao)
                self.assertIsNone(mudado.ultima_comparacao)
                de_novo, _ = self.aplicar(mudado, COMPARAR)
                self.assertIsNone(self.fase.desfazer(de_novo, registro).ultima_comparacao)

    # C215: depois de concluída, nada mais é aceito
    def test_c215(self):
        concluido = self.depois_de(algoritmo("merge"), criterio(*AUDITORIA), ORDENAR, VALIDAR)
        acoes = (ORDENAR, VALIDAR, reembaralhar(1), criterio("zona"), algoritmo("quick"),
                 COMPARAR)
        for acao in acoes:
            with self.subTest(acao=acao["tipo"]):
                self.recusa(concluido, acao, "fase concluída")

    # C216: tipo desconhecido é recusado, sem exceção
    def test_c216(self):
        estado = self.fase.estado_inicial()
        for acao, motivo in (({"tipo": "PULAR"}, "ação desconhecida: PULAR"),
                             ({"tipo": "MOVER", "destino": "B"}, "ação desconhecida: MOVER"),
                             ({}, "ação desconhecida: None")):
            with self.subTest(acao=acao):
                self.recusa(estado, acao, motivo)

    # C217: os eventos do ORDENAR refazem o vetor novo a partir do anterior
    def test_c217(self):
        escolhido = self.depois_de(algoritmo("merge"), criterio(*AUDITORIA))
        eventos = []
        novo, _ = self.aplicar(escolhido, ORDENAR, ao_evento=eventos.append)
        self.assertEqual(sum(e["t"] == "comparar" for e in eventos), 27)
        self.assertEqual(sum(e["t"] == "mover" for e in eventos), 88)
        self.assertEqual(len(eventos), 27 + 88)
        celulas = {f"v[{i}]": r for i, r in enumerate(escolhido.vetor)}
        for evento in (e for e in eventos if e["t"] == "mover"):
            celulas[evento["para"]] = celulas[evento["de"]]
        self.assertEqual([celulas[f"v[{i}]"] for i in range(12)], novo.vetor)
        self.assertEqual(novo, self.aplicar(escolhido, ORDENAR)[0]._replace(
            ultima_ordenacao=novo.ultima_ordenacao))

    # C218: comparar emite as três ordenações em sequência, cada uma na sua raia
    def test_c218(self):
        eventos = []
        self.aplicar(self.depois_de(criterio(*AUDITORIA)), COMPARAR, ao_evento=eventos.append)
        raias = [evento["raia"] for evento in eventos]
        totais = {"bubble": (63, 99), "merge": (27, 88), "quick": (54, 95)}
        esperada = [nome for nome, (c, m) in totais.items() for _ in range(c + m)]
        self.assertEqual(raias, esperada)
        for nome, (comparacoes, movimentacoes) in totais.items():
            with self.subTest(raia=nome):
                da_raia = [e["t"] for e in eventos if e["raia"] == nome]
                self.assertEqual((da_raia.count("comparar"), da_raia.count("mover")),
                                 (comparacoes, movimentacoes))

    # C219: todo motivo sai do catálogo, e abertura e sucesso são os textos fixados
    def test_c219(self):
        modelos = [re.compile(".*".join(map(re.escape, re.split(r"\{\w+\}", texto))) + r"\Z")
                   for chave, texto in MENSAGENS.items() if chave not in ("abertura", "sucesso")]
        inicial = self.fase.estado_inicial()
        arquivo = carregar_registros(ARQUIVO)
        recusas = [
            (inicial, ORDENAR), (inicial, VALIDAR), (inicial, COMPARAR),
            (self.depois_de(criterio("zona")), ORDENAR),
            (inicial, criterio()), (inicial, criterio(*["zona"] * 5)),
            (inicial, criterio("zonas")), (inicial, criterio("zona", "zona")),
            (inicial, algoritmo("heap")), (inicial, reembaralhar(-1)),
            (inicial, {"tipo": "PULAR"}),
            (inicial._replace(vetor=arquivo[:11]), VALIDAR),
            (inicial._replace(concluida=True), ORDENAR),
        ]
        for estado, acao in recusas:
            ok, motivo = self.fase.validar(estado, acao)
            with self.subTest(motivo=motivo):
                self.assertFalse(ok)
                self.assertTrue(any(modelo.match(motivo) for modelo in modelos), motivo)
        self.assertEqual(
            MENSAGENS["abertura"],
            "Alerta: o arquivo de registros chegou fora de ordem. A sequência original foi "
            "perdida. Antes de investigar, precisamos organizar os dados sem perder nenhum "
            "registro.")
        self.assertEqual(MENSAGENS["sucesso"], SUCESSO)

    # C220: arquivo que não carrega faz o começo lançar o mesmo erro
    def test_c220(self):
        texto = ARQUIVO.read_text(encoding="utf-8").rstrip("\n")
        texto += "\nVR-0081,03,014,OPC-2,18:42:10,PENDENTE\n"
        with arquivo_csv(texto) as caminho:
            fase = Fase1(caminho)
            for tentativa in ("primeira", "segunda"):
                with self.subTest(tentativa=tentativa):
                    with self.assertRaises(ErroCarga) as captura:
                        fase.estado_inicial()
                    self.assertEqual(str(captura.exception), "id VR-0081 repetido")


if __name__ == "__main__":
    unittest.main()
