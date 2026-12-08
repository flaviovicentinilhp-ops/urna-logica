"""API do jogo (design §11.4): um jogador por processo, com o domínio atrás de uma trava única.

A API só confere o protocolo e converte para JSON; quem decide qualquer regra é o domínio.
"""

import functools
import threading
import time
from pathlib import Path

from urna_logica.algoritmos.busca import POLITICAS, bfs, dfs, dfs_iterativa
from urna_logica.algoritmos.embaralhamento import embaralhar
from urna_logica.algoritmos.ordenacao import (Contadores, comparar_valores, conservado,
                                              merge_sort, ordenar)
from urna_logica.dominio import fase1 as dominio_fase1
from urna_logica.dominio import fase2 as dominio_fase2
from urna_logica.dominio import fase4 as dominio_fase4
from urna_logica.dominio import fase5 as dominio_fase5
from urna_logica.dominio import instrucoes as dominio_instrucoes
from urna_logica.dominio import mapa as dominio_mapa
from urna_logica.dominio.progresso import NOMES_SELOS, SELOS, Progresso
from urna_logica.dominio.registro import gerar_registros
from urna_logica.dominio.sessao import SessaoManual
from urna_logica.interface.web import eventos
from urna_logica.interface.web.eventos import Coletor
from urna_logica.relatorios import relatorio_final

# Resultados lê o repositório (L7: o servidor das capturas roda numa pasta temporária)
RAIZ = Path(__file__).resolve().parents[3]
BENCHMARK = RAIZ / "docs" / "relatorio" / "benchmark.json"
USO_IAG = RAIZ / "docs" / "uso_iag.md"

FASES = ("1", "2", "3", "4", "5")
COMANDOS = ("iniciar", "acao", "desfazer", "reiniciar")
COMANDOS_SO_DELA = {"2": ("dica",)}
ESTADOS = {1: eventos.estado_da_fase1, 2: eventos.estado_da_fase2, 3: eventos.estado_do_mapa,
           4: eventos.estado_da_fase4, 5: eventos.estado_da_fase5}
MAXIMO_DE_REGISTROS = 5000  # o maior n de /api/ordenar
MAXIMO_ANIMADO = 16  # com mais registros a tela não anima (design §11.4)
MAPAS_JOGAVEIS = ("s0", "s1", "s2")
CENARIOS = (*MAPAS_JOGAVEIS, "s3")  # o S3 a Fase 5 monta; o Resolver também o usa
CENARIOS_DO_RESOLVER = (*CENARIOS, "custodia")
ALGORITMOS = {"bfs": bfs, "dfs": dfs, "dfs_iterativa": dfs_iterativa}
MENSAGENS = {"fase_nao_iniciada": "fase {numero} não iniciada"}
ROTAS = {
    "/api/estado": ("GET", "_estado"),
    "/api/progresso/salvar": ("POST", "_salvar"),
    "/api/progresso/carregar": ("POST", "_carregar"),
    "/api/ordenar": ("POST", "_ordenar"),
    "/api/resolver": ("POST", "_resolver"),
    "/api/sair": ("POST", "_sair"),
    "/api/resultados": ("GET", "_resultados"),
}


class Api:
    def __init__(self, progresso=None):
        self.progresso = Progresso() if progresso is None else progresso
        self.encerrar = False  # o servidor para depois de responder a POST /api/sair
        self._trava = threading.Lock()  # o servidor atende em várias threads
        self._partidas = {}  # número da fase -> SessaoManual
        self._ultimas = {}  # número da fase -> {"estado", "saidas"} da última resposta
        self._execucoes = []  # as buscas do Resolver neste processo, na ordem em que rodaram
        self._relatorio = None  # o da última auditoria encerrada neste processo

    def metodo(self, caminho):
        """O método da rota, ou None se ela não existe."""
        rota = _rota(caminho)
        return None if rota is None else rota[0]

    def tratar(self, metodo, caminho, corpo):
        """(status HTTP, resposta). `corpo` é o objeto JSON do POST, vazio no GET."""
        _, tratador, argumentos = _rota(caminho)
        with self._trava:
            return getattr(self, tratador)(corpo, *argumentos)

    # Campanha

    def _estado(self, _corpo):
        progresso = self.progresso
        faltam = progresso.faltantes(SELOS)
        # só com o Cofre aberto há o que ler nele
        cofre = {"cofre_texto": progresso.texto_do_cofre()} if progresso.cofre_aberto() else {}
        return 200, {**cofre, 
            "ok": True,
            "motivo": "",
            "selos": list(progresso.selos),
            "nomes_selos": list(NOMES_SELOS),
            "fase5_liberada": progresso.fase5_liberada(),
            "fase5_motivo": progresso.motivo_da_trava() or "",
            "cofre_aberto": progresso.cofre_aberto(),
            "cofre_motivo": progresso.texto_faltantes(faltam) if faltam else "",
            "fases": {str(numero): self._ultimas.get(numero) for numero in range(1, 6)},
        }

    def _salvar(self, corpo):
        return self._arquivo_de_progresso(corpo, self.progresso.salvar_como)

    def _carregar(self, corpo):
        resposta = self._arquivo_de_progresso(corpo, self.progresso.carregar_como)
        auditoria = self._partidas.get(5)
        sem_selo = auditoria is not None and auditoria.concluida and 5 not in self.progresso.selos
        # a auditoria só existe com os selos 1 a 4, e a encerrada, com o selo que ela deu
        if not self.progresso.fase5_liberada() or sem_selo:
            self._partidas.pop(5, None)
            self._ultimas.pop(5, None)
        return resposta

    def _arquivo_de_progresso(self, corpo, operacao):
        recusa = _campo_fora_do_contrato(corpo, ("nome",))
        if recusa:
            return recusa
        if not isinstance(corpo.get("nome"), str):
            return _invalido("nome")
        ok, mensagem = operacao(corpo["nome"])
        return 200, {"ok": ok, "motivo": "" if ok else mensagem,
                     "aviso": mensagem if ok else "", "selos": list(self.progresso.selos)}

    def _sair(self, corpo):
        recusa = _campo_fora_do_contrato(corpo, ())
        if recusa:
            return recusa
        self.encerrar = True
        return 200, {"ok": True, "motivo": ""}

    # Ordenação avulsa: os 12 registros da Fase 1 ou n gerados, embaralhados pela semente

    def _ordenar(self, corpo):
        recusa = _campo_fora_do_contrato(corpo, ("algoritmo", "criterio", "seed", "n", "eventos"))
        if recusa:
            return recusa
        algoritmo, criterio = corpo.get("algoritmo"), corpo.get("criterio")
        seed, n, com_eventos = corpo.get("seed"), corpo.get("n"), corpo.get("eventos", False)
        if algoritmo not in dominio_fase1.NOMES_DOS_ALGORITMOS:
            return _invalido("algoritmo")
        if dominio_fase1.motivo_do_criterio(criterio) is not None:
            return _invalido("criterio")
        if not _natural(seed):
            return _invalido("seed")
        if n is not None and not (_natural(n) and n <= MAXIMO_DE_REGISTROS):
            return _invalido("n")
        if not isinstance(com_eventos, bool):
            return _invalido("eventos")
        origem = list(dominio_fase1.Fase1().registros()) if n is None else gerar_registros(n, seed)
        if com_eventos and len(origem) > MAXIMO_ANIMADO:
            return 400, {"ok": False, "motivo": f"animação limitada a {MAXIMO_ANIMADO} registros"}
        inicial = embaralhar(origem, seed)
        vetor, contadores = list(inicial), Contadores()
        comeco = time.perf_counter()  # sem observador: o tempo é o da ordenação pura
        ordenar(vetor, criterio, algoritmo, contadores)
        tempo_ms = (time.perf_counter() - comeco) * 1000
        coletor = Coletor()
        if com_eventos:
            ordenar(list(inicial), criterio, algoritmo, ao_evento=coletor)  # de novo, narrando
        return 200, {"ok": True, "motivo": "",
                     "vetor_inicial": eventos.registros(inicial),
                     "vetor": eventos.registros(vetor),
                     "contadores": {"comparacoes": contadores.comparacoes,
                                    "movimentacoes": contadores.movimentacoes,
                                    "tempo_ms": tempo_ms},
                     "primeiro_erro": dominio_fase1.diagnosticar(vetor),
                     "conservado": conservado(inicial, vetor),
                     "eventos": coletor.eventos}

    # Resolver: a busca roda no domínio; a API só confere o pedido e converte a resposta

    def _resolver(self, corpo):
        recusa = _campo_fora_do_contrato(corpo, ("cenario", "algoritmo", "politica", "eventos"))
        if recusa:
            return recusa
        cenario, algoritmo = corpo.get("cenario"), corpo.get("algoritmo")
        politica, com_eventos = corpo.get("politica", "exata"), corpo.get("eventos", False)
        if cenario not in CENARIOS_DO_RESOLVER:
            return _invalido("cenario")
        if algoritmo not in tuple(ALGORITMOS):
            return _invalido("algoritmo")
        custodia = cenario == "custodia"
        # a custódia não tem energia e a DFS iterativa marca ao retirar: só a exata vale nelas
        if politica not in POLITICAS or (
                politica == "dominancia" and (custodia or algoritmo == "dfs_iterativa")):
            return _invalido("politica")
        if not isinstance(com_eventos, bool):
            return _invalido("eventos")
        fase = dominio_fase2.carregar_custodia() if custodia else _mapa(cenario)
        buscar = functools.partial(ALGORITMOS[algoritmo], fase, politica)
        resultado = buscar()  # sem observador: o tempo_ms é o da busca pura
        self._execucoes.append({"numero": len(self._execucoes) + 1, "cenario": cenario,
                                "algoritmo": algoritmo, "politica": politica,
                                **resultado["metricas"]})
        coletor = Coletor()
        if com_eventos:
            buscar(ao_evento=coletor)  # a mesma busca de novo, agora narrando cada passo
        return 200, {"ok": True, "motivo": "", "cenario": cenario, "algoritmo": algoritmo,
                     "politica": politica,
                     **eventos.resultado_da_busca(fase, resultado, custodia),
                     "eventos": coletor.eventos}

    # Instruções e Resultados: o domínio e os relatórios escrevem, a API só junta

    def _instrucoes(self, _corpo, numero):
        ficha = dominio_instrucoes.instrucoes(numero)
        exemplo = ficha["exemplo"]
        partida = dominio_instrucoes.sessao_de_exemplo(numero)  # temporária: nada do jogador muda
        respostas = []
        for acao in exemplo["acoes"]:
            coletor = Coletor()
            resposta = partida.jogar(acao, coletor)
            respostas.append({"resultado": resposta.resultado,
                              "motivo": resposta.motivo or "", "aviso": resposta.aviso or "",
                              "estado": ESTADOS[numero](partida), "eventos": coletor.eventos})
        return 200, eventos.para_json({
            "ok": True, "motivo": "", **ficha,
            "exemplo": {"fase": numero, **exemplo, "respostas": respostas}})

    def _resultados(self, _corpo):
        execucoes = list(self._execucoes)
        merge_sort(execucoes, lambda a, b: comparar_valores(a["expandidos"], b["expandidos"]))
        benchmarks, aviso = relatorio_final.ler_benchmark(BENCHMARK)
        relatorio = ({"aviso": relatorio_final.MENSAGENS["sem_relatorio"]}
                     if self._relatorio is None else {"aviso": "", **self._relatorio})
        return 200, eventos.para_json({
            "ok": True, "motivo": "", "aviso": aviso, "execucoes": execucoes,
            "benchmarks": benchmarks, "bfs_dfs": relatorio_final.tabela_bfs_dfs(),
            "relatorio_final": relatorio, "uso_iag": relatorio_final.ler_uso_iag(USO_IAG)})

    # As partidas manuais das fases

    def _cenario(self, _corpo, nome):
        return 200, {"ok": True, "motivo": "", "cenario": eventos.cenario(_mapa(nome))}

    def _iniciar(self, corpo, numero):
        recusa = _campo_fora_do_contrato(corpo, ("cenario",) if numero == 3 else ())
        if recusa:
            return recusa
        if numero == 5:
            return self._iniciar_auditoria()
        if numero == 1:
            fase, abertura = dominio_fase1.Fase1(), dominio_fase1.MENSAGENS["abertura"]
        elif numero == 2:
            fase, abertura = (dominio_fase2.carregar_custodia(),
                              dominio_fase2.MENSAGENS["abertura"])
        elif numero == 4:
            fase, abertura = dominio_fase4.Fase4(), dominio_fase4.MENSAGENS["abertura"]
        elif corpo.get("cenario") in MAPAS_JOGAVEIS:
            fase, abertura = _mapa(corpo["cenario"]), dominio_mapa.MENSAGENS["abertura"]
        else:
            return _invalido("cenario")
        self._partidas[numero] = SessaoManual(
            fase, self.progresso,
            ao_registrar=functools.partial(self.progresso.registrar, numero))
        return self._envelope(numero, aviso=abertura)

    def _iniciar_auditoria(self):
        trava = self.progresso.motivo_da_trava()
        if trava is not None:
            return self._recusada(trava)
        self._partidas[5] = dominio_fase5.SessaoFase5(
            self.progresso, ao_registrar=functools.partial(self.progresso.registrar, 5))
        return self._envelope(5, aviso=dominio_fase5.MENSAGENS["abertura"])

    def _acao(self, corpo, numero):
        recusa = _campo_fora_do_contrato(corpo, ("acao",))
        if recusa:
            return recusa
        acao = corpo.get("acao")
        if not (isinstance(acao, dict) and isinstance(acao.get("tipo"), str)
                and all(isinstance(acao.get(campo, ""), str)
                        for campo in ("destino", "lote", "algoritmo"))):
            return _invalido("acao")
        def jogar(partida, ao_evento):
            resposta = partida.jogar(acao, ao_evento)
            if numero == 1:
                resposta = _arquivo(partida, acao, resposta, ao_evento)
            return resposta

        return self._jogada(numero, jogar)

    def _desfazer(self, corpo, numero):
        return _campo_fora_do_contrato(corpo, ()) or self._jogada(
            numero, lambda partida, ao_evento: partida.desfazer(ao_evento))

    def _reiniciar(self, corpo, numero):
        recusa = _campo_fora_do_contrato(corpo, ())
        if recusa:
            return recusa
        if numero not in self._partidas:
            return self._sem_partida(numero)
        self._partidas[numero].reiniciar()
        return self._envelope(numero)

    def _dica(self, corpo, numero):
        recusa = _campo_fora_do_contrato(corpo, ())
        if recusa:
            return recusa
        partida = self._partidas.get(numero)
        if partida is None:
            return self._sem_partida(numero)
        _, texto = partida.fase.dica(partida.estado)  # a busca roda em cópias: nada muda
        return self._envelope(numero, aviso=texto)

    def _jogada(self, numero, jogar):
        partida = self._partidas.get(numero)
        if partida is None:
            return self._sem_partida(numero)
        coletor = Coletor()
        resposta = jogar(partida, coletor)
        if numero == 5 and resposta.resultado == "OBJETIVO":
            self._relatorio = relatorio_final.montar_relatorio(partida)
        return self._envelope(numero, resposta, coletor.eventos)

    def _envelope(self, numero, resposta=None, acontecidos=(), aviso=""):
        """As oito chaves da porta P1; sem jogada (iniciar, reiniciar, dica), `resultado` é null."""
        partida = self._partidas[numero]
        visao = {"estado": ESTADOS[numero](partida), "saidas": eventos.saidas(partida)}
        self._ultimas[numero] = visao
        return 200, {
            "ok": resposta is None or resposta.resultado != "BLOQUEADO",
            "motivo": "" if resposta is None else resposta.motivo or "",
            "resultado": None if resposta is None else resposta.resultado,
            "aviso": aviso if resposta is None else resposta.aviso or "",
            **visao,
            "eventos": list(acontecidos),
            "selos": list(self.progresso.selos),
        }

    def _sem_partida(self, numero):
        return self._recusada(MENSAGENS["fase_nao_iniciada"].format(numero=numero))

    def _recusada(self, motivo):
        """O envelope de uma recusa sem partida: não há estado nem saídas."""
        return 200, {"ok": False, "motivo": motivo, "resultado": "BLOQUEADO", "aviso": "",
                     "estado": None, "saidas": [], "eventos": [],
                     "selos": list(self.progresso.selos)}


def _rota(caminho):
    """(método, tratador, argumentos) da rota, ou None se ela não existe."""
    if caminho in ROTAS:
        return (*ROTAS[caminho], ())
    partes = caminho.split("/")
    if len(partes) == 5 and partes[:3] == ["", "api", "fase"]:
        numero, comando = partes[3:]
        if numero in FASES and comando in COMANDOS + COMANDOS_SO_DELA.get(numero, ()):
            return "POST", f"_{comando}", (int(numero),)
    if len(partes) == 4 and partes[:3] == ["", "api", "cenario"] and partes[3] in CENARIOS:
        return "GET", "_cenario", (partes[3],)
    if len(partes) == 4 and partes[:3] == ["", "api", "instrucoes"] and partes[3] in FASES:
        return "GET", "_instrucoes", (int(partes[3]),)
    return None


def _arquivo(partida, acao, resposta, ao_evento):
    """O que a Fase 1 acrescenta à resposta da sessão, sempre pelo que o domínio diz."""
    if resposta.resultado == "OBJETIVO":
        return resposta._replace(aviso=dominio_fase1.MENSAGENS["sucesso"])
    if acao["tipo"] == "VALIDAR" and resposta.resultado == "BLOQUEADO":
        erro = dominio_fase1.diagnosticar(partida.estado.vetor)
        if erro is not None and erro["mensagem"] == resposta.motivo:  # recusada pela ordem
            ao_evento({"t": "fora_de_ordem", "a": erro["posicao"], "b": erro["posicao"] + 1,
                       "campo": erro["campo"]})
    return resposta


def _natural(valor):
    return type(valor) is int and valor >= 0  # type, e não isinstance: True não serve


def _mapa(nome):
    return dominio_fase5.cenario_s3() if nome == "s3" else dominio_mapa.carregar_cenario(nome)


def _campo_fora_do_contrato(corpo, permitidos):
    """(400, ...) pelo primeiro campo que a rota não aceita, ou None."""
    for campo in corpo:
        if campo not in permitidos:
            return _invalido(campo)
    return None


def _invalido(campo):
    return 400, {"ok": False, "motivo": f"campo inválido: {campo}"}
