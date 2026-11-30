"""Regras do ajuste dos rolos endireitadores (base: procedimento de setup Rev. 01).

Cada linha de corte tem 3 jogos de rolos (J1 = entrada, J2 = meio, J3 = saída). A escala vai de
-10 (rolos mais próximos, mais penetração) a +10 (rolos afastados); 0 = alinhados. A penetração
deve diminuir da entrada para a saída ("cascata"): J1 <= J2 <= J3.

Esta camada não conhece a tela nem o banco.
"""

from dataclasses import dataclass, field
from enum import StrEnum

ESCALA_MIN, ESCALA_MAX = -10, 10
# Perto de -8 a -10 sem resultado: parar e reduzir a velocidade (item 7 do procedimento).
LIMITE_PENETRACAO = -8


@dataclass(frozen=True)
class Maquina:
    nome: str
    largura_max: float  # mm
    espessura_max: float  # mm


MAQUINAS = {
    "CT-01": Maquina("CT-01", 1800, 3.5),
    "CT-04": Maquina("CT-04", 1260, 3.5),
}


class Classe(StrEnum):
    CARBONO = "Aço carbono"
    ARBL = "Alta resistência (ARBL)"


class Resultado(StrEnum):
    REPROVADA = "Reprovada"
    APROVADA = "Aprovada (final)"


DEFEITOS = [
    "Plana / OK",
    "Coil set (curva no comprimento)",
    "Crossbow (arco na largura)",
    "Ondulação de borda",
    "Ondulação de centro",
    "Empeno após corte",
    "Camber / sabre",
    "Torção (twist)",
]
# Defeitos que NÃO se corrigem com a penetração dos rolos (tabela 5 do procedimento).
DEFEITOS_SEM_CORRECAO = {
    "Camber / sabre": "Camber não se corrige com os rolos: verificar alinhamento da bobina e "
                      "guias laterais.",
    "Torção (twist)": "Torção não se corrige com os rolos: verificar o nivelamento dos jogos "
                      "(manutenção).",
}


@dataclass
class Tentativa:
    j1: int = 0
    j2: int = 0
    j3: int = 0
    velocidade: str = ""
    defeito: str = DEFEITOS[1]
    flecha: float | None = None  # mm
    resultado: Resultado = Resultado.REPROVADA
    observacao: str = ""


@dataclass
class Registro:
    peca: str = ""
    maquina: str = ""
    classe: str = ""
    norma: str = ""
    espessura: float | None = None
    largura: float | None = None
    comprimento: float | None = None
    fornecedor: str = ""
    operador: str = ""
    data: str = ""  # aaaa-mm-dd
    tentativas: list[Tentativa] = field(default_factory=list)
    id: int | None = None
    # Controle de "duas pessoas na mesma peça": sobe a cada gravação (ver Repositorio.salvar).
    versao: int = 0
    alterado_por: str = ""
    alterado_em: str = ""

    def final(self) -> Tentativa | None:
        return next((t for t in self.tentativas if t.resultado == Resultado.APROVADA), None)


def fmt_jogo(valor: int) -> str:
    return f"+{valor}" if valor > 0 else str(valor)


def fmt_jogos(j1: int, j2: int, j3: int) -> str:
    return " / ".join(fmt_jogo(v) for v in (j1, j2, j3))


def erros(registro: Registro) -> list[str]:
    """O que impede salvar (aparece em vermelho)."""
    lista = []
    faltando = [nome for nome, valor in (
        ("nº da peça", registro.peca), ("máquina", registro.maquina),
        ("classe do material", registro.classe), ("norma", registro.norma),
        ("espessura", registro.espessura), ("largura", registro.largura),
        ("comprimento", registro.comprimento)) if valor in ("", None)]
    if faltando:
        lista.append("Preencha: " + ", ".join(faltando) + ".")
    maquina = MAQUINAS.get(registro.maquina)
    if maquina and registro.espessura and registro.espessura > maquina.espessura_max:
        lista.append(f"Espessura acima do máximo da {maquina.nome} "
                     f"({maquina.espessura_max:.2f} mm)".replace(".", ",", 1) + ".")
    if maquina and registro.largura and registro.largura > maquina.largura_max:
        lista.append(f"Largura acima do máximo da {maquina.nome} ({maquina.largura_max:.0f} mm).")
    if not registro.tentativas:
        lista.append("Adicione pelo menos uma tentativa.")
    if sum(t.resultado == Resultado.APROVADA for t in registro.tentativas) > 1:
        lista.append("Só pode existir UMA tentativa 'Aprovada (final)'.")
    for n, t in enumerate(registro.tentativas, 1):
        if any(not ESCALA_MIN <= v <= ESCALA_MAX for v in (t.j1, t.j2, t.j3)):
            lista.append(f"Tentativa {n}: jogos devem ficar entre -10 e +10.")
    return lista


def avisos(registro: Registro) -> list[str]:
    """O que não impede salvar, mas merece atenção (aparece em amarelo)."""
    lista = []
    for n, t in enumerate(registro.tentativas, 1):
        if not (t.j1 <= t.j2 <= t.j3):
            lista.append(f"Tentativa {n}: fora da cascata — a penetração deve diminuir da "
                         "entrada para a saída (J1 ≤ J2 ≤ J3).")
        if min(t.j1, t.j2, t.j3) <= LIMITE_PENETRACAO:
            lista.append(f"Tentativa {n}: penetração perto do limite (-8 a -10). Se não "
                         "corrigir, reduza a velocidade antes de forçar a máquina.")
        if t.defeito in DEFEITOS_SEM_CORRECAO:
            lista.append(f"Tentativa {n}: {DEFEITOS_SEM_CORRECAO[t.defeito]}")
    if registro.tentativas and registro.final() is None:
        lista.append("Nenhuma tentativa aprovada: o registro fica como SETUP EM ANDAMENTO.")
    return lista


@dataclass(frozen=True)
class Sugestao:
    j1: int
    j2: int
    j3: int
    velocidade: str
    origem: str  # de onde veio a sugestão (texto para a tela)
    testada: bool  # False = receita teórica, ainda não validada na máquina


def receita_teorica(classe: str, espessura: float) -> Sugestao:
    """Receitas iniciais da tabela 6 do procedimento (pontos de partida, NÃO calibrados)."""
    if classe == Classe.ARBL:
        return Sugestao(-7, -4, -1, "Reduzida (~60–70%)",
                        "Receita teórica do procedimento (ARBL até 3 mm)", False)
    if espessura <= 1.5:
        return Sugestao(-6, -3, 0, "Normal",
                        "Receita teórica do procedimento (carbono até 1,5 mm)", False)
    return Sugestao(-5, -2, 0, "Normal",
                    "Receita teórica do procedimento (carbono 1,5 a 3,0 mm)", False)


# Espessura parecida o bastante para reaproveitar uma receita que já deu certo.
TOLERANCIA_ESPESSURA = 0.25


def sugerir(maquina: str, classe: str, espessura: float, norma: str,
            historico: list[Registro]) -> Sugestao:
    """Receita aprovada mais parecida na MESMA máquina; sem nenhuma, a receita teórica.

    Receitas não são intercambiáveis entre as máquinas. Preferência: mesma norma e espessura
    mais próxima; empate, a mais recente.
    """
    candidatos = []
    for r in historico:
        final = r.final()
        if (final is None or r.maquina != maquina or r.classe != classe
                or r.espessura is None or abs(r.espessura - espessura) > TOLERANCIA_ESPESSURA):
            continue
        mesma_norma = r.norma.strip().lower() == norma.strip().lower()
        candidatos.append(((not mesma_norma, abs(r.espessura - espessura)), r, final))
    if not candidatos:
        return receita_teorica(classe, espessura)
    candidatos.sort(key=lambda c: c[1].data, reverse=True)  # mais recente primeiro...
    _, r, t = min(candidatos, key=lambda c: c[0])  # ...e min() fica com o primeiro do empate
    esp = f"{r.espessura:.2f}".replace(".", ",")
    return Sugestao(t.j1, t.j2, t.j3, t.velocidade or "—",
                    f"Aprovada na peça {r.peca} ({r.norma}, {esp} mm, {_data_br(r.data)})", True)


def _data_br(data: str) -> str:
    partes = data.split("-")
    return "/".join(reversed(partes)) if len(partes) == 3 else data


# ---------- Modo operador (tablet na máquina) ----------
# O operador informa só o mínimo; o PCP completa o resto depois ("A completar").


def erros_operador(registro: Registro) -> list[str]:
    """O que o operador PRECISA informar no tablet para receber a receita e salvar."""
    faltando = [nome for nome, valor in (
        ("seu nome", registro.operador), ("máquina", registro.maquina),
        ("classe do material", registro.classe), ("nº da peça", registro.peca),
        ("espessura", registro.espessura)) if valor in ("", None)]
    lista = ["Falta: " + ", ".join(faltando) + "."] if faltando else []
    maquina = MAQUINAS.get(registro.maquina)
    if maquina and registro.espessura and registro.espessura > maquina.espessura_max:
        lista.append(f"Espessura acima do máximo da {maquina.nome} "
                     f"({maquina.espessura_max:.2f} mm)".replace(".", ",", 1) + ".")
    return lista


def a_completar(registro: Registro) -> list[str]:
    """Campos que o PCP ainda precisa preencher (registro feito pelo operador)."""
    return [nome for nome, valor in (
        ("norma", registro.norma), ("largura", registro.largura),
        ("comprimento", registro.comprimento)) if valor in ("", None)]


def dica_correcao(maquina: str, classe: str, espessura: float, defeito: str,
                  historico: list[Registro]) -> str | None:
    """O que mudaram nos jogos quando o MESMO defeito foi corrigido em peças parecidas.

    Só usa o histórico real (mesma máquina e classe, espessura ±0,25 mm, peça aprovada). Sem
    nenhum caso, devolve None: nada de dica inventada.
    """
    mudancas: dict[tuple[int, int, int], int] = {}
    for r in historico:
        final = r.final()
        if (final is None or r.maquina != maquina or r.classe != classe
                or r.espessura is None or abs(r.espessura - espessura) > TOLERANCIA_ESPESSURA):
            continue
        for t in r.tentativas:
            if t.resultado == Resultado.REPROVADA and t.defeito == defeito:
                d = (final.j1 - t.j1, final.j2 - t.j2, final.j3 - t.j3)
                if any(d):
                    mudancas[d] = mudancas.get(d, 0) + 1
    if not mudancas:
        return None
    total = sum(mudancas.values())
    d, vezes = max(mudancas.items(), key=lambda m: m[1])
    partes = [f"J{n} {fmt_jogo(v)}" for n, v in enumerate(d, 1) if v]
    return (f"Histórico: {defeito} corrigido {total} vez(es) em peças parecidas; "
            f"o mais comum ({vezes}×) foi mexer {', '.join(partes)}.")
