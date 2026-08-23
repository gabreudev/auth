import os
import platform
import requests

try:
    from plyer import notification
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False

def enviar_notificacao(titulo, mensagem):
    sistema = platform.system()
    
    if sistema == "Windows" and HAS_PLYER:
        notification.notify(
            title=titulo,
            message=mensagem,
            app_name="Login UFPI",
            timeout=5
        )
    elif sistema == "Linux":
        os.system(f'notify-send "{titulo}" "{mensagem}" -i network-wireless')

url = "https://login.picos.ufpi.br:6082/php/uid.php?vsys=1&rule=0"

payload = {
    "buttonClicked": "0",
    "redirect_url": "",
    "err_flag": "0",
    "inputStr": "",
    "escapeUser": "",
    "preauthid": "",
    "user": "[SIGAA_USER]",
    "passwd": "[PASSWORD]",
    "ok": "Login"
}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Content-Type": "application/x-www-form-urlencoded"
}

try:
    response = requests.post(url, data=payload, headers=headers, verify=False, timeout=5)
    
    if response.status_code == 200:
        enviar_notificacao("Wi-Fi UFPI", "Login realizado com sucesso! 📶")
    else:
        enviar_notificacao("Wi-Fi UFPI", f"Erro no login (Status {response.status_code})")

except requests.exceptions.RequestException:
    enviar_notificacao("Wi-Fi UFPI", "Falha de conexão com o servidor!")