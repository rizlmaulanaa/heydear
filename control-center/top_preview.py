"""Use the current Top Bar editor without connecting its save signal."""
import sys
import configparser
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickItem, QQuickWindow
from PySide6.QtQml import QQmlEngine
from modules import saved
from registry import BY_KEY
from i18n import tr

module = BY_KEY.get("topbar")
if module is None:
    sys.exit(tr("Top Bar is unavailable."))
sys.path.insert(0, str(module.folder / "scripts"))
import glass

app = QGuiApplication([])
engine = QQmlEngine()
try:
    config = next((row for row in saved() if row["plugin"] == module.plugin), {})
except (OSError, configparser.Error):
    config = {}
profile = config.get("settingsJson") or (module.folder / "config/midnight.json").read_text()
component, window = glass.create_editor(engine, {"settings":profile, "glass":config.get("glassJson","")}, False)
window.setTitle("Top Bar · " + tr("Settings preview"))
window.findChild(QQuickItem, "saveGlass").setVisible(False)
window.findChild(QQuickItem, "cancelGlass").setProperty("text", tr("Close"))
window.show()
app.exec()
