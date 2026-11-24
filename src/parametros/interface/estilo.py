"""Tema e cores — o mesmo padrão visual de todos os programas da MG.

Fundo preto, contornos e títulos brancos; vermelho só no botão principal e em erros;
amarelo em avisos; verde no que está certo. Modo claro (cinza) ou escuro, escolhido por pessoa.
"""

from parametros.interface.tema_icones import arquivo_do_icone

ESCURO = {
    "fundo": "#000000", "caixa": "#0a0a0a", "campo": "#161616", "campo_borda": "#3a3a3a",
    "borda": "#e0e0e0", "titulo": "#ffffff", "selecao": "#424242", "botao": "#c62828",
    "botao_mouse": "#e53935", "mouse": "#2e2e2e", "mouse_tabela": "#1e1e1e",
    "certo": "#43a047", "aviso": "#ffd54f", "erro": "#ef5350", "texto": "#f0f0f0",
    "texto_campo": "#ffffff", "dica": "#9e9e9e", "desativado": "#6e6e6e",
    "selecao_texto": "#ffffff",
}
# Claro = o cinza escolhido no SistemaCalibracao 1.2.0 (padrão de todos os programas da MG).
CLARO = {
    "fundo": "#c9c9c9", "caixa": "#dedede", "campo": "#f5f5f5", "campo_borda": "#8a8a8a",
    "borda": "#2b2b2b", "titulo": "#111111", "selecao": "#a9a9a9", "botao": "#c62828",
    "botao_mouse": "#e53935", "mouse": "#cfcfcf", "mouse_tabela": "#d2d2d2",
    "certo": "#2e7d32", "aviso": "#8d6e00", "erro": "#c62828", "texto": "#141414",
    "texto_campo": "#000000", "dica": "#555555", "desativado": "#8f8f8f",
    "selecao_texto": "#000000",
}
TEMAS = {"escuro": ESCURO, "claro": CLARO}

# As telas leem daqui; `aplicar_tema` troca o conteúdo (o mesmo dicionário).
CORES = dict(ESCURO)
_tema = ["escuro"]

FAIXA_VERDE = ("#1b5e20", "#e8f5e9")
FAIXA_AMARELA = ("#ffd54f", "#000000")

ESTILO = """
QWidget {{ font-size: 13pt; color: {texto}; font-family: "Segoe UI"; }}
QMainWindow, #central {{ background: {fundo}; }}
QDialog, QMessageBox {{ background: {caixa}; }}
QGroupBox {{ font-weight: bold; background: {caixa}; border: 1px solid {borda};
             border-radius: 6px; margin-top: 12px; padding: 10px 8px 6px 8px; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; padding: 0 4px; color: {titulo}; }}
QGroupBox QLabel {{ font-weight: normal; }}
QLineEdit, QComboBox, QDateEdit {{ background: {campo}; border: 1px solid {campo_borda};
    border-radius: 4px; padding: 6px; color: {texto_campo};
    selection-background-color: {selecao}; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{ border: 1px solid {borda}; }}
QLineEdit:read-only {{ color: {dica}; }}
QComboBox:hover {{ background: {mouse}; }}
QComboBox QAbstractItemView {{ background: {campo}; color: {texto};
    selection-background-color: {selecao}; }}
QListView#sugestoes {{ background: {campo}; color: {texto}; border: 1px solid {borda};
    selection-background-color: {selecao}; }}
QPushButton {{ background: {campo}; border: 1px solid {borda}; border-radius: 6px;
               padding: 8px 14px; }}
QPushButton:hover:enabled {{ background: {mouse}; }}
QPushButton:disabled {{ color: {desativado}; border: 1px solid {campo_borda}; }}
QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled {{ color: {texto_campo}; }}
QDateEdit::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
    width: 34px; border: none; }}
QDateEdit::down-arrow {{ image: url({calendario}); width: 24px; height: 24px; }}
QCalendarWidget QWidget {{ alternate-background-color: {campo}; }}
QCalendarWidget QMenu {{ background: {campo}; color: {texto}; }}
QCalendarWidget QSpinBox {{ background: {campo}; color: {texto_campo}; }}
QCalendarWidget QAbstractItemView {{ background: {campo}; color: {texto};
    selection-background-color: {selecao}; }}
QCalendarWidget QToolButton {{ color: {titulo}; background: transparent; font-weight: bold; }}
QCalendarWidget #qt_calendar_navigationbar {{ background: {caixa}; }}
QToolTip {{ background: {campo}; color: {texto}; border: 1px solid {borda}; }}
QTabWidget::pane {{ border: 1px solid {borda}; border-radius: 6px; background: {caixa};
                    top: -1px; }}
QTabBar::tab {{ background: {campo}; border: 1px solid {campo_borda}; padding: 8px 22px;
                margin-right: 4px; border-top-left-radius: 6px; border-top-right-radius: 6px; }}
QTabBar::tab:hover:!selected {{ background: {mouse}; }}
QTabBar::tab:selected {{ background: {caixa}; border: 1px solid {borda}; border-bottom: none;
                         font-weight: bold; color: {titulo}; }}
QTableWidget {{ background: {caixa}; gridline-color: {campo_borda}; border: none;
                selection-background-color: {selecao}; selection-color: {selecao_texto}; }}
QTableWidget[clicavel="true"]::item:hover {{ background: {mouse_tabela}; }}
QHeaderView::section {{ background: {campo}; color: {titulo}; font-weight: bold; padding: 6px;
                        border: none; border-right: 1px solid {campo_borda};
                        border-bottom: 1px solid {borda}; }}
QTableCornerButton::section {{ background: {campo}; border: none; }}
QScrollBar:vertical {{ background: {caixa}; width: 14px; }}
QScrollBar::handle:vertical {{ background: {campo_borda}; border-radius: 6px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
#titulo {{ font-size: 22pt; font-weight: bold; letter-spacing: 3px; color: {titulo}; }}
#versao {{ color: {dica}; font-size: 10pt; }}
#principal {{ background: {botao}; color: #ffffff; border: none; font-size: 20pt;
              font-weight: bold; letter-spacing: 4px; padding: 10px 40px; }}
#principal:hover {{ background: {botao_mouse}; }}
#receita {{ font-size: 28pt; font-weight: bold; color: {titulo}; }}
#receita_testada {{ font-size: 28pt; font-weight: bold; color: {certo}; }}
#dica {{ color: {dica}; font-style: italic; }}
#avisos {{ color: {aviso}; }}
#erro {{ color: {erro}; }}
#certo {{ color: {certo}; }}
#modo {{ color: {titulo}; font-size: 10pt; padding: 1px 4px; }}
#modo[clicavel="true"]:hover {{ background: {mouse}; border-radius: 3px; }}
QToolButton#botao_tema {{ background: {campo}; border: 1px solid {borda}; border-radius: 6px;
    padding: 3px; }}
QToolButton#botao_tema:hover {{ background: {mouse}; }}
QToolButton#botao_tema:pressed {{ background: {selecao}; padding: 4px 2px 2px 4px; }}
"""


def aplicar_tema(nome: str) -> None:
    """Troca as cores do programa. Nome desconhecido = escuro."""
    nome = nome if nome in TEMAS else "escuro"
    CORES.clear()
    CORES.update(TEMAS[nome])
    _tema[0] = nome


def tema_claro() -> bool:
    return _tema[0] != "escuro"


def estilo() -> str:
    return ESTILO.format(**CORES, calendario=arquivo_do_icone("calendar_month", CORES["titulo"]))
