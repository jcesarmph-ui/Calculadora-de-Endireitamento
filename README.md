<p align="center">
  <b>🌐 Choose your language · Escolha o idioma</b><br/><br/>
  <img src="https://img.shields.io/badge/✓_Português-atual-1F6FEB?style=for-the-badge" alt="Português (atual)"/>
  <a href="README.en.md"><img src="https://img.shields.io/badge/English-read_in_English_→-2EA043?style=for-the-badge" alt="Read in English"/></a>
</p>

<div align="center">

<img width="100%" src="docs/img/ce_pt_hero.svg" alt="Calculadora de Parâmetros"/>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=19&pause=1200&color=58A6FF&center=true&vCenter=true&width=820&lines=De+tentativa+e+erro+para+sugest%C3%A3o+instant%C3%A2nea%3BReceita+vinda+de+chapa+j%C3%A1+aprovada%3BEvita+a+falsa+planicidade%3BEm+uso+na+produ%C3%A7%C3%A3o%2C+em+tablet" alt=""/>
</p>


![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-rede-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/testes-55%20passando-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Claude Code](https://img.shields.io/badge/feito%20com-Claude%20Code-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![Versão](https://img.shields.io/badge/versão-0.9.1-555555?style=for-the-badge)

**Programa desktop que registra as tentativas de ajuste dos rolos endireitadores das linhas de
corte transversal e *aprende* com elas: a cada chapa aprovada, sugere o ajuste certo para o
próximo material parecido, na mesma máquina.**

[Visão geral](#-visão-geral) · [Em números](#-em-números) · [Levantamento de dados](#-levantamento-de-dados) ·
[Tablet na produção](#-tablet-na-produção) · [Telas](#-telas) ·
[Funcionalidades](#-funcionalidades) · [Como a sugestão funciona](#-como-a-sugestão-funciona) ·
[Arquitetura](#️-arquitetura) · [Roteiro](#️-roteiro)

</div>

---

<img width="100%" src="docs/img/ce_pt_sec_1.svg" alt=""/>

## 🎯 Visão Geral

| ❌ Problema | 💡 Solução | ✅ Resultado |
|---|---|---|
| O ajuste dos 3 jogos de rolos era feito por tentativa e erro, e o que se aprendia se perdia | Registro de cada tentativa (ajuste, defeito, flecha, resultado) num banco único | O conhecimento fica guardado e é de todos |
| Cada setup começava do zero | **Receita sugerida** a partir das chapas já aprovadas na mesma máquina | Menos tentativas, menos chapa perdida |
| Registros antigos ficavam no navegador de cada PC | Programa desktop com banco na rede e backup diário | Nada se perde ao limpar o navegador |
| Erros de ajuste só apareciam na chapa | Conferência na hora: limites da máquina, ordem dos jogos, defeitos que os rolos não corrigem | Avisos antes de errar |

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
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

---

<img width="100%" src="docs/img/ce_pt_sec_2.svg" alt=""/>

## ⏱️ Impacto: antes × depois

| Tarefa | ⏳ Antes | ⚡ Depois | 📉 Ganho |
|---|---|---|---|
| Definir os parâmetros dos rolos (3 jogos) | Por **tentativa e erro**, até chegar a um resultado razoável | **Instantâneo**: o programa sugere a melhor combinação possível a partir das chapas já aprovadas | ⚡ De tentativas repetidas para uma sugestão na hora |

Antes, o tempo variava conforme o número de tentativas até o resultado ficar razoável; agora a sugestão é imediata e o conhecimento de cada ajuste fica guardado no histórico, o que tende a reduzir tentativas por setup e chapa perdida.

> Sem tempo medido: o ganho aqui é de **qualidade, visibilidade e integração**.

---

<img width="100%" src="docs/img/ce_pt_sec_3.svg" alt=""/>

## 📊 Em números

<table>
<tr><td width="33%"><img src="docs/img/ce_pt_card_1.svg" alt="55 Testes automáticos"/></td><td width="33%"><img src="docs/img/ce_pt_card_2.svg" alt="~3.400 Linhas de código"/></td><td width="33%"><img src="docs/img/ce_pt_card_3.svg" alt="29 Colunas de dados coletadas"/></td></tr>
<tr><td width="33%"><img src="docs/img/ce_pt_card_4.svg" alt="2 Máquinas atendidas"/></td><td width="33%"><img src="docs/img/ce_pt_card_5.svg" alt="3 Fases concluídas"/></td><td width="33%"><img src="docs/img/ce_pt_card_6.svg" alt="3 Decisões registradas"/></td></tr>
</table>

<details>
<summary><b>📋 Ver todos os números com explicação</b></summary>

| Item | Valor |
|---|---|
| Testes automáticos | 55 |
| Linhas de código (programa + testes) | ~3.400 |
| Colunas de dados coletadas por tentativa | 29 |
| Máquinas atendidas | 2 (CT-01 e CT-04) |
| Situação | **em uso na produção**, em tablet |
| Fases concluídas | 3 de 3 |
| Decisões registradas (ADR) | 3 |

</details>

<img width="100%" src="docs/img/ce_pt_sec_4.svg" alt=""/>

## 🔬 Levantamento de dados

Antes de sugerir qualquer receita, o programa precisava de **histórico confiável**. Como esse
histórico não existia, o primeiro passo foi **planejar a coleta**: uma planilha própria, desenhada a
partir do que o programa precisa para aprender, usada nas máquinas para registrar cada ajuste dos
rolos. Os dados levantados abastecem o programa, que passa a devolver receitas baseadas no que
realmente funcionou em cada máquina.

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart LR
    A[🏭 Ajuste na máquina<br/>CT-01 / CT-04] --> B[📋 Planilha de coleta<br/>1 linha = 1 tentativa]
    B --> C[🧹 Dados padronizados<br/>listas fixas + validações]
    C --> D[(🗃️ Histórico do programa)]
    D --> E[🧮 Receita sugerida<br/>J1 / J2 / J3]
    E --> A
    B --> F[📊 Indicadores<br/>linha de base antes × depois]
    classDef cor0 fill:#1f6feb,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor1 fill:#8957e5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor2 fill:#2ea043,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor3 fill:#db2777,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor4 fill:#0ea5a5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor5 fill:#f59e0b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor6 fill:#ef4444,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor7 fill:#64748b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    class A cor0
    class B cor1
    class C cor2
    class D cor3
    class E cor4
    class F cor5
```

### 🧩 Como os dados são capturados

![Planilha de coleta: dados da peça e da bobina](docs/telas/planilha_coleta_1.png)
![Planilha de coleta: ajuste, resultado, tempo e perda](docs/telas/planilha_coleta_2.png)
*A aba "Coleta" da planilha, aqui com linhas fictícias: uma peça que precisou de 3 tentativas, uma
com ordem dos jogos trocada (célula amarela) e as aprovadas em verde.*

| Princípio | Como aparece na planilha |
|---|---|
| **Uma linha = uma tentativa** | Todas as tentativas da mesma peça levam o mesmo Nº do registro: o formato "longo", pronto para filtrar, agrupar e comparar |
| **Mesmos nomes do programa** | Classe do material, defeito, resultado e posição na bobina saem de **listas fixas**: nada de "Coil set" escrito de três jeitos |
| **Validação na digitação** | Largura acima do máximo da máquina, ordem dos jogos fora da cascata (J1 ≤ J2 ≤ J3) e defeitos que os rolos não corrigem ficam **em amarelo na hora** |
| **Um jogo por vez** | A regra de mexer só em 1 ponto por tentativa vira dado limpo: dá para saber **o que mudou e o efeito** |
| **Variáveis que explicam o resultado** | Fornecedor, corrida, posição na bobina e limite de escoamento (MPa) entram junto com a receita |
| **Planicidade aparente** | O "teste de corte" registra se a chapa plana empenou depois do laser/plasma: o resultado real, não só o visual |
| **Tempo e perda** | Início e fim do ajuste, chapas perdidas e foto da chapa: base para medir o ganho depois |

![Indicadores calculados pela planilha](docs/telas/planilha_indicadores.png)
*A aba "Indicadores" se calcula sozinha a partir da coleta (valores de exemplo fictícios).*

Os indicadores formam a **linha de base** do "antes": média de tentativas até aprovar, percentual de
peças aprovadas na 1ª tentativa, tempo médio de ajuste e chapas perdidas, por máquina. Com as receitas
sugeridas em uso, o mesmo cálculo mostra o "depois".

<details>
<summary><b>Abas da planilha</b></summary>

| Aba | Função |
|---|---|
| Como preencher | Passo a passo, descrição de cada campo e um exemplo completo |
| Coleta | 500 linhas prontas, 29 colunas agrupadas em Peça · Bobina · Ajuste · Resultado · Tempo e perda |
| Indicadores | Linha de base calculada por fórmulas, geral e por máquina, e contagem de defeitos |
| Receitas iniciais | Ponto de partida teórico do procedimento, marcado como **ainda não calibrado** |
| Listas | Opções permitidas, idênticas às do programa |

</details>

<img width="100%" src="docs/img/ce_pt_sec_5.svg" alt=""/>

## 📱 Tablet na produção

O programa roda em um **tablet Windows na linha de corte**, com uma tela própria para o operador:
botões grandes, uso por toque e **só três passos**. O operador registra o ajuste na hora, no lugar
de anotar para outra pessoa digitar depois, e **recebe a receita sugerida** para a peça.

![Tela da peça no tablet](docs/telas/tablet_1_peca.png)
*Passo 1: nome, máquina, classe do aço, número da peça e espessura, tudo por toque.*

| | |
|---|---|
| ![Receita no tablet](docs/telas/tablet_2_receita.png) | ![Resultado no tablet](docs/telas/tablet_3_resultado.png) |
| *Passo 2: receita sugerida (J1/J2/J3) com a origem, ajustável com + e −* | *Passo 3: como saiu a chapa, com um toque no defeito ou "Plana / OK"* |

![Modo claro no tablet](docs/telas/tablet_claro_1.png)
*Modo claro e escuro, escolhido no botão sol/lua.*

> As imagens são capturas da tela do tablet com um banco **100% fictício**.

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart LR
    T[📱 Operador no tablet] -->|registra a tentativa| B[(🗃️ Banco único na rede)]
    B -->|receita aprovada na mesma máquina| T
    B --> P[💻 PCP: completa norma, largura<br/>e comprimento, acompanha relatórios]
    P --> B
    classDef cor0 fill:#1f6feb,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor1 fill:#8957e5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor2 fill:#2ea043,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor3 fill:#db2777,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor4 fill:#0ea5a5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor5 fill:#f59e0b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor6 fill:#ef4444,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor7 fill:#64748b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    class T cor0
    class B cor1
    class P cor2
```

- 👆 **Feito para toque**: botões grandes e o mínimo de digitação (só número da peça e espessura)
- 🧮 **Receita na hora**: a sugestão vem do histórico da coleta e das peças já aprovadas
- 🧾 **Registro incompleto não se perde**: o que o operador não sabe fica como **"A completar"** para o PCP
- 🔗 **Mesmo banco do PCP**: tablet e computador enxergam os mesmos registros, e o histórico cresce a cada chapa aprovada
- 💡 **Dica de correção só com dado real**: o programa sugere o próximo ajuste apenas quando o histórico confirma

**O ciclo fecha assim:** a coleta deu o ponto de partida, o tablet na produção alimenta o banco a
cada peça, e cada peça aprovada melhora a sugestão da próxima.

<img width="100%" src="docs/img/ce_pt_sec_6.svg" alt=""/>

## 📸 Telas

> [!NOTE]
> Todas as fotos usam um banco **100% fictício** (peças, usinas e operadores inventados).

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_1.svg" alt="Registro com receita sugerida"/><br/>
  <img width="100%" src="docs/telas/01_registro_sugestao.png" alt="Registro com receita sugerida"/><br/>
  <sub><i>Registro de uma peça nova: a receita em verde veio de uma chapa já aprovada na mesma máquina.</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_2.svg" alt="Avisos"/><br/>
  <img width="100%" src="docs/telas/02_avisos.png" alt="Avisos"/><br/>
  <sub><i>Erro em vermelho e avisos em amarelo, sem janelas pulando</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_3.svg" alt="Lista"/><br/>
  <img width="100%" src="docs/telas/03_lista.png" alt="Lista"/><br/>
  <sub><i>Registros salvos com o parâmetro final de cada peça</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_4.svg" alt="Receita teórica"/><br/>
  <img width="100%" src="docs/telas/04_receita_teorica.png" alt="Receita teórica"/><br/>
  <sub><i>Sem histórico, a receita teórica aparece com o aviso "ainda NÃO testada"</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_5.svg" alt="Nome parecido"/><br/>
  <img width="100%" src="docs/telas/05_parecido.png" alt="Nome parecido"/><br/>
  <sub><i>O mesmo nome nunca vira dois: aviso "parece com" embaixo do campo</i></sub>
</p>

<details>
<summary><b>🖼️ Mais 4 telas em tamanho grande</b></summary>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_6.svg" alt="Modo claro"/><br/>
  <img width="100%" src="docs/telas/06_claro.png" alt="Modo claro"/><br/>
  <sub><i>Modo claro, escolhido por cada pessoa no botão sol/lua</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_7.svg" alt="Relatórios"/><br/>
  <img width="100%" src="docs/telas/07_relatorios.png" alt="Relatórios"/><br/>
  <sub><i>Relatórios: indicadores, livro de receitas e defeitos por fornecedor</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_8.svg" alt="Fotos da chapa"/><br/>
  <img width="100%" src="docs/telas/08_fotos_chapa.png" alt="Fotos da chapa"/><br/>
  <sub><i>Fotos da chapa na mesa, com a régua mostrando a flecha (desenhos fictícios)</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_pt_tela_9.svg" alt="Como ajustar"/><br/>
  <img width="100%" src="docs/telas/09_guia.png" alt="Como ajustar"/><br/>
  <sub><i>Guia rápido "Como ajustar": escala, cascata, defeitos e regras de ouro</i></sub>
</p>

</details>


<img width="100%" src="docs/img/ce_pt_sec_7.svg" alt=""/>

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
- 📱 **Modo operador** para tablet: 3 passos por toque, receita na hora, registro "A completar" para o PCP
- 📋 **Planilha de coleta** que gerou o histórico inicial, com validações e indicadores de linha de base
- 📅 Calendário no campo de data · executável que abre rápido a partir da pasta da rede

<img width="100%" src="docs/img/ce_pt_sec_8.svg" alt=""/>

## 🧠 Como a sugestão funciona

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart TD
    A[Máquina + classe do aço + espessura] --> B{Existe chapa APROVADA<br/>na mesma máquina e classe,<br/>espessura ±0,25 mm?}
    B -- sim --> C[Prefere a mesma norma<br/>e depois a mais recente]
    C --> D[🟢 Receita aprendida<br/>mostra de qual peça veio]
    B -- não --> E[⚪ Receita teórica do procedimento<br/>com aviso: ainda NÃO testada]
    classDef cor0 fill:#1f6feb,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor1 fill:#8957e5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor2 fill:#2ea043,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor3 fill:#db2777,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor4 fill:#0ea5a5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor5 fill:#f59e0b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor6 fill:#ef4444,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor7 fill:#64748b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    class A cor0
    class B cor1
    class C cor2
    class D cor3
    class E cor4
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

<img width="100%" src="docs/img/ce_pt_sec_9.svg" alt=""/>

## 🏛️ Arquitetura

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart LR
    I[Interface<br/>PySide6] --> R[Regras<br/>validação + sugestão]
    I --> D[Dados<br/>Repositório SQLite]
    D --> B[(Banco na pasta<br/>da rede)]
    D --> K[backup/<br/>cópia diária]
    L[Lançador na rede] -->|copia para o PC| I
    classDef cor0 fill:#1f6feb,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor1 fill:#8957e5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor2 fill:#2ea043,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor3 fill:#db2777,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor4 fill:#0ea5a5,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor5 fill:#f59e0b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor6 fill:#ef4444,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    classDef cor7 fill:#64748b,stroke:#ffffff,stroke-width:1.5px,color:#ffffff
    class I cor0
    class R cor1
    class D cor2
    class B cor3
    class K cor4
    class L cor5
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
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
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

<img width="100%" src="docs/img/ce_pt_sec_10.svg" alt=""/>

## 🗺️ Roteiro

- [x] **Fase 1:** registro, tentativas, receita sugerida, conferência, lista, Lixeira, backup
- [x] **Fase 2:** uso em rede, modo claro/escuro, executável (a trava do programa inteiro virou aviso por peça na 0.7.0)
- [x] **Visual próprio:** paleta e layout escolhidos entre 4 propostas
- [x] **Fase 3:** relatórios (receitas por máquina e material, defeitos por fornecedor) e exportação para Excel
- [x] **Levantamento de dados:** planilha de coleta padronizada nas máquinas, formando o histórico do programa
- [x] **Modo operador:** tela de toque para o tablet, em uso na produção
- [ ] **Próximos passos:** biblioteca de normas a partir do escoamento coletado e medição do "depois" (tentativas, tempo de ajuste e refugo)

<details>
<summary><b>Protótipo anterior</b></summary>

O projeto começou como uma página HTML que guardava os registros no navegador de cada
computador. Ela foi substituída pelo programa desktop (ver
[ADR 0001](docs/decisoes/0001-programa-desktop-no-lugar-do-html.md)).

</details>

<img width="100%" src="docs/img/ce_pt_sec_11.svg" alt=""/>

## 📁 Estrutura do repositório

```
src/parametros/
├── regras/      validação, sugestão de receita, relatórios e nomes (sem tela)
├── dados/       banco SQLite (versão por peça), fotos e backup diário
├── interface/   janela, estilo, temas e ícones
└── lancador.py  abre rápido a partir da pasta da rede
tests/           testes automáticos (dados fictícios)
docs/            decisões (ADR) e fotos das telas
```

<img width="100%" src="docs/img/ce_pt_sec_12.svg" alt=""/>

## 💼 Competências

Levantamento e padronização de dados de processo · modelagem de um processo industrial em regras de software · Python · interface desktop ·
banco de dados em rede · testes automáticos · desenvolvimento com IA.

---

<div align="center">

**Cada chapa aprovada deixa a próxima mais fácil.**

</div>

<p align="center">
  <img width="100%" src="docs/img/ce_rodape.svg" alt=""/>
</p>
