"""Drive the standalone control with QtTest, never connecting to Plasma."""
import json
from pathlib import Path
import sys
from PySide6.QtCore import QPointF, Qt, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQml import QQmlEngine
from PySide6.QtTest import QTest

sys.path.insert(0, str(Path('scripts').resolve()))
import glass
import topbar

app = QGuiApplication([])
messages = []
qInstallMessageHandler(lambda kind, context, msg: messages.append(msg))
engine = QQmlEngine()
original = topbar.DEFAULT.read_text()
state = {"settings": original, "glass": json.dumps({
    "linked": True, "opacity": [13]*3, "blur": [True]*3
})}
component, window = glass.create_editor(engine, state, True)
assert isinstance(window, QQuickWindow)
events = []
window.applySettings.connect(events.append)
window.show()
QTest.qWait(100)


def find(item, name):
    if item.objectName() == name:
        return item
    for child in item.childItems():
        result = find(child, name)
        if result:
            return result


def click(name):
    target = find(window.contentItem(), name)
    assert target, name
    pos = target.mapToScene(QPointF(target.width()/2, target.height()/2)).toPoint()
    QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, pos)
    QTest.qWait(35)


assert find(window.contentItem(), "opacity0").property("value") == 13
assert find(window.contentItem(), "popupOpacity0").property("value") == 88
assert find(window.contentItem(), "popupOpacity1").property("value") == 88
click("popupOpacity1")
click("saveGlass")
saved = json.loads(events.pop())
assert saved["opacity"] == [13]*3 and saved["popupOpacity"] == [88, 50], saved
click("preset0")
click("saveGlass")
assert len(events) == 1
encoded = events.pop()
assert json.loads(encoded)["opacity"] == [22, 22, 22]
cfg = glass.settings_for_save(original, encoded, True)
assert json.loads(cfg)["opacity"] == .22
assert json.loads(glass.settings_for_save(cfg, "", True)) == json.loads(original)
assert json.loads(glass.settings_for_save(original, encoded, False)) == json.loads(original)
click("cancelGlass")
assert not window.isVisible() and not events
component, window = glass.create_editor(engine, {"settings": cfg, "glass": encoded}, False)
window.applySettings.connect(events.append)
window.show()
QTest.qWait(75)
assert find(window.contentItem(), "opacity0").property("value") == 22
assert find(window.contentItem(), "popupOpacity1").property("value") == 50
click("resetGlass")
assert find(window.contentItem(), "popupOpacity1").property("value") == 88
click("saveGlass")
assert events == [""]
window.close()
assert not [m for m in messages if ".qml:" in m], messages
print("Standalone glass editor, old runtime fallback, save, reset, cancel and reopen passed")
