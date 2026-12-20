"""Test the HeyDEar rename. Optionally pass an unmodified old project for KPackage upgrades."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/"control-center"))


def packages(old, base):
    for key in ("topbar", "dock", "launcher"):
        sys.path.insert(0, str(root/f"heydear-{key}"/"scripts"))
    import topbar, launcher, dock
    from registry import MODULES
    from modules import Status, pending_updates
    for mod in MODULES:
        assert mod.local.is_relative_to(base)
        previous = old / mod.folder.name
        if not previous.is_dir():
            previous = old / ("heyrm-" + mod.key)
        shutil.copytree(previous/"plasmoids"/mod.plugin, mod.local)
        assert Status(mod, None, False).newer() or mod.key == "dock"
    assert len(pending_updates()) >= 2
    assert topbar.package_action() == "upgrade"
    point = topbar.backup()
    topbar.ensure_package(point)
    assert topbar.package_action() == "keep" and (point/topbar.PLUGIN).is_dir()
    for api in (launcher, dock):
        if api.unchanged():
            continue
        assert api.needs_upgrade()
        point = api.backup(api.from_disk())
        api.upgrade(point)
        assert api.unchanged() and not api.needs_upgrade()
        assert api.fingerprint(point/api.ID) in api.PREVIOUS
        edited = api.PACKAGE/"local-edit.txt"
        edited.write_text("local")
        try:
            api.needs_upgrade()
        except ValueError:
            assert edited.read_text() == "local"
        else:
            raise AssertionError("Unexpectedly accepted edited package")
        edited.unlink()
    assert not pending_updates()
    for mod in MODULES:
        assert mod.plugin in (mod.local/"metadata.json").read_text()
        assert "HeyDEar" in (mod.local/"metadata.json").read_text()
    print("OK • KPackage upgrades with original IDs, backups, repeat checks and local edit protection")


with TemporaryDirectory() as name:
    base = Path(name)
    for key in ("DATA", "STATE", "CACHE", "CONFIG"):
        (base/key).mkdir()
        os.environ["XDG_"+key+"_HOME"] = str(base/key)
    os.environ.update(DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null", QT_QPA_PLATFORM="offscreen")
    import menu

    target = menu.TARGET
    assert target.is_relative_to(base)
    target.parent.mkdir()
    target.write_text(menu.entry(legacy=True))
    menu.register("install")
    menu.register("install")
    assert target.read_text() == menu.entry()
    assert "Name=HeyDEar Control Center" in target.read_text()
    assert list(target.parent.glob("*.desktop")) == [target]
    if shutil.which("desktop-file-validate"):
        subprocess.run(["desktop-file-validate", str(target)], check=True)
    target.write_text(menu.entry(legacy=True) + "# custom\n")
    try:
        menu.register("install")
    except SystemExit:
        assert target.read_text().endswith("# custom\n")
    else:
        raise AssertionError("Changed a customized shortcut")
    print("OK • safe shortcut migration and stable desktop ID")
    if len(sys.argv) > 1:
        (base/"CONFIG/plasma-org.kde.plasma.desktop-appletsrc").write_text("[Containments]\n")
        (base/"CONFIG/plasmashellrc").write_text("[PlasmaViews]\n")
        packages(Path(sys.argv[1]), base)
