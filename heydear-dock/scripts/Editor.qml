import QtQuick
import org.kde.kirigami as Kirigami

Window {
    id: window
    Language { id: lang }
    required property bool preview
    required property string saved
    required property int thickness
    required property string wallpaper
    required property var pins
    property alias errorText: editor.errorText
    property alias draft: editor.draft
    signal commit(string encoded)
    title: preview ? lang.text("HeyDEar Dock · Preview", "HeyDEar Dock · Pratinjau") : "HeyDEar Dock · Midnight Glass"
    color: Kirigami.Theme.backgroundColor
    minimumWidth: editor.implicitWidth
    minimumHeight: editor.implicitHeight
    width: Math.max(minimumWidth, Math.min(760, pins.length * 56 + 160))
    height: minimumHeight
    Shortcut { sequence: "Esc"; onActivated: window.close() }
    DockEditor {
        id: editor
        anchors.fill: parent
        preview: window.preview
        saved: window.saved
        thickness: window.thickness
        wallpaper: window.wallpaper
        pins: window.pins
        onCommit: encoded => window.commit(encoded)
        onCancel: window.close()
    }
}
