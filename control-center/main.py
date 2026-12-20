"""HeyDEar Control Center for KDE Plasma."""
import configparser
import json
from i18n import tr, language, choose
from reports import report
from settings import apply_palette, build_editor
import os
import platform
import shutil
import subprocess
import sys

from PySide6.QtCore import Qt, QProcess, QTimer, QSize
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QDialog, QWidget, QPlainTextEdit, QMessageBox,
                               QScrollArea, QLayout, QCheckBox, QComboBox)
from design import LOGO, STYLE, TEAL, MUTED, WHITE, ModuleSwitch, Banner, button, label, layout, tile, badge, card
from modules import LIVE, Status, saved, parse_live
from registry import MODULES, ROOT, UNAVAILABLE


def machine():
    try:
        name = platform.freedesktop_os_release()["NAME"]
    except (OSError, KeyError):
        name = platform.system()
    session = os.getenv("XDG_SESSION_TYPE","").capitalize()
    try:
        shell = subprocess.check_output(["plasmashell","--version"], timeout=3, text=True,
                                        stderr=subprocess.DEVNULL).strip().split()[-1]
    except (OSError, subprocess.SubprocessError, IndexError):
        shell = ""
    return "   ·   ".join(filter(None,[name,"KDE Plasma "+shell,session]))


def offline():
    try:
        return saved()
    except (OSError, configparser.Error, UnicodeError):
        return None


def plasma_reload_button(parent):
    # Reuse the existing interactive backup/reload script. Never pass it an answer.
    script = ROOT / "control-center/reload.py"
    terminal = shutil.which("konsole")

    def prompt():
        started, _ = QProcess.startDetached(terminal, ["--hold", "-e", sys.executable, "-B", str(script)])
        if not started:
            QMessageBox.warning(parent, tr("Reload Plasma…"),
                                tr("Could not open Konsole. Sign out and back in to load the update."))

    control = button(" Reload Plasma…", prompt, "system")
    hint = "Confirm in Konsole to back up panel settings and restart Plasma Shell. Apps stay open."
    reason = ""
    if not terminal or not script.is_file():
        reason = "Reload unavailable. Sign out and back in to load updates."
    elif not parent.live:
        reason = "Refresh in a running Plasma session."
    elif not any(item.connected and item.version for item in parent.items):
        reason = "Activate a HeyDEar module first."
    control.setEnabled(not reason)
    control.setToolTip(tr(reason or hint))
    control.setAccessibleDescription(control.toolTip())
    control.setAutoDefault(False)
    return control


class Operation(QDialog):
    """Run a module command asynchronously. Require an explicit click after review."""
    def __init__(self, parent, status, action):
        super().__init__(parent)
        self.setWindowTitle(tr("HeyDEar · " + status.module.name))
        self.setModal(True)
        self.resize(680,430)
        self.module = status.module
        self.action = action
        self.running = False
        self.did_write = False
        titles = dict(check="Check setup", backup="Create backup", install="Install",
                      remove="Uninstall", update="Update")
        title = tr(titles[action])
        box = layout(self,margin=22,gap=14)
        box.addWidget(label(title+"  ·  "+self.module.name,19,WHITE,True))
        self.subtitle = label("Reading module information…",14,MUTED,wrap=True)
        box.addWidget(self.subtitle)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(1000)
        box.addWidget(self.output)
        self.restore = QCheckBox(tr("Restore my previous appearance settings"))
        self.restore.setChecked(action=="install" and status.can_restore)
        self.restore.setVisible(self.restore.isChecked())
        box.addWidget(self.restore)
        footer = layout(None,True,gap=8)
        box.addLayout(footer)
        footer.addStretch()
        self.dismiss = button("Close",self.accept)
        footer.addWidget(self.dismiss)
        self.go = button(title,self.apply,kind="danger" if action=="remove" else "primary")
        self.go.setAutoDefault(False)
        self.go.hide()
        footer.addWidget(self.go)
        if action == "remove" and self.module.adapter.edge == "bottom":
            self.output.setPlainText(
                tr("Remove {} from the bottom panel and uninstall its matching local package.").format(self.module.name) + "\n\n" +
                tr("The module will back up the panel configuration before removing the widget. "
                   "Locally edited package files will be kept.") + "\n\n" +
                tr(self.module.remove_note))
            self.plan_ready()
        else:
            self.run({"install":"check","update":"plan_update","remove":"plan_remove"}.get(action,action))

    def plan_ready(self):
        text = "Review these changes before continuing. The module creates a backup."
        if self.action == "remove":
            text = tr("Remove {} from Plasma? You can install it again from Overview.").format(self.module.name)
            if self.module.has_editor:
                text += " " + tr("Appearance settings are saved for reinstallation.")
        self.subtitle.setText(tr(text))
        self.go.show()
        self.dismiss.setText(tr("Cancel"))
        self.dismiss.setDefault(True)
        self.dismiss.setFocus()

    def apply(self):
        self.did_write = True
        self.restore.setEnabled(False)
        self.go.hide()
        self.dismiss.setText(tr("Close"))
        self.run(self.action)

    def run(self, action):
        self.running = True
        self.dismiss.setEnabled(False)
        self.output.clear()
        self.subtitle.setText(tr("Working…" if self.did_write or action=="backup" else "Checking the current setup…"))
        self.proc = QProcess(self)
        self.proc.setWorkingDirectory(str(self.module.folder))
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.finished.connect(lambda code, how: self.complete(code == 0 and how == QProcess.NormalExit))
        self.proc.errorOccurred.connect(self.error)
        cmd = self.module.control_command(action, self.restore.isChecked() and self.did_write)
        self.proc.start(cmd[0],cmd[1:])
        self.proc.closeWriteChannel()

    def error(self, error):
        if error == QProcess.FailedToStart:
            self.complete(False)

    def complete(self, success):
        self.running = False
        self.dismiss.setEnabled(True)
        text = bytes(self.proc.readAllStandardOutput()).decode(errors="replace").strip()
        output = report(text)
        if success and self.action == "update" and not self.did_write:
            output = output.replace(report("Tanpa perubahan. Gunakan ./update.sh --apply dari Konsole."),
                                    tr("No changes made. Select Update to continue."))
        self.output.setPlainText(output or (tr("Done.") if success else self.proc.errorString()))
        if not success:
            self.subtitle.setText(tr("The operation failed. Check the module output below."))
        elif not self.did_write and self.action in ("install","update","remove"):
            self.plan_ready()
        elif self.did_write and self.action == "remove":
            self.subtitle.setText(tr("Uninstalled. Close this window to see the Install button."))
        elif self.did_write and self.action == "update":
            self.subtitle.setText(tr("Package updated. Select Reload Plasma… in Overview or sign out and back in to load the update."))
        else:
            self.subtitle.setText(tr("Completed."))

    def reject(self):
        if not self.running:
            super().reject()


class Center(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("HeyDEar Control Center"))
        self.setObjectName("main")
        apply_palette()
        self.resize(1040,708)
        self.setMinimumSize(900,545)
        self.machine = machine()
        self.items = []
        self.live = False
        self.index = -1
        self.child = None
        self.switching = False
        self.editor = None
        self.editing = False
        self.notice = ""
        row = layout(self,True)
        side = QWidget()
        side.setObjectName("sidebar")
        side.setFixedWidth(222)
        row.addWidget(side)
        stack = layout(side,margin=16,gap=6)
        brand = layout(None,True,margin=7,gap=11)
        logo = label("")
        logo.setPixmap(QIcon(LOGO).pixmap(QSize(40,40),self.devicePixelRatioF()))
        brand.addWidget(logo)
        name = layout(None,gap=1)
        name.addWidget(label("HeyDEar",20,WHITE,True))
        self.brand = label("Control Center",12,MUTED)
        name.addWidget(self.brand)
        brand.addLayout(name,1)
        stack.addLayout(brand)
        stack.addSpacing(23)
        self.modules_label = None
        self.nav = []
        for i,mod in enumerate((None,*MODULES),-1):
            if i==0:
                stack.addSpacing(17)
                self.modules_label = label("    MODULES",11,"#8b9dbf",True)
                stack.addWidget(self.modules_label)
                stack.addSpacing(3)
            nav = button("   "+(mod.name if mod else "Overview"),lambda page=i:self.select(page),
                         mod.key if mod else "overview","nav")
            nav.setCheckable(True)
            nav.setFixedHeight(44)
            stack.addWidget(nav)
            self.nav.append(nav)
        stack.addStretch()
        self.language_label = label("Language",12,MUTED,True)
        stack.addWidget(self.language_label)
        self.language = QComboBox()
        self.language.addItem("English", "en")
        self.language.addItem("Bahasa Indonesia", "id")
        self.language.setCurrentIndex(self.language.findData(language()))
        self.language.setAccessibleName(tr("Language"))
        self.language.currentIndexChanged.connect(self.change_language)
        stack.addWidget(self.language)
        stack.addSpacing(8)
        self.connection = label("",13,TEAL,True)
        self.note = label("",12,MUTED,wrap=True)
        footer = card()
        panel = layout(footer,margin=13,gap=5)
        panel.addWidget(self.connection)
        panel.addWidget(self.note)
        stack.addWidget(footer)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        row.addWidget(self.scroll,1)
        self.probe = QProcess(self)
        self.probe.finished.connect(self.finish_probe)
        self.probe.errorOccurred.connect(self.probe_error)
        self.timeout = QTimer(self,singleShot=True,interval=4500)
        self.timeout.timeout.connect(self.probe.kill)
        self.populate(offline(),False)
        self.refresh()
        QShortcut(QKeySequence("F5"),self,activated=self.refresh)
        QShortcut(QKeySequence("Alt+Left"),self,activated=lambda:self.select(self.index if self.editing else -1))

    def change_language(self):
        persisted = choose(self.language.currentData())
        self.setWindowTitle(tr("HeyDEar Control Center"))
        self.brand.setText(tr("Control Center"))
        if self.modules_label:
            self.modules_label.setText(tr("    MODULES"))
        self.language_label.setText(tr("Language"))
        self.language.setAccessibleName(tr("Language"))
        self.nav[0].setText(tr("   Overview"))
        draft = self.editor.property("draft") if self.editor else None
        if hasattr(draft, "toVariant"):
            draft = draft.toVariant()
        self.status_text()
        self.select(self.index, self.editing, draft)
        if not persisted:
            self.note.setText(tr("Could not save the language preference."))

    def refresh(self):
        if self.child or self.probe.state()!=QProcess.NotRunning:
            return
        self.connection.setText(tr("Checking Plasma…"))
        self.timeout.start()
        self.probe.start(LIVE[0],LIVE[1:])

    def probe_error(self, error):
        if error == QProcess.FailedToStart:
            self.timeout.stop()
            self.populate(offline(),False)

    def finish_probe(self,code,how):
        self.timeout.stop()
        data = bytes(self.probe.readAllStandardOutput()).decode(errors="replace")
        self.probe.readAllStandardError()
        if code == 0 and how == QProcess.NormalExit:
            try:
                self.populate(parse_live(data),True)
                return
            except ValueError:
                pass
        self.populate(offline(),False)

    def populate(self,records,live):
        self.live = live
        self.items = [Status(mod,records,live) for mod in MODULES]
        self.records = records
        self.status_text()
        self.select(self.index)
        if self.switching:
            self.switching = False
            self.setEnabled(True)

    def status_text(self):
        self.connection.setText(tr("●  Plasma connected" if self.live else "◌  Saved configuration"))
        self.note.setText(tr("Reading the active KDE session." if self.live else
                          "Live status unavailable. Showing settings on disk." if self.records is not None else
                          "Panel settings unavailable. Showing local packages."))

    def select(self,index,editing=False,draft=None):
        self.editing = editing
        self.editor = None
        self.index = index
        if self.nav[index+1].isVisible():
            self.nav[index+1].setFocus(Qt.OtherFocusReason)
        for i,nav in enumerate(self.nav):
            nav.setChecked(i==index+1)
        page = QWidget()
        page.setObjectName("content")
        box = layout(page,margin=30,gap=14)
        box.setSizeConstraint(QLayout.SetMinimumSize)
        head = layout(None,True,gap=8)
        if index >= 0:
            head.addWidget(button("",lambda:self.select(index if editing else -1),"back","quiet",
                                  "Back to module" if editing else "Back to overview"))
        head.addWidget(label("Overview" if index<0 else self.items[index].module.name,25,WHITE,True))
        if editing:
            head.addWidget(label("Settings" if self.live and self.items[index].connected else "Settings preview",17,MUTED))
        head.addStretch()
        if index < 0:
            head.addWidget(plasma_reload_button(self))
        head.addWidget(button(" Refresh",self.refresh,"refresh","quiet","Refresh status (F5)"))
        box.addLayout(head)
        box.addSpacing(2)
        if self.notice:
            box.addWidget(label(self.notice,14,TEAL,True,True))
            self.notice = ""
        if editing:
            item = self.items[index]
            writable = self.live and item.installed and item.connected
            if not writable:
                box.addWidget(label("Preview only. Activate the module in Plasma to save changes.",13,MUTED,wrap=True))
            frame, self.editor = build_editor(item, writable, lambda value:self.save(item,value),
                                              lambda:self.select(index), draft)
            box.addWidget(frame)
        elif index<0:
            count = sum(item.installed for item in self.items)
            box.addWidget(Banner(count,self.machine))
            if UNAVAILABLE:
                box.addWidget(label(tr("Incomplete module folders skipped • {}").format(", ".join(UNAVAILABLE)),13,MUTED,wrap=True))
            box.addSpacing(5)
            heading = layout(None,True)
            heading.addWidget(label("Modules",18,WHITE,True))
            heading.addStretch()
            active = sum(item.connected and item.installed for item in self.items)
            summary = tr("{} of {} installed").format(count,len(self.items))
            heading.addWidget(label(tr("{} active").format(active)+"   ·   "+summary if self.live else summary,13,MUTED))
            box.addLayout(heading)
            hint = ("Turn a module off to keep its settings. Open its details for more options."
                    if self.live else "Switches show saved values. Connect to Plasma and refresh to make changes.")
            if not MODULES:
                hint = "No modules found. Place a supported module folder beside control-center and reopen the app."
            box.addWidget(label(hint,13,MUTED,wrap=True))
            for i,item in enumerate(self.items):
                box.addWidget(self.module_row(i,item))
        else:
            self.details(box,self.items[index])
        box.addStretch()
        previous = self.scroll.takeWidget()
        if previous is not None:
            previous.deleteLater()
        self.scroll.setWidget(page)
        self.scroll.verticalScrollBar().setValue(0)

    def shortcut(self,item):
        mod = item.module
        if not item.installed:
            return self.operation_button(item,"install","Install")
        if not item.switchable and self.live:
            return self.operation_button(item,"install","Reconnect")
        if item.update:
            return self.operation_button(item,"update","Update")
        if mod.has_editor and self.live and item.connected:
            return button(" Settings",lambda:self.select(MODULES.index(mod),True),"settings")
        return button(" Preview",lambda:self.preview(mod),"preview")

    def module_row(self,index,item):
        mod = item.module
        frame = card()
        row = layout(frame,True,margin=15,gap=10)
        row.addWidget(tile(mod))
        text = layout(None,gap=4)
        title = layout(None,True,gap=9)
        title.addWidget(label(mod.name,16,WHITE,True))
        title.addWidget(label("v"+(item.version or item.source or "—"),12,MUTED))
        title.addStretch()
        text.addLayout(title)
        text.addWidget(label(mod.description,13,MUTED,wrap=True))
        row.addLayout(text,1)
        if item.switchable:
            row.addWidget(ModuleSwitch(item,self.live,self.toggle))
        elif item.installed or item.present:
            row.addWidget(badge(item))
        row.addWidget(self.shortcut(item))
        row.addWidget(button("",lambda:self.select(index),"next","quiet",tr("Manage {}").format(mod.name)))
        return frame

    def details(self,box,item):
        mod = item.module
        panel = card()
        summary = layout(panel,margin=19,gap=16)
        title = layout(None,True,gap=14)
        title.addWidget(tile(mod))
        title.addWidget(label(mod.description,15,WHITE,True,True),1)
        if item.switchable:
            title.addWidget(ModuleSwitch(item,self.live,self.toggle))
        else:
            title.addWidget(badge(item))
        summary.addLayout(title)
        buttons = layout(None,True,gap=10)
        if mod.has_editor and item.installed:
            settings = button(" Settings",lambda:self.select(MODULES.index(mod),True),"settings","primary")
            self.needs_session(settings,item.connected)
            buttons.addWidget(settings)
        if not mod.has_editor or not (self.live and item.installed and item.connected):
            buttons.addWidget(button(" Preview",lambda:self.preview(mod),"preview"))
        buttons.addStretch()
        guide = label(mod.guide,13,MUTED,wrap=True)
        guide.hide()
        buttons.addWidget(button(" Guide",lambda:guide.setVisible(guide.isHidden()),"guide","quiet"))
        summary.addLayout(buttons)
        summary.addWidget(guide)
        if item.switchable:
            summary.addWidget(label(tr(mod.off_note)+" "+tr("Your settings stay saved."),13,MUTED,wrap=True))
        if not mod.has_editor:
            summary.addWidget(label("Preview opens the launcher in a separate window. Selecting an app will launch it.",13,MUTED,wrap=True))
        box.addWidget(panel)
        box.addWidget(label("Current configuration" if self.live else "Saved configuration",16,WHITE,True))
        details = card()
        rows = layout(details,margin=18,gap=10)
        for key,val in item.details():
            line = layout(None,True,gap=12)
            line.addWidget(label(key,14,MUTED))
            line.addStretch()
            line.addWidget(label(val,14,WHITE,True))
            rows.addLayout(line)
        box.addWidget(details)
        box.addWidget(label("Manage module",16,WHITE,True))
        manage = layout(None,True,gap=8)
        manage.addWidget(self.operation_button(item,"check","Check setup","check"))
        manage.addWidget(self.operation_button(item,"backup","Back up","backup"))
        manage.addStretch()
        if not item.installed or not item.switchable:
            manage.addWidget(self.operation_button(item,"install","Reconnect" if item.installed else "Install"))
        elif item.update:
            manage.addWidget(self.operation_button(item,"update","Update"))
        if item.installed or item.present:
            manage.addWidget(self.operation_button(item,"remove","Uninstall"))
        box.addLayout(manage)
        if not self.live:
            box.addWidget(label("Open this app in your Plasma session to manage the panel or save changes.",13,MUTED,wrap=True))

    def needs_session(self,btn,ready=True):
        if not self.live or not ready:
            btn.setEnabled(False)
            btn.setToolTip(tr("Refresh in a running Plasma session." if not self.live else "Connect the widget first."))

    def operation_button(self,item,action,title,glyph=""):
        kind = "danger" if action=="remove" else "primary" if action in ("install","update") else "button"
        btn = button((" " if glyph else "")+title,lambda:self.operate(item,action),glyph,kind)
        if action not in ("check","backup"):
            self.needs_session(btn)
        return btn

    def operate(self,item,action):
        dialog = Operation(self,item,action)
        dialog.exec()
        if dialog.did_write:
            self.refresh()
        dialog.deleteLater()

    def toggle(self,item):
        if not self.live or not item.switchable or self.child is not None:
            return
        self.switching = True
        self.connection.setText(tr("Updating {}…").format(item.module.name))
        self.note.setText(tr("Waiting for Plasma to confirm the change."))
        self.launch(item.module, "disable" if item.connected else "enable")

    def preview(self,mod):
        if not mod.has_editor:
            self.launch(mod,"preview")
        else:
            self.select(MODULES.index(mod),True)

    def save(self,item,value):
        if not self.live or self.child or not self.editor:
            return
        self.connection.setText(tr("Saving settings…"))
        self.launch(item.module,"save")
        if self.child:
            self.child.write(json.dumps({"before":item.data, "value":value}).encode())
            self.child.closeWriteChannel()

    def launch(self,mod,action):
        cmd = mod.control_command(action)
        self.child = QProcess(self)
        self.child.setWorkingDirectory(str(mod.folder))
        self.child.setProcessChannelMode(QProcess.MergedChannels)
        self.child.errorOccurred.connect(self.child_error)
        self.child.finished.connect(self.child_finished)
        self.setEnabled(False)
        if not self.switching and action != "save":
            self.setWindowTitle(tr("{} open · HeyDEar Control Center").format(mod.name))
        self.child.start(cmd[0],cmd[1:])

    def child_error(self,error):
        if error == QProcess.FailedToStart:
            self.child_finished(1,QProcess.CrashExit)

    def child_finished(self,code,how):
        proc,self.child = self.child,None
        if not self.switching:
            self.setEnabled(True)
        self.setWindowTitle(tr("HeyDEar Control Center"))
        if self.editing:
            if code or how!=QProcess.NormalExit:
                self.status_text()
                message = bytes(proc.readAllStandardOutput()).decode(errors="replace").strip()
                self.note.setText(report(message.splitlines()[-1]) if message else proc.errorString())
                proc.deleteLater()
                return
            self.notice = "Settings saved."
            self.setEnabled(False)
            self.switching = True
        if code or how!=QProcess.NormalExit:
            msg = bytes(proc.readAllStandardOutput()).decode(errors="replace").strip()
            title = "Could not switch module" if self.switching else "Could not open module"
            self.setEnabled(True)
            QMessageBox.warning(self,tr(title),report(msg[-1000:]) or proc.errorString())
        proc.deleteLater()
        self.refresh()

    def closeEvent(self,event):
        if self.child is not None:
            event.ignore()
            return
        if self.probe.state()!=QProcess.NotRunning:
            self.probe.kill()
            self.probe.waitForFinished(1000)
        super().closeEvent(event)


if __name__=="__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("HeyDEar")
    app.setDesktopFileName("io.github.heyrm.controlcenter")
    app.setWindowIcon(QIcon(LOGO))
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = Center()
    window.show()
    sys.exit(app.exec())
