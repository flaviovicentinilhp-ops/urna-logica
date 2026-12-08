"""T10: a Fase 5 jogada no domínio, o relatório de encerramento, o selo 5 e o Cofre."""

import unittest
from unittest import mock

from tests.apoio_docs import NOTAS, linhas_da_tarefa, secao_apresentacao
from tests.apoio_fase5 import (ACEITO, CUSTODIA, OBJETIVO, ROTA_COMPLETA, acoes_ate, auditoria,
                               bloqueado, jogar, mover, progresso_com, transferir)
from tests.apoio_lote import (CADEIA, CENTRO, NORTE, TABELA, arquivo_de_lotes, linhas_do_lote,
                              ordenar, selecionar)
from urna_logica.algoritmos.ordenacao import comparador, merge_sort
from urna_logica.dominio.fase5 import carregar_lotes, conferir
from urna_logica.dominio.progresso import Progresso
from urna_logica.relatorios import relatorio_final

ITENS = ("lote aceito", "lote na ordem de auditoria e conservado", "evidências derivadas = 6",
         "cadeia derivada pela regra", "confirmação de custódia", "lista de custódia = cadeia",
         "rota")
COFRE_ABERTO = ("Cofre de Verificação aberto: os cinco selos estão reunidos e a trilha é "
                "consistente.")
SELO = {"t": "selo", "i": 5}
COFRE = {"t": "cofre", "aberto": True}
CONCLUIDA = bloqueado("fase concluída")
EVIDENCIAS = ("E1", "E2", "E3", "E4", "E5", "E6")
CONFIRMACAO = (CENTRO, EVIDENCIAS, tuple(CADEIA), tuple(CADEIA))


def itens(relatorio):
    """{item: (ok, motivo)} do relatório que o estado mostra."""
    return {linha["item"]: (linha["ok"], linha["motivo"]) for linha in relatorio["itens"]}


def falhas(relatorio):
    return {nome: motivo for nome, (ok, motivo) in itens(relatorio).items() if not ok}


def dados_conferidos(**trocas):
    """As seis entradas de `conferir`, tiradas de uma auditoria completa, com `trocas`."""
    sessao = auditoria("ENCERRADA")
    dados = {"lote": sessao.lote, "vetor": sessao.ordenacao["vetor"],
             "evidencias": sessao.evidencias, "cadeia": sessao.cadeia,
             "confirmacao": sessao.confirmacao, "rota": sessao.rota_percorrida()}
    return {**dados, **trocas}


def falhas_de(conferencia):
    return {nome: motivo for nome, ok, motivo in conferencia.itens if not ok}


class TestFase5(unittest.TestCase):
    # C397: o começo da auditoria
    def test_c397(self):
        self.assertEqual(auditoria().estado, {
            "etapa": "LOTE", "lotes": [CENTRO, NORTE], "lote": None, "ordenacao": None,
            "evidencias": None, "cadeia": None, "locais": None, "custodia": None, "rota": None,
            "relatorio": None, "historico": [], "concluida": False})

    # C398: ação de outra etapa é recusada e nada muda
    def test_c398(self):
        casos = (
            ("LOTE", mover("C"), "MOVER", "lote"),
            ("ORDENACAO", transferir("GUARDAR"), "GUARDAR", "ordenação"),
            ("CUSTODIA", ordenar(), "ORDENAR", "custódia"),
            ("ROTA", selecionar(), "SELECIONAR", "rota"),
        )
        for etapa, acao, tipo, nome in casos:
            with self.subTest(etapa=etapa):
                sessao = auditoria(etapa)
                antes = sessao.estado
                motivo = f"ação fora da etapa: {tipo} (etapa atual: {nome})"
                self.assertEqual(sessao.jogar(acao), bloqueado(motivo))
                self.assertEqual(sessao.estado, antes)

    # C399: a custódia começa com E1 a E6, o alvo derivado e a pilha de 3
    def test_c399(self):
        sessao = auditoria("CUSTODIA")
        custodia = sessao.estado["custodia"]
        self.assertEqual(custodia["fila"], list(EVIDENCIAS))
        self.assertEqual((custodia["alvo"], custodia["capacidade"]), (CADEIA, 3))
        motivo = "E1 não é a próxima da cadeia (esperada: E2)"
        self.assertEqual(sessao.jogar(transferir("ACEITAR")), bloqueado(motivo))
        jogar(sessao, *[transferir("GUARDAR")] * 3)
        self.assertEqual(sessao.jogar(transferir("GUARDAR")),
                         bloqueado("pilha temporária cheia (capacidade 3)"))

    # C400: vencida a custódia, sai a confirmação e começa a rota em S3
    def test_c400(self):
        sessao = auditoria("CUSTODIA")
        jogar(sessao, *[transferir(tipo) for tipo in CUSTODIA[:-1]])
        self.assertEqual(sessao.estado["etapa"], "CUSTODIA")
        self.assertIsNone(sessao.confirmacao)
        self.assertEqual(sessao.jogar(transferir("ACEITAR")), ACEITO)
        self.assertEqual(sessao.confirmacao,
                         (CENTRO, EVIDENCIAS, ("E2", "E4", "E1", "E6"), ("E2", "E4", "E1", "E6")))
        estado = sessao.estado
        self.assertEqual(estado["etapa"], "ROTA")
        self.assertEqual((estado["rota"]["posicao"], estado["rota"]["energia"]), ("A", 14))

    # C401: a auditoria inteira dá "consistente" e o selo 5
    def test_c401(self):
        progresso = progresso_com(1, 2, 3, 4)
        sessao = auditoria(progresso=progresso)
        acoes = acoes_ate("ENCERRADA")
        jogar(sessao, *acoes[:-1])
        self.assertEqual(sessao.jogar(acoes[-1]), OBJETIVO)
        relatorio = sessao.estado["relatorio"]
        self.assertIs(relatorio["consistente"], True)
        self.assertEqual([linha["ok"] for linha in relatorio["itens"]], [True] * 7)
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])

    # C402: os 7 itens, na ordem, e "consistente" só com todos certos
    def test_c402(self):
        relatorio = auditoria("ENCERRADA").estado["relatorio"]
        self.assertEqual([linha["item"] for linha in relatorio["itens"]], list(ITENS))
        self.assertEqual([linha["motivo"] for linha in relatorio["itens"]], [""] * 7)
        certa = conferir(**dados_conferidos())
        self.assertEqual([nome for nome, _, _ in certa.itens], list(ITENS))
        self.assertIs(certa.consistente, True)
        rotas = {  # D antes de F, G só com SEQ, locais na ordem e energia que não acaba
            "A-H-F": "movimento 2: porta AUT@FH fechada (requer AUT)",
            "A-C-G": "movimento 2: porta SEQ@CG fechada (requer SEQ)",
            "A-I-J-K-L-H-A-B-D-F": "rota termina fora do objetivo",
            "-".join("AC" * 8): "movimento 15: energia insuficiente",
        }
        for rota, motivo in rotas.items():
            with self.subTest(rota=rota):
                ruim = conferir(**dados_conferidos(rota=rota))
                self.assertEqual(falhas_de(ruim), {"rota": motivo})
                self.assertIs(ruim.consistente, False)

    # C403: confirmação de outro lote deixa o selo 5 pendente, mesmo com a rota certa
    def test_c403(self):
        progresso = progresso_com(1, 2, 3, 4)
        sessao = auditoria("ROTA", progresso=progresso)
        sessao.confirmacao = (NORTE, *sessao.confirmacao[1:])
        self.assertEqual(jogar(sessao, *acoes_ate("ENCERRADA")[-11:]), OBJETIVO)
        relatorio = sessao.estado["relatorio"]
        self.assertIs(relatorio["consistente"], False)
        self.assertEqual(falhas(relatorio), {
            "confirmação de custódia":
                f"confirmação de outro lote: {NORTE} (esperado: {CENTRO})"})
        self.assertEqual(progresso.selos, [1, 2, 3, 4])

    # C404: lista de custódia sem E6
    def test_c404(self):
        progresso = progresso_com(1, 2, 3, 4)
        sessao = auditoria("ROTA", progresso=progresso)
        sessao.confirmacao = (*sessao.confirmacao[:3], ("E2", "E4", "E1"))
        jogar(sessao, *acoes_ate("ENCERRADA")[-11:])
        self.assertEqual(falhas(sessao.estado["relatorio"]), {
            "lista de custódia = cadeia": "lista de custódia ≠ cadeia: falta E6"})
        self.assertEqual(progresso.selos, [1, 2, 3, 4])
        curta = (*CONFIRMACAO[:3], ("E2",))
        self.assertEqual(falhas_de(conferir(**dados_conferidos(confirmacao=curta))), {
            "lista de custódia = cadeia": "lista de custódia ≠ cadeia: faltam E4, E1, E6"})

    # C405: um movimento alterado na rota é pego pelo replay
    def test_c405(self):
        errada = "A-C-E-C-J-I-J-K-L-H-F"
        ruim = conferir(**dados_conferidos(rota=errada))
        self.assertEqual(falhas_de(ruim),
                         {"rota": "movimento 10: porta AUT@FH fechada (requer AUT)"})
        progresso = progresso_com(1, 2, 3, 4)
        sessao = auditoria("ROTA", progresso=progresso)
        with mock.patch.object(sessao, "rota_percorrida", return_value=errada.split("-")):
            jogar(sessao, *acoes_ate("ENCERRADA")[-11:])
        self.assertIs(sessao.estado["relatorio"]["consistente"], False)
        self.assertEqual(progresso.selos, [1, 2, 3, 4])

    # C406: lote, vetor, evidências e cadeia que não batem com a derivação
    def test_c406(self):
        lotes = carregar_lotes()
        so_zona = list(lotes[CENTRO].registros)
        merge_sort(so_zona, comparador(("zona",)))
        certo = dados_conferidos()
        sem_um = [r for r in certo["vetor"] if r.id_registro != "VR-0108"]
        conferida = tuple((*linha[:4], "CONFERIDO") if linha[0] == "VR-0105" else linha
                          for linha in TABELA)
        with arquivo_de_lotes(*linhas_do_lote(CENTRO, conferida)) as caminho:
            menor = carregar_lotes(caminho)[CENTRO]
        casos = (
            ({"lote": lotes[NORTE]}, "lote aceito", "id VR-0107 repetido"),
            ({"vetor": so_zona}, "lote na ordem de auditoria e conservado",
             "VR-0103 (01/013) antes de VR-0109 (01/011): seção"),
            ({"vetor": sem_um}, "lote na ordem de auditoria e conservado",
             "vetor não conserva o lote"),
            ({"lote": menor}, "evidências derivadas = 6",
             "evidências derivadas: 5 (esperado: 6)"),
            ({"cadeia": ("E2", "E4", "E6", "E1")}, "cadeia derivada pela regra",
             "cadeia E2, E4, E6, E1 ≠ derivada E2, E4, E1, E6"),
        )
        for trocas, item, motivo in casos:
            with self.subTest(item=item, motivo=motivo):
                ruim = conferir(**{**certo, **trocas})
                self.assertEqual(falhas_de(ruim)[item], motivo)
                self.assertIs(ruim.consistente, False)

    # C407: o relatório mostra a rota do jogador e as duas buscas exatas em S3
    def test_c407(self):
        relatorio = relatorio_final.montar_relatorio(auditoria("ENCERRADA"))
        jogador = relatorio["jogador"]
        self.assertEqual((jogador["rota"], jogador["movimentos"], jogador["energia_gasta"]),
                         (ROTA_COMPLETA, 11, 11))
        esperadas = {
            "bfs": (11, (1444, 1146, 1145), 13, 26, (474, 66, 161, 104), 1070),
            "dfs": (14, (985, 985, 984), 12, 24, (49, 247, 104, 119), 742),
        }
        texto = relatorio_final.texto_relatorio(relatorio)
        self.assertEqual([busca["algoritmo"] for busca in relatorio["buscas"]], ["bfs", "dfs"])
        for busca in relatorio["buscas"]:
            nome = busca["algoritmo"]
            movimentos, contagens, altura, sem_balanco, rotacoes, primitivas = esperadas[nome]
            with self.subTest(busca=nome):
                self.assertEqual(busca["movimentos"], movimentos)
                self.assertEqual((busca["descobertos"], busca["visitados"], busca["expandidos"]),
                                 contagens)
                self.assertEqual((busca["altura_avl"], busca["altura_sem_balanceamento"]),
                                 (altura, sem_balanco))
                self.assertEqual(tuple(busca["rotacoes"][caso] for caso in
                                       ("LL", "RR", "LR", "RL")), rotacoes)
                self.assertEqual(busca["rotacoes_primitivas"], primitivas)
                self.assertGreater(busca["tempo_ms"], 0)
                linha = next(linha for linha in texto.splitlines()
                             if linha.startswith(f"{nome.upper()} exata em S3"))
                for trecho in (f"{movimentos} movimentos", "/".join(map(str, contagens)),
                               "tempo_ms", f"altura da AVL {altura}",
                               f"({sem_balanco} sem balanceamento)",
                               "LL {}, RR {}, LR {}, RL {}".format(*rotacoes),
                               f"({primitivas} primitivas)"):
                    self.assertIn(trecho, linha)
        self.assertIn(f"{ROTA_COMPLETA} · 11 movimentos · energia gasta 11", texto)
        with mock.patch.object(relatorio_final, "medir", return_value=1.5) as medir:
            relatorio_final.montar_relatorio(auditoria("ENCERRADA"))
        self.assertTrue(medir.call_args_list)
        self.assertEqual({chamada.kwargs["r"] for chamada in medir.call_args_list}, {3})

    # C408: a tabela BFS × DFS entra em ordem fixa e sai ordenada pelo Merge Sort do projeto
    def test_c408(self):
        entradas = []

        def espiao(v, comparar, contadores=None, ao_evento=None):
            entradas.append([(l["cenario"], l["algoritmo"], l["politica"]) for l in v])
            merge_sort(v, comparar, contadores, ao_evento)

        with mock.patch.object(relatorio_final, "merge_sort", espiao):
            tabela = relatorio_final.tabela_bfs_dfs()
        self.assertEqual(entradas, [[(cenario, algoritmo, politica)
                                     for cenario in ("S2", "S3") for algoritmo in ("bfs", "dfs")
                                     for politica in ("exata", "dominancia")]])
        linhas = [(l["cenario"], l["algoritmo"], l["politica"], l["expandidos"]) for l in tabela]
        self.assertEqual(linhas, [
            ("S2", "bfs", "dominancia", 16), ("S2", "dfs", "dominancia", 16),
            ("S2", "bfs", "exata", 35), ("S2", "dfs", "exata", 36),
            ("S3", "bfs", "dominancia", 241), ("S3", "dfs", "dominancia", 330),
            ("S3", "dfs", "exata", 984), ("S3", "bfs", "exata", 1145)])

    # C409: o selo 5 sai uma vez, com os eventos depois dos do último movimento
    def test_c409(self):
        progresso = progresso_com(1, 2, 3, 4)
        sessao = auditoria("ROTA", progresso=progresso)
        acoes = acoes_ate("ENCERRADA")[-11:]
        jogar(sessao, *acoes[:-1])
        eventos = []
        sessao.jogar(acoes[-1], ao_evento=eventos.append)
        self.assertEqual(eventos[0]["t"], "andar")
        self.assertEqual(eventos[-2:], [SELO, COFRE])
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])
        sessao.reiniciar()
        eventos.clear()
        jogar(sessao, *acoes_ate("ENCERRADA"), ao_evento=eventos.append)
        self.assertNotIn(SELO, eventos)
        self.assertNotIn(COFRE, eventos)
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])

    # C410: relatório inconsistente não dá selo nem emite os eventos
    def test_c410(self):
        for trocas in ((NORTE, EVIDENCIAS, tuple(CADEIA), tuple(CADEIA)),
                       (CENTRO, EVIDENCIAS, tuple(CADEIA), ("E2", "E4", "E1"))):
            with self.subTest(confirmacao=trocas):
                progresso = progresso_com(1, 2, 3, 4)
                sessao = auditoria("ROTA", progresso=progresso)
                sessao.confirmacao = trocas
                eventos = []
                jogar(sessao, *acoes_ate("ENCERRADA")[-11:], ao_evento=eventos.append)
                self.assertEqual(progresso.selos, [1, 2, 3, 4])
                self.assertFalse([e for e in eventos if e["t"] in ("selo", "cofre")])

    # C411: encerrada, a fase recusa jogada e desfazer
    def test_c411(self):
        progresso = progresso_com(1, 2, 3, 4)
        sessao = auditoria("ENCERRADA", progresso=progresso)
        antes = sessao.estado
        for acao in (selecionar(), ordenar(), transferir("ACEITAR"), mover("D"), mover("Z")):
            with self.subTest(acao=acao):
                self.assertEqual(sessao.jogar(acao), CONCLUIDA)
        self.assertEqual(sessao.desfazer(), CONCLUIDA)
        self.assertEqual(sessao.estado, antes)
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])

    # C412: reiniciar volta ao lote; os selos ficam
    def test_c412(self):
        progresso = progresso_com(1, 2, 3, 4)
        for etapa in ("ORDENACAO", "CUSTODIA", "ROTA", "ENCERRADA"):
            with self.subTest(etapa=etapa):
                sessao = auditoria(etapa, progresso=progresso)
                antes = list(progresso.selos)
                self.assertEqual(sessao.reiniciar(), ACEITO)
                self.assertEqual(sessao.estado, auditoria().estado)
                self.assertEqual(progresso.selos, antes)
        self.assertEqual(progresso.selos, [1, 2, 3, 4, 5])

    # C413: desfazer só dentro da etapa atual
    def test_c413(self):
        nada = bloqueado("nada a desfazer")
        for etapa in ("LOTE", "ORDENACAO", "CUSTODIA", "ROTA"):
            with self.subTest(etapa=etapa):
                sessao = auditoria(etapa)
                antes = sessao.estado
                self.assertEqual(sessao.desfazer(), nada)
                self.assertEqual(sessao.estado, antes)
        sessao = auditoria("CUSTODIA")
        jogar(sessao, transferir("GUARDAR"), transferir("ACEITAR"))
        self.assertEqual(sessao.desfazer(), ACEITO)
        custodia = sessao.estado["custodia"]
        self.assertEqual((custodia["fila"][0], custodia["pilha"], custodia["lista"]),
                         ("E2", ["E1"], []))
        self.assertEqual(sessao.estado["etapa"], "CUSTODIA")
        sessao = auditoria("ROTA")  # logo depois do ACEITAR que venceu a custódia
        jogar(sessao, mover("C"), mover("E"))
        self.assertEqual(sessao.desfazer(), ACEITO)
        rota = sessao.estado["rota"]
        self.assertEqual((rota["posicao"], rota["energia"]), ("C", 13))

    # C414: na rota, o estado mostra posição, pistas, portas, energia e a cadeia
    def test_c414(self):
        sessao = auditoria("ROTA")
        jogar(sessao, mover("C"), mover("J"))
        estado = sessao.estado
        self.assertEqual(estado["etapa"], "ROTA")
        rota = estado["rota"]
        self.assertEqual((rota["posicao"], rota["energia"]), ("J", 12))
        self.assertEqual((rota["pistas"], rota["portas"]), ([], []))
        self.assertEqual((rota["alcancadas"], rota["faltam"]), (["E2"], ["E4", "E1", "E6"]))
        jogar(sessao, mover("C"), mover("E"))
        self.assertEqual(sessao.estado["rota"]["pistas"], ["SEQ"])
        self.assertEqual(sessao.estado["rota"]["portas"],
                         ["SEQ@CG", "SEQ@DG", "SEQ@EG", "SEQ@GL"])

    # C415: o Cofre abre só com os cinco selos; fechado, diz o que falta
    def test_c415(self):
        casos = (((), "faltam: selos 1, 2, 3, 4, 5"), ((1, 2, 3, 4), "falta: selo 5"),
                 ((1, 2, 3, 5), "falta: selo 4"))
        for selos, falta in casos:
            with self.subTest(selos=selos):
                progresso = Progresso()
                progresso.selos = list(selos)
                self.assertIs(progresso.cofre_aberto(), False)
                self.assertIn(falta, progresso.texto_do_cofre())
                self.assertNotIn("Cofre de Verificação aberto", progresso.texto_do_cofre())
        cheio = progresso_com(1, 2, 3, 4, 5)
        self.assertIs(cheio.cofre_aberto(), True)
        self.assertEqual(cheio.texto_do_cofre(), COFRE_ABERTO)

    # C416: o texto dos selos que faltam, no singular e no plural, em ordem
    def test_c416(self):
        progresso = progresso_com(4, 2)
        self.assertEqual(progresso.faltantes((1, 2, 3, 4, 5)), [1, 3, 5])
        self.assertEqual(progresso.texto_faltantes(progresso.faltantes((5, 3, 1, 2, 4))),
                         "faltam: selos 1, 3, 5")
        self.assertEqual(progresso.texto_faltantes([4]), "falta: selo 4")
        antes = progresso_com(1, 2)
        self.assertEqual(antes.texto_faltantes(antes.faltantes((1, 2, 3, 4))),
                         "faltam: selos 3, 4")
        self.assertIn("faltam: selos 1, 3, 5", progresso.texto_do_cofre())

    # C417: a nota de T10 explica a cadeia, o k, o relatório e a parada do solver
    def test_c417(self):
        secao = secao_apresentacao((NOTAS / "T10.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(secao)
        texto = " ".join(secao.split())
        for assunto in ("DIVERGENTE", "Merge Sort", "(timestamp, id_registro)", "contador `k`",
                        "tamanho da cadeia + 1 = 5", "lote, custódia e rota adulterados",
                        "primeira solução", "ao desenfileirar", "DEC-18"):
            with self.subTest(assunto=assunto):
                self.assertIn(assunto, texto)
        linhas = linhas_da_tarefa("T10")
        self.assertTrue(linhas, "docs/uso_iag.md sem linha de T10")
        for linha in linhas:
            self.assertEqual(len(linha), 6, linha)
            self.assertTrue(all(linha), linha)


if __name__ == "__main__":
    unittest.main()
