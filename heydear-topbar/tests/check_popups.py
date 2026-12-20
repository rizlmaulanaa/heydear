"""Native AppletPopup surfaces in Qt offscreen, no connection to a live panel."""
from pathlib import Path
from PySide6.QtCore import QObject, QPoint, QRect, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlComponent, QQmlEngine
from PySide6.QtQuick import QQuickItem, QQuickWindow
from PySide6.QtTest import QTest

app = QGuiApplication([])
ui = next(Path('plasmoids').glob('*/contents/ui')).resolve()
engine = QQmlEngine()
warnings = []
engine.warnings.connect(lambda values: warnings.extend(w.toString() for w in values))
component = QQmlComponent(engine)
component.setData(b'''pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.extras as Extras
import "GlassStyle.js" as Styles
Window {
    id: panel
    width: 720; height: 42
    visible: true
    property bool opened: false
    property bool running: true
    property bool linked: false
    property int clicks: 0
    property bool resized: false
    property var style: Styles.read({opacity:0.42, blur:true}, JSON.stringify(linked
        ? {linked:true, opacity:[13,13,13], blur:[true,true,true]}
        : {linked:false, opacity:[35,13,13], blur:[true,false,true], popupOpacity:[72,95]}))
    readonly property bool separate: style.opacity[1] === 13 && style.opacity[2] === 13
    property var host: ({clock: {applet: {fullRepresentationItem: clock.mainItem}},
                         tray: {applet: {hiddenLayout: tray.mainItem}}})
    Item { id: anchor; width: 50; height: 35; anchors.centerIn: parent }
    component NativeWindow: PlasmaCore.AppletPopup {
        objectName: "popupWindow"
        visualParent: anchor
        popupDirection: Qt.BottomEdge
        hideOnWindowDeactivate: false
        visible: panel.opened
        margin: 0
        mainItem: Item {
            implicitWidth: 330
            implicitHeight: panel.resized ? 245 : 220
            Extras.PlasmoidHeading { height: 44; width: parent.width }
            C.Button {
                anchors.centerIn: parent
                text: "Test"
                onClicked: ++panel.clicks
            }
        }
    }
    NativeWindow { id: clock; title: "clock" }
    NativeWindow { id: tray; title: "tray" }
    NativeWindow { title: "unrelated" }
    Loader {
        id: adapter
        active: panel.running
        Component.onCompleted: setSource("NativePopups.qml", {
            host: panel.host, cfg: ({background:"#111629", radius:16, top:6}),
            style: Qt.binding(() => panel.style)
        })
    }
}''', QUrl.fromLocalFile(str(ui/'WindowHarness.qml')))
assert component.isReady(), component.errorString()
panel = component.create()
QTest.qWait(120)
panel.setProperty('opened', True)
QTest.qWait(280)
windows = {w.title(): w for w in app.allWindows() if w.objectName() == 'popupWindow'}
assert len(windows) == 3, warnings


def items(root):
    for item in root.childItems():
        yield item
        yield from items(item)


def contrast_on_white(color):
    def luminance(rgb):
        channels = [c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in rgb]
        return sum(k*v for k, v in zip((.2126, .7152, .0722), channels))
    alpha = color.alphaF()
    background = [1-alpha+alpha*c for c in color.getRgbF()[:3]]
    text = [c/255 for c in (241, 245, 255)]
    return (luminance(text)+.05)/(luminance(background)+.05)


def check(name, opacity=None, blur=False):
    window = windows[name]
    children = list(items(window.contentItem()))
    frames = [item for item in children if item.property('imagePath') in
              ('dialogs/background','widgets/plasmoidheading') and item.width() > 100]
    assert len(frames) == 2, (name, frames, warnings)
    glass = [item for item in children if item.objectName() == 'popupGlass']
    if opacity is None:
        assert not glass and all(item.opacity() == 1 for item in frames)
        assert window.property('margin') == 0
        return
    assert window.property('margin') == 6, warnings
    assert len(glass) == 1 and all(item.opacity() == 0 for item in frames), (name, frames, warnings)
    assert glass[0].property('radius') == 16
    skin = panel.findChild(QQuickItem, name+'Skin')
    region = skin.property('region')
    rect = QRect(1, 1, window.width()-2, window.height()-2)
    if blur:
        assert region.boundingRect() == rect
        assert region.contains(rect.center())
        assert not any(region.contains(p) for p in
                       (rect.topLeft(), rect.topRight(), rect.bottomLeft(), rect.bottomRight()))
    else:
        assert not region.intersects(rect)
    image = window.grabWindow()
    x, y = image.width()//2, image.height()//3
    assert image.pixelColor(0,0).alpha() == 0
    for row in (y, 15):
        pixel = image.pixelColor(x, row)
        assert abs(pixel.alphaF() - opacity) < 0.006, (name, pixel, row)
        assert max(abs(c - target) for c, target in zip(pixel.getRgb(), (17,22,41))) <= 5
    assert panel.property('separate')
    if opacity == .88:
        ratio = contrast_on_white(pixel)
        assert ratio > 10, ratio
    QTest.mouseClick(window, Qt.LeftButton, Qt.NoModifier, rect.center())
    return pixel


check('clock', .72, False)
check('tray', .95, True)
check('unrelated')
assert panel.property('clicks') == 2
panel.setProperty('linked', True)
panel.setProperty('resized', True)
QTest.qWait(230)
check('clock', .88, True)
pixel = check('tray', .88, True)
panel.setProperty('opened', False)
QTest.qWait(130)
panel.setProperty('opened', True)
QTest.qWait(200)
check('clock', .88, True)
pixel = check('tray', .88, True)
old = pixel.fromRgb(17, 22, 41, round(.13*255))
print(f"Estimated #F1F5FF text contrast on white • 13% {contrast_on_white(old):.2f}:1 → 88% {contrast_on_white(pixel):.2f}:1")
panel.setProperty('running', False)
QTest.qWait(200)
check('clock')
check('tray')
check('unrelated')
assert not warnings, warnings[:4]
print('Native popups passed: independent and linked glass, heading, masks, clicks, reopen, detach, isolation')
