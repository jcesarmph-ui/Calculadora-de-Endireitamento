"""Nunca deixar o mesmo nome virar dois (padrão dos programas da MG, pedido de 2026-11-10).

"SAE 1020" × "sae1020" ou "Usina Alfa" × "usina alfa" bagunçam a pesquisa e os relatórios por
fornecedor. Nomes que só mudam em maiúsculas, acentos, espaços, pontos ou hífens contam como um
só e ficam com a grafia da maioria; nome novo parecido com um já usado gera aviso.
"""

import re
import unicodedata
from collections import Counter


def chave(nome: str) -> str:
    """'Usina  Álfa' e 'usina-alfa' viram 'usinaalfa' (sem acento, espaço, ponto ou hífen)."""
    sem_acento = "".join(c for c in unicodedata.normalize("NFD", nome.lower())
                         if unicodedata.category(c) != "Mn")
    return re.sub(r"[\s.\-_/]+", "", sem_acento)


def grafia_da_maioria(nomes: list[str]) -> dict[str, str]:
    """chave → grafia mais usada. Empate: a que começa com maiúscula e tem acento."""
    contagem = Counter(n.strip() for n in nomes if n.strip())
    por_chave: dict[str, list[str]] = {}
    for nome in contagem:
        por_chave.setdefault(chave(nome), []).append(nome)

    def peso(nome: str) -> tuple:
        tem_acento = chave(nome) != re.sub(r"[\s.\-_/]+", "", nome.lower())
        return (contagem[nome], nome[:1].isupper(), tem_acento)

    return {k: max(opcoes, key=peso) for k, opcoes in por_chave.items()}


def padronizar(nome: str, usados: list[str]) -> str:
    """Se já existe o mesmo nome com outra grafia, devolve a grafia da maioria."""
    nome = nome.strip()
    return grafia_da_maioria(usados).get(chave(nome), nome) if nome else nome


def parecidos(nome: str, usados: list[str]) -> list[str]:
    """Nomes já usados parecidos com um nome NOVO (um contém o outro, sem ligar para grafia).

    Vazio se o nome está vazio ou já existe (com qualquer grafia)."""
    k = chave(nome)
    mapa = grafia_da_maioria(usados)
    if len(k) < 3 or k in mapa:
        return []
    return sorted(g for c, g in mapa.items() if k in c or c in k)
