"""Preferências de cada pessoa (usuário do Windows), não do banco: ficam no registro do Windows
de quem usa (HKEY_CURRENT_USER), então cada um vê o programa do seu jeito, em qualquer PC.
"""

from PySide6.QtCore import QSettings

EMPRESA, PROGRAMA = "MG Centro de Servicos", "CalculadoraParametros"


def ler_tema() -> str:
    """"escuro" (padrão de todos os programas da MG) ou "claro"."""
    valor = QSettings(EMPRESA, PROGRAMA).value("tema", "escuro")
    return valor if valor in ("escuro", "claro") else "escuro"


def gravar_tema(tema: str) -> None:
    QSettings(EMPRESA, PROGRAMA).setValue("tema", tema)
