"""Banco SQLite na pasta da rede, atrás desta classe (para poder trocar no futuro).

Padrão de rede: journal tradicional (nunca WAL), busy_timeout e transações curtas.
Excluir manda para a Lixeira (exclusão lógica); de lá se restaura ou exclui de vez.
"""

import datetime
import sqlite3
from pathlib import Path

from parametros.regras.setup import Registro, Resultado, Tentativa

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
            con.execute("INSERT OR IGNORE INTO metadados VALUES ('versao_esquema', ?)",
                        (str(VERSAO_ESQUEMA),))
        return cls(con)

    def fechar(self) -> None:
        self._con.close()

    # ---------- gravação ----------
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

    def mandar_para_lixeira(self, registro_id: int) -> None:
        with self._con:
            self._con.execute("UPDATE registros SET excluido_em=? WHERE id=?",
                              (datetime.datetime.now().isoformat(timespec="seconds"),
                               registro_id))

    def restaurar(self, registro_id: int) -> None:
        with self._con:
            self._con.execute("UPDATE registros SET excluido_em=NULL WHERE id=?", (registro_id,))

    def excluir_de_vez(self, registro_id: int) -> None:
        with self._con:
            self._con.execute("DELETE FROM registros WHERE id=? AND excluido_em IS NOT NULL",
                              (registro_id,))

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
