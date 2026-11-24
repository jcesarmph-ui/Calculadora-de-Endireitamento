"""Guia rápido "Como ajustar" (resumo, com outras palavras, do procedimento de setup Rev. 01).

Só texto: a tela monta as caixas e a tabela. Valores de receita são os teóricos do procedimento,
pontos de partida ainda NÃO calibrados nas máquinas.
"""

ESCALA = [
    ("−10 a −1", "Rolos se aproximam: mais penetração, mais flexão, mais correção."),
    ("0", "Rolo de cima alinhado com o de baixo: sem penetração."),
    ("+1 a +10", "Rolos se afastam: passagem livre, para material que não precisa de correção."),
]

CASCATA = [
    ("Jogo 1 (entrada)", "Aperta mais: quebra a memória da bobina."),
    ("Jogo 2 (meio)", "Aperta menos: reduz a flexão aos poucos."),
    ("Jogo 3 (saída)", "Quase zero: só devolve a chapa ao plano."),
]
REGRA_CASCATA = "A penetração sempre diminui da entrada para a saída: J1 ≤ J2 ≤ J3."

REGRAS_DE_OURO = [
    "Mude UM jogo por vez, 1 ponto por vez, e corte uma amostra antes do próximo ajuste.",
    "Chapa plana na mesa pode não estar sem tensão: o teste de verdade é cortar no laser/plasma.",
    "Rápido demais, o aço resiste: em ARBL use sempre velocidade reduzida.",
    "Chapa fina precisa de mais penetração que a grossa.",
    "Máquina forçando (ruído, corrente alta)? Reduza a velocidade antes de reduzir a penetração.",
    "Perto de −8 a −10 sem resultado: pare e consulte antes de forçar a máquina.",
    "Registre toda receita que funcionou: fornecedor, corrida e fim de bobina mudam tudo.",
]

# (defeito, como reconhecer, o que fazer)
DEFEITOS = [
    ("Coil set", "Curva no comprimento; as pontas levantam da mesa por igual.",
     "J1 mais negativo (1 ponto). J3 perto de 0; curva leve: ±1 no J3 contra a curva."),
    ("Crossbow", "Arco na largura (centro ou bordas altas), igual no comprimento todo.",
     "J1 e J2 mais negativos, 1 ponto por vez, e menos velocidade."),
    ("Ondulação de borda", "Bordas onduladas, centro plano.",
     "Mais penetração em J1/J2 para igualar as tensões. Se continuar, avisar o fornecedor."),
    ("Ondulação de centro", "Centro estufado, bordas planas.",
     "Mesmo princípio: mais penetração geral e menos velocidade."),
    ("Empeno após corte", "Sai plana, mas abre/empena no laser, plasma ou estampo.",
     "J1 e J2 mais negativos e REDUZIR a velocidade (crítico em ARBL). Validar no laser."),
    ("Camber / sabre", "Curva para o lado, vista de cima.",
     "Os rolos NÃO corrigem: conferir alinhamento da bobina e guias. Reclamar se repetir."),
    ("Torção", "Chapa torce como hélice.",
     "Os rolos NÃO corrigem: conferir nivelamento dos jogos (manutenção)."),
]

# (material, J1, J2, J3, velocidade)
RECEITAS_TEORICAS = [
    ("Aço carbono até 1,5 mm", "−6", "−3", "0", "Normal"),
    ("Aço carbono 1,5 a 3,0 mm", "−5", "−2", "0", "Normal"),
    ("ARBL até 3 mm", "−7", "−4", "−1", "Reduzida (60–70%)"),
    ("Fim de bobina", "1 a mais (−)", "1 a mais (−)", "manter", "Reduzida"),
]
AVISO_RECEITAS = ("Pontos de partida teóricos, ainda NÃO testados nas máquinas. CT-01 e CT-04 "
                  "respondem diferente: a receita certa é a que o programa aprende com as "
                  "chapas aprovadas.")

PASSO_A_PASSO = [
    "Aplique a receita sugerida pelo programa (ou a teórica).",
    "Passe 2 a 3 metros e corte uma amostra de pelo menos 1 metro.",
    "Meça a flecha na mesa e identifique o defeito na tabela.",
    "Ajuste UM jogo em 1 ponto, corte de novo e registre a tentativa.",
    "Peça crítica ou ARBL: corte uma peça no laser antes de aprovar.",
    "Marque a tentativa que deu certo como \"Aprovada (final)\".",
]
