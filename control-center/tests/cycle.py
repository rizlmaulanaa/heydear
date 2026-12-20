"""Exercise real controls, installers and KPackage against a disposable panel fixture."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
temp = tempfile.TemporaryDirectory()
base = Path(temp.name)
db = base/"panel.json"
for key in ("CONFIG", "STATE", "CACHE", "DATA"):
    os.environ["XDG_"+key+"_HOME"] = str(base / key)
    (base/key).mkdir()
os.environ.update(QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software", DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null",
                  HEYRM_TEST_PANEL=str(db), XDG_SESSION_TYPE="wayland",
                  PATH=str(base)+os.pathsep+os.environ["PATH"])
shutil.copy(here/"panel.js",base/"qdbus6")
(base/"qdbus6").chmod(0o700)
from PySide6.QtWidgets import QApplication,QMessageBox,QPushButton
from PySide6.QtQuick import QQuickItem
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtCore import Qt,QTimer
from PySide6.QtTest import QTest
from main import Center, Operation, STYLE, ModuleSwitch
from modules import MODULES, APPLETS, CONFIG, STATE

assert all(mod.local.is_relative_to(base) for mod in MODULES)
assert STATE.is_relative_to(base)
panels = []
native = [["kickoff","panelspacer","digitalclock","systemtray"],["kickoff","marginsseparator","icontasks"]]
for i,edge in enumerate(("top","bottom")):
    items = [dict(id=i*10+j+1,type="org.kde.plasma."+name) for j,name in enumerate(native[i])]
    panels.append(dict(location=edge,id=17+i,height=[20,42][i],screen=0,floating=bool(i),hiding="none",
                       items=items,counter=100*(i+1)))
db.write_text(json.dumps(panels))
APPLETS.write_text("".join(f"[Containments][{17+i}]\nplugin=org.kde.panel\nlocation={3+i}\nlastScreen=0\n" for i in range(2)))
(CONFIG/"plasmashellrc").write_text("[PlasmaViews][Panel 17][Defaults]\nthickness=20\n")
app = QApplication([])
app.setStyle("Fusion")
app.setStyleSheet(STYLE)
w = Center()
w.show()


def settle(condition):
    for _ in range(500):
        QTest.qWait(40)
        if condition():
            return
    raise AssertionError("operation timed out")


def refresh():
    w.refresh()
    settle(lambda: not w.timeout.isActive())
    assert w.live


def operate(i,action):
    dialog = Operation(w,w.items[i],action)
    dialog.show()
    settle(lambda:not dialog.running)
    assert dialog.go.isVisible(),dialog.output.toPlainText()
    assert not any(b.text().strip() == "Reload Plasma…" for b in dialog.findChildren(QPushButton))
    QTest.mouseClick(dialog.go,Qt.LeftButton)
    settle(lambda:not dialog.running)
    assert dialog.proc.exitCode()==0,dialog.output.toPlainText()
    if action == "update" and i == 1:
        assert "Overview" in dialog.subtitle.text()
        assert not any(b.text().strip() == "Reload Plasma…" for b in dialog.findChildren(QPushButton))
    dialog.close()
    refresh()
    assert w.items[i].installed == (action!="remove")
    if action != "remove":
        assert w.items[i].connected


errors = []
def close_error():
    for dialog in app.topLevelWidgets():
        if isinstance(dialog,QMessageBox) and dialog.isVisible():
            errors.append(dialog.text())
            dialog.accept()
timer=QTimer(interval=100)
timer.timeout.connect(close_error)
timer.start()


def toggle(i):
    old = w.items[i]
    switch = w.scroll.widget().findChild(ModuleSwitch,"switch_"+old.module.key)
    assert switch.isEnabled() and switch.isChecked()==old.connected
    QTest.mouseClick(switch,Qt.LeftButton)
    settle(lambda: not w.switching and w.child is None)
    assert not errors,errors
    new = w.items[i]
    assert new.connected != old.connected and new.disabled == old.connected
    assert new.data["widgetId"]==old.data["widgetId"] and new.installed
    if i==0:
        assert json.loads(db.read_text())[0]["height"] == (42 if new.connected else 20)


def reload_control(text="Reload Plasma…"):
    matches = [b for b in w.scroll.widget().findChildren(QPushButton) if b.text().strip() == text]
    assert len(matches) == 1
    return matches[0]


refresh()
assert not reload_control().isEnabled()
for i in range(3):
    operate(i,"install")
assert w.language.currentData() == "en"
assert w.windowTitle() == "HeyDEar Control Center"
# Never launch a real terminal or restart the shell in this test.
with patch("main.shutil.which", return_value="/test/konsole"):
    operate(1, "update")
    for i in range(len(w.items)):
        w.select(i)
        assert not any(b.text().strip() == "Reload Plasma…" for b in w.scroll.widget().findChildren(QPushButton))
    w.select(-1)
    with patch("main.QProcess.startDetached", return_value=(True, 1)) as start:
        for lang, text in enumerate(("Reload Plasma…", "Muat ulang Plasma…")):
            w.language.setCurrentIndex(lang)
            btn = reload_control(text)
            assert btn.isEnabled() and "Konsole" in btn.toolTip()
            start.assert_not_called()
            QTest.mouseClick(btn, Qt.LeftButton)
            start.assert_called_once_with("/test/konsole", ["--hold", "-e", sys.executable, "-B", str(here.parent/"reload.py")])
            start.reset_mock()
    w.language.setCurrentIndex(0)
with patch("main.shutil.which", return_value=None):
    w.select(-1)
    assert not reload_control().isEnabled() and "Sign out" in reload_control().toolTip()
w.select(-1)
print("Overview • global reload prompt, translations, missing Konsole OK", flush=True)

import reload as prompts
with patch("reload.subprocess.check_output", return_value="901") as show, \
     patch("reload.inventory", return_value=w.records), patch("reload.check_edit_mode"), \
     patch("reload.subprocess.run") as run, patch("builtins.input", return_value="yes"):
    prompts.run()
    assert show.call_count == 2
    assert len(run.call_args_list) == 2
    assert run.call_args_list[0].args[0] == MODULES[0].command("backup")
    assert run.call_args_list[1].args[0] == ["systemctl", "--user", "restart", prompts.SERVICE]
print("Overview • three active widgets, one backup and one simulated restart", flush=True)
for i, field, value, save_button in [(0, "glassJson", [27,27,27], "saveGlass"), (2,"styleJson",39,"save")]:
    w.select(i)
    entry = next(btn for btn in w.scroll.widget().findChildren(QPushButton) if btn.text().strip()=="Settings")
    QTest.mouseClick(entry,Qt.LeftButton)
    QTest.qWait(80)
    assert w.editing and w.editor and w.scroll.widget().findChild(QQuickWidget)
    assert not any(x.isVisible() for x in app.topLevelWidgets() if x != w)
    draft = w.editor.property("draft").toVariant()
    draft["opacity"] = value
    w.editor.setProperty("draft",draft)
    if "--capture" in sys.argv and i == 2:
        assert w.grab().save(str(here.parent/"docs/settings-en.png"))
    w.language.setCurrentIndex(1)
    QTest.qWait(100)
    assert w.windowTitle() == "Pusat Kontrol HeyDEar"
    if "--capture" in sys.argv and i == 0:
        assert w.grab().save(str(here.parent/"docs/settings-id.png"))
    assert w.nav[0].text().strip() == "Ringkasan"
    assert w.editor.property("draft") == draft
    save = w.editor.findChild(QQuickItem,save_button)
    assert save.property("text") == "Simpan"
    assert not w.scroll.horizontalScrollBar().maximum()
    save.click()
    settle(lambda: not w.child and not w.timeout.isActive())
    assert not w.editing, w.note.text()
    assert json.loads(w.items[i].data[field])["opacity"] == value
    dialog = Operation(w,w.items[i],"check")
    dialog.show()
    settle(lambda:not dialog.running)
    assert dialog.subtitle.text()=="Selesai.",dialog.output.toPlainText()
    assert ("Panel atas" if i==0 else "Pemeriksaan selesai") in dialog.output.toPlainText()
    dialog.close()
    w.language.setCurrentIndex(0)
    w.select(i, True)
    # Another settings editor may change the value while the page is open.
    previous = json.loads(db.read_text())
    changed = json.loads(db.read_text())
    panel = 0 if i == 0 else 1
    changed[panel]["items"][-1]["data"][field] = ""
    db.write_text(json.dumps(changed))
    w.editor.findChild(QQuickItem,save_button).click()
    settle(lambda: w.child is None)
    assert w.editing and "Settings changed" in w.note.text(), w.note.text()
    assert json.loads(db.read_text())[panel]["items"][-1]["data"][field] == ""
    db.write_text(json.dumps(previous))
    w.select(-1)
    QTest.qWait(50)
    assert not any(b.text().strip()=="Uninstall" for b in w.scroll.widget().findChildren(QPushButton))
    print(MODULES[i].name, "• embedded editor, language, draft, verified save OK",flush=True)
live = json.loads(db.read_text())
glass = json.dumps(dict(opacity=[13]*3,blur=[True]*3,linked=True,popupOpacity=[66,74]))
style = json.dumps(dict(opacity=44,radius=15))
live[0]["items"][-1]["data"]["glassJson"] = glass
live[1]["items"][-1]["data"]["styleJson"] = style
db.write_text(json.dumps(live))
refresh()
for i in range(3):
    toggle(i)
    toggle(i)
    toggle(i)
    operate(i,"remove")
    assert all(w.items[j].connected for j in range(3) if i!=j)
    operate(i,"install")
    assert w.items[0].data["glassJson"]==glass and w.items[2].data["styleJson"]==style
    print(MODULES[i].name, "• off/on, uninstall while off, reinstall and retained appearance OK",flush=True)
for i in (2,1,0):
    operate(i,"remove")
assert all(not mod.local.exists() for mod in MODULES)
for i,p in enumerate(json.loads(db.read_text())):
    assert [x["type"].split(".")[-1] for x in p["items"]]==native[i]
w.close()
print("All original widgets retained • test panel, isolated user packages")
