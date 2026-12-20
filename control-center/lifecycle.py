"""Control one HeyDEar module in the current Plasma session."""
import argparse
import configparser
from contextlib import contextmanager
import fcntl
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from modules import LIVE, Status, parse_live
from registry import BY_KEY, STATE


def require(test, message):
    if not test:
        raise RuntimeError(message)


def inventory():
    output = subprocess.check_output(LIVE, text=True, timeout=15)
    return parse_live(output)


def adapter(mod):
    sys.path.insert(0, str(mod.folder / "scripts"))
    return importlib.import_module(mod.key)


def original_height(api, panel):
    baseline = api.STATE / "baseline"
    if not baseline.is_file():
        return panel["height"]
    original = api.snapshot(Path(baseline.read_text().strip()))
    require(panel["id"] == original["id"] and original["height"] > 0,
            "This backup does not belong to the selected top panel.")
    return original["height"]


def switch_top(api, panel, enable, settings, height):
    if enable:
        api.configure(panel, settings)
    else:
        api.change("disable", panel)
        paused = api.wait_for(panel, "off")
        api.change("pausedHeight", paused, height=height)


def switch_bottom(api, panel, enable):
    widget_id = api.custom(panel)["id"]
    api.evaluate("enable" if enable else "disable", panel)
    for _ in range(32):
        current = api.target(api.evaluate())
        widget = api.custom(current)
        require(current["id"] == panel["id"] and widget and widget["id"] == widget_id,
                "Panel or widget changed during activation.")
        if widget["enabled"] == enable and widget["attached"] == enable:
            return
        time.sleep(.25)
    raise RuntimeError("Plasma did not confirm the switch. Exit Edit Mode and refresh.")


def switch(mod, before, enable):
    require(before.switchable, "Widget is not ready. Refresh and check setup.")
    if before.connected == enable:
        return
    api = adapter(mod)
    top = mod.adapter.edge == "top"
    read = (lambda: api.evaluate("inspect")) if top else api.evaluate
    select = api.select if top else api.target
    panels = read()
    panel = select(panels)
    widget = api.custom(panel)
    require(widget and panel["id"] == before.data["panelId"] and widget["id"] == before.data["widgetId"],
            "The selected panel changed. Refresh and try again.")
    if top:
        api.validate_panel(panel)
        settings = json.loads(widget["settings"])
        require(isinstance(settings, dict) and isinstance(settings.get("panelHeight"), int)
                and 32 <= settings["panelHeight"] <= 96, "Invalid top bar profile.")
        height = original_height(api,panel) if not enable else panel["height"]
    def apply(target, desired):
        if top:
            switch_top(api,target,desired,settings,height)
        else:
            switch_bottom(api,target,desired)
    try:
        apply(panel, enable)
        result = Status(mod,inventory(),True)
        require(result.switchable and result.connected == enable and
                result.data["widgetId"] == widget["id"], "Widget state could not be verified.")
        if top:
            api.verify(panels,settings["panelHeight"] if enable else height,True)
    except Exception:
        current = select(read())
        existing = api.custom(current)
        if current["id"] == panel["id"] and existing and existing["id"] == widget["id"]:
            print("Restoring the previous state…", flush=True)
            apply(current, not enable)
        raise


def keep_preferences(mod, before):
    key = mod.adapter.preference_key
    if not key or not before.data:
        return
    value = before.data.get(key)
    if not value:
        mod.preference.unlink(missing_ok=True)
        return
    require(isinstance(json.loads(value),dict), "Invalid appearance preferences.")
    temp = mod.preference.with_suffix(".tmp")
    temp.write_text(value)
    temp.replace(mod.preference)


def restore_preferences(mod, current, value):
    api = adapter(mod)
    if mod.adapter.edge == "top":
        panel = api.select(api.evaluate("inspect"))
        widget = api.custom(panel)
        require(widget and widget["id"] == current.data["widgetId"], "Top Bar changed.")
        api.change("glass",panel,settings=widget["settings"],glass=value)
    else:
        panel = api.target(api.evaluate())
        require(api.custom(panel)["id"] == current.data["widgetId"], "Dock changed.")
        api.evaluate("style",panel,value)
    result = Status(mod,inventory(),True)
    require(result.data.get(mod.adapter.preference_key) == value,
            "Module installed, but Plasma did not confirm the appearance settings.")
    print("Previous appearance restored.")


def save_appearance(mod, current, request):
    key = mod.adapter.preference_key
    expected = request["before"]
    value = request["value"]
    require(key and current.connected and current.installed and isinstance(value,str)
            and (not value or isinstance(json.loads(value),dict)), "Invalid appearance preferences.")
    stale = "Settings changed. Refresh and try again."
    require(all(expected[k] == current.data[k] for k in ("panelId","widgetId",key,"settingsJson")), stale)
    api = adapter(mod)
    if mod.adapter.edge == "top":
        import glass
        panels = api.evaluate("inspect")
        panel = api.select(panels)
        widget = api.custom(panel)
        require(panel["id"] == expected["panelId"] and widget and widget["id"] == expected["widgetId"]
                and widget["glass"] == expected[key] and widget["settings"] == expected["settingsJson"], stale)
        glass.save(panels, value, glass.older_cache())
    else:
        import editor
        panel = api.target(api.evaluate())
        widget = api.custom(panel)
        require(panel["id"] == expected["panelId"] and widget and widget["id"] == expected["widgetId"]
                and widget["style"] == expected[key], stale)
        editor.save(panel, value)


@contextmanager
def operation_lock():
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (STATE/"operation.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another module operation is already in progress.") from error
        yield


def check_edit_mode():
    mode = subprocess.check_output(LIVE[:3]+["org.freedesktop.DBus.Properties.Get",
                                   "org.kde.PlasmaShell","editMode"],text=True,timeout=10)
    require(mode.strip().lower()=="false", "Exit Plasma Edit Mode before changing modules.")


def manage(mod, action, restore=False):
    check_edit_mode()
    require(action != "update" or mod.adapter.updater, "This module does not support package updates.")
    before = Status(mod,inventory(),True)
    require(not before.present or before.data, "Multiple widgets detected. Check setup first.")
    if action == "save":
        save_appearance(mod, before, json.load(sys.stdin))
        return
    if action in ("enable","disable"):
        switch(mod,before,action=="enable")
        return
    if action == "remove":
        keep_preferences(mod,before)
    value = None
    if action=="install" and restore and before.can_restore:
        value = mod.preference.read_text()
        require(isinstance(json.loads(value),dict), "Saved appearance is invalid. Uncheck Restore and retry.")
    # Delegate package checks, panel validation, backup and rollback to each installer.
    cmd = mod.command(action)
    result = subprocess.run(cmd,cwd=mod.folder)
    require(result.returncode==0, "The module command did not complete.")
    after = Status(mod,inventory(),True)
    if action=="remove":
        require(not after.present, "Plasma still reports a widget on this panel.")
        require(not after.installed, "Widget detached. The local package was retained. Check the output above.")
        print(f"{mod.name} uninstalled. Install is available from Overview.")
    else:
        require(after.installed and after.connected, "Refresh to check the module connection.")
        if value:
            restore_preferences(mod,after,value)
        print(f"{mod.name} is active.")


if __name__=="__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("module", choices=BY_KEY)
    parser.add_argument("action",choices=["enable","disable","remove","install","update","save"])
    parser.add_argument("--restore",action="store_true")
    args = parser.parse_args()
    try:
        with operation_lock():
            manage(BY_KEY[args.module],args.action,args.restore)
    except (OSError,RuntimeError,ValueError,KeyError,TypeError,subprocess.SubprocessError,configparser.Error) as error:
        sys.exit(str(error))
