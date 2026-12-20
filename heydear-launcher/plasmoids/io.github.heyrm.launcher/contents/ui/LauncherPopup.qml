import QtQuick
import org.kde.plasma.core as PlasmaCore

PlasmaCore.Dialog {
    id: popup
    property var host: null
    location: PlasmaCore.Types.BottomEdge
    type: PlasmaCore.Dialog.AppletPopup
    flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    backgroundHints: PlasmaCore.Dialog.NoBackground
    hideOnWindowDeactivate: true
    mainItem: LauncherView {
        id: menu
        host: popup.host
        maxWidth: (popup.visualParent?.Screen.width || 800) - 16
        maxHeight: (popup.visualParent?.Screen.height || 900) - 124
        onDismissed: popup.hide()
    }
    property var blur: null
    Component.onCompleted: {
        const component = Qt.createComponent("PopupBlur.qml")
        if (component.status === Component.Ready)
            blur = component.createObject(popup, {pane: menu.pane})
        else console.warn("HeyDEar Launcher blur:", component.errorString())
    }
    onVisibleChanged: {
        if (visible) {
            requestActivate()
            menu.begin()
        } else menu.reset()
    }
}
