"""Use saved Plasma pins for a read-only visual preview, or edit a live dock."""
import argparse
import configparser
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote

import dock


def read_ini(path):
    cfg = configparser.RawConfigParser(strict=False, delimiters=("=",), allow_no_value=True)
    cfg.read(path)
    return cfg


def preview_data(panel):
    cfg = read_ini(dock.CONFIG / dock.APPLETS)
    def setting(plugin, key, default):
        item = next(w for w in panel["widgets"] if w["type"] == "org.kde.plasma." + plugin)
        section = f'Containments][{panel["id"]}][Applets][{item["id"]}][Configuration][General'
        return cfg.get(section, key, fallback=default)
    pins = [setting("kickoff", "icon", "view-app-grid-symbolic")]
    roots = [dock.DATA, *map(Path, os.getenv("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":"))]
    for raw in setting("icontasks", "launchers", "").split(","):
        if not raw:
            continue
        file = Path(unquote(raw)).name.removeprefix("applications:")
        if not file.endswith(".desktop"):
            continue
        for base in roots:
            path = base / "applications" / file
            if path.is_file():
                icon = read_ini(path).get("Desktop Entry", "Icon", fallback="")
                if icon:
                    pins.append(Path(icon).as_uri() if icon.startswith("/") else icon)
                break
    wallpaper = ""
    for section in cfg.sections():
        if section.endswith("][Wallpaper][org.kde.image][General"):
            path = Path(cfg[section].get("Image", "").removeprefix("file://"))
            if path.is_absolute() and path.is_file():
                wallpaper = path.as_uri()
                break
    shell = read_ini(dock.CONFIG / "plasmashellrc")
    thickness = shell.getint(f'PlasmaViews][Panel {panel["id"]}][Defaults', "thickness", fallback=42)
    return dict(pins=pins, wallpaper=wallpaper, thickness=panel.get("height", thickness),
                saved=(dock.custom(panel) or {}).get("style", ""))


def save(panel, encoded):
    state = dock.evaluate()
    current = dock.target(state)
    dock.require(current == panel, "Dock berubah. Tutup lalu buka kembali editor.")
    if dock.custom(panel)["style"] == encoded:
        return
    dock.backup(state)
    dock.evaluate("style", panel, encoded)
    active = dock.custom(dock.target(dock.evaluate()))
    dock.require(active and active["id"] == dock.custom(panel)["id"] and active["style"] == encoded,
                 "Plasma belum mengonfirmasi tampilan baru. Buka kembali editor.")


def create(engine, panel, preview):
    from PySide6.QtQml import QQmlComponent
    from PySide6.QtCore import QUrl
    component = QQmlComponent(engine, QUrl.fromLocalFile(str(dock.ROOT / "scripts/Editor.qml")))
    dock.require(component.isReady(), component.errorString())
    window = component.createWithInitialProperties(dict(preview=preview, **preview_data(panel)))
    dock.require(window is not None, component.errorString())
    return component, window


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    from PySide6.QtGui import QGuiApplication, QIcon
    from PySide6.QtQuick import QQuickWindow
    from PySide6.QtQml import QQmlEngine
    panel = dock.target(dock.from_disk() if args.preview else dock.evaluate())
    if not args.preview:
        dock.require(dock.custom(panel) and dock.custom(panel)["attached"],
                     "HeyDEar Dock belum terhubung. Tutup Edit Mode atau gunakan ./preview.sh.")
    app = QGuiApplication(sys.argv[:1])
    theme = read_ini(dock.CONFIG / "kdeglobals").get("Icons", "Theme", fallback="")
    if theme:
        QIcon.setThemeName(theme)
    engine = QQmlEngine()
    component, window = create(engine, panel, args.preview)
    def accept(encoded):
        try:
            save(panel, encoded)
        except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
            window.setProperty("errorText", dock.report(str(error)))
            return
        window.close()
    if not args.preview:
        window.commit.connect(accept)
    window.show()
    app.exec()


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ImportError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(dock.report(str(error)))
