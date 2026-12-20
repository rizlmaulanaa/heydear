"""Move legacy user data to HeyDEar, preserving backups and old paths."""
import argparse
from contextlib import ExitStack
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

MODULES = ("topbar", "launcher", "dock")


def plan(config, state):
    new = state / "heydear"
    old = state / "heyrmos"
    paths = [(old, new)]
    paths.extend((state / f"heyrm-{key}", new / key) for key in MODULES)
    paths.append((config / "heyrmos.ini", config / "heydear.ini"))
    moves = []
    for source, dest in paths:
        if dest.is_symlink():
            raise ValueError(f"Unexpected link at {dest}")
        if source.is_symlink():
            if source.resolve() == dest.resolve() and dest.exists():
                continue
            raise ValueError(f"Unexpected link at {source}")
        if not source.exists():
            continue
        if not (source.is_file() if source.suffix == ".ini" else source.is_dir()):
            raise ValueError(f"Unexpected file type at {source}")
        if dest.exists() or (dest.parent == new and os.path.lexists(old / dest.name)):
            raise ValueError(f"Both locations contain data. Refusing to overwrite {dest}")
        if source.name == "heyrm-topbar":
            update_baseline(source, dest)
        moves.append((source, dest))
    return moves


def update_baseline(source, dest):
    """Keep the original restore point valid without relying on the old alias."""
    path = source / "baseline"
    if path.is_symlink():
        raise ValueError(f"Unexpected link at {path}")
    if not path.exists():
        return None
    original = path.read_bytes()
    folder = Path(original.decode().strip())
    if not folder.is_absolute() or folder.parent != source / "backups" or not (folder/"snapshot.json").is_file():
        raise ValueError(f"Check the original Top Bar backup in {path}")
    snapshot = json.loads((folder / "snapshot.json").read_text())
    for name in ("plasma-org.kde.plasma.desktop-appletsrc", "plasmashellrc"):
        if hashlib.sha256((folder/name).read_bytes()).hexdigest() != snapshot["sha256"][name]:
            raise ValueError(f"Invalid Top Bar backup: {folder/name}")
    return original, str(dest / "backups" / folder.name).encode()


def replace_pointer(path, contents):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        output.write(contents)
    temporary = Path(output.name)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def apply(config, state):
    moves = plan(config, state)
    if not moves:
        return None
    current = state / "heydear"
    legacy = state / "heyrmos"
    with ExitStack() as locks, ExitStack() as undo:
        for directory in (legacy, current):
            lock = directory / "operation.lock"
            if lock.exists() and not directory.is_symlink():
                handle = locks.enter_context(lock.open("rb"))
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if moves != plan(config, state):
            raise ValueError("Paths changed during migration.")
        stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
        state.mkdir(mode=0o700, parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix=f"heydear-data-{stamp}-", dir=state))
        print("Backup", backup, flush=True)
        for source, dest in moves:
            if source.is_dir():
                shutil.copytree(source, backup / source.name, symlinks=True)
            else:
                shutil.copy2(source, backup / source.name)
        (backup/"paths.json").write_text(json.dumps([[str(a), str(b)] for a,b in moves], indent=2))
        for source, dest in moves:
            pointer = update_baseline(source, dest) if source.name == "heyrm-topbar" else None
            if not dest.parent.exists():
                dest.parent.mkdir(mode=0o700)
                undo.callback(dest.parent.rmdir)
            if os.path.lexists(dest):
                raise FileExistsError(dest)
            source.rename(dest)
            undo.callback(dest.rename, source)
            if pointer:
                replace_pointer(dest/"baseline", pointer[1])
                undo.callback(replace_pointer, dest/"baseline", pointer[0])
            source.symlink_to(os.path.relpath(dest, source.parent))
            undo.callback(source.unlink)
            if not source.samefile(dest):
                raise ValueError(f"Could not verify {source}")
        # Already loaded older widgets may read the old filename until the next login.
        old_ini, new_ini = config/"heyrmos.ini", config/"heydear.ini"
        if not os.path.lexists(old_ini):
            config.mkdir(mode=0o700, parents=True, exist_ok=True)
            if not new_ini.exists():
                with new_ini.open("x") as stream:
                    undo.callback(new_ini.unlink)
                    stream.write("[UI]\nlanguage=en\n")
            old_ini.symlink_to(new_ini.name)
            undo.callback(old_ini.unlink)
        if plan(config, state):
            raise ValueError("Migration did not finish.")
        undo.pop_all()
        return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    config = Path(os.getenv("XDG_CONFIG_HOME") or Path.home()/".config")
    state = Path(os.getenv("XDG_STATE_HOME") or Path.home()/".local/state")
    moves = plan(config, state)
    if not moves:
        print("HeyDEar • no migration pending.")
        return
    for source, dest in moves:
        print(source, "→", dest)
    if args.apply:
        apply(config, state)
        print("HeyDEar • migration verified.")
    else:
        print("Check only. No files changed.")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(str(error))
