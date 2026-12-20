import QtQuick

Item {
    id: island
    required property var cfg
    required property real tint
    readonly property alias maskItem: fillRect
    readonly property real curve: Math.min(cfg.radius, height / 2)
    y: cfg.top
    height: cfg.islandHeight

    // Keep the shadow outside the pane so 0% really is transparent.
    Item {
        y: island.height
        width: island.width
        height: 3
        clip: true
        Rectangle {
            y: 2 - island.height
            width: island.width
            height: island.height
            radius: island.curve
            color: Qt.rgba(0, 0, 0, island.tint * 0.12)
        }
    }
    Rectangle {
        id: fillRect
        objectName: "glassFill"
        anchors.fill: parent
        color: Qt.alpha(island.cfg.background, island.tint)
        radius: island.curve
        border.width: 1
        border.color: Qt.rgba(1, 1, 1, Math.min(0.14, island.tint))
    }
}
