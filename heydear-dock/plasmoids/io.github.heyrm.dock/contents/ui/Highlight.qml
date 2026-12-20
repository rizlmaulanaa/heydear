pragma ComponentBehavior: Bound
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: mark
    required property var style
    required property bool hovered
    property bool selected: false
    property bool running: false
    property bool urgent: false
    property bool minimized: false
    property bool launcher: false
    property bool reversed: false
    readonly property int duration: Math.min(150, Kirigami.Units.longDuration)
    readonly property color accent: urgent ? "#ffb86b" : style.accent

    Rectangle {
        anchors.centerIn: parent
        width: Math.max(0, Math.min(parent.width - 4, parent.height - 6))
        height: width
        radius: Math.min(11, width / 3)
        color: mark.urgent || mark.selected ? mark.accent : "#ffffff"
        opacity: mark.hovered ? .14 : (mark.selected || mark.urgent ? .10 : 0)
        Behavior on opacity { NumberAnimation { duration: mark.duration } }
    }
    Rectangle {
        objectName: "windowMark"
        anchors.horizontalCenter: parent.horizontalCenter
        y: parent.height - height - 2
        height: 3
        width: Math.min(parent.width * .6, mark.selected || mark.urgent ? 16 : 4)
        radius: 1.5
        color: mark.selected || mark.urgent ? mark.accent : "#f1f5ff"
        opacity: mark.minimized ? .48 : 1
        visible: (mark.running || mark.urgent) && parent.width >= 12 && parent.height >= 26
        Behavior on width { NumberAnimation { duration: mark.duration; easing.type: Easing.OutCubic } }
    }
    Rectangle {
        visible: mark.launcher && mark.style.divider
        width: 1
        height: Math.round(parent.height * .50)
        anchors.verticalCenter: parent.verticalCenter
        x: mark.reversed ? 0 : parent.width - 1
        color: "#38ffffff"
    }
}
