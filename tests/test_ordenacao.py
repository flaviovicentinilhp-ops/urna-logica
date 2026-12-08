"""T06 (S11): Bubble, Merge e Quick no lugar, com C e M exatos e os eventos de cada passo."""

import sys
import unittest
from unittest import mock

from tests.apoio_codigo import texto_do_modulo, textos_proibidos
from tests.apoio_registros import (ARQUIVO, ORDEM_ORD03, ORDEM_REGV05, amostra, casos_manuais,
                                   embaralhados, ids, registro)
from tests.test_estrutura import nomes_importados
from urna_logica.algoritmos import ordenacao
from urna_logica.algoritmos.ordenacao import (Contadores, bubble_sort, comparador, conservado,
                                              merge_sort, ordenar, primeiro_erro, quick_sort)
from urna_logica.dominio.registro import (CHAVE_TOTAL, REGRA_AUDITORIA, carregar_registros,
                                          gerar_registros)

ALGORITMOS = ("bubble", "merge", "quick")
FUNCOES = {"bubble": bubble_sort, "merge": merge_sort, "quick": quick_sort}


def por_valor(a, b):
    return (a > b) - (a < b)


def chaves(registros, criterio):
    return [tuple(getattr(r, campo) for campo in criterio) for r in registros]


def por_insercao(registros, criterio):
    """Referência independente dos algoritmos do projeto: inserção simples, uma a uma."""
    saida = []
    for novo in registros:
        i = len(saida)
        while i > 0 and chaves([saida[i - 1]], criterio) > chaves([novo], criterio):
            i -= 1
        saida.insert(i, novo)
    return saida


def adversario(n):
    """Comparador que só decide os valores na hora, para forçar o pior caso (McIlroy, 1999)."""
    sem_valor = n  # ainda não decidido: maior que qualquer decidido
    valor = [sem_valor] * n
    estado = {"proximo": 0, "suspeito": 0}

    def comparar(x, y):
        if valor[x] == sem_valor and valor[y] == sem_valor:
            alvo = x if x == estado["suspeito"] else y
            valor[alvo] = estado["proximo"]
            estado["proximo"] += 1
        if valor[x] == sem_valor:
            estado["suspeito"] = x
        elif valor[y] == sem_valor:
            estado["suspeito"] = y
        return por_valor(valor[x], valor[y])

    return comparar, valor


def profundidade_atual():
    quadro, total = sys._getframe(), 0
    while quadro is not None:
        quadro, total = quadro.f_back, total + 1
    return total


def contar(algoritmo, valores):
    """C e M de ordenar a lista `valores` com o algoritmo, e a lista ordenada."""
    contadores = Contadores()
    copia = list(valores)
    FUNCOES[algoritmo](copia, por_valor, contadores)
    return contadores.comparacoes, contadores.movimentacoes, copia


def medir(registros, criterio, algoritmo, ao_evento=None):
    """Ordena uma cópia e devolve (vetor, C, M)."""
    copia = list(registros)
    contadores = Contadores()
    ordenar(copia, criterio, algoritmo, contadores, ao_evento)
    return copia, contadores.comparacoes, contadores.movimentacoes


def eventos_de(algoritmo, registros, criterio=REGRA_AUDITORIA):
    eventos = []
    vetor, comparacoes, movimentacoes = medir(registros, criterio, algoritmo, eventos.append)
    return eventos, vetor, comparacoes, movimentacoes


class TestOrdenacao(unittest.TestCase):
    # C169: ordena a própria lista, que fica sem erro e com os mesmos registros
    def test_c169(self):
        arquivo = carregar_registros(ARQUIVO)
        auditoria = medir(arquivo, REGRA_AUDITORIA, "merge")[0]
        casos = {
            "vazio": ([], REGRA_AUDITORIA),
            "um elemento": (arquivo[:1], REGRA_AUDITORIA),
            "já ordenado": (auditoria, REGRA_AUDITORIA),
            "inverso": (auditoria[::-1], REGRA_AUDITORIA),
            "todas as zonas 01": ([r._replace(zona="01") for r in gerar_registros(30, 5)],
                                  ("zona",)),
            "zonas repetidas": (arquivo, ("zona",)),
        }
        for nome, (entrada, criterio) in casos.items():
            for algoritmo in ALGORITMOS:
                with self.subTest(caso=nome, algoritmo=algoritmo):
                    v = list(entrada)
                    identidade = id(v)
                    ordenar(v, criterio, algoritmo, Contadores())
                    self.assertEqual(id(v), identidade)
                    self.assertIsNone(primeiro_erro(v, criterio))
                    self.assertTrue(conservado(entrada, v))
                    self.assertEqual(chaves(v, criterio), sorted(chaves(entrada, criterio)))

    # C170: com a chave total, os três dão o mesmo vetor da ordenação por inserção
    def test_c170(self):
        tamanhos = [semente % 40 for semente in range(1, 201)]
        self.assertEqual([i for i, n in enumerate(tamanhos, 1) if n == 0], [40, 80, 120, 160, 200])
        self.assertEqual(tamanhos[39 - 1], 39)
        for semente in range(1, 201):
            base = gerar_registros(semente % 40, semente)
            referencia = por_insercao(base, CHAVE_TOTAL)
            for algoritmo in ALGORITMOS:
                with self.subTest(semente=semente, algoritmo=algoritmo):
                    self.assertEqual(medir(base, CHAVE_TOTAL, algoritmo)[0], referencia)

    # C171: conservado compara os ids ordenados pelo Merge do projeto, com as repetições
    def test_c171(self):
        original = carregar_registros(ARQUIVO)
        trocado = [original[1] if r.id_registro == "VR-0090" else r for r in original]
        self.assertEqual(len(trocado), 12)
        casos = {
            "permutação": (original, embaralhados(), True),
            "vazios": ([], [], True),
            "VR-0007 no lugar de VR-0090": (original, trocado, False),
            "13 itens": (original, original + original[:1], False),
            "11 itens": (original, original[1:], False),
            "mesmos ids, repetições trocadas": (
                [original[0], original[0], original[1]],
                [original[0], original[1], original[1]], False),
        }
        for nome, (antes, depois, esperado) in casos.items():
            with self.subTest(caso=nome):
                self.assertIs(conservado(antes, depois), esperado)
        with mock.patch.object(ordenacao, "merge_sort", wraps=ordenacao.merge_sort) as merge:
            self.assertTrue(conservado(original, embaralhados()))
        ordenados = sorted(ids(original))
        self.assertEqual([chamada.args[0] for chamada in merge.call_args_list],
                         [ordenados, ordenados])

    # C172: o menor i em que v[i] vem depois de v[i+1], ou nada
    def test_c172(self):
        self.assertEqual(primeiro_erro(casos_manuais(), REGRA_AUDITORIA), 0)
        regv05 = embaralhados()
        self.assertEqual(ids(regv05), ORDEM_REGV05)
        self.assertEqual(primeiro_erro(regv05, REGRA_AUDITORIA), 1)
        self.assertEqual(ids(regv05)[1:3], ["VR-0014", "VR-0061"])
        self.assertIsNone(primeiro_erro([], REGRA_AUDITORIA))
        self.assertIsNone(primeiro_erro(regv05[:1], REGRA_AUDITORIA))
        em_ordem = por_insercao(regv05, REGRA_AUDITORIA)
        self.assertIsNone(primeiro_erro(em_ordem, REGRA_AUDITORIA))
        em_ordem[-2:] = em_ordem[-2:][::-1]
        self.assertEqual(primeiro_erro(em_ordem, REGRA_AUDITORIA), len(em_ordem) - 2)
        iguais = [registro(1, "01", "001", "08:00:00"), registro(2, "01", "001", "08:00:00")]
        self.assertIsNone(primeiro_erro(iguais, REGRA_AUDITORIA))

    # C173: os três dão a ordem de auditoria com os contadores de referência
    def test_c173(self):
        esperado = {"bubble": (63, 99), "merge": (27, 88), "quick": (54, 95)}
        for algoritmo, (comparacoes, movimentacoes) in esperado.items():
            with self.subTest(algoritmo=algoritmo):
                vetor, c, m = medir(embaralhados(), REGRA_AUDITORIA, algoritmo)
                self.assertEqual(ids(vetor), ORDEM_ORD03)
                self.assertEqual((c, m), (comparacoes, movimentacoes))

    # C174: cada comparação e cada atribuição de registro conta uma vez
    def test_c174(self):
        casos = (
            ([2, 1], {"bubble": (1, 3), "merge": (1, 4), "quick": (2, 4)}),
            ([7] * 5, {"bubble": (4, 0), "merge": (7, 24), "quick": (5, 1)}),
            ([], {"bubble": (0, 0), "merge": (0, 0), "quick": (0, 0)}),
            ([9], {"bubble": (0, 0), "merge": (0, 0), "quick": (0, 0)}),
            ([1, 2], {"quick": (2, 1)}),  # trocar uma posição com ela mesma não conta
        )
        for valores, esperado in casos:
            for algoritmo, contagem in esperado.items():
                with self.subTest(valores=valores, algoritmo=algoritmo):
                    comparacoes, movimentacoes, ordenada = contar(algoritmo, valores)
                    self.assertEqual((comparacoes, movimentacoes), contagem)
                    self.assertEqual(ordenada, sorted(valores))
        for algoritmo, funcao in FUNCOES.items():
            with self.subTest(acumula=algoritmo):
                contadores = Contadores()
                comparar = mock.Mock(side_effect=por_valor)
                funcao([2, 1], comparar, contadores)
                funcao([2, 1], comparar, contadores)
                self.assertEqual(contadores.comparacoes, comparar.call_count)
                self.assertEqual(contadores.movimentacoes, 2 * contar(algoritmo, [2, 1])[1])

    # C175: o Bubble em ordem faz n - 1 comparações; invertido, o máximo
    def test_c175(self):
        cem = list(range(100))
        self.assertEqual(contar("bubble", cem)[:2], (99, 0))
        self.assertEqual(contar("bubble", cem[::-1])[:2], (4950, 14850))

    # C176: no Merge o número de movimentações só depende de n
    def test_c176(self):
        for n, esperado in ((10, 68), (20, 176), (100, 1344), (1000, 19952), (2000, 43904),
                            (5000, 123616)):
            aleatoria = amostra(n)
            ordenada = medir(aleatoria, CHAVE_TOTAL, "merge")[0]
            for nome, entrada in (("aleatória", aleatoria), ("ordenada", ordenada),
                                  ("inversa", ordenada[::-1])):
                with self.subTest(n=n, entrada=nome):
                    self.assertEqual(medir(entrada, CHAVE_TOTAL, "merge")[2], esperado)

    # C177: o Quick com poucas chaves distintas termina sem estourar a pilha
    def test_c177(self):
        entrada = amostra(5000)
        for algoritmo, esperado in (("quick", (10057, 15171)), ("merge", (48469, 123616))):
            with self.subTest(algoritmo=algoritmo):
                vetor, comparacoes, movimentacoes = medir(entrada, ("zona",), algoritmo)
                self.assertEqual((comparacoes, movimentacoes), esperado)
                self.assertEqual(chaves(vetor, ("zona",)), sorted(chaves(entrada, ("zona",))))
        with self.subTest(caso="pilha O(log n) mesmo no pior caso (DEC-20)"):
            comparar, valor = adversario(600)
            itens = list(range(600))
            contadores = Contadores()
            limite = sys.getrecursionlimit()
            sys.setrecursionlimit(profundidade_atual() + 60)  # recursão só na parte menor cabe
            try:
                quick_sort(itens, comparar, contadores)
            finally:
                sys.setrecursionlimit(limite)
            self.assertEqual([valor[i] for i in itens], sorted(valor))
            self.assertGreater(contadores.comparacoes, 600 * 600 // 8)  # foi mesmo o pior caso

    # C178: os quatro registros manuais saem em ordem de auditoria nos três
    def test_c178(self):
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo):
                vetor = medir(casos_manuais(), REGRA_AUDITORIA, algoritmo)[0]
                self.assertEqual(ids(vetor), ["VR-0001", "VR-0002", "VR-0003", "VR-0004"])

    # C179: com a chave total, o empate de horário se resolve pelo id
    def test_c179(self):
        cinco = casos_manuais() + [registro(5, "01", "001", "08:00:00")]
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo):
                vetor = medir(cinco, CHAVE_TOTAL, algoritmo)[0]
                self.assertEqual(ids(vetor),
                                 ["VR-0001", "VR-0005", "VR-0002", "VR-0003", "VR-0004"])
                self.assertTrue(conservado(cinco, vetor))

    # C180: com critério parcial, os três só concordam na sequência de chaves
    def test_c180(self):
        cinco = casos_manuais() + [registro(5, "01", "001", "08:00:00")]
        vetores = {a: medir(cinco, REGRA_AUDITORIA, a)[0] for a in ALGORITMOS}
        for algoritmo in ("bubble", "merge"):
            with self.subTest(estavel=algoritmo):
                self.assertEqual(ids(vetores[algoritmo])[:2], ["VR-0001", "VR-0005"])
        self.assertEqual(ids(vetores["quick"])[:2], ["VR-0005", "VR-0001"])
        sequencias = [chaves(vetores[a], REGRA_AUDITORIA) for a in ALGORITMOS]
        self.assertEqual(sequencias[0], sequencias[1])
        self.assertEqual(sequencias[0], sequencias[2])

    # C181: algoritmo desconhecido não mexe em nada
    def test_c181(self):
        v = embaralhados()
        antes = list(v)
        contadores = Contadores()
        for nome in ("heap", "Merge", ""):
            with self.subTest(algoritmo=nome):
                with self.assertRaises(ValueError) as captura:
                    ordenar(v, ("zona",), nome, contadores)
                self.assertEqual(str(captura.exception), f"algoritmo desconhecido: {nome}")
                self.assertEqual(v, antes)
                self.assertEqual((contadores.comparacoes, contadores.movimentacoes), (0, 0))

    # C182: um evento "comparar" por comparação e um "mover" por movimentação
    def test_c182(self):
        esperado = {"bubble": (63, 99), "merge": (27, 88), "quick": (54, 95)}
        celula = {"bubble": r"v\[\d+\]", "merge": r"aux\[\d+\]", "quick": r"v\[\d+\]"}
        for algoritmo, (comparacoes, movimentacoes) in esperado.items():
            with self.subTest(algoritmo=algoritmo):
                eventos, _, c, m = eventos_de(algoritmo, embaralhados())
                comparar = [e for e in eventos if e["t"] == "comparar"]
                mover = [e for e in eventos if e["t"] == "mover"]
                self.assertEqual((len(comparar), len(mover)), (comparacoes, movimentacoes))
                self.assertEqual((c, m), (comparacoes, movimentacoes))
                self.assertEqual(len(eventos), len(comparar) + len(mover))
                self.assertTrue(all(sorted(e) == ["a", "b", "t"] for e in comparar))
                self.assertTrue(all(sorted(e) == ["de", "para", "t"] for e in mover))
                for evento in comparar:
                    self.assertRegex(evento["a"], f"^{celula[algoritmo]}$")
                    if algoritmo == "quick":
                        self.assertEqual(evento["b"], "pivo")
                    elif algoritmo == "merge":
                        self.assertRegex(evento["b"], f"^{celula[algoritmo]}$")
                    else:  # o Bubble só compara vizinhos
                        self.assertEqual(evento["b"], f"v[{int(evento['a'][2:-1]) + 1}]")

    # C183: refazer os "mover" sobre o vetor inicial dá o vetor final
    def test_c183(self):
        for algoritmo in ALGORITMOS:
            with self.subTest(algoritmo=algoritmo):
                inicial = embaralhados()
                eventos, final, _, _ = eventos_de(algoritmo, inicial)
                celulas = {f"v[{i}]": r for i, r in enumerate(inicial)}
                for evento in (e for e in eventos if e["t"] == "mover"):
                    celulas[evento["para"]] = celulas[evento["de"]]
                refeito = [celulas[f"v[{i}]"] for i in range(len(inicial))]
                self.assertEqual(refeito, final)
                self.assertEqual(ids(refeito), ORDEM_ORD03)
        movidos = {a: [(e["de"], e["para"]) for e in eventos_de(a, embaralhados())[0]
                       if e["t"] == "mover"] for a in ALGORITMOS}
        with self.subTest(forma="troca pela temporária"):
            for i in range(0, len(movidos["bubble"]), 3):
                (de_i, tmp), (de_j, para_i), (volta, para_j) = movidos["bubble"][i:i + 3]
                self.assertEqual((tmp, volta), ("tmp", "tmp"))
                self.assertEqual((de_i, de_j), (para_i, para_j))
        with self.subTest(forma="cópia do pivô do meio"):
            self.assertEqual(movidos["quick"][0], ("v[5]", "pivo"))
        with self.subTest(forma="cópia para o auxiliar e escrita de volta"):
            self.assertEqual(movidos["merge"][:2], [("v[0]", "aux[0]"), ("v[1]", "aux[1]")])
            for de, para in movidos["merge"]:
                if de.startswith("v["):
                    self.assertEqual(para, f"aux{de[1:]}")
                else:
                    self.assertTrue(de.startswith("aux[") and para.startswith("v["), (de, para))

    # C184: o observador não muda nem o resultado nem a contagem
    def test_c184(self):
        for algoritmo in ALGORITMOS:
            for nome, entrada in (("12 registros", embaralhados()), ("200", amostra(200))):
                with self.subTest(algoritmo=algoritmo, entrada=nome):
                    com = medir(entrada, REGRA_AUDITORIA, algoritmo, [].append)
                    self.assertEqual(medir(entrada, REGRA_AUDITORIA, algoritmo), com)

    # C185: o merge_sort serve a qualquer lista e é estável
    def test_c185(self):
        textos = ["VR-0090", "VR-0007", "VR-0081"]
        mesma = textos
        self.assertIsNone(merge_sort(textos, por_valor))
        self.assertIs(textos, mesma)
        self.assertEqual(textos, ["VR-0007", "VR-0081", "VR-0090"])
        linhas = [{"nome": "a", "tempo": 2.0}, {"nome": "b", "tempo": 0.5},
                  {"nome": "c", "tempo": 2.0}]
        contadores = Contadores()
        merge_sort(linhas, lambda x, y: por_valor(x["tempo"], y["tempo"]), contadores)
        self.assertEqual([linha["nome"] for linha in linhas], ["b", "a", "c"])
        self.assertEqual(contadores.movimentacoes, 10)  # 2·(2 + 3), como em todo n = 3
        self.assertGreater(contadores.comparacoes, 0)
        comparar = comparador(("tempo",))
        self.assertEqual(comparar(mock.Mock(tempo=1), mock.Mock(tempo=2)), -1)

    # C186: só biblioteca padrão, sem subir de camada e sem os atalhos proibidos
    def test_c186(self):
        caminho = "algoritmos/ordenacao.py"
        texto = texto_do_modulo(caminho)
        self.assertEqual(textos_proibidos(texto), [])
        importados = list(nomes_importados(texto, caminho))
        self.assertEqual([n for n in importados
                          if n.split(".")[0] not in sys.stdlib_module_names], [])
        for camada in ("dominio", "interface", "relatorios"):
            self.assertNotIn(f"urna_logica.{camada}", texto)


if __name__ == "__main__":
    unittest.main()
