"""Relatórios: indicadores, livro de receitas aprovadas, defeitos e exportação para Excel.

Esta camada não conhece a tela nem o banco: recebe a lista de registros.
"""

from collections import Counter
from dataclasses import dataclass

from parametros.regras.setup import Registro, fmt_jogos

DEFEITO_OK = "Plana / OK"


@dataclass(frozen=True)
class Indicadores:
    registros: int
    aprovados: int
    em_andamento: int
    media_tentativas: float | None  # média de tentativas até aprovar (só os aprovados)


def indicadores(historico: list[Registro], maquina: str | None = None) -> Indicadores:
    dados = [r for r in historico if maquina is None or r.maquina == maquina]
    aprovados = [r for r in dados if r.final() is not None]
    ate_aprovar = [_tentativas_ate_aprovar(r) for r in aprovados]
    media = sum(ate_aprovar) / len(ate_aprovar) if ate_aprovar else None
    return Indicadores(len(dados), len(aprovados), len(dados) - len(aprovados), media)


def _tentativas_ate_aprovar(r: Registro) -> int:
    final = r.final()
    return next(n for n, t in enumerate(r.tentativas, 1) if t is final)


@dataclass(frozen=True)
class LinhaReceita:
    maquina: str
    classe: str
    norma: str
    espessura: float
    receita: str
    velocidade: str
    peca: str
    data: str
    tentativas: int


def receitas_aprovadas(historico: list[Registro]) -> list[LinhaReceita]:
    """Uma linha por peça aprovada, em ordem de máquina, classe, espessura e data (recente)."""
    linhas = []
    for r in historico:
        t = r.final()
        if t is None:
            continue
        linhas.append(LinhaReceita(r.maquina, r.classe, r.norma, r.espessura or 0.0,
                                   fmt_jogos(t.j1, t.j2, t.j3), t.velocidade, r.peca, r.data,
                                   _tentativas_ate_aprovar(r)))
    linhas.sort(key=lambda x: x.data, reverse=True)
    linhas.sort(key=lambda x: (x.maquina, x.classe, x.espessura))
    return linhas


def fornecedor(texto: str) -> str:
    """'Usina Alfa / C-7731' → 'Usina Alfa' (a corrida fica de fora)."""
    return texto.split("/")[0].strip() or "Não informado"


def defeitos(historico: list[Registro]) -> list[tuple[str, int]]:
    """Defeitos observados nas tentativas (sem contar "Plana / OK"), do mais comum ao menos."""
    contagem = Counter(t.defeito for r in historico for t in r.tentativas
                       if t.defeito and t.defeito != DEFEITO_OK)
    return contagem.most_common()


def defeitos_por_fornecedor(historico: list[Registro]) -> list[tuple[str, str, int]]:
    """(fornecedor, defeito, vezes), do mais comum ao menos."""
    contagem = Counter((fornecedor(r.fornecedor), t.defeito) for r in historico
                       for t in r.tentativas if t.defeito and t.defeito != DEFEITO_OK)
    return [(f, d, n) for (f, d), n in contagem.most_common()]


COLUNAS_EXCEL = ["Peça", "Máquina", "Classe", "Norma", "Espessura (mm)", "Largura (mm)",
                 "Comprimento (mm)", "Fornecedor/Corrida", "Operador", "Data", "Tentativa",
                 "Jogo 1", "Jogo 2", "Jogo 3", "Velocidade", "Defeito observado", "Flecha (mm)",
                 "Resultado", "Observação"]


def _num(valor: float | None) -> str:
    return "" if valor is None else f"{valor:g}".replace(".", ",")


def _data_br(iso: str) -> str:
    partes = iso.split("-")
    return "/".join(reversed(partes)) if len(partes) == 3 else iso


def texto_csv(historico: list[Registro]) -> str:
    """Planilha (CSV com ";" e vírgula decimal, que o Excel abre direto). Uma linha por
    tentativa. Começa com a marca UTF-8 para o Excel mostrar os acentos."""
    def campo(valor) -> str:
        return '"' + str(valor).replace('"', '""') + '"'

    linhas = [";".join(COLUNAS_EXCEL)]
    for r in historico:
        for n, t in enumerate(r.tentativas, 1):
            linhas.append(";".join(campo(v) for v in (
                r.peca, r.maquina, r.classe, r.norma, _num(r.espessura), _num(r.largura),
                _num(r.comprimento), r.fornecedor, r.operador, _data_br(r.data), n,
                t.j1, t.j2, t.j3, t.velocidade, t.defeito, _num(t.flecha), t.resultado,
                t.observacao)))
    return "﻿" + "\r\n".join(linhas) + "\r\n"
