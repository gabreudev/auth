#!/bin/sh
# Instala o ufpi-auth no Linux, sem precisar de Python nem de sudo.
# Uso: curl -fsSL https://raw.githubusercontent.com/gabreudev/auth/master/instalar-linux.sh | sh
# Com o programa já baixado: sh instalar-linux.sh ./ufpi-auth-linux-x86_64
set -e

url="https://github.com/gabreudev/auth/releases/latest/download/ufpi-auth-linux-x86_64"
bin="$HOME/.local/bin"
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"

if [ "$(uname -m)" != "x86_64" ]; then
    echo "O programa pronto é só para computadores x86_64. Veja no README como rodar pelo código." >&2
    exit 1
fi

mkdir -p "$bin" "$apps"
novo="$bin/.ufpi-auth.novo"
trap 'rm -f "$novo"' EXIT
if [ -n "${1:-}" ]; then
    cp "$1" "$novo"
elif command -v curl >/dev/null; then
    echo "Baixando..."
    curl -fsSL "$url" -o "$novo"
else
    echo "Baixando..."
    wget -qO "$novo" "$url"
fi
chmod 755 "$novo"
mv "$novo" "$bin/ufpi-auth"

cat > "$apps/ufpi-auth.desktop" <<FIM
[Desktop Entry]
Version=1.0
Type=Application
Name=Login Wi-Fi UFPI
Comment=Autenticação na rede da UFPI
Exec="$bin/ufpi-auth"
Icon=network-wireless
Terminal=false
Categories=Network;
FIM

echo "Pronto: \"Login Wi-Fi UFPI\" está no menu de aplicativos."
echo "Comando para atalho de teclado: $bin/ufpi-auth"
case ":$PATH:" in
    *":$bin:"*) ;;
    *) echo "Para usar o comando ufpi-auth no terminal, saia da sessão e entre de novo." ;;
esac

# Com "curl | sh" a entrada é o próprio script; as perguntas vêm do terminal.
if (: </dev/tty) 2>/dev/null; then
    echo
    "$bin/ufpi-auth" --configurar </dev/tty || true
fi
