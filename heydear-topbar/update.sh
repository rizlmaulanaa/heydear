#!/usr/bin/env bash
# Package-only upgrade. The optional shell restart always prompts separately.
set -euo pipefail
cd -- "$(dirname -- "$0")"
python3 -B scripts/topbar.py update "$@"
if [[ ${1:-} == --apply ]]; then
    exec ./reload.sh
fi
