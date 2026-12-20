import QtQuick

// Plasma 6.8 AppletContainer assigns anchors.fill to the container.
// Keep the original object, parent, panel order, key bindings and popup window.
Item {
    id: slot
    required property var box
    required property Item canvas
    required property real targetX
    required property real targetY
    required property real targetHeight
    property bool conceal: false
    readonly property var applet: box?.applet ?? null
    readonly property point origin: {
        if (!box || !canvas) return Qt.point(0, 0)
        // mapToItem itself does not track changes to ancestor geometry.
        const watch = [box.x, box.y, box.parent?.x, box.parent?.parent?.x, canvas.width]
        return box.mapToItem(canvas, 0, 0)
    }
    readonly property real dx: targetX - origin.x
    readonly property real dy: targetY - origin.y
    Reversible {
        target: slot.applet?.anchors ?? null
        property: "leftMargin"
        value: slot.dx
        when: !!slot.applet
    }
    Reversible {
        target: slot.applet?.anchors ?? null
        property: "rightMargin"
        value: -slot.dx
        when: !!slot.applet
    }
    Reversible {
        target: slot.applet?.anchors ?? null
        property: "topMargin"
        value: slot.dy
        when: !!slot.applet
    }
    Reversible {
        target: slot.applet?.anchors ?? null
        property: "bottomMargin"
        value: (slot.box?.height ?? 0) - slot.targetHeight - slot.dy
        when: !!slot.applet
    }
    Reversible {
        target: slot.applet
        property: "opacity"
        value: 0
        when: slot.conceal && !!slot.applet
    }
}
