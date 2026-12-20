import QtQuick
import QtQuick.Controls as Controls
import org.kde.kirigami as Kirigami

Controls.AbstractButton {
    id: control
    required property var cfg
    property bool selected: false
    property bool dot: false
    property string label: text
    Accessible.name: label
    focusPolicy: Qt.StrongFocus
    hoverEnabled: true
    padding: 0
    font.family: cfg.font
    font.weight: Font.Medium
    font.pointSize: cfg.pointSize
    background: Rectangle {
        radius: Math.min(control.cfg.radius, height / 2)
        color: control.selected ? control.cfg.activeColor : control.hovered ? "#14ffffff" : "transparent"
        border.width: control.visualFocus ? 1 : 0
        border.color: control.cfg.accent
        Behavior on color {
            ColorAnimation { duration: Math.round(Kirigami.Units.longDuration * 0.75) }
        }
    }
    contentItem: Text {
        text: control.dot ? "●" : control.text
        textFormat: Text.PlainText
        font: control.font
        color: control.dot && !control.selected ? control.cfg.secondary : control.cfg.primary
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
}
