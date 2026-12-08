"""T07 (S16): a custódia carrega o JSON, recusa com o motivo da regra e reconhece a vitória."""

import json
import re
import unittest
from unittest import mock

from tests.apoio_codigo import texto_do_modulo
from tests.apoio_custodia import (ALVO, EVIDENCIAS, SOLUCAO, SOLUCAO_ALTERNATIVA, TRANSFERENCIAS,
                                  acao, apos, arquivo_json, caminhos_alcancaveis, custodia,
                                  dados_da_custodia, jogar, retrato)
from tests.apoio_docs import RAIZ
from urna_logica.dominio import fase2
from urna_logica.dominio.fase2 import (ErroCustodia, Fase2, carregar_custodia, pode_aceitar,
                                       pode_arquivar, pode_guardar, pode_retirar)
from urna_logica.estruturas.fila import Fila
from urna_logica.estruturas.lista_dupla import ListaDupla
from urna_logica.estruturas.pilha import Pilha

CHEIA = (False, "pilha temporária cheia (capacidade 3)")


def fila(*itens):
    nova = Fila()
    for item in itens:
        nova.enfileirar(item)
    return nova


def pilha(*itens):
    """Itens da base ao topo."""
    nova = Pilha()
    for item in itens:
        nova.empilhar(item)
    return nova


def lista(*itens):
    nova = ListaDupla()
    for item in itens:
        nova.inserir_fim(item)
    return nova


class TestCustodia(unittest.TestCase):
    def setUp(self):
        self.fase = carregar_custodia()

    def _recusa(self, estado, tipo):
        return self.fase.validar(estado, acao(tipo))

    # C247: o estado inicial vem do arquivo padrão
    def test_c247(self):
        arquivo = RAIZ / "urna_logica" / "dados" / "custodia_fase2.json"
        self.assertEqual(json.loads(arquivo.read_text(encoding="utf-8")), dados_da_custodia())
        estado = self.fase.estado_inicial()
        self.assertEqual(retrato(estado), (list(EVIDENCIAS), [], [], []))
        self.assertEqual(estado.fila.frente(), "E1")
        self.assertEqual(estado.capacidade, 3)
        self.assertEqual(estado.esperada(), "E2")

    # C248: nenhuma evidência escrita no código das regras
    def test_c248(self):
        texto = texto_do_modulo("dominio/fase2.py")
        self.assertEqual(re.findall(r"""["']E[1-6]["']""", texto), [])

    # C249: a carga recusa com o primeiro defeito, na ordem campos, evidências, alvo, capacidade
    def test_c249(self):
        def sem(campo, **trocas):
            dados = dados_da_custodia(**trocas)
            del dados[campo]
            return dados

        casos = (
            (sem("id"), "campo ausente: id"),
            (sem("evidencias"), "campo ausente: evidencias"),
            (sem("alvo"), "campo ausente: alvo"),
            (sem("capacidade"), "campo ausente: capacidade"),
            (dados_da_custodia(evidencias=[]), "evidências vazias"),
            (dados_da_custodia(evidencias=["E1", "E3", "E3"]), "evidência repetida: E3"),
            (dados_da_custodia(alvo=["E2", "E2"]), "alvo com item repetido: E2"),
            (dados_da_custodia(alvo=["E2", "E9"]), "alvo cita evidência inexistente: E9"),
            (dados_da_custodia(capacidade=0), "capacidade inválida: 0"),
            (dados_da_custodia(capacidade=-1), "capacidade inválida: -1"),
            (dados_da_custodia(capacidade=1.5), "capacidade inválida: 1.5"),
            (dados_da_custodia(capacidade=True), "capacidade inválida: True"),
            (dados_da_custodia(capacidade="3"), "capacidade inválida: 3"),
            # Com dois defeitos, vale o do primeiro grupo.
            (sem("capacidade", evidencias=[]), "campo ausente: capacidade"),
            (dados_da_custodia(evidencias=[], alvo=["E2", "E2"]), "evidências vazias"),
            (dados_da_custodia(evidencias=["E1", "E1"], capacidade=0), "evidência repetida: E1"),
            (dados_da_custodia(alvo=["E9"], capacidade=0), "alvo cita evidência inexistente: E9"),
        )
        for dados, mensagem in casos:
            with self.subTest(mensagem=mensagem), arquivo_json(dados) as caminho:
                with self.assertRaises(ErroCustodia) as erro:
                    carregar_custodia(caminho)
                self.assertEqual(str(erro.exception), mensagem)

    # C250: as três recusas do estado inicial, com o texto inteiro do design
    def test_c250(self):
        estado = self.fase.estado_inicial()
        casos = (("ACEITAR", "E1 não é a próxima da cadeia (esperada: E2)"),
                 ("ARQUIVAR", "E1 pertence à cadeia; não pode ser arquivada"),
                 ("RETIRAR", "pilha vazia"))
        for tipo, motivo in casos:
            with self.subTest(tipo=tipo):
                self.assertEqual(self._recusa(estado, tipo), (False, motivo))

    # C251: a recusa não muda estrutura nenhuma, nos 88 pares recusados dos 32 estados
    def test_c251(self):
        caminhos = caminhos_alcancaveis(self.fase)
        self.assertEqual(len(caminhos), 32)
        recusados = 0
        for caminho in caminhos:
            for tipo in TRANSFERENCIAS:
                estado = apos(self.fase, *caminho)
                antes = retrato(estado)
                if not self._recusa(estado, tipo)[0]:
                    recusados += 1
                    with self.subTest(caminho=caminho, tipo=tipo):
                        self.assertEqual(retrato(estado), antes)
        self.assertEqual(recusados, 32 * 4 - 40)

    # C252: a quarta evidência não cabe na pilha de capacidade 3
    def test_c252(self):
        estado = apos(self.fase, "GUARDAR", "GUARDAR", "GUARDAR")
        self.assertEqual(retrato(estado)[1], ["E1", "E2", "E3"])
        self.assertEqual(self._recusa(estado, "GUARDAR"), CHEIA)

    # C253: só sai da pilha o topo que é a esperada
    def test_c253(self):
        estado = apos(self.fase, "GUARDAR", "ACEITAR", "GUARDAR")
        self.assertEqual(retrato(estado)[1], ["E1", "E3"])
        self.assertEqual(estado.esperada(), "E4")
        self.assertEqual(self._recusa(estado, "RETIRAR"),
                         (False, "topo E3 não é a esperada (E4)"))
        self.assertTrue(self._recusa(estado, "ACEITAR")[0])
        self.assertTrue(self._recusa(estado, "GUARDAR")[0])

    # C254: com a fila vazia, as três ações que saem dela recusam antes de conferir o resto
    def test_c254(self):
        estado = apos(self.fase, "GUARDAR", "ACEITAR", "GUARDAR", "ACEITAR", "ARQUIVAR",
                      "GUARDAR")
        self.assertEqual(retrato(estado), ([], ["E1", "E3", "E6"], ["E2", "E4"], ["E5"]))
        for tipo in ("ACEITAR", "GUARDAR", "ARQUIVAR"):
            with self.subTest(tipo=tipo):
                self.assertEqual(self._recusa(estado, tipo), (False, "fila vazia"))

    # C255: com a cadeia completa, nada mais entra na custódia
    def test_c255(self):
        estado = apos(self.fase, "GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR",
                      "GUARDAR", "ACEITAR")
        self.assertEqual(retrato(estado), ([], ["E5"], list(ALVO), ["E3"]))
        self.assertIsNone(estado.esperada())
        self.assertEqual(self._recusa(estado, "RETIRAR"),
                         (False, "cadeia completa: E5 não entra na custódia"))
        self.assertEqual(self._recusa(estado, "ACEITAR"), (False, "fila vazia"))
        fase = custodia(alvo=["E4", "E2"])
        estado = apos(fase, "ARQUIVAR", "GUARDAR", "ARQUIVAR", "ACEITAR", "RETIRAR")
        self.assertEqual(retrato(estado)[0], ["E5", "E6"])
        self.assertEqual(fase.validar(estado, acao("ACEITAR")),
                         (False, "cadeia completa: E5 não entra na custódia"))

    # C256: as funções de regra sozinhas, com estruturas montadas no teste
    def test_c256(self):
        casos = (
            ("guardar com a pilha cheia", pode_guardar(fila("E4"), pilha("E1", "E2", "E3"), 3),
             CHEIA),
            ("retirar da pilha vazia", pode_retirar(pilha(), lista(), ALVO),
             (False, "pilha vazia")),
            ("aceitar a esperada", pode_aceitar(fila("E2"), lista(), ALVO), (True, "")),
            ("aceitar item repetido", pode_aceitar(fila("E4"), lista("E4"), ALVO),
             (False, "E4 já está na custódia")),
            ("repetido antes de cadeia completa", pode_retirar(pilha("E2"), lista(*ALVO), ALVO),
             (False, "E2 já está na custódia")),
            ("guardar sem fila (AD-018)", pode_guardar(fila(), pilha("E1"), 3),
             (False, "fila vazia")),
            ("aceitar sem fila", pode_aceitar(fila(), lista(), ALVO), (False, "fila vazia")),
            ("arquivar sem fila", pode_arquivar(fila(), ALVO), (False, "fila vazia")),
            ("arquivar fora do alvo", pode_arquivar(fila("E3"), ALVO), (True, "")),
            ("arquivar item do alvo", pode_arquivar(fila("E4"), ALVO),
             (False, "E4 pertence à cadeia; não pode ser arquivada")),
            ("retirar a esperada", pode_retirar(pilha("E4"), lista("E2"), ALVO), (True, "")),
            ("retirar outra", pode_retirar(pilha("E3"), lista("E2"), ALVO),
             (False, "topo E3 não é a esperada (E4)")),
            ("guardar com vaga", pode_guardar(fila("E4"), pilha("E1", "E2"), 3), (True, "")),
            ("cadeia completa", pode_aceitar(fila("E5"), lista(*ALVO), ALVO),
             (False, "cadeia completa: E5 não entra na custódia")),
        )
        for nome, obtido, esperado in casos:
            with self.subTest(caso=nome):
                self.assertEqual(obtido, esperado)

    # C257: ação que não é transferência é recusada sem erro e sem mudar nada
    def test_c257(self):
        estado = self.fase.estado_inicial()
        self.assertEqual(self._recusa(estado, "PULAR"), (False, "ação desconhecida: PULAR"))
        self.assertEqual(retrato(estado), (list(EVIDENCIAS), [], [], []))

    # C258: as quatro transferências, nessa ordem, em qualquer estado
    def test_c258(self):
        esperadas = [acao(tipo) for tipo in TRANSFERENCIAS]
        for caminho in caminhos_alcancaveis(self.fase):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.fase.acoes_candidatas(apos(self.fase, *caminho)), esperadas)

    # C259: um item sai de uma ponta e entra na outra; aplicar devolve o mesmo estado e o registro
    def test_c259(self):
        estado = self.fase.estado_inicial()
        novo, registro = self.fase.aplicar(estado, acao("GUARDAR"))
        self.assertIs(novo, estado)
        self.assertEqual(registro, ("GUARDAR", "E1", "fila", "pilha"))
        self.assertEqual(retrato(estado), (["E2", "E3", "E4", "E5", "E6"], ["E1"], [], []))
        _, registro = self.fase.aplicar(estado, acao("ACEITAR"))
        self.assertEqual(registro, ("ACEITAR", "E2", "fila", "lista"))
        self.assertEqual(retrato(estado), (["E3", "E4", "E5", "E6"], ["E1"], ["E2"], []))
        _, registro = self.fase.aplicar(estado, acao("ARQUIVAR"))
        self.assertEqual(registro, ("ARQUIVAR", "E3", "fila", "arquivo"))
        self.assertEqual(retrato(estado), (["E4", "E5", "E6"], ["E1"], ["E2"], ["E3"]))
        self.fase.aplicar(estado, acao("ACEITAR"))
        _, registro = self.fase.aplicar(estado, acao("RETIRAR"))
        self.assertEqual(registro, ("RETIRAR", "E1", "pilha", "lista"))
        self.assertEqual(retrato(estado), (["E5", "E6"], [], ["E2", "E4", "E1"], ["E3"]))

    # C260: aplicar uma ação recusada lança erro com o motivo e não muda nada
    def test_c260(self):
        casos = (("ARQUIVAR", "E1 pertence à cadeia; não pode ser arquivada"),
                 ("RETIRAR", "pilha vazia"),
                 ("PULAR", "ação desconhecida: PULAR"))
        for tipo, motivo in casos:
            with self.subTest(tipo=tipo):
                estado = self.fase.estado_inicial()
                with self.assertRaises(Exception) as erro:
                    self.fase.aplicar(estado, acao(tipo))
                self.assertEqual(str(erro.exception), motivo)
                self.assertEqual(retrato(estado), (list(EVIDENCIAS), [], [], []))

    # C261: a solução de T-F2-02 vence, com um elemento nos dois últimos passos
    def test_c261(self):
        estado = apos(self.fase, *SOLUCAO[:5])
        self.assertEqual(retrato(estado)[1], ["E1"])
        jogar(self.fase, estado, SOLUCAO[5])
        self.assertTrue(estado.pilha.vazia())
        self.assertEqual(retrato(estado)[0], ["E6"])
        jogar(self.fase, estado, SOLUCAO[6])
        self.assertTrue(self.fase.objetivo(estado))
        self.assertEqual(retrato(estado), ([], [], list(ALVO), ["E3", "E5"]))

    # C262: a solução que troca ARQUIVAR(E5) e RETIRAR(E1) também vence
    def test_c262(self):
        estado = apos(self.fase, *SOLUCAO_ALTERNATIVA)
        self.assertTrue(self.fase.objetivo(estado))
        self.assertEqual(retrato(estado), ([], [], list(ALVO), ["E3", "E5"]))

    # C263: lista completa com a pilha cheia de algo ainda não é vitória
    def test_c263(self):
        estado = apos(self.fase, "GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "RETIRAR",
                      "GUARDAR", "ACEITAR")
        self.assertEqual(retrato(estado)[2], list(ALVO))
        self.assertEqual(retrato(estado)[1], ["E5"])
        self.assertFalse(self.fase.objetivo(estado))
        self.assertFalse(self.fase.objetivo(self.fase.estado_inicial()))
        faltando = apos(self.fase, "GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR")
        self.assertFalse(self.fase.objetivo(faltando))

    # C264: a confirmação só existe depois da vitória, em tuplas
    def test_c264(self):
        estado = apos(self.fase, *SOLUCAO[:-1])
        self.assertIsNone(estado.confirmacao())
        self.assertIsNone(self.fase.estado_inicial().confirmacao())
        jogar(self.fase, estado, SOLUCAO[-1])
        self.assertEqual(estado.confirmacao(), ("custodia-fase2", EVIDENCIAS, ALVO, ALVO))
        for campo in estado.confirmacao()[1:]:
            self.assertIsInstance(campo, tuple)
        lote = Fase2(evidencias=EVIDENCIAS, alvo=ALVO, capacidade=3, id_lote="Verídia-Centro")
        self.assertEqual(apos(lote, *SOLUCAO).confirmacao(),
                         ("Verídia-Centro", EVIDENCIAS, ALVO, ALVO))

    # C265: com outro alvo no arquivo, as regras seguem o novo alvo
    def test_c265(self):
        fase = custodia(alvo=["E4", "E2"])
        inicial = fase.estado_inicial()
        self.assertEqual(fase.validar(inicial, acao("ARQUIVAR")), (True, ""))
        self.assertFalse(self._recusa(self.fase.estado_inicial(), "ARQUIVAR")[0])
        self.assertEqual(fase.validar(inicial, acao("ACEITAR")),
                         (False, "E1 não é a próxima da cadeia (esperada: E4)"))
        estado = apos(fase, "ARQUIVAR", "GUARDAR", "ARQUIVAR", "ACEITAR", "RETIRAR", "ARQUIVAR",
                      "ARQUIVAR")
        self.assertTrue(fase.objetivo(estado))
        self.assertEqual(retrato(estado), ([], [], ["E4", "E2"], ["E1", "E3", "E5", "E6"]))

    # C266: sem jogadas é nenhuma transferência válida sem ter vencido
    def test_c266(self):
        casos = (
            (("GUARDAR", "GUARDAR", "GUARDAR"), True),
            (("GUARDAR", "ACEITAR", "ARQUIVAR", "ACEITAR", "ARQUIVAR", "GUARDAR"), True),
            (("GUARDAR", "ACEITAR", "GUARDAR"), False),
            (SOLUCAO, False),
            ((), False),
        )
        for caminho, esperado in casos:
            with self.subTest(caminho=caminho):
                self.assertIs(self.fase.sem_jogadas(apos(self.fase, *caminho)), esperado)
        sem = [c for c in caminhos_alcancaveis(self.fase)
               if self.fase.sem_jogadas(apos(self.fase, *c))]
        self.assertEqual(len(sem), 9)

    # C267: as quatro estruturas são do projeto e o código não usa atalho nenhum
    def test_c267(self):
        estado = self.fase.estado_inicial()
        for nome, classe in (("fila", Fila), ("pilha", Pilha), ("lista", ListaDupla),
                             ("arquivo", ListaDupla)):
            with self.subTest(estrutura=nome):
                self.assertIsInstance(getattr(estado, nome), classe)
                self.assertTrue(classe.__module__.startswith("urna_logica.estruturas."))
        self.assertIsNot(estado.lista, estado.arquivo)
        texto = texto_do_modulo("dominio/fase2.py")
        for proibido in ("deque", "heapq", "bisect", "set("):
            with self.subTest(proibido=proibido):
                self.assertNotIn(proibido, texto)

    # C268: os textos saem do catálogo, com os modelos caractere a caractere
    def test_c268(self):
        modelos = {texto.replace("{", "<").replace("}", ">") for texto in fase2.MENSAGENS.values()}
        esperados = (
            "<item> não é a próxima da cadeia (esperada: <esperada>)",
            "pilha temporária cheia (capacidade <capacidade>)",
            "topo <topo> não é a esperada (<esperada>)", "pilha vazia", "fila vazia",
            "<item> pertence à cadeia; não pode ser arquivada",
            "cadeia completa: <item> não entra na custódia", "<item> já está na custódia",
            "ação desconhecida: <tipo>", "sem jogadas: desfaça ou reinicie", "há solução",
            "sem saída", "esperada: nenhuma (cadeia completa)",
            "política de dominância não vale para a custódia: o estado não tem energia",
            "campo ausente: <campo>", "evidências vazias", "evidência repetida: <id>",
            "alvo com item repetido: <id>", "alvo cita evidência inexistente: <id>",
            "capacidade inválida: <valor>", "Fase 2 — A Central de Triagem")
        for modelo in esperados:
            with self.subTest(modelo=modelo):
                self.assertIn(modelo, modelos)
        frases = ("Os registros foram organizados.",
                  "Agora precisamos movimentar as evidências sem quebrar a sequência de "
                  "processamento.",
                  "Atenção: algumas ações podem ser desfeitas; outras obedecem à ordem de chegada.")
        linhas = [linha for texto in fase2.MENSAGENS.values() for linha in texto.split("\n")]
        for frase in frases:
            with self.subTest(frase=frase):
                self.assertIn(frase, linhas)
        self.assertNotIn("nada a desfazer", modelos)  # esse texto é da SessaoManual
        # Se o catálogo muda, as recusas e os erros de carga mudam junto.
        trocadas = {chave: "@@" + texto for chave, texto in fase2.MENSAGENS.items()}
        with mock.patch.dict(fase2.MENSAGENS, trocadas):
            inicial = self.fase.estado_inicial()
            for tipo in (*TRANSFERENCIAS, "PULAR"):
                ok, motivo = self.fase.validar(inicial, acao(tipo))
                if not ok:
                    self.assertTrue(motivo.startswith("@@"), motivo)
            with self.assertRaises(ErroCustodia) as erro:
                custodia(capacidade=0)
            self.assertTrue(str(erro.exception).startswith("@@"))


if __name__ == "__main__":
    unittest.main()
