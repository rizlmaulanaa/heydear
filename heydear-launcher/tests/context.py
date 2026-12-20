"""Exercise app actions against Kicker and an isolated, in-memory KDE TasksModel."""
import json
from pathlib import Path
import sys
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow
from PySide6.QtTest import QTest

app = QGuiApplication([])
ui = next(Path(__file__).resolve().parents[1].glob("plasmoids/*/contents/ui"))
engine = QQmlEngine()
errors = []
engine.warnings.connect(lambda warnings: errors.extend(w.toString() for w in warnings))
component = QQmlComponent(engine)
component.setData(b'''import QtQuick
import org.kde.taskmanager as TaskManager
Window {
    width: 672
    height: view.height
    visible: true
    color: "#17264d"
    property string favoriteIds: ""
    property alias launchers: tasks.launcherList
    TaskManager.TasksModel {
        id: tasks
        launcherList: ["applications:org.kde.dolphin.desktop"]
    }
    function hasLauncher(url: url): bool { return tasks.launcherPosition(url) !== -1 }
    function addLauncher(url: url) { tasks.requestAddLauncher(url) }
    function removeLauncher(url: url) { tasks.requestRemoveLauncher(url) }
    LauncherView {
        id: view
        Component.onCompleted: begin()
    }
}''', QUrl.fromLocalFile(str(ui/'Harness.qml')))
assert component.isReady(), component.errorString()
window = component.create()
assert window
QTest.qWait(250)


def find(name, root=None):
    if root is None:
        root = window.contentItem()
    if root.objectName() == name:
        return root
    for child in root.childItems():
        item = find(name, child)
        if item is not None:
            return item


def click(name, right=False):
    target = find(name)
    assert target and target.isVisible() and target.isEnabled(), (name, errors)
    pos = target.mapToScene(target.boundingRect().center()).toPoint()
    QTest.mouseClick(window, Qt.RightButton if right else Qt.LeftButton, Qt.NoModifier, pos)
    QTest.qWait(100)
    if right:
        assert menu.isVisible(), (name, errors)


def key(code, mod=Qt.NoModifier):
    QTest.keyClick(window, code, mod)
    QTest.qWait(70)


def capture(name):
    if len(sys.argv) > 1:
        assert window.grabWindow().save(str(Path(sys.argv[1]) / (name + ".png")))


menu = find("appMenu")
assert not menu.property("canPin") and menu.property("preview")
assert menu.setProperty("tasks", window)
gallery = next(item for item in find("launcher").childItems() if item.metaObject().indexOfProperty("preferences") >= 0)
assert gallery.setProperty("preferences", window)
click("favorite0", True)
assert menu.property("favorite") and menu.property("applicationId") == "applications:firefox.desktop"
capture("context")
click("appDock")
assert window.property("launchers") == ["applications:org.kde.dolphin.desktop", "applications:firefox.desktop"], errors
key(Qt.Key_F10, Qt.ShiftModifier)
assert menu.isVisible() and menu.property("pinned"), errors
click("appDock")
assert window.property("launchers") == ["applications:org.kde.dolphin.desktop"]
click("favorite0", True)
click("appUninstall")
QTest.qWait(500)
capture("review")
assert menu.property("packageName") == "Pacman  ·  firefox", (menu.property("note"), errors)
assert not find("appContinue").isEnabled() and find("appCancel").hasActiveFocus()
key(Qt.Key_Escape)
assert not menu.property("reviewing") and menu.isVisible()
key(Qt.Key_Escape)
assert not menu.isVisible() and find("query").hasActiveFocus()
click("browse")
click("tile0", True)
first = menu.property("applicationId")
assert not menu.property("favorite")
click("appFavorite")
saved = window.property("favoriteIds")
assert json.loads(saved)[-1] == first.removeprefix("applications:"), (saved, errors)
click("browse")
assert find("pins").property("count") == 7
for _ in range(7):
    key(Qt.Key_Right)
assert find("pins").property("contentX") > 0
key(Qt.Key_Menu)
assert menu.property("applicationId") == first and menu.property("favorite"), errors
click("appFavorite")
assert find("pins").property("count") == 6
window.setProperty("favoriteIds", "[]")
QTest.qWait(80)
assert find("pins").property("count") == 0
for directory in (Path("/var/lib"), Path.home()/".local/share"):
    entries = sorted((directory/"flatpak/exports/share/applications").glob("*.desktop"))
    if not entries:
        continue
    entry = entries[0]
    window.setProperty("favoriteIds", json.dumps([entry.name]))
    QTest.qWait(100)
    if find("pins").property("count"):
        click("favorite0", True)
        click("appUninstall")
        assert menu.property("packageName").endswith(entry.stem), (menu.property("note"), entry, errors)
        assert not find("appContinue").isEnabled()
        click("appCancel")
        print("OK • Flatpak review", entry.stem)
window.setProperty("favoriteIds", saved)
QTest.qWait(80)
assert find("pins").property("count") == 7
find("query").setProperty("text", "konsole")
QTest.qWait(1100)
click("match0", True)
assert menu.property("applicationId") == "applications:org.kde.konsole.desktop"
click("browse")
assert not menu.isVisible() and find("query").property("text") == "konsole"
if find("match1") and find("match1").property("text") == "Default Applications":
    item = find("match1")
    QTest.mouseClick(window, Qt.RightButton, Qt.NoModifier, item.mapToScene(item.boundingRect().center()).toPoint())
    QTest.qWait(80)
    assert not menu.isVisible()
key(Qt.Key_Escape)
click("favorite0", True)
# If the backing row changed since the right click, do not act on its new owner.
window.setProperty("favoriteIds", '["org.kde.konsole.desktop"]')
QTest.qWait(80)
click("appDock")
assert window.property("launchers") == ["applications:org.kde.dolphin.desktop"]
assert not errors, errors
print("OK • right-click, menu keys, isolated KDE pin/unpin, package review, overflow, favorites, search, outside click")
window.close()
