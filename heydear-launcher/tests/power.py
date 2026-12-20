"""Test the confirmation UI in isolation. No session backend or power calls."""
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QPoint
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow, QQuickItem
from PySide6.QtTest import QTest

app = QGuiApplication([])
ui = next(Path(__file__).resolve().parents[1].glob('plasmoids/*/contents/ui'))
engine = QQmlEngine()
component = QQmlComponent(engine)
component.setData(b'''import QtQuick
Window {
    id: window
    width: 476
    height: 230
    visible: true
    property string received: ""
    property bool allowed: true
    property bool power: false
    PowerMenu {
        anchors.fill: parent
        systemPower: window.power
        preview: false
        session: ({canLock:true, canSwitchUser:true, canSuspend:true, canShutdown:true, canReboot:true, canLogout:window.allowed})
        onConfirmed: action => window.received = action
        Component.onCompleted: open()
    }
}''', QUrl.fromLocalFile(str(ui/'SessionUI.qml')))
assert component.isReady(), component.errorString()
window = component.create()
QTest.qWait(120)
menu = window.findChild(QQuickItem, 'sessionMenu')
accept = window.findChild(QQuickItem, 'confirmAction')
for number, name in enumerate(['lock', 'logout', 'switch', 'suspend', 'reboot', 'shutdown']):
    window.setProperty('power', number >= 3)
    i = number % 3
    QTest.qWait(50)
    QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, QPoint(55, 17+i*34))
    QTest.qWait(60)
    assert menu.property('pending') == i and not accept.isEnabled()
    assert not window.property('received')
    QTest.qWait(app.styleHints().mouseDoubleClickInterval()+80)
    assert accept.isEnabled()
    if name == 'logout':
        window.setProperty('allowed',False)
        assert not accept.isEnabled()
        window.setProperty('allowed',True)
    QTest.keyClick(window, Qt.Key_Right)
    assert accept.hasActiveFocus()
    QTest.keyClick(window, Qt.Key_Return)
    assert window.property('received') == name
    window.setProperty('received','')
    QTest.keyClick(window, Qt.Key_Escape)
    assert menu.property('pending') == -1
print('OK • double-click guard, changed permissions, all six confirmation signals (no session backend)')
