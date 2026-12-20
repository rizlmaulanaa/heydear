from pathlib import Path
import sys,json
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import editor,dock
from PySide6.QtGui import QGuiApplication,QIcon
from PySide6.QtQuick import QQuickWindow, QQuickItem
from PySide6.QtQml import QQmlEngine
from PySide6.QtTest import QTest
from PySide6.QtCore import QPointF,Qt
app = QGuiApplication([])
theme = editor.read_ini(dock.CONFIG / "kdeglobals").get("Icons", "Theme", fallback="")
if theme:
    QIcon.setThemeName(theme)
engine = QQmlEngine()
panel = dock.target(dock.from_disk())
print(editor.preview_data(panel)["pins"])
c,w = editor.create(engine,panel,True)
w.show()
QTest.qWait(400)
if "--capture" in sys.argv:
    assert w.grabWindow().save("docs/preview.png")
w.close()

def click(name, x=.5):
    control = w.findChild(QQuickItem, name)
    assert control and control.isVisible()
    point = control.mapToScene(QPointF(control.width()*x, control.height()*.5))
    QTest.mouseClick(w, Qt.LeftButton, Qt.NoModifier, point.toPoint())
    QTest.qWait(60)

assert not w.findChild(QQuickItem, "save").isVisible()
c,w = editor.create(engine,panel,False)
commits = []
w.commit.connect(lambda text: commits.append(json.loads(text)))
w.show()
QTest.qWait(150)
click("opacitySlider", .5)
click("radiusSlider", .01)
click("save")
assert commits[0]["opacity"]==50 and commits[0]["radius"]==0,commits
click("reset")
click("save")
assert commits[1]["opacity"]==62 and commits[1]["radius"]==16
w.close()
print("OK • preview read-only, editor sliders, reset, save signal")
