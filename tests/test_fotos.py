"""Fotos da chapa (imagens fictícias geradas no teste)."""

import pytest

from parametros.dados.fotos import FotosDaChapa


def _imagem(pasta, nome="chapa.png"):
    arquivo = pasta / nome
    arquivo.write_bytes(b"\x89PNG\r\n\x1a\n")  # conteúdo não importa para a cópia
    return arquivo


def test_adicionar_numera_e_lista(tmp_path):
    fotos = FotosDaChapa(tmp_path / "dados")
    assert fotos.listar(7) == [] and fotos.listar(None) == []
    a = fotos.adicionar(7, _imagem(tmp_path))
    b = fotos.adicionar(7, _imagem(tmp_path))
    assert (a.name, b.name) == ("001_chapa.png", "002_chapa.png")
    assert fotos.listar(7) == [a, b]


def test_so_aceita_imagem(tmp_path):
    with pytest.raises(ValueError):
        FotosDaChapa(tmp_path).adicionar(1, _imagem(tmp_path, "texto.txt"))


def test_remover_vai_para_removidas(tmp_path):
    fotos = FotosDaChapa(tmp_path)
    a = fotos.adicionar(3, _imagem(tmp_path))
    fotos.remover(a)
    assert fotos.listar(3) == []
    assert len(list((tmp_path / "fotos_chapas" / "_removidas").iterdir())) == 1


def test_excluir_registro_guarda_a_pasta(tmp_path):
    fotos = FotosDaChapa(tmp_path)
    fotos.adicionar(5, _imagem(tmp_path))
    fotos.excluir_registro(5)
    assert fotos.listar(5) == []
    assert any("registro_5" in p.name for p in (tmp_path / "fotos_chapas" / "_removidas").iterdir())
