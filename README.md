# 📶 UFPI Network Auto-Auth

Script em Python para autenticação rápida e automatizada na rede Wi-Fi/Portal Cativo da **UFPI (Universidade Federal do Piauí)**.

Com este script, você não precisa abrir o navegador toda vez que se conectar à rede da universidade. Além disso, o script emite notificações nativas no sistema informando se o login foi bem-sucedido ou se houve falha.

---

## 📋 Pré-requisitos (Linux)

Antes de começar, certifique-se de ter os seguintes pacotes instalados no seu sistema:

- **Python 3** (com suporte a venv)
- **Git**
- **libnotify-bin** (para envio de notificações nativas via `notify-send`)

Em distribuições baseadas em Debian/Ubuntu:
```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip git libnotify-bin -y
```

Em distribuições baseadas em Arch Linux:
```bash
sudo pacman -S python python-pip git libnotify
```

Em distribuições baseadas em Fedora:
```bash
sudo dnf install python3 python3-pip git libnotify
```

---

## 🚀 Instalação e Configuração

### 1. Clonar o Repositório

Escolha uma pasta de sua preferência (por exemplo, dentro da sua `home` ou `Documentos`) e clone o repositório:

```bash
cd ~
git clone https://github.com/gabreudev/auth.git
cd auth
```

### 2. Criar o Ambiente Virtual (`venv`) e Instalar Dependências

Crie um ambiente virtual para isolar as dependências e instale as bibliotecas necessárias:

```bash
# Cria o ambiente virtual na pasta 'venv'
python3 -m venv venv

# Ativa o ambiente e instala as dependências
source venv/bin/activate
pip install requests plyer
```

> 💡 **Por que usar venv?** Apontando diretamente para o executável `venv/bin/python`, o script executa sem conflito com o Python do sistema e sem exigir ativação manual em atalhos.

### 3. Configurar suas Credenciais

Abra o arquivo [`authufpi.py`](file:///home/gabriel/Documentos/frescagens/auth/authufpi.py) em seu editor de texto favorito (ex: `nano`, `vim`, VS Code):

```bash
nano authufpi.py
```

Substitua os campos `[SIGAA_USER]` e `[PASSWORD]` pelos seus dados de acesso:

```python
payload = {
    "buttonClicked": "0",
    "redirect_url": "",
    "err_flag": "0",
    "inputStr": "",
    "escapeUser": "",
    "preauthid": "",
    "user": "seu_usuario_aqui",
    "passwd": "sua_senha_aqui",
    "ok": "Login"
}
```

> **Nota:** Se você estuda em outro campus da UFPI que utiliza uma URL diferente, altere a variável `url` no topo do script para o endereço correspondente ao seu campus.

### 4. Testar a Execução

Conecte-se ao Wi-Fi da UFPI e execute o script usando o Python do ambiente virtual:

```bash
./venv/bin/python authufpi.py
```

Se tudo estiver correto, uma notificação de sucesso aparecerá no canto da tela! 🎉

---

## ⌨️ Configurando Atalhos no Linux

Para facilitar o uso diário, configure um atalho apontando diretamente para o interpretador da **venv**.

---

### Opção 1: Atalho de Teclado (Recomendado)

Você pode criar uma combinação de teclas (como `Alt + L`) para autenticar instantaneamente.

#### No GNOME (Ubuntu, Fedora, etc.):
1. Abra as **Configurações** do sistema.
2. Vá em **Teclado** > **Atalhos de Teclado** > **Exibir e personalizar atalhos**.
3. Role até o final e clique em **Atalhos personalizados (+)**.
4. Preencha os campos:
   - **Nome:** `Login Wi-Fi UFPI`
   - **Comando:** `/home/SEU_USUARIO/auth/venv/bin/python /home/SEU_USUARIO/auth/authufpi.py`  
     *(Substitua `/home/SEU_USUARIO/auth` pelo caminho completo da pasta do projeto)*
   - **Atalho:** Defina a combinação de teclas desejada (ex: `Alt + L`).
5. Clique em **Adicionar**.

#### No KDE Plasma:
1. Abra as **Configurações do Sistema** > **Atalhos** > **Atalhos Personalizados**.
2. Clique em **Editar** > **Novo** > **Atalho Global** > **Comando/URL**.
3. Na aba **Gatilho**, escolha a tecla de atalho.
4. Na aba **Ação**, insira: `/home/SEU_USUARIO/auth/venv/bin/python /home/SEU_USUARIO/auth/authufpi.py`.
5. Clique em **Aplicar**.

---

### Opção 2: Criar um Atalho no Menu de Aplicativos (`.desktop`)

Se preferir abrir pelo menu de aplicativos ou fixar na barra de tarefas (Dock):

1. Crie o arquivo `.desktop` no diretório de aplicações do usuário:
   ```bash
   nano ~/.local/share/applications/auth-ufpi.desktop
   ```

2. Cole o conteúdo abaixo (ajuste os caminhos para o seu usuário):
   ```ini
   [Desktop Entry]
   Version=1.0
   Type=Application
   Name=Login Wi-Fi UFPI
   Comment=Autenticação automática na rede da UFPI
   Exec=/home/SEU_USUARIO/auth/venv/bin/python /home/SEU_USUARIO/auth/authufpi.py
   Icon=network-wireless
   Terminal=false
   Categories=Network;Utility;
   ```
   > ⚠️ Substitua `/home/SEU_USUARIO/auth` pelo caminho absoluto no seu sistema.

3. Dê permissão de execução:
   ```bash
   chmod +x ~/.local/share/applications/auth-ufpi.desktop
   ```

Agora basta pesquisar por **"Login Wi-Fi UFPI"** no menu do seu sistema!

---

### Opção 3: Criar um Alias no Terminal

Se você usa a linha de comando, adicione um comando simplificado que já chama o Python da venv:

1. Abra o arquivo de configuração do seu shell (`~/.bashrc` ou `~/.zshrc`):
   ```bash
   echo "alias ufpi-auth='~/auth/venv/bin/python ~/auth/authufpi.py'" >> ~/.bashrc
   source ~/.bashrc
   ```

2. Agora você pode autenticar de qualquer lugar digitando apenas:
   ```bash
   ufpi-auth
   ```

---

### 💡 Bônus: Autenticação Automática ao Conectar no Wi-Fi

Se você utiliza o **NetworkManager** no Linux, pode fazer com que o script seja disparado automaticamente assim que você se conectar à rede da UFPI:

1. Crie um script em `/etc/NetworkManager/dispatcher.d/99-ufpi-auth.sh`:
   ```bash
   sudo nano /etc/NetworkManager/dispatcher.d/99-ufpi-auth.sh
   ```

2. Adicione o seguinte conteúdo:
   ```bash
   #!/bin/bash
   INTERFACE=$1
   ACTION=$2

   # Substitua "NOME_DO_WIFI_UFPI" pelo SSID da rede (ex: "UFPI_WIFI" ou "UFPI-Alunos")
   # Substitua "seu_usuario" pelo seu usuário local no Linux
   if [ "$ACTION" = "up" ]; then
       ESSID=$(nmcli -t -f active,ssid dev wifi | grep '^yes' | cut -d: -f2)
       if [ "$ESSID" = "NOME_DO_WIFI_UFPI" ]; then
           su seu_usuario -c "/home/seu_usuario/auth/venv/bin/python /home/seu_usuario/auth/authufpi.py"
       fi
   fi
   ```

3. Torne o script executável:
   ```bash
   sudo chmod +x /etc/NetworkManager/dispatcher.d/99-ufpi-auth.sh
   ```

---

## 📄 Licença

Este projeto é distribuído sob a licença MIT. Sinta-se livre para utilizar, modificar e contribuir!
