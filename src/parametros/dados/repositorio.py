"""Banco SQLite na pasta da rede, atrás desta classe (para poder trocar no futuro).

Padrão de rede: journal tradicional (nunca WAL), busy_timeout e transações curtas.
Excluir manda para a Lixeira (exclusão lógica); de lá se restaura ou exclui de vez.
"""

import datetime
import functools
import sqlite3
import uuid
from dataclasses import dataclass
from pathlib import Path

from parametros.regras.setup import Registro, Resultado, Tentativa
from parametros.regras.trava import sinal_antigo

MENSAGEM_OCUPADO = ("O banco está ocupado por outro computador neste instante. "
                    "Tente de novo em alguns segundos.")
MENSAGEM_CONSULTA = "Modo consulta: outra pessoa está editando. Nada foi gravado."


class ErroDeGravacao(Exception):
    """Gravação recusada (modo consulta ou banco ocupado); a mensagem vai para a tela."""


@dataclass
class Trava:
    """Quem está editando agora."""

    usuario: str
    computador: str
    desde: datetime.datetime
    ultimo_sinal: datetime.datetime
    sinal: int
    pedido_usuario: str | None = None  # alguém no modo consulta pediu para editar
    pedido_computador: str | None = None
    pedido_em: datetime.datetime | None = None


def _grava(metodo):
    """Recusa no modo consulta e transforma "banco ocupado" em aviso para a tela."""
    @functools.wraps(metodo)
    def envolto(self, *args, **kwargs):
        if self.modo_consulta:
            raise ErroDeGravacao(MENSAGEM_CONSULTA)
        try:
            return metodo(self, *args, **kwargs)
        except sqlite3.OperationalError as erro:
            raise ErroDeGravacao(MENSAGEM_OCUPADO) from erro
    return envolto

VERSAO_ESQUEMA = 1

ESQUEMA = """
CREATE TABLE IF NOT EXISTS metadados (chave TEXT PRIMARY KEY, valor TEXT);
CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY,
    peca TEXT NOT NULL, maquina TEXT NOT NULL, classe TEXT NOT NULL, norma TEXT NOT NULL,
    espessura REAL, largura REAL, comprimento REAL,
    fornecedor TEXT DEFAULT '', operador TEXT DEFAULT '', data TEXT NOT NULL,
    excluido_em TEXT  -- preenchido = está na Lixeira
);
CREATE TABLE IF NOT EXISTS tentativas (
    id INTEGER PRIMARY KEY,
    registro_id INTEGER NOT NULL REFERENCES registros(id) ON DELETE CASCADE,
    ordem INTEGER NOT NULL,
    j1 INTEGER NOT NULL, j2 INTEGER NOT NULL, j3 INTEGER NOT NULL,
    velocidade TEXT DEFAULT '', defeito TEXT DEFAULT '', flecha REAL,
    resultado TEXT NOT NULL, observacao TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS trava_edicao (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    token TEXT NOT NULL, usuario TEXT NOT NULL, computador TEXT NOT NULL,
    desde TEXT NOT NULL, ultimo_sinal TEXT NOT NULL, sinal INTEGER NOT NULL,
    pedido_usuario TEXT, pedido_computador TEXT, pedido_em TEXT
);
"""

_CAMPOS = ("peca", "maquina", "classe", "norma", "espessura", "largura", "comprimento",
           "fornecedor", "operador", "data")


class Repositorio:
    def __init__(self, conexao: sqlite3.Connection) -> None:
        self._con = conexao
        self.token = uuid.uuid4().hex  # identifica esta janela aberta na trava de edição
        # Sem trava (testes, fotos), pode editar; a janela liga o modo consulta se precisar.
        self.modo_consulta = False

    @classmethod
    def abrir(cls, caminho: Path | str) -> "Repositorio":
        con = sqlite3.connect(caminho, timeout=10)
        con.execute("PRAGMA journal_mode=DELETE")  # nunca WAL: não funciona em pasta de rede
        con.execute("PRAGMA busy_timeout=10000")
        con.execute("PRAGMA foreign_keys=ON")
        with con:
            con.executescript(ESQUEMA)
            con.execute("INSERT OR IGNORE INTO metadados VALUES ('versao_esquema', ?)",
                        (str(VERSAO_ESQUEMA),))
        return cls(con)

    def fechar(self) -> None:
        self._con.close()

    # ---------- gravação ----------
    @_grava
    def salvar(self, registro: Registro) -> int:
        valores = [getattr(registro, c) for c in _CAMPOS]
        with self._con:
            if registro.id is None:
                cur = self._con.execute(
                    f"INSERT INTO registros ({', '.join(_CAMPOS)}) "
                    f"VALUES ({', '.join('?' * len(_CAMPOS))})", valores)
                registro.id = cur.lastrowid
            else:
                self._con.execute(
                    f"UPDATE registros SET {', '.join(c + '=?' for c in _CAMPOS)} WHERE id=?",
                    [*valores, registro.id])
                self._con.execute("DELETE FROM tentativas WHERE registro_id=?", (registro.id,))
            self._con.executemany(
                "INSERT INTO tentativas (registro_id, ordem, j1, j2, j3, velocidade, defeito, "
                "flecha, resultado, observacao) VALUES (?,?,?,?,?,?,?,?,?,?)",
                [(registro.id, n, t.j1, t.j2, t.j3, t.velocidade, t.defeito, t.flecha,
                  str(t.resultado), t.observacao) for n, t in enumerate(registro.tentativas, 1)])
        return registro.id

    @_grava
    def mandar_para_lixeira(self, registro_id: int) -> None:
        with self._con:
            self._con.execute("UPDATE registros SET excluido_em=? WHERE id=?",
                              (datetime.datetime.now().isoformat(timespec="seconds"),
                               registro_id))

    @_grava
    def restaurar(self, registro_id: int) -> None:
        with self._con:
            self._con.execute("UPDATE registros SET excluido_em=NULL WHERE id=?", (registro_id,))

    @_grava
    def excluir_de_vez(self, registro_id: int) -> None:
        with self._con:
            self._con.execute("DELETE FROM registros WHERE id=? AND excluido_em IS NOT NULL",
                              (registro_id,))

    # ---------- trava de edição ----------
    def obter_trava(self) -> Trava | None:
        linha = self._con.execute(
            "SELECT usuario, computador, desde, ultimo_sinal, sinal, pedido_usuario, "
            "pedido_computador, pedido_em FROM trava_edicao WHERE id = 1").fetchone()
        if linha is None:
            return None
        u, c, desde, ultimo, sinal, pu, pc, pe = linha
        hora = datetime.datetime.fromisoformat
        return Trava(u, c, hora(desde), hora(ultimo), sinal, pu, pc, hora(pe) if pe else None)

    def tentar_editar(self, usuario: str, computador: str, agora: datetime.datetime,
                      assumir_sinal: int | None = None) -> Trava | None:
        """Pega a trava se estiver livre (ou vencida). None = pegou; senão, quem tem.

        `assumir_sinal`: o sinal que este PC viu parado por 2 minutos — só toma a trava se ela
        ainda estiver com esse mesmo sinal (ninguém voltou a dar sinal nem pegou antes).
        """
        try:
            with self._con:
                self._con.execute("BEGIN IMMEDIATE")  # duas pessoas não pegam ao mesmo tempo
                linha = self._con.execute(
                    "SELECT token, usuario, computador, ultimo_sinal, sinal "
                    "FROM trava_edicao WHERE id = 1").fetchone()
                livre = (linha is None or linha[0] == self.token
                         # mesma pessoa no mesmo PC: o programa anterior fechou sem liberar
                         or (linha[1], linha[2]) == (usuario, computador)
                         or sinal_antigo(datetime.datetime.fromisoformat(linha[3]), agora)
                         or (assumir_sinal is not None and linha[4] == assumir_sinal))
                if livre:
                    hora = agora.isoformat(timespec="seconds")
                    self._con.execute(
                        "INSERT OR REPLACE INTO trava_edicao (id, token, usuario, computador, "
                        "desde, ultimo_sinal, sinal) VALUES (1, ?, ?, ?, ?, ?, ?)",
                        (self.token, usuario, computador, hora, hora,
                         linha[4] + 1 if linha else 1))
        except sqlite3.OperationalError as erro:
            raise ErroDeGravacao(MENSAGEM_OCUPADO) from erro
        self.modo_consulta = not livre
        return None if livre else self.obter_trava()

    def dar_sinal(self, agora: datetime.datetime) -> bool:
        """Avisa que esta janela continua editando. False = perdeu a trava (vira consulta)."""
        try:
            with self._con:
                feitas = self._con.execute(
                    "UPDATE trava_edicao SET sinal = sinal + 1, ultimo_sinal = ? "
                    "WHERE id = 1 AND token = ?",
                    (agora.isoformat(timespec="seconds"), self.token)).rowcount
        except sqlite3.OperationalError:
            return True  # banco ocupado neste instante: tenta de novo no próximo sinal
        if not feitas:
            self.modo_consulta = True
        return bool(feitas)

    def liberar_trava(self) -> None:
        """Ao fechar (ou liberar): outra pessoa pode editar."""
        try:
            with self._con:
                self._con.execute("DELETE FROM trava_edicao WHERE token = ?", (self.token,))
        except sqlite3.OperationalError:
            pass  # se não der agora, a trava vence sozinha (sinal parado)

    def pedir_edicao(self, usuario: str, computador: str, agora: datetime.datetime) -> bool:
        """Modo consulta: pede para quem edita liberar. False se ninguém estiver editando."""
        try:
            with self._con:
                return bool(self._con.execute(
                    "UPDATE trava_edicao SET pedido_usuario = ?, pedido_computador = ?, "
                    "pedido_em = ? WHERE id = 1",
                    (usuario, computador, agora.isoformat(timespec="seconds"))).rowcount)
        except sqlite3.OperationalError as erro:
            raise ErroDeGravacao(MENSAGEM_OCUPADO) from erro

    def recusar_pedido(self) -> None:
        """Quem edita escolheu continuar editando: apaga o pedido."""
        try:
            with self._con:
                self._con.execute(
                    "UPDATE trava_edicao SET pedido_usuario = NULL, pedido_computador = NULL, "
                    "pedido_em = NULL WHERE token = ?", (self.token,))
        except sqlite3.OperationalError:
            pass

    # ---------- leitura ----------
    def registros(self, lixeira: bool = False) -> list[Registro]:
        """Registros ativos (ou os da Lixeira), mais recentes primeiro."""
        condicao = "IS NOT NULL" if lixeira else "IS NULL"
        linhas = self._con.execute(
            f"SELECT id, {', '.join(_CAMPOS)} FROM registros WHERE excluido_em {condicao} "
            "ORDER BY data DESC, id DESC").fetchall()
        tentativas: dict[int, list[Tentativa]] = {}
        for (rid, j1, j2, j3, vel, defeito, flecha, resultado, obs) in self._con.execute(
                "SELECT registro_id, j1, j2, j3, velocidade, defeito, flecha, resultado, "
                "observacao FROM tentativas ORDER BY registro_id, ordem"):
            tentativas.setdefault(rid, []).append(
                Tentativa(j1, j2, j3, vel, defeito, flecha, Resultado(resultado), obs))
        return [Registro(**dict(zip(_CAMPOS, linha[1:], strict=True)),
                         tentativas=tentativas.get(linha[0], []), id=linha[0])
                for linha in linhas]

    def nomes_usados(self, campo: str) -> list[str]:
        """Valores já digitados num campo (para as sugestões ao digitar)."""
        if campo not in ("norma", "fornecedor", "operador"):
            raise ValueError(campo)
        return [n for (n,) in self._con.execute(
            f"SELECT DISTINCT {campo} FROM registros WHERE {campo} <> '' ORDER BY {campo}")]
