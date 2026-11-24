"""Testes do banco de dados e do backup (banco temporário, dados fictícios)."""

import datetime

from parametros.dados.backup import fazer_backup_diario
from parametros.dados.repositorio import Repositorio
from parametros.regras.setup import Registro, Resultado, Tentativa


def _novo(peca="P-001") -> Registro:
    return Registro(peca=peca, maquina="CT-01", classe="Aço carbono", norma="SAE 1020",
                    espessura=2.0, largura=1200, comprimento=3000, data="2026-11-20",
                    tentativas=[Tentativa(-5, -2, 0, "10 m/min", flecha=4.5),
                                Tentativa(-6, -3, 0, resultado=Resultado.APROVADA)])


def test_salvar_e_ler(tmp_path):
    repo = Repositorio.abrir(tmp_path / "p.db")
    repo.salvar(_novo())
    lido = repo.registros()[0]
    assert lido.peca == "P-001" and len(lido.tentativas) == 2
    assert lido.tentativas[0].flecha == 4.5 and lido.final().j1 == -6


def test_editar_substitui_tentativas(tmp_path):
    repo = Repositorio.abrir(tmp_path / "p.db")
    r = _novo()
    repo.salvar(r)
    r.tentativas = [Tentativa(-4, -2, 0)]
    r.norma = "SAE 1010"
    repo.salvar(r)
    (lido,) = repo.registros()
    assert lido.norma == "SAE 1010" and len(lido.tentativas) == 1


def test_lixeira(tmp_path):
    repo = Repositorio.abrir(tmp_path / "p.db")
    rid = repo.salvar(_novo())
    repo.mandar_para_lixeira(rid)
    assert repo.registros() == [] and len(repo.registros(lixeira=True)) == 1
    repo.restaurar(rid)
    assert len(repo.registros()) == 1
    repo.excluir_de_vez(rid)  # fora da Lixeira: não exclui
    assert len(repo.registros()) == 1
    repo.mandar_para_lixeira(rid)
    repo.excluir_de_vez(rid)
    assert repo.registros(lixeira=True) == []


def test_nunca_wal(tmp_path):
    repo = Repositorio.abrir(tmp_path / "p.db")
    assert repo._con.execute("PRAGMA journal_mode").fetchone()[0] == "delete"


def test_nomes_usados(tmp_path):
    repo = Repositorio.abrir(tmp_path / "p.db")
    repo.salvar(_novo())
    assert repo.nomes_usados("norma") == ["SAE 1020"]


def test_backup_diario(tmp_path):
    banco = tmp_path / "p.db"
    Repositorio.abrir(banco).fechar()
    dia = datetime.date(2026, 11, 1)
    assert fazer_backup_diario(banco, dia) is not None
    assert fazer_backup_diario(banco, dia) is None  # mesmo dia: não repete
    for n in range(2, 6):
        fazer_backup_diario(banco, dia + datetime.timedelta(days=n), manter=3)
    assert len(list((tmp_path / "backup").glob("*.db"))) == 3


def test_backup_espelha_fotos_novas(tmp_path):
    from parametros.dados.backup import espelhar_fotos

    (tmp_path / "fotos_chapas" / "3").mkdir(parents=True)
    (tmp_path / "fotos_chapas" / "3" / "001_a.png").write_bytes(b"x")
    (tmp_path / "fotos_chapas" / "_removidas").mkdir()
    (tmp_path / "fotos_chapas" / "_removidas" / "velha.png").write_bytes(b"x")
    assert espelhar_fotos(tmp_path) == 1
    assert espelhar_fotos(tmp_path) == 0  # já copiada: não repete
    assert (tmp_path / "backup" / "fotos_chapas" / "3" / "001_a.png").is_file()
