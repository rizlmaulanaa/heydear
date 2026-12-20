"""Regression tests for the HeyrmOS data migration. All writes stay in a temporary XDG tree."""
from pathlib import Path
from tempfile import TemporaryDirectory
import fcntl
import hashlib
import json
import os
import sys
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "control-center"))
import migrate


def expect_error(error, fn, *args):
    try:
        fn(*args)
    except error:
        return
    raise AssertionError(f"Expected {error.__name__}")


def fixture(folder):
    config = folder/"config"
    state = folder/"state"
    config.mkdir(parents=True)
    (config/"heyrmos.ini").write_text("[UI]\nlanguage=id\n[Other]\nkeep=true\n")
    (state/"heyrmos").mkdir(parents=True)
    (state/"heyrmos/topbar.json").write_text('{"linked":true}')
    (state/"heyrmos/operation.lock").touch()
    for name in migrate.MODULES:
        (state/f"heyrm-{name}").mkdir()
        (state/f"heyrm-{name}/keep").write_text(name)
    initial = state/"heyrm-topbar/backups/initial"
    initial.mkdir(parents=True)
    (state/"heyrm-topbar/baseline").write_text(str(initial))
    hashes = {}
    for name in ("plasma-org.kde.plasma.desktop-appletsrc", "plasmashellrc"):
        (initial/name).write_text("old")
        hashes[name] = hashlib.sha256(b"old").hexdigest()
    (initial/"snapshot.json").write_text(json.dumps({"sha256": hashes}))
    return config, state


with TemporaryDirectory() as work:
    base = Path(work)
    assert not migrate.apply(base/"unused", base/"clean")
    assert not (base/"clean").exists()
    c, s = fixture(base/"collision")
    (c/"heydear.ini").write_text("new")
    expect_error(ValueError, migrate.apply, c, s)
    assert (c/"heydear.ini").read_text() == "new"
    assert not (s/"heydear").exists()
    (c/"heydear.ini").unlink()
    (s/"heydear").mkdir()
    expect_error(ValueError, migrate.apply, c, s)
    (s/"heydear").rmdir()
    with (s/"heyrmos/operation.lock").open("r") as locked:
        fcntl.flock(locked, fcntl.LOCK_EX)
        expect_error(BlockingIOError, migrate.apply, c, s)
    (s/"heyrm-topbar/backups/initial/plasmashellrc").write_text("damaged")
    expect_error(ValueError, migrate.apply, c, s)
    assert not (s/"heydear").exists()
    print("OK • fresh install, conflicting data, operation lock and damaged restore point")

    c, s = fixture(base/"interrupt")
    symlink = Path.symlink_to

    def fail_late(path, *args, **kwargs):
        if path.name == "heyrmos.ini":
            raise OSError("simulated failure")
        symlink(path, *args, **kwargs)

    with patch.object(Path, "symlink_to", fail_late):
        expect_error(OSError, migrate.apply, c, s)
    assert not (s/"heydear").exists() and not (c/"heydear.ini").exists()
    assert (s/"heyrm-topbar/baseline").read_text() == str(s/"heyrm-topbar/backups/initial")
    assert len(migrate.plan(c, s)) == 5
    print("OK • automatic rollback when a late operation fails")

    c, s = fixture(base/"default")
    (c/"heyrmos.ini").unlink()
    migrate.apply(c, s)
    assert "language=en" in (c/"heydear.ini").read_text()
    assert (c/"heyrmos.ini").samefile(c/"heydear.ini")

    c, s = fixture(base/"settings")
    old_ini = (c/"heyrmos.ini").read_bytes()
    backup = migrate.apply(c, s)
    assert backup.stat().st_mode & 0o077 == 0
    assert (backup/"heyrmos.ini").read_bytes() == old_ini == (c/"heydear.ini").read_bytes()
    assert (s/"heydear/topbar/baseline").read_text() == str(s/"heydear/topbar/backups/initial")
    assert (s/"heyrmos").samefile(s/"heydear")
    assert not migrate.apply(c, s)
    for key in migrate.MODULES:
        assert (s/f"heyrm-{key}").samefile(s/"heydear"/key)
        assert (s/"heydear"/key/"keep").read_text() == key
        (s/f"heyrm-{key}").unlink()
    (s/"heyrmos").unlink()
    (c/"heyrmos.ini").unlink()
    assert not migrate.plan(c, s)
    print("OK • preserved settings, baseline, aliases, repeat migration and independence from aliases")

    os.environ.update(XDG_STATE_HOME=str(s), XDG_CONFIG_HOME=str(c), XDG_CACHE_HOME=str(base/"cache"),
                      XDG_DATA_HOME=str(base/"data"), QT_QPA_PLATFORM="offscreen",
                      DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null")
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlEngine, QQmlComponent
    from registry import MODULES, STATE
    from i18n import language, choose
    from reports import saved_language

    assert STATE == s/"heydear"
    assert len(MODULES) == 3 and language() == saved_language() == "id"
    app = QGuiApplication([])
    engine = QQmlEngine()
    for code in ("id", "en", "id"):
        assert choose(code) and language() == saved_language() == code
        for mod in MODULES:
            source = next(mod.folder.rglob("Language.qml"))
            component = QQmlComponent(engine, QUrl.fromLocalFile(str(source)))
            assert component.isReady(), component.errorString()
            language_component = component.create()
            assert language_component.property("indonesian") == (code == "id"), (code, mod.key)
    assert "keep=true" in (c/"heydear.ini").read_text()
    assert not (c/"heyrmos.ini").exists()
    print("OK • Control Center, CLI and all three QML language readers, ID → EN → ID")
