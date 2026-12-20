"""Exercise bindings against a small panel fixture, without a running shell."""
from pathlib import Path
from PySide6.QtCore import QUrl, QRect, QPoint, Qt, qInstallMessageHandler, QCoreApplication, QEvent
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow, QQuickItem
from PySide6.QtTest import QTest

app = QGuiApplication([])
engine = QQmlEngine()
ui = next(Path("plasmoids").iterdir()).resolve()/"contents/ui"
for f in ui.glob("*.qml"):
    c = QQmlComponent(engine, QUrl.fromLocalFile(str(f)))
    assert c.isReady(), c.errorString()
logs = []
qInstallMessageHandler(lambda kind, ctx, msg: logs.append(msg))
c = QQmlComponent(engine)
c.setData(b'''
import QtQuick
import "Style.js" as Style
Window {
    id: root
    width: 480; height: 62; color: "transparent"
    property alias panelMask: panel.panelMask
    property alias nativeAlpha: background.opacity
    property alias taskAlpha: frame.opacity
    property alias hints: settings.backgroundHints
    property alias size: canvas.width
    property alias clicked: control.clickedCount
    property bool enabledDock: true
    property bool blur: true
    property bool indicators: true
    property bool focused: false
    property bool hiddenWindow: false
    property bool urgent: false
    property alias extra: more.active
    Item {
        id: panel
        anchors.fill: parent
        property var panelMask: null
        property alias containment: containment
        property point floatingTranslucentItemOffset: Qt.point(canvas.x,canvas.y)
        QtObject { id: settings; property int backgroundHints: 123 }
        Item {
            id: background
            property string imagePath: settings.backgroundHints === 123 ? "widgets/panel-background" : ""
            opacity: panel.width > 400 ? .8 : .6
        }
        Item {
            id: canvas; width: 280; height: 42; x: 10; y: 10
            Item {
                id: containment
                property alias plasmoid: settings
                anchors.fill: parent
                Item { id: startButton; height: 42; width: 42 }
                Item {
                    id: row; x: 50; height: 42; width: 200
                    property int rows: 1
                    Item {
                        id: task; width: 50; height: 42
                        property bool highlighted: false
                        property bool isWindow: true
                        property var model: ({ IsActive:root.focused, IsMinimized:root.hiddenWindow,
                                                IsDemandingAttention:root.urgent, IsGroupParent:false })
                        Item {
                            id: frame; anchors.fill: parent
                            property string imagePath: "widgets/tasks"
                            opacity: task.width / 50
                            MouseArea {
                                id: control
                                property int clickedCount: 0
                                anchors.fill: parent
                                acceptedButtons: Qt.LeftButton | Qt.RightButton
                                onClicked: clickedCount++
                            }
                        }
                    }
                    Repeater {
                        model: more.active ? 1 : 0
                        delegate: Item {
                            x: 50; width: 50; height: 42
                            property bool highlighted: false
                            property bool isWindow: true
                            property var model: ({ IsActive:false })
                            Item { property string imagePath: "widgets/tasks" }
                        }
                    }
                    Loader { id: more; active: false }
                }
                Loader {
                    visible: false
                    active: root.enabledDock
                    sourceComponent: Backdrop {
                        view: panel
                        style: Object.assign(Style.defaults(), {blur:root.blur, indicators:root.indicators})
                        kickoff: startButton
                        list: row
                    }
                }
            }
        }
    }
}
''', QUrl.fromLocalFile(str(ui/"Harness.qml")))
assert c.isReady(), c.errorString()
w=c.create()
assert w, logs
w.show()
def settle():
    QTest.qWait(190)
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    if logs:
        print(*logs,sep="\n")
        assert not any('/ui/' in m for m in logs)
        logs.clear()

def change(**changes):
    for key,val in changes.items():
        assert w.setProperty(key,val)
    settle()

def find(item, name):
    if item.objectName()==name and item.isVisible():
        yield item
    for child in item.childItems():
        yield from find(child,name)

def marks():
    return list(find(w.contentItem(),"windowMark"))

def mask(width):
    if not Path("/usr/lib/qt6/qml/org/kde/plasma/panelcolorizer/qmldir").exists():
        return
    region = w.property('panelMask')
    assert region and region.boundingRect() == QRect(0,0,width,42), region
    for x in (1,width-2):
        assert region.contains(QPoint(x,21))
        for y in (1,40):
            assert not region.contains(QPoint(x,y))
    assert w.property('nativeAlpha') == 0

settle()
mask(280)
assert w.property('taskAlpha') == 0
assert len(marks()) == 1 and marks()[0].width()==4
assert len(list(find(w.contentItem(),"dockGlass"))) == 1
for btn in (Qt.LeftButton, Qt.RightButton):
    QTest.mouseClick(w,btn,Qt.NoModifier,QPoint(86,30))
assert w.property("clicked")==2
change(focused=True,size=375,extra=True)
mask(375)
assert sorted(m.width() for m in marks())==[4,16]
assert any(m.property("color").name()=="#00d4d8" for m in marks())
change(extra=False,focused=False,hiddenWindow=True,blur=False)
assert len(marks())==1 and marks()[0].opacity()<.5
assert w.property("hints") != 123 and w.property("panelMask") is None
change(urgent=True,hiddenWindow=False,blur=True)
mask(375)
assert marks()[0].property("color").name()=="#ffb86b"
change(indicators=False)
assert not marks() and w.property("taskAlpha")==1
change(indicators=True)
assert len(marks())==1 and w.property("taskAlpha")==0
change(enabledDock=False)
assert not marks() and w.property('panelMask') is None and w.property("hints")==123
assert abs(w.property("nativeAlpha")-.8)<.01 and w.property('taskAlpha')==1
change(width=398)
assert abs(w.property("nativeAlpha")-.6)<.01
change(enabledDock=True)
mask(375)
change(enabledDock=False)
w.close()
print("OK • real Qt bindings, rounded mask, resize, task changes, clicks, edit mode and restoration")
