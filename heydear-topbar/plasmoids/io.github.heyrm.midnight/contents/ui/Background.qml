pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.core as PlasmaCore
import "GlassStyle.js" as Styles

Item {
    id: layer
    required property var view
    required property var cfg
    required property var layoutInfo
    property var style: Styles.defaults(cfg)
    readonly property var blurRegions: style.blur
    property var helper: null
    property bool blurUnavailable: false
    readonly property bool masked: !!helper?.hasRegions
    readonly property var frames: {
        if (!view) return []
        const result = []
        for (const c of view.children) {
            if (c.hasOwnProperty("imagePath") && String(c.imagePath).includes("panel-background"))
                result.push(c)
        }
        return result
    }

    // Use Panel Colorizer's optional region builder only. No second controller.
    function updateMasks() {
        if (!helper) return
        const islands = [leftGlass, centerGlass, rightGlass]
        islands.forEach((g, i) => {
            if (!blurRegions[i]) {
                helper.removeMaskRegion(i)
                return
            }
            const r = g.curve
            // The helper clips the item in local coordinates before applying
            // this offset. Use the (0,0) fill so it never offsets the pane twice.
            helper.updatePanelMask(i, g.maskItem, r, r, r, r, Qt.point(g.x, g.y), 5, true)
        })
    }
    function syncBlur() {
        const requested = blurRegions.some(enabled => enabled)
        if (!requested && helper) {
            const old = helper
            helper = null
            old.destroy()
        }
        if (!requested || blurUnavailable) return
        if (helper) {
            updateMasks()
            return
        }
        if (view && "panelMask" in view) {
            try {
                helper = Qt.createQmlObject("import org.kde.plasma.panelcolorizer 1.0; PanelColorizer {}", layer)
                Qt.callLater(updateMasks)
            } catch (e) {
                blurUnavailable = true
                console.info("Midnight: blur unavailable", e)
            }
        }
    }
    Component.onCompleted: syncBlur()
    onBlurRegionsChanged: Qt.callLater(syncBlur)
    onLayoutInfoChanged: Qt.callLater(updateMasks)
    Reversible {
        target: layer.view?.containment?.plasmoid ?? null
        property: "backgroundHints"
        value: PlasmaCore.Types.NoBackground
        when: !layer.helper && !!layer.view?.containment?.plasmoid
    }
    Reversible {
        target: layer.view
        property: "panelMask"
        value: layer.helper?.mask ?? null
        when: layer.masked
    }
    Instantiator {
        model: layer.frames
        delegate: Reversible {
            required property var modelData
            target: modelData
            property: "opacity"
            value: 0
            when: !!layer.helper
        }
    }
    Glass {
        id: leftGlass
        objectName: "leftGlass"
        tint: layer.style.opacity[0] / 100
        cfg: layer.cfg
        x: cfg.margin
        width: layer.layoutInfo.left
    }
    Glass {
        id: centerGlass
        objectName: "centerGlass"
        tint: layer.style.opacity[1] / 100
        cfg: layer.cfg
        x: layer.layoutInfo.xCenter
        width: layer.layoutInfo.center
    }
    Glass {
        id: rightGlass
        objectName: "rightGlass"
        tint: layer.style.opacity[2] / 100
        cfg: layer.cfg
        x: layer.layoutInfo.xRight
        width: layer.layoutInfo.right
    }
}
