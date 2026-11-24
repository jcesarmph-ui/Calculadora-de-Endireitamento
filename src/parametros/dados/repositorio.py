"""Banco SQLite na pasta da rede, atrás desta classe (para poder trocar no futuro).

Padrão de rede: journal tradicional (nunca WAL), busy_timeout e transações curtas.
Excluir manda para a Lixeira (exclusão lógica); de lá se restaura ou exclui de vez.

Duas pessoas na MESMA peça (decisão do usuário em 2026-11-24, no lugar da trava do programa
inteiro): cada registro tem uma versão que sobe a cada gravação. Quem salva uma versão que já
não é a atual recebe `ConflitoDeEdicao` (com quem salvou e quando) e escolhe na tela.
"""

import datetime
import functools
import sqlite3
from pathlib import Path

from parametros.regras.setup import Registro, Resultado, Tentativa

MENSAGEM_OCUPADO = ("O banco está ocupado por outro computador neste instante. "
                    "Tente de novo em alguns segundos.")


class ErroDeGravacao(Exception):
    """Gravação recusada (banco ocupado); a mensagem vai para a tela."""


class ConflitoDeEdicao(Exception):
    """Outra pessoa salvou esta peça depois que ela foi aberta aqui."""

    def __init__(self, alterado_por: str, alterado_em: str) -> None:
        super().__init__(f"{alterado_por or 'Outra pessoa'} salvou esta peça em {alterado_em}")
        self.alterado_por = alterado_por
        self.alterado_em = alterado_em


def _grava(metodo):
    """Transforma "banco ocupado" em aviso para a tela."""
    @functools.wraps(metodo)
    def envolto(self, *args, **kwargs):
        try:
            return metodo(self, *args, **kwargs)
        except sqlite3.OperationalError as erro:
            raise ErroDeGravacao(MENSAGEM_OCUPADO) from erro
    return envolto


VERSAO_ESQUEMA = 2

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
"""

_CAMPOS = ("peca", "maquina", "classe", "norma", "espessura", "largura", "comprimento",
           "fornecedor", "operador", "data")


class Repositorio:
    def __init__(self, conexao: sqlite3.Connection) -> None:
        self._con = conexao

    @classmethod
    def abrir(cls, caminho: Path | str) -> "Repositorio":
        con = sqlite3.connect(caminho, timeout=10)
        con.execute("PRAGMA journal_mode=DELETE")  # nunca WAL: não funciona em pasta de rede
        con.execute("PRAGMA busy_timeout=10000")
        con.execute("PRAGMA foreign_keys=ON")
        with con:
            con.executescript(ESQUEMA)
            # Versão 2: versão de cada peça e quem salvou por último (sem mudar o resto).
            colunas = {c[1] for c in con.execute("PRAGMA table_info(registros)")}
            for coluna, tipo in (("versao", "INTEGER NOT NULL DEFAULT 0"),
                                 ("alterado_por", "TEXT DEFAULT ''"),
                                 ("alterado_em", "TEXT DEFAULT ''")):
                if coluna not in colunas:
                    con.execute(f"ALTER TABLE registros ADD COLUMN {coluna} {tipo}")
            con.execute("INSERT OR REPLACE INTO metadados VALUES ('versao_esquema', ?)",
                        (str(VERSAO_ESQUEMA),))
        return cls(con)

    def fechar(self) -> None:
        self._con.close()

    # ---------- gravação ----------
    @_grava
    def salvar(self, registro: Registro, quem: str = "", forcar: bool = False) -> int:
        """Grava a peça. Se outra pessoa salvou depois que ela foi aberta (versão diferente),
        levanta ConflitoDeEdicao — a não ser com `forcar` (a pessoa escolheu salvar por cima)."""
        valores = [getattr(registro, c) for c in _CAMPOS]
        agora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        with self._con:
            if registro.id is None:
                cur = self._con.execute(
                    f"INSERT INTO registros ({', '.join(_CAMPOS)}, versao, alterado_por, "
                    f"alterado_em) VALUES ({', '.join('?' * len(_CAMPOS))}, 1, ?, ?)",
                    [*valores, quem, agora])
                registro.id = cur.lastrowid
            else:
                cur = self._con.execute(
                    f"UPDATE registros SET {', '.join(c + '=?' for c in _CAMPOS)}, "
                    "versao = versao + 1, alterado_por = ?, alterado_em = ? "
                    "WHERE id = ? AND (versao = ? OR ?)",
                    [*valores, quem, agora, registro.id, registro.versao, forcar])
                if cur.rowcount == 0:
                    por, em = self._con.execute(
                        "SELECT alterado_por, alterado_em FROM registros WHERE id = ?",
                        (registro.id,)).fetchone() or ("", "")
                    raise ConflitoDeEdicao(por, em)
                self._con.execute("DELETE FROM tentativas WHERE registro_id=?", (registro.id,))
            self._con.executemany(
                "INSERT INTO tentativas (registro_id, ordem, j1, j2, j3, velocidade, defeito, "
                "flecha, resultado, observacao) VALUES (?,?,?,?,?,?,?,?,?,?)",
                [(registro.id, n, t.j1, t.j2, t.j3, t.velocidade, t.defeito, t.flecha,
                  str(t.resultado), t.observacao) for n, t in enumerate(registro.tentativas, 1)])
            registro.versao, registro.alterado_por, registro.alterado_em = (
                self._con.execute("SELECT versao, alterado_por, alterado_em FROM registros "
                                  "WHERE id = ?", (registro.id,)).fetchone())
        return registro.id

    def registro(self, registro_id: int) -> Registro | None:
        """A peça como está agora no banco (para mostrar o que a outra pessoa salvou)."""
        return next((r for r in self.registros() + self.registros(lixeira=True)
                     if r.id == registro_id), None)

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

    # ---------- leitura ----------
    def registros(self, lixeira: bool = False) -> list[Registro]:
        """Registros ativos (ou os da Lixeira), mais recentes primeiro."""
        condicao = "IS NOT NULL" if lixeira else "IS NULL"
        linhas = self._con.execute(
            f"SELECT id, {', '.join(_CAMPOS)}, versao, alterado_por, alterado_em "
            f"FROM registros WHERE excluido_em {condicao} "
            "ORDER BY data DESC, id DESC").fetchall()
        tentativas: dict[int, list[Tentativa]] = {}
        for (rid, j1, j2, j3, vel, defeito, flecha, resultado, obs) in self._con.execute(
                "SELECT registro_id, j1, j2, j3, velocidade, defeito, flecha, resultado, "
                "observacao FROM tentativas ORDER BY registro_id, ordem"):
            tentativas.setdefault(rid, []).append(
                Tentativa(j1, j2, j3, vel, defeito, flecha, Resultado(resultado), obs))
        n = len(_CAMPOS)
        return [Registro(**dict(zip(_CAMPOS, linha[1:n + 1], strict=True)),
                         tentativas=tentativas.get(linha[0], []), id=linha[0],
                         versao=linha[n + 1], alterado_por=linha[n + 2] or "",
                         alterado_em=linha[n + 3] or "")
                for linha in linhas]

    def nomes_usados(self, campo: str) -> list[str]:
        """Valores já digitados num campo (para as sugestões ao digitar)."""
        if campo not in ("norma", "fornecedor", "operador"):
            raise ValueError(campo)
        return [n for (n,) in self._con.execute(
            f"SELECT DISTINCT {campo} FROM registros WHERE {campo} <> '' ORDER BY {campo}")]
