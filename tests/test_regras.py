"""Testes das regras de setup (dados fictícios)."""

from parametros.regras.setup import (
    Classe,
    Registro,
    Resultado,
    Tentativa,
    avisos,
    erros,
    fmt_jogos,
    receita_teorica,
    sugerir,
)


def registro(**extra) -> Registro:
    base = dict(peca="P-001", maquina="CT-01", classe=Classe.CARBONO, norma="SAE 1020",
                espessura=2.0, largura=1200, comprimento=3000, data="2026-11-20",
                tentativas=[Tentativa(-5, -2, 0)])
    base.update(extra)
    return Registro(**base)


def test_registro_completo_nao_tem_erros():
    assert erros(registro()) == []


def test_campos_obrigatorios():
    assert "nº da peça" in erros(registro(peca=""))[0]


def test_limites_da_maquina():
    assert any("Largura acima" in e for e in erros(registro(maquina="CT-04", largura=1500)))
    assert erros(registro(maquina="CT-01", largura=1500)) == []
    assert any("Espessura acima" in e for e in erros(registro(espessura=4.0)))


def test_so_uma_aprovada():
    aprovada = Tentativa(resultado=Resultado.APROVADA)
    assert any("UMA" in e for e in erros(registro(tentativas=[aprovada, aprovada])))


def test_cascata_invertida_gera_aviso():
    assert any("cascata" in a for a in avisos(registro(tentativas=[Tentativa(-1, -3, 0)])))
    assert not any("cascata" in a for a in avisos(registro()))


def test_camber_avisa_que_rolo_nao_corrige():
    t = Tentativa(-5, -2, 0, defeito="Camber / sabre")
    assert any("não se corrige" in a for a in avisos(registro(tentativas=[t])))


def test_formato_dos_jogos():
    assert fmt_jogos(-5, 0, 2) == "-5 / 0 / +2"


def test_receitas_teoricas():
    assert (receita_teorica(Classe.CARBONO, 1.2).j1, receita_teorica(Classe.CARBONO, 2.5).j1) \
        == (-6, -5)
    arbl = receita_teorica(Classe.ARBL, 2.0)
    assert (arbl.j1, arbl.j2, arbl.j3, arbl.testada) == (-7, -4, -1, False)


def _aprovado(maquina, esp, j1, data, norma="SAE 1020"):
    return registro(maquina=maquina, espessura=esp, data=data, norma=norma,
                    tentativas=[Tentativa(j1, -2, 0, resultado=Resultado.APROVADA)])


def test_sugestao_usa_receita_aprovada_da_mesma_maquina():
    historico = [_aprovado("CT-04", 2.0, -7, "2026-11-01"), _aprovado("CT-01", 2.1, -4,
                                                                      "2026-11-02")]
    s = sugerir("CT-01", Classe.CARBONO, 2.0, "SAE 1020", historico)
    assert (s.j1, s.testada) == (-4, True)


def test_sugestao_sem_historico_e_teorica():
    s = sugerir("CT-04", Classe.CARBONO, 2.0, "SAE 1020", [_aprovado("CT-01", 2.0, -4, "x")])
    assert not s.testada


def test_sugestao_prefere_mesma_norma_e_depois_mais_recente():
    historico = [_aprovado("CT-01", 2.0, -3, "2026-11-10", norma="Outra"),
                 _aprovado("CT-01", 2.0, -4, "2026-11-01"),
                 _aprovado("CT-01", 2.0, -6, "2026-11-05")]
    assert sugerir("CT-01", Classe.CARBONO, 2.0, "sae 1020", historico).j1 == -6
