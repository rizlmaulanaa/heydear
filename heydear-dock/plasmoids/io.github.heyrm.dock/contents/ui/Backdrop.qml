pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.core as PlasmaCore

Item {
    id: surface
    required property var view
    required property var style
    required property var kickoff
    required property var list
    parent: view?.containment?.parent ?? null
    anchors.fill: parent
    z: -1
    readonly property var frames: {
        const items = []
        if (view) {
            for (const item of view.children)
                if (String(item.imagePath).endsWith("widgets/panel-background")) items.push(item)
        }
        return items
    }
    property var helper: null
    readonly property bool masked: style.blur && !!helper?.hasRegions
    readonly property var geometryInputs: [width, height, x, y, parent?.x, parent?.y,
                                          view?.floatingTranslucentItemOffset, pane.radius, style.blur]
    onGeometryInputsChanged: Qt.callLater(updateRegion)
    Component.onCompleted: {
        try {
            helper = Qt.createQmlObject("import org.kde.plasma.panelcolorizer 1.0; PanelColorizer {}", surface)
        } catch (error) {
            console.info("HeyDEar Dock: glass without compositor mask", error)
        }
        Qt.callLater(updateRegion)
    }
    function updateRegion() {
        if (!view || !helper || !parent || width < 1 || height < 1 || !style.blur) return
        // Plasma adds the floating frame's offset to the region in PanelView.
        const pos = mapToItem(view, 0, 0)
        const offset = view.floatingTranslucentItemOffset
        const r = pane.radius
        helper.updatePanelMask(0, pane, r, r, r, r,
            Qt.point(Math.round(pos.x - offset.x), Math.round(pos.y - offset.y)), 5, true)
    }
    Reversible {
        target: surface.view?.containment?.plasmoid ?? null
        property: "backgroundHints"
        value: PlasmaCore.Types.NoBackground
        when: !surface.masked && !!surface.view?.containment?.plasmoid
    }
    Reversible {
        target: surface.view
        property: "panelMask"
        value: surface.helper?.mask ?? null
        when: surface.masked
    }
    Instantiator {
        model: surface.frames
        delegate: Reversible {
            required property var modelData
            target: modelData
            property: "opacity"
            value: 0
            when: surface.masked
        }
    }
    Glass {
        id: pane
        anchors.fill: parent
        style: surface.style
    }
    Highlight {
        parent: surface.kickoff
        anchors.fill: parent
        z: -1
        launcher: true
        reversed: Qt.locale().textDirection === Qt.RightToLeft
        style: surface.style
        hovered: hover.hovered
        HoverHandler { id: hover; blocking: false }
    }
    Loader {
        active: surface.style.indicators && !!surface.list
        sourceComponent: Tasks { list: surface.list; style: surface.style }
    }
}
