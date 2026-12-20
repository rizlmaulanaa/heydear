"""Offscreen interaction tests against real desktop files and KRunner."""
from pathlib import Path
import sys
from PySide6.QtCore import QSettings, QStandardPaths, QUrl, Qt, QPoint, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication, QWheelEvent
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickWindow, QQuickItem
from PySide6.QtTest import QTest

app = QGuiApplication([])
errors = []
qInstallMessageHandler(lambda kind, ctx, msg: errors.append(msg) if '.qml:' in msg else None)
ui = next(Path(__file__).resolve().parents[1].glob('plasmoids/*/contents/ui'))
engine = QQmlEngine()
component = QQmlComponent(engine, QUrl.fromLocalFile(str(ui / 'Preview.qml')))
assert component.isReady(), component.errorString()
window = component.create()
assert window
QTest.qWait(300)


def capture(name):
    QTest.qWait(180)
    if len(sys.argv) > 1:
        initial = window.size()
        if name in ('session', 'power', 'confirmation', 'idle'):
            window.resize(initial.width(), 440)
            QTest.qWait(100)
        assert window.grabWindow().save(str(Path(sys.argv[1]) / (name+'.png')))
        window.resize(initial)
        QTest.qWait(100)


def click(x, y):
    QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, QPoint(x,y))
    QTest.qWait(120)


def wheel(angle, pixels=0, phase=Qt.NoScrollPhase):
    point = QPoint(310, 350)
    event = QWheelEvent(point, window.mapToGlobal(point), QPoint(0, pixels),
                        QPoint(0, angle), Qt.NoButton, Qt.NoModifier, phase, False)
    app.sendEvent(window, event)


def key(code):
    QTest.keyClick(window, code)
    QTest.qWait(60)


def find(name, item=None):
    if item is None:
        item = window.contentItem()
    if item.objectName() == name:
        return item
    for child in item.childItems():
        found = find(name, child)
        if found is not None:
            return found
    return None


menu = find('launcher')
assert find('glass').width() == 644 and find('glass').height() == 395
assert window.findChild(QQuickItem,'pins').property('count') == 6
cfg = Path(QStandardPaths.writableLocation(QStandardPaths.GenericConfigLocation)) / "heydear.ini"
indonesian = QSettings(str(cfg), QSettings.IniFormat).value("UI/language") == "id"
assert find("browse").property("text") == ("Semua aplikasi" if indonesian else "All apps")
assert find("sessionButton").property("text") == ("Sesi" if indonesian else "Session")
assert find("powerButton").property("text") == ("Daya" if indonesian else "Power")
capture('idle')
def press(name):
    target = find(name)
    assert target and target.isVisible(), name
    center = target.mapToScene(target.boundingRect().center())
    click(round(center.x()), round(center.y()))


for button, label, names in [('sessionButton', 'sessionMenu', ['lock', 'logout', 'switch']),
                               ('powerButton', 'powerMenu', ['suspend', 'reboot', 'shutdown'])]:
    press(button)
    popup = find(label)
    assert menu.property("powerOpen") and popup.property("preview")
    assert find('glass').width() == 644 and find('glass').height() == 395
    assert popup.mapToScene(QPoint(0,102)).y() < find(button).mapToScene(QPoint(0,0)).y()
    capture('session' if label == 'sessionMenu' else 'power')
    for index, name in enumerate(names):
        press('action-'+name)
        assert popup.property("pending") == index
        assert not find("confirmAction").isEnabled()
        assert find("cancelAction").hasActiveFocus()
        if name == 'shutdown':
            capture("confirmation")
        key(Qt.Key_Escape if index % 2 else Qt.Key_Return)
        assert popup.property("pending") == -1 and menu.property("powerOpen")
    key(Qt.Key_Escape)
    assert not menu.property("powerOpen") and find("query").hasActiveFocus()
# Changing groups must also discard a pending confirmation, including when
# the next action would have the same row number.
press("powerButton")
press("action-shutdown")
assert find("powerMenu").property("pending") == 2
press("sessionButton")
assert find("sessionMenu").property("pending") == -1
assert find("action-switch").isVisible() and not find("confirmAction").isVisible()
press("action-logout")
press("powerButton")
assert find("powerMenu").property("pending") == -1
press("powerButton")
assert not menu.property("powerOpen")
press('sessionButton')
key(Qt.Key_Down)
assert find("action-lock").hasActiveFocus()
key(Qt.Key_Up)
assert find("action-switch").hasActiveFocus()
key(Qt.Key_Return)
assert find("sessionMenu").property("pending") == 2
click(120,685)
assert not menu.property("powerOpen") and not menu.property("browsing")
print("OK • Session and Power menus, six choices, safe preview, keyboard and outside clicks")
key(Qt.Key_Right)
assert menu.property('selection') == 0
click(140,682)
QTest.mouseMove(window, QPoint(10,10))
capture('all')
grid = find('apps')
total = grid.property('count')
assert total > 5 and menu.property('browsing') and find('glass').height() == 686
assert find('tile0').property('selected')
first = find('tile0').property('text')
# A short scroll must stay between rows after Qt finishes its animation.
if grid.property('contentHeight') > grid.height():
    start = grid.property('contentY')
    wheel(-60)
    QTest.qWait(700)
    settled = grid.property('contentY')
    assert start < settled < start + grid.property('cellHeight'), (start, settled)
    press('sessionButton')
    press('sessionButton')
    assert not menu.property("powerOpen") and menu.property("browsing")
    assert grid.property('contentY') == settled
    wheel(0, phase=Qt.ScrollBegin)
    for _ in range(5):
        wheel(-8, -8, Qt.ScrollUpdate)
        QTest.qWait(17)
    wheel(0, phase=Qt.ScrollEnd)
    QTest.qWait(450)
    after_gesture = grid.property('contentY')
    assert after_gesture > settled, (settled, after_gesture)
    wheel(120)
    QTest.qWait(700)
    assert start <= grid.property('contentY') < after_gesture and menu.property('browsing')
    print('OK • short wheel scroll, phased scroll, reverse direction')
key(Qt.Key_Down)
assert find('tile5').property('selected')
click(483,128)
click(510,200)
assert 0 < grid.property('count') < total and find('category').property('currentIndex') == 1
click(483,128)
click(510,165)
assert grid.property('count') == total
click(619,131)
click(613,202)
assert find('sort').property('currentIndex') == 1 and find('tile0').property('text') != first
key(Qt.Key_Escape)
assert not menu.property('browsing')
for char in 'konsole':
    key(getattr(Qt,'Key_'+char.upper()))
for _ in range(50):
    if find('match0') and 'konsole' in find('match0').property('text').lower():
        break
    QTest.qWait(100)
assert find('match0') and 'konsole' in find('match0').property('text').lower()
capture('search')
click(644,685)
assert menu.property('powerOpen')
click(122,350)
assert not menu.property('powerOpen') and find('query').property('text') == 'konsole'
key(Qt.Key_Escape)
assert not menu.property('searching') and not menu.property('browsing')
assert not errors, errors[:3]
print(f'OK • 6 favorites, {total} apps, categories, reverse order, keyboard, KRunner, Esc')
