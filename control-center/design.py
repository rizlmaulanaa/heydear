from pathlib import Path
from i18n import tr
from PySide6.QtCore import Qt, QSize, QRectF
from PySide6.QtGui import (QColor, QIcon, QPainter, QPainterPath, QPixmap,
                           QLinearGradient, QRadialGradient, QPen)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QCheckBox, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                               QFrame, QSizePolicy)

LOGO = str(Path(__file__).with_name("heydear.svg"))
WHITE, MUTED, TEAL = "#eff5ff", "#a0aec8", "#61e3d5"
CARD_BG = "#141f34"
GLYPHS = {
    "overview": '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
    "topbar": '<rect x="2" y="4" width="20" height="16" rx="3"/><path d="M2 10h20M6 7h2m9 0h1"/>',
    "launcher": ''.join(f'<circle cx="{x}" cy="{y}" r="1.1"/>' for x in (5,12,19) for y in (5,12,19)),
    "dock": '<rect x="2" y="11" width="20" height="9" rx="4"/><path d="M7 15.5h.3m4.55 0h.3m4.55 0h.3M8 6h8"/>',
    "refresh": '<path d="M20 10a8 8 0 1 0-1.5 7M20 4v6h-6"/>',
    "next": '<path d="M9 5l7 7-7 7"/>',
    "back": '<path d="M15 5l-7 7 7 7"/>',
    "settings": '<path d="M3 7h4m5 0h9M3 17h9m5 0h4"/><circle cx="9.5" cy="7" r="2.5"/><circle cx="14.5" cy="17" r="2.5"/>',
    "preview": '<path d="M2 12q10-15 20 0-10 15-20 0Z"/><circle cx="12" cy="12" r="3"/>',
    "backup": '<path d="M4 14v5q0 2 2 2h12q2 0 2-2v-5M12 3v12m-5-5 5 5 5-5"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "guide": '<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
    "system": '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M12 17v4M8 21h8"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10v.3"/>',
}


def icon(name, color=WHITE):
    source = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" stroke="{color}" '
              f'fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</svg>')
    pix = QPixmap(72,72)
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    QSvgRenderer(source.encode()).render(painter)
    painter.end()
    return QIcon(pix)


def layout(widget, horizontal=False, margin=0, gap=0):
    box = QHBoxLayout(widget) if horizontal else QVBoxLayout(widget)
    box.setContentsMargins(margin,margin,margin,margin)
    box.setSpacing(gap)
    return box


def label(text, size=14, color=WHITE, bold=False, wrap=False):
    view = QLabel(tr(text))
    view.setTextFormat(Qt.PlainText)
    view.setWordWrap(wrap)
    view.setStyleSheet(f"font-size:{size}px;color:{color};font-weight:{600 if bold else 400};background:transparent;border:none;")
    return view


def button(text, callback, glyph="", kind="button", hint=""):
    view = QPushButton(tr(text))
    view.setObjectName(kind)
    view.setCursor(Qt.PointingHandCursor)
    view.setMinimumHeight(36)
    if glyph:
        view.setIcon(icon(glyph, "#092a37" if kind=="primary" else "#c2d6f4"))
        view.setIconSize(QSize(18,18))
    if hint:
        view.setToolTip(tr(hint))
        view.setAccessibleName(tr(hint))
    view.clicked.connect(lambda checked=False: callback())
    return view


def tile(module, size=50):
    view = QLabel()
    view.setFixedSize(size,size)
    view.setAlignment(Qt.AlignCenter)
    view.setPixmap(icon(module.key,module.color).pixmap(QSize(28,28), view.devicePixelRatioF()))
    view.setStyleSheet(f"background:#1d{module.color[1:]}; border:1px solid #30{module.color[1:]}; border-radius:14px")
    return view


def badge(status):
    color = {"Installed":"#83c7ff","Active":TEAL,"Not installed":MUTED}.get(status.label,"#ffc18b")
    chip = label("●  "+tr(status.label))
    chip.setStyleSheet(f"font-size:12px; color:{color};background:#15{color[1:]};padding:5px 10px;border-radius:12px")
    chip.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Fixed)
    return chip


def card():
    box = QFrame()
    box.setObjectName("card")
    return box


class Banner(QWidget):
    """Draw a scalable Midnight Glass landscape without loading desktop files."""
    def __init__(self, count, machine):
        super().__init__()
        self.setFixedHeight(159)
        box = layout(self,margin=25,gap=5)
        box.addStretch()
        box.addWidget(label("DESKTOP STYLE",11,"#82eee4",True))
        box.addWidget(label("Midnight Glass",28,WHITE,True))
        box.addWidget(label(machine,13,"#ccdaf3"))
        box.addStretch()
        self.setAccessibleName(f"Midnight Glass, {count} modules installed")

    def paintEvent(self,event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w,h = self.width(), self.height()
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(.5,.5,w-1,h-1),18,18)
        p.setClipPath(clip)
        sky = QLinearGradient(0,h,w,0)
        for x,c in [(0,"#121e3a"),(.35,"#192a59"),(.68,"#3044a0"),(1,"#522d70")]:
            sky.setColorAt(x,QColor(c))
        p.fillRect(self.rect(),sky)
        glow = QRadialGradient(w*.79,h*.42,w*.33)
        glow.setColorAt(0,QColor("#a5a5a3ff"))
        glow.setColorAt(1,QColor("#008a98ff"))
        p.fillRect(self.rect(),glow)
        for middle,peak,end,c1,c2,line in [
            (.69,.13,.34,"#6088ff","#102563","#87abff"),
            (.60,.57,.45,"#265fe3","#0a184f","#6bb0ff"),
            (.78,.40,.02,"#2967c7","#111639","#a8dfff"),
            (.83,.68,.35,"#124c9f","#08122b","#619dff")]:
            path = QPainterPath()
            path.moveTo(w*.24,h+4)
            path.cubicTo(w*.42,h*1.19,w*(middle-.11),h*peak,w*middle,h*peak)
            path.cubicTo(w*(middle+.12),h*peak,w*.91,h*(end+.32),w*1.04,h*end)
            path.lineTo(w+32,h+4)
            path.closeSubpath()
            fill = QLinearGradient(w*middle,h*peak,w*(middle+.05),h*1.08)
            fill.setColorAt(0,QColor(c1))
            fill.setColorAt(.83,QColor(c2))
            p.fillPath(path,fill)
            p.setPen(QPen(QColor(line),1.2))
            p.drawPath(path)
        shade = QLinearGradient(0,0,w*.66,0)
        shade.setColorAt(.48,QColor("#ff152449"))
        shade.setColorAt(1,QColor("#00152449"))
        p.fillRect(self.rect(),shade)
        p.setPen(QPen(QColor("#445e9ed9"),1))
        p.drawPath(clip)
        p.end()


STYLE = """
QWidget {color:#eff5ff; font-size:14px;}
QWidget#main, QDialog { background:#0c1221; }
QWidget#sidebar { background:#111a2e; border-right:1px solid #233047; }
QFrame#card { background:%(card)s; border:1px solid #25334b; border-radius:15px; }
QPushButton { padding: 0 13px; background:#202f48; color:#e9f2ff; border:1px solid #344660; border-radius:9px; font-weight:500; }
QPushButton:hover { background:#2a4060; border-color:#49648c; }
QPushButton:pressed { background:#182641; }
QPushButton#nav { text-align:left; padding:0 14px; border:1px solid transparent; background:transparent; color:#bfcee5; }
QPushButton#nav:hover, QPushButton#quiet:hover { background:#1a2b47; }
QPushButton#nav:checked { background:#203957; color:#91f6ea; border-color:#305471; }
QPushButton#quiet { background:transparent; border:1px solid transparent; padding:0 7px; color:#b6c8e4; }
QPushButton#primary { background:#68e4da; border-color:#68e4da; color:#092a37; font-weight:600; }
QPushButton#primary:hover { background:#9bf4e9; }
QPushButton#danger {color:#ffa7b7;background:#301e30;border-color:#66364a;}
QPushButton#danger:hover {background:#542636;}
QPushButton:disabled, QPushButton#primary:disabled, QPushButton#danger:disabled {color:#8995ad; background:#20293c; border-color:#28364a;}
QPushButton:focus, QPushButton#quiet:focus, QPushButton#nav:focus, QPushButton#danger:focus, QPushButton#primary:focus {border:1px solid #7bbaff;}
QComboBox {background:#182640; color:#eff5ff; padding:8px; border:1px solid #324866; border-radius:8px;}
QComboBox:focus {border-color:#61e3d5;}
QComboBox QAbstractItemView {background:#182640; color:#eff5ff; selection-background-color:#285481;}
QPlainTextEdit {background:#0a101e; color:#c3d6f4; border:1px solid #293a58; border-radius:10px; padding:12px; font-size:13px; selection-background-color:#2d5274;}
QToolTip {background:#192944; color:white; border:1px solid #425678; padding:5px;}
QScrollArea, QWidget#content { border:none; background:transparent; }
QScrollBar:vertical { background:transparent; width:8px; }
QScrollBar::handle:vertical { background:#425575; border-radius:4px; min-height:32px; }
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical { height:0; }
""" % {"card": CARD_BG}




class ModuleSwitch(QCheckBox):
    """Accessible switch. The checked state comes from Plasma after confirmation."""
    def __init__(self, item, live, request):
        super().__init__()
        self.setObjectName("switch_" + item.module.key)
        self.setFixedSize(94,36)
        self.setAccessibleName(tr("Enable {}").format(item.module.name))
        self.setChecked(item.connected)
        self.setEnabled(live and item.switchable)
        self.setCursor(Qt.PointingHandCursor if self.isEnabled() else Qt.ArrowCursor)
        self.setToolTip(tr("Turn off {}" if item.connected else "Turn on {}").format(item.module.name)
                        if live else tr("Last saved state. Connect to Plasma to switch."))
        self.clicked.connect(lambda: request(item))

    def nextCheckState(self):
        # A click asks the controller to change the real widget first.
        pass

    def hitButton(self, point):
        return self.rect().contains(point)

    def paintEvent(self,event):
        on = self.isChecked()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(.63)
        if self.hasFocus():
            p.setPen(QPen(QColor("#7bbaff"),1))
            p.drawRoundedRect(QRectF(1,1,92,34),8,8)
        p.setPen(QColor(TEAL if on else MUTED))
        p.drawText(QRectF(2,0,40,36),Qt.AlignCenter,tr("On" if on else "Off"))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(TEAL if on else "#475878"))
        p.drawRoundedRect(QRectF(46,6,44,24),12,12)
        p.setBrush(QColor("#0c3444" if on else "#e7efff"))
        p.drawEllipse(QRectF(69 if on else 49,9,18,18))
        p.end()
