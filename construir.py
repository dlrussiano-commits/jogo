import sys
from pathlib import Path

from PyInstaller.__main__ import run


def construir():
    raiz = Path(__file__).resolve().parent
    um_arquivo = "--um-arquivo" in sys.argv[1:]
    separador = ";" if sys.platform == "win32" else ":"
    argumentos = [
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name=JogoUFRPE",
        "--distpath",
        str(raiz / "dist"),
        "--workpath",
        str(raiz / "build" / "pyinstaller"),
        "--onedir" if not um_arquivo else "--onefile",
    ]
    for pasta in ("assets", "mapas", "dados"):
        origem = raiz / pasta
        argumentos.extend(["--add-data", f"{origem}{separador}{pasta}"])
    origem = raiz / "README.md"
    argumentos.extend(["--add-data", f"{origem}{separador}."])
    icone = raiz / "assets" / "icone.ico"
    if not icone.is_file():
        icone = raiz / "assets" / "icone.png"
    if icone.is_file():
        argumentos.extend(["--icon", str(icone)])
    argumentos.append(str(raiz / "main.py"))
    run(argumentos)


if __name__ == "__main__":
    construir()
