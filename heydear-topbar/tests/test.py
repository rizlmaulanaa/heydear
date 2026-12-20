import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import topbar as t

baseline = t.STATE / "baseline"
p = t.disk_panels()
subprocess.run(["node", "tests/panel.js"], input=json.dumps(p), text=True, check=True)
with tempfile.TemporaryDirectory() as d:
    t.STATE = Path(d)
    a = t.backup()
    b = t.backup()
    assert a != b
    assert t.snapshot(a) == t.select(p)
    for file in [t.SHELL, t.APPLETS]:
        assert (a / file).read_bytes() == (t.CONFIG / file).read_bytes()
    (a / t.SHELL).write_text("")
    try:
        t.snapshot(a)
        raise AssertionError("corrupt backup accepted")
    except ValueError:
        pass
    t.options(t.DEFAULT)
    for k,v in [("opacity",1.1), ("radius",-1), ("visibleTray",[1]), ("top",24)]:
        invalid = json.loads(t.DEFAULT.read_text())
        invalid[k] = v
        f = Path(d) / "invalid.json"
        f.write_text(json.dumps(invalid))
        try:
            t.options(f)
            raise AssertionError(k)
        except ValueError:
            pass
print("Snapshot and configuration validation passed")

import recovery
import shutil
with tempfile.TemporaryDirectory() as d:
    testdir = Path(d)
    t.STATE = testdir / "state"
    # Recovery needs a pre-installation snapshot when testing an active setup.
    base = Path(baseline.read_text().strip()) if t.custom(t.select(p)) else t.backup()
    old = t.snapshot(base)
    for name in [t.SHELL, t.APPLETS]:
        shutil.copy2(base / name, testdir / name)
    before = t.disk_panels(testdir)
    header = f'[Containments][{old["id"]}]'
    tray = next(w["id"] for w in old["widgets"] if w["type"] == "org.kde.plasma.systemtray")
    source = testdir / t.APPLETS
    rc = source.read_text()
    uid = max(map(int, t.re.findall(r"\[Applets\]\[(\d+)\]", rc))) + 1
    rc = rc.replace(header + "[General]\nAppletOrder=", header + "[General]\nAppletOrder=" + str(uid) + ";")
    rc = rc.replace(f"{header}[Applets][{tray}][General]\n",f"{header}[Applets][{tray}][General]\nshowAllItems=false\n")
    rc += f"\n{header}[Applets][{uid}]\nplugin={t.PLUGIN}\n"
    source.write_text(rc)
    shell = testdir / t.SHELL
    group = f'[PlasmaViews][Panel {old["id"]}][Defaults]'
    shell.write_text(recovery.merge(shell.read_text(), group+"\nthickness=42\n",group,{"thickness"}))
    current = t.select(t.disk_panels(testdir))
    assert t.custom(current) and current["height"] == 42
    recovery.recover(current, old, base, testdir, t.APPLETS, t.SHELL, t.PLUGIN)
    assert before == t.disk_panels(testdir)
    for name in [t.APPLETS,t.SHELL]:
        assert dict(t.load_ini(testdir / name)) == dict(t.load_ini(base / name))
    print("Scoped offline recovery of actual configuration copies passed")
