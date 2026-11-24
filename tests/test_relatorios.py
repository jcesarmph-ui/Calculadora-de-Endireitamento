"""Testes dos relatórios (dados fictícios)."""

from parametros.regras.relatorios import (
    defeitos,
    defeitos_por_fornecedor,
    fornecedor,
    indicadores,
    receitas_aprovadas,
    texto_csv,
)
from parametros.regras.setup import Registro, Resultado, Tentativa

A, R = Resultado.APROVADA, Resultado.REPROVADA


def _r(peca, maquina, esp, tentativas, data="2026-11-20", forn="Usina Alfa / C-1"):
    return Registro(peca, maquina, "Aço carbono", "SAE 1020", esp, 1200, 3000, forn, "Op",
                    data, tentativas)


HIST = [
    _r("P1", "CT-01", 2.0, [Tentativa(-5, -2, 0, defeito="Coil set (curva no comprimento)"),
                            Tentativa(-6, -3, 0, "15 m/min", "Plana / OK", 0.5, A)]),
    _r("P2", "CT-04", 1.2, [Tentativa(-6, -3, 0, defeito="Plana / OK", resultado=A)],
       data="2026-11-21", forn="Usina Beta / B-9"),
    _r("P3", "CT-01", 2.0, [Tentativa(-5, -2, 0, defeito="Coil set (curva no comprimento)"),
                            Tentativa(-5, -2, 0, defeito="Camber / sabre")]),
]


def test_indicadores():
    i = indicadores(HIST)
    assert (i.registros, i.aprovados, i.em_andamento) == (3, 2, 1)
    assert i.media_tentativas == 1.5  # P1 em 2, P2 em 1
    assert indicadores(HIST, "CT-04").media_tentativas == 1
    assert indicadores([]).media_tentativas is None


def test_receitas_aprovadas_ordem():
    linhas = receitas_aprovadas(HIST)
    assert [x.peca for x in linhas] == ["P1", "P2"]
    assert linhas[0].receita == "-6 / -3 / 0" and linhas[0].tentativas == 2


def test_defeitos_sem_plana_ok():
    assert defeitos(HIST) == [("Coil set (curva no comprimento)", 2), ("Camber / sabre", 1)]
    assert defeitos_por_fornecedor(HIST)[0] == ("Usina Alfa", "Coil set (curva no comprimento)",
                                                2)


def test_fornecedor_sem_corrida():
    assert fornecedor("Usina Alfa / C-7731") == "Usina Alfa"
    assert fornecedor("") == "Não informado"


def test_csv_para_excel():
    texto = texto_csv(HIST)
    assert texto.startswith("﻿Peça;Máquina")
    linhas = texto.strip().split("\r\n")
    assert len(linhas) == 1 + 5  # cabeçalho + 5 tentativas
    assert '"2"' in linhas[1] and '"20/11/2026"' in linhas[1]  # espessura com vírgula, data BR
