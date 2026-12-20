"""Refresh KDE's real application model in a private cache while the view is open."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlEngine, QQmlComponent
from PySide6.QtQuick import QQuickItem
from PySide6.QtTest import QTest

temp = TemporaryDirectory()
base = Path(temp.name)
os.environ.update(XDG_DATA_HOME=str(base/'data'), XDG_CACHE_HOME=str(base/'cache'))
apps = base/'data/applications'
apps.mkdir(parents=True)


def rebuild():
    subprocess.run(['kbuildsycoca6', '--noincremental'], check=True, capture_output=True, timeout=15)


def wait_until(predicate):
    for _ in range(80):
        QTest.qWait(75)
        if predicate():
            return
    raise AssertionError('KDE menu change did not reach the open gallery')


rebuild()
app = QGuiApplication([])
ui = next(Path(__file__).resolve().parents[1].glob('plasmoids/*/contents/ui'))
engine = QQmlEngine()
component = QQmlComponent(engine)
component.setData(b'''import QtQuick
Gallery {
    readonly property int count: apps?.count ?? 0
    readonly property string testGroup: {
        for (let i = 0; i < count; i++)
            if (field(apps, i, Qt.DisplayRole) === "HeyDEar Catalog QA") return categories[category].name
        return ""
    }
}''', QUrl.fromLocalFile(str(ui/'Harness.qml')))
assert component.isReady(), component.errorString()
obj = component.create()
wait_until(lambda: obj.property('count') > 0)
start = obj.property('count')
fixture = apps/'heydear-catalog-qa.desktop'
fixture.write_text('[Desktop Entry]\nType=Application\nName=HeyDEar Catalog QA\nExec=/usr/bin/true\nCategories=Education;\n')
rebuild()
wait_until(lambda: obj.property('count') == start+1 and obj.property('testGroup'))
groups = obj.property("categories").toVariant()
for index in range(1, len(groups)):
    obj.setProperty("category", index)
    if obj.property("testGroup"):
        break
else:
    raise AssertionError("test app not categorized")
category = obj.property("testGroup")
obj.setProperty("category", 0)
fixture.unlink()
rebuild()
wait_until(lambda: obj.property('count') == start and not obj.property('testGroup'))
print(f'OK • open gallery, KDE menu change {start} → {start+1} → {start}, category {category}')
