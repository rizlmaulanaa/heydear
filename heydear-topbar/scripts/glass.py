"""Open the same settings editor without depending on panel pointer handling."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import topbar as bar


def cache_marker(component, marker):
    # Qt 6.12 names the file after the absolute source path. Never clear the
    # cache. Its content is a diagnostic clue, not proof of runtime rendering.
    src = bar.INSTALLED / "contents/ui" / component
    cache = Path(os.getenv("XDG_CACHE_HOME") or Path.home()/".cache")
    name = hashlib.sha1(os.fsencode(src), usedforsecurity=False).hexdigest() + ".qmlc"
    compiled = cache / "plasmashell/qmlcache" / name
    try:
        if marker.encode("utf-16le") in compiled.read_bytes():
            return "current"
        if compiled.stat().st_mtime_ns < src.stat().st_mtime_ns:
            return "old"
    except OSError:
        pass
    return "unknown"


def older_cache():
    return cache_marker("Controls.qml", "openGlassSettings") == "old"


def mask_status():
    return cache_marker("Background.qml", "maskItem")


def popup_status():
    return cache_marker("NativePopups.qml", "popupOpacity")


def report_pending_updates():
    # Reload only re-reads installed packages. Keep standalone Top Bar independent.
    if not (bar.ROOT.parent / "control-center/modules.py").is_file():
        return
    from modules import pending_updates
    pending = pending_updates()
    if pending:
        bar.log("Pembaruan tersedia •", ", ".join(pending))
        bar.log("Pilih Perbarui di Control Center terlebih dahulu. Muat ulang Plasma hanya membaca paket yang sudah terpasang.")


def verify_reload():
    # Bounded startup check, used only after the user approves a reload.
    ready = False
    for _ in range(24):
        if not ready:
            try:
                panel = bar.select(bar.evaluate("inspect"))
                ready = bool(bar.custom(panel))
            except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired):
                pass
        if ready and mask_status() == "current" and popup_status() == "current":
            bar.log("Widget HeyDEar terdeteksi. Cache memuat opasitas terpisah untuk kalender dan tray.")
            return
        time.sleep(0.4)
    if not ready:
        raise RuntimeError("Widget belum terdeteksi setelah restart. Cek panel atas di Plasma.")
    bar.log("Widget terdeteksi. Cache belum dapat diverifikasi. Periksa kalender dan tray.")


def settings_for_save(current, encoded, legacy):
    # An older in-memory widget only recognizes settingsJson.opacity and blur.
    # Preserve the original defaults for Reset in this editor.
    settings = json.loads(current)
    base = settings.pop("glassProfile", None)
    if base is not None:
        settings.update(opacity=base["opacity"], blur=base["blur"])
    if legacy and encoded:
        draft = json.loads(encoded)
        if draft["linked"]:
            settings["glassProfile"] = dict(opacity=settings["opacity"], blur=settings["blur"])
            settings.update(opacity=draft["opacity"][0]/100, blur=draft["blur"][0])
    return json.dumps(settings, separators=(",", ":"))


def save(inventory, encoded, legacy):
    panel = bar.select(inventory)
    original = bar.custom(panel)
    settings = settings_for_save(original["settings"], encoded, legacy)
    bar.backup(inventory)
    bar.change("glass", panel, settings=settings, glass=encoded)
    after = bar.custom(bar.select(bar.evaluate("inspect")))
    bar.require(after and after["id"] == original["id"] and after["glass"] == encoded and
                json.loads(after["settings"]) == json.loads(settings),
                "Plasma belum mengonfirmasi nilai yang disimpan. Periksa pengaturan setelah login ulang.")


def create_editor(engine, current, legacy):
    from PySide6.QtCore import QUrl
    from PySide6.QtQml import QQmlComponent

    cfg = json.loads(current["settings"])
    base = cfg.get("glassProfile", cfg)
    component = QQmlComponent(engine, QUrl.fromLocalFile(str(bar.ROOT / "scripts/GlassWindow.qml")))
    bar.require(component.isReady(), component.errorString())
    window = component.createWithInitialProperties({
        "profile": base, "saved": current["glass"], "olderCache": legacy,
    })
    bar.require(window is not None, component.errorString())
    return component, window


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-reload", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    os.umask(0o077)
    if args.verify_reload:
        verify_reload()
        return

    legacy = older_cache()
    if args.check:
        version = json.loads((bar.INSTALLED / "metadata.json").read_text())["KPlugin"]["Version"]
        bar.log("Versi terpasang", version)
        report_pending_updates()
        bar.log("Cache popup kalender dan tray", popup_status())
        bar.log("Cache kontrol lama terdeteksi." if legacy else "Tidak terdeteksi cache kontrol lama.")
        bar.log({"old": "Cache blur lama terdeteksi. Sudut workspace bisa terlihat kotak.",
               "current": "Cache berisi perbaikan sudut blur.",
               "unknown": "Cache blur belum bisa diperiksa."}[mask_status()])
        return

    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQuick import QQuickWindow  # Register Python bindings for QML Window.
    from PySide6.QtQml import QQmlEngine

    inventory = bar.evaluate("inspect")
    panel = bar.select(inventory)
    widget = bar.custom(panel)
    bar.require(widget and widget["settings"] and widget["token"] != "off",
                "Widget HeyDEar yang aktif tidak ditemukan di panel atas.")
    app = QGuiApplication(sys.argv[:1])
    engine = QQmlEngine()
    component, window = create_editor(engine, widget, legacy)

    def commit(encoded):
        try:
            save(inventory, encoded, legacy)
        except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            window.setProperty("errorText", bar.report(str(error)))
            return
        bar.log("Pengaturan kaca tersimpan.")
        window.close()

    window.applySettings.connect(commit)
    window.show()
    app.exec()


if __name__ == "__main__":
    try:
        main()
    except (ImportError, OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        sys.exit(bar.report(f"HeyDEar — {error}"))
