"""Janela principal: registro da peça, receita sugerida, tentativas, lista e Lixeira.

Uso em rede (ver `parametros.regras.trava`): com `identidade` (usuário do Windows e nome do PC),
a janela pega a trava de edição ao abrir; se outra pessoa já estiver editando, abre em modo
consulta — "Modo consulta - usuário - PC" no canto superior direito, botões de mudar escondidos
e campos travados, dados se atualizando sozinhos. Clicar nesse texto pede a edição.
"""

import datetime
from pathlib import Path

from PySide6.QtCore import QDate, QEvent, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QImage, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QComboBox,
    QDateEdit,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListView,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from parametros import __version__
from parametros.dados.fotos import FILTRO as FILTRO_FOTOS
from parametros.dados.fotos import FotosDaChapa
from parametros.dados.repositorio import ErroDeGravacao, Repositorio, Trava
from parametros.interface.componentes import CampoComSugestoes, sem_acento
from parametros.interface.estilo import CORES, aplicar_tema, estilo, tema_claro
from parametros.interface.preferencias import gravar_tema
from parametros.interface.recursos import recurso
from parametros.interface.tema_icones import icone, pixmap
from parametros.regras.padronizacao import padronizar, parecidos
from parametros.regras.relatorios import (
    defeitos_por_fornecedor,
    fornecedor,
    indicadores,
    receitas_aprovadas,
    texto_csv,
)
from parametros.regras.setup import (
    DEFEITOS,
    ESCALA_MAX,
    ESCALA_MIN,
    MAQUINAS,
    Classe,
    Registro,
    Resultado,
    Tentativa,
    avisos,
    erros,
    fmt_jogo,
    fmt_jogos,
    sugerir,
)
from parametros.regras.trava import (
    INTERVALO_CONSULTA,
    INTERVALO_SINAL,
    TEMPO_PARADO,
    ObservadorDeSinal,
)

TITULO = "CALCULADORA DE PARÂMETROS – ENDIREITAMENTO"
COLUNAS_TENTATIVAS = ["Nº", "Jogo 1", "Jogo 2", "Jogo 3", "Velocidade", "Defeito observado",
                      "Flecha (mm)", "Resultado", "Observação"]
# Nome curto da classe nas tabelas de relatório (o nome inteiro não cabe na coluna).
CLASSE_CURTA = {Classe.CARBONO.value: "Carbono", Classe.ARBL.value: "ARBL"}
COLUNAS_LISTA = ["Data", "Peça", "Máquina", "Classe", "Norma", "Esp. × Larg. × Comp. (mm)",
                 "Tentativas", "Parâmetro final"]


def numero(texto: str) -> float | None:
    """'2,5' → 2.5; vazio ou inválido → None."""
    try:
        return float(texto.strip().replace(".", "").replace(",", ".")) if texto.strip() else None
    except ValueError:
        return None


def texto_numero(valor: float | None, casas: int = 2) -> str:
    if valor is None:
        return ""
    return f"{valor:.{casas}f}".replace(".", ",")


def data_br(iso: str) -> str:
    partes = iso.split("-")
    return "/".join(reversed(partes)) if len(partes) == 3 else iso


def combo(opcoes: list[str], atual: str | None = None) -> QComboBox:
    caixa = QComboBox()
    caixa.addItems(opcoes)
    if atual is not None and atual in opcoes:
        caixa.setCurrentText(atual)
    return caixa


def combo_jogo(valor: int) -> QComboBox:
    caixa = combo([fmt_jogo(v) for v in range(ESCALA_MIN, ESCALA_MAX + 1)], fmt_jogo(valor))
    caixa.setToolTip("-10 = rolos mais próximos (mais penetração) · 0 = alinhados · "
                     "+10 = afastados")
    return caixa


INICIO_DAS_LETRAS = 0.30  # no logo, o símbolo vai até ~27% da largura; depois vêm as letras


def logo_com_letra_preta(imagem: QPixmap) -> QPixmap:
    """Tema claro: as letras brancas do logo viram pretas (o símbolo não muda)."""
    figura = imagem.toImage().convertToFormat(QImage.Format_ARGB32)
    for x in range(int(figura.width() * INICIO_DAS_LETRAS), figura.width()):
        for y in range(figura.height()):
            cor = figura.pixelColor(x, y)
            if cor.alpha() and min(cor.red(), cor.green(), cor.blue()) > 150:
                figura.setPixelColor(x, y, QColor(0, 0, 0, cor.alpha()))
    return QPixmap.fromImage(figura)


class RotuloClicavel(QLabel):
    """Texto que responde ao clique (o modo no canto, que pede a edição)."""

    clicado = Signal()

    def mousePressEvent(self, evento) -> None:  # noqa: N802 — nome exigido pelo Qt
        if evento.button() == Qt.LeftButton:
            self.clicado.emit()
        super().mousePressEvent(evento)


def tabela(colunas: list[str], clicavel: bool = False) -> QTableWidget:
    t = QTableWidget(0, len(colunas))
    t.setHorizontalHeaderLabels(colunas)
    t.verticalHeader().setVisible(False)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    if clicavel:
        t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        t.setProperty("clicavel", True)
        t.setMouseTracking(True)
        t.viewport().setCursor(Qt.PointingHandCursor)
    return t


class JanelaPrincipal(QMainWindow):
    def __init__(self, repositorio: Repositorio, pasta_dados: Path,
                 identidade: tuple[str, str] | None = None) -> None:
        super().__init__()
        self.repo = repositorio
        self.pasta = pasta_dados
        self.identidade = identidade  # (usuário do Windows, nome do PC); None = sem trava
        self.editando: int | None = None  # id do registro aberto (None = novo)
        self.historico: list[Registro] = []
        self.sugestao = None
        self.fotos = FotosDaChapa(pasta_dados)
        self.fotos_pendentes: list[Path] = []
        self._original: Registro | None = None  # para saber se há algo digitado sem salvar
        self._pode_editar = True
        self.pedido_enviado = False
        self.caixa_pedido: QMessageBox | None = None
        self._pedido_mostrado = None
        self.observador = ObservadorDeSinal()
        self.ultima_atividade = self.agora()
        self.liberou_parado_em: datetime.datetime | None = None
        self.titulo_janela = f"Calculadora de Parâmetros – Endireitamento {__version__}"
        self.setWindowTitle(self.titulo_janela)

        central = QWidget(objectName="central")
        self.setCentralWidget(central)
        geral = QVBoxLayout(central)
        geral.setContentsMargins(0, 0, 0, 0)
        geral.setSpacing(0)
        faixa = QWidget(objectName="faixa_cabecalho")
        faixa.setAttribute(Qt.WA_StyledBackground)
        faixa.setLayout(self._cabecalho())
        geral.addWidget(faixa)
        # Layout "Painel": barra lateral à esquerda no lugar das abas (escolha de 2026-11-24).
        corpo = QHBoxLayout()
        corpo.setSpacing(0)
        barra = QWidget(objectName="barra_lateral")
        barra.setAttribute(Qt.WA_StyledBackground)
        barra.setFixedWidth(250)
        lateral = QVBoxLayout(barra)
        lateral.setContentsMargins(0, 12, 0, 12)
        lateral.setSpacing(2)
        self.abas = QStackedWidget(objectName="pagina")
        self.botoes_laterais: list[tuple[QPushButton, str]] = []
        grupo = QButtonGroup(self)
        for nome, icone_nome, pagina in (("Registro", "edit", self._aba_registro()),
                                         ("Registros salvos", "description", self._aba_lista()),
                                         ("Relatórios", "bar_chart", self._aba_relatorios()),
                                         ("Lixeira", "delete", self._aba_lixeira())):
            indice = self.abas.addWidget(pagina)
            botao = QPushButton(nome, objectName="lateral", checkable=True)
            botao.setIconSize(QSize(22, 22))
            botao.clicked.connect(lambda _=False, i=indice: self.abas.setCurrentIndex(i))
            grupo.addButton(botao)
            lateral.addWidget(botao)
            self.botoes_laterais.append((botao, icone_nome))
        lateral.addStretch()
        self.abas.currentChanged.connect(self._marcar_lateral)
        self.indice_lixeira = self.abas.count() - 1
        self._pintar_laterais()
        self.botoes_laterais[0][0].setChecked(True)
        corpo.addWidget(barra)
        conteudo = QVBoxLayout()
        conteudo.setContentsMargins(12, 8, 12, 12)
        conteudo.addWidget(self.abas)
        corpo.addLayout(conteudo, 1)
        geral.addLayout(corpo, 1)

        self.recarregar()
        self.limpar()

        # Quem edita dá sinal a cada 30 s; quem consulta relê os dados a cada 10 s.
        self.relogio = QTimer(self, interval=int(INTERVALO_SINAL.total_seconds() * 1000))
        self.relogio.timeout.connect(self.a_cada_sinal)
        self.relogio_pedido = QTimer(self, interval=5000)
        self.relogio_pedido.timeout.connect(self.verificar_pedido)
        if identidade is not None:
            self.tentar_editar()
            self.relogio.start()
            self.relogio_pedido.start()
            QApplication.instance().installEventFilter(self)  # mouse/teclado = não está parado

    # ================= montagem =================
    def _cabecalho(self) -> QGridLayout:
        """Logo à esquerda, título no centro; à direita, sol/lua + modo (em cima) e a versão."""
        grade = QGridLayout()
        grade.setContentsMargins(16, 8, 16, 8)
        self.logo = QLabel()
        self._pintar_logo()
        grade.addWidget(self.logo, 0, 0, 2, 1, Qt.AlignLeft | Qt.AlignVCenter)
        grade.addWidget(QLabel(TITULO, objectName="titulo", alignment=Qt.AlignCenter),
                        0, 1, 2, 1)
        canto = QHBoxLayout()
        canto.setSpacing(8)
        self.botao_tema = QToolButton(objectName="botao_tema")
        self.botao_tema.setIconSize(QSize(20, 20))
        self.botao_tema.clicked.connect(self.trocar_tema)
        self._pintar_botao_tema()
        self.cadeado = QLabel()
        self.rotulo_modo = RotuloClicavel("Modo edição", objectName="modo")
        self.rotulo_modo.clicado.connect(self.pedir_edicao)
        canto.addStretch()
        canto.addWidget(self.botao_tema)
        canto.addSpacing(6)
        canto.addWidget(self.cadeado)
        canto.addWidget(self.rotulo_modo)
        grade.addLayout(canto, 0, 2, Qt.AlignRight | Qt.AlignTop)
        grade.addWidget(QLabel(f"versão {__version__}", objectName="versao"), 1, 2,
                        Qt.AlignRight | Qt.AlignBottom)
        grade.setColumnStretch(0, 1)
        grade.setColumnStretch(2, 1)  # coluna do mesmo tamanho da do logo → título no centro
        self._pintar_cadeado()
        return grade

    def _pintar_logo(self) -> None:
        arquivo = recurso("logo_mg.png", self.pasta)
        if arquivo.is_file():
            imagem = QPixmap(str(arquivo)).scaledToHeight(64, Qt.SmoothTransformation)
            self.logo.setPixmap(logo_com_letra_preta(imagem) if tema_claro() else imagem)

    def _pintar_botao_tema(self) -> None:
        """No escuro mostra o sol (vai para o claro); no claro, a lua."""
        claro = tema_claro()
        self.botao_tema.setIcon(icone("dark_mode" if claro else "light_mode", CORES["titulo"]))
        self.botao_tema.setToolTip("Mudar para modo escuro" if claro
                                   else "Mudar para modo claro")

    def _pintar_laterais(self) -> None:
        for botao, nome in self.botoes_laterais:
            botao.setIcon(icone(nome, CORES["titulo"]))
        if hasattr(self, "botao_exportar"):
            self.botao_exportar.setIcon(icone("download", CORES["titulo"]))

    def _marcar_lateral(self, indice: int) -> None:
        self.botoes_laterais[indice][0].setChecked(True)

    def _pintar_cadeado(self) -> None:
        self.cadeado.setPixmap(pixmap("lock_open" if self._pode_editar else "lock",
                                      CORES["titulo"], 16))

    def trocar_tema(self) -> None:
        """Claro ↔ escuro na hora, sem fechar nada; guarda a escolha da pessoa."""
        novo = "escuro" if tema_claro() else "claro"
        aplicar_tema(novo)
        gravar_tema(novo)
        QApplication.instance().setStyleSheet(estilo())
        self._pintar_logo()
        self._pintar_botao_tema()
        self._pintar_cadeado()
        self._pintar_laterais()
        self.busca.removeAction(self.acao_lupa)
        self.acao_lupa = self.busca.addAction(icone("search", CORES["dica"]),
                                              QLineEdit.LeadingPosition)
        self.mostrar_mensagens()

    def _aba_registro(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)

        # ---- faixa 1: dados da peça | receita sugerida (mesma altura) ----
        faixa = QHBoxLayout()
        caixa_dados = QGroupBox("Dados da peça")
        grade = QGridLayout(caixa_dados)
        self.peca = QLineEdit()
        self.maquina = combo([""] + list(MAQUINAS))
        self.classe = combo([""] + [c.value for c in Classe])
        self.classe.setToolTip("ARBL = aço de alta resistência e baixa liga (ex.: S700MC, LN): "
                               "exige mais penetração e velocidade reduzida")
        self.norma = CampoComSugestoes()
        self.norma.setPlaceholderText("ex.: SAE 1020, S700MC")
        self.espessura = QLineEdit(placeholderText="ex.: 2,00")
        self.largura = QLineEdit(placeholderText="ex.: 1200")
        self.comprimento = QLineEdit(placeholderText="ex.: 3000")
        self.fornecedor = CampoComSugestoes()
        self.fornecedor.setPlaceholderText("fornecedor e/ou corrida da bobina")
        self.operador = CampoComSugestoes()
        self.data = QDateEdit(calendarPopup=True, displayFormat="dd/MM/yyyy")
        campos = [("Nº da peça", self.peca), ("Máquina", self.maquina),
                  ("Classe do material", self.classe), ("Norma do material", self.norma),
                  ("Espessura (mm)", self.espessura), ("Largura (mm)", self.largura),
                  ("Comprimento (mm)", self.comprimento), ("Fornecedor / Corrida", self.fornecedor),
                  ("Operador", self.operador), ("Data", self.data)]
        # Aviso amarelo embaixo dos campos de nome: "parece com: ..." (só ocupa lugar com texto).
        self.avisos_nome: dict[QLineEdit, QLabel] = {}
        for n, (rotulo, campo) in enumerate(campos):
            linha, coluna = divmod(n, 5)
            grade.addWidget(QLabel(rotulo), linha * 3, coluna)
            grade.addWidget(campo, linha * 3 + 1, coluna)
            if campo in (self.norma, self.fornecedor, self.operador):
                aviso = QLabel(objectName="avisos", wordWrap=True)
                aviso.hide()
                grade.addWidget(aviso, linha * 3 + 2, coluna)
                self.avisos_nome[campo] = aviso
                campo.textChanged.connect(lambda _t, c=campo: self._avisar_parecidos(c))
        for c in range(5):
            grade.setColumnStretch(c, 1)
        self.limites = QLabel(objectName="dica")
        grade.addWidget(self.limites, 6, 0, 1, 5)

        caixa_receita = QGroupBox("Receita sugerida (J1 / J2 / J3)")
        lr = QVBoxLayout(caixa_receita)
        self.receita = QLabel("—", objectName="receita", alignment=Qt.AlignCenter)
        self.receita.setWordWrap(False)  # J1 / J2 / J3 sempre numa linha só
        self.receita_vel = QLabel(alignment=Qt.AlignCenter)
        self.receita_origem = QLabel(objectName="dica", alignment=Qt.AlignCenter, wordWrap=True)
        self.usar_receita = QPushButton("Usar na tentativa")
        self.usar_receita.setToolTip("Copia a receita sugerida para a última tentativa")
        self.usar_receita.clicked.connect(self.aplicar_receita)
        lr.addStretch()
        lr.addWidget(self.receita)
        lr.addWidget(self.receita_vel)
        lr.addWidget(self.receita_origem)
        lr.addStretch()
        lr.addWidget(self.usar_receita, alignment=Qt.AlignCenter)

        # A caixa da receita nunca fica mais estreita que o pior caso, para não quebrar a linha.
        caixa_receita.setMinimumWidth(self._largura_receita() + 60)
        faixa.addWidget(caixa_dados, 3)
        faixa.addWidget(caixa_receita, 1)
        layout.addLayout(faixa)

        # ---- faixa 2: tentativas ----
        caixa_tent = QGroupBox("Tentativas de aplainamento")
        lt = QVBoxLayout(caixa_tent)
        lt.addWidget(QLabel("Registre cada tentativa na ordem em que foi feita. Marque como "
                            "\"Aprovada (final)\" a que deixou a chapa plana.", objectName="dica"))
        self.tentativas = tabela(COLUNAS_TENTATIVAS)
        cab = self.tentativas.horizontalHeader()
        cab.setSectionResizeMode(QHeaderView.ResizeToContents)
        cab.setSectionResizeMode(5, QHeaderView.Stretch)
        cab.setSectionResizeMode(8, QHeaderView.Stretch)
        self.tentativas.verticalHeader().setDefaultSectionSize(46)
        lt.addWidget(self.tentativas, 1)
        botoes = QHBoxLayout()
        self.botao_mais = QPushButton("Mais uma tentativa")
        self.botao_mais.clicked.connect(lambda: self.adicionar_tentativa())
        self.botao_menos = QPushButton("Remover tentativa selecionada")
        self.botao_menos.clicked.connect(self.remover_tentativa)
        botoes.addWidget(self.botao_mais)
        botoes.addWidget(self.botao_menos)
        botoes.addStretch()
        lt.addLayout(botoes)
        layout.addWidget(caixa_tent, 1)

        # ---- faixa: fotos da chapa (na mesa, com a régua mostrando a flecha) ----
        caixa_fotos = QGroupBox("Fotos da chapa")
        lf = QHBoxLayout(caixa_fotos)
        self.lista_fotos = QListWidget(objectName="fotos")
        self.lista_fotos.setViewMode(QListView.IconMode)
        self.lista_fotos.setFlow(QListView.LeftToRight)
        self.lista_fotos.setWrapping(False)
        self.lista_fotos.setIconSize(QSize(160, 110))
        self.lista_fotos.setMovement(QListView.Static)
        self.lista_fotos.setFixedHeight(170)
        self.lista_fotos.setToolTip("Clique duas vezes para abrir a foto grande")
        self.lista_fotos.itemDoubleClicked.connect(self.abrir_foto)
        lf.addWidget(self.lista_fotos, 1)
        botoes_fotos = QVBoxLayout()
        self.dica_fotos = QLabel(objectName="dica", wordWrap=True)
        self.botao_add_foto = QPushButton("Adicionar foto")
        self.botao_add_foto.clicked.connect(self.adicionar_foto)
        self.botao_rem_foto = QPushButton("Remover foto")
        self.botao_rem_foto.clicked.connect(self.remover_foto)
        botoes_fotos.addWidget(self.dica_fotos)
        botoes_fotos.addStretch()
        botoes_fotos.addWidget(self.botao_add_foto)
        botoes_fotos.addWidget(self.botao_rem_foto)
        lf.addLayout(botoes_fotos)
        layout.addWidget(caixa_fotos)

        # ---- faixa 3: avisos + salvar ----
        rodape = QHBoxLayout()
        self.mensagens = QLabel(wordWrap=True, textFormat=Qt.RichText)
        self.mensagens.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.botao_novo = QPushButton("Novo registro")
        self.botao_novo.clicked.connect(self.limpar)
        self.botao_salvar = QPushButton("SALVAR", objectName="principal")
        self.botao_salvar.clicked.connect(self.salvar)
        rodape.addWidget(self.mensagens, 1)
        rodape.addWidget(self.botao_novo, alignment=Qt.AlignBottom)
        rodape.addWidget(self.botao_salvar, alignment=Qt.AlignBottom)
        layout.addLayout(rodape)

        for campo in (self.maquina, self.classe):
            campo.currentTextChanged.connect(self.atualizar)
        for campo in (self.peca, self.norma, self.espessura, self.largura, self.comprimento):
            campo.textChanged.connect(self.atualizar)
        return aba

    @staticmethod
    def _largura_receita() -> int:
        """Largura de "-10 / -10 / -10" na letra da receita (34pt, seminegrito)."""
        from PySide6.QtGui import QFont, QFontMetrics

        from parametros.interface.estilo import FONTE

        fonte = QFont(FONTE)
        fonte.setPointSize(34)
        fonte.setWeight(QFont.DemiBold)
        return QFontMetrics(fonte).horizontalAdvance("-10 / -10 / -10")

    def _aba_lista(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        filtros = QHBoxLayout()
        self.busca = QLineEdit(placeholderText="Pesquisar peça, norma, fornecedor ou operador")
        self.acao_lupa = self.busca.addAction(icone("search", CORES["dica"]),
                                              QLineEdit.LeadingPosition)
        self.filtro_maquina = combo(["Todas as máquinas"] + list(MAQUINAS))
        self.busca.textChanged.connect(self.mostrar_lista)
        self.filtro_maquina.currentTextChanged.connect(self.mostrar_lista)
        filtros.addWidget(self.busca, 1)
        filtros.addWidget(self.filtro_maquina)
        layout.addLayout(filtros)
        layout.addWidget(QLabel("Clique numa linha para abrir o registro.", objectName="dica"))
        self.lista = tabela(COLUNAS_LISTA, clicavel=True)
        self.lista.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.lista.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.lista.cellClicked.connect(self.abrir_da_lista)
        layout.addWidget(self.lista, 1)
        rodape = QHBoxLayout()
        self.contagem = QLabel(objectName="dica")
        rodape.addWidget(self.contagem, 1)
        self.botao_lixo = QPushButton("Mandar para a Lixeira")
        self.botao_lixo.clicked.connect(self.mandar_para_lixeira)
        rodape.addWidget(self.botao_lixo)
        layout.addLayout(rodape)
        return aba

    def _aba_relatorios(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        topo = QHBoxLayout()
        topo.addWidget(QLabel("Relatórios calculados com todos os registros salvos.",
                              objectName="dica"), 1)
        self.filtro_relatorio = combo(["Todas as máquinas"] + list(MAQUINAS))
        self.filtro_relatorio.currentTextChanged.connect(self.mostrar_relatorios)
        topo.addWidget(self.filtro_relatorio)
        layout.addLayout(topo)
        # Faixa 1: quatro indicadores do mesmo tamanho.
        faixa = QHBoxLayout()
        self.indicadores: dict[str, QLabel] = {}
        for chave, titulo, dica in (
                ("registros", "Registros", "Peças registradas"),
                ("aprovados", "Aprovados", "Peças com uma tentativa \"Aprovada (final)\""),
                ("andamento", "Em andamento", "Peças ainda sem tentativa aprovada"),
                ("media", "Tentativas até aprovar",
                 "Média de tentativas até a aprovada. Quanto menor, melhor: mostra se a "
                 "receita sugerida está acertando")):
            caixa = QGroupBox(titulo)
            caixa.setToolTip(dica)
            lc = QVBoxLayout(caixa)
            valor = QLabel("—", objectName="receita", alignment=Qt.AlignCenter)
            lc.addWidget(valor)
            self.indicadores[chave] = valor
            faixa.addWidget(caixa, 1)
        layout.addLayout(faixa)
        # Faixa 2: livro de receitas | defeitos (mesma altura e largura).
        faixa2 = QHBoxLayout()
        caixa_rec = QGroupBox("Receitas aprovadas")
        lr = QVBoxLayout(caixa_rec)
        self.tabela_receitas = tabela(["Máquina", "Classe", "Norma", "Esp. (mm)",
                                       "Receita J1 / J2 / J3", "Velocidade", "Peça", "Data",
                                       "Tentativas"])
        self.tabela_receitas.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabela_receitas.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabela_receitas.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeToContents)
        lr.addWidget(self.tabela_receitas)
        caixa_def = QGroupBox("Defeitos mais frequentes por fornecedor")
        ld = QVBoxLayout(caixa_def)
        ld.addWidget(QLabel("Conta cada tentativa com defeito (\"Plana / OK\" não entra). Ajuda "
                            "a mostrar ao fornecedor o que mais aparece.", objectName="dica",
                            wordWrap=True))
        self.tabela_defeitos = tabela(["Fornecedor", "Defeito observado", "Vezes"])
        self.tabela_defeitos.setEditTriggers(QAbstractItemView.NoEditTriggers)
        cab = self.tabela_defeitos.horizontalHeader()
        cab.setSectionResizeMode(QHeaderView.Stretch)
        cab.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        ld.addWidget(self.tabela_defeitos)
        faixa2.addWidget(caixa_rec, 3)
        faixa2.addWidget(caixa_def, 2)
        layout.addLayout(faixa2, 1)
        rodape = QHBoxLayout()
        rodape.addStretch()
        exportar = QPushButton("Exportar para Excel")
        exportar.setToolTip("Gera uma planilha com todas as tentativas de todos os registros")
        exportar.setIconSize(QSize(22, 22))
        self.botao_exportar = exportar
        exportar.clicked.connect(self.exportar_excel)
        rodape.addWidget(exportar)
        layout.addLayout(rodape)
        return aba

    def mostrar_relatorios(self) -> None:
        maq = self.filtro_relatorio.currentText()
        dados = [r for r in self.historico if maq not in MAQUINAS or r.maquina == maq]
        ind = indicadores(dados)
        self.indicadores["registros"].setText(str(ind.registros))
        self.indicadores["aprovados"].setText(str(ind.aprovados))
        self.indicadores["andamento"].setText(str(ind.em_andamento))
        self.indicadores["media"].setText("—" if ind.media_tentativas is None
                                          else f"{ind.media_tentativas:.1f}".replace(".", ","))
        self.tabela_receitas.setRowCount(0)
        for x in receitas_aprovadas(dados):
            self._linha(self.tabela_receitas, [
                x.maquina, CLASSE_CURTA.get(x.classe, x.classe), x.norma,
                texto_numero(x.espessura), x.receita,
                x.velocidade or "—", x.peca, data_br(x.data), str(x.tentativas)])
        self.tabela_defeitos.setRowCount(0)
        for forn, defeito, vezes in defeitos_por_fornecedor(dados):
            self._linha(self.tabela_defeitos, [forn, defeito, str(vezes)])

    @staticmethod
    def _linha(tab: QTableWidget, textos: list[str]) -> None:
        n = tab.rowCount()
        tab.insertRow(n)
        for c, texto in enumerate(textos):
            tab.setItem(n, c, QTableWidgetItem(texto))

    def exportar_excel(self) -> None:
        sugestao = str(Path.home() / "Documents" /
                       f"endireitamento_{datetime.date.today().isoformat()}.csv")
        caminho, _ = QFileDialog.getSaveFileName(self, "Exportar para Excel", sugestao,
                                                 "Planilha (*.csv)")
        if caminho:
            self.salvar_planilha(Path(caminho))

    def salvar_planilha(self, caminho: Path) -> bool:
        try:
            caminho.write_text(texto_csv(self.historico), encoding="utf-8")
        except OSError as erro:
            QMessageBox.warning(self, "Não foi exportado",
                                f"Não consegui gravar o arquivo:\n{erro}")
            return False
        QMessageBox.information(self, "Exportado", f"Planilha gravada em:\n{caminho}")
        return True

    def _aba_lixeira(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        layout.addWidget(QLabel("Registros excluídos. Restaure ou exclua de vez.",
                                objectName="dica"))
        self.lixeira = tabela(COLUNAS_LISTA, clicavel=True)
        self.lixeira.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.lixeira.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        layout.addWidget(self.lixeira, 1)
        botoes = QHBoxLayout()
        botoes.addStretch()
        self.botao_restaurar = QPushButton("Restaurar")
        self.botao_restaurar.clicked.connect(self.restaurar)
        self.botao_excluir = QPushButton("Excluir permanentemente")
        self.botao_excluir.clicked.connect(self.excluir_de_vez)
        botoes.addWidget(self.botao_restaurar)
        botoes.addWidget(self.botao_excluir)
        layout.addLayout(botoes)
        return aba

    # ================= tentativas =================
    def adicionar_tentativa(self, t: Tentativa | None = None) -> None:
        t = t or Tentativa()
        tab = self.tentativas
        n = tab.rowCount()
        tab.insertRow(n)
        numero_item = QTableWidgetItem(str(n + 1))
        numero_item.setFlags(Qt.ItemIsEnabled)
        numero_item.setTextAlignment(Qt.AlignCenter)
        tab.setItem(n, 0, numero_item)
        widgets = [combo_jogo(t.j1), combo_jogo(t.j2), combo_jogo(t.j3),
                   QLineEdit(t.velocidade, placeholderText="ex.: 12 m/min"),
                   combo(DEFEITOS, t.defeito),
                   QLineEdit(texto_numero(t.flecha, 1), placeholderText="mm"),
                   combo([r.value for r in Resultado], t.resultado),
                   QLineEdit(t.observacao)]
        for coluna, w in enumerate(widgets, 1):
            tab.setCellWidget(n, coluna, w)
            sinal = getattr(w, "currentTextChanged", None) or w.textChanged
            sinal.connect(self.atualizar)
            self._travar_campo(w, not self._pode_editar)
        self.atualizar()

    def remover_tentativa(self) -> None:
        linha = self.tentativas.currentRow()
        if linha < 0:
            linha = self.tentativas.rowCount() - 1
        if linha < 0:
            return
        self.tentativas.removeRow(linha)
        for n in range(self.tentativas.rowCount()):
            self.tentativas.item(n, 0).setText(str(n + 1))
        self.atualizar()

    def ler_tentativas(self) -> list[Tentativa]:
        tab = self.tentativas
        lista = []
        for n in range(tab.rowCount()):
            w = [tab.cellWidget(n, c) for c in range(1, 9)]
            lista.append(Tentativa(
                j1=int(w[0].currentText()), j2=int(w[1].currentText()),
                j3=int(w[2].currentText()), velocidade=w[3].text().strip(),
                defeito=w[4].currentText(), flecha=numero(w[5].text()),
                resultado=Resultado(w[6].currentText()), observacao=w[7].text().strip()))
        return lista

    # ================= formulário =================
    def ler_formulario(self) -> Registro:
        return Registro(
            peca=self.peca.text().strip(), maquina=self.maquina.currentText(),
            classe=self.classe.currentText(), norma=self.norma.text().strip(),
            espessura=numero(self.espessura.text()), largura=numero(self.largura.text()),
            comprimento=numero(self.comprimento.text()),
            fornecedor=self.fornecedor.text().strip(), operador=self.operador.text().strip(),
            data=self.data.date().toString("yyyy-MM-dd"), tentativas=self.ler_tentativas(),
            id=self.editando)

    def preencher(self, r: Registro) -> None:
        self.editando = r.id
        self.peca.setText(r.peca)
        self.maquina.setCurrentText(r.maquina)
        self.classe.setCurrentText(r.classe)
        self.norma.setText(r.norma)
        self.espessura.setText(texto_numero(r.espessura))
        self.largura.setText(texto_numero(r.largura, 0))
        self.comprimento.setText(texto_numero(r.comprimento, 0))
        self.fornecedor.setText(r.fornecedor)
        self.operador.setText(r.operador)
        self.data.setDate(QDate.fromString(r.data, "yyyy-MM-dd"))
        self.tentativas.setRowCount(0)
        for t in r.tentativas:
            self.adicionar_tentativa(t)
        self._original = self.ler_formulario()
        self.fotos_pendentes = []
        self.mostrar_fotos()
        self.mostrar_mensagens()

    def limpar(self) -> None:
        self.preencher(Registro(data=QDate.currentDate().toString("yyyy-MM-dd")))
        self.adicionar_tentativa()
        self._original = self.ler_formulario()

    def tem_alteracao(self) -> bool:
        """Há algo digitado e ainda não salvo?"""
        return bool(getattr(self, "fotos_pendentes", None)) or (
            self._original is not None and self.ler_formulario() != self._original)

    def atualizar(self) -> None:
        """A cada mudança: limites da máquina, receita sugerida e avisos."""
        maq = MAQUINAS.get(self.maquina.currentText())
        self.limites.setText(f"{maq.nome}: largura até {maq.largura_max:.0f} mm · espessura até "
                             f"{texto_numero(maq.espessura_max)} mm" if maq else "")
        esp = numero(self.espessura.text())
        if maq and self.classe.currentText() and esp:
            outros = [r for r in self.historico if r.id != self.editando]
            s = sugerir(maq.nome, self.classe.currentText(), esp, self.norma.text(), outros)
            self.sugestao = s
            self.receita.setText(fmt_jogos(s.j1, s.j2, s.j3))
            self.receita.setObjectName("receita_testada" if s.testada else "receita")
            self.receita_vel.setText(f"Velocidade: {s.velocidade}")
            self.receita_origem.setText(s.origem + ("" if s.testada else
                                                   " — ainda NÃO testada nesta máquina"))
            self.usar_receita.setEnabled(True)
        else:
            self.sugestao = None
            self.receita.setText("—")
            self.receita.setObjectName("receita")
            self.receita_vel.setText("")
            self.receita_origem.setText("Preencha máquina, classe e espessura.")
            self.usar_receita.setEnabled(False)
        self.receita.style().unpolish(self.receita)
        self.receita.style().polish(self.receita)
        self.mostrar_mensagens()

    def mostrar_mensagens(self, lista_erros: list[str] | None = None, ok: str = "") -> None:
        if not hasattr(self, "mensagens"):
            return
        partes = [f'<span style="color:{CORES["certo"]}">✔ {ok}</span>'] if ok else []
        partes += [f'<span style="color:{CORES["erro"]}">✖ {e}</span>'
                   for e in lista_erros or []]
        partes += [f'<span style="color:{CORES["aviso"]}">⚠ {a}</span>'
                   for a in avisos(self.ler_formulario())]
        self.mensagens.setText("<br>".join(partes))

    def aplicar_receita(self) -> None:
        if self.sugestao is None:
            return
        if self.tentativas.rowCount() == 0:
            self.adicionar_tentativa()
        n = self.tentativas.rowCount() - 1
        for coluna, valor in zip((1, 2, 3), (self.sugestao.j1, self.sugestao.j2,
                                             self.sugestao.j3), strict=True):
            self.tentativas.cellWidget(n, coluna).setCurrentText(fmt_jogo(valor))
        if not self.tentativas.cellWidget(n, 4).text():
            self.tentativas.cellWidget(n, 4).setText(self.sugestao.velocidade)

    # ---------- fotos da chapa ----------
    def mostrar_fotos(self) -> None:
        self.lista_fotos.clear()
        for caminho, salva in ([(f, True) for f in self.fotos.listar(self.editando)]
                               + [(f, False) for f in self.fotos_pendentes]):
            imagem = QPixmap(str(caminho))
            if not imagem.isNull():
                imagem = imagem.scaled(160, 110, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            item = QListWidgetItem(QIcon(imagem), "" if salva else "ainda não salva")
            item.setData(Qt.UserRole, (str(caminho), salva))
            item.setToolTip(caminho.name)
            self.lista_fotos.addItem(item)
        total = self.lista_fotos.count()
        self.dica_fotos.setText("Foto da chapa na mesa, com a régua mostrando a flecha."
                                if total == 0 else f"{total} foto(s)")

    def adicionar_foto(self) -> None:
        arquivos, _ = QFileDialog.getOpenFileNames(self, "Adicionar foto da chapa",
                                                   str(Path.home() / "Pictures"), FILTRO_FOTOS)
        self.receber_fotos([Path(a) for a in arquivos])

    def receber_fotos(self, arquivos: list[Path]) -> None:
        """Registro já salvo: copia na hora. Novo: guarda para copiar ao SALVAR."""
        for arquivo in arquivos:
            if self.editando is None:
                self.fotos_pendentes.append(arquivo)
                continue
            try:
                self.fotos.adicionar(self.editando, arquivo)
            except (OSError, ValueError) as erro:
                self.mostrar_mensagens([f"Foto não adicionada: {erro}"])
        self.mostrar_fotos()

    def remover_foto(self) -> None:
        item = self.lista_fotos.currentItem()
        if item is None:
            return
        caminho, salva = item.data(Qt.UserRole)
        if not salva:
            self.fotos_pendentes.remove(Path(caminho))
        else:
            try:
                self.fotos.remover(Path(caminho))
            except OSError as erro:
                self.mostrar_mensagens([f"Foto não removida: {erro}"])
        self.mostrar_fotos()

    def abrir_foto(self, item: QListWidgetItem) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(item.data(Qt.UserRole)[0]))

    # ---------- nunca deixar o mesmo nome virar dois ----------
    def _usados(self, campo: QLineEdit) -> list[str]:
        """Nomes já gravados nesse campo (com repetição, para saber a grafia da maioria).
        No fornecedor só conta o nome (a corrida, depois da "/", muda sempre)."""
        if campo is self.norma:
            return [r.norma for r in self.historico]
        if campo is self.operador:
            return [r.operador for r in self.historico]
        return [fornecedor(r.fornecedor) for r in self.historico if r.fornecedor.strip()]

    def _nome_do_campo(self, campo: QLineEdit) -> str:
        texto = campo.text()
        return texto.split("/")[0] if campo is self.fornecedor else texto

    def _parecidos(self, campo: QLineEdit) -> list[str]:
        return parecidos(self._nome_do_campo(campo), self._usados(campo))

    def _avisar_parecidos(self, campo: QLineEdit) -> None:
        aviso = self.avisos_nome[campo]
        achados = self._parecidos(campo)
        aviso.setText("⚠ Parece com: " + ", ".join(achados) if achados else "")
        aviso.setVisible(bool(achados))

    def _padronizar_nomes(self, registro: Registro) -> None:
        """Mesmo nome com outra grafia ("sae 1020") fica com a grafia já usada ("SAE 1020")."""
        registro.norma = padronizar(registro.norma, self._usados(self.norma))
        registro.operador = padronizar(registro.operador, self._usados(self.operador))
        if registro.fornecedor:
            nome, barra, corrida = registro.fornecedor.partition("/")
            nome = padronizar(nome, self._usados(self.fornecedor))
            registro.fornecedor = f"{nome} / {corrida.strip()}" if barra else nome

    def confirmar_nomes_novos(self, novos: list[str]) -> bool:
        """Nome novo parecido com um já usado: pergunta antes de criar."""
        caixa = QMessageBox(QMessageBox.Question, "Nome novo",
                            "Estes nomes ainda não existem, mas parecem com outros já usados:"
                            "\n\n" + "\n".join(novos) + "\n\nCriar mesmo assim?", parent=self)
        criar = caixa.addButton("Criar novo", QMessageBox.AcceptRole)
        caixa.addButton("Voltar e escolher da lista", QMessageBox.RejectRole)
        caixa.exec()
        return caixa.clickedButton() is criar

    def salvar(self) -> None:
        registro = self.ler_formulario()
        problemas = erros(registro)
        if problemas:
            self.mostrar_mensagens(problemas)
            return
        novos = [f"{self._nome_do_campo(c).strip()} (parece com: {', '.join(self._parecidos(c))})"
                 for c in (self.norma, self.fornecedor, self.operador) if self._parecidos(c)]
        if novos and not self.confirmar_nomes_novos(novos):
            return
        self._padronizar_nomes(registro)
        try:
            self.repo.salvar(registro)
            for foto in self.fotos_pendentes:  # fotos escolhidas antes de salvar
                self.fotos.adicionar(registro.id, foto)
        except OSError as erro:
            self.mostrar_mensagens([f"Registro salvo, mas uma foto não foi copiada: {erro}"])
            self.recarregar()
            return
        except ErroDeGravacao as erro:
            self.mostrar_mensagens([str(erro)])
            return
        self.recarregar()
        self.limpar()
        self.mostrar_mensagens(ok=f"Registro da peça {registro.peca} salvo.")

    # ================= lista e Lixeira =================
    def recarregar(self) -> None:
        self.historico = self.repo.registros()
        for campo, nome in ((self.norma, "norma"), (self.fornecedor, "fornecedor"),
                            (self.operador, "operador")):
            campo.definir_nomes(self.repo.nomes_usados(nome))
        self.mostrar_lista()
        self.mostrar_relatorios()
        self._encher(self.lixeira, self.repo.registros(lixeira=True))

    def _filtrados(self) -> list[Registro]:
        chave = sem_acento(self.busca.text().strip())
        maq = self.filtro_maquina.currentText()
        return [r for r in self.historico
                if (maq not in MAQUINAS or r.maquina == maq)
                and chave in sem_acento(f"{r.peca} {r.norma} {r.fornecedor} {r.operador}")]

    def mostrar_lista(self) -> None:
        dados = self._filtrados()
        self._encher(self.lista, dados)
        self.contagem.setText(f"{len(dados)} registro(s) exibido(s) · {len(self.historico)} "
                              "no total")

    def _encher(self, tab: QTableWidget, dados: list[Registro]) -> None:
        tab.setRowCount(0)
        for r in dados:
            n = tab.rowCount()
            tab.insertRow(n)
            final = r.final()
            medidas = (f"{texto_numero(r.espessura)} × {texto_numero(r.largura, 0)} × "
                       f"{texto_numero(r.comprimento, 0)}")
            textos = [data_br(r.data), r.peca, r.maquina, r.classe, r.norma, medidas,
                      str(len(r.tentativas)),
                      fmt_jogos(final.j1, final.j2, final.j3) if final else "Em andamento"]
            for c, texto in enumerate(textos):
                item = QTableWidgetItem(texto)
                item.setData(Qt.UserRole, r.id)
                if c == 7:
                    fundo, letra = ("#1b5e20", "#e8f5e9") if final else ("#ffd54f", "#000000")
                    item.setBackground(QColor(fundo))
                    item.setForeground(QColor(letra))
                    item.setTextAlignment(Qt.AlignCenter)
                tab.setItem(n, c, item)

    def _id_selecionado(self, tab: QTableWidget) -> int | None:
        linha = tab.currentRow()
        return tab.item(linha, 0).data(Qt.UserRole) if linha >= 0 else None

    def abrir_da_lista(self, linha: int, _coluna: int) -> None:
        rid = self.lista.item(linha, 0).data(Qt.UserRole)
        registro = next(r for r in self.historico if r.id == rid)
        self.preencher(registro)
        self.abas.setCurrentIndex(0)
        acao = "Editando" if self._pode_editar else "Consultando"
        self.mostrar_mensagens(ok=f"{acao} o registro da peça {registro.peca}.")

    def mandar_para_lixeira(self) -> None:
        rid = self._id_selecionado(self.lista)
        if rid is None:
            return
        if not self._gravar(self.repo.mandar_para_lixeira, rid):
            return
        if self.editando == rid:
            self.limpar()
        self.recarregar()

    def restaurar(self) -> None:
        rid = self._id_selecionado(self.lixeira)
        if rid is not None and self._gravar(self.repo.restaurar, rid):
            self.recarregar()

    def excluir_de_vez(self) -> None:
        rid = self._id_selecionado(self.lixeira)
        if rid is None:
            return
        resposta = QMessageBox.question(self, "Excluir permanentemente",
                                        "Excluir este registro para sempre? Não dá para desfazer.")
        if resposta == QMessageBox.Yes and self._gravar(self.repo.excluir_de_vez, rid):
            try:
                self.fotos.excluir_registro(rid)
            except OSError:
                pass  # a pasta fica lá; não atrapalha nada
            self.recarregar()

    def _gravar(self, acao, *args) -> bool:
        """Faz a gravação; recusada (consulta ou banco ocupado), avisa e devolve False."""
        try:
            acao(*args)
        except ErroDeGravacao as erro:
            QMessageBox.warning(self, "Não foi gravado", str(erro))
            return False
        return True

    # ================= trava de edição =================
    @staticmethod
    def agora() -> datetime.datetime:
        return datetime.datetime.now()

    def _campos(self) -> list[QWidget]:
        return [self.peca, self.maquina, self.classe, self.norma, self.espessura, self.largura,
                self.comprimento, self.fornecedor, self.operador, self.data]

    @staticmethod
    def _travar_campo(campo: QWidget, travar: bool) -> None:
        """Modo consulta: não dá nem para começar a digitar."""
        if isinstance(campo, QLineEdit):
            campo.setReadOnly(travar)
        else:
            campo.setEnabled(not travar)

    def definir_edicao(self, pode: bool) -> None:
        self._pode_editar = pode
        for botao in (self.usar_receita, self.botao_mais, self.botao_menos, self.botao_novo,
                      self.botao_add_foto, self.botao_rem_foto,
                      self.botao_salvar, self.botao_lixo, self.botao_restaurar,
                      self.botao_excluir):
            botao.setVisible(pode)
        campos = self._campos() + [self.tentativas.cellWidget(n, c)
                                   for n in range(self.tentativas.rowCount())
                                   for c in range(1, 9)]
        for campo in campos:
            self._travar_campo(campo, not pode)
        self._pintar_cadeado()

    def tentar_editar(self, assumir_sinal: int | None = None) -> None:
        usuario, computador = self.identidade
        try:
            dono = self.repo.tentar_editar(usuario, computador, self.agora(), assumir_sinal)
        except ErroDeGravacao:  # banco ocupado: segue como estava e tenta no próximo sinal
            return
        self.aplicar_modo(dono)

    def aplicar_modo(self, dono: Trava | None) -> None:
        """dono None (e repositório livre) = esta janela edita; senão, modo consulta."""
        pode = dono is None and not self.repo.modo_consulta
        estava_consultando = not self._pode_editar
        self.definir_edicao(pode)
        self.setWindowTitle(self.titulo_janela if pode
                            else f"{self.titulo_janela} — SOMENTE CONSULTA")
        self.relogio.setInterval(int((INTERVALO_SINAL if pode else INTERVALO_CONSULTA)
                                     .total_seconds() * 1000))
        self.rotulo_modo.setProperty("clicavel", not pode)
        self.rotulo_modo.style().unpolish(self.rotulo_modo)
        self.rotulo_modo.style().polish(self.rotulo_modo)
        if pode:
            if estava_consultando:
                self.mostrar_mensagens(ok="Edição liberada: agora você pode editar.")
            self.pedido_enviado = False
            self.rotulo_modo.setText("Modo edição")
            self.rotulo_modo.setCursor(Qt.ArrowCursor)
            self.rotulo_modo.setToolTip("")
            return
        self.observador.ver(dono.sinal if dono else None, self.agora())
        texto = f"Modo consulta - {dono.usuario} - {dono.computador}" if dono else "Modo consulta"
        if self.pedido_enviado:
            texto += " - pedido enviado"
        self.rotulo_modo.setText(texto)
        self.rotulo_modo.setCursor(Qt.PointingHandCursor)
        self.rotulo_modo.setToolTip("Outra pessoa está editando; aqui só se vê. Clique para "
                                    "pedir que ela libere a edição.")

    def pedir_edicao(self) -> None:
        """Clique no texto do modo consulta: pede para quem edita liberar."""
        if not self.repo.modo_consulta or self.identidade is None:
            return
        usuario, computador = self.identidade
        try:
            enviado = self.repo.pedir_edicao(usuario, computador, self.agora())
        except ErroDeGravacao:
            return
        if not enviado:  # ninguém editando: já passa para edição
            self.tentar_editar()
            return
        self.pedido_enviado = True
        self.aplicar_modo(self.repo.obter_trava())

    def verificar_pedido(self) -> None:
        """A cada 5 s. Quem edita: mostra o pedido. Quem pediu: vê se foi liberado/recusado."""
        trava = self.repo.obter_trava()
        if not self.repo.modo_consulta:
            if trava and trava.pedido_usuario:
                chave = (trava.pedido_usuario, trava.pedido_computador, trava.pedido_em)
                if chave != self._pedido_mostrado:
                    self._pedido_mostrado = chave
                    self._mostrar_pedido(trava)
            return
        if not self.pedido_enviado:
            return
        if trava is None:
            self.tentar_editar()  # liberou: passa para edição
        elif trava.pedido_usuario is None:
            self.pedido_enviado = False
            self.aplicar_modo(trava)
            self.mostrar_mensagens([f"Pedido recusado: {trava.usuario} continua editando."])

    def _mostrar_pedido(self, trava: Trava) -> None:
        texto = (f"{trava.pedido_usuario} ({trava.pedido_computador}) pediu para editar o "
                 "programa.\n\nSe liberar, este computador passa para o modo consulta.")
        if self.tem_alteracao():
            texto += "\n\nAtenção: há alterações digitadas e não salvas. Salve antes de liberar."
        caixa = QMessageBox(QMessageBox.Question, "Pedido para editar", texto, parent=self)
        liberar = caixa.addButton("Liberar agora", QMessageBox.AcceptRole)
        caixa.addButton("Continuar editando", QMessageBox.RejectRole)
        caixa.setModal(False)  # não trava o programa de quem está editando
        caixa.buttonClicked.connect(lambda botao: self.responder_pedido(botao is liberar))
        self.caixa_pedido = caixa
        caixa.show()

    def responder_pedido(self, liberar: bool) -> None:
        if self.caixa_pedido is not None:
            self.caixa_pedido.close()
            self.caixa_pedido = None
        if self.repo.modo_consulta:
            return  # já tinha liberado (ex.: 30 minutos parado)
        if liberar:
            self._liberar()
        else:
            self.repo.recusar_pedido()

    def _liberar(self) -> None:
        self.repo.liberar_trava()
        self.repo.modo_consulta = True
        self.liberou_parado_em = self.agora()  # não pega de volta sozinho
        self.aplicar_modo(None)

    def eventFilter(self, objeto, evento) -> bool:  # noqa: N802 — nome exigido pelo Qt
        if evento.type() in (QEvent.MouseButtonPress, QEvent.KeyPress, QEvent.Wheel):
            self.ultima_atividade = self.agora()
        return super().eventFilter(objeto, evento)

    def _parado_sem_pendencia(self) -> bool:
        """30 minutos sem mouse nem teclado e nada digitado sem salvar."""
        return (self.agora() - self.ultima_atividade >= TEMPO_PARADO
                and QApplication.activeModalWidget() is None and not self.tem_alteracao())

    def a_cada_sinal(self) -> None:
        """Quem edita (30 s) avisa que continua; quem consulta (10 s) relê os dados e passa
        sozinho para edição quando ninguém mais estiver editando."""
        agora = self.agora()
        if not self.repo.modo_consulta:
            if self._parado_sem_pendencia():
                if self.caixa_pedido is not None:
                    self.caixa_pedido.close()
                    self.caixa_pedido = None
                self._liberar()
            elif not self.repo.dar_sinal(agora):
                self.aplicar_modo(self.repo.obter_trava())  # outro assumiu: vira consulta
            return
        dono = self.repo.obter_trava()
        self.observador.ver(dono.sinal if dono else None, agora)
        # Quem liberou por estar parado só volta a editar depois de mexer no programa.
        voltou = self.liberou_parado_em is None or self.ultima_atividade > self.liberou_parado_em
        if voltou and (dono is None or self.observador.parado(agora)):
            self.tentar_editar(self.observador.sinal if dono else None)
        if self.repo.modo_consulta:
            self.aplicar_modo(self.repo.obter_trava())
        else:
            self.liberou_parado_em = None
        self.recarregar()  # quem consulta vê o que o outro PC gravou

    def closeEvent(self, evento) -> None:  # noqa: N802 — nome exigido pelo Qt
        self.relogio.stop()
        self.relogio_pedido.stop()
        if self.identidade is not None and not self.repo.modo_consulta:
            self.repo.liberar_trava()
        super().closeEvent(evento)
