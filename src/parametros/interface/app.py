"""Abre o programa: banco da pasta de dados (com o backup do dia) e a janela em tela cheia."""

import ctypes
import datetime
import os
import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from parametros.dados.backup import fazer_backup_diario
from parametros.dados.repositorio import Repositorio
from parametros.interface.componentes import FiltroRodaDoMouse
from parametros.interface.estilo import estilo
from parametros.interface.janela import JanelaPrincipal

NOME_BANCO = "parametros.db"


def pasta_dados_padrao() -> Path:
    """Variável PARAMETROS_DADOS, senão dados/ ao lado do .exe (ou na pasta do projeto)."""
    if os.environ.get("PARAMETROS_DADOS"):
        return Path(os.environ["PARAMETROS_DADOS"])
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / "dados"
    return Path(__file__).resolve().parents[3] / "dados"


def main() -> int:
    if sys.platform == "win32":
        # Sem isso a barra de tarefas mostra o ícone do Python.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MG.CalculadoraParametros")
    app = QApplication(sys.argv)
    app.setStyleSheet(estilo())
    filtro = FiltroRodaDoMouse(app)
    app.installEventFilter(filtro)
    pasta = pasta_dados_padrao()
    banco = pasta / NOME_BANCO
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        repositorio = Repositorio.abrir(banco)
        fazer_backup_diario(banco, datetime.date.today())
    except Exception as erro:  # noqa: BLE001 — qualquer falha ao abrir vira mensagem na tela
        QMessageBox.critical(None, "Erro ao abrir o banco de dados", str(erro))
        return 1
    icone = pasta / "icone_mg.png"
    if icone.is_file():
        app.setWindowIcon(QIcon(str(icone)))
    janela = JanelaPrincipal(repositorio, pasta)
    janela.showMaximized()
    # Conferência: com PARAMETROS_FOTO=<arquivo.png>, tira a foto da janela e fecha sozinho.
    foto = os.environ.get("PARAMETROS_FOTO")
    if foto:
        def fotografar_e_sair() -> None:
            janela.grab().save(foto)
            janela.close()
        QTimer.singleShot(1500, fotografar_e_sair)
    try:
        return app.exec()
    finally:
        repositorio.fechar()


if __name__ == "__main__":
    sys.exit(main())
