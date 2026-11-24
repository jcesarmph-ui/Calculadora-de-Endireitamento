"""Trava de edição: dois "computadores" (duas conexões) abrindo o mesmo banco. Dados fictícios."""

import datetime
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from parametros.dados.repositorio import ErroDeGravacao, Repositorio  # noqa: E402
from parametros.interface.janela import JanelaPrincipal  # noqa: E402
from parametros.regras.setup import Registro, Tentativa  # noqa: E402
from parametros.regras.trava import TEMPO_PARADO  # noqa: E402

AGORA = datetime.datetime(2026, 11, 24, 10, 0, 0)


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


def test_primeiro_edita_segundo_consulta(dois):
    a, b = dois
    assert a.tentar_editar("ana", "PC1", AGORA) is None
    dono = b.tentar_editar("bia", "PC2", AGORA)
    assert dono.usuario == "ana" and b.modo_consulta


def test_consulta_nao_grava(dois):
    a, b = dois
    a.tentar_editar("ana", "PC1", AGORA)
    b.tentar_editar("bia", "PC2", AGORA)
    with pytest.raises(ErroDeGravacao, match="consulta"):
        b.salvar(_registro())
    a.salvar(_registro())
    assert len(b.registros()) == 1  # quem consulta enxerga o que foi gravado


def test_liberar_ao_fechar(dois):
    a, b = dois
    a.tentar_editar("ana", "PC1", AGORA)
    a.liberar_trava()
    assert b.tentar_editar("bia", "PC2", AGORA) is None


def test_trava_antiga_vence(dois):
    a, b = dois
    a.tentar_editar("ana", "PC1", AGORA)
    assert b.tentar_editar("bia", "PC2", AGORA + datetime.timedelta(minutes=11)) is None


def test_sinal_parado_assume_e_dono_perde(dois):
    a, b = dois
    a.tentar_editar("ana", "PC1", AGORA)
    sinal = b.tentar_editar("bia", "PC2", AGORA).sinal
    assert b.tentar_editar("bia", "PC2", AGORA, assumir_sinal=sinal) is None
    assert a.dar_sinal(AGORA) is False and a.modo_consulta


def test_pedido_e_recusa(dois):
    a, b = dois
    a.tentar_editar("ana", "PC1", AGORA)
    b.tentar_editar("bia", "PC2", AGORA)
    assert b.pedir_edicao("bia", "PC2", AGORA)
    assert a.obter_trava().pedido_usuario == "bia"
    a.recusar_pedido()
    assert a.obter_trava().pedido_usuario is None


# ---------------- janela ----------------
@pytest.fixture
def janelas(tmp_path):
    _app = QApplication.instance() or QApplication([])
    ra, rb = Repositorio.abrir(tmp_path / "p.db"), Repositorio.abrir(tmp_path / "p.db")
    ja = JanelaPrincipal(ra, tmp_path, identidade=("ana", "PC1"))
    jb = JanelaPrincipal(rb, tmp_path, identidade=("bia", "PC2"))
    yield ja, jb
    for j, r in ((ja, ra), (jb, rb)):
        j.close()
        r.fechar()


def test_janela_consulta_esconde_botoes_e_trava_campos(janelas):
    ja, jb = janelas
    assert ja.rotulo_modo.text() == "Modo edição" and not ja.botao_salvar.isHidden()
    assert jb.rotulo_modo.text() == "Modo consulta - ana - PC1"
    assert jb.botao_salvar.isHidden() and jb.peca.isReadOnly()
    assert not jb.maquina.isEnabled()
    assert "SOMENTE CONSULTA" in jb.windowTitle()


def test_janela_pedido_liberado(janelas):
    ja, jb = janelas
    jb.pedir_edicao()
    assert "pedido enviado" in jb.rotulo_modo.text()
    ja.verificar_pedido()  # aparece o pedido para quem edita
    assert ja.caixa_pedido is not None
    ja.responder_pedido(liberar=True)
    jb.verificar_pedido()  # quem pediu vê que foi liberado
    assert jb.rotulo_modo.text() == "Modo edição" and ja.repo.modo_consulta


def test_janela_parado_30_min_libera_so_sem_alteracao(janelas):
    ja, _ = janelas
    ja.ultima_atividade = ja.agora() - TEMPO_PARADO
    ja.peca.setText("algo digitado")
    ja.a_cada_sinal()
    assert not ja.repo.modo_consulta  # tem coisa sem salvar: continua editando
    ja.limpar()
    ja.ultima_atividade = ja.agora() - TEMPO_PARADO
    ja.a_cada_sinal()
    assert ja.repo.modo_consulta


def test_trocar_tema(janelas):
    ja, _ = janelas
    from parametros.interface import estilo

    estilo.aplicar_tema("escuro")
    ja.trocar_tema()
    assert estilo.tema_claro() and estilo.CORES["fundo"] == "#d7e6e5"  # Petróleo em Cartões
    ja.trocar_tema()
    assert not estilo.tema_claro()
