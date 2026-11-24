# 0001 — Programa desktop no lugar do registro em HTML

**Data:** 2026-11-24 · **Situação:** aceita

## Contexto
O projeto começou como uma página HTML que guardava os registros no navegador de cada computador
(`localStorage`). Os dados ficavam espalhados entre PCs, sumiam ao limpar o navegador e só eram
juntados com backups manuais em JSON.

## Decisão
Reescrever como programa desktop no padrão dos programas internos: Python + PySide6, banco SQLite
numa pasta comum da rede (journal tradicional, nunca WAL), backup diário automático, Lixeira com
exclusão lógica e camadas separadas (interface → regras → dados).

## Consequências
- Um único banco, visto por todos; sem perda ao limpar o navegador.
- A regra (validação e sugestão de receita) fica testável sem a tela.
- Precisa de trava de edição para uso simultâneo (Fase 2).
