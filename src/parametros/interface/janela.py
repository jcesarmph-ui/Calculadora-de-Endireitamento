"""Janela principal: registro da peça, receita sugerida, tentativas, lista e Lixeira."""

from pathlib import Path

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from parametros import __version__
from parametros.dados.repositorio import Repositorio
from parametros.interface.componentes import CampoComSugestoes, sem_acento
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

TITULO = "CALCULADORA DE PARÂMETROS – ENDIREITAMENTO"
COLUNAS_TENTATIVAS = ["Nº", "Jogo 1", "Jogo 2", "Jogo 3", "Velocidade", "Defeito observado",
                      "Flecha (mm)", "Resultado", "Observação"]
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
    def __init__(self, repositorio: Repositorio, pasta_dados: Path) -> None:
        super().__init__()
        self.repo = repositorio
        self.pasta = pasta_dados
        self.editando: int | None = None  # id do registro aberto (None = novo)
        self.historico: list[Registro] = []
        self.setWindowTitle(f"Calculadora de Parâmetros – Endireitamento {__version__}")

        central = QWidget(objectName="central")
        self.setCentralWidget(central)
        geral = QVBoxLayout(central)
        geral.addLayout(self._cabecalho())
        self.abas = QTabWidget()
        self.abas.addTab(self._aba_registro(), "Registro")
        self.abas.addTab(self._aba_lista(), "Registros salvos")
        self.abas.addTab(self._aba_lixeira(), "Lixeira")
        geral.addWidget(self.abas, 1)

        self.recarregar()
        self.limpar()

    # ================= montagem =================
    def _cabecalho(self) -> QHBoxLayout:
        linha = QHBoxLayout()
        logo = QLabel()
        arquivo = self.pasta / "logo_mg.png"
        if arquivo.is_file():
            logo.setPixmap(QPixmap(str(arquivo)).scaledToHeight(56, Qt.SmoothTransformation))
        logo.setFixedWidth(220)
        titulo = QLabel(TITULO, objectName="titulo", alignment=Qt.AlignCenter)
        versao = QLabel(f"v{__version__}", objectName="versao",
                        alignment=Qt.AlignRight | Qt.AlignVCenter)
        versao.setFixedWidth(220)
        linha.addWidget(logo)
        linha.addWidget(titulo, 1)
        linha.addWidget(versao)
        return linha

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
        for n, (rotulo, campo) in enumerate(campos):
            linha, coluna = divmod(n, 5)
            grade.addWidget(QLabel(rotulo), linha * 2, coluna)
            grade.addWidget(campo, linha * 2 + 1, coluna)
        for c in range(5):
            grade.setColumnStretch(c, 1)
        self.limites = QLabel(objectName="dica")
        grade.addWidget(self.limites, 4, 0, 1, 5)

        caixa_receita = QGroupBox("Receita sugerida (J1 / J2 / J3)")
        lr = QVBoxLayout(caixa_receita)
        self.receita = QLabel("—", objectName="receita", alignment=Qt.AlignCenter)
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
        mais = QPushButton("Mais uma tentativa")
        mais.clicked.connect(lambda: self.adicionar_tentativa())
        menos = QPushButton("Remover tentativa selecionada")
        menos.clicked.connect(self.remover_tentativa)
        botoes.addWidget(mais)
        botoes.addWidget(menos)
        botoes.addStretch()
        lt.addLayout(botoes)
        layout.addWidget(caixa_tent, 1)

        # ---- faixa 3: avisos + salvar ----
        rodape = QHBoxLayout()
        self.mensagens = QLabel(wordWrap=True, textFormat=Qt.RichText)
        self.mensagens.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        limpar = QPushButton("Novo registro")
        limpar.clicked.connect(self.limpar)
        self.botao_salvar = QPushButton("SALVAR", objectName="principal")
        self.botao_salvar.clicked.connect(self.salvar)
        rodape.addWidget(self.mensagens, 1)
        rodape.addWidget(limpar, alignment=Qt.AlignBottom)
        rodape.addWidget(self.botao_salvar, alignment=Qt.AlignBottom)
        layout.addLayout(rodape)

        for campo in (self.maquina, self.classe):
            campo.currentTextChanged.connect(self.atualizar)
        for campo in (self.peca, self.norma, self.espessura, self.largura, self.comprimento):
            campo.textChanged.connect(self.atualizar)
        return aba

    def _aba_lista(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        filtros = QHBoxLayout()
        self.busca = QLineEdit(placeholderText="Pesquisar peça, norma, fornecedor ou operador")
        self.filtro_maquina = combo(["Todas as máquinas"] + list(MAQUINAS))
        self.busca.textChanged.connect(self.mostrar_lista)
        self.filtro_maquina.currentTextChanged.connect(self.mostrar_lista)
        filtros.addWidget(self.busca, 1)
        filtros.addWidget(self.filtro_maquina)
        layout.addLayout(filtros)
        layout.addWidget(QLabel("Clique numa linha para abrir o registro.", objectName="dica"))
        self.lista = tabela(COLUNAS_LISTA, clicavel=True)
        self.lista.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.lista.cellClicked.connect(self.abrir_da_lista)
        layout.addWidget(self.lista, 1)
        rodape = QHBoxLayout()
        self.contagem = QLabel(objectName="dica")
        rodape.addWidget(self.contagem, 1)
        lixo = QPushButton("Mandar para a Lixeira")
        lixo.clicked.connect(self.mandar_para_lixeira)
        rodape.addWidget(lixo)
        layout.addLayout(rodape)
        return aba

    def _aba_lixeira(self) -> QWidget:
        aba = QWidget()
        layout = QVBoxLayout(aba)
        layout.addWidget(QLabel("Registros excluídos. Restaure ou exclua de vez.",
                                objectName="dica"))
        self.lixeira = tabela(COLUNAS_LISTA, clicavel=True)
        self.lixeira.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.lixeira, 1)
        botoes = QHBoxLayout()
        botoes.addStretch()
        restaurar = QPushButton("Restaurar")
        restaurar.clicked.connect(self.restaurar)
        excluir = QPushButton("Excluir permanentemente")
        excluir.clicked.connect(self.excluir_de_vez)
        botoes.addWidget(restaurar)
        botoes.addWidget(excluir)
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
        self.mostrar_mensagens()

    def limpar(self) -> None:
        self.preencher(Registro(data=QDate.currentDate().toString("yyyy-MM-dd")))
        self.adicionar_tentativa()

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
        partes = [f'<span style="color:#43a047">✔ {ok}</span>'] if ok else []
        partes += [f'<span style="color:#ef5350">✖ {e}</span>' for e in lista_erros or []]
        partes += [f'<span style="color:#ffd54f">⚠ {a}</span>'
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

    def salvar(self) -> None:
        registro = self.ler_formulario()
        problemas = erros(registro)
        if problemas:
            self.mostrar_mensagens(problemas)
            return
        self.repo.salvar(registro)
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
        self.mostrar_mensagens(ok=f"Editando o registro da peça {registro.peca}.")

    def mandar_para_lixeira(self) -> None:
        rid = self._id_selecionado(self.lista)
        if rid is None:
            return
        self.repo.mandar_para_lixeira(rid)
        if self.editando == rid:
            self.limpar()
        self.recarregar()

    def restaurar(self) -> None:
        rid = self._id_selecionado(self.lixeira)
        if rid is not None:
            self.repo.restaurar(rid)
            self.recarregar()

    def excluir_de_vez(self) -> None:
        rid = self._id_selecionado(self.lixeira)
        if rid is None:
            return
        resposta = QMessageBox.question(self, "Excluir permanentemente",
                                        "Excluir este registro para sempre? Não dá para desfazer.")
        if resposta == QMessageBox.Yes:
            self.repo.excluir_de_vez(rid)
            self.recarregar()
