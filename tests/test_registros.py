"""T06 (S9): o registro e a carga do arquivo da Fase 1, tudo ou nada."""

import unittest

from tests.apoio_registros import (ARQUIVO, CABECALHO, ORDEM_DO_ARQUIVO, arquivo_csv,
                                   com_cabecalho, ids)
from urna_logica.dominio.registro import ErroCarga, Registro, carregar_registros, validar_linhas

CAMPOS = ("id_registro", "zona", "secao", "opcao", "timestamp", "status")
VR_0081 = ("VR-0081", "03", "014", "OPC-2", "18:42:10", "PENDENTE")
LINHA_0081 = ",".join(VR_0081)
# As 12 linhas da tabela do design §5.1, na ordem do arquivo.
TABELA = (
    VR_0081,
    ("VR-0007", "01", "014", "OPC-1", "18:42:10", "CONFERIDO"),
    ("VR-0033", "02", "009", "OPC-3", "17:15:00", "DIVERGENTE"),
    ("VR-0052", "01", "009", "OPC-2", "17:58:30", "PENDENTE"),
    ("VR-0014", "03", "009", "OPC-4", "17:15:00", "CONFERIDO"),
    ("VR-0090", "01", "014", "OPC-3", "17:20:45", "CONFERIDO"),
    ("VR-0061", "02", "014", "OPC-1", "18:05:00", "PENDENTE"),
    ("VR-0045", "03", "014", "OPC-5", "17:40:20", "DIVERGENTE"),
    ("VR-0026", "02", "009", "OPC-2", "18:30:00", "CONFERIDO"),
    ("VR-0072", "01", "009", "OPC-4", "17:05:10", "DIVERGENTE"),
    ("VR-0038", "02", "014", "OPC-5", "17:15:00", "CONFERIDO"),
    ("VR-0019", "03", "009", "OPC-1", "18:42:10", "PENDENTE"),
)


def valores(registro):
    return tuple(getattr(registro, campo) for campo in CAMPOS)


def linha_com(**trocas):
    campos = dict(zip(CAMPOS, VR_0081)) | trocas
    return ",".join(campos[campo] for campo in CAMPOS)


class TestRegistros(unittest.TestCase):
    def recusa(self, texto, mensagem):
        with arquivo_csv(texto) as caminho, self.assertRaises(ErroCarga) as captura:
            carregar_registros(caminho)
        self.assertEqual(str(captura.exception), mensagem)

    def carregar(self, texto):
        with arquivo_csv(texto) as caminho:
            return carregar_registros(caminho)

    # C155: os seis campos de texto, nessa ordem, e a opção é um código OPC-n
    def test_c155(self):
        registro = Registro(*VR_0081)
        self.assertEqual(valores(registro), VR_0081)
        self.assertEqual((registro.zona, registro.secao, registro.opcao), ("03", "014", "OPC-2"))
        self.assertTrue(all(isinstance(getattr(registro, campo), str) for campo in CAMPOS))
        for quantidade in (5, 7):
            with self.subTest(argumentos=quantidade), self.assertRaises(TypeError):
                Registro(*(VR_0081 + ("x",))[:quantidade])

    # C156: o registro é imutável
    def test_c156(self):
        registro = Registro(*VR_0081)
        for campo, valor in zip(CAMPOS, VR_0081):
            with self.subTest(campo=campo):
                with self.assertRaises(AttributeError):
                    setattr(registro, campo, "01")
                self.assertEqual(getattr(registro, campo), valor)

    # C157: o arquivo da Fase 1 dá 12 registros, na ordem das linhas e com ids distintos
    def test_c157(self):
        registros = carregar_registros(ARQUIVO)
        self.assertIsInstance(registros, list)
        self.assertEqual(len(registros), 12)
        self.assertTrue(all(isinstance(registro, Registro) for registro in registros))
        self.assertEqual(ids(registros), ORDEM_DO_ARQUIVO)
        self.assertEqual(len(dict.fromkeys(ids(registros))), 12)
        self.assertEqual(valores(registros[6]),
                         ("VR-0061", "02", "014", "OPC-1", "18:05:00", "PENDENTE"))
        self.assertEqual(tuple(valores(registro) for registro in registros), TABELA)

    # C158: id repetido recusa a carga inteira, citando o primeiro que se repete
    def test_c158(self):
        carregado = carregar_registros(ARQUIVO)
        copia = list(carregado)
        texto = ARQUIVO.read_text(encoding="utf-8").rstrip("\n") + f"\n{LINHA_0081}\n"
        with self.subTest(caso="13ª linha com VR-0081"):
            self.recusa(texto, "id VR-0081 repetido")
        ordem = ("VR-0001", "VR-0002", "VR-0002", "VR-0001")
        with self.subTest(caso="a segunda ocorrência que vem primeiro"):
            self.recusa(com_cabecalho(*(linha_com(id_registro=i) for i in ordem)),
                        "id VR-0002 repetido")
        with self.subTest(caso="o vetor já carregado não muda"):
            self.assertEqual(len(carregado), 12)
            self.assertEqual(carregado, copia)
            self.assertTrue(all(a is b for a, b in zip(carregado, copia)))
        self.assertTrue(issubclass(ErroCarga, ValueError))

    # C159: arquivo vazio ou só com o cabeçalho dá lista vazia
    def test_c159(self):
        for caso, texto in (("0 bytes", ""), ("só o cabeçalho", com_cabecalho()),
                            ("cabeçalho sem quebra de linha", CABECALHO)):
            with self.subTest(caso=caso):
                self.assertEqual(self.carregar(texto), [])

    # C160: um cabeçalho e uma linha válida dão um registro
    def test_c160(self):
        registros = self.carregar(com_cabecalho(LINHA_0081))
        self.assertEqual([valores(registro) for registro in registros], [VR_0081])

    # C161: campo fora do formato recusa tudo, citando a primeira linha inválida
    def test_c161(self):
        formatos = {
            "id_registro": "VR- seguido de 4 algarismos",
            "zona": "2 algarismos",
            "secao": "3 algarismos",
            "opcao": "OPC-1 a OPC-5",
            "timestamp": "HH:MM:SS de 00:00:00 a 23:59:59",
            "status": "PENDENTE, CONFERIDO ou DIVERGENTE",
        }
        casos = (
            ("status", "X"), ("timestamp", "25:00:00"), ("zona", "3"), ("secao", "14"),
            ("opcao", "24"), ("timestamp", "24:00:00"), ("timestamp", "18:60:00"),
            ("timestamp", "18:00:60"), ("timestamp", "8:00:00"), ("id_registro", "VR-81"),
            ("id_registro", "VR-00081"), ("opcao", "OPC-0"), ("opcao", "OPC-6"),
            ("status", "pendente"), ("zona", "003"), ("secao", "0014"),
        )
        for campo, valor in casos:
            with self.subTest(campo=campo, valor=valor):
                self.recusa(com_cabecalho(linha_com(**{campo: valor})),
                            f'linha 2: campo {campo} "{valor}" inválido '
                            f"(esperado: {formatos[campo]})")
        with self.subTest(caso="a primeira linha inválida"):
            self.recusa(com_cabecalho(LINHA_0081, linha_com(id_registro="VR-0002", zona="3"),
                                      linha_com(id_registro="VR-0003", status="X")),
                        'linha 3: campo zona "3" inválido (esperado: 2 algarismos)')
        for horario in ("00:00:00", "23:59:59", "19:09:05"):
            with self.subTest(aceito=horario):
                registros = self.carregar(com_cabecalho(linha_com(timestamp=horario)))
                self.assertEqual(registros[0].timestamp, horario)

    # C162: linha sem 6 campos recusa; linha vazia é ignorada
    def test_c162(self):
        segunda = linha_com(id_registro="VR-0002")
        with self.subTest(caso="5 campos na linha 3"):
            self.recusa(com_cabecalho(LINHA_0081, "VR-0002,03,014,OPC-2,18:42:10"),
                        "linha 3: esperados 6 campos, encontrados 5")
        with self.subTest(caso="7 campos"):
            self.recusa(com_cabecalho(f"{LINHA_0081},extra"),
                        "linha 2: esperados 6 campos, encontrados 7")
        with self.subTest(caso="linha vazia no fim do arquivo da Fase 1"):
            texto = ARQUIVO.read_text(encoding="utf-8").rstrip("\n") + "\n\n"
            self.assertEqual(len(self.carregar(texto)), 12)
        with self.subTest(caso="linha vazia no meio"):
            registros = self.carregar(com_cabecalho(LINHA_0081, "", segunda))
            self.assertEqual(ids(registros), ["VR-0081", "VR-0002"])
        with self.subTest(caso="a linha vazia conta na numeração"):
            self.recusa(com_cabecalho(LINHA_0081, "", "VR-0002"),
                        "linha 4: esperados 6 campos, encontrados 1")

    # C163: cabeçalho diferente recusa a carga
    def test_c163(self):
        esperado = f"cabeçalho esperado: {CABECALHO}"
        casos = (
            "id,zona,secao,opcao,timestamp,status",  # o da tabela do design §5.1
            "id_registro,zona,secao,opcao,timestamp",
            "zona,id_registro,secao,opcao,timestamp,status",
            "ID_REGISTRO,zona,secao,opcao,timestamp,status",
        )
        for cabecalho in casos:
            with self.subTest(cabecalho=cabecalho):
                self.recusa(f"{cabecalho}\n{LINHA_0081}\n", esperado)
        with self.subTest(caso="sem cabeçalho"):
            self.recusa(f"{LINHA_0081}\n", esperado)

    # C164: o mesmo validador serve a linhas lidas de outro arquivo, com a numeração delas
    def test_c164(self):
        linha = ["VR-0107", "02", "021", "OPC-2", "17:50:00", "PENDENTE"]
        with self.subTest(caso="id repetido"), self.assertRaises(ErroCarga) as captura:
            validar_linhas([(14, linha), (15, list(linha))])
        self.assertEqual(str(captura.exception), "id VR-0107 repetido")
        errada = ["VR-0101", "1", "011", "OPC-1", "17:00:00", "PENDENTE"]
        with self.subTest(caso="zona sem zero"), self.assertRaises(ErroCarga) as captura:
            validar_linhas([(9, errada)])
        self.assertEqual(str(captura.exception),
                         'linha 9: campo zona "1" inválido (esperado: 2 algarismos)')
        with self.subTest(caso="5 campos"), self.assertRaises(ErroCarga) as captura:
            validar_linhas([(22, linha[:5])])
        self.assertEqual(str(captura.exception), "linha 22: esperados 6 campos, encontrados 5")
        with self.subTest(caso="linhas certas"):
            registros = validar_linhas([(2, linha), (3, list(VR_0081))])
            self.assertIsInstance(registros, list)
            self.assertEqual([valores(r) for r in registros], [tuple(linha), VR_0081])
            self.assertEqual(validar_linhas([]), [])


if __name__ == "__main__":
    unittest.main()
