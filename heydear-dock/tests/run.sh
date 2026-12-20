#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
ulimit -c 0
export QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=kde QT_QUICK_BACKEND=software
export DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null
for script in *.sh tests/*.sh; do bash -n "$script"; done
/usr/lib/qt6/bin/qmllint -I /usr/lib/qt6/qml plasmoids/*/contents/ui/*.qml scripts/*.qml
node tests/panel.js
python3 -B tests/package.py
python3 -B tests/preview.py
python3 -B tests/surface.py
QT_SCALE_FACTOR=1.1 python3 -B tests/surface.py
