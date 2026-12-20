"""Run an isolated Launcher without sibling modules. Never use the live session bus."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]


def command(*args, **kwargs):
    proc = subprocess.run([sys.executable, "-B", *args], text=True, capture_output=True, timeout=90, **kwargs)
    assert proc.returncode == 0, (proc.stdout, proc.stderr)
    return proc.stdout


with TemporaryDirectory() as work:
    base = Path(work)
    for key in ("CONFIG", "STATE", "DATA", "CACHE"):
        (base / key).mkdir()
        os.environ[f"XDG_{key}_HOME"] = str(base / key)
    panel = base / "panel.json"
    os.environ.update(DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null", QT_QPA_PLATFORM="offscreen",
                      QT_QUICK_BACKEND="software", HEYRM_TEST_PANEL=str(panel),
                      PATH=str(base) + os.pathsep + os.environ["PATH"])
    cc = base / "control-center"
    shutil.copytree(root / "control-center", cc)
    config = base / "CONFIG"
    (config / "plasma-org.kde.plasma.desktop-appletsrc").write_text(
        "[Containments][9]\nplugin=org.kde.panel\nlocation=4\n"
        "[Containments][9][Applets][11]\nplugin=org.kde.plasma.kickoff\n"
        "[Containments][9][Applets][12]\nplugin=org.kde.plasma.icontasks\n")
    (config / "plasmashellrc").write_text("[PlasmaViews][Panel 9][Defaults]\nthickness=42\n")
    native = [{"type": "org.kde.plasma.kickoff", "id": 11}, {"type": "org.kde.plasma.icontasks", "id": 12}]
    panel.write_text(json.dumps([dict(location="bottom", id=9, height=42, screen=0, floating=True,
                                      hiding="none", items=native, counter=20)]))
    assert "Navigation" in command(cc/"check.py")
    folder = base / "heydear-launcher"
    shutil.copytree(root / folder.name, folder)
    assert "Navigation" in command(cc/"check.py")
    shutil.copy(cc / "tests/panel.js", base / "qdbus6")
    (base / "qdbus6").chmod(0o700)
    sys.path.insert(0, str(cc))
    from registry import MODULES, BY_KEY, discover
    import reload as prompts
    from lifecycle import operation_lock
    from reports import report

    assert list(BY_KEY) == ["launcher"]
    module, = MODULES
    assert module.local.is_relative_to(base)
    command(cc/"lifecycle.py", "launcher", "install")
    assert module.local.is_dir()
    session = json.loads(panel.read_text())[0]
    assert [w["type"] for w in session["items"]] == [w["type"] for w in native] + [module.plugin]
    print("OK • empty Control Center, Launcher-only GUI, check and isolated package install")

    # Use the real backup script and panel fixture. Intercept every systemctl call.
    calls = []
    backup_fails = False
    real_run = subprocess.run

    def simulated(args, *pos, **kwargs):
        if args[0] == "systemctl":
            calls.append(args[2])
            assert args[3] == prompts.SERVICE
            return subprocess.CompletedProcess(args, 0, stdout="901\n")
        if args[0] == str(folder / "backup.sh"):
            calls.append("backup")
            if backup_fails:
                raise subprocess.CalledProcessError(1, args)
        return real_run(args, *pos, **kwargs)

    with patch("subprocess.run", side_effect=simulated):
        with patch("builtins.input", side_effect=AssertionError("unexpected prompt")):
            prompts.run(module, check=True)
            prompts.run(check=True)
        with patch("builtins.input", return_value="no"):
            prompts.run(module)
        with patch("builtins.input", side_effect=EOFError):
            prompts.run(module)
        assert calls == ["show"] * 4
        with patch("builtins.input", return_value="yes"):
            with operation_lock():
                try:
                    prompts.run(module)
                except RuntimeError as error:
                    assert "in progress" in str(error)
                else:
                    raise AssertionError("overlapping operation")
            with patch.object(prompts, "active_session", side_effect=[("901", {"launcher": ("1", 9, 21)}), ("902", {"launcher": ("1", 9, 21)})]):
                try:
                    prompts.run(module)
                except RuntimeError as error:
                    assert "Settings changed" in str(error)
                else:
                    raise AssertionError("stale prompt")
            with patch.object(prompts, "inventory", return_value=[]):
                try:
                    prompts.run(module)
                except RuntimeError as error:
                    assert "Connect" in str(error)
                else:
                    raise AssertionError("missing widget")
        assert set(calls) == {"show"}
        backup_fails = True
        with patch("builtins.input", return_value="yes"):
            try:
                prompts.run(module)
            except subprocess.CalledProcessError:
                assert "restart" not in calls
            else:
                raise AssertionError("backup failure did not stop reload")
        backup_fails = False
        with patch("builtins.input", return_value="ya"):
            prompts.run()
        assert calls[-4:] == ["show", "show", "backup", "restart"]
        assert list((base/"STATE/heydear/launcher").glob("*/panels.json"))
    assert "Ketik ya" in report("Back up panel settings and restart Plasma Shell? Type yes to continue [no]", "id")
    command(cc/"lifecycle.py", "launcher", "remove")
    assert not module.local.exists()
    assert [w["id"] for w in json.loads(panel.read_text())[0]["items"]] == [11, 12]
    print("OK • independent reload, cancellation, lock, stale prompt, backup before simulated restart, uninstall")

    # A partial module or a malformed manifest cannot take down another module.
    for key in ("dock", "topbar"):
        extra = base / ("heydear-" + key)
        shutil.copytree(root / extra.name, extra)
        assert {m.key for m in discover()[0]} == {key, "launcher"}
        package = next((extra/"plasmoids").glob("*/metadata.json"))
        package.rename(extra/"metadata.invalid")
        with patch("sys.stderr"):
            assert discover() == (MODULES, (extra.name,))
        (extra/"metadata.invalid").rename(package)
        manifest = extra / "module.json"
        data = json.loads(manifest.read_text())
        data["command"] = "unsupported"
        manifest.write_text(json.dumps(data))
        with patch("sys.stderr"):
            available, skipped = discover()
        assert available == MODULES and skipped == (extra.name,)
        shutil.rmtree(extra)
    print("OK • optional module combinations and invalid manifests isolated")
