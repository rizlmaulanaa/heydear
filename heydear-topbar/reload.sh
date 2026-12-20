#!/usr/bin/env bash
# Manual, opt-in reload after upgrading an already running Plasma widget.
set -euo pipefail
cd -- "$(dirname -- "$0")"
language=en
if [[ -f ../control-center/reports.py ]]; then
    language=$(cd ../control-center && python3 -B -c 'from reports import saved_language; print(saved_language())')
fi
message() {
    if [[ $language == id ]]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi
}
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--check" ) ]]; then
    message "Use ./reload.sh or ./reload.sh --check" "Gunakan ./reload.sh atau ./reload.sh --check" >&2
    exit 2
fi
./glass.sh --check
if [[ ${1:-} == --check ]]; then
    exit 0
fi
message "The desktop, panels, dock and tray will briefly disappear while Plasma Shell reloads." "Desktop, panel atas, dock, dan tray akan hilang sebentar selama Plasma Shell dimuat ulang."
message "Applications will stay open. Glass settings, workspaces and themes will be preserved." "Aplikasi tetap terbuka. Pengaturan kaca, workspace dan tema tidak ditulis ulang."
prompt=$(message "Back up settings and restart Plasma Shell? Type yes to continue [no]" "Cadangkan konfigurasi lalu restart Plasma Shell? Ketik ya untuk lanjut [tidak]")
if ! read -r -p "$prompt " answer || [[ ${answer,,} != ya && ${answer,,} != yes ]]; then
    message "Canceled. Plasma Shell is still running." "Dibatalkan. Plasma Shell tetap berjalan."
    exit 0
fi
unit=plasma-plasmashell.service
if ! systemctl --user is-active --quiet "$unit"; then
    message "No active Plasma service found. Nothing restarted. Run this in Konsole in your KDE session." "Layanan Plasma tidak terdeteksi aktif. Tidak ada restart. Jalankan dari Konsole di sesi KDE." >&2
    exit 1
fi
./backup.sh
if ! systemctl --user restart "$unit"; then
    message "Plasma is not running yet. Check systemctl --user status $unit" "Plasma belum aktif kembali. Cek dengan systemctl --user status $unit" >&2
    exit 1
fi
# The service may own its bus name before the panel has instantiated its QML.
python3 -B scripts/glass.py --verify-reload
