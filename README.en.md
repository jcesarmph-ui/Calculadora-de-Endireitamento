<p align="center">
  <b>🌐 Choose your language · Escolha o idioma</b><br/><br/>
  <img src="https://img.shields.io/badge/✓_English-current-1F6FEB?style=for-the-badge" alt="English (current)"/>
  <a href="README.md"><img src="https://img.shields.io/badge/Português-clique_para_ler_→-2EA043?style=for-the-badge" alt="Ler em português"/></a>
</p>

<div align="center">

<img width="100%" src="docs/img/ce_en_hero.svg" alt="Parameter Calculator"/>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=19&pause=1200&color=58A6FF&center=true&vCenter=true&width=820&lines=From+trial+and+error+to+instant+suggestion%3BRecipe+taken+from+an+already+approved+sheet%3BAvoids+apparent+flatness%3BIn+use+on+the+production+floor%2C+on+a+tablet" alt=""/>
</p>


![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-network-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/tests-55%20passing-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![Version](https://img.shields.io/badge/version-0.9.1-555555?style=for-the-badge)

**Desktop program that records the adjustment attempts of the leveling rolls on cut-to-length
lines and *learns* from them: with every approved sheet, it suggests the right adjustment for the
next similar material, on the same machine.**

[Overview](#-overview) · [By the numbers](#-by-the-numbers) · [Data collection](#-data-collection) ·
[Tablet on the production floor](#-tablet-on-the-production-floor) · [Screens](#-screens) ·
[Features](#-features) · [How the suggestion works](#-how-the-suggestion-works) ·
[Architecture](#️-architecture) · [Roadmap](#️-roadmap)

</div>

---

<img width="100%" src="docs/img/ce_en_sec_1.svg" alt=""/>

## 🎯 Overview

| ❌ Problem | 💡 Solution | ✅ Result |
|---|---|---|
| Adjusting the 3 roll sets was done by trial and error, and what was learned was lost | A record of every attempt (adjustment, defect, camber, result) in a single database | The knowledge is kept and belongs to everyone |
| Every setup started from scratch | **Suggested recipe** based on sheets already approved on the same machine | Fewer attempts, less scrapped sheet |
| Old records stayed in each PC's browser | Desktop program with a network database and daily backup | Nothing is lost when the browser is cleared |
| Adjustment mistakes only showed up on the sheet | Instant checks: machine limits, set order, defects the rolls cannot correct | Warnings before the mistake happens |

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
mindmap
  root((Parameter Calculator))
    Record
      Part data
      Attempts J1 J2 J3
      Camber and defect
    Calculator
      Learned recipe
      Theoretical recipe
    Checks
      Machine limits
      Set cascade
      Uncorrectable defects
    Safety
      Network database
      Daily backup
      Recycle bin
```

**Goals:** standardize the setup, reduce adjustment time and avoid *apparent flatness*, when the
sheet comes out flat and warps later during laser/plasma cutting.

---

<img width="100%" src="docs/img/ce_en_sec_2.svg" alt=""/>

## ⏱️ Impact: Before × After

| Task | ⏳ Before | ⚡ After | 📉 Gain |
|---|---|---|---|
| Setting the roll parameters (3 sets) | By **trial and error**, until a reasonable result was reached | **Instant**: the program suggests the best possible combination from sheets already approved | ⚡ From repeated attempts to an on-the-spot suggestion |

Before, the time depended on how many attempts it took to reach a reasonable result; now the suggestion is immediate and what is learned from each adjustment stays in the history, which tends to reduce attempts per setup and scrapped sheets.

> No measured time: the gain here is in **quality, visibility and integration**.

---

<img width="100%" src="docs/img/ce_en_sec_3.svg" alt=""/>

## 📊 By the numbers

<table>
<tr><td width="33%"><img src="docs/img/ce_en_card_1.svg" alt="55 Automated tests"/></td><td width="33%"><img src="docs/img/ce_en_card_2.svg" alt="~3,400 Lines of code"/></td><td width="33%"><img src="docs/img/ce_en_card_3.svg" alt="29 Data columns collected per"/></td></tr>
<tr><td width="33%"><img src="docs/img/ce_en_card_4.svg" alt="2 Machines covered"/></td><td width="33%"><img src="docs/img/ce_en_card_5.svg" alt="3 Phases completed"/></td><td width="33%"><img src="docs/img/ce_en_card_6.svg" alt="3 Recorded decisions"/></td></tr>
</table>

<details>
<summary><b>📋 See all numbers with explanations</b></summary>

| Item | Value |
|---|---|
| Automated tests | 55 |
| Lines of code (program + tests) | ~3,400 |
| Data columns collected per attempt | 29 |
| Machines covered | 2 (CT-01 and CT-04) |
| Status | **in production use**, on a tablet |
| Phases completed | 3 of 3 |
| Recorded decisions (ADR) | 3 |

</details>

<img width="100%" src="docs/img/ce_en_sec_4.svg" alt=""/>

## 🔬 Data collection

Before suggesting any recipe, the program needed **reliable history**. Since that history did not
exist, the first step was to **plan the collection**: a dedicated spreadsheet, designed around what
the program needs in order to learn, used at the machines to record every roll adjustment. The data
collected feeds the program, which then returns recipes based on what really worked on each machine.

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart LR
    A[🏭 Adjustment at the machine<br/>CT-01 / CT-04] --> B[📋 Collection spreadsheet<br/>1 row = 1 attempt]
    B --> C[🧹 Standardized data<br/>fixed lists + validations]
    C --> D[(🗃️ Program history)]
    D --> E[🧮 Suggested recipe<br/>J1 / J2 / J3]
    E --> A
    B --> F[📊 Indicators<br/>baseline before × after]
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

### 🧩 How the data is captured

![Collection spreadsheet: part and coil data](docs/telas/planilha_coleta_1.png)
![Collection spreadsheet: adjustment, result, time and loss](docs/telas/planilha_coleta_2.png)
*The "Coleta" (collection) tab of the spreadsheet, shown here with fictitious rows: a part that needed
3 attempts, one with the set order swapped (yellow cell) and the approved ones in green.*

| Principle | How it appears in the spreadsheet |
|---|---|
| **One row = one attempt** | All attempts of the same part share the same record no.: the "long" format, ready to filter, group and compare |
| **Same names as the program** | Material class, defect, result and position in the coil come from **fixed lists**: no more "Coil set" written three different ways |
| **Validation while typing** | Width above the machine maximum, set order outside the cascade (J1 ≤ J2 ≤ J3) and defects the rolls do not correct turn **yellow instantly** |
| **One set at a time** | The rule of changing only 1 point per attempt becomes clean data: it is possible to know **what changed and its effect** |
| **Variables that explain the result** | Supplier, heat, position in the coil and yield strength (MPa) are recorded together with the recipe |
| **Apparent flatness** | The "cutting test" records whether the flat sheet warped after laser/plasma cutting: the real result, not just the visual one |
| **Time and loss** | Start and end of the adjustment, sheets lost and a photo of the sheet: the basis for measuring the gain later |

![Indicators calculated by the spreadsheet](docs/telas/planilha_indicadores.png)
*The "Indicadores" (indicators) tab calculates itself from the collection (fictitious sample values).*

The indicators form the **baseline** for the "before": average attempts until approval, percentage
of parts approved on the 1st attempt, average adjustment time and sheets lost, per machine. With the
suggested recipes in use, the same calculation shows the "after".

<details>
<summary><b>Spreadsheet tabs</b></summary>

| Tab | Function |
|---|---|
| Como preencher (How to fill in) | Step by step, a description of each field and a complete example |
| Coleta (Collection) | 500 ready rows, 29 columns grouped into Part · Coil · Adjustment · Result · Time and loss |
| Indicadores (Indicators) | Baseline calculated by formulas, overall and per machine, plus defect counts |
| Receitas iniciais (Initial recipes) | Theoretical starting point from the procedure, marked as **not yet calibrated** |
| Listas (Lists) | Allowed options, identical to those in the program |

</details>

<img width="100%" src="docs/img/ce_en_sec_5.svg" alt=""/>

## 📱 Tablet on the production floor

The program runs on a **Windows tablet at the cutting line**, with a dedicated screen for the
operator: large buttons, touch use and **only three steps**. The operator records the adjustment on
the spot, instead of writing it down for someone else to type in later, and **receives the suggested
recipe** for the part.

![Part screen on the tablet](docs/telas/tablet_1_peca.png)
*Step 1: name, machine, steel class, part number and thickness, all by touch.*

| | |
|---|---|
| ![Recipe on the tablet](docs/telas/tablet_2_receita.png) | ![Result on the tablet](docs/telas/tablet_3_resultado.png) |
| *Step 2: suggested recipe (J1/J2/J3) with its origin, adjustable with + and −* | *Step 3: how the sheet came out, with one touch on the defect or "Flat / OK"* |

![Light mode on the tablet](docs/telas/tablet_claro_1.png)
*Light and dark mode, chosen with the sun/moon button.*

> The images are captures of the tablet screen with a **100% fictitious** database.

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart LR
    T[📱 Operator on the tablet] -->|records the attempt| B[(🗃️ Single network database)]
    B -->|recipe approved on the same machine| T
    B --> P[💻 PCP: completes standard, width<br/>and length, follows reports]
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

- 👆 **Made for touch**: large buttons and minimal typing (only part number and thickness)
- 🧮 **Instant recipe**: the suggestion comes from the collection history and from already approved parts
- 🧾 **Incomplete records are not lost**: whatever the operator does not know stays as **"To complete"** for PCP
- 🔗 **Same database as PCP**: tablet and computer see the same records, and the history grows with every approved sheet
- 💡 **Correction tip only with real data**: the program suggests the next adjustment only when the history confirms it

**The cycle closes like this:** the collection provided the starting point, the tablet on the
production floor feeds the database with every part, and every approved part improves the suggestion
for the next one.

<img width="100%" src="docs/img/ce_en_sec_6.svg" alt=""/>

## 📸 Screens

> [!NOTE]
> All photos use a **100% fictitious** database (invented parts, mills and operators).

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_1.svg" alt="Record with suggested recipe"/><br/>
  <img width="100%" src="docs/telas/01_registro_sugestao.png" alt="Record with suggested recipe"/><br/>
  <sub><i>Record of a new part: the green recipe came from a sheet already approved on the same machine.</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_2.svg" alt="Warnings"/><br/>
  <img width="100%" src="docs/telas/02_avisos.png" alt="Warnings"/><br/>
  <sub><i>Error in red and warnings in yellow, with no pop-up windows</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_3.svg" alt="List"/><br/>
  <img width="100%" src="docs/telas/03_lista.png" alt="List"/><br/>
  <sub><i>Saved records with the final parameter of each part</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_4.svg" alt="Theoretical recipe"/><br/>
  <img width="100%" src="docs/telas/04_receita_teorica.png" alt="Theoretical recipe"/><br/>
  <sub><i>With no history, the theoretical recipe appears with the "NOT yet tested" warning</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_5.svg" alt="Similar name"/><br/>
  <img width="100%" src="docs/telas/05_parecido.png" alt="Similar name"/><br/>
  <sub><i>The same name never becomes two: a "looks like" warning below the field</i></sub>
</p>

<details>
<summary><b>🖼️ 4 more screens in large size</b></summary>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_6.svg" alt="Light mode"/><br/>
  <img width="100%" src="docs/telas/06_claro.png" alt="Light mode"/><br/>
  <sub><i>Light mode, chosen by each person with the sun/moon button</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_7.svg" alt="Reports"/><br/>
  <img width="100%" src="docs/telas/07_relatorios.png" alt="Reports"/><br/>
  <sub><i>Reports: indicators, recipe book and defects per supplier</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_8.svg" alt="Sheet photos"/><br/>
  <img width="100%" src="docs/telas/08_fotos_chapa.png" alt="Sheet photos"/><br/>
  <sub><i>Photos of the sheet on the table, with the ruler showing the camber (fictitious drawings)</i></sub>
</p>

<p align="center">
  <img width="100%" src="docs/img/ce_en_tela_9.svg" alt="How to adjust"/><br/>
  <img width="100%" src="docs/telas/09_guia.png" alt="How to adjust"/><br/>
  <sub><i>"How to adjust" quick guide: scale, cascade, defects and golden rules</i></sub>
</p>

</details>


<img width="100%" src="docs/img/ce_en_sec_7.svg" alt=""/>

## ⚙️ Features

- 📝 **Part record**: machine, steel class, standard, dimensions, supplier/heat, operator and date
- 🔁 **Attempt history**: J1/J2/J3 (-10 to +10), speed, defect, camber (mm), result
- 🧮 **Suggested recipe** with its origin shown, and a button to use it in the attempt
- 🚦 **Instant checks** (red = prevents saving · yellow = attention)
- 🔎 **List** with accent-insensitive search and a filter by machine
- ✍️ **Suggestions while typing** for standard, supplier and operator, a "looks like" warning and majority spelling: the same name never becomes two
- 🗑️ **Recycle bin** with restore · 💾 Automatic **daily backup** (30 days)
- 📖 **"How to adjust" guide** inside the program: scale, cascade, defect → what to do, golden rules
- 📷 **Photos of the sheet** on each record (copied into the daily backup)
- 📊 **Reports**: attempts until approval, book of approved recipes, defects per supplier
- 📤 **Export to Excel** (all attempts in one spreadsheet)
- 👥 **Network use without locking**: everyone edits; if two people save the same part, the program tells who saved and asks what to do
- 🌗 **Dark mode "Petróleo Noturno" and light mode "Petróleo em Cartões"**, chosen by each person
- 📱 **Operator mode** for the tablet: 3 touch steps, instant recipe, "To complete" record for PCP
- 📋 **Collection spreadsheet** that produced the initial history, with validations and baseline indicators
- 📅 Calendar on the date field · executable that opens quickly from the network folder

<img width="100%" src="docs/img/ce_en_sec_8.svg" alt=""/>

## 🧠 How the suggestion works

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart TD
    A[Machine + steel class + thickness] --> B{Is there an APPROVED sheet<br/>on the same machine and class,<br/>thickness ±0.25 mm?}
    B -- yes --> C[Prefers the same standard<br/>and then the most recent]
    C --> D[🟢 Learned recipe<br/>shows which part it came from]
    B -- no --> E[⚪ Theoretical recipe from the procedure<br/>with warning: NOT yet tested]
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
<summary><b>Checking rules</b></summary>

| Situation | Type |
|---|---|
| Required field empty | 🔴 prevents saving |
| Width/thickness above the machine maximum | 🔴 prevents saving |
| More than one "Approved (final)" attempt | 🔴 prevents saving |
| Sets outside the cascade (J1 ≤ J2 ≤ J3) | 🟡 warning |
| Penetration near the limit (-8 to -10) | 🟡 warning: reduce the speed first |
| Camber or twist (the rolls do not correct them) | 🟡 warning with the probable cause |
| No approved attempt | 🟡 stays "in progress" |

</details>

<img width="100%" src="docs/img/ce_en_sec_9.svg" alt=""/>

## 🏛️ Architecture

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
flowchart LR
    I[Interface<br/>PySide6] --> R[Rules<br/>validation + suggestion]
    I --> D[Data<br/>SQLite repository]
    D --> B[(Database in the<br/>network folder)]
    D --> K[backup/<br/>daily copy]
    L[Network launcher] -->|copies to the PC| I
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

The business rules do not know the screen: they are tested on their own. The database sits behind a
repository class, so it can be swapped in the future without touching the rest.

| Technology | Use in the project |
|---|---|
| Python 3.12+ | Program language |
| PySide6 (Qt) | Window with sidebar, tables, custom themes (dark and light Petróleo, light gradient) |
| SQLite | Single network database (traditional journal, no WAL) |
| pytest | Tests of the rules, the database and the window (invisible mode) |
| ruff | Automatic code review |
| PyInstaller | Executable for the network folder |
| Material Symbols | Icons (Apache 2.0 license) |
| Claude Code | AI-assisted development |

### 🗃️ Data model

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#1f6feb','primaryTextColor':'#ffffff','primaryBorderColor':'#ffffff','lineColor':'#d4a373','secondaryColor':'#8957e5','tertiaryColor':'#2ea043','fontSize':'15px','cScale0':'#1f6feb','cScale1':'#8957e5','cScale2':'#2ea043','cScale3':'#db2777','cScale4':'#0ea5a5','cScale5':'#f59e0b','cScale6':'#ef4444','cScale7':'#64748b','cScaleLabel0':'#fff','cScaleLabel1':'#fff','cScaleLabel2':'#fff','cScaleLabel3':'#fff','cScaleLabel4':'#fff','cScaleLabel5':'#fff','cScaleLabel6':'#fff','cScaleLabel7':'#fff'}}}%%
erDiagram
    REGISTROS ||--o{ TENTATIVAS : has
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
        text excluido_em "filled = Recycle bin"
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

<img width="100%" src="docs/img/ce_en_sec_10.svg" alt=""/>

## 🗺️ Roadmap

- [x] **Phase 1:** record, attempts, suggested recipe, checks, list, Recycle bin, backup
- [x] **Phase 2:** network use, light/dark mode, executable (the whole-program lock became a per-part warning in 0.7.0)
- [x] **Own visual identity:** palette and layout chosen among 4 proposals
- [x] **Phase 3:** reports (recipes per machine and material, defects per supplier) and Excel export
- [x] **Data collection:** standardized collection spreadsheet at the machines, building the program's history
- [x] **Operator mode:** touch screen for the tablet, in production use
- [ ] **Next steps:** standards library built from the collected yield strength and measurement of the "after" (attempts, adjustment time and scrap)

<details>
<summary><b>Previous prototype</b></summary>

The project started as an HTML page that stored the records in each computer's browser. It was
replaced by the desktop program (see
[ADR 0001](docs/decisoes/0001-programa-desktop-no-lugar-do-html.md)).

</details>

<img width="100%" src="docs/img/ce_en_sec_11.svg" alt=""/>

## 📁 Repository structure

```
src/parametros/
├── regras/      validation, recipe suggestion, reports and names (no screen)
├── dados/       SQLite database (version per part), photos and daily backup
├── interface/   window, style, themes and icons
└── lancador.py  opens quickly from the network folder
tests/           automated tests (fictitious data)
docs/            decisions (ADR) and screen photos
```

<img width="100%" src="docs/img/ce_en_sec_12.svg" alt=""/>

## 💼 Skills

Process data collection and standardization · modeling an industrial process as software rules · Python · desktop interface ·
network database · automated tests · AI-assisted development.

---

<div align="center">

**Every approved sheet makes the next one easier.**

</div>

<p align="center">
  <img width="100%" src="docs/img/ce_rodape.svg" alt=""/>
</p>
