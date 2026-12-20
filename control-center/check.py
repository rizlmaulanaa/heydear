"""Offscreen checks for navigation, command mapping and non-mutating setup checks."""
import os
import sys
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                  DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null")
import json
from PySide6.QtTest import QTest
from PySide6.QtGui import QColor
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QApplication, QPushButton
from PySide6.QtCore import Qt
from design import CARD_BG
from main import Center, Operation, STYLE, ModuleSwitch
from i18n import language, tr
from reports import report
from modules import MODULES, Status, parse_live

app = QApplication([])
app.setStyle("Fusion")
app.setStyleSheet(STYLE)
window = Center()
window.show()


def settle(condition):
    for _ in range(180):
        QTest.qWait(40)
        if condition():
            return
    raise AssertionError("Operation timed out")


settle(lambda: not window.timeout.isActive())
assert not window.live
reload_button, = [b for b in window.scroll.widget().findChildren(QPushButton)
                  if b.text().strip() == tr("Reload Plasma…")]
assert reload_button.isVisible() and not reload_button.isEnabled()
assert window.windowTitle() == tr("HeyDEar Control Center")
assert not window.scroll.horizontalScrollBar().maximum()
print([(item.module.name, item.version, item.label) for item in window.items])
if "--capture" in sys.argv:
    window.grab().save("control-center/docs/overview.png")
for i, mod in enumerate(MODULES):
    QTest.mouseClick(window.nav[i+1], Qt.LeftButton)
    QTest.qWait(90)
    assert window.index == i
    assert not window.scroll.horizontalScrollBar().maximum()
    assert not any(b.isEnabled() and b.text().strip() in
                   list(map(tr, ["Settings","Install","Reconnect","Update","Uninstall"]))
                   for b in window.scroll.widget().findChildren(QPushButton))
    top = mod.adapter.edge == "top"
    if top and "--capture" in sys.argv:
        window.grab().save("control-center/docs/topbar.png")
    assert mod.command("check")[1:] == ["--dry-run"]
    assert mod.command("remove")[1:] == (["--apply"] if top else [])
    if mod.adapter.updater:
        assert not any(arg.endswith("reload.sh") for arg in mod.command("update"))
    dialog = Operation(window,window.items[i],"check")
    dialog.show()
    settle(lambda:not dialog.running)
    assert dialog.proc.exitCode()==0, dialog.output.toPlainText()
    output = dialog.output.toPlainText()
    expected = ("Panel atas" if top else "Pemeriksaan selesai.") if language() == "id" else (
        "Top panel" if top else "Check complete.")
    assert expected in output, output
    assert not dialog.go.isVisible()
    dialog.close()
    QTest.mouseClick(window.scroll.widget().findChildren(QPushButton)[0], Qt.LeftButton)
    QTest.qWait(30)
    assert window.index == -1
    example = dict(plugin=mod.plugin, runToken="a",ack="a",enabled="true",attached="true",
                   edge=mod.adapter.edge,screen=0)
    data = parse_live("HEYRM_CC "+json.dumps([example]))
    assert Status(mod,data,True).connected
    for row in data:
        row.update(runToken="off", ack="off", enabled="false", attached="false")
    assert Status(mod,data,True).disabled
    assert not Status(mod,data,True).connected
    assert not Status(mod,data+data,True).connected
    example.update(ack="b",attached="false")
    assert not Status(mod,[example],True).connected
window.resize(900,545)
for i in range(-1,len(MODULES)):
    window.select(i)
    QTest.qWait(60)
    assert not window.scroll.horizontalScrollBar().maximum(), i
for i, mod in enumerate(MODULES):
    if not mod.has_editor:
        continue
    window.select(i, True)
    QTest.qWait(120)
    assert window.editor and window.editor.property("preview")
    # A grab of the whole window can mask a transparent Qt Quick surface.
    view = window.scroll.widget().findChild(QQuickWidget)
    surface = view.grabFramebuffer()
    assert not surface.isNull()
    for x, y in ((3, 3), (surface.width()-4, surface.height()-4)):
        pixel = surface.pixelColor(x, y)
        assert pixel.alpha() == 255 and pixel == QColor(CARD_BG), (i, pixel.getRgb())
    assert not window.scroll.horizontalScrollBar().maximum()
assert report("HeyDEar — Dock tidak aktif.", "en") == "HeyDEar — The dock is inactive."
assert report("Private backup in /tmp/example", "id") == "Cadangan privat di /tmp/example"
window.close()
print("Navigation, saved inventory, read-only checks, status rules and window sizing passed.")
