"""Testes da janela em modo invisível (offscreen), com banco temporário e dados fictícios."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from parametros.dados.repositorio import Repositorio  # noqa: E402
from parametros.interface.janela import JanelaPrincipal  # noqa: E402


@pytest.fixture
def janela(tmp_path):
    _app = QApplication.instance() or QApplication([])
    repo = Repositorio.abrir(tmp_path / "p.db")
    j = JanelaPrincipal(repo, tmp_path)
    yield j
    j.close()
    repo.fechar()


def _preencher(j):
    j.peca.setText("P-100")
    j.maquina.setCurrentText("CT-04")
    j.classe.setCurrentText("Aço carbono")
    j.norma.setText("SAE 1020")
    j.espessura.setText("2,00")
    j.largura.setText("1000")
    j.comprimento.setText("2500")


def test_receita_teorica_aparece(janela):
    _preencher(janela)
    assert janela.receita.text() == "-5 / -2 / 0"
    assert "NÃO testada" in janela.receita_origem.text()


def test_salvar_sem_dados_mostra_erro(janela):
    janela.salvar()
    assert "Preencha" in janela.mensagens.text()
    assert janela.repo.registros() == []


def test_salvar_aprovada_e_virar_sugestao(janela):
    _preencher(janela)
    janela.aplicar_receita()
    janela.tentativas.cellWidget(0, 7).setCurrentText("Aprovada (final)")
    janela.salvar()
    assert len(janela.repo.registros()) == 1 and janela.lista.rowCount() == 1
    _preencher(janela)  # nova peça igual: agora a sugestão vem da peça aprovada
    assert "P-100" in janela.receita_origem.text()


def test_largura_acima_da_ct04(janela):
    _preencher(janela)
    janela.largura.setText("1500")
    janela.salvar()
    assert "Largura acima" in janela.mensagens.text()


def test_abrir_da_lista_e_lixeira(janela):
    _preencher(janela)
    janela.salvar()
    janela.abrir_da_lista(0, 0)
    assert janela.peca.text() == "P-100" and janela.editando is not None
    janela.lista.selectRow(0)
    janela.mandar_para_lixeira()
    assert janela.lista.rowCount() == 0 and janela.lixeira.rowCount() == 1
    janela.lixeira.selectRow(0)
    janela.restaurar()
    assert janela.lista.rowCount() == 1


def test_relatorios_e_exportar(janela, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    _preencher(janela)
    janela.tentativas.cellWidget(0, 7).setCurrentText("Aprovada (final)")
    janela.salvar()
    assert janela.indicadores["aprovados"].text() == "1"
    assert janela.indicadores["media"].text() == "1,0"
    assert janela.tabela_receitas.rowCount() == 1
    janela.filtro_relatorio.setCurrentText("CT-01")
    assert janela.indicadores["registros"].text() == "0"
    destino = tmp_path / "planilha.csv"
    assert janela.salvar_planilha(destino)
    assert "P-100" in destino.read_text(encoding="utf-8")


def test_nome_parecido_avisa_e_pergunta(janela, monkeypatch):
    _preencher(janela)
    janela.salvar()  # grava "SAE 1020"
    _preencher(janela)
    janela.norma.setText("SAE 10201")
    assert not janela.avisos_nome[janela.norma].isHidden()
    assert "SAE 1020" in janela.avisos_nome[janela.norma].text()
    perguntas = []
    monkeypatch.setattr(janela, "confirmar_nomes_novos", lambda n: perguntas.append(n) or False)
    janela.salvar()
    assert perguntas and len(janela.repo.registros()) == 1  # voltou: não gravou


def test_mesmo_nome_outra_grafia_fica_com_a_existente(janela):
    _preencher(janela)
    janela.fornecedor.setText("Usina Alfa / C-1")
    janela.salvar()
    _preencher(janela)
    janela.norma.setText("sae-1020")
    janela.fornecedor.setText("usina alfa / C-2")
    assert janela.avisos_nome[janela.fornecedor].isHidden()  # corrida nova não é nome novo
    janela.salvar()
    novo = janela.repo.registros()[0]
    assert (novo.norma, novo.fornecedor) == ("SAE 1020", "Usina Alfa / C-2")


def test_fotos_antes_e_depois_de_salvar(janela, tmp_path):
    from PySide6.QtGui import QColor, QPixmap

    imagem = QPixmap(40, 30)
    imagem.fill(QColor("#888888"))
    arquivo = tmp_path / "chapa.png"
    imagem.save(str(arquivo))
    _preencher(janela)
    janela.receber_fotos([arquivo])  # registro novo: fica pendente
    assert janela.lista_fotos.count() == 1 and janela.tem_alteracao()
    janela.salvar()
    rid = janela.repo.registros()[0].id
    assert len(janela.fotos.listar(rid)) == 1  # copiada ao salvar
    janela.abrir_da_lista(0, 0)
    assert janela.lista_fotos.count() == 1
    janela.lista_fotos.setCurrentRow(0)
    janela.remover_foto()
    assert janela.fotos.listar(rid) == []



def test_pagina_como_ajustar(janela):
    nomes = [b.text() for b, _ in janela.botoes_laterais]
    assert nomes == ["Registro", "Registros salvos", "Relatórios", "Como ajustar", "Lixeira"]
    assert len(janela.avisos_guia) == 2  # camber e torção: os rolos não corrigem
