import QtQuick

Rectangle {
    required property var style
    objectName: "dockGlass"
    radius: Math.min(height / 2, width / 2, style.radius)
    color: Qt.alpha("#111629", style.opacity / 100)
    border.color: Qt.rgba(1, 1, 1, Math.min(.16, style.opacity / 100))
    border.width: 1
    antialiasing: true
}
