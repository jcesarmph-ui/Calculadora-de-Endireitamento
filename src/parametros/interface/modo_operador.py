"""Modo operador: tela de toque para o tablet ao lado da máquina (primeira versão, vai mudar).

Base: maquete C (dados/ideias_visual/modo_operador.html), decisões de 2026-11-30:
- O operador informa só nome, máquina, classe, nº da peça e espessura; o registro fica
  "A completar" para o PCP (norma, largura, comprimento).
- Sem dica de correção: a tentativa seguinte começa com os mesmos J1/J2/J3.
- Três passos: 1) dados  2) receita (− e +, "CORTEI COM ESTA RECEITA")  3) "Como saiu a chapa?"
  (PLANA/OK salva como aprovada; um defeito salva a tentativa e abre a próxima).
"""

import datetime

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from parametros.dados.repositorio import ConflitoDeEdicao, ErroDeGravacao, Repositorio
from parametros.interface.componentes import CampoComSugestoes
from parametros.interface.estilo import CORES, aplicar_tema, estilo, tema_claro
from parametros.interface.preferencias import gravar_tema
from parametros.interface.tema_icones import icone
from parametros.regras.padronizacao import padronizar
from parametros.regras.setup import (
    DEFEITOS,
    ESCALA_MAX,
    ESCALA_MIN,
    MAQUINAS,
    Classe,
    Registro,
    Resultado,
    Tentativa,
    dica_correcao,
    erros_operador,
    fmt_jogo,
    sugerir,
)

TOQUE = 72  # altura mínima (px) de tudo o que se toca com o dedo


def _botao(texto: str, nome: str = "", marcavel: bool = False) -> QPushButton:
    b = QPushButton(texto)
    b.setMinimumHeight(TOQUE)
    b.setCheckable(marcavel)
    if nome:
        b.setObjectName(nome)
    return b


def _grupo(opcoes: list[str], layout: QHBoxLayout) -> QButtonGroup:
    grupo = QButtonGroup(layout)
    for texto in opcoes:
        b = _botao(texto, "opcao_toque", marcavel=True)
        grupo.addButton(b)
        layout.addWidget(b)
    return grupo


def _escolhido(grupo: QButtonGroup) -> str:
    b = grupo.checkedButton()
    return b.text() if b else ""


class TecladoNumerico(QWidget):
    """Teclado grande na própria tela (o tablet não precisa abrir o teclado do Windows)."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.alvo = None
        grade = QGridLayout(self)
        teclas = ["7", "8", "9", "4", "5", "6", "1", "2", "3", ",", "0", "⌫"]
        for n, t in enumerate(teclas):
            b = _botao(t, "tecla")
            b.clicked.connect(lambda _=False, t=t: self._tocar(t))
            grade.addWidget(b, n // 3, n % 3)

    def _tocar(self, tecla: str) -> None:
        if self.alvo is None:
            return
        if tecla == "⌫":
            self.alvo.backspace()
        elif tecla != "," or "," not in self.alvo.text():
            self.alvo.insert(tecla)
        self.alvo.setFocus()


class ModoOperador(QMainWindow):
    def __init__(self, repositorio: Repositorio, identidade: tuple[str, str]) -> None:
        super().__init__()
        self.repositorio = repositorio
        self.quem = " - ".join(identidade)
        self.registro: Registro | None = None
        self.jogos = [0, 0, 0]
        self.setWindowTitle("Calculadora de Parâmetros — Modo operador")
        central = QWidget(objectName="central")
        self.setCentralWidget(central)
        fora = QVBoxLayout(central)
        self.titulo = QLabel(objectName="titulo_operador", alignment=Qt.AlignCenter)
        self.mensagem = QLabel(objectName="mensagem_operador", alignment=Qt.AlignCenter,
                               wordWrap=True)
        self.passos = QStackedWidget()
        topo = QHBoxLayout()
        self.botao_tema = QToolButton(objectName="botao_tema")
        self.botao_tema.setIconSize(QSize(40, 40))
        self.botao_tema.setMinimumSize(TOQUE, TOQUE)
        self.botao_tema.clicked.connect(self.trocar_tema)
        topo.addSpacing(TOQUE)  # espaço igual ao do botão, para o título ficar no meio
        topo.addWidget(self.titulo, 1)
        topo.addWidget(self.botao_tema)
        self._pintar_botao_tema()
        fora.addLayout(topo)
        fora.addWidget(self.passos, 1)
        fora.addWidget(self.mensagem)
        self.passos.addWidget(self._tela_dados())
        self.passos.addWidget(self._tela_receita())
        self.passos.addWidget(self._tela_resultado())
        self.ir_para(0)

    # ---------- passo 1: dados ----------
    def _tela_dados(self) -> QWidget:
        tela = QWidget()
        linhas = QHBoxLayout(tela)
        esquerda = QVBoxLayout()
        self.operador = CampoComSugestoes()
        self.operador.setPlaceholderText("Toque e escolha o seu nome")
        self.operador.definir_nomes(self.repositorio.nomes_usados("operador"))
        esquerda.addWidget(QLabel("Seu nome"))
        esquerda.addWidget(self.operador)
        esquerda.addWidget(QLabel("Máquina"))
        fila = QHBoxLayout()
        self.maquina = _grupo(list(MAQUINAS), fila)
        esquerda.addLayout(fila)
        esquerda.addWidget(QLabel("Classe do material"))
        fila = QHBoxLayout()
        self.classe = _grupo([c.value for c in Classe], fila)
        esquerda.addLayout(fila)
        self.peca = CampoComSugestoes()
        self.espessura = CampoComSugestoes()
        self.norma = CampoComSugestoes()
        self.norma.setObjectName("campo_toque")
        self.norma.setMinimumHeight(TOQUE)
        self.norma.setPlaceholderText("Opcional — se não souber, o PCP completa")
        self.norma.definir_nomes(self.repositorio.nomes_usados("norma"))
        for rotulo, campo in (("Nº da peça", self.peca), ("Espessura (mm)", self.espessura)):
            campo.setObjectName("campo_toque")
            campo.setMinimumHeight(TOQUE)
            esquerda.addWidget(QLabel(rotulo))
            esquerda.addWidget(campo)
        esquerda.addWidget(QLabel("Norma do material (opcional)"))
        esquerda.addWidget(self.norma)
        self.operador.setMinimumHeight(TOQUE)
        esquerda.addStretch()
        self.ver_receita = _botao("VER RECEITA", "botao_principal")
        self.ver_receita.clicked.connect(self.mostrar_receita)
        esquerda.addWidget(self.ver_receita)
        self.teclado = TecladoNumerico()
        self.teclado.alvo = self.peca
        for campo in (self.peca, self.espessura):
            campo.focusInEvent = self._foco(campo)
        linhas.addLayout(esquerda, 3)
        linhas.addWidget(self.teclado, 2)
        return tela

    def _foco(self, campo):
        original = type(campo).focusInEvent

        def ao_focar(evento) -> None:
            self.teclado.alvo = campo
            original(campo, evento)
        return ao_focar

    def _ler_dados(self) -> Registro:
        texto = self.espessura.text().strip().replace(",", ".")
        try:
            espessura = float(texto) if texto else None
        except ValueError:
            espessura = None
        operador = padronizar(self.operador.text().strip(),
                              self.repositorio.nomes_usados("operador"))
        return Registro(peca=self.peca.text().strip(), maquina=_escolhido(self.maquina),
                        classe=_escolhido(self.classe), espessura=espessura,
                        operador=operador,
                        norma=padronizar(self.norma.text(), self.repositorio.nomes_usados("norma")),
                        data=datetime.date.today().isoformat())

    def mostrar_receita(self) -> None:
        registro = self._ler_dados()
        problemas = erros_operador(registro)
        if problemas:
            self.avisar(" ".join(problemas), erro=True)
            return
        sugestao = sugerir(registro.maquina, registro.classe, registro.espessura, registro.norma,
                           self.repositorio.registros())
        self.registro = registro
        self.correcao.hide()
        self.jogos = [sugestao.j1, sugestao.j2, sugestao.j3]
        self.velocidade = sugestao.velocidade
        self.origem.setText(sugestao.origem + ("" if sugestao.testada else
                            " — ponto de partida, ainda NÃO calibrado"))
        self.ir_para(1)

    # ---------- passo 2: receita ----------
    def _tela_receita(self) -> QWidget:
        tela = QWidget()
        coluna = QVBoxLayout(tela)
        fila = QHBoxLayout()
        self.valores: list[QLabel] = []
        for n in range(3):
            caixa = QVBoxLayout()
            caixa.addWidget(QLabel(f"J{n + 1}", objectName="rotulo_jogo",
                                   alignment=Qt.AlignCenter))
            menos, mais = _botao("−", "tecla"), _botao("+", "tecla")
            valor = QLabel(objectName="jogo_operador", alignment=Qt.AlignCenter)
            menos.clicked.connect(lambda _=False, n=n: self.mudar(n, -1))
            mais.clicked.connect(lambda _=False, n=n: self.mudar(n, +1))
            caixa.addWidget(mais)
            caixa.addWidget(valor)
            caixa.addWidget(menos)
            self.valores.append(valor)
            fila.addLayout(caixa)
        coluna.addLayout(fila, 1)
        self.origem = QLabel(objectName="dica", alignment=Qt.AlignCenter, wordWrap=True)
        coluna.addWidget(self.origem)
        self.correcao = QLabel(objectName="dica_correcao", alignment=Qt.AlignCenter,
                               wordWrap=True)
        coluna.addWidget(self.correcao)
        self.correcao.hide()
        botoes = QHBoxLayout()
        voltar = _botao("Voltar")
        voltar.clicked.connect(lambda: self.ir_para(0))
        cortei = _botao("CORTEI COM ESTA RECEITA", "botao_principal")
        cortei.clicked.connect(lambda: self.ir_para(2))
        botoes.addWidget(voltar, 1)
        botoes.addWidget(cortei, 3)
        coluna.addLayout(botoes)
        return tela

    def mudar(self, jogo: int, passo: int) -> None:
        self.jogos[jogo] = max(ESCALA_MIN, min(ESCALA_MAX, self.jogos[jogo] + passo))
        self._mostrar_jogos()

    def _mostrar_jogos(self) -> None:
        for rotulo, v in zip(self.valores, self.jogos, strict=True):
            rotulo.setText(fmt_jogo(v))

    # ---------- passo 3: como saiu a chapa ----------
    def _tela_resultado(self) -> QWidget:
        tela = QWidget()
        grade = QGridLayout(tela)
        plana = _botao("PLANA / OK", "botao_certo")
        plana.clicked.connect(lambda: self.registrar(DEFEITOS[0]))
        grade.addWidget(plana, 0, 0, 1, 2)
        for n, defeito in enumerate(DEFEITOS[1:]):
            b = _botao(defeito)
            b.clicked.connect(lambda _=False, d=defeito: self.registrar(d))
            grade.addWidget(b, 1 + n // 2, n % 2)
        voltar = _botao("Voltar à receita")
        voltar.clicked.connect(lambda: self.ir_para(1))
        grade.addWidget(voltar, 9, 0, 1, 2)
        return tela

    def registrar(self, defeito: str) -> None:
        aprovada = defeito == DEFEITOS[0]
        r = self.registro
        tentativa = Tentativa(*self.jogos, velocidade=self.velocidade, defeito=defeito,
                              resultado=Resultado.APROVADA if aprovada else Resultado.REPROVADA)
        r.tentativas.append(tentativa)
        try:
            try:
                self.repositorio.salvar(r, self.quem)
            except ConflitoDeEdicao:
                # O PCP completou a peça enquanto o operador cortava: junta a tentativa ao
                # que está no banco, sem apagar o que o PCP escreveu.
                atual = self.repositorio.registro(r.id)
                atual.tentativas.append(tentativa)
                self.registro = r = atual
                self.repositorio.salvar(r, self.quem)
        except ErroDeGravacao as erro:
            r.tentativas.remove(tentativa)
            self.avisar(str(erro), erro=True)
            return
        if aprovada:
            self.novo()
            self.avisar(f"Peça {r.peca} salva como aprovada. Obrigado!", certo=True)
        else:
            self.ir_para(1)  # próxima tentativa começa com os mesmos J1/J2/J3
            dica = dica_correcao(r.maquina, r.classe, r.espessura, defeito,
                                 self.repositorio.registros())
            self.correcao.setText(dica or "")
            self.correcao.setVisible(bool(dica))
            self.avisar(f"Tentativa {len(r.tentativas)} salva ({defeito}). "
                        "Ajuste os jogos e corte de novo.")

    def novo(self) -> None:
        self.registro = None
        for campo in (self.peca, self.espessura, self.norma):
            campo.clear()
        self.correcao.hide()
        self.ir_para(0)

    # ---------- comum ----------
    def trocar_tema(self) -> None:
        """Claro ↔ escuro na hora; a escolha fica guardada para o usuário do Windows."""
        novo = "escuro" if tema_claro() else "claro"
        aplicar_tema(novo)
        gravar_tema(novo)
        QApplication.instance().setStyleSheet(estilo() + estilo_operador())
        self._pintar_botao_tema()
        self.avisar(self.mensagem.text())

    def _pintar_botao_tema(self) -> None:
        claro = tema_claro()
        self.botao_tema.setIcon(icone("dark_mode" if claro else "light_mode", CORES["titulo"]))
        self.botao_tema.setToolTip("Mudar para modo escuro" if claro else "Mudar para modo claro")

    def ir_para(self, passo: int) -> None:
        self.passos.setCurrentIndex(passo)
        tentativa = len(self.registro.tentativas) + 1 if self.registro else 1
        self.titulo.setText(["1 · QUEM, ONDE E QUAL PEÇA",
                             f"2 · RECEITA — TENTATIVA {tentativa}",
                             "3 · COMO SAIU A CHAPA?"][passo])
        if passo == 1:
            self._mostrar_jogos()
        self.avisar("")

    def avisar(self, texto: str, erro: bool = False, certo: bool = False) -> None:
        cor = CORES["erro"] if erro else CORES["certo"] if certo else CORES["aviso"]
        self.mensagem.setStyleSheet(f"color: {cor}; font-size: 18pt;")
        self.mensagem.setText(texto)
        self.mensagem.setVisible(bool(texto))


ESTILO_OPERADOR = """
#titulo_operador {{ font-size: 26pt; font-weight: 700; color: {titulo}; padding: 10px; }}
#modo_operador QLabel {{ font-size: 18pt; }}
QPushButton {{ font-size: 18pt; }}
#dica_correcao {{ font-size: 18pt; font-weight: 700; color: {destaque}; }}
#tecla {{ font-size: 34pt; font-weight: 700; }}
#rotulo_jogo {{ font-size: 30pt; font-weight: 700; color: {titulo}; }}
#jogo_operador {{ font-size: 64pt; font-weight: 700; color: {destaque}; }}
#campo_toque, QLineEdit {{ font-size: 22pt; }}
QPushButton#opcao_toque:checked {{ background: {destaque}; color: {fundo}; font-weight: 700; }}
#botao_principal {{ background: {botao}; color: white; border: none;
                     font-size: 22pt; font-weight: 700; }}
#botao_certo {{ background: #1b5e20; color: white; font-size: 24pt; font-weight: 700; }}
"""


def estilo_operador() -> str:
    return ESTILO_OPERADOR.format(**CORES)
