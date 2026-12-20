"""Emergency recovery while logged out. Preserve unrelated KConfig blocks verbatim."""
import os
import re
import subprocess
import tempfile
from pathlib import Path

TRAY_KEYS = {"hiddenItems", "shownItems", "showAllItems", "scaleIconsToFit", "iconSpacing"}


def ensure_logged_out():
    if any(os.getenv(k) for k in ("WAYLAND_DISPLAY", "DISPLAY")) or os.getenv("XDG_SESSION_TYPE") != "tty":
        raise ValueError("Mode darurat hanya dari TTY setelah logout Plasma.")
    if subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", "plasmashell"], capture_output=True).returncode != 1:
        raise ValueError("Tidak dapat memastikan plasmashell sudah berhenti.")


def blocks(text):
    return re.split(r"(?m)(?=^\[)", text)


def values(text, header, keys):
    for block in blocks(text):
        if block.partition("\n")[0] == header:
            return [line for line in block.splitlines()[1:] if line.partition("=")[0] in keys]
    return []


def merge(text, backup, header, keys, drop=None, order=None, widget=None):
    result = []
    found = False
    for block in blocks(text):
        section = block.partition("\n")[0]
        if drop and (section == drop or section.startswith(drop + "[")):
            continue
        if section == header:
            found = True
            lines = [line for line in block.splitlines()[1:] if line.partition("=")[0] not in keys]
            block = "\n".join([section, *values(backup, header, keys), *lines]).rstrip() + "\n\n"
        elif order and section == order:
            def clean(match):
                return "AppletOrder=" + ";".join(i for i in match[1].split(";") if i != str(widget))
            block = re.sub(r"(?m)^AppletOrder=(.*)$", clean, block)
        result.append(block)
    if not found and values(backup, header, keys):
        result.append("\n" + header + "\n" + "\n".join(values(backup, header, keys)) + "\n")
    return "".join(result)


def recover(current, old, folder, config, applets, shell, plugin):
    if current["id"] != old["id"] or any(w["type"] == plugin for w in old["widgets"]):
        raise ValueError("Gunakan backup asli sebelum pemasangan untuk panel yang sama.")
    def tray(p):
        return [w["id"] for w in p["widgets"] if w["type"] == "org.kde.plasma.systemtray"]
    if len(tray(current)) != 1 or tray(current) != tray(old):
        raise ValueError("ID tray berbeda, pemulihan dibatalkan.")
    project = [w["id"] for w in current["widgets"] if w["type"] == plugin]
    if len(project) > 1:
        raise ValueError("Ada lebih dari satu widget HeyDEar.")
    panel = current["id"]
    prefix = f"[Containments][{panel}]"
    entries = {}
    for name in [applets, shell]:
        path = config / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"File tidak reguler {name}")
        text, original = path.read_text(), (folder / name).read_text()
        if name == applets:
            group = f"{prefix}[Applets][{tray(old)[0]}][General]"
            if group not in original:
                raise ValueError("Struktur tray berbeda dari Plasma 6.8")
            widget = project[0] if project else None
            entries[path] = merge(text, original, group, TRAY_KEYS,
                                  f"{prefix}[Applets][{widget}]" if widget else None,
                                  prefix + "[General]" if widget else None, widget)
        else:
            group = f"[PlasmaViews][Panel {panel}][Defaults]"
            entries[path] = merge(text, original, group, {"thickness"})
    for path, content in entries.items():
        with tempfile.NamedTemporaryFile(mode="w", dir=config, delete=False) as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        Path(f.name).replace(path)
