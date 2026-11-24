"""Nunca deixar o mesmo nome virar dois (dados fictícios)."""

from parametros.regras.padronizacao import chave, grafia_da_maioria, padronizar, parecidos

USADOS = ["SAE 1020", "SAE 1020", "sae1020", "Usina Alfa / C-1", "S700MC"]


def test_chave_ignora_grafia():
    assert chave("SAE 1020") == chave("sae-1020") == chave("Sae.1020")
    assert chave("Usina Álfa") == chave("usina alfa")


def test_grafia_da_maioria():
    assert grafia_da_maioria(USADOS)["sae1020"] == "SAE 1020"
    assert grafia_da_maioria(["paquimetro", "Paquímetro"])["paquimetro"] == "Paquímetro"


def test_padronizar_usa_grafia_existente():
    assert padronizar("sae 1020", USADOS) == "SAE 1020"
    assert padronizar("SAE 1045", USADOS) == "SAE 1045"  # novo: fica como digitado
    assert padronizar("  ", USADOS) == ""


def test_parecidos_so_para_nome_novo():
    assert parecidos("S700", USADOS) == ["S700MC"]
    assert parecidos("sae 1020", USADOS) == []  # já existe (outra grafia): não é novo
    assert parecidos("SAE 10201", USADOS) == ["SAE 1020"]
    assert parecidos("ab", USADOS) == []  # curto demais
