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


def _peca(j_falha, j_final, defeito="Coil set (curva no comprimento)", esp=2.0):
    from parametros.regras.setup import Tentativa
    return Registro(peca="x", maquina="CT-01", classe="Aço carbono", espessura=esp, tentativas=[
        Tentativa(*j_falha, defeito=defeito),
        Tentativa(*j_final, defeito="Plana / OK", resultado=Resultado.APROVADA)])


def test_dica_correcao_so_do_historico():
    from parametros.regras.setup import dica_correcao
    hist = [_peca((-6, -3, 0), (-7, -3, 0)), _peca((-5, -2, 0), (-6, -2, 0)),
            _peca((-6, -3, 0), (-6, -2, 0)), _peca((-6, -3, 0), (-8, -3, 0), esp=3.0)]
    dica = dica_correcao("CT-01", "Aço carbono", 2.0, "Coil set (curva no comprimento)", hist)
    assert "3 vez(es)" in dica and "(2×)" in dica and "J1 -1" in dica
    assert dica_correcao("CT-04", "Aço carbono", 2.0, "Coil set (curva no comprimento)",
                         hist) is None
    assert dica_correcao("CT-01", "Aço carbono", 2.0, "Ondulação de borda", hist) is None


def test_norma_opcional_vai_para_o_registro(tela):
    t, repo = tela
    t.operador.setText("Ana")
    t.maquina.buttons()[0].setChecked(True)
    t.classe.buttons()[0].setChecked(True)
    t.peca.setText("P-11")
    t.espessura.setText("2")
    t.norma.setText("SAE 1020")
    t.mostrar_receita()
    t.registrar("Plana / OK")
    assert repo.registros()[0].norma == "SAE 1020"
