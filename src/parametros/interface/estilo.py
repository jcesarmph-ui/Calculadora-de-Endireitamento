"""Tema e cores — visual PRÓPRIO deste programa (escolhido pelo usuário em 2026-11-24).

- Escuro: "Petróleo Noturno" — o mesmo petróleo do claro, escuro (trocou o "Aço Escovado" no
  mesmo dia, para os dois modos ficarem parecidos).
- Claro: "Petróleo em Cartões" — tom petróleo (azul-esverdeado), caixas como cartões de cantos
  arredondados.
- Painéis de base (fundo, cabeçalho, barra lateral) com degradê BEM LEVE.
- Layout "Painel": barra lateral à esquerda no lugar das abas (ver janela.py).

O significado das cores continua o de todos os programas da MG: vermelho só no botão principal e
em erros; amarelo em todo aviso; verde no que está certo.
"""

from parametros.interface.tema_icones import arquivo_do_icone

ESCURO = {  # Petróleo Noturno: o mesmo petróleo do claro, de noite (2026-11-24)
    "fundo": "#0c1e20", "cabecalho": "#0f2729", "caixa": "#13292b", "campo": "#1b3537",
    "campo_borda": "#3d6466", "borda": "#4f8a8c", "titulo": "#e8f4f2", "texto": "#d3e6e4",
    "texto_campo": "#e8f4f2", "dica": "#8fb1ae", "selecao": "#1f4f4f", "selecao_texto": "#e8f4f2",
    "mouse": "#1a3a3c", "mouse_tabela": "#1a3a3c", "destaque": "#4db6ac",
    "cabecalho_tabela": "#183335", "desativado": "#5f7f7e", "raio": "10px",
    "botao": "#c62828", "botao_mouse": "#e53935", "erro": "#ff7b72", "certo": "#7ed98a",
    "aviso": "#ffd54f",
    # Degradê BEM LEVE nos painéis de base (pedido do usuário): só um respiro de tom.
    "grad_fundo": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0e2123, stop:1 #0a1b1d)",
    "grad_cabecalho": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0e2527, stop:1 #11292b)",
    "grad_lateral": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #12292b, stop:1 #0e2224)",
}
CLARO = {  # Petróleo em Cartões
    "fundo": "#d7e6e5", "cabecalho": "#c4d9d8", "caixa": "#eef6f5", "campo": "#ffffff",
    "campo_borda": "#8fb3b2", "borda": "#2f5e62", "titulo": "#0f2a2d", "texto": "#143235",
    "texto_campo": "#0f2a2d", "dica": "#4a6a6c", "selecao": "#bfe0de", "selecao_texto": "#0f2a2d",
    "mouse": "#e0efee", "mouse_tabela": "#e0efee", "destaque": "#00796b",
    "cabecalho_tabela": "#d2e6e4", "desativado": "#8aa3a2", "raio": "10px",
    "botao": "#c62828", "botao_mouse": "#e53935", "erro": "#b71c1c", "certo": "#1b6b20",
    "aviso": "#8d6e00",  # amarelo-claro sobre fundo claro não se lê: âmbar escuro (padrão MG)
    "grad_fundo": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #dceae9, stop:1 #d0e2e1)",
    "grad_cabecalho": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #c4d9d8, stop:1 #d0e3e2)",
    "grad_lateral": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e6f1f0, stop:1 #d7e6e5)",
}
TEMAS = {"escuro": ESCURO, "claro": CLARO}

# As telas leem daqui; `aplicar_tema` troca o conteúdo (o mesmo dicionário).
CORES = dict(ESCURO)
_tema = ["escuro"]

FONTE = "Bahnschrift"  # letra de placa industrial, já vem no Windows

ESTILO = """
QWidget {{ font-size: 13pt; color: {texto}; font-family: "{fonte}", "Segoe UI"; }}
QMainWindow {{ background: {fundo}; }}
#central {{ background: {grad_fundo}; }}
#faixa_cabecalho {{ background: {grad_cabecalho}; border-bottom: 1px solid {borda}; }}
QDialog, QMessageBox {{ background: {caixa}; }}
QGroupBox {{ font-weight: 600; background: {caixa}; border: 1px solid {borda};
             border-radius: {raio}; margin-top: 14px; padding: 12px 10px 8px 10px; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 6px; color: {titulo}; }}
QGroupBox QLabel {{ font-weight: normal; }}
QLineEdit, QComboBox, QDateEdit {{ background: {campo}; border: 1px solid {campo_borda};
    border-radius: 4px; padding: 6px; color: {texto_campo};
    selection-background-color: {selecao}; selection-color: {selecao_texto}; }}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus {{ border: 1px solid {destaque}; }}
QLineEdit:read-only {{ color: {dica}; }}
QComboBox:hover {{ background: {mouse}; }}
/* Seta moderna (Material Symbols "expand_more") no lugar da setinha antiga do Windows. */
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
    width: 32px; border: none; background: transparent; }}
QComboBox::down-arrow {{ image: url({seta}); width: 22px; height: 22px; }}
QComboBox::down-arrow:on {{ top: 1px; }}
QComboBox::down-arrow:disabled {{ image: url({seta_desativada}); }}
QComboBox QAbstractItemView {{ background: {campo}; color: {texto};
    selection-background-color: {selecao}; selection-color: {selecao_texto}; }}
QListView#sugestoes {{ background: {campo}; color: {texto}; border: 1px solid {borda};
    selection-background-color: {selecao}; selection-color: {selecao_texto}; }}
QPushButton {{ background: {campo}; border: 1px solid {borda}; border-radius: 4px;
               padding: 8px 14px; }}
QPushButton:hover:enabled {{ background: {mouse}; border: 1px solid {destaque}; }}
QPushButton:disabled {{ color: {desativado}; border: 1px solid {campo_borda}; }}
QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled {{ color: {texto_campo}; }}
QDateEdit::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
    width: 34px; border: none; }}
QDateEdit::down-arrow {{ image: url({calendario}); width: 24px; height: 24px; }}
QCalendarWidget QWidget {{ alternate-background-color: {campo}; }}
QCalendarWidget QMenu {{ background: {campo}; color: {texto}; }}
QCalendarWidget QSpinBox {{ background: {campo}; color: {texto_campo}; }}
QCalendarWidget QAbstractItemView {{ background: {campo}; color: {texto};
    selection-background-color: {selecao}; selection-color: {selecao_texto}; }}
QCalendarWidget QToolButton {{ color: {titulo}; background: transparent; font-weight: bold; }}
QCalendarWidget #qt_calendar_navigationbar {{ background: {caixa}; }}
QToolTip {{ background: {campo}; color: {texto}; border: 1px solid {borda}; }}
/* Barra lateral (no lugar das abas): item escolhido com faixa azul-aço/petróleo à esquerda. */
#barra_lateral {{ background: {grad_lateral}; border-right: 1px solid {borda}; }}
QPushButton#lateral {{ background: transparent; border: none; border-left: 4px solid transparent;
    border-radius: 0; text-align: left; padding: 14px 18px; color: {dica}; }}
QPushButton#lateral:hover {{ background: {mouse}; color: {titulo}; border: none;
    border-left: 4px solid {campo_borda}; }}
QPushButton#lateral:checked {{ background: {selecao}; color: {titulo}; font-weight: 600;
    border-left: 4px solid {destaque}; }}
#pagina {{ background: transparent; }}
/* Faixa de fotos da chapa: fundo de campo (nunca branco), foto escolhida com moldura. */
QListWidget#fotos {{ background: {campo}; border: 1px solid {campo_borda}; border-radius: 4px;
    padding: 6px; color: {dica}; outline: none; }}
QListWidget#fotos::item {{ border: 2px solid transparent; border-radius: 4px; padding: 2px;
    margin-right: 6px; }}
QListWidget#fotos::item:hover {{ background: {mouse}; }}
QListWidget#fotos::item:selected {{ background: {selecao}; border: 2px solid {destaque};
    color: {selecao_texto}; }}
QTableWidget {{ background: {caixa}; gridline-color: {campo_borda}; border: none;
                selection-background-color: {selecao}; selection-color: {selecao_texto}; }}
QTableWidget[clicavel="true"]::item:hover {{ background: {mouse_tabela}; }}
QHeaderView::section {{ background: {cabecalho_tabela}; color: {titulo}; font-weight: 600;
                        padding: 6px; border: none; border-right: 1px solid {campo_borda};
                        border-bottom: 2px solid {destaque}; }}
QTableCornerButton::section {{ background: {cabecalho_tabela}; border: none; }}
QScrollBar:vertical {{ background: {caixa}; width: 14px; }}
QScrollBar::handle:vertical {{ background: {campo_borda}; border-radius: 6px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
#titulo {{ font-size: 22pt; font-weight: 600; letter-spacing: 3px; color: {titulo}; }}
#versao {{ color: {dica}; font-size: 10pt; }}
#principal {{ background: {botao}; color: #ffffff; border: none; font-size: 20pt;
              font-weight: 600; letter-spacing: 4px; padding: 10px 40px; }}
#principal:hover {{ background: {botao_mouse}; border: none; }}
#receita {{ font-size: 34pt; font-weight: 600; color: {titulo}; }}
#receita_testada {{ font-size: 34pt; font-weight: 600; color: {certo}; }}
#dica {{ color: {dica}; font-style: italic; }}
#avisos {{ color: {aviso}; }}
#erro {{ color: {erro}; }}
#certo {{ color: {certo}; }}
/* Texto do modo: pequeno, branco no fundo preto (padrão MG, nos dois temas). */
#modo {{ color: #ffffff; background: #000000; font-size: 10pt; padding: 2px 6px;
         border-radius: 3px; }}
#modo[clicavel="true"]:hover {{ background: #333333; }}
QToolButton#botao_tema {{ background: {campo}; border: 1px solid {borda}; border-radius: 6px;
    padding: 3px; }}
QToolButton#botao_tema:hover {{ background: {mouse}; border: 1px solid {destaque}; }}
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
    return ESTILO.format(**CORES, fonte=FONTE,
                         calendario=arquivo_do_icone("calendar_month", CORES["titulo"]),
                         seta=arquivo_do_icone("expand_more", CORES["titulo"]),
                         seta_desativada=arquivo_do_icone("expand_more", CORES["desativado"]))
