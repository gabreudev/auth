# 📶 UFPI Network Auto-Auth

Faz o login na rede Wi-Fi da **UFPI (Universidade Federal do Piauí)** com um clique, sem abrir o navegador. Funciona no Windows e no Linux.

Na primeira vez ele pede seu usuário e senha do SIGAA e guarda no seu computador. Depois é só usar o atalho. Não precisa mexer em código.

> Projeto independente, feito por estudante. Não é um sistema oficial da UFPI.

## 🚀 Instalação

Não precisa instalar Python nem mais nada. Instale **com internet** (em casa ou no 4G), antes de precisar do login. Funciona no Windows 10 e 11 e em Linux de 64 bits (x86_64).

### 🪟 Windows

1. Baixe o **[Instalar-Login-WiFi-UFPI.exe](https://github.com/gabreudev/auth/releases/latest/download/Instalar-Login-WiFi-UFPI.exe)** e abra.
2. No final, deixe marcado **Cadastrar meu usuário e senha agora** e clique em **Concluir**.
3. Digite seu usuário e senha do SIGAA e clique em **Salvar**.

Para conectar, abra **Login Wi-Fi UFPI** na Área de Trabalho ou aperte `Ctrl + Alt + L`.

> O Windows pode mostrar "O Windows protegeu o computador", porque o instalador não tem assinatura digital paga. Se você baixou pelo link acima, clique em **Mais informações > Executar assim mesmo**.
>
> Se aparecer que o **Controle Inteligente de Aplicativos** bloqueou, não há esse botão. Espere alguns minutos e tente de novo. Se continuar, não desligue essa proteção por causa deste programa: use a [página de login rápido](https://gabreudev.github.io/auth-ufpi-page/), que funciona no navegador.

### 🐧 Linux

Rode no terminal e digite seu usuário e senha:

```bash
curl -fsSL https://raw.githubusercontent.com/gabreudev/auth/master/instalar-linux.sh | sh
```

Para conectar, abra **Login Wi-Fi UFPI** no menu de aplicativos ou rode `ufpi-auth`.

Para usar uma tecla de atalho, abra as configurações de teclado do seu sistema, crie um atalho personalizado e use o comando que o instalador mostrou (`/home/SEU_USUARIO/.local/bin/ufpi-auth`).

### 🔄 Atualizar

Instale de novo por cima. A conta salva continua lá.

## ⚙️ Configuração

A única coisa para configurar é a sua conta: o **mesmo usuário e senha do SIGAA** que você digita na tela de login do Wi-Fi. O instalador já pede. Se você pulou essa parte, o programa pergunta na primeira vez que abrir.

### Conferir se deu certo

Conecte no Wi-Fi da UFPI e abra **Login Wi-Fi UFPI**. Deve aparecer a notificação "Login realizado com sucesso!". Fora da UFPI, o normal é aparecer "O portal da UFPI não respondeu".

### Trocar usuário ou senha

Mudou a senha do SIGAA? Troque aqui também:

- **Windows:** abra **Trocar usuário e senha da UFPI** no Menu Iniciar.
- **Linux:** rode `ufpi-auth --configurar`.

O usuário atual já vem preenchido. Para mantê-lo, digite só a senha nova.

### Usar em outro campus

O programa vem pronto para o campus de **Picos (CSHNB)**. Em outro campus, abra a tela de login do Wi-Fi no navegador, copie o endereço dela e rode, com o endereço entre aspas:

```bash
# Linux
ufpi-auth --portal "https://endereco-do-portal-do-seu-campus"
```

```powershell
# Windows (PowerShell)
& "$env:LOCALAPPDATA\Programs\ufpi-auth\ufpi-auth.exe" --portal "https://endereco-do-portal-do-seu-campus"
```

Ele pede a conta e guarda o endereço. Só funciona se o portal do campus for do mesmo tipo do de Picos. Testou em outro campus? Conte numa [issue](https://github.com/gabreudev/auth/issues).

## ⌨️ Comandos

| Comando | O que faz |
| --- | --- |
| `ufpi-auth` | Conecta com a conta salva |
| `ufpi-auth --configurar` | Cadastra ou troca usuário e senha |
| `ufpi-auth --portal "URL"` | Usa o portal de outro campus e pede a conta |
| `ufpi-auth --apagar` | Apaga a conta salva |
| `ufpi-auth --help` | Mostra a ajuda |

No Windows, troque `ufpi-auth` por `& "$env:LOCALAPPDATA\Programs\ufpi-auth\ufpi-auth.exe"` no PowerShell.

### Conectar sozinho ao entrar no Wi-Fi (Linux com NetworkManager)

Crie `/etc/NetworkManager/dispatcher.d/99-ufpi-auth.sh` com o conteúdo abaixo, trocando os valores de `USUARIO` e `WIFI`:

```bash
#!/bin/bash
USUARIO="seu_usuario_no_linux"
WIFI="nome_do_wifi_da_ufpi"

if [ "$2" = "up" ] && [ "$CONNECTION_ID" = "$WIFI" ]; then
    CASA=$(getent passwd "$USUARIO" | cut -d: -f6)
    runuser -u "$USUARIO" -- env HOME="$CASA" \
        DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u "$USUARIO")/bus" \
        "$CASA/.local/bin/ufpi-auth"
fi
```

Depois rode `sudo chmod 755 /etc/NetworkManager/dispatcher.d/99-ufpi-auth.sh`.

## 🔒 Sua senha

- Fica só no seu computador, no cofre de senhas do sistema: o Gerenciador de Credenciais no Windows e o do seu ambiente no Linux, como o GNOME Keyring.
- Em Linux sem cofre, fica em `~/.config/ufpi-auth/conta.json`, sem criptografia, num arquivo que só o seu usuário pode ler. O programa avisa quando isso acontece.
- É enviada apenas ao portal da UFPI. O programa confere o certificado do portal antes de enviar: se for uma rede falsa com o mesmo nome, a senha não sai do seu computador.

## 🩺 Problemas comuns

- **"O portal da UFPI não respondeu"**: você não está no Wi-Fi da UFPI ou seu campus usa outro portal.
- **"O portal não liberou o acesso"**: quase sempre é usuário ou senha errados. O programa pergunta de novo na hora.
- **"O portal não provou ser da UFPI"**: o certificado não confere. Veja se a data e a hora do computador estão certas; se estiverem, desconfie dessa rede e não digite sua senha nela.
- **"Falta seu usuário e senha"**: a conta ainda não foi cadastrada. Veja a seção Configuração, acima.
- **`ufpi-auth: comando não encontrado` no Linux**: saia da sessão e entre de novo, ou use `~/.local/bin/ufpi-auth`.

## 🗑️ Desinstalar

- **Windows:** Configurações > Aplicativos > **Login Wi-Fi UFPI** > Desinstalar. A conta salva também é apagada.
- **Linux:** `ufpi-auth --apagar && rm ~/.local/bin/ufpi-auth ~/.local/share/applications/ufpi-auth.desktop`

## 🛠️ Para quem quer mexer no código

```bash
git clone https://github.com/gabreudev/auth.git
cd auth
python -m venv venv
venv/bin/pip install -r requirements.txt    # no Windows: venv\Scripts\pip
venv/bin/python authufpi.py --help          # no Windows: venv\Scripts\python
```

O GitHub Actions gera os instaladores em cada pull request. Para publicar uma versão, mude `__version__` em `authufpi.py` e suba a tag igual (`v1.0.1` para a versão `1.0.1`): os arquivos aparecem sozinhos em [Releases](https://github.com/gabreudev/auth/releases).

## 📄 Licença

[MIT](LICENSE). Use, modifique e contribua à vontade.
