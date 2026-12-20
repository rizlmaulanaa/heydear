#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
exec /usr/lib/qt6/bin/qml "$PWD/plasmoids/io.github.heyrm.launcher/contents/ui/Preview.qml"
