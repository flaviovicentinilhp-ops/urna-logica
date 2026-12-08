"""T10: o lote da Fase 5 e o que se deriva dele: evidências, cadeia e locais (design §10.1–10.3)."""

import unittest
from unittest import mock

from tests.apoio_lote import (ARQUIVO_LOTES, AUDITORIA, CABECALHO_LOTES, CADEIA, CENTRO,
                              EVIDENCIAS, IDS_DO_ARQUIVO, LINHA_REPETIDA, LOCAIS, NORTE,
                              alterada, arquivo_de_lotes, linhas_do_lote, ordenar, selecionar)
from urna_logica.algoritmos.ordenacao import merge_sort
from urna_logica.dominio import fase5
from urna_logica.dominio.fase5 import SessaoFase5
from urna_logica.dominio.registro import ErroCarga
from urna_logica.dominio.sessao import Resposta

ACEITO = Resposta("ACEITO", None, None)


def bloqueado(motivo):
    return Resposta("BLOQUEADO", motivo, None)


def ids(registros):
    return [registro.id_registro for registro in registros]


def evidencias(partida):
    return [(item["rotulo"], item["id_registro"]) for item in partida.estado["evidencias"]]


def ordenada(algoritmo="merge", criterio=tuple(AUDITORIA), caminho=None, lote=CENTRO):
    """Uma partida que escolheu o lote e o ordenou; as duas ações precisam ter sido aceitas."""
    partida = SessaoFase5(caminho_lotes=caminho)
    assert partida.jogar(selecionar(lote)) == ACEITO
    resposta = partida.jogar(ordenar(algoritmo, criterio))
    assert resposta == ACEITO, resposta
    return partida


class TestLote(unittest.TestCase):
    # C371: os dois lotes do arquivo, na ordem dele, com o cabeçalho e as opções fictícias
    def test_c371(self):
        linhas = ARQUIVO_LOTES.read_text(encoding="utf-8").splitlines()
        self.assertEqual(linhas, [CABECALHO_LOTES, *linhas_do_lote(CENTRO),
                                  *linhas_do_lote(NORTE), LINHA_REPETIDA])
        self.assertEqual({linha.split(",")[4] for linha in linhas[1:]},
                         {f"OPC-{n}" for n in range(1, 6)})
        self.assertEqual(SessaoFase5().estado["lotes"], [CENTRO, NORTE])
        with arquivo_de_lotes(*linhas_do_lote("Zeta"), *linhas_do_lote("Alfa")) as caminho:
            self.assertEqual(SessaoFase5(caminho_lotes=caminho).estado["lotes"], ["Zeta", "Alfa"])
        with arquivo_de_lotes() as caminho:
            caminho.write_text("id_registro,zona\n", encoding="utf-8")
            with self.assertRaisesRegex(ErroCarga, f"cabeçalho esperado: {CABECALHO_LOTES}"):
                SessaoFase5(caminho_lotes=caminho)

    # C372: o lote com id repetido é recusado e nenhum lote fica escolhido
    def test_c372(self):
        partida = SessaoFase5()
        antes = partida.estado
        casos = ((NORTE, "id VR-0107 repetido"),
                 ("Verídia-Sul", "lote desconhecido: Verídia-Sul"))
        for lote, motivo in casos:
            with self.subTest(lote=lote):
                self.assertEqual(partida.jogar(selecionar(lote)), bloqueado(motivo))
                self.assertEqual(partida.estado["etapa"], "LOTE")
                self.assertIsNone(partida.estado["lote"])
                self.assertEqual(partida.estado, antes)

    # C373: "Verídia-Centro" entra com os 12 registros na ordem do arquivo
    def test_c373(self):
        partida = SessaoFase5()
        self.assertEqual(partida.jogar(selecionar()), ACEITO)
        self.assertEqual(partida.estado["etapa"], "ORDENACAO")
        self.assertEqual(partida.estado["lote"]["nome"], CENTRO)
        self.assertEqual(ids(partida.estado["lote"]["registros"]), IDS_DO_ARQUIVO)

    # C374: a regra de auditoria, com qualquer dos três algoritmos, dá E1 a E6
    def test_c374(self):
        esperadas = [(f"E{numero}", ident) for numero, ident in enumerate(EVIDENCIAS, 1)]
        for algoritmo in ("bubble", "merge", "quick"):
            with self.subTest(algoritmo=algoritmo):
                partida = ordenada(algoritmo)
                ordenacao = partida.estado["ordenacao"]
                self.assertIsNone(ordenacao["primeiro_erro"])
                self.assertIs(ordenacao["conservado"], True)
                self.assertEqual(evidencias(partida), esperadas)
        partida = ordenada("quick", (*AUDITORIA, "id_registro"))
        self.assertEqual(ids(partida.estado["ordenacao"]["vetor"]), [
            "VR-0109", "VR-0107", "VR-0112", "VR-0102", "VR-0103", "VR-0111", "VR-0110",
            "VR-0101", "VR-0106", "VR-0104", "VR-0105", "VR-0108"])

    # C375: outro critério é recusado com o primeiro erro, como na Fase 1, e a etapa continua
    def test_c375(self):
        por_zona = "VR-0103 (01/013) antes de VR-0109 (01/011): seção"
        por_secao = "VR-0107 (01/011/17:41:30) antes de VR-0109 (01/011/17:12:00): horário"
        casos = (("merge", ["zona"], 2, por_zona), ("bubble", ["zona"], 2, por_zona),
                 ("merge", ["zona", "secao"], 0, por_secao))
        for algoritmo, criterio, posicao, motivo in casos:
            with self.subTest(algoritmo=algoritmo, criterio=criterio):
                partida = SessaoFase5()
                partida.jogar(selecionar())
                self.assertEqual(partida.jogar(ordenar(algoritmo, criterio)), bloqueado(motivo))
                self.assertEqual(partida.estado["etapa"], "ORDENACAO")
                self.assertEqual(partida.estado["ordenacao"]["primeiro_erro"], posicao)
                self.assertIsNone(partida.estado["evidencias"])
                self.assertEqual(partida.jogar(ordenar()), ACEITO)

    # C376: a cadeia é a das evidências hospedadas em S3, por (horário, id), com o Merge Sort
    def test_c376(self):
        ordenados = []

        def espiao(v, comparar, contadores=None, ao_evento=None):
            merge_sort(v, comparar, contadores, ao_evento)
            ordenados.append([getattr(item, "registro", item).id_registro for item in v
                              if hasattr(getattr(item, "registro", item), "id_registro")])

        with mock.patch.object(fase5, "merge_sort", espiao):
            partida = ordenada()
        estado = partida.estado
        self.assertEqual(estado["cadeia"], CADEIA)
        self.assertEqual(estado["locais"], LOCAIS)
        arquivadas = [item["rotulo"] for item in estado["evidencias"] if item["local"] is None]
        self.assertEqual(arquivadas, ["E3", "E5"])
        hospedadas = {item["secao"]: item["local"] for item in estado["evidencias"]
                      if item["local"] is not None}
        self.assertEqual(hospedadas, {"011": "K", "012": "J", "021": "I", "031": "L"})
        self.assertIn(["VR-0112", "VR-0110", "VR-0107", "VR-0105"], ordenados)

    # C377: trocar os horários de VR-0107 e VR-0112 muda a cadeia, que não está no código
    def test_c377(self):
        tabela = alterada(VR_0107="17:05:00", VR_0112="17:41:30")
        with arquivo_de_lotes(*linhas_do_lote(CENTRO, tabela)) as caminho:
            estado = ordenada(caminho=caminho).estado
        self.assertEqual(estado["cadeia"], ["E1", "E4", "E2", "E6"])
        self.assertEqual(estado["locais"], ["K", "I", "J", "L"])

    # C378: no empate de horário, o desempate é o id_registro, não o rótulo
    def test_c378(self):
        tabela = alterada(VR_0110="17:05:00")
        with arquivo_de_lotes(*linhas_do_lote(CENTRO, tabela)) as caminho:
            estado = ordenada(caminho=caminho).estado
        self.assertEqual(estado["cadeia"], ["E4", "E2", "E1", "E6"])
        self.assertEqual(estado["locais"], ["I", "J", "K", "L"])

    # C379: os rótulos E seguem a chave total, com os três algoritmos
    def test_c379(self):
        dupla = tuple((ident, "01", "011", "17:00:00", "DIVERGENTE")
                      for ident in ("VR-0002", "VR-0001"))
        with arquivo_de_lotes(*linhas_do_lote("Teste", dupla)) as caminho:
            for algoritmo in ("bubble", "merge", "quick"):
                with self.subTest(algoritmo=algoritmo):
                    partida = ordenada(algoritmo, caminho=caminho, lote="Teste")
                    self.assertEqual(evidencias(partida), [("E1", "VR-0001"), ("E2", "VR-0002")])
            estavel = ordenada("merge", caminho=caminho, lote="Teste").estado["ordenacao"]
        self.assertEqual(ids(estavel["vetor"]), ["VR-0002", "VR-0001"])


if __name__ == "__main__":
    unittest.main()
