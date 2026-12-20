"""Local package manager and guarded Plasma adapter for HeyDEar Dock."""
import argparse
import configparser
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]

# A copied standalone module can still run without the controller or PySide6.
if (ROOT.parent / "control-center/reports.py").is_file():
    sys.path.insert(0, str(ROOT.parent / "control-center"))
    from reports import log, report
else:
    log, report = print, str

ID = "io.github.heyrm.dock"
SOURCE = ROOT / "plasmoids" / ID
DATA = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
STATE = Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "heydear" / "dock"
PACKAGE = DATA / "plasma/plasmoids" / ID
APPLETS = "plasma-org.kde.plasma.desktop-appletsrc"
SCRIPT = (ROOT / "scripts/plasma.js").read_text()
TOOL = ("kpackagetool6", "-t", "Plasma/Applet")
PREVIOUS = {
    "5f77cc29fe14c4b6f6f224201d5a341516a07f03fb0033de502b2655c6315505": "1.0.0",
}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def run(*args):
    proc = subprocess.run(args, text=True, capture_output=True, timeout=15)
    if proc.returncode:
        raise RuntimeError((proc.stderr or proc.stdout or args[0]).strip()[:500])
    return proc.stdout.strip()


def evaluate(action="inspect", panel=None, style=None):
    request = dict(action=action, plugin=ID, expected=panel, style=style, panel=panel and panel["id"])
    source = "var request = " + json.dumps(request) + ";\n" + SCRIPT
    result = run("qdbus6", "org.kde.plasmashell", "/PlasmaShell",
                 "org.kde.PlasmaShell.evaluateScript", source)
    for line in result.splitlines():
        if "HEYRM_RESULT " in line:
            value = json.loads(line.split("HEYRM_RESULT ", 1)[1])
            if isinstance(value, dict) and "error" in value:
                raise RuntimeError(value["error"])
            return value
    raise RuntimeError("Plasma tidak mengembalikan status panel.")


def from_disk():
    cfg = configparser.RawConfigParser(strict=False, delimiters=("=",), allow_no_value=True)
    cfg.read(CONFIG / APPLETS)
    panels = []
    for section in cfg.sections():
        match = re.fullmatch(r"Containments\]\[(\d+)", section)
        if not match or cfg[section].get("plugin") != "org.kde.panel":
            continue
        entries = []
        for key in cfg.sections():
            w = re.fullmatch(re.escape(section) + r"\]\[Applets\]\[(\d+)", key)
            if w and cfg[key].get("plugin"):
                widget = dict(id=int(w[1]), type=cfg[key]["plugin"])
                if widget["type"] == ID:
                    general = key + "][Configuration][General"
                    widget.update(style=cfg.get(general, "styleJson", fallback=""),
                                  enabled=cfg.getboolean(general, "enabled", fallback=False),
                                  attached=cfg.getboolean(general, "attached", fallback=False))
                entries.append(widget)
        order = cfg.get(section + "][General", "AppletOrder", fallback="").split(";")
        entries.sort(key=lambda w: order.index(str(w["id"])) if str(w["id"]) in order else len(order))
        edge = {"3":"top", "4":"bottom"}.get(cfg[section].get("location"), "other")
        panels.append(dict(id=int(match[1]), edge=edge, widgets=entries))
    return panels


def custom(panel):
    return next((w for w in panel["widgets"] if w["type"] == ID), None)


def target(panels, removing=False):
    bottom = [p for p in panels if p["edge"] == "bottom"]
    instances = [p for p in panels for w in p["widgets"] if w["type"] == ID]
    require(len(instances) <= 1, "Ada lebih dari satu HeyDEar Dock.")
    if removing and not instances:
        return None
    if removing:
        bottom = instances
    require(len(bottom) == 1 and bottom[0]["edge"] == "bottom", "Dock bawah tidak unik.")
    dock = bottom[0]
    require(not instances or instances[0] == dock, "HeyDEar Dock sudah ada pada panel lain.")
    if not removing:
        plugins = [w["type"] for w in dock["widgets"]]
        require(plugins.count("org.kde.plasma.kickoff") == 1 and plugins.count("org.kde.plasma.icontasks") == 1,
                "Dock perlu satu Kickoff dan Icons-only Task Manager.")
        require("luisbocanegra.panel.colorizer" not in plugins,
                "Ada widget Panel Colorizer pada dock yang sama. Cek konflik lapisan kaca.")
        require(dock.get("screen", 0) >= 0, "Dock tidak aktif.")
    return dock


def backup(panels):
    point = STATE / datetime.now().astimezone().strftime("%Y%m%dT%H%M%S.%f%z")
    point.mkdir(parents=True, mode=0o700)
    for name in (APPLETS, "plasmashellrc"):
        shutil.copyfile(CONFIG / name, point / name)
    (point / "panels.json").write_text(json.dumps(panels, indent=2))
    if PACKAGE.exists():
        fingerprint(PACKAGE)
        shutil.copytree(PACKAGE, point / ID)
    log("Cadangan privat di", point)
    return point


def fingerprint(root):
    def files(path):
        require(path.is_dir() and not path.is_symlink(), "Paket bukan direktori lokal biasa.")
        result = {}
        for file in path.rglob("*"):
            require(not file.is_symlink(), "Paket berisi tautan simbolis.")
            if file.is_file():
                result[str(file.relative_to(path))] = hashlib.sha256(file.read_bytes()).hexdigest()
        return result
    return hashlib.sha256(json.dumps(files(root), sort_keys=True).encode()).hexdigest()


def unchanged():
    return fingerprint(PACKAGE) == fingerprint(SOURCE)


def needs_upgrade():
    if not PACKAGE.exists() or unchanged():
        return False
    require(fingerprint(PACKAGE) in PREVIOUS, "Paket lokal berbeda. Tidak ditimpa.")
    return True


def upgrade(point):
    require(needs_upgrade(), "Versi paket berubah. Periksa ulang.")
    # backup() has already copied the installed Dock package.
    saved = point / ID
    require(fingerprint(saved) == fingerprint(PACKAGE), "Cadangan paket gagal diverifikasi.")
    run(*TOOL, "-u", str(SOURCE))
    require(unchanged(), "Paket baru tidak sesuai sumber. Periksa cadangan " + str(saved))
    log("Paket diperbarui ke 1.0.1. Logout dan login kembali untuk memuat QML baru.")


def install_package():
    if not PACKAGE.exists():
        run(*TOOL, "-i", str(SOURCE))
    require(unchanged(), "Paket lokal berbeda. Tidak ditimpa.")


def remove_package():
    if PACKAGE.exists():
        if not unchanged() and fingerprint(PACKAGE) not in PREVIOUS:
            log("Paket lokal berbeda, berkasnya tetap disimpan.")
            return
        run(*TOOL, "-r", ID)


def wait_for(dock, removing=False):
    for _ in range(20):
        time.sleep(0.25)
        current = next((p for p in evaluate() if p["id"] == dock["id"]), None)
        require(current is not None, "Dock tidak lagi tersedia.")
        widget = custom(current)
        if removing and not widget:
            return
        if not removing and widget and widget["enabled"] and widget["attached"]:
            return
    raise RuntimeError("Plasma belum mengonfirmasi perubahan. Tutup Edit Mode dan cek --dry-run.")


def apply(dock, panels):
    point = None
    if needs_upgrade():
        point = backup(panels)
        upgrade(point)
    if custom(dock) and custom(dock)["attached"] and custom(dock)["enabled"]:
        require(PACKAGE.exists() and unchanged(), "Periksa paket lokal yang sedang aktif.")
        log("HeyDEar Dock sudah terhubung.")
        return
    if point is None:
        backup(panels)
    fresh = not PACKAGE.exists()
    install_package()
    added_id = None
    try:
        added_id = evaluate("enable", dock)
        wait_for(dock)
    except Exception:
        # Remove only an instance added by this attempt, never the existing Kickoff.
        if not custom(dock):
            current = target(evaluate())
            if current["id"] == dock["id"] and custom(current) and custom(current)["id"] == added_id:
                evaluate("remove", current)
                wait_for(current, True)
            if fresh and not any(custom(p) for p in evaluate()):
                remove_package()
        raise
    log("HeyDEar Dock terhubung. Gunakan ./glass.sh untuk mengatur tampilannya.")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    for flag in ("check", "dry-run", "apply", "backup", "uninstall"):
        mode.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if not (args.backup or args.uninstall):
        versions = run("pacman", "-Q", "plasma-workspace", "plasma-desktop", "kwin", "qt6-declarative")
        log(versions)
        require(re.search(r"plasma-workspace 6\.8\.", versions), "Target integrasi Plasma 6.8.x.")
        qml = Path("/usr/lib/qt6/qml/org/kde")
        for mod in ("plasma/core", "plasma/plasmoid", "kirigami"):
            require((qml / mod / "qmldir").exists(), "Kurang " + mod)
        log("Modul blur Panel Colorizer", "tersedia" if (qml / "plasma/panelcolorizer/qmldir").exists()
              else "tidak ditemukan, gunakan kaca tanpa mask khusus")
        run(*TOOL, "-s", str(SOURCE))
        if needs_upgrade():
            log(f"Pembaruan {PREVIOUS[fingerprint(PACKAGE)]} → 1.0.1. Cadangkan paket sebelum mengganti nama menjadi HeyDEar.")
    try:
        panels = evaluate()
        log("Panel dari sesi Plasma")
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        if args.apply or args.uninstall:
            raise
        log("D-Bus tidak tersedia, hanya membaca berkas konfigurasi.", error)
        panels = from_disk()
    for p in panels:
        log(p["edge"], p["id"], ", ".join(w["type"] for w in p["widgets"]))
    if args.backup:
        backup(panels)
        return
    dock = target(panels, args.uninstall)
    if args.uninstall:
        if dock:
            backup(panels)
            evaluate("remove", dock)
            wait_for(dock, True)
        require(not any(custom(p) for p in evaluate()), "Widget masih digunakan.")
        remove_package()
        log("HeyDEar Dock dinonaktifkan. Kickoff tetap tersedia.")
    elif args.apply:
        apply(dock, panels)
    else:
        log("Pemeriksaan selesai. Belum ada perubahan.")
        log("Target dock", dock["id"], "•", "gunakan widget yang ada" if custom(dock)
              else "tambah satu widget penghubung tersembunyi")
        if not custom(dock):
            log("Default 62% • radius 16 px • blur aktif jika didukung • aksen toska")
        log("Kaca Midnight, pemisah dan indikator jendela. Ukuran dan visibilitas panel tetap.")
        log("Pin, HeyDEar Launcher, Kickoff dan panel atas tetap. Tanpa restart atau logout.")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit(report(str(exc)))
