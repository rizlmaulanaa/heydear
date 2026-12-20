import QtQuick
import "../effects" as Native

Native.LauncherBlur {
    id: effect
    required property Rectangle pane
    readonly property var surface: pane.Window.window
    property var region
    objectName: "popupBlur"
    function sync() {
        if (surface?.visible) region = apply(pane, pane.radius)
    }
    readonly property var geometry: [surface?.visible, surface?.active, pane.x, pane.y,
                                     pane.width, pane.height, pane.radius]
    onGeometryChanged: Qt.callLater(sync)
    Component.onCompleted: Qt.callLater(sync)
}
