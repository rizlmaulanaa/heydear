#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
pkg=plasmoids/io.github.heyrm.midnight
for script in ./*.sh tests/*.sh; do bash -n "$script"; done
./scripts/build-popup.sh
node tests/layout.js
python3 -B tests/test.py
/usr/lib/qt6/bin/qmllint -I /usr/lib/qt6/qml "$pkg"/contents/ui/*.qml scripts/GlassWindow.qml
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export XDG_DATA_HOME="$tmp/data" XDG_CACHE_HOME="$tmp/cache" XDG_CONFIG_HOME="$tmp/config"
export QT_QPA_PLATFORM=offscreen DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null
QT_SCALE_FACTOR=1.1 python3 -B tests/check_qml.py
QT_QUICK_BACKEND=software python3 -B tests/check_glass.py
QT_QUICK_BACKEND=software python3 -B tests/check_glass_window.py
QT_QUICK_BACKEND=software python3 -B tests/check_popups.py
QT_QUICK_BACKEND=software QT_SCALE_FACTOR=1.1 python3 -B tests/check_popups.py
kpackagetool6 -t Plasma/Applet -i "$PWD/$pkg"
diff -r "$pkg" "$XDG_DATA_HOME/plasma/$pkg"
kpackagetool6 -t Plasma/Applet -r io.github.heyrm.midnight
test ! -e "$XDG_DATA_HOME/plasma/$pkg"
