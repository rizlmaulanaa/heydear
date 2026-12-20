"""Load local HeyDEar modules. Only built-in adapters can supply executable commands."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or Path.home()/".config")
DATA = Path(os.getenv("XDG_DATA_HOME") or Path.home()/".local/share")
STATE = Path(os.getenv("XDG_STATE_HOME") or Path.home()/".local/state") / "heydear"


@dataclass(frozen=True)
class Adapter:
    plugin: str
    edge: str
    preference_key: str | None
    updater: str | None
    required_files: tuple[str, ...]


# The order here is the navigation order. Package identity and executable paths
# are trusted controller code. A manifest only supplies presentation data.
ADAPTERS = {
    "topbar": Adapter("io.github.heyrm.midnight", "top", "glassJson", "package",
                      ("scripts/glass.py", "config/midnight.json", "update.sh",
                       "scripts/build-popup.sh", "native/popupeffects.cpp")),
    "launcher": Adapter("io.github.heyrm.launcher", "bottom", None, "installer",
                        ("preview.sh", "scripts/build-blur.sh", "native/launcherblur.cpp",
                         "native/packageremoval.h")),
    "dock": Adapter("io.github.heyrm.dock", "bottom", "styleJson", "installer",
                    ("scripts/editor.py", "scripts/DockEditor.qml")),
}


@dataclass(frozen=True)
class Module:
    key: str
    folder: Path
    name: str
    description: str
    color: str
    guide: str
    off_note: str
    remove_note: str

    @property
    def adapter(self):
        return ADAPTERS[self.key]

    @property
    def plugin(self):
        return self.adapter.plugin

    @property
    def has_editor(self):
        return self.adapter.preference_key is not None

    @property
    def local(self):
        return DATA / "plasma/plasmoids" / self.plugin

    @property
    def preference(self):
        return STATE / (self.key + ".json")

    def control_command(self, action, restore=False):
        if action not in ("install", "remove", "enable", "disable", "update", "save"):
            return self.command(action)
        if action == "update" and not self.adapter.updater:
            raise ValueError("This module does not support package updates.")
        cmd = [sys.executable, "-B", str(ROOT/"control-center/lifecycle.py"), self.key, action]
        if restore:
            cmd.append("--restore")
        return cmd

    def command(self, action):
        commands = {
            "check": ["install.sh", "--dry-run"],
            "install": ["install.sh", "--apply"],
            "backup": ["backup.sh"],
            "remove": ["uninstall.sh"],
        }
        if not self.has_editor:
            commands["preview"] = ["preview.sh"]
        if self.adapter.edge == "top":
            commands.update(remove=["uninstall.sh", "--apply"],
                            plan_remove=["uninstall.sh", "--dry-run"])
        if self.adapter.updater == "package":
            # update.sh --apply also prompts for reload. The UI separates these operations.
            commands.update(update=[sys.executable, "-B", "scripts/topbar.py", "update", "--apply"],
                            plan_update=["update.sh", "--dry-run"])
        elif self.adapter.updater == "installer":
            commands.update(update=commands["install"], plan_update=commands["check"])
        if action not in commands:
            raise ValueError(f"Unsupported action for {self.key}: {action}")
        cmd = commands[action].copy()
        cmd[0] = str(self.folder / cmd[0])
        return cmd


def load_module(folder, key, adapter):
    spec = json.loads((folder / "module.json").read_text(encoding="utf-8"))
    fields = {"name", "description", "color", "guide", "off_note", "remove_note"}
    if (not isinstance(spec, dict) or set(spec) != fields | {"schema", "key"}
            or type(spec["schema"]) is not int or spec["schema"] != 1 or spec["key"] != key
            or not all(isinstance(spec[k], str) for k in fields)
            or not all(spec[k].strip() for k in fields - {"remove_note"})
            or not re.fullmatch(r"#[a-fA-F0-9]{6}", spec["color"])):
        raise ValueError("module.json")
    pkg = folder / "plasmoids" / adapter.plugin
    metadata = json.loads((pkg / "metadata.json").read_text(encoding="utf-8"))
    plugin = metadata["KPlugin"]
    if (metadata["KPackageStructure"] != "Plasma/Applet" or plugin["Id"] != adapter.plugin
            or not isinstance(plugin["Version"], str) or not plugin["Version"].strip()):
        raise ValueError("metadata.json")
    files = ("install.sh", "backup.sh", "uninstall.sh", f"scripts/{key}.py",
             "scripts/plasma.js", *adapter.required_files)
    for name in files:
        path = folder / name
        if not path.is_file() or (name.endswith(".sh") and not os.access(path, os.X_OK)):
            raise ValueError(name)
    if not (pkg / "contents/ui/main.qml").is_file():
        raise ValueError("main.qml")
    return Module(key, folder, **{k: spec[k] for k in fields})


def discover(root=ROOT):
    modules, unavailable = [], []
    for key, adapter in ADAPTERS.items():
        folder = root / ("heydear-" + key)
        if not folder.exists() and not (DATA / "plasma/plasmoids" / adapter.plugin).exists():
            continue
        try:
            modules.append(load_module(folder, key, adapter))
        except (OSError, ValueError, KeyError, TypeError) as error:
            unavailable.append(folder.name)
            print(f"{folder.name}: {error}", file=sys.stderr)
    return tuple(modules), tuple(unavailable)


MODULES, UNAVAILABLE = discover()
BY_KEY = {m.key: m for m in MODULES}
