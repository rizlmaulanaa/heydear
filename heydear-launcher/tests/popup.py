"""Exercise a hidden bridge and a real PlasmaCore.Dialog with offscreen Qt."""
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QPoint, QObject, QRect
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow, QQuickItem
from PySide6.QtTest import QTest

app = QGuiApplication([])
errors = []

ui = next(Path(__file__).resolve().parents[1].glob('plasmoids/*/contents/ui'))
engine = QQmlEngine()
engine.warnings.connect(lambda warnings: errors.extend(w.toString() for w in warnings))
component = QQmlComponent(engine)
component.setData(b'''import QtQuick
import org.kde.plasma.core as PlasmaCore
Window {
    id: panel
    visible: true
    width: 280
    height: 42
    x: Math.round((Screen.width - width) / 2)
    y: Screen.height - height - 8
    property bool activeBridge: true
    property bool attached: bridge.attached
    property int nativeClicks: 0
    property string originalTitle: "Application Launcher"
    Item {
        id: button
        property bool expanded: false
        property Item compactRepresentationItem: compact
        PlasmaCore.ToolTipArea {
            objectName: "kickoffTip"
            mainText: panel.originalTitle
            subText: "Launcher to start applications"
            active: !button.expanded
            Item { id: compact }
        }
        width: 42
        height: 42
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.LeftButton | Qt.RightButton
            onClicked: ++panel.nativeClicks
        }
    }
    Item {
        visible: false
        DockBridge {
            id: bridge
            kickoff: button
            activeHere: panel.activeBridge
        }
    }
}''', QUrl.fromLocalFile(str(ui/'Harness.qml')))
assert component.isReady(), component.errorString()
panel = component.create()
QTest.qWait(100)
assert panel.property('attached'), errors
tip = panel.findChild(QObject, 'kickoffTip')
assert tip.property('active')
assert tip.property('mainText') == 'HeyDEar Launcher' and not tip.property('subText')

def check_region(window):
    helper = window.findChild(QObject, 'popupBlur')
    assert helper is not None, errors
    region = helper.property('region')
    rect = QRect(15, 15, window.width() - 30, window.height() - 30)
    assert region.boundingRect() == rect, (region.boundingRect(), rect)
    assert region.contains(rect.center())
    for corner in (rect.topLeft(), rect.topRight(), rect.bottomLeft(), rect.bottomRight()):
        assert not region.contains(corner)

def check_menus(window):
    launcher = window.findChild(QQuickItem, 'launcher')
    power = window.findChild(QQuickItem, 'powerButton')
    session = window.findChild(QQuickItem, 'sessionButton')

    def press(target, expected):
        pos = target if isinstance(target, QPoint) else target.mapToScene(target.boundingRect().center()).toPoint()
        QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, pos)
        QTest.qWait(45)
        state = power.property('expanded'), session.property('expanded')
        assert state == (expected is power, expected is session), (pos, state, expected)
        assert launcher.property('powerOpen') == (expected is not None)
        assert window.isVisible()
        if expected is not None:
            name = 'powerMenu' if expected is power else 'sessionMenu'
            assert window.findChild(QQuickItem, name).isVisible()

    press(session, session)
    press(session, None)
    press(power, power)
    press(power, None)
    press(power, power)
    press(session, session)
    press(power, power)
    press(QPoint(180, 131), None)
    press(session, session)
    press(QPoint(105, window.height()-47), None)
    assert not launcher.property('browsing')


QTest.mouseClick(panel, Qt.LeftButton, Qt.ShiftModifier, QPoint(20,20))
QTest.mouseClick(panel, Qt.RightButton, Qt.NoModifier, QPoint(20,20))
assert panel.property('nativeClicks') == 2
for _ in range(2):
    QTest.mouseClick(panel, Qt.LeftButton, Qt.NoModifier, QPoint(20,20))
    QTest.qWait(300)
    popup = next(w for w in app.topLevelWindows() if w != panel and w.isVisible())
    assert not tip.property('active')
    check_region(popup)
    start = popup.geometry()
    check_menus(popup)
    assert abs(start.center().x() - panel.geometry().center().x()) <= 2
    assert start.height() == 423, start
    QTest.mouseClick(popup, Qt.LeftButton, Qt.NoModifier, QPoint(popup.width()-52,popup.height()-47))
    QTest.qWait(220)
    check_region(popup)
    assert popup.geometry() == start
    assert popup.findChild(QObject, "launcher").property("powerOpen")
    assert popup.geometry().bottom() == start.bottom()
    assert abs(popup.geometry().center().x() - start.center().x()) <= 1
    QTest.keyClick(popup, Qt.Key_Escape)
    QTest.qWait(180)
    assert popup.geometry() == start, popup.geometry()
    assert not popup.findChild(QObject, "launcher").property("powerOpen")
    QTest.mouseClick(popup, Qt.LeftButton, Qt.NoModifier, QPoint(104,popup.height()-47))
    QTest.qWait(200)
    check_region(popup)
    assert popup.height() > start.height() and popup.geometry().bottom() == start.bottom()
    QTest.keyClick(popup, Qt.Key_Escape)
    QTest.qWait(150)
    check_region(popup)
    assert popup.geometry() == start
    QTest.keyClick(popup, Qt.Key_Escape)
    QTest.qWait(120)
    assert tip.property('active')
    assert not any(w.isVisible() for w in app.topLevelWindows() if w != panel)
panel.setProperty('activeBridge',False)
QTest.mouseClick(panel, Qt.LeftButton, Qt.NoModifier, QPoint(20,20))
assert panel.property('nativeClicks') == 3
assert tip.property('mainText') == 'Application Launcher'
assert tip.property('subText') == 'Launcher to start applications'
panel.setProperty('originalTitle', 'Kickoff')
assert tip.property('mainText') == 'Kickoff'
panel.setProperty('activeBridge', True)
assert tip.property('mainText') == 'HeyDEar Launcher'
panel.setProperty('activeBridge', False)
assert tip.property('mainText') == 'Kickoff'
assert not errors, errors[:3]
print('OK • dropdown toggle, exclusive switching, outside dismissal, hidden bridge, click routing, tooltip restore, rounded blur, centered popup, bottom anchor, Esc, reopen, disable')
