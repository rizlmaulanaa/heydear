#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
dir=plasmoids/io.github.heyrm.midnight/contents/effects
output=$dir/libmidnightpopup.so
src=native/popupeffects.cpp
if [[ -f "$output" && "$output" -nt "$src" && "$output" -nt scripts/build-popup.sh ]]; then
    exit 0
fi
tmp=$(mktemp -d "$dir/.build-XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
read -ra includes <<< "$(pkg-config --cflags Qt6Quick KF6WindowSystem)"
"$(pkg-config --variable=libexecdir Qt6Core)/moc" "${includes[@]}" "$src" -o "$tmp/popupeffects.moc"
read -ra flags <<< "$(pkg-config --cflags --libs Qt6Quick KF6WindowSystem)"
g++ -std=c++20 -fPIC -shared -O2 -fvisibility=hidden \
    -I/usr/include/Plasma -I/usr/include/KF6 -I/usr/include/KF6/KConfigCore \
    -I/usr/include/KF6/KConfig -I/usr/include/KF6/KCoreAddons \
    -I/usr/include/KF6/Kirigami/Platform -I"$tmp" \
    "$src" "${flags[@]}" -lPlasma -o "$tmp/plugin.so"
mv -f "$tmp/plugin.so" "$output"
