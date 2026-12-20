"""HeyDEar Midnight Glass. Read snapshots on disk, change the live panel via Plasma."""
import argparse
import configparser
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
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

PLUGIN = "io.github.heyrm.midnight"
PKG = ROOT / "plasmoids" / PLUGIN
HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
DATA = Path(os.getenv("XDG_DATA_HOME") or HOME / ".local/share")
STATE = Path(os.getenv("XDG_STATE_HOME") or HOME / ".local/state") / "heydear" / "topbar"
INSTALLED = DATA / "plasma/plasmoids" / PLUGIN
APPLETS = "plasma-org.kde.plasma.desktop-appletsrc"
SHELL = "plasmashellrc"
DEFAULT = ROOT / "config/midnight.json"
NATIVE = ("org.kde.plasma.kickoff", "org.kde.plasma.digitalclock", "org.kde.plasma.systemtray")
ALLOWED = {*NATIVE, PLUGIN, "org.kde.netspeedWidget", "org.kde.plasma.weather", "org.kde.plasma.panelspacer"}
QT = Path("/usr/lib/qt6/qml/org/kde")
SCRIPT = (ROOT / "scripts/plasma.js").read_text()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    result = subprocess.run(args, text=True, capture_output=True, timeout=15)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout or args[0]).strip()[:800])
    return result.stdout.strip()


def load_ini(path):
    cfg = configparser.RawConfigParser(strict=False, delimiters=("=",), allow_no_value=True)
    cfg.optionxform = str
    cfg.read_string(path.read_text())
    return cfg


def disk_panels(path=CONFIG):
    rc = load_ini(path / APPLETS)
    shell = load_ini(path / SHELL)
    panels = []
    for s in rc.sections():
        match = re.fullmatch(r"Containments\]\[(\d+)", s)
        if not match or rc[s].get("plugin") != "org.kde.panel":
            continue
        number = int(match[1])
        prefix = f"PlasmaViews][Panel {number}"
        items = []
        for group in rc.sections():
            w = re.fullmatch(re.escape(s) + r"\]\[Applets\]\[(\d+)", group)
            if w and rc[group].get("plugin"):
                items.append(dict(id=int(w[1]), type=rc[group]["plugin"]))
        order = rc.get(s + "][General", "AppletOrder", fallback="").split(";")
        items.sort(key=lambda item: order.index(str(item["id"])) if str(item["id"]) in order else len(order))
        panels.append(dict(id=number, screen=int(rc[s].get("lastScreen", "-1")),
                           edge={"3": "top", "4": "bottom"}.get(rc[s].get("location"), "side"),
                           height=shell.getint(prefix + "][Defaults", "thickness", fallback=0),
                           floating=shell.getboolean(prefix, "floating", fallback=False),
                           widgets=items))
    return panels


def select(panels):
    top = [p for p in panels if p["edge"] == "top"]
    require(len(top) == 1, "Perlu tepat satu panel atas agar target tidak ambigu.")
    return top[0]


def validate_panel(p):
    types = [w["type"] for w in p["widgets"]]
    require(all(types.count(t) == 1 for t in NATIVE), "Perlu Kickoff, Digital Clock dan System Tray di panel atas.")
    require(set(types) <= ALLOWED and len(set(types)) == len(types),
            "Widget tambahan atau ganda di panel atas. Periksa layout sebelum pemasangan.")
    require(not p.get("floating") and p["height"] > 0 and p["screen"] >= 0,
            "Panel atas harus aktif dan tidak floating.")
    require(p.get("hiding", "none") in ("none", "normal", ""), "Gunakan panel atas Always Visible.")


def custom(p):
    return next((w for w in p["widgets"] if w["type"] == PLUGIN), None)


def options(path):
    settings = json.loads(path.read_text())
    limits = dict(panelHeight=(32, 96), islandHeight=(28, 64), top=(0, 48), margin=(0, 96),
                  padding=(6, 48), spacing=(2, 32), radius=(0, 48), iconSize=(12, 48), pointSize=(8, 18))
    colors = ("background", "primary", "secondary", "activeColor", "accent")
    keys = set(limits) | set(colors) | {"opacity", "blur", "networkSpeed", "visibleTray", "font",
                                      "workspaceStyle", "dateFormat", "clockFormat"}
    require(isinstance(settings, dict) and settings.keys() == keys, "Kunci konfigurasi tidak lengkap atau asing")
    for key, (low, high) in limits.items():
        require(type(settings[key]) is int and low <= settings[key] <= high, "Periksa " + key)
    for key in colors:
        require(isinstance(settings[key], str) and re.fullmatch("#[0-9A-Fa-f]{6}", settings[key]), "Periksa " + key)
    require(type(settings["opacity"]) in (int, float) and 0 <= settings["opacity"] <= 1, "opacity harus 0–1")
    require(all(isinstance(settings[k], bool) for k in ["blur", "networkSpeed"]), "Gunakan true atau false")
    require(settings["top"] + settings["islandHeight"] <= settings["panelHeight"] and
            max(settings["iconSize"], 2 * settings["pointSize"]) + 4 <= settings["islandHeight"], "Dimensi tidak muat")
    require(settings["workspaceStyle"] in ("dots", "numbers"), "Gunakan dots atau numbers")
    for key in ("font", "clockFormat", "dateFormat"):
        v = settings[key]
        require(isinstance(v, str) and len(v) <= 64 and (v or key == "dateFormat"), "Periksa " + key)
    tray = settings["visibleTray"]
    require(isinstance(tray, list) and all(isinstance(x, str) and re.fullmatch(r"[\w.-]+", x) for x in tray)
            and len(set(tray)) == len(tray), "Periksa visibleTray")
    if shutil.which("fc-match"):
        settings["font"] = run("fc-match", "-f", "%{family[0]}", settings["font"]) or "Sans Serif"
    logo = Path("/usr/share/icons/cachyos.svg")
    settings["logo"] = logo.as_uri() if logo.is_file() else "start-here-kde"
    return settings


def dependencies():
    for binary in ("qdbus6", "kpackagetool6", "pacman"):
        require(shutil.which(binary), "Tidak ditemukan " + binary)
    versions = run("pacman", "-Q", "plasma-workspace", "plasma-desktop", "kwin", "qt6-declarative")
    log(versions)
    require(re.search(r"plasma-workspace 6\.8\.", versions), "Adapter ini menargetkan Plasma 6.8.x.")
    for module in ("plasma/plasmoid", "plasma/clock", "plasma/private/battery", "plasma/workspace/dbus",
                   "taskmanager", "kirigami", "kcmutils", "plasma/components"):
        require((QT / module / "qmldir").exists(), "Modul Qt kurang " + module)
    for applet in (*NATIVE, "org.kde.plasma.networkmanagement", "org.kde.plasma.notifications", "org.kde.plasma.volume", "org.kde.plasma.battery"):
        require((Path("/usr/lib/qt6/plugins/plasma/applets") / (applet + ".so")).is_file() or
                (Path("/usr/share/plasma/plasmoids") / applet / "metadata.json").exists() or
                (DATA / "plasma/plasmoids" / applet / "metadata.json").exists(),
                "Widget tidak tersedia " + applet)
    run("kpackagetool6", "-t", "Plasma/Applet", "-s", str(PKG))
    log("Panel Colorizer (opsional)", "tersedia" if (QT / "plasma/panelcolorizer/qmldir").exists() else "tidak ada")


def evaluate(action, **arguments):
    request = dict(action=action, plugin=PLUGIN, **arguments)
    source = "var request = " + json.dumps(request) + ";\n" + SCRIPT
    output = run("qdbus6", "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", source)
    for line in output.splitlines():
        if "HEYRM_RESULT " in line:
            response = json.loads(line.split("HEYRM_RESULT ", 1)[1])
            if isinstance(response, dict) and "error" in response:
                raise RuntimeError(response["error"])
            return response
    raise RuntimeError("Plasma tidak mengembalikan hasil. Periksa akses evaluateScript.")


def change(action, panel, **arguments):
    evaluate(action, panel=panel["id"], screen=panel["screen"], expected=panel["widgets"], **arguments)


def backup(live=None):
    now = datetime.datetime.now().astimezone().strftime("%Y%m%dT%H%M%S.%f%z")
    target = STATE / "backups" / now
    target.mkdir(parents=True, mode=0o700)
    checksums = {}
    for name in (APPLETS, SHELL):
        data = (CONFIG / name).read_bytes()
        (target / name).write_bytes(data)
        checksums[name] = hashlib.sha256(data).hexdigest()
    panels = disk_panels(target)
    record = dict(panels=panels, live=live, sha256=checksums, time=now)
    (target / "snapshot.json").write_text(json.dumps(record, indent=2))
    log("Backup", target, flush=True)
    return target


def snapshot(path):
    data = json.loads((path / "snapshot.json").read_text())
    for name in (APPLETS, SHELL):
        actual = hashlib.sha256((path / name).read_bytes()).hexdigest()
        require(actual == data["sha256"][name], "Backup tidak utuh " + name)
    return select(data["live"] or data["panels"])


def fingerprint(directory):
    def files():
        for f in sorted(directory.rglob("*")):
            if f.is_file():
                yield str(f.relative_to(directory)), hashlib.sha256(f.read_bytes()).hexdigest()
    return dict(files())


# SHA-256 of sorted, unmodified package manifests.
RELEASES = {
    "b74810cee8332b62dbd6b8ad2ac7080696a96607aea46c35851a066304d3acb1": "1.6.2",
    "844ffa069183a6812a8fad1dbe84ce35890681339612260668bf7547da02671b": "1.6.1",
    "ea3364e851cf18ae2c7c0910d55eea2cad4f0c1fce0af72c591bef88c5913976": "1.6.0",
    "010d25c3447fdfbbd1ac3ad3c74190f8c09b77bc92446044726e06706fab6d31": "1.5.0",
    "7492b6300790b4c56b71d65ee470f34f99b948a1af8e29713f8f53b05ce1e9c0": "1.4.0",
    "2e78670a9e6642c91513cac9c3802bd35b46f02b758d2aa542d5be4d1a24d817": "1.3.0",
    "31134b1c52d774eb7bdd7aae7da07abef1d37b289d20b42ee7920ed24d212b74": "1.2.0",
    "f104ceab80a946bef3bff74bc0882c7e011cee2855a341570cb87abd0c87f68e": "1.0.0",
    "c536b462735acc3c0c81960f50811bde826af0923e3c26b333826be5e4087fdc": "1.1.0",
}


def package_action():
    if not INSTALLED.exists():
        return "install"
    require(INSTALLED.is_dir() and not INSTALLED.is_symlink() and
            not any(f.is_symlink() for f in INSTALLED.rglob("*")),
            "Direktori paket tidak reguler, pembaruan dibatalkan.")
    current = fingerprint(INSTALLED)
    if current == fingerprint(PKG):
        return "keep"
    digest = hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()
    require(digest in RELEASES, "Paket terpasang telah diubah, tidak menimpanya.")
    return "upgrade"


def ensure_package(point):
    subprocess.run([str(ROOT / "scripts/build-popup.sh")], check=True, timeout=120)
    action = package_action()
    if action == "upgrade":
        shutil.copytree(INSTALLED, point / PLUGIN)
        run("kpackagetool6", "-t", "Plasma/Applet", "-u", str(PKG))
        log("Paket diperbarui. Gunakan ./reload.sh untuk memuat kode baru tanpa logout.")
    elif action == "install":
        run("kpackagetool6", "-t", "Plasma/Applet", "-i", str(PKG))
    require(INSTALLED.is_dir() and fingerprint(PKG) == fingerprint(INSTALLED),
            "Paket terpasang berbeda dari sumber. Tidak menimpanya.")


def wait_for(p, token):
    for _ in range(32):
        live = evaluate("inspect")
        after = select(live)
        require(after["id"] == p["id"], "Target berubah")
        widget = custom(after)
        if widget and widget["ack"] == token:
            return after
        time.sleep(0.25)
    raise RuntimeError("Tidak ada konfirmasi QML. Periksa log plasmashell.")


def configure(p, settings, glass=None):
    token = secrets.token_hex(8)
    change("configure", p, settings=json.dumps(settings, separators=(",", ":")),
           height=settings["panelHeight"], token=token, glass=glass)
    wait_for(p, token)


def restore_panel(p, old):
    require(old["id"] == p["id"] and old["height"] > 0, "Backup bukan untuk panel ini")
    previous = custom(old)
    if previous:
        require(previous.get("settings"), "Snapshot tanpa data sesi aktif. Gunakan backup awal.")
        configure(p, json.loads(previous["settings"]), previous.get("glass", ""))
        return
    if custom(p):
        change("disable", p)
        p = wait_for(p, "off")
    change("restore", p, height=old["height"])


def verify(before, height, installed):
    after = evaluate("inspect")
    panel = select(after)
    initial = select(before)
    require(panel["id"] == initial["id"] and panel["height"] == height and bool(custom(panel)) == installed,
            "Hasil panel atas tidak sesuai")
    def untouched(items):
        return {p["id"]: p for p in items if p["edge"] != "top"}
    def native(p):
        return [w for w in p["widgets"] if w["type"] != PLUGIN]
    require(untouched(before) == untouched(after) and native(panel) == native(initial),
            "Daftar widget atau panel lain berubah selama transaksi.")
    log("Panel atas dan inventaris panel lain terverifikasi melalui Plasma.")


def show(panels):
    for p in panels:
        log(f'{p["edge"]} #{p["id"]} layar {p["screen"]}, {p["height"]} px',
              ", ".join(w["type"].split(".")[-1] for w in p["widgets"]))


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["install", "backup", "restore", "uninstall", "update"])
    mode = parser.add_mutually_exclusive_group()
    for option in ("check", "dry-run", "apply"):
        mode.add_argument("--" + option, action="store_true")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--config", type=Path, default=DEFAULT)
    parser.add_argument("--from", dest="source", type=Path)
    args = parser.parse_args()
    if args.command == "backup":
        try:
            live = evaluate("inspect")
        except (RuntimeError, OSError, subprocess.TimeoutExpired):
            live = None
        backup(live)
        return
    if args.offline:
        require(args.command == "restore", "--offline hanya tersedia untuk restore")
        import recovery
        source = args.source or Path((STATE / "baseline").read_text().strip())
        old = snapshot(source)
        current = select(disk_panels())
        log("Pemulihan darurat panel", current["id"], "dari", source)
        if args.apply:
            recovery.ensure_logged_out()
            backup()
            recovery.recover(current, old, source, CONFIG, APPLETS, SHELL, PLUGIN)
            log("Konfigurasi atas dipulihkan. Silakan login kembali.")
        return
    dependencies()
    disk = disk_panels()
    try:
        live = evaluate("inspect")
    except (RuntimeError, subprocess.TimeoutExpired) as e:
        log("D-Bus tidak tersedia, inspeksi hanya dari disk.", e)
        live = None
    inventory = live or disk
    show(inventory)
    p = select(inventory)
    baseline = STATE / "baseline"
    if args.command == "update":
        validate_panel(p)
        require(custom(p) and package_action() != "install", "Gunakan ./install.sh untuk pemasangan awal.")
        log("HeyDEar Top Bar 1.6.3 • pengaturan bahasa memakai heydear.ini.")
        log("Hanya paket lokal. Konfigurasi panel dan preferensi kaca dipertahankan.")
        if not args.apply:
            log("Tanpa perubahan. Gunakan ./update.sh --apply dari Konsole.")
            return
        require(live and os.getenv("XDG_SESSION_TYPE") == "wayland",
                "Jalankan dari Konsole di sesi Plasma Wayland.")
        require(select(disk)["id"] == p["id"] and custom(p).get("token") not in (None, "", "off"),
                "Pengendali panel aktif tidak ditemukan.")
        require(run("qdbus6", "org.kde.plasmashell", "/PlasmaShell", "org.freedesktop.DBus.Properties.Get",
                    "org.kde.PlasmaShell", "editMode") == "false", "Tutup mode edit Plasma terlebih dahulu.")
        ensure_package(backup(live))
        verify(live, p["height"], True)
        return
    if args.command == "install":
        validate_panel(p)
        settings = options(args.config)
        log(f'Panel atas {p["height"]} → {settings["panelHeight"]} px, pulau {settings["islandHeight"]} px, font {settings["font"]}.')
        log(f'Opasitas profil {settings["opacity"]:.0%}. Klik kanan jam untuk mengatur tiap pulau. Preferensi tersimpan tetap diutamakan.')
        log("Gunakan ulang Kickoff, kalender, tray. Cuaca disembunyikan. Netspeed", settings["networkSpeed"])
        log("Ikon tetap", ", ".join(settings["visibleTray"]), "(baterai mengikuti perangkat)")
        log("Perbarui widget HeyDEar." if custom(p) else "Tambah satu widget HeyDEar.")
    else:
        require(args.command != "uninstall" or not args.source, "Gunakan restore untuk --from")
        if not args.source and not baseline.is_file() and not custom(p):
            log("HeyDEar tidak aktif. Tidak ada perubahan.")
            return
        source = args.source or Path(baseline.read_text().strip())
        old = snapshot(source)
        require(old["id"] == p["id"], "ID panel berbeda")
        log("Pulihkan panel atas dari", source, "tinggi", old["height"])
    if args.command == "install":
        if package_action() == "upgrade":
            log("Cadangkan dan perbarui paket lokal ke 1.6.3.")
        log("Maksimal tiga nomor terlihat. Jumlah desktop KWin tidak diubah.")
    if not args.apply:
        log("Tanpa perubahan. Apply", "memerlukan sesi Plasma yang bisa diakses." if not live else "tersedia.")
        return
    require(live and os.getenv("XDG_SESSION_TYPE") == "wayland", "Jalankan dari Konsole di sesi Plasma Wayland.")
    require(select(disk)["id"] == p["id"], "Panel di disk berbeda dari sesi aktif.")
    require(run("qdbus6", "org.kde.plasmashell", "/PlasmaShell", "org.freedesktop.DBus.Properties.Get", "org.kde.PlasmaShell", "editMode") == "false",
            "Tutup mode edit Plasma terlebih dahulu.")
    log("Panel lain tetap. Plasma Shell tidak akan direstart.", flush=True)
    if args.command == "install":
        if custom(p):
            require(baseline.is_file() and snapshot(Path(baseline.read_text()))["id"] == p["id"],
                    "Backup awal tidak ditemukan.")
        point = backup(live)
        ensure_package(point)
        if not custom(p):
            baseline.write_text(str(point))
        try:
            configure(p, settings)
            verify(live, settings["panelHeight"], True)
        except Exception:
            log("Aktivasi gagal. Mencoba memulihkan panel atas dari", point, file=sys.stderr)
            restore_panel(select(evaluate("inspect")), p)
            verify(live, p["height"], bool(custom(p)))
            raise
    else:
        backup(live)
        restore_panel(p, old)
        verify(live, old["height"], bool(custom(old)))
        if args.command == "uninstall" and not custom(old):
            if INSTALLED.exists() and fingerprint(INSTALLED) == fingerprint(PKG):
                run("kpackagetool6", "-t", "Plasma/Applet", "-r", PLUGIN)
            elif INSTALLED.exists():
                log("Paket lokal telah diedit dan dipertahankan.")
            baseline.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, KeyError, OSError, TypeError, subprocess.SubprocessError, configparser.Error) as error:
        sys.exit(report(f"HeyDEar — {error}"))
