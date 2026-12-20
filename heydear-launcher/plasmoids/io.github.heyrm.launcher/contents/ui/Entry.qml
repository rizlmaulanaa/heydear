pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C
import org.kde.kirigami as Kirigami

C.AbstractButton {
    id: entry
    required property var picture
    property string detail: ""
    property int size: 48
    property bool horizontal: false
    property bool selected: false
    signal contextRequested(point position)
    TapHandler {
        acceptedButtons: Qt.RightButton
        onTapped: eventPoint => entry.contextRequested(eventPoint.position)
    }
    hoverEnabled: true
    focusPolicy: Qt.NoFocus
    Accessible.name: text
    background: Rectangle {
        anchors.fill: parent
        anchors.margins: 3
        radius: entry.horizontal ? 8 : 14
        color: entry.down ? "#45259aff" : entry.selected ? "#25168bff" : entry.hovered ? "#16ffffff" : "transparent"
        border.color: entry.selected ? "#24afff" : "transparent"
        border.width: 1.5
        Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
    }
    contentItem: Item {
        Kirigami.Icon {
            width: entry.size
            height: width
            x: entry.horizontal ? 12 : Math.round((parent.width - width) / 2)
            y: Math.round((parent.height - height - (entry.horizontal ? 0 : 28)) / 2)
            source: entry.picture
            fallback: "application-x-executable"
        }
        Text {
            id: title
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: entry.horizontal ? 28 + entry.size : 7
            anchors.rightMargin: 7
            anchors.verticalCenter: parent.verticalCenter
            anchors.verticalCenterOffset: entry.horizontal ? (entry.detail ? -9 : 0) : (entry.size + 8) / 2
            horizontalAlignment: entry.horizontal ? Text.AlignLeft : Text.AlignHCenter
            elide: Text.ElideRight
            textFormat: Text.PlainText
            text: entry.text
            font.pixelSize: entry.horizontal ? 16 : 15
            color: "#f9faff"
        }
        Text {
            visible: !!entry.detail
            anchors.left: title.left
            anchors.right: title.right
            anchors.top: title.bottom
            textFormat: Text.PlainText
            elide: Text.ElideRight
            text: entry.detail
            font.pixelSize: 13
            color: "#bdc9e0"
        }
    }
    C.ToolTip.visible: hovered && title.truncated
    C.ToolTip.text: text
    C.ToolTip.delay: 450
}
