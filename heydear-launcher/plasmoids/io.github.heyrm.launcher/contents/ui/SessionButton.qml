pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C

C.AbstractButton {
    id: button
    Language { id: lang }
    required property bool systemPower
    objectName: systemPower ? "powerButton" : "sessionButton"
    required property bool expanded
    text: systemPower ? lang.text("Power", "Daya") : lang.text("Session", "Sesi")
    Accessible.name: text
    implicitWidth: systemPower ? 111 : 120
    implicitHeight: 36
    hoverEnabled: true
    focusPolicy: Qt.TabFocus
    Keys.onReturnPressed: event => { if (!event.isAutoRepeat) button.click() }
    Keys.onEnterPressed: event => { if (!event.isAutoRepeat) button.click() }
    Keys.onDownPressed: event => { if (!event.isAutoRepeat) button.click() }
    background: Rectangle {
        radius: 10
        color: button.expanded ? "#404b99de" : button.hovered ? "#1effffff" : "#0cffffff"
        border.color: button.expanded || button.visualFocus ? "#6cc6ff" : "#42c4d2ff"
    }
    contentItem: Item {
        Image {
            x: 11
            anchors.verticalCenter: parent.verticalCenter
            width: 17
            height: 17
            sourceSize: Qt.size(34,34)
            source: button.systemPower ? "icons/power.svg" : "icons/session.svg"
        }
        Text {
            x: 36
            anchors.verticalCenter: parent.verticalCenter
            text: button.text
            color: "#f5f8ff"
            font.pixelSize: 14
        }
        Image {
            anchors.right: parent.right
            anchors.rightMargin: 9
            anchors.verticalCenter: parent.verticalCenter
            width: 16
            height: 16
            source: "icons/down.svg"
            rotation: button.expanded ? 180 : 0
        }
    }
}
