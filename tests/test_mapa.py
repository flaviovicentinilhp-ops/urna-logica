"""T02: o mapa como grafo, as regras R1 a R7, a chave do estado e o replay de rotas."""

import copy
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.apoio_codigo import usos_de_ordem_ou_conjunto, usos_no_modulo
from tests.apoio_docs import NOTAS, RAIZ, linhas_da_tarefa, secao_apresentacao
from urna_logica.algoritmos.busca import sucessores
from urna_logica.dominio.mapa import (MENSAGENS, ErroCenario, EstadoMapa, carregar_cenario,
                                      formatar_chave, validar_rota)

DADOS = RAIZ / "urna_logica" / "dados"
COORDENADAS = RAIZ / ".specs" / "features" / "interface-web" / "referencia" / "coordenadas"
PORTAS_S1 = ("AUT@DF", "AUT@EF")


def mover(destino):
    return {"tipo": "MOVER", "destino": destino}


def cenario(vertices, arestas, destino, energia, **campos):
    """Cenário em memória: `vertices` é um texto de ids; `campos` completa o formato da porta P7."""
    pistas = campos.pop("pistas", {})
    mecanismos = campos.pop("mecanismos", {})
    lista = []
    for v in vertices:
        vertice = {"id": v, "nome": f"Local {v}", "descricao": "teste"}
        if v in pistas:
            vertice["pista"] = pistas[v]
        if v in mecanismos:
            vertice["mecanismo"] = mecanismos[v]
        lista.append(vertice)
    return {"id": "teste", "nome": "teste", "vertices": lista,
            "arestas": [list(aresta) for aresta in arestas], "inicio": vertices[0],
            "destino": destino, "energia_inicial": energia, **campos}


# Cenário do critério 50: a pista está atrás da porta que a exige.
PISTA_ATRAS_DA_PORTA = cenario("AB", ["AB"], "B", 3, pistas={"B": "AUT"},
                               requisitos_entrada={"B": "AUT"})
# Cenário do critério 54: o vértice inicial tem pista.
PISTA_NO_INICIO = cenario("AB", ["AB"], "B", 3, pistas={"A": "AUT"},
                          requisitos_entrada={"B": "AUT"})
# Cenário do critério 55: a porta A-B abre pelo mecanismo de H.
MECANISMO = cenario("ABH", ["AB", "AH"], "B", 4, mecanismos={"H": "PAINEL"},
                    portas=[{"aresta": ["A", "B"], "requisito": "PAINEL"}])
# Cenário do critério 56: cadeia E1 em B e E2 em C.
CADEIA = cenario("ABC", ["AB", "AC", "BC"], "C", 4, cadeia=["E1", "E2"],
                 locais_cadeia={"E1": "B", "E2": "C"})
# S2 do design §7.2; o arquivo do cenário só nasce em T08.
S2 = cenario("ABCDEFGH", ["AB", "AC", "AH", "BD", "CE", "CG", "DG", "EG", "DF", "FH"], "F", 8,
             pistas={"D": "AUT", "E": "SEQ"}, mecanismos={"H": "PAINEL"},
             portas=[{"aresta": ["B", "D"], "requisito": "PAINEL"}],
             requisitos_entrada={"F": "AUT", "G": "SEQ"})


def jogar(fase, *destinos, estado=None):
    """Aplica os movimentos, conferindo que cada um é aceito, e devolve o estado final."""
    estado = fase.estado_inicial() if estado is None else estado
    for destino in destinos:
        ok, motivo = fase.validar(estado, mover(destino))
        assert ok, (destino, motivo)
        estado, _ = fase.aplicar(estado, mover(destino))
    return estado


def estados_alcancaveis(fase):
    """Estados que `sucessores` alcança, sem repetição, para as conferências sobre todo o espaço."""
    estados = [fase.estado_inicial()]
    for estado in estados:  # a lista cresce durante o percurso
        for _, novo in sucessores(fase, estado):
            if novo not in estados:
                estados.append(novo)
    return estados


class TestMapa(unittest.TestCase):
    # C39: S0 tem 4 vértices, 3 arestas, a porta AUT@BF e o estado inicial (A,∅,∅,0,4)
    def test_c039(self):
        m = carregar_cenario("s0")
        self.assertEqual(list(m.vertices), ["A", "B", "D", "F"])
        self.assertEqual([list(a) for a in m.arestas], [["A", "B"], ["B", "D"], ["B", "F"]])
        self.assertEqual(list(m.portas), ["AUT@BF"])
        inicial = m.estado_inicial()
        self.assertEqual(inicial, EstadoMapa("A", (), (), 0, 4))
        self.assertEqual(m.chave(inicial), (0, 0, 0, 0, 4))

    # C40: S1 tem os locais, as arestas, as portas e o estado inicial do EP
    def test_c040(self):
        m = carregar_cenario("s1")
        locais = {"A": ("Central de Auditoria", None), "B": ("Arquivo Norte", None),
                  "C": ("Arquivo Sul", None), "D": ("Unidade Leste", "AUT"),
                  "E": ("Unidade Oeste", "SEQ"), "F": ("Centro de Validação", None)}
        self.assertEqual(list(m.vertices), list(locais))
        for v, (nome, pista) in locais.items():
            with self.subTest(vertice=v):
                self.assertEqual(m.nome(v), nome)
                self.assertEqual(m.pista(v), pista)
        self.assertEqual(["".join(a) for a in m.arestas],
                         ["AB", "AC", "BD", "CD", "CE", "DF", "EF"])
        self.assertEqual(tuple(m.portas), PORTAS_S1)
        inicial = m.estado_inicial()
        self.assertEqual(inicial, EstadoMapa("A", (), (), 0, 6))
        self.assertEqual(m.chave(inicial), (0, 0, 0, 0, 6))

    # C41: id, caminho e dicionário montam o mesmo mapa; energia_inicial sobrepõe o arquivo
    def test_c041(self):
        arquivo = DADOS / "cenario_s1.json"
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as pasta:
            copia = Path(pasta) / "outro_nome.json"
            copia.write_text(arquivo.read_text(encoding="utf-8"), encoding="utf-8")
            vias = {"id": carregar_cenario("s1"), "caminho": carregar_cenario(str(copia)),
                    "Path": carregar_cenario(copia), "dicionário": carregar_cenario(dados)}
        base = vias["id"]
        for via, m in vias.items():
            with self.subTest(via=via):
                self.assertEqual(list(m.vertices), list(base.vertices))
                self.assertEqual(list(m.arestas), list(base.arestas))
                self.assertEqual(list(m.portas), list(base.portas))
                self.assertEqual(estados_alcancaveis(m), estados_alcancaveis(base))
                self.assertEqual([m.nome(v) for v in m.vertices],
                                 [base.nome(v) for v in base.vertices])
        with self.subTest(caso="energia 2"):
            m = carregar_cenario("s1", energia_inicial=2)
            self.assertEqual(m.estado_inicial(), EstadoMapa("A", (), (), 0, 2))
        with self.subTest(caso="energia negativa"):
            with self.assertRaises(ErroCenario) as erro:
                carregar_cenario("s1", energia_inicial=-1)
            self.assertEqual(str(erro.exception), "energia inicial inválida: -1")

    # C42: cenário inválido é recusado com uma mensagem que cita o defeito
    def test_c042(self):
        base = cenario("ABD", ["AB", "BD"], "D", 3)

        def alterado(**mudancas):
            dados = copy.deepcopy(base)
            for campo, valor in mudancas.items():
                if valor is None:
                    del dados[campo]
                else:
                    dados[campo] = valor
            return dados

        casos = (
            ("aresta duas vezes", alterado(arestas=base["arestas"] + [["A", "B"]]),
             "aresta repetida: A-B"),
            ("aresta invertida", alterado(arestas=base["arestas"] + [["B", "A"]]),
             "aresta repetida: A-B"),
            ("laço", alterado(arestas=base["arestas"] + [["A", "A"]]), "laço no vértice A"),
            ("porta sem aresta",
             alterado(portas=[{"aresta": ["A", "D"], "requisito": "AUT"}]),
             "porta em aresta inexistente: A-D"),
            ("Z na aresta", alterado(arestas=base["arestas"] + [["A", "Z"]]),
             "id desconhecido: Z"),
            ("Z na porta", alterado(portas=[{"aresta": ["A", "Z"], "requisito": "AUT"}]),
             "id desconhecido: Z"),
            ("Z em requisitos_entrada", alterado(requisitos_entrada={"Z": "AUT"}),
             "id desconhecido: Z"),
            ("Z no início", alterado(inicio="Z"), "id desconhecido: Z"),
            ("Z no destino", alterado(destino="Z"), "id desconhecido: Z"),
            ("vértice repetido",
             alterado(vertices=base["vertices"] + [{"id": "A", "nome": "x", "descricao": "x"}]),
             "vértice repetido: A"),
            ("sem destino", alterado(destino=None), "campo obrigatório ausente: destino"),
        )
        carregar_cenario(base)  # o cenário sem defeito é aceito
        for caso, dados, mensagem in casos:
            with self.subTest(caso=caso):
                with self.assertRaises(ErroCenario) as erro:
                    carregar_cenario(dados)
                self.assertEqual(str(erro.exception), mensagem)

    # C43: x e y das telas de referência; o domínio não depende deles
    def test_c043(self):
        for nome in ("s0", "s1"):
            with self.subTest(cenario=nome):
                dados = json.loads((DADOS / f"cenario_{nome}.json").read_text(encoding="utf-8"))
                referencia = json.loads(
                    (COORDENADAS / f"{nome}.json").read_text(encoding="utf-8"))
                posicoes = {v["id"]: [v["x"], v["y"]] for v in dados["vertices"]}
                self.assertEqual(posicoes, referencia)
                for v in dados["vertices"]:
                    self.assertIs(type(v["x"]), int)
                    self.assertIs(type(v["y"]), int)
                    self.assertTrue(0 <= v["x"] <= 1200 and 0 <= v["y"] <= 800, v)
                sem = copy.deepcopy(dados)
                for v in sem["vertices"]:
                    del v["x"], v["y"]
                com_xy, sem_xy = carregar_cenario(dados), carregar_cenario(sem)
                estados = estados_alcancaveis(com_xy)
                self.assertEqual(estados_alcancaveis(sem_xy), estados)
                self.assertEqual([sem_xy.chave(s) for s in estados],
                                 [com_xy.chave(s) for s in estados])
        s0 = json.loads((DADOS / "cenario_s0.json").read_text(encoding="utf-8"))
        self.assertEqual({v["id"]: (v["x"], v["y"]) for v in s0["vertices"]},
                         {"A": (100, 300), "B": (600, 300), "D": (600, 500), "F": (1100, 300)})
        fora = copy.deepcopy(s0)
        fora["vertices"][0]["x"] = 1300
        with self.assertRaises(ErroCenario) as erro:
            carregar_cenario(fora)
        self.assertEqual(str(erro.exception), "coordenada fora da caixa: A")

    # C44: grafo não dirigido com os vizinhos em ordem crescente de id
    def test_c044(self):
        m = carregar_cenario("s1")
        dados = json.loads((DADOS / "cenario_s1.json").read_text(encoding="utf-8"))
        invertido = copy.deepcopy(dados)
        invertido["vertices"].reverse()
        invertido["arestas"] = [[v, u] for u, v in reversed(dados["arestas"])]
        for fase in (m, carregar_cenario(invertido)):
            with self.subTest(arestas=fase.arestas):
                self.assertEqual(list(fase.vizinhos("A")), ["B", "C"])
                self.assertEqual(list(fase.vizinhos("C")), ["A", "D", "E"])
                self.assertEqual(list(fase.vizinhos("F")), ["D", "E"])
        for u in m.vertices:
            for v in m.vizinhos(u):
                self.assertIn(u, m.vizinhos(v))

    # C45: o requisito de entrada vira porta em toda aresta incidente
    def test_c045(self):
        self.assertEqual(tuple(carregar_cenario("s1").portas), PORTAS_S1)
        invertida = cenario("DF", ["FD"], "F", 2, requisitos_entrada={"F": "AUT"})
        self.assertEqual(tuple(carregar_cenario(invertida).portas), ("AUT@DF",))
        dados = json.loads((DADOS / "cenario_s1.json").read_text(encoding="utf-8"))
        so_df = {**dados, "requisitos_entrada": {},
                 "portas": [{"aresta": ["D", "F"], "requisito": "AUT"}]}
        # caso forte: com a porta só em D-F, a rota-armadilha A-C-E-F passaria
        self.assertTrue(validar_rota(carregar_cenario(so_df), "A-C-E-F")[0])
        self.assertFalse(validar_rota(carregar_cenario("s1"), "A-C-E-F")[0])

    # C46: chave (índice da posição, máscara de P, máscara de L, k, energia)
    def test_c046(self):
        s0, s1 = carregar_cenario("s0"), carregar_cenario("s1")
        casos = (
            (s0, EstadoMapa("D", ("AUT",), ("AUT@BF",), 0, 2), (2, 1, 1, 0, 2)),
            (s1, EstadoMapa("E", ("SEQ",), (), 0, 2), (4, 2, 0, 0, 2)),
            (s1, EstadoMapa("D", ("AUT",), PORTAS_S1, 0, 4), (3, 1, 3, 0, 4)),
        )
        for fase, estado, chave in casos:
            with self.subTest(estado=estado):
                self.assertEqual(fase.chave(estado), chave)

    # C47: estado_da_chave desfaz a chave
    def test_c047(self):
        s0, s1 = carregar_cenario("s0"), carregar_cenario("s1")
        casos = (
            (s1, (3, 1, 3, 0, 4), EstadoMapa("D", ("AUT",), PORTAS_S1, 0, 4)),
            (s0, (2, 1, 1, 0, 2), EstadoMapa("D", ("AUT",), ("AUT@BF",), 0, 2)),
        )
        for fase, chave, estado in casos:
            with self.subTest(chave=chave):
                self.assertEqual(fase.estado_da_chave(chave), estado)
        for fase in (s0, s1, carregar_cenario(CADEIA), carregar_cenario(S2)):
            for estado in estados_alcancaveis(fase):
                self.assertEqual(fase.estado_da_chave(fase.chave(estado)), estado)

    # C48: mover B e D em S1 coleta a pista e abre as portas na chegada
    def test_c048(self):
        m = carregar_cenario("s1")
        estado = m.estado_inicial()
        esperados = (("B", EstadoMapa("B", (), (), 0, 5)),
                     ("D", EstadoMapa("D", ("AUT",), PORTAS_S1, 0, 4)))
        for destino, esperado in esperados:
            with self.subTest(destino=destino):
                self.assertEqual(m.validar(estado, mover(destino))[0], True)
                estado, _ = m.aplicar(estado, mover(destino))
                self.assertEqual(estado, esperado)

    # C49: sem conexão, id fora do cenário e ação desconhecida, sem exceção
    def test_c049(self):
        m = carregar_cenario("s1")
        inicial = m.estado_inicial()
        casos = ((mover("F"), "sem conexão"), (mover("Z"), "sem conexão"),
                 ({"tipo": "PULAR"}, "ação desconhecida: PULAR"))
        for acao, motivo in casos:
            with self.subTest(acao=acao):
                self.assertEqual(m.validar(inicial, acao), (False, motivo))

    # C50: a porta é conferida com o estado de origem, e o estado não muda
    def test_c050(self):
        m = carregar_cenario(PISTA_ATRAS_DA_PORTA)
        inicial = m.estado_inicial()
        self.assertEqual(m.validar(inicial, mover("B")),
                         (False, "porta AUT@AB fechada (requer AUT)"))
        self.assertEqual(inicial, EstadoMapa("A", (), (), 0, 3))
        self.assertEqual(m.estado_inicial(), inicial)

    # C51: cada movimento custa 1 de energia
    def test_c051(self):
        m = carregar_cenario("s1", energia_inicial=1)
        estado = m.estado_inicial()
        self.assertTrue(m.validar(estado, mover("B"))[0])
        estado, _ = m.aplicar(estado, mover("B"))
        self.assertEqual(estado, EstadoMapa("B", (), (), 0, 0))
        self.assertEqual(m.validar(estado, mover("D")), (False, "energia insuficiente"))
        self.assertEqual(estado, EstadoMapa("B", (), (), 0, 0))
        self.assertEqual(validar_rota(m, "A-B-D"),
                         (False, 2, "energia insuficiente", EstadoMapa("B", (), (), 0, 0)))

    # C52: a porta fechada é relatada antes da falta de energia
    def test_c052(self):
        m = carregar_cenario("s0", energia_inicial=3)
        estado = jogar(m, "B", "A", "B")
        self.assertEqual(estado, EstadoMapa("B", (), (), 0, 0))
        self.assertEqual(m.validar(estado, mover("F")),
                         (False, "porta AUT@BF fechada (requer AUT)"))

    # C53: em S1, SEQ entra em P e nenhuma porta abre
    def test_c053(self):
        self.assertEqual(jogar(carregar_cenario("s1"), "C", "E"),
                         EstadoMapa("E", ("SEQ",), (), 0, 4))

    # C54: a pista do vértice inicial já vale
    def test_c054(self):
        m = carregar_cenario(PISTA_NO_INICIO)
        self.assertEqual(m.estado_inicial(), EstadoMapa("A", ("AUT",), ("AUT@AB",), 0, 3))
        self.assertTrue(m.validar(m.estado_inicial(), mover("B"))[0])

    # C55: o mecanismo abre as portas que o exigem
    def test_c055(self):
        m = carregar_cenario(MECANISMO)
        self.assertEqual(m.validar(m.estado_inicial(), mover("B")),
                         (False, "porta PAINEL@AB fechada (requer PAINEL)"))
        estado = jogar(m, "H", "A")
        self.assertTrue(m.validar(estado, mover("B"))[0])
        self.assertIn("PAINEL@AB", estado.portas)
        self.assertEqual(estado.pistas, ())

    # C56: k sobe só no local da vez
    def test_c056(self):
        m = carregar_cenario(CADEIA)
        self.assertEqual(jogar(m, "C").k, 0)
        self.assertEqual(jogar(m, "C", "B").k, 1)
        fim = jogar(m, "C", "B", "C")
        self.assertEqual(fim.k, 2)
        self.assertTrue(m.objetivo(fim))

    # C57: objetivo exige destino, pistas pedidas e cadeia completa
    def test_c057(self):
        m = carregar_cenario("s1")
        self.assertTrue(m.objetivo(EstadoMapa("F", ("AUT",), PORTAS_S1, 0, 3)))
        sem_seq = carregar_cenario(cenario("AF", ["AF"], "F", 2, requisitos_objetivo=["SEQ"]))
        self.assertFalse(sem_seq.objetivo(jogar(sem_seq, "F")))
        sem_cadeia = carregar_cenario(CADEIA)
        self.assertFalse(sem_cadeia.objetivo(jogar(sem_cadeia, "C")))

    # C58: o registro de desfazer é o estado anterior, e o estado é imutável
    def test_c058(self):
        m = carregar_cenario("s1")
        estado = m.estado_inicial()
        novo, registro = m.aplicar(estado, mover("B"))
        self.assertEqual(registro, estado)
        self.assertEqual(estado, EstadoMapa("A", (), (), 0, 6))
        self.assertEqual(m.desfazer(novo, registro), estado)
        for campo in ("pos", "pistas", "portas", "k", "energia"):
            with self.subTest(campo=campo):
                with self.assertRaises(AttributeError):
                    setattr(estado, campo, None)

    # C59: candidatas são os vizinhos; sucessores são só as aceitas, na mesma ordem
    def test_c059(self):
        s0, s1 = carregar_cenario("s0"), carregar_cenario("s1")
        self.assertEqual(list(s1.acoes_candidatas(s1.estado_inicial())), [mover("B"), mover("C")])
        casos = (
            (s0, EstadoMapa("B", (), (), 0, 3), ["A", "D"]),
            (s1, EstadoMapa("E", ("SEQ",), (), 0, 4), ["C"]),
            (carregar_cenario(PISTA_ATRAS_DA_PORTA), None, []),
        )
        for fase, estado, destinos in casos:
            estado = fase.estado_inicial() if estado is None else estado
            with self.subTest(estado=estado):
                pares = list(sucessores(fase, estado))
                self.assertEqual([acao for acao, _ in pares], [mover(v) for v in destinos])
                for acao, novo in pares:
                    self.assertEqual(novo, fase.aplicar(estado, acao)[0])

    # C60: o replay diz em que movimento e por que a rota falha
    def test_c060(self):
        s0, s1 = carregar_cenario("s0"), carregar_cenario("s1")
        self.assertEqual(validar_rota(s0, "A-B-F"),
                         (False, 2, "porta AUT@BF fechada (requer AUT)",
                          EstadoMapa("B", (), (), 0, 3)))
        self.assertEqual(validar_rota(s1, "A-C-E-F"),
                         (False, 3, "porta AUT@EF fechada (requer AUT)",
                          EstadoMapa("E", ("SEQ",), (), 0, 4)))
        self.assertEqual(validar_rota(s1, "A-B"),
                         (False, None, "rota termina fora do objetivo",
                          EstadoMapa("B", (), (), 0, 5)))
        for rota in ("A-B-D-F", "A-C-D-F", "A-B-D-B-D-F", ["A", "B", "D", "F"]):
            with self.subTest(rota=rota):
                ok, movimento, motivo, fim = validar_rota(s1, rota)
                self.assertEqual((ok, movimento, motivo), (True, None, None))
                self.assertEqual(fim.pos, "F")
        self.assertEqual(validar_rota(s1, "A-B-D-B-D-F")[3].energia, 1)
        curto = carregar_cenario("s1", energia_inicial=2)
        self.assertEqual(validar_rota(curto, "A-B-D-F")[:3], (False, 3, "energia insuficiente"))

    # C61: a rota tem de começar no início
    def test_c061(self):
        ok, movimento, motivo, _ = validar_rota(carregar_cenario("s0"), "B-D")
        self.assertEqual((ok, movimento, motivo), (False, 0, "rota não começa em A"))

    # C62: depois do objetivo não há mais movimento
    def test_c062(self):
        ok, movimento, motivo, _ = validar_rota(carregar_cenario("s1"), "A-B-D-F-D")
        self.assertEqual((ok, movimento, motivo), (False, 4, "fase concluída"))

    # C63: sem exigir o objetivo, um prefixo válido é aceito
    def test_c063(self):
        self.assertEqual(
            validar_rota(carregar_cenario("s1"), "A-B", exigir_objetivo=False),
            (True, None, None, EstadoMapa("B", (), (), 0, 5)))

    # C64: os eventos saem na ordem e refazem o estado novo
    def test_c064(self):
        m = carregar_cenario("s1")
        origem = jogar(m, "B")
        eventos = []
        novo, registro = m.aplicar(origem, mover("D"), ao_evento=eventos.append)
        self.assertEqual(eventos, [
            {"t": "andar", "de": "B", "para": "D", "energia": 4}, {"t": "pista", "id": "AUT"},
            {"t": "porta", "id": "AUT@DF"}, {"t": "porta", "id": "AUT@EF"}])
        self.assertEqual(m.aplicar(origem, mover("D"))[0], novo)
        volta = []
        self.assertEqual(m.desfazer(novo, registro, ao_evento=volta.append), origem)
        self.assertEqual(volta, [{"t": "andar", "de": "D", "para": "B", "energia": 5}])
        de_novo = []
        m.aplicar(jogar(m, "B", estado=novo), mover("D"), ao_evento=de_novo.append)
        self.assertEqual([e["t"] for e in de_novo], ["andar"])

        mecanismo = carregar_cenario(MECANISMO)
        eventos = []
        mecanismo.aplicar(mecanismo.estado_inicial(), mover("H"), ao_evento=eventos.append)
        self.assertEqual(eventos[1:], [{"t": "mecanismo", "id": "PAINEL"},
                                       {"t": "porta", "id": "PAINEL@AB"}])
        cadeia = carregar_cenario(CADEIA)
        eventos = []
        cadeia.aplicar(cadeia.estado_inicial(), mover("B"), ao_evento=eventos.append)
        self.assertEqual(eventos[1:], [{"t": "cadeia", "evidencia": "E1", "k": 1}])

        for dados in ("s1", S2, MECANISMO, CADEIA):
            fase = carregar_cenario(dados)
            for estado in estados_alcancaveis(fase):
                for acao, esperado in sucessores(fase, estado):
                    eventos = []
                    fase.aplicar(estado, acao, ao_evento=eventos.append)
                    self.assertEqual(refazer(estado, eventos), esperado)
                    tipos = [e["t"] for e in eventos]
                    ordem = ["andar", "pista", "mecanismo", "porta", "cadeia"]
                    self.assertEqual(tipos, [t for t in ordem for _ in range(tipos.count(t))])
                    portas = [e["id"] for e in eventos if e["t"] == "porta"]
                    self.assertEqual(portas, sorted(portas))

    # C65: rótulo e chave em texto
    def test_c065(self):
        s1 = carregar_cenario("s1")
        casos = (
            (s1, ("B", "D"), "(D,{AUT},e4)"),
            (s1, (), "(A,∅,e6)"),
            (carregar_cenario(MECANISMO), ("H",), "(H,∅,L={PAINEL@AB},e3)"),
            (carregar_cenario(S2), ("H", "A", "B", "D", "B", "A", "H"),
             "(H,{AUT},L={AUT@DF,AUT@FH,PAINEL@BD},e1)"),
            (carregar_cenario(CADEIA), ("C", "B"), "(B,∅,k1,e2)"),
            (s1, ("C", "E", "C", "D"), "(D,{AUT,SEQ},e2)"),
        )
        for fase, rota, texto in casos:
            with self.subTest(texto=texto):
                self.assertEqual(fase.rotulo(jogar(fase, *rota)), texto)
        self.assertEqual(formatar_chave((2, 1, 1, 0, 2)), "(2,1,1,0,2)")

    # C66: todo motivo de recusa sai do catálogo, e a abertura é a do EP
    def test_c066(self):
        self.assertEqual(
            MENSAGENS["abertura"],
            "As evidências estão organizadas, mas a trilha entre os locais foi fragmentada. "
            "Há caminhos alternativos, conexões interrompidas e passagens que dependem de pistas "
            "já coletadas. Reconstrua a rota sem se perder no mapa.")

        def recusas():
            s1 = carregar_cenario("s1")
            for acao in (mover("F"), mover("Z"), {"tipo": "PULAR"}):
                yield s1.validar(s1.estado_inicial(), acao)[1]
            atras = carregar_cenario(PISTA_ATRAS_DA_PORTA)
            yield atras.validar(atras.estado_inicial(), mover("B"))[1]
            curto = carregar_cenario("s1", energia_inicial=1)
            yield curto.validar(jogar(curto, "B"), mover("D"))[1]
            s0 = carregar_cenario("s0", energia_inicial=3)
            yield s0.validar(jogar(s0, "B", "A", "B"), mover("F"))[1]
            for fase, rota in ((carregar_cenario("s0"), "A-B-F"), (s1, "A-C-E-F"), (s1, "A-B"),
                               (carregar_cenario("s1", energia_inicial=2), "A-B-D-F"),
                               (carregar_cenario("s0"), "B-D")):
                yield validar_rota(fase, rota)[2]

        modelos = [".+".join(re.escape(parte) for parte in re.split(r"\{\w+\}", modelo))
                   for chave, modelo in MENSAGENS.items() if chave != "abertura"]
        motivos = list(recusas())
        for motivo in motivos:
            with self.subTest(motivo=motivo):
                self.assertTrue(any(re.fullmatch(modelo, motivo) for modelo in modelos))
        # trocar o catálogo troca os motivos: nenhum texto está solto no código
        trocado = {chave: f"[{chave}] " + modelo for chave, modelo in MENSAGENS.items()}
        with mock.patch.dict(MENSAGENS, trocado):
            for motivo in recusas():
                with self.subTest(trocado=motivo):
                    self.assertTrue(motivo.startswith("["), motivo)

    # C67: sem sorted, sort ou conjunto no mapa e na busca
    def test_c067(self):
        casos = (("sorted(x)\n", 1), ("x.sort()\n", 1), ("set()\n", 1), ("frozenset(x)\n", 1),
                 ("a = {1, 2}\n", 1), ("a = {v for v in b}\n", 1), ("a = {1: 2}\n", 0),
                 ("a = {}\n", 0), ("a = x.settings\n", 0))
        for texto, esperado in casos:
            with self.subTest(texto=texto.strip()):
                self.assertEqual(len(usos_de_ordem_ou_conjunto(texto)), esperado)
        for modulo in ("dominio/mapa.py", "algoritmos/busca.py"):
            with self.subTest(modulo=modulo):
                self.assertEqual(usos_no_modulo(modulo), [])

    # C68: nota de T02 e linha de T02 no registro de IAG
    def test_c068(self):
        secao = secao_apresentacao((NOTAS / "T02.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        for assunto in ("não dirigido", "DEC-09", "lista de adjacência", "O(V+E)", "O(grau)",
                        "R1", "R2", "R3", "R4", "R5", "R6", "R7", "D antes de F", "chave",
                        "I1", "I2", "I3", "I4", "urna_logica/dominio/mapa.py"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, secao)
        linhas = linhas_da_tarefa("T02")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T02")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(all(linha), linha)


def refazer(estado, eventos):
    """Aplica os eventos sobre o estado anterior, como a tela fará (design §11.5)."""
    pos, pistas, portas, k, energia = estado
    for evento in eventos:
        if evento["t"] == "andar":
            pos, energia = evento["para"], evento["energia"]
        elif evento["t"] == "pista":
            pistas = tuple(sorted({*pistas, evento["id"]}))
        elif evento["t"] == "porta":
            portas = tuple(sorted({*portas, evento["id"]}))
        elif evento["t"] == "cadeia":
            k = evento["k"]
    return EstadoMapa(pos, pistas, portas, k, energia)


if __name__ == "__main__":
    unittest.main()
