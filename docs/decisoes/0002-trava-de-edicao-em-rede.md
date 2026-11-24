# 0002 — Trava de edição para uso em rede

**Data:** 2026-11-24 · **Situação:** substituída pela [0003](0003-aviso-de-conflito-no-lugar-da-trava.md)

## Contexto
O banco fica numa pasta comum da rede, sem servidor. Duas pessoas gravando ao mesmo tempo podem
sobrescrever o trabalho uma da outra.

## Decisão
Quem abre primeiro edita; os outros entram em modo consulta (campos travados, botões de mudar
escondidos, dados relidos a cada 10 s). Quem edita grava um "sinal" no banco a cada 30 s; sinal
parado por 2 minutos (ou com mais de 10 minutos) libera a edição. Clicar no texto do modo
consulta pede a edição a quem está editando, que libera ou continua. 30 minutos parado, sem nada
digitado sem salvar, libera sozinho. Toda gravação é recusada no próprio repositório quando em
modo consulta.

## Consequências
- Sem servidor, o controle depende do banco compartilhado e de relógios aproximados (há folga).
- Mesma regra dos outros programas internos: quem usa um, já sabe usar o outro.
