import QtQuick

Window {
    id: preview
    Language { id: lang }
    title: lang.text("HeyDEar Launcher • Preview", "HeyDEar Launcher • Pratinjau")
    width: 720
    height: 732
    visible: true
    color: "#17264d"
    LauncherView {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        maxWidth: preview.width
        maxHeight: preview.height
        Component.onCompleted: begin()
        onDismissed: preview.close()
    }
}
