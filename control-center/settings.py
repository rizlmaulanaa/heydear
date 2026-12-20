"""Embed the same editors used by the panel and standalone tools."""
import configparser
from pathlib import Path

from PySide6.QtCore import QStandardPaths, QUrl
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import QApplication
from PySide6.QtQuickWidgets import QQuickWidget

from design import CARD_BG, layout, card, label
from i18n import tr
from lifecycle import adapter
from modules import read_json


def apply_palette():
    palette = QApplication.palette()
    for role, color in {
        QPalette.Window: "#152137", QPalette.Base: "#0f182b", QPalette.Button: "#22334f",
        QPalette.WindowText: "#eff5ff", QPalette.Text: "#eff5ff", QPalette.ButtonText: "#eff5ff",
        QPalette.Highlight: "#358fe6", QPalette.HighlightedText: "#ffffff",
    }.items():
        palette.setColor(role, QColor(color))
    QApplication.setPalette(palette)


def dock_data(mod):
    api = adapter(mod)
    import editor
    try:
        theme = editor.read_ini(api.CONFIG/"kdeglobals").get("Icons","Theme",fallback="")
        if theme:
            paths = QStandardPaths.locateAll(QStandardPaths.GenericDataLocation, "icons",
                                             QStandardPaths.LocateDirectory)
            QIcon.setThemeSearchPaths(list(dict.fromkeys(QIcon.themeSearchPaths() + paths)))
            QIcon.setThemeName(theme)
        return editor.preview_data(api.target(api.from_disk()))
    except (OSError, RuntimeError, ValueError, configparser.Error, StopIteration):
        return dict(pins=[], wallpaper="", thickness=42)


def build_editor(item, writable, save, back, draft=None):
    mod = item.module
    top = mod.key == "topbar"
    if top:
        source = Path(__file__).with_name("EmbeddedGlass.qml")
        profile = read_json(item.data.get("settingsJson")) or read_json((mod.folder/"config/midnight.json").read_text())
        options = dict(cfg=profile.get("glassProfile", profile), saved=item.data.get("glassJson") or "")
    else:
        source = mod.folder/"scripts/DockEditor.qml"
        options = dock_data(mod)
        options["saved"] = item.data.get("styleJson") or ""
    frame = card()
    box = layout(frame, margin=6)
    view = QQuickWidget(frame)
    view.setResizeMode(QQuickWidget.SizeRootObjectToView)
    # Keep the embedded Qt Quick surface opaque even when the window has alpha.
    view.setClearColor(QColor(CARD_BG))
    view.setInitialProperties(dict(embedded=True, preview=not writable, **options))
    view.setSource(QUrl.fromLocalFile(str(source)))
    root = view.rootObject()
    if root is None:
        box.addWidget(label(tr("Could not load the editor.") + "\n" +
                            "\n".join(e.toString() for e in view.errors()), wrap=True))
        return frame, None
    if draft is not None:
        root.setProperty("draft", draft)
    if writable:
        (root.save if top else root.commit).connect(save)
    root.cancel.connect(back)
    view.setFixedHeight(int(root.implicitHeight()+1))
    root.implicitHeightChanged.connect(lambda: view.setFixedHeight(int(root.implicitHeight()+1)))
    box.addWidget(view)
    return frame, root
