"""Register the HeyDEar shortcut without changing its desktop ID or existing pins."""
import argparse
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

BASE = Path(__file__).resolve().parent
DATA = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
TARGET = DATA / "applications/io.github.heyrm.controlcenter.desktop"


def entry(root=None, *, legacy=False):
    root = root or BASE.parent
    command = "heyrmos" if legacy else "heydear"
    executable = str(root / command)
    if any(ch in executable for ch in '\n\r'):
        raise ValueError("Unsupported project path")
    for c in ('\\', '"', '$', chr(96)):
        executable = executable.replace(c, '\\' + c)
    executable = executable.replace('%', '%%').replace('\\', '\\\\')
    icon = str(root / "control-center" / (command + ".svg")).replace('\\', '\\\\')
    if legacy:
        title = "Name=HeyrmOS Control Center\nComment=Manage Heyrm Top Bar, Launcher and Dock"
    else:
        title = ("Name=HeyDEar Control Center\nName[id]=Pusat Kontrol HeyDEar\n"
                 "Comment=Manage HeyDEar desktop settings\nComment[id]=Atur tampilan desktop HeyDEar")
    return f"""[Desktop Entry]
Type=Application
{title}
Icon={icon}
Exec="{executable}"
Terminal=false
Categories=Settings;DesktopSettings;
Keywords={"HeyrmOS" if legacy else "HeyDEar"};Plasma;Dock;Launcher;Top Bar;Midnight Glass;
StartupNotify=false
"""


def register(action, target=TARGET):
    new = entry()
    if target.is_symlink():
        sys.exit(f"Another shortcut already exists at {target}")
    if target.exists():
        current = target.read_text()
        roots = [BASE.parent]
        old = BASE.parent.with_name("heyrmos")
        if old.resolve() == BASE.parent:
            roots.append(old)
        # Only migrate the exact entry previously generated for this workspace.
        if current != new and not any(current == entry(r, legacy=True) for r in roots):
            sys.exit(f"Another shortcut already exists at {target}")
        if action == "remove":
            target.unlink()
        elif current != new:
            with NamedTemporaryFile("w", dir=target.parent, delete=False) as out:
                out.write(new)
            tmp = Path(out.name)
            try:
                tmp.chmod(target.stat().st_mode & 0o777)
                tmp.replace(target)
            finally:
                tmp.unlink(missing_ok=True)
    elif action == "install":
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x") as out:
            out.write(new)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install","remove","show"])
    action = parser.parse_args().action
    if action == "show":
        print(entry(), end="")
        return
    register(action)
    print(TARGET)


if __name__ == "__main__":
    main()
