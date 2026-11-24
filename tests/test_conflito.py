"""Duas pessoas na MESMA peça: dois "computadores" (duas conexões) no mesmo banco. Fictício."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from parametros.dados.repositorio import ConflitoDeEdicao, Repositorio  # noqa: E402
from parametros.interface.janela import JanelaPrincipal  # noqa: E402
from parametros.regras.setup import Registro, Tentativa  # noqa: E402


def _registro() -> Registro:
    return Registro("P-1", "CT-01", "Aço carbono", "SAE 1020", 2.0, 1200, 3000,
                    data="2026-11-24", tentativas=[Tentativa(-5, -2, 0)])


@pytest.fixture
def dois(tmp_path):
    a = Repositorio.abrir(tmp_path / "p.db")
    b = Repositorio.abrir(tmp_path / "p.db")
    yield a, b
    a.fechar()
    b.fechar()


def test_versao_sobe_e_guarda_quem_salvou(dois):
    a, _ = dois
    r = _registro()
    a.salvar(r, quem="ana - PC1")
    assert (r.versao, r.alterado_por) == (1, "ana - PC1")
    a.salvar(r, quem="ana - PC1")
    assert a.registros()[0].versao == 2


def test_segundo_a_salvar_recebe_conflito(dois):
    a, b = dois
    a.salvar(_registro(), quem="ana - PC1")
    da_ana, da_bia = a.registros()[0], b.registros()[0]  # os dois abriram a mesma peça
    da_ana.norma = "SAE 1010"
    a.salvar(da_ana, quem="ana - PC1")
    da_bia.norma = "SAE 1045"
    with pytest.raises(ConflitoDeEdicao) as erro:
        b.salvar(da_bia, quem="bia - PC2")
    assert erro.value.alterado_por == "ana - PC1"
    assert b.registros()[0].norma == "SAE 1010"  # nada foi sobrescrito
    b.salvar(da_bia, quem="bia - PC2", forcar=True)  # escolheu salvar por cima
    assert a.registros()[0].norma == "SAE 1045"


def test_pecas_diferentes_nao_conflitam(dois):
    a, b = dois
    a.salvar(_registro())
    outro = _registro()
    outro.peca = "P-2"
    b.salvar(outro)
    r1, r2 = (r for r in a.registros() if r.peca == "P-1"), (r for r in b.registros()
                                                              if r.peca == "P-2")
    a.salvar(next(r1))
    b.salvar(next(r2))  # sem erro: cada um na sua peça


def test_banco_antigo_ganha_colunas(tmp_path):
    import sqlite3

    con = sqlite3.connect(tmp_path / "p.db")
    con.execute("CREATE TABLE registros (id INTEGER PRIMARY KEY, peca TEXT NOT NULL, "
                "maquina TEXT NOT NULL, classe TEXT NOT NULL, norma TEXT NOT NULL, "
                "espessura REAL, largura REAL, comprimento REAL, fornecedor TEXT DEFAULT '', "
                "operador TEXT DEFAULT '', data TEXT NOT NULL, excluido_em TEXT)")
    con.execute("INSERT INTO registros (peca, maquina, classe, norma, data) "
                "VALUES ('P-9', 'CT-01', 'Aço carbono', 'SAE 1020', '2026-11-01')")
    con.commit()
    con.close()
    repo = Repositorio.abrir(tmp_path / "p.db")
    assert repo.registros()[0].versao == 0
    repo.fechar()


# ---------------- janela ----------------
@pytest.fixture
def janelas(tmp_path):
    _app = QApplication.instance() or QApplication([])
    ra, rb = Repositorio.abrir(tmp_path / "p.db"), Repositorio.abrir(tmp_path / "p.db")
    ra.salvar(_registro(), quem="ana - PC1")
    ja = JanelaPrincipal(ra, tmp_path, identidade=("ana", "PC1"))
    jb = JanelaPrincipal(rb, tmp_path, identidade=("bia", "PC2"))
    yield ja, jb
    for j, r in ((ja, ra), (jb, rb)):
        j.close()
        r.fechar()


def test_janelas_sem_trava_os_dois_editam(janelas):
    ja, jb = janelas
    assert not ja.botao_salvar.isHidden() and not jb.botao_salvar.isHidden()
    assert "CONSULTA" not in jb.windowTitle()


def test_conflito_na_janela_ver_o_que_foi_salvo(janelas, monkeypatch):
    ja, jb = janelas
    ja.abrir_da_lista(0, 0)
    jb.abrir_da_lista(0, 0)
    ja.norma.setText("SAE 1010")
    ja.salvar()
    jb.norma.setText("SAE 1045")
    perguntas = []
    monkeypatch.setattr(jb, "escolher_conflito", lambda r, c: perguntas.append(c) or "ver")
    jb.salvar()
    assert perguntas[0].alterado_por == "ana - PC1"
    assert jb.norma.text() == "SAE 1010"  # mostrou o que a Ana salvou


def test_conflito_na_janela_salvar_por_cima(janelas, monkeypatch):
    ja, jb = janelas
    ja.abrir_da_lista(0, 0)
    jb.abrir_da_lista(0, 0)
    ja.norma.setText("SAE 1010")
    ja.salvar()
    jb.norma.setText("SAE 1045")
    monkeypatch.setattr(jb, "escolher_conflito", lambda r, c: "por_cima")
    jb.salvar()
    assert jb.repo.registros()[0].norma == "SAE 1045"
    assert jb.repo.registros()[0].alterado_por == "bia - PC2"


def test_trocar_tema(janelas):
    ja, _ = janelas
    from parametros.interface import estilo

    estilo.aplicar_tema("escuro")
    ja.trocar_tema()
    assert estilo.tema_claro() and estilo.CORES["fundo"] == "#d7e6e5"
    ja.trocar_tema()
    assert not estilo.tema_claro()
