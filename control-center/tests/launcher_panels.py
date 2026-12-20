"""Drive the real logo, bottom bridge and launcher dialog in separate Qt engines."""
import json
import os
from pathlib import Path

os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                  QT_QPA_PLATFORMTHEME="kde", DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null")
from PySide6.QtCore import QPoint, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickItem, QQuickWindow
from PySide6.QtTest import QTest

root = Path(__file__).resolve().parents[2]
app = QGuiApplication([])
engines = []
errors = []


def panel(module, source):
    ui = next((root / module / "plasmoids").glob("*/contents/ui"))
    engine = QQmlEngine()
    engine.warnings.connect(lambda warnings: errors.extend(w.toString() for w in warnings))
    component = QQmlComponent(engine)
    component.setData(("import QtQuick\n" + source).encode(), QUrl.fromLocalFile(str(ui/"Harness.qml")))
    assert component.isReady(), component.errorString()
    window = component.create()
    assert window
    engines.append((engine, component))
    QTest.qWait(100)
    return window


top = panel("heydear-topbar", """
Window {
    id: window
    visible: true
    x: 0; y: 0
    width: Screen.width; height: 42
    property bool kickoff: false
    Desktops { id: desktopsModel }
    Controls {
        anchors.fill: parent
        cfg: %s
        layoutInfo: ({left: 150, center: 160, right: 168, xCenter: 300, xRight: 580, count: 3})
        desktops: desktopsModel
        logo: "start-here"
        stamp: ""; timeText: ""
        launcherOpen: window.kickoff
        onLaunch: window.kickoff = !window.kickoff
    }
}
""" % json.dumps(json.loads((root/"heydear-topbar/config/midnight.json").read_text())))
logo = top.findChild(QQuickItem, "launcherButton")
pos = logo.mapToScene(logo.boundingRect().center()).toPoint()
bottom = None


def popups():
    return [w for w in app.topLevelWindows() if w not in (top, bottom) and w.isVisible()
            and w.findChild(QQuickItem, "launcher")]


def check_app_menu(popup):
    pins = popup.findChild(QQuickItem, "pins")
    button = next(item for item in pins.property("contentItem").childItems() if item.objectName() == "favorite0")
    center = button.mapToScene(button.boundingRect().center()).toPoint()
    QTest.mouseClick(popup, Qt.RightButton, Qt.NoModifier, center)
    QTest.qWait(100)
    menu = popup.findChild(QQuickItem, "appMenu")
    assert menu.isVisible() and menu.property("favorite"), errors
    QTest.keyClick(popup, Qt.Key_Escape)
    QTest.qWait(60)
    assert popup.isVisible() and not menu.isVisible()


def press_top(modifier=Qt.NoModifier):
    QTest.mouseClick(top, Qt.LeftButton, modifier, pos)
    QTest.qWait(180)


press_top()
assert top.property("kickoff") and not popups()
press_top()
assert not top.property("kickoff")
bottom = panel("heydear-launcher", """
Window {
    id: window
    visible: true
    width: 280; height: 42
    x: Math.round((Screen.width - width)/2); y: Screen.height - height - 8
    property bool enabledHere: true
    Item {
        id: grid
        property bool expanded: false
        width: 42; height: 42
    }
    Item {
        visible: false
        DockBridge { kickoff: grid; activeHere: window.enabledHere }
    }
}
""")
press_top()
assert not top.property("kickoff") and len(popups()) == 1, (popups(),errors)
popup = popups()[0]
check_app_menu(popup)
start = popup.geometry()
print("Top menu",start, "top panel",top.geometry())
assert start.top() >= top.geometry().bottom()-10 and abs(start.left()) < 32, start
assert popup.findChild(QQuickItem, "query").hasActiveFocus()
browse = popup.findChild(QQuickItem, "browse")
QTest.mouseClick(popup, Qt.LeftButton, Qt.NoModifier, browse.mapToScene(browse.boundingRect().center()).toPoint())
QTest.qWait(200)
assert popup.height() > start.height() and abs(popup.y() - start.y()) < 2, popup.geometry()
press_top()
assert not popups() and not top.property("kickoff")
press_top()
assert len(popups()) == 1
press_top(Qt.ShiftModifier)
assert not popups() and top.property("kickoff")
press_top()
assert not top.property("kickoff")
QTest.mouseClick(bottom, Qt.LeftButton, Qt.NoModifier, QPoint(20, 20))
QTest.qWait(180)
assert len(popups()) == 1 and popups()[0].y() > start.y()
check_app_menu(popups()[0])
press_top()
assert len(popups()) == 1 and popups()[0].geometry() == start
QTest.mouseClick(bottom, Qt.LeftButton, Qt.NoModifier, QPoint(20, 20))
QTest.qWait(180)
assert len(popups()) == 1 and popups()[0].y() > start.y()
press_top()
bottom.setProperty("enabledHere", False)
QTest.qWait(120)
assert not popups()
press_top()
assert top.property("kickoff") and not popups()
press_top()
bottom.setProperty("enabledHere", True)
logo.forceActiveFocus()
QTest.keyClick(top, Qt.Key_Return)
QTest.qWait(200)
assert len(popups()) == 1 and not top.property("kickoff")
QTest.keyClick(popups()[0], Qt.Key_Escape)
QTest.qWait(100)
assert not popups()
cycles = int(os.environ.get("HEYDEAR_LAUNCHER_CYCLES", "2"))
for attempt in range(cycles):
    if attempt % 2:
        QTest.mouseClick(bottom, Qt.LeftButton, Qt.NoModifier, QPoint(20, 20))
        QTest.qWait(180)
    else:
        press_top()
    assert len(popups()) == 1, (attempt, errors)
    check_app_menu(popups()[0])
    QTest.keyClick(popups()[0], Qt.Key_Escape)
    QTest.qWait(100)
    assert not popups() and not errors, (attempt, errors)
print(f"OK • {cycles} launcher and app menu open/close cycles")
press_top()
assert len(popups()) == 1
# Detach the whole Controls item as Plasma does when disabling Top Bar.
logo.parentItem().parentItem().setParentItem(None)
QTest.qWait(100)
assert not popups()
assert not errors, errors
print("OK • shared launcher, top and bottom positions, All apps, Shift, keyboard, disable and native fallback")
top.close()
bottom.close()
