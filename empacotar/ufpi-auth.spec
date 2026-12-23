# Gera o programa com o Python embutido. Uso: pyinstaller empacotar/ufpi-auth.spec
# Windows: pasta dist/ufpi-auth, que o instalador.nsi transforma em instalador.
# Linux: arquivo único dist/ufpi-auth.
import os
import sys

WINDOWS = sys.platform == "win32"

a = Analysis(
    [os.path.join(SPECPATH, "..", "authufpi.py")],
    hiddenimports=["plyer.platforms.win.notification"] if WINDOWS else [],
)
pyz = PYZ(a.pure)

if WINDOWS:
    icone = os.path.join(SPECPATH, "icone.ico")
    opcoes = dict(exclude_binaries=True, icon=icone, upx=False)
    # O do atalho não abre a janela preta; o outro é para usar no terminal.
    atalho = EXE(pyz, a.scripts, name="Login Wi-Fi UFPI", console=False, **opcoes)
    terminal = EXE(pyz, a.scripts, name="ufpi-auth", console=True, **opcoes)
    COLLECT(atalho, terminal, a.binaries, a.datas, name="ufpi-auth", upx=False)
else:
    EXE(pyz, a.scripts, a.binaries, a.datas, name="ufpi-auth", console=True, upx=False)
