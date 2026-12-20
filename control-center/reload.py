"""Interactive Plasma Shell reload for the entire HeyDEar session."""
import argparse
import os
import subprocess
import sys
import time

from lifecycle import check_edit_mode, inventory, operation_lock, require
from modules import Status, pending_updates
from registry import BY_KEY, MODULES
from reports import log, report

SERVICE = "plasma-plasmashell.service"


def active_session(module):
    check_edit_mode()
    pid = subprocess.check_output(
        ["systemctl", "--user", "show", SERVICE, "--property=MainPID", "--value"],
        text=True, timeout=10).strip()
    require(pid.isdigit() and int(pid) > 0, "No active Plasma Shell service.")
    widgets = connected_widgets(inventory())
    if module is not None:
        require(module.key in widgets and widgets[module.key][0], "Connect the widget first.")
    require(any(version for version, _, _ in widgets.values()), "Activate a HeyDEar module first.")
    return pid, widgets


def connected_widgets(records):
    result = {}
    for mod in MODULES:
        status = Status(mod, records, True)
        if status.connected:
            result[mod.key] = (status.version, status.data["panelId"], status.data["widgetId"])
    return result


def verify(expected):
    # The session bus may be available before all panels have loaded.
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            if expected.items() <= connected_widgets(inventory()).items():
                log("Plasma reloaded. Previously active widgets are connected.")
                return
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        time.sleep(0.4)
    raise RuntimeError("Could not verify all widgets after reload. Refresh Control Center.")


def run(module=None, check=False):
    original = active_session(module)
    widgets = original[1]
    for key, (version, _, _) in widgets.items():
        log(BY_KEY[key].name, version)
    # Every module backs up both Plasma configuration files. Take one snapshot.
    backup = module or next(BY_KEY[key] for key, value in widgets.items() if value[0])
    pending = pending_updates()
    if pending:
        log("Updates available •", ", ".join(pending))
        log("Select Update in Control Center first. Reloading Plasma only reads installed packages.")
    if check:
        log("Check complete. No changes made.")
        return
    log("The desktop and panels will briefly disappear. Applications will stay open.")
    try:
        answer = input(report("Back up panel settings and restart Plasma Shell? Type yes to continue [no]") + " ")
    except EOFError:
        answer = ""
    if answer.strip().lower() not in ("yes", "ya"):
        log("Canceled. Plasma Shell was not restarted.")
        return
    # Do not hold the shared operation lock while somebody reads the prompt.
    with operation_lock():
        require(active_session(module) == original, "Settings changed. Refresh and try again.")
        subprocess.run(backup.command("backup"), cwd=backup.folder, timeout=45, check=True)
        subprocess.run(["systemctl", "--user", "restart", SERVICE], timeout=60, check=True)
        verify(widgets)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("module", nargs="?", choices=BY_KEY)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        run(BY_KEY.get(args.module), args.check)
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError, KeyboardInterrupt) as error:
        sys.exit(report(str(error) or "Interrupted."))
