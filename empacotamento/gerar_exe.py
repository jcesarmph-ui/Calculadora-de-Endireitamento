"""Gera o pacote do programa (PyInstaller) em dist/Calculadora de Parâmetros/.

O que vai para a pasta da rede (ver parametros/lancador.py):
    Calculadora de Parâmetros.exe   ← lançador: copia o programa para o PC e o abre
    _internal\                      ← do lançador
    programa\                       ← o programa (PySide6) + versao.txt
A pasta dados\ (banco e backups) fica ao lado; o lançador oculta as pastas. Logo e ícone vão
dentro do programa (interface/recursos.py). Nada disso vai para o GitHub (dist/ no .gitignore).
"""

import datetime
import shutil
import sys
from pathlib import Path

import PyInstaller.__main__

PROJETO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJETO / "src"))
from parametros import __version__  # noqa: E402

NOME = "Calculadora de Parâmetros"
ICONE = PROJETO / "dados" / "icone_mg.ico"  # símbolo da MG (fora do Git, como o logo)
TRABALHO = PROJETO / "dist" / "_gerando"
PACOTE = PROJETO / "dist" / NOME
SEM_USO = ["pytest", "tkinter", "PySide6.QtQuick", "PySide6.QtQml", "PySide6.QtPdf",
           "PySide6.QtNetwork"]
SOBRAS_QT = ["opengl32sw.dll", "translations"]


def gerar(script: Path, saida: Path, excluir: list[str], recursos: list[str]) -> Path:
    argumentos = [str(script), "--name", NOME, "--onedir", "--windowed", "--icon", str(ICONE),
                  "--paths", str(PROJETO / "src"), "--distpath", str(saida),
                  "--workpath", str(TRABALHO / "build"), "--specpath", str(TRABALHO / "build"),
                  "--noconfirm", "--clean"]
    for modulo in excluir:
        argumentos += ["--exclude-module", modulo]
    for arquivo in recursos:
        argumentos += ["--add-data", f"{PROJETO / 'dados' / arquivo};recursos"]
    # Ícones do Google (Material Symbols) com a licença Apache 2.0, que precisa ir junto.
    icones = PROJETO / "src" / "parametros" / "interface" / "icones"
    argumentos += ["--add-data", f"{icones};parametros/interface/icones"]
    PyInstaller.__main__.run(argumentos)
    return saida / NOME


def main() -> int:
    if not ICONE.is_file():
        print(f"Falta o ícone: {ICONE}")
        return 1
    shutil.rmtree(TRABALHO, ignore_errors=True)
    programa = gerar(PROJETO / "src" / "parametros" / "__main__.py", TRABALHO / "programa",
                     SEM_USO, ["logo_mg.png", "icone_mg.png"])
    for sobra in SOBRAS_QT:
        caminho = programa / "_internal" / "PySide6" / sobra
        if caminho.is_dir():
            shutil.rmtree(caminho)
        elif caminho.is_file():
            caminho.unlink()
    versao = f"{__version__}_{datetime.datetime.now():%Y%m%d-%H%M%S}"
    (programa / "versao.txt").write_text(versao, encoding="utf-8")
    # O lançador não usa PySide6: fica pequeno para abrir rápido da rede.
    lancador = gerar(PROJETO / "src" / "parametros" / "lancador.py", TRABALHO / "lancador",
                     ["PySide6", "pytest"], [])
    shutil.rmtree(PACOTE, ignore_errors=True)
    shutil.copytree(lancador, PACOTE)
    shutil.copytree(programa, PACOTE / "programa")
    shutil.rmtree(TRABALHO, ignore_errors=True)
    # Tablet ao lado da máquina: abre direto na tela de toque. Usa o caminho do próprio arquivo
    # (%~dp0), então funciona em qualquer pasta; no tablet, basta um atalho para este arquivo.
    (PACOTE / f"{NOME} - Modo operador.cmd").write_text(
        # Só letras sem acento (o cmd lê o arquivo com outra tabela e erraria o "â") e abre o
        # .exe que estiver na pasta, então continua valendo se o .exe for renomeado.
        '@for %%f in ("%~dp0*.exe") do @start "" "%%f" --operador & exit /b' + chr(13) + chr(10),
        encoding="ascii", newline="")
    print(f"\nGerado: {PACOTE}\n  versão {versao}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
