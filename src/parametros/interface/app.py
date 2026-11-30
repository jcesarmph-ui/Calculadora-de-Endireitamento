"""Abre o programa: banco da pasta de dados (com o backup do dia) e a janela em tela cheia."""

import ctypes
import datetime
import faulthandler
import getpass
import os
import platform
import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from parametros.dados.backup import fazer_backup_diario
from parametros.dados.repositorio import Repositorio
from parametros.interface.componentes import FiltroRodaDoMouse
from parametros.interface.estilo import aplicar_tema, estilo
from parametros.interface.janela import JanelaPrincipal
from parametros.interface.modo_operador import ModoOperador, estilo_operador
from parametros.interface.preferencias import ler_tema
from parametros.interface.recursos import ocultar_pasta, recurso

NOME_BANCO = "parametros.db"


def pasta_dados_padrao() -> Path:
    """Variável PARAMETROS_DADOS, senão dados/ ao lado do .exe (ou na pasta do projeto)."""
    if os.environ.get("PARAMETROS_DADOS"):
        return Path(os.environ["PARAMETROS_DADOS"])
    if getattr(sys, "frozen", False):
        pasta_exe = Path(sys.executable).parent
        if pasta_exe.name == "programa":  # aberto direto da pasta "programa" (sem o lançador)
            return pasta_exe.parent / "dados"
        return pasta_exe / "dados"
    return Path(__file__).resolve().parents[3] / "dados"


def _registrar_falhas(pasta: Path) -> None:
    """Se o programa cair, o motivo fica em dados/erros.log (para investigar depois)."""
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        arquivo = open(pasta / "erros.log", "a", encoding="utf-8")  # noqa: SIM115 — fica aberto
        arquivo.write(f"--- aberto em {datetime.datetime.now():%d/%m/%Y %H:%M} ---\n")
        arquivo.flush()
        faulthandler.enable(arquivo)
    except OSError:
        pass  # sem conseguir gravar o registro, o programa abre do mesmo jeito


def main() -> int:
    if sys.platform == "win32":
        # Sem isso a barra de tarefas mostra o ícone do Python.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MG.CalculadoraParametros")
    app = QApplication(sys.argv)
    aplicar_tema(ler_tema())  # claro ou escuro, como a pessoa deixou da última vez
    app.setStyleSheet(estilo())
    filtro = FiltroRodaDoMouse(app)
    app.installEventFilter(filtro)
    pasta = pasta_dados_padrao()
    banco = pasta / NOME_BANCO
    _registrar_falhas(pasta)
    try:
        pasta.mkdir(parents=True, exist_ok=True)
        repositorio = Repositorio.abrir(banco)
        fazer_backup_diario(banco, datetime.date.today())
    except Exception as erro:  # noqa: BLE001 — qualquer falha ao abrir vira mensagem na tela
        QMessageBox.critical(None, "Erro ao abrir o banco de dados", str(erro))
        return 1
    if getattr(sys, "frozen", False):
        ocultar_pasta(pasta)  # na rede, só o .exe aparece
    icone = recurso("icone_mg.png", pasta)
    if icone.is_file():
        app.setWindowIcon(QIcon(str(icone)))
    # Quem está usando (fica gravado como "quem salvou"): usuário do Windows e nome do PC.
    identidade = (getpass.getuser(), platform.node())
    if "--operador" in sys.argv:  # tablet ao lado da máquina: tela de toque, em tela cheia
        app.setStyleSheet(estilo() + estilo_operador())
        janela = ModoOperador(repositorio, identidade)
        janela.showFullScreen()
    else:
        janela = JanelaPrincipal(repositorio, pasta, identidade=identidade)
        janela.showMaximized()
    # Conferência: com PARAMETROS_FOTO=<arquivo.png>, tira a foto da janela e fecha sozinho.
    foto = os.environ.get("PARAMETROS_FOTO")
    if foto:
        def fotografar_e_sair(janela=janela) -> None:
            janela.grab().save(foto)
            janela.close()
        QTimer.singleShot(1500, fotografar_e_sair)
    try:
        return app.exec()
    finally:
        repositorio.fechar()
        # Fecha o Qt em ordem: sem isso, às vezes o Windows acusava queda ao sair (2026-11-24).
        janela.deleteLater()
        del janela
        app.processEvents()
        app.shutdown()


if __name__ == "__main__":
    sys.exit(main())
