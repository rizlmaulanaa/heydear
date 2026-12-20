import QtQuick
import org.kde.plasma.core as PlasmaCore

PlasmaCore.AppletPopup {
    id: popup
    required property var cfg
    required property var initial
    property bool blurUnavailable: false
    readonly property alias draft: editor.draft
    signal saved(string encoded)
    popupDirection: Qt.BottomEdge
    floating: true
    margin: 6
    // A Wayland popup grab also covers clicks on non-focusable desktop surfaces.
    flags: Qt.Popup | Qt.FramelessWindowHint
    hideOnWindowDeactivate: true
    property bool hadFocus: false
    onActiveChanged: {
        if (active) hadFocus = true
        else if (hadFocus && visible) hide()
    }
    mainItem: GlassEditor {
        id: editor
        cfg: popup.cfg
        initial: popup.initial
        blurUnavailable: popup.blurUnavailable
        onSave: encoded => {
            popup.saved(encoded)
            popup.hide()
        }
        onCancel: popup.hide()
    }
    onVisibleChanged: {
        if (!visible) {
            hadFocus = false
            editor.draft = initial
        } else {
            requestActivate()
            editor.forceActiveFocus()
        }
    }
}
