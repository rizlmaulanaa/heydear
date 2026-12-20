#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
ulimit -c 0
export QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME=kde QT_QUICK_BACKEND=software
export DBUS_SESSION_BUS_ADDRESS=unix:path=/dev/null
./scripts/build-blur.sh
for file in *.sh tests/*.sh; do bash -n "$file"; done
/usr/lib/qt6/bin/qmllint -I /usr/lib/qt6/qml plasmoids/*/contents/ui/*.qml
node tests/panel.js
python3 -B tests/package.py
python3 -B tests/catalog.py
python3 -B tests/power.py
python3 -B tests/context.py "$@"
python3 -B tests/popup.py
QT_SCALE_FACTOR=1.1 python3 -B tests/popup.py
python3 -B tests/view.py "$@"
