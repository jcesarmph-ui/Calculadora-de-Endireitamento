"""Peças de tela reaproveitadas (padrão dos programas da MG)."""

import unicodedata

from PySide6.QtCore import QEvent, QObject, QStringListModel, Qt
from PySide6.QtWidgets import (
    QAbstractButton,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QCompleter,
    QLineEdit,
    QTabBar,
)


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if unicodedata.category(c) != "Mn")


class FiltroRodaDoMouse(QObject):
    """A roda do mouse só rola a tela: nunca troca opção, número ou aba.

    Também põe a mãozinha em tudo o que é clicável.
    """

    SEM_RODA = (QComboBox, QAbstractSpinBox, QTabBar)
    CLICAVEIS = (QAbstractButton, QComboBox, QTabBar)

    def eventFilter(self, objeto, evento) -> bool:  # noqa: N802 — nome exigido pelo Qt
        if (evento.type() in (QEvent.Polish, QEvent.EnabledChange)
                and isinstance(objeto, self.CLICAVEIS)):
            objeto.setCursor(Qt.PointingHandCursor if objeto.isEnabled() else Qt.ArrowCursor)
        if evento.type() == QEvent.Wheel and isinstance(objeto, self.SEM_RODA):
            pai = objeto.parentWidget()
            while pai is not None and not hasattr(pai, "verticalScrollBar"):
                pai = pai.parentWidget()
            if pai is not None:
                QApplication.sendEvent(pai.viewport() if hasattr(pai, "viewport") else pai,
                                       evento)
            return True
        return False


class CampoComSugestoes(QLineEdit):
    """Ao digitar, mostra os nomes já usados que contêm o texto (sem ligar para acentos e
    maiúsculas), para o mesmo nome não virar dois ("SAE 1020" × "sae1020")."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._nomes: list[str] = []
        self._modelo = QStringListModel()
        self._completer = QCompleter(self._modelo, self)
        self._completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
        self._completer.popup().setObjectName("sugestoes")
        self.setCompleter(self._completer)
        self.textEdited.connect(self._filtrar)

    def definir_nomes(self, nomes: list[str]) -> None:
        self._nomes = nomes

    def _filtrar(self, texto: str) -> None:
        chave = sem_acento(texto.strip())
        achados = [n for n in self._nomes if chave and chave in sem_acento(n)]
        if [sem_acento(n) for n in achados] == [chave]:
            achados = []  # já está escrito igual: não precisa sugerir
        self._modelo.setStringList(achados)
        if achados:
            self._completer.complete()
        else:
            self._completer.popup().hide()
