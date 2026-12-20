"""Exercise the real editor, its controls and mask regions in Qt offscreen."""
import json
from pathlib import Path
from PySide6.QtCore import QPoint, QPointF, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtTest import QTest

app = QGuiApplication([])
messages = []
ui = next(Path('plasmoids').glob('*/contents/ui')).resolve()
cfg = json.loads(Path('config/midnight.json').read_text())
engine = QQmlEngine()
# Avoid a global Python logging callback while Qt's loader thread imports plugins.
engine.warnings.connect(lambda warnings: messages.extend(w.toString() for w in warnings))
component = QQmlComponent(engine)
component.setData(('''pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.clock as Clock
import "GlassStyle.js" as Styles
Window {
    id: window
    visible: true
    width: 760
    height: cfg.panelHeight
    property var cfg: %s
    property string saved: ""
    readonly property var savedGlass: Styles.read(cfg, saved)
    property bool open: false
    property bool calendarCalled: false
    property bool ready: loader.item !== null
    property var style: (loader.item as GlassPopup)?.draft ?? savedGlass
    property string stateText: JSON.stringify(style)
    property var mask: panel.panelMask
    property var layoutInfo: ({left: 150, center: 160, right: 168, xCenter: 300, xRight: 580, count: 3})
    Item {
        id: panel
        property var panelMask: null
        anchors.fill: parent
        Background {
            id: glass
            anchors.fill: parent
            cfg: window.cfg
            view: panel
            style: window.style
            layoutInfo: window.layoutInfo
        }
        Clock.Clock { id: clock }
        Desktops { id: desktopsModel }
        Controls {
            anchors.fill: parent
            cfg: window.cfg
            layoutInfo: window.layoutInfo
            desktops: desktopsModel
            stamp: timeText
            timeText: Qt.formatTime(clock.dateTime, window.cfg.clockFormat)
            logo: "file:///usr/share/icons/cachyos.svg"
            onCalendar: window.calendarCalled = true
            glassOpen: !!(loader.item as GlassPopup)?.visible
            onDismissGlass: (loader.item as GlassPopup)?.hide()
            onOpenGlassSettings: anchor => {
                loader.clockAnchor = anchor
                window.open = true
            }
        }
    }
    Loader {
        id: loader
        property Item clockAnchor
        active: window.open
        onLoaded: (item as GlassPopup).show()
        sourceComponent: GlassPopup {
            visualParent: loader.clockAnchor
            cfg: window.cfg
            initial: window.savedGlass
            onSaved: data => window.saved = data
            onVisibleChanged: if (!visible) Qt.callLater(() => window.open = false)
        }
    }
}''' % json.dumps(cfg)).encode(), QUrl.fromLocalFile(str(ui / 'GlassPopupTest.qml')))
assert component.isReady(), component.errorString()
window = component.create()
assert window, component.errorString()
QTest.qWait(100)
center = QPoint(380, cfg['top'] + cfg['islandHeight'] // 2)


def state():
    return json.loads(window.property('stateText'))


def open_popup():
    QTest.mouseClick(window, Qt.RightButton, Qt.NoModifier, center)
    QTest.qWait(100)
    assert window.property('ready'), messages
    return next(w for w in app.topLevelWindows() if w.isVisible() and w != window)


def find(node, name):
    if node.objectName() == name:
        return node
    for child in node.childItems():
        match = find(child, name)
        if match:
            return match


def click(name, fraction=0.5):
    widget = find(popup.contentItem(), name)
    assert widget, name
    at = widget.mapToScene(QPointF(widget.width() * fraction, widget.height() / 2)).toPoint()
    QTest.mouseClick(popup, Qt.LeftButton, Qt.NoModifier, at)
    QTest.qWait(50)


def check_tints():
    for index, panel in enumerate(['leftGlass', 'centerGlass', 'rightGlass']):
        rect = find(find(window.contentItem(), panel), 'glassFill')
        assert abs(rect.property('color').alphaF() - state()['opacity'][index] / 100) < 0.005


QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, center)
assert window.property('calendarCalled') and not window.property('ready')
window.setProperty('calendarCalled', False)
popup = open_popup()
assert not window.property('calendarCalled')
initial = state()
assert initial["popupOpacity"] == [88, 88]
click("popupOpacity0", .65)
assert state()["opacity"] == initial["opacity"] and state()["popupOpacity"][1] == 88
click("popupOpacity1", .95)
popups = state()["popupOpacity"]
assert 55 < popups[0] < 75 and 90 < popups[1] <= 100
assert state()["linked"] and state()["opacity"] == initial["opacity"]
check_tints()
click('opacity1', .25)
assert len(set(state()['opacity'])) == 1 and state()['opacity'][0] < 35
check_tints()
click('opacity2', 0.01)
assert state()['opacity'] == [0, 0, 0]
check_tints()
click('opacity2', 0.99)
assert state()['opacity'] == [100, 100, 100]
check_tints()
click('linkPanes')
click('opacity0', .7)
assert 65 < state()['opacity'][0] < 90 and state()['opacity'][1:] == [100, 100]
check_tints()
if Path('/usr/lib/qt6/qml/org/kde/plasma/panelcolorizer/qmldir').exists():
    original = window.property('mask')
    for x in [65, 380, 650]:
        assert original.contains(QPoint(x, 20))
    for x in [4, 240, 530, 755]:
        assert not original.contains(QPoint(x, 20))
    assert original.boundingRect().top() == cfg['top']
    assert original.boundingRect().height() == cfg['islandHeight']
    click('blur2')
    assert state()['blur'] == [True, True, False]
    mask = window.property('mask')
    assert mask.contains(center) and mask.contains(QPoint(65, 20)) and not mask.contains(QPoint(650, 20))
    click('blur0')
    click('blur1')
    assert not any(state()['blur']) and not window.property('mask')
    click('blur1')
    only_clock = window.property('mask')
    assert only_clock.contains(center) and not only_clock.contains(QPoint(65, 20))
saved = state()
assert saved["popupOpacity"] == popups
click('saveGlass')
assert not window.property('ready') and saved == json.loads(window.property('saved'))
popup = open_popup()
assert state() == saved
click('preset0')
assert state()['opacity'] == [22] * 3
click('linkPanes')
assert state()['popupOpacity'] == popups
click('popupOpacity1', 0.01)
assert state()['popupOpacity'] == [popups[0], 0]
click('cancelGlass')
assert state() == saved
popup = open_popup()
click('preset2')
assert state()['opacity'] == [78] * 3
QTest.keyClick(popup, Qt.Key_Escape)
QTest.qWait(60)
assert not window.property('ready') and state() == saved
popup = open_popup()
click('preset1')
assert state() != saved
QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, QPoint(250, 18))
QTest.qWait(100)
assert not window.property('ready') and state() == saved, (popup.isActive(), popup.flags(), messages[-4:])
popup = open_popup()
click('preset0')
assert state() != saved
other = QQuickWindow()
other.show()
other.requestActivate()
QTest.qWait(100)
assert not window.property('ready') and state() == saved
other.close()
popup = open_popup()
click('resetGlass')
click('saveGlass')
assert window.property('saved') == '' and state() == initial
assert not [m for m in messages if '/contents/ui/' in m], messages
print('Clock left/right click, linked and independent sliders, tint, mask, save, cancel, outside click, focus loss, Escape and reset passed')
