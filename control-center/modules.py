"""Read-only inventory and status of the available HeyDEar modules."""
import configparser
import json
import re

from registry import CONFIG, MODULES, STATE

APPLETS = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"


def read_json(value):
    try:
        obj = json.loads(value)
        return obj if isinstance(obj, dict) else {}
    except (TypeError, ValueError):
        return {}


def version(directory):
    try:
        return read_json((directory / "metadata.json").read_text())["KPlugin"]["Version"]
    except (KeyError, OSError, TypeError, UnicodeError):
        return ""


IDS = [m.plugin for m in MODULES]
KEYS = ["runToken", "ack", "enabled", "attached", "glassJson", "settingsJson", "styleJson"]
# One read per refresh, restricted to HeyDEar widgets. No timers or shell polling.
SCRIPT = """
(function(ids, keys) {
    var records = [], all = panels()
    for (var i = 0; i < all.length; i++) {
        var panel = all[i], widgets = panel.widgets()
        for (var j = 0; j < widgets.length; j++) {
            var w = widgets[j]
            if (ids.indexOf(w.type) === -1) continue
            w.currentConfigGroup = ["General"]
            var data = {plugin:w.type, edge:panel.location, screen:panel.screen, panelId:panel.id, widgetId:w.id}
            for (var k = 0; k < keys.length; k++)
                data[keys[k]] = String(w.readConfig(keys[k], keys[k] === "attached" || keys[k] === "enabled" ? false : ""))
            records.push(data)
        }
    }
    print("HEYRM_CC " + JSON.stringify(records))
})(%s,%s)
""" % (json.dumps(IDS), json.dumps(KEYS))
LIVE = ["qdbus6", "org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell.evaluateScript", SCRIPT]


def parse_live(text):
    for line in text.splitlines():
        if "HEYRM_CC " in line:
            data = json.loads(line.split("HEYRM_CC ", 1)[1])
            if isinstance(data, list) and all(isinstance(r, dict) for r in data):
                return data
    raise ValueError("Plasma returned no inventory")


def saved():
    cfg = configparser.RawConfigParser(strict=False, delimiters=("=",), allow_no_value=True)
    with APPLETS.open() as stream:
        cfg.read_file(stream)
    items = []
    for section in cfg.sections():
        match = re.fullmatch(r"(Containments\]\[\d+)\]\[Applets\]\[\d+", section)
        if not match or cfg[section].get("plugin") not in IDS:
            continue
        edge = cfg.get(match[1], "location", fallback="")
        # KConfig can omit false values when they match the widget defaults.
        item = {key: cfg.get(section+"][Configuration][General", key,
                             fallback="false" if key in ("attached", "enabled") else "")
                for key in KEYS}
        item.update(plugin=cfg[section]["plugin"], edge={"3":"top","4":"bottom"}.get(edge, "other"))
        items.append(item)
    return items


def percentages(numbers, length):
    if isinstance(numbers, list) and len(numbers) == length and all(
            isinstance(n, int) and 0 <= n <= 100 for n in numbers):
        return "  /  ".join(str(n)+"%" for n in numbers)
    return "Profile default"


class Status:
    def __init__(self, module, inventory, live):
        self.module = module
        self.source = version(module.folder / "plasmoids" / module.plugin)
        self.version = version(module.local)
        self.installed = module.local.exists()
        matches = [item for item in (inventory or []) if item.get("plugin") == module.plugin]
        self.present = bool(matches)
        self.data = data = matches[0] if len(matches) == 1 else {}
        expected = module.adapter.edge
        self.edge = data.get("edge", expected)
        if expected == "top":
            token = data.get("runToken")
            disabled = token == "off" and data.get("ack") == "off"
            connected = bool(token and token != "off" and data.get("ack") == token)
        else:
            disabled = all(str(data.get(k)).lower() == "false" for k in ("attached","enabled"))
            connected = all(str(data.get(k)).lower() == "true" for k in ("attached","enabled"))
        valid = bool(data and self.edge == expected and data.get("screen", 0) != -1)
        self.connected = connected and valid
        self.disabled = disabled and valid
        self.switchable = bool(self.version and (self.disabled or self.connected))
        self.can_restore = (not self.present and module.has_editor
                            and module.preference.is_file())
        if not self.installed and not matches:
            self.label = "Not installed"
        elif not self.version or len(matches) > 1:
            self.label = "Check setup"
        elif inventory is None:
            self.label = "Installed"
        elif self.disabled:
            self.label = "Inactive" if live else "Off (saved)"
        elif not self.connected:
            self.label = "Disconnected" if live else "Check setup"
        else:
            self.label = "Active" if live else "Installed"
        self.update = bool(module.adapter.updater and self.version and self.source and self.version != self.source
                           and self.connected and self.newer())

    def newer(self):
        def parts(v):
            return tuple(map(int, re.findall(r"\d+", v)))
        return parts(self.source) > parts(self.version)

    def details(self):
        data = self.data
        rows = [("Installed version", self.version or "—"), ("Project version", self.source or "Unavailable"),
                ("Panel" if data else "Target panel", self.edge.capitalize())]
        if not data:
            return rows
        if self.module.key == "topbar":
            glass = read_json(data.get("glassJson"))
            cfg = read_json(data.get("settingsJson"))
            default = cfg.get("opacity")
            fallback = [round(default*100)]*3 if isinstance(default,(float,int)) else None
            rows += [("Height when active", str(cfg.get("panelHeight","—"))+" px"),
                     ("Workspace  /  Clock  /  Tray", percentages(glass.get("opacity",fallback), 3)),
                     ("Calendar  /  Tray popup", percentages(glass.get("popupOpacity", [88,88]), 2))]
        elif self.module.key == "dock":
            style = read_json(data.get("styleJson"))
            rows += [("Opacity", str(style.get("opacity",62))+"%"),
                     ("Corner radius", str(style.get("radius",16))+" px"),
                     ("Window indicators", "On" if style.get("indicators",True) else "Off")]
        elif self.disabled:
            rows.append(("Click the app grid", "KDE Kickoff"))
        else:
            rows += [("Open HeyDEar Launcher", "Click the app grid"), ("Open KDE Kickoff", "Shift + click")]
        return rows


def pending_updates():
    """Compare disk versions even if a module is not active in this session."""
    pending = []
    for mod in MODULES:
        if not mod.adapter.updater:
            continue
        item = Status(mod, None, False)
        if item.version and item.source and item.newer():
            pending.append(f"{mod.name} {item.version} → {item.source}")
    return pending
