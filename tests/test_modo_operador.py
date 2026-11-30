"""Modo operador (tablet): regras e fluxo da tela de toque."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from parametros.dados.repositorio import Repositorio
from parametros.interface.modo_operador import ModoOperador
from parametros.regras.setup import Registro, Resultado, a_completar, erros_operador


def test_erros_operador_pede_o_minimo():
    assert erros_operador(Registro()) == [
        "Falta: seu nome, máquina, classe do material, nº da peça, espessura."]
    r = Registro(peca="1", maquina="CT-01", classe="Aço carbono", espessura=2.0, operador="Ana")
    assert erros_operador(r) == []
    assert a_completar(r) == ["norma", "largura", "comprimento"]


def test_espessura_acima_do_maximo():
    r = Registro(peca="1", maquina="CT-04", classe="Aço carbono", espessura=4.0, operador="Ana")
    assert "Espessura acima" in erros_operador(r)[0]


@pytest.fixture
def tela(tmp_path):
    QApplication.instance() or QApplication([])
    repo = Repositorio.abrir(tmp_path / "t.db")
    yield ModoOperador(repo, ("ana", "PC1")), repo
    repo.fechar()


def test_fluxo_defeito_e_aprovacao(tela):
    t, repo = tela
    t.operador.setText("Ana")
    t.maquina.buttons()[0].setChecked(True)
    t.classe.buttons()[0].setChecked(True)
    t.peca.setText("P-10")
    t.espessura.setText("2,0")
    t.mostrar_receita()
    assert t.passos.currentIndex() == 1
    inicial = list(t.jogos)
    t.registrar("Coil set (curva no comprimento)")
    assert t.passos.currentIndex() == 1 and t.jogos == inicial  # mesmos jogos
    t.mudar(0, -1)
    t.registrar("Plana / OK")
    (r,) = repo.registros()
    assert r.norma == "" and r.operador == "Ana" and len(r.tentativas) == 2
    assert r.tentativas[1].resultado == Resultado.APROVADA and r.tentativas[1].j1 == inicial[0] - 1
    assert t.passos.currentIndex() == 0


def test_sem_dados_nao_avanca(tela):
    t, _ = tela
    t.mostrar_receita()
    assert t.passos.currentIndex() == 0 and "Falta" in t.mensagem.text()
