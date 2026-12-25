#!/usr/bin/env bash
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
binary="$root/dist/screenshot-saver"
icon="$root/src/assets/images/ico.png"

if [[ ! -f "$binary" || ! -f "$icon" ]]; then
    printf 'Erro: executável ou ícone não encontrado. Gere o build antes de instalar.\n' >&2
    exit 1
fi

data_home="${XDG_DATA_HOME:-$HOME/.local/share}"
if [[ "$data_home" != /* || "$data_home" == *$'\n'* || "$data_home" == *$'\r'* ]]; then
    printf 'Erro: XDG_DATA_HOME deve ser um caminho absoluto sem quebras de linha.\n' >&2
    exit 1
fi

app_dir="$data_home/screenshot-saver"
desktop_dir="$data_home/applications"
installed_binary="$app_dir/screenshot-saver"
installed_icon="$app_dir/ico.png"
installed_desktop="$desktop_dir/screenshot-saver.desktop"
mkdir -p -- "$app_dir" "$desktop_dir"
install -m 755 -- "$binary" "$installed_binary"
install -m 644 -- "$icon" "$installed_icon"

# Desktop entry values and the quoted Exec argument each require escaping.
exec_path="${installed_binary//\\/\\\\\\\\}"
exec_path="${exec_path//\"/\\\\\"}"
exec_path="${exec_path//\$/\\\\\$}"
exec_path="${exec_path//\`/\\\\\`}"
exec_path="${exec_path//%/%%}"
icon_path="${installed_icon//\\/\\\\}"
desktop_file="$(mktemp "$desktop_dir/.screenshot-saver.XXXXXX")"
trap 'rm -f -- "$desktop_file"' EXIT
# O env permite que o GLib aceite % no caminho do executável.
printf '%s\n' \
    '[Desktop Entry]' \
    'Type=Application' \
    'Name=Screenshot Saver' \
    'Comment=Capturar uma área da tela' \
    "Exec=/usr/bin/env \"$exec_path\"" \
    "Icon=$icon_path" \
    'Terminal=false' \
    'Categories=Graphics;' > "$desktop_file"
chmod 644 "$desktop_file"
mv -f -- "$desktop_file" "$installed_desktop"
printf '\nScreenshot Saver instalado com sucesso.\n'
printf 'Executável: %s\n' "$installed_binary"
printf 'Atalho no menu: %s\n' "$installed_desktop"
printf 'Ícone: %s\n' "$installed_icon"
