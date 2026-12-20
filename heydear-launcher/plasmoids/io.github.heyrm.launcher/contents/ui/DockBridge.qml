pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.core as PlasmaCore

Item {
    id: bridge
    required property var kickoff
    property var host: null
    required property bool activeHere
    readonly property bool attached: activeHere && trigger.visible && trigger.enabled && trigger.width > 0
    // Keep Plasma's tooltip timing and restore its bindings on detach.
    // Only the bottom Kickoff under this bridge gets the HeyDEar label.
    readonly property var tip: {
        for (let item = kickoff?.compactRepresentationItem?.parent; item && item !== kickoff; item = item.parent)
            if (item instanceof PlasmaCore.ToolTipArea) return item
        return null
    }
    Binding {
        target: bridge.tip
        property: "mainText"
        value: "HeyDEar Launcher"
        when: bridge.attached && !!bridge.tip
        Component.onDestruction: when = false
    }
    Binding {
        target: bridge.tip
        property: "subText"
        value: ""
        when: bridge.attached && !!bridge.tip
        Component.onDestruction: when = false
    }
    Binding {
        target: bridge.tip
        property: "active"
        value: false
        when: opener.active && !!bridge.tip
        Component.onDestruction: when = false
    }
    property Item topAnchor: null
    function closeMenu() {
        const dialog = opener.item as LauncherPopup
        if (dialog?.visible) dialog.hide()
        opener.active = false
        topAnchor = null
    }
    function toggle(anchor: Item): bool {
        if (!attached) return false
        const same = topAnchor === anchor && !!(opener.item as LauncherPopup)?.visible
        if (opener.active) closeMenu()
        if (same) return true
        kickoff.expanded = false
        topAnchor = anchor
        opener.active = true
        return !!(opener.item as LauncherPopup)?.visible
    }
    onAttachedChanged: if (!attached) closeMenu()
    onTopAnchorChanged: if (!topAnchor && opener.active) closeMenu()
    Connections {
        target: bridge.topAnchor
        function onWindowChanged() { bridge.closeMenu() }
    }
    Item {
        id: center
        // The Top Bar looks up this endpoint on demand. A null anchor is
        // Shift+click, which dismisses our menu before opening native Kickoff.
        objectName: bridge.attached ? "io.github.heyrm.launcher.bridge.v1" : ""
        function toggleFromTop(anchor: Item): bool {
            if (anchor) return bridge.toggle(anchor)
            bridge.closeMenu()
            return true
        }
        parent: bridge.Window.window?.contentItem ?? null
        width: 2
        height: parent?.height ?? 0
        anchors.horizontalCenter: parent?.horizontalCenter
    }
    MouseArea {
        id: trigger
        parent: bridge.kickoff
        anchors.fill: parent
        z: 100
        visible: bridge.activeHere
        acceptedButtons: Qt.LeftButton
        onPressed: mouse => {
            if (mouse.modifiers & Qt.ShiftModifier) {
                if (opener.active) bridge.closeMenu()
                mouse.accepted = false
            }
        }
        onClicked: if (!bridge.toggle(null)) bridge.kickoff.expanded = true
    }
    Loader {
        id: opener
        active: false
        onLoaded: {
            bridge.tip?.hideToolTip()
            const dialog = item as LauncherPopup
            dialog.show()
        }
        onStatusChanged: if (status === Loader.Error) active = false
        sourceComponent: LauncherPopup {
            id: popup
            host: bridge.host
            visualParent: bridge.topAnchor ?? center
            location: bridge.topAnchor ? PlasmaCore.Types.TopEdge : PlasmaCore.Types.BottomEdge
            onVisibleChanged: if (!visible) Qt.callLater(() => {
                // An intervening click may already have opened a different menu.
                if (opener.item === popup && !popup.visible) bridge.closeMenu()
            })
        }
    }
}
