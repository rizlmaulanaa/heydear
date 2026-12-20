#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
dir=plasmoids/io.github.heyrm.launcher/contents/effects
output=$dir/libheyrmblur.so
src=native/launcherblur.cpp
if [[ -f "$output" && "$output" -nt "$src" && "$output" -nt native/packageremoval.h && "$output" -nt scripts/build-blur.sh ]]; then
    exit 0
fi
tmp=$(mktemp -d "$dir/.build-XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
read -ra includes <<< "$(pkg-config --cflags Qt6Quick KF6WindowSystem)"
"$(pkg-config --variable=libexecdir Qt6Core)/moc" "${includes[@]}" "$src" -o "$tmp/launcherblur.moc"
"$(pkg-config --variable=libexecdir Qt6Core)/moc" "${includes[@]}" native/packageremoval.h -o "$tmp/packageremoval.moc"
read -ra flags <<< "$(pkg-config --cflags --libs Qt6Quick KF6WindowSystem)"
g++ -std=c++20 -fPIC -shared -O2 -fvisibility=hidden -I"$tmp" "$src" "${flags[@]}" -o "$tmp/plugin.so"
mv -f "$tmp/plugin.so" "$output"
