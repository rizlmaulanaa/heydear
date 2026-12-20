pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C

C.AbstractButton {
    id: button
    required property string symbol
    property bool caption: false
    implicitHeight: 40
    implicitWidth: caption ? label.implicitWidth + 66 : 40
    opacity: enabled ? 1 : 0.45
    hoverEnabled: true
    focusPolicy: Qt.TabFocus
    Accessible.name: text
    background: Rectangle {
        radius: 10
        color: button.down ? "#32ffffff" : button.hovered || button.visualFocus ? "#18ffffff" : "transparent"
        border.color: button.visualFocus ? "#29acff" : "transparent"
    }
    contentItem: Item {
        Image {
            anchors.verticalCenter: parent.verticalCenter
            x: button.caption ? 9 : Math.round((parent.width-width)/2)
            width: 22
            height: 22
            sourceSize: Qt.size(44,44)
            source: "icons/" + button.symbol + ".svg"
        }
        Text {
            id: label
            visible: button.caption
            anchors.verticalCenter: parent.verticalCenter
            x: 49
            text: button.text
            color: "#fafbff"
            font.pixelSize: 16
        }
    }
    C.ToolTip.visible: hovered && !caption
    C.ToolTip.text: text
    C.ToolTip.delay: 550
}
