# 0003 — Aviso de conflito por peça no lugar da trava do programa inteiro

**Data:** 2026-11-24 · **Situação:** aceita · **Substitui:** [0002](0002-trava-de-edicao-em-rede.md)

## Contexto
A trava do programa inteiro (ADR 0002) deixava só uma pessoa editando, mesmo quando cada uma
mexia numa peça diferente. O usuário decidiu que só importa quando duas pessoas mexem na
**mesma** peça.

## Decisão
Sem trava: todos editam. Cada registro tem um número de versão, que sobe a cada gravação, e guarda
quem salvou por último (usuário do Windows e PC) e quando. Ao salvar, se a versão no banco já não
é a que foi aberta, a gravação é recusada e a tela pergunta: **Ver o que foi salvo** (mostra a
peça como a outra pessoa deixou) ou **Salvar o meu por cima**. As listas e os relatórios se
atualizam sozinhos a cada 30 segundos.

## Consequências
- Ninguém fica bloqueado; peças diferentes nunca conflitam.
- No conflito, quem salvou por último decide; nada é sobrescrito sem a pessoa escolher.
- Bancos antigos ganham as colunas novas sozinhos ao abrir (esquema versão 2).
