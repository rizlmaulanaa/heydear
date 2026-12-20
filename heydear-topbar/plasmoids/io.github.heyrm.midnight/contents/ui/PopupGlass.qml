pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.core as PlasmaCore
import "../effects" as Native

Item {
    id: skin
    required property Item content
    required property var cfg
    required property real tint
    required property bool blur
    property var page: null
    readonly property var popup: {
        const w = content?.Window.window
        return w instanceof PlasmaCore.AppletPopup && w.objectName === "popupWindow" ? w : null
    }
    readonly property var frame: {
        // PlasmaQuick::DialogBackground wraps a theme-specific FrameSvgItem.
        // Only consider direct window children, never controls in the applet.
        if (!popup?.contentItem) return null
        for (const item of popup.contentItem.children) {
            if (item === popup.mainItem || item === glass) continue
            for (const svg of item.children)
                if (svg.imagePath === "dialogs/background") return svg
        }
        return null
    }
    property var headings: []
    property var region
    Native.PopupEffects { id: effects }

    function gather(item: var, result: var) {
        if (!item || !item.visible) return
        if (item.imagePath === "widgets/plasmoidheading") result.push(item)
        for (const child of item.children) gather(child, result)
    }
    function scan() {
        if (!frame || !popup?.visible) return
        const result = []
        gather(popup.mainItem, result)
        headings = result
    }
    function sync() {
        if (!frame || !popup) {
            effects.restore()
            return
        }
        if (popup.visible && glass.Window.window === popup)
            region = effects.apply(glass, glass.radius, blur)
    }
    // Run after Plasma updates its own mask. No per-frame callbacks or polling.
    readonly property var appearance: [frame, popup?.visible, popup?.active, popup?.borders,
                                       glass.width, glass.height, glass.radius, blur]
    onAppearanceChanged: Qt.callLater(sync)
    readonly property var structure: [frame, popup?.visible, popup?.mainItem, page, content]
    onStructureChanged: Qt.callLater(scan)
    Component.onCompleted: { Qt.callLater(scan); Qt.callLater(sync) }
    Reversible {
        target: skin.frame
        property: "opacity"
        when: !!skin.frame
        value: 0
    }
    Reversible {
        target: skin.popup
        property: "margin"
        when: !!skin.frame && !!skin.popup
        value: Math.max(4, skin.cfg.top)
    }
    Instantiator {
        model: skin.headings
        delegate: Reversible {
            required property var modelData
            target: modelData
            property: "opacity"
            when: !!skin.frame && !!modelData
            value: 0
        }
    }
    Rectangle {
        id: glass
        objectName: "popupGlass"
        parent: skin.popup?.contentItem ?? null
        anchors.fill: parent
        z: -1
        visible: !!skin.frame
        color: Qt.alpha(skin.cfg.background, skin.tint)
        radius: Math.min(skin.cfg.radius, width / 2, height / 2)
        border.width: 1
        border.color: Qt.rgba(1, 1, 1, Math.min(0.14, skin.tint))
    }
}
