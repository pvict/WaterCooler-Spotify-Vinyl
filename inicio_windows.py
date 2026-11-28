"""Registro de inicialização do Turing Vinyl para a conta do Windows."""
from pathlib import Path
import subprocess
import sys

try:
    import winreg
except ImportError:
    winreg = None


ARG_INICIO_WINDOWS = "--inicio-windows"
CHAVE_RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"
NOME_ENTRADA = "Turing Vinyl"


def inicio_windows_ativo():
    if winreg is None:
        return False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE_RUN) as chave:
            comando, _tipo = winreg.QueryValueEx(chave, NOME_ENTRADA)
    except FileNotFoundError:
        return False
    return bool(comando)


def configurar_inicio_windows(ativar):
    if winreg is None:
        raise OSError("A inicialização automática requer Windows.")
    if ativar:
        python = Path(sys.executable)
        pythonw = python.with_name("pythonw.exe")
        if pythonw.is_file():
            python = pythonw
        launcher = Path(__file__).with_name("iniciar_interface.pyw").resolve()
        comando = subprocess.list2cmdline([str(python), str(launcher), ARG_INICIO_WINDOWS])
        if len(comando) > 260:
            raise OSError("O caminho do aplicativo é longo demais para a inicialização do Windows.")
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, CHAVE_RUN, access=winreg.KEY_SET_VALUE) as chave:
            winreg.SetValueEx(chave, NOME_ENTRADA, 0, winreg.REG_SZ, comando)
    else:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, CHAVE_RUN, access=winreg.KEY_SET_VALUE) as chave:
                winreg.DeleteValue(chave, NOME_ENTRADA)
        except FileNotFoundError:
            pass
