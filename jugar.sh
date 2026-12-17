#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
proton="/home/deck/.local/share/Steam/steamapps/common/Proton 10.0/proton"
discs="$root/discos"
disc1="$discs/Parasite Eve II (USA) (Disc 1).chd"
disc2="$discs/Parasite Eve II (USA) (Disc 2).chd"
exe="$root/pe2.exe"
if [[ ! -f "$disc1" || ! -f "$disc2" ]]; then
    message="No se encontraron los dos discos en la carpeta discos de PE2DD."
    if command -v kdialog >/dev/null; then kdialog --error "$message"; fi
    printf '%s\n' "$message" >&2
    exit 1
fi
export STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/deck/.local/share/Steam
export STEAM_COMPAT_DATA_PATH="$root/proton" SteamAppId=0 SteamGameId=0
export PE2_HOME="Z:$root/datos" PE2_MODS=1
cd "$root"
exec "$proton" run "$exe" "Z:$disc1" "Z:$disc2" >> "$root/juego.log" 2>&1
