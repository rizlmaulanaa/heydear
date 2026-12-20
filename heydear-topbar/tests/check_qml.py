"""Load real Qt modules offscreen. No mock KWin state or simulated status icons."""
import json
import os
from pathlib import Path
import sys
from PySide6.QtCore import QPoint, QRect, QUrl, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickItem

root = Path(__file__).resolve().parents[1]
ui = next((root / "plasmoids").iterdir()) / "contents/ui"
cfg = json.loads((root / "config/midnight.json").read_text())
app = QGuiApplication([])
logs = []
qInstallMessageHandler(lambda kind, context, msg: logs.append(msg))
engine = QQmlEngine()
for f in sorted(ui.glob("*.qml")):
    component = QQmlComponent(engine, QUrl.fromLocalFile(str(f)))
    assert component.isReady(), component.errorString()
print("Qt engine compiled all components")
logs.clear()


def exercise(source):
    c = QQmlComponent(engine)
    c.setData(("import QtQuick\n" + source).encode(), QUrl.fromLocalFile(str(ui / "Test.qml")))
    assert c.isReady(), c.errorString()
    o = c.create()
    assert o, c.errorString()
    app.processEvents()
    for line in logs:
        print(line)
    assert not [line for line in logs if "Test.qml:" in line or "/contents/ui/" in line]
    logs.clear()
    return c,o


c,item = exercise("""
Item {
    id: panel
    width: 1745; height: panel.cfg.panelHeight
    property var cfg: %s
    property var panelMask: null
    property bool loaded: true
    property int placement: applet.x + container.x
    property bool maskReady: layer.masked
    property int count: layer.children.length
    Item {
        id: container
        x: 500; width: 140; height: panel.cfg.panelHeight
        property alias applet: applet
        Item {id: applet; anchors.fill: parent}
    }
    Loader {
        active: panel.loaded
        sourceComponent: NativeSlot {
            box: container
            canvas: panel
            targetX: 1500
            targetY: panel.cfg.top + 3
            targetHeight: panel.cfg.islandHeight - 6
        }
    }
    Background {
        id: layer
        anchors.fill: parent
        view: panel
        cfg: panel.cfg
        layoutInfo: ({left: 200, center: 180, right: 165, xCenter: 782.5, xRight: 1568})
    }
    PillButton { cfg: panel.cfg }
}
""" % json.dumps(cfg))
print("native placement:", item.property("placement"), "mask:", item.property("maskReady"), "islands:", item.property("count"))
assert item.property("placement") == 1500
assert item.property("count") == 3
if Path("/usr/lib/qt6/qml/org/kde/plasma/panelcolorizer/qmldir").exists():
    assert item.property("maskReady")
    # The old double translation clipped the lower-right corner into a square.
    bounds = QRect(cfg["margin"], cfg["top"], 200, cfg["islandHeight"])
    mask = item.property("panelMask").intersected(QRect(0, 0, 300, cfg["panelHeight"]))
    assert mask.boundingRect() == bounds
    for x in (bounds.left() + 1, bounds.right() - 1):
        for y in (bounds.top() + 1, bounds.bottom() - 1):
            assert not mask.contains(QPoint(x, y)), (x, y)
        assert mask.contains(QPoint(x, bounds.center().y()))
    assert mask.contains(QPoint(bounds.center().x(), bounds.bottom() - 1))
    print("Workspace mask has all four rounded corners and aligned edges")
item.setProperty("loaded", False)
for _ in range(4):
    from PySide6.QtCore import QCoreApplication, QEvent
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    app.processEvents()
print("restored placement:",item.property("placement"))
assert item.property("placement") == 500
# Do not feed dummy desktops into the UI. In the absence of KWin the model is empty.
clock_component, clock_item = exercise("""
import org.kde.plasma.clock as PlasmaClock
Item {
    id: panel
    width: 1920; height: panel.cfg.panelHeight
    property var cfg: %s
    Language { id: lang }
    property string formatted: Qt.locale(lang.indonesian ? "id_ID" : "en_US").toString(ticker.dateTime, cfg.dateFormat)
    property string timeText: Qt.formatTime(ticker.dateTime, cfg.clockFormat)
    PlasmaClock.Clock {id: ticker}
    Desktops {id: info}
    Controls {
        anchors.fill: parent
        cfg: panel.cfg
        layoutInfo: ({left: 200, center: 180, right: 165, xCenter: 870, xRight: 1743, count: 3})
        desktops: info
        stamp: panel.formatted
        timeText: panel.timeText
        logo: "file:///usr/share/icons/cachyos.svg"
    }
}
""" % json.dumps(cfg))
print("System clock:", clock_item.property("formatted"), clock_item.property("timeText"))
assert len(clock_item.property("timeText")) == 5

# Use a passive QML object to verify binding restoration without starting any command.
speed_component, speed = exercise("""
Item {
    id: test
    property int choice: 1
    property int revision: 0
    readonly property string firstValue: first.connectedSources.join()
    readonly property string secondValue: second.connectedSources.join()
    Item {
        id: a
        QtObject {
            id: first
            property string engine: "executable"
            property list<string> connectedSources: ["test-" + test.revision]
        }
    }
    Item {
        id: b
        QtObject {
            id: second
            property string engine: "executable"
            property list<string> connectedSources: ["other"]
        }
    }
    NetSpeedGuard { applet: test.choice === 1 ? a : test.choice === 2 ? b : null }
}
""")
assert speed.property("firstValue") == "" and speed.property("secondValue") == "other"
for i in range(10):
    speed.setProperty("revision", i)
    speed.setProperty("choice", 2)
    app.processEvents()
    assert speed.property("firstValue") == f"test-{i}" and not speed.property("secondValue"), (i, speed.property("firstValue"), speed.property("secondValue"), logs)
    speed.setProperty("choice", 0)
    app.processEvents()
    assert speed.property("secondValue") == "other"
    speed.setProperty("choice", 1)
    app.processEvents()
    assert not speed.property("firstValue")
assert not [msg for msg in logs if "non-bindable" in msg or "Guard.qml" in msg], logs
print("NetSpeed source attach, replace, detach and binding restore passed")
