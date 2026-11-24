<div align="center">

# 🧮 Calculadora de Parâmetros — Endireitamento de Chapas

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-rede-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/testes-49%20passando-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Claude Code](https://img.shields.io/badge/feito%20com-Claude%20Code-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![Versão](https://img.shields.io/badge/versão-0.8.0-555555?style=for-the-badge)

**Programa desktop que registra as tentativas de ajuste dos rolos endireitadores das linhas de
corte transversal e *aprende* com elas: a cada chapa aprovada, sugere o ajuste certo para o
próximo material parecido, na mesma máquina.**

[Visão geral](#-visão-geral) · [Em números](#-em-números) · [Telas](#-telas) ·
[Funcionalidades](#-funcionalidades) · [Como a sugestão funciona](#-como-a-sugestão-funciona) ·
[Arquitetura](#️-arquitetura) · [Roteiro](#️-como-foi-desenvolvido)

</div>

---

## 🎯 Visão Geral

| ❌ Problema | 💡 Solução | ✅ Resultado |
|---|---|---|
| O ajuste dos 3 jogos de rolos era feito por tentativa e erro, e o que se aprendia se perdia | Registro de cada tentativa (ajuste, defeito, flecha, resultado) num banco único | O conhecimento fica guardado e é de todos |
| Cada setup começava do zero | **Receita sugerida** a partir das chapas já aprovadas na mesma máquina | Menos tentativas, menos chapa perdida |
| Registros antigos ficavam no navegador de cada PC | Programa desktop com banco na rede e backup diário | Nada se perde ao limpar o navegador |
| Erros de ajuste só apareciam na chapa | Conferência na hora: limites da máquina, ordem dos jogos, defeitos que os rolos não corrigem | Avisos antes de errar |

```mermaid
mindmap
  root((Calculadora de Parâmetros))
    Registro
      Dados da peça
      Tentativas J1 J2 J3
      Flecha e defeito
    Calculadora
      Receita aprendida
      Receita teórica
    Conferência
      Limites da máquina
      Cascata dos jogos
      Defeitos sem correção
    Segurança
      Banco na rede
      Backup diário
      Lixeira
```

**Objetivos:** padronizar o setup, reduzir o tempo de ajuste e evitar a *planicidade aparente*,
quando a chapa sai plana e empena depois no corte a laser/plasma.

## 📊 Em números

| Item | Valor |
|---|---|
| Testes automáticos | 49 |
| Linhas de código (programa + testes) | ~3.100 |
| Fases concluídas | 3 de 3 |
| Decisões registradas (ADR) | 3 |

## 📸 Telas

> Todas as fotos usam um banco **100% fictício** (peças, usinas e operadores inventados).

![Registro com receita sugerida](docs/telas/01_registro_sugestao.png)
*Registro de uma peça nova: a receita em verde veio de uma chapa já aprovada na mesma máquina.*

| | |
|---|---|
| ![Avisos](docs/telas/02_avisos.png) | ![Lista](docs/telas/03_lista.png) |
| *Erro em vermelho e avisos em amarelo, sem janelas pulando* | *Registros salvos com o parâmetro final de cada peça* |
| ![Receita teórica](docs/telas/04_receita_teorica.png) | ![Nome parecido](docs/telas/05_parecido.png) |
| *Sem histórico, a receita teórica aparece com o aviso "ainda NÃO testada"* | *O mesmo nome nunca vira dois: aviso "parece com" embaixo do campo* |
| ![Modo claro](docs/telas/06_claro.png) | ![Relatórios](docs/telas/07_relatorios.png) |
| *Modo claro, escolhido por cada pessoa no botão sol/lua* | *Relatórios: indicadores, livro de receitas e defeitos por fornecedor* |
| ![Fotos da chapa](docs/telas/08_fotos_chapa.png) | ![Como ajustar](docs/telas/09_guia.png) |
| *Fotos da chapa na mesa, com a régua mostrando a flecha (desenhos fictícios)* | *Guia rápido "Como ajustar": escala, cascata, defeitos e regras de ouro* |

## ⚙️ Funcionalidades

- 📝 **Registro da peça**: máquina, classe do aço, norma, medidas, fornecedor/corrida, operador e data
- 🔁 **Histórico de tentativas**: J1/J2/J3 (-10 a +10), velocidade, defeito, flecha (mm), resultado
- 🧮 **Receita sugerida** com a origem indicada, e botão para usá-la na tentativa
- 🚦 **Conferência na hora** (vermelho = impede salvar · amarelo = atenção)
- 🔎 **Lista** com pesquisa sem ligar para acentos e filtro por máquina
- ✍️ **Sugestões ao digitar** norma, fornecedor e operador, aviso "parece com" e grafia da maioria: o mesmo nome nunca vira dois
- 🗑️ **Lixeira** com restauração · 💾 **Backup diário** automático (30 dias)
- 📖 **Guia "Como ajustar"** dentro do programa: escala, cascata, defeito → o que fazer, regras de ouro
- 📷 **Fotos da chapa** em cada registro (com cópia no backup diário)
- 📊 **Relatórios**: tentativas até aprovar, livro de receitas aprovadas, defeitos por fornecedor
- 📤 **Exportar para Excel** (todas as tentativas numa planilha)
- 👥 **Uso em rede sem bloqueio**: todos editam; se duas pessoas salvarem a mesma peça, o programa avisa quem salvou e pergunta o que fazer
- 🌗 **Modo escuro "Petróleo Noturno" e claro "Petróleo em Cartões"**, escolhido por cada pessoa
- 📅 Calendário no campo de data · executável que abre rápido a partir da pasta da rede

## 🧠 Como a sugestão funciona

```mermaid
flowchart TD
    A[Máquina + classe do aço + espessura] --> B{Existe chapa APROVADA<br/>na mesma máquina e classe,<br/>espessura ±0,25 mm?}
    B -- sim --> C[Prefere a mesma norma<br/>e depois a mais recente]
    C --> D[🟢 Receita aprendida<br/>mostra de qual peça veio]
    B -- não --> E[⚪ Receita teórica do procedimento<br/>com aviso: ainda NÃO testada]
```

<details>
<summary><b>Regras de conferência</b></summary>

| Situação | Tipo |
|---|---|
| Campo obrigatório vazio | 🔴 impede salvar |
| Largura/espessura acima do máximo da máquina | 🔴 impede salvar |
| Mais de uma tentativa "Aprovada (final)" | 🔴 impede salvar |
| Jogos fora da cascata (J1 ≤ J2 ≤ J3) | 🟡 aviso |
| Penetração perto do limite (-8 a -10) | 🟡 aviso: reduzir a velocidade antes |
| Camber ou torção (os rolos não corrigem) | 🟡 aviso com a causa provável |
| Nenhuma tentativa aprovada | 🟡 fica "em andamento" |

</details>

## 🏛️ Arquitetura

```mermaid
flowchart LR
    I[Interface<br/>PySide6] --> R[Regras<br/>validação + sugestão]
    I --> D[Dados<br/>Repositório SQLite]
    D --> B[(Banco na pasta<br/>da rede)]
    D --> K[backup/<br/>cópia diária]
    L[Lançador na rede] -->|copia para o PC| I
```

A regra de negócio não conhece a tela: é testada sozinha. O banco fica atrás de uma classe
repositório, então dá para trocar no futuro sem mexer no resto.

| Tecnologia | Aplicação no projeto |
|---|---|
| Python 3.12+ | Linguagem do programa |
| PySide6 (Qt) | Janela com barra lateral, tabelas, temas próprios (Petróleo escuro e claro, degradê leve) |
| SQLite | Banco único na rede (journal tradicional, sem WAL) |
| pytest | Testes das regras, do banco e da janela (modo invisível) |
| ruff | Revisão automática do código |
| PyInstaller | Executável para a pasta da rede |
| Material Symbols | Ícones (licença Apache 2.0) |
| Claude Code | Desenvolvimento assistido por IA |

### 🗃️ Modelo de dados

```mermaid
erDiagram
    REGISTROS ||--o{ TENTATIVAS : tem
    REGISTROS {
        int id
        text peca
        text maquina
        text classe
        text norma
        real espessura
        real largura
        real comprimento
        text data
        text excluido_em "preenchido = Lixeira"
    }
    TENTATIVAS {
        int ordem
        int j1
        int j2
        int j3
        text velocidade
        text defeito
        real flecha
        text resultado
    }
```

## 🛠️ Como foi desenvolvido

- Camadas separadas e testes automáticos desde o primeiro dia
- Fotos das telas geradas por script com dados fictícios
- Decisões de arquitetura em [`docs/decisoes`](docs/decisoes)

**Roteiro**
- [x] **Fase 1:** registro, tentativas, receita sugerida, conferência, lista, Lixeira, backup
- [x] **Fase 2:** uso em rede, modo claro/escuro, executável (a trava do programa inteiro virou aviso por peça na 0.7.0)
- [x] **Visual próprio:** paleta e layout escolhidos entre 4 propostas
- [x] **Fase 3:** relatórios (receitas por máquina e material, defeitos por fornecedor) e exportação para Excel

<details>
<summary><b>Protótipo anterior</b></summary>

O projeto começou como uma página HTML que guardava os registros no navegador de cada
computador. Ela foi substituída pelo programa desktop (ver
[ADR 0001](docs/decisoes/0001-programa-desktop-no-lugar-do-html.md)).

</details>

## 📁 Estrutura do repositório

```
src/parametros/
├── regras/      validação, sugestão de receita, relatórios e nomes (sem tela)
├── dados/       banco SQLite (versão por peça), fotos e backup diário
├── interface/   janela, estilo, temas e ícones
└── lancador.py  abre rápido a partir da pasta da rede
empacotamento/   geração do executável
tests/           testes automáticos (dados fictícios)
docs/            decisões (ADR) e fotos das telas
```

## 💼 Competências

Modelagem de um processo industrial em regras de software · Python · interface desktop ·
banco de dados em rede · testes automáticos · desenvolvimento com IA.

---

<div align="center">

**Cada chapa aprovada deixa a próxima mais fácil.**

</div>
