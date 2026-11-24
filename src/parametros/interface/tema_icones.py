"""Ícones do programa (Material Symbols do Google, licença Apache 2.0 — ver `icones/LEIAME.md`).

Os SVG ficam pretos, como foram baixados; aqui ganham a cor do tema.
"""

import re
import sys
import tempfile
from pathlib import Path


def _pasta() -> Path:
    embutidos = getattr(sys, "_MEIPASS", None)  # dentro do .exe
    if embutidos and (Path(embutidos) / "parametros" / "interface" / "icones").is_dir():
        return Path(embutidos) / "parametros" / "interface" / "icones"
    return Path(__file__).parent / "icones"


def svg_colorido(nome: str, cor: str) -> str:
    texto = (_pasta() / f"{nome}.svg").read_text(encoding="utf-8")
    return re.sub(r"<path ", f'<path fill="{cor}" ', texto)


def pixmap(nome: str, cor: str, tamanho: int = 48):
    from PySide6.QtCore import QByteArray, Qt
    from PySide6.QtGui import QPainter, QPixmap
    from PySide6.QtSvg import QSvgRenderer

    renderizador = QSvgRenderer(QByteArray(svg_colorido(nome, cor).encode("utf-8")))
    imagem = QPixmap(tamanho, tamanho)
    imagem.fill(Qt.transparent)
    pintor = QPainter(imagem)
    pintor.setRenderHint(QPainter.Antialiasing)
    renderizador.render(pintor)
    pintor.end()
    return imagem


def icone(nome: str, cor: str, tamanho: int = 48):
    from PySide6.QtGui import QIcon

    return QIcon(pixmap(nome, cor, tamanho))


def arquivo_do_icone(nome: str, cor: str) -> str:
    """SVG colorido gravado na pasta temporária (o estilo do Qt só aceita imagem por arquivo).
    Devolve o caminho com "/"; sem conseguir gravar, "" (fica sem o ícone)."""
    arquivo = Path(tempfile.gettempdir()) / f"parametros_{nome}_{cor.lstrip('#')}.svg"
    conteudo = svg_colorido(nome, cor)
    try:
        if not arquivo.is_file() or arquivo.read_text(encoding="utf-8") != conteudo:
            arquivo.write_text(conteudo, encoding="utf-8")
    except OSError:
        return ""
    return arquivo.as_posix()
