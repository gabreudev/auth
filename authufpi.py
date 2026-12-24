"""Login automático no portal da rede da UFPI. Ajuda: ufpi-auth --help"""
import argparse
import getpass
import json
import os
import platform
import subprocess
import sys
import time

import keyring
import keyring.errors
import requests

__version__ = "1.0.0"

SISTEMA = platform.system()
PORTAL_PADRAO = "https://login.picos.ufpi.br:6082/php/uid.php?vsys=1&rule=0"

# Página que o Windows usa para saber se há internet. Atrás do portal, a
# resposta é outra (redirecionamento ou a tela de login).
URL_TESTE = "http://www.msftconnecttest.com/connecttest.txt"
TEXTO_TESTE = "Microsoft Connect Test"

COFRE = ("ufpi-auth", "conta")
# Só para Linux sem cofre de senhas (GNOME Keyring, KWallet etc.).
ARQUIVO_RESERVA = os.path.join(
    os.path.expanduser("~"), ".config", "ufpi-auth", "conta.json"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Content-Type": "application/x-www-form-urlencoded",
}


def ambiente_do_sistema():
    """Sem as bibliotecas embutidas no programa empacotado, que quebram o notify-send."""
    ambiente = dict(os.environ)
    if getattr(sys, "frozen", False):
        ambiente.pop("LD_LIBRARY_PATH", None)
        if "LD_LIBRARY_PATH_ORIG" in ambiente:
            ambiente["LD_LIBRARY_PATH"] = ambiente["LD_LIBRARY_PATH_ORIG"]
    return ambiente


def avisar(mensagem):
    """Mostra a mensagem no terminal, se houver, e numa notificação."""
    if sys.stdout:
        print(mensagem)
    try:
        if SISTEMA == "Windows":
            from plyer import notification

            notification.notify(
                title="Wi-Fi UFPI", message=mensagem, app_name="Login UFPI", timeout=5
            )
        else:
            subprocess.run(
                ["notify-send", "-i", "network-wireless", "Wi-Fi UFPI", mensagem],
                env=ambiente_do_sistema(),
                stderr=subprocess.DEVNULL,
                timeout=5,
            )
    except Exception:
        pass  # Sem notificação, o login não pode parar por isso.


# --- Conta salva: {"usuario", "senha", "portal"} ---------------------------


def ler_conta():
    texto = None
    try:
        texto = keyring.get_password(*COFRE)
    except keyring.errors.KeyringError:
        pass
    try:
        if texto is None:
            with open(ARQUIVO_RESERVA, encoding="utf-8") as arquivo:
                texto = arquivo.read()
        conta = json.loads(texto)
        return conta if conta["usuario"] and conta["senha"] else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def apagar_conta():
    try:
        keyring.delete_password(*COFRE)
    except keyring.errors.KeyringError:
        pass
    try:
        os.remove(ARQUIVO_RESERVA)
    except FileNotFoundError:
        pass


def salvar_conta(conta):
    texto = json.dumps(conta)
    apagar_conta()
    try:
        keyring.set_password(*COFRE, texto)
        return
    except keyring.errors.KeyringError:
        if SISTEMA == "Windows":
            raise
    os.makedirs(os.path.dirname(ARQUIVO_RESERVA), mode=0o700, exist_ok=True)
    descritor = os.open(ARQUIVO_RESERVA, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)
    print(
        "Aviso: este sistema não tem cofre de senhas. A senha ficou sem criptografia em "
        f"{ARQUIVO_RESERVA}, que só o seu usuário pode ler."
    )


# --- Perguntar usuário e senha ---------------------------------------------


def perguntar_no_terminal(usuario_atual, aviso):
    if aviso:
        print(aviso)
    dica = f" [{usuario_atual}]" if usuario_atual else ""
    try:
        usuario = input(f"Usuário do SIGAA{dica}: ").strip() or usuario_atual
        senha = getpass.getpass("Senha (não aparece enquanto você digita): ")
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return (usuario, senha) if usuario and senha else None


def perguntar_na_janela(usuario_atual, aviso):
    try:
        return _abrir_janela(usuario_atual, aviso)
    except Exception as erro:  # Sem tkinter, sem tela ou sem fontes.
        if sys.stderr:
            print(f"Não deu para abrir a janela: {erro}", file=sys.stderr)
        return None


def _abrir_janela(usuario_atual, aviso):
    import tkinter as tk

    janela = tk.Tk()
    resposta = []
    janela.title("Login Wi-Fi UFPI")
    janela.resizable(False, False)
    janela.attributes("-topmost", True)
    quadro = tk.Frame(janela, padx=20, pady=16)
    quadro.pack()
    if aviso:
        tk.Label(quadro, text=aviso, fg="#b00020", wraplength=280, justify="left").pack(
            anchor="w", pady=(0, 10)
        )
    tk.Label(quadro, text="Usuário do SIGAA").pack(anchor="w")
    campo_usuario = tk.Entry(quadro, width=38)
    campo_usuario.insert(0, usuario_atual)
    campo_usuario.pack(pady=(0, 10))
    tk.Label(quadro, text="Senha").pack(anchor="w")
    campo_senha = tk.Entry(quadro, width=38, show="•")
    campo_senha.pack(pady=(0, 14))

    def salvar(_evento=None):
        usuario, senha = campo_usuario.get().strip(), campo_senha.get()
        if usuario and senha:
            resposta.append((usuario, senha))
            janela.destroy()

    tk.Button(quadro, text="Salvar", width=12, command=salvar).pack(anchor="e")
    janela.bind("<Return>", salvar)
    janela.bind("<Escape>", lambda _evento: janela.destroy())
    (campo_senha if usuario_atual else campo_usuario).focus_force()
    janela.mainloop()
    return resposta[0] if resposta else None


def configurar(portal=None, aviso=""):
    """Pergunta, salva e devolve a conta. Devolve None se a pessoa cancelar."""
    atual = ler_conta() or {}
    no_terminal = sys.stdin is not None and sys.stdin.isatty()
    perguntar = perguntar_no_terminal if no_terminal else perguntar_na_janela
    resposta = perguntar(atual.get("usuario", ""), aviso)
    if not resposta:
        return None
    conta = {
        "usuario": resposta[0],
        "senha": resposta[1],
        "portal": portal or atual.get("portal") or PORTAL_PADRAO,
    }
    salvar_conta(conta)
    return conta


# --- Login -----------------------------------------------------------------


def internet_liberada(tentativas=3):
    for tentativa in range(tentativas):
        if tentativa:
            time.sleep(1)
        try:
            resposta = requests.get(URL_TESTE, timeout=3, allow_redirects=False)
            if resposta.status_code == 200 and resposta.text.strip() == TEXTO_TESTE:
                return True
        except requests.exceptions.RequestException:
            pass
    return False


def enviar_login(conta):
    dados = {
        "buttonClicked": "0",
        "redirect_url": "",
        "err_flag": "0",
        "inputStr": "",
        "escapeUser": "",
        "preauthid": "",
        "user": conta["usuario"],
        "passwd": conta["senha"],
        "ok": "Login",
    }
    portal = conta.get("portal") or PORTAL_PADRAO
    # O certificado é conferido antes de a senha sair: rede falsa não a recebe.
    return requests.post(portal, data=dados, headers=HEADERS, timeout=10)


def portal_aceitou(resposta):
    if "User Authenticated" in resposta.text:
        return True
    if 'id="login_form"' in resposta.text:  # Recusou e mostrou o login de novo.
        return False
    return internet_liberada()


def conectar():
    conta = ler_conta() or configurar()
    if not conta:
        avisar("Falta seu usuário e senha. No terminal, rode: ufpi-auth --configurar")
        return 1

    while True:
        try:
            resposta = enviar_login(conta)
        except requests.exceptions.SSLError:
            avisar("O portal não provou ser da UFPI, então sua senha não foi enviada.")
            return 1
        except requests.exceptions.RequestException:
            avisar("O portal da UFPI não respondeu. Você está no Wi-Fi da UFPI?")
            return 1
        if resposta.status_code != 200:
            avisar(f"Erro no login (Status {resposta.status_code})")
            return 1
        if portal_aceitou(resposta):
            avisar("Login realizado com sucesso! 📶")
            return 0
        aviso = "O portal não liberou o acesso. Confira usuário e senha."
        conta = configurar(aviso=aviso)
        if not conta:
            avisar(aviso)
            return 1


def endereco_https(texto):
    if not texto.startswith("https://"):
        raise argparse.ArgumentTypeError("o endereço precisa começar com https://")
    return texto


def main():
    if sys.stdout:
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(
        prog="ufpi-auth",
        description="Faz login na rede da UFPI. Sem opções, conecta com a conta salva.",
    )
    parser.add_argument(
        "-c", "--configurar", action="store_true", help="cadastra ou troca usuário e senha"
    )
    parser.add_argument(
        "--portal",
        type=endereco_https,
        metavar="URL",
        help="usa o portal de outro campus (o padrão é Picos) e pede a conta",
    )
    parser.add_argument("--apagar", action="store_true", help="apaga a conta salva")
    parser.add_argument("--version", action="version", version=__version__)
    opcoes = parser.parse_args()

    if opcoes.apagar:
        apagar_conta()
        print("Conta apagada deste computador.")
        return 0
    if opcoes.configurar or opcoes.portal:
        if not configurar(portal=opcoes.portal):
            print("Nada foi alterado.")
            return 1
        if sys.stdout:
            print("Conta salva. Para conectar: ufpi-auth")
        else:
            avisar("Conta salva. Use o atalho Login Wi-Fi UFPI para conectar.")
        return 0
    return conectar()


if __name__ == "__main__":
    sys.exit(main())
