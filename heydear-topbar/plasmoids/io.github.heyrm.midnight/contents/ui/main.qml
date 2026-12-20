pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.private.battery as Power
import "Layout.js" as Logic

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Layout.minimumWidth: editing ? 32 : 1
    Layout.preferredWidth: Layout.minimumWidth
    Layout.maximumWidth: Layout.minimumWidth
    Layout.fillHeight: true
    readonly property var stateMap: Plasmoid.configuration
    readonly property var options: stateMap.settingsJson ? JSON.parse(stateMap.settingsJson) : null
    readonly property bool editing: Plasmoid.containment?.corona?.editMode ?? false
    readonly property var grid: {
        for (let a = root.parent; a; a = a.parent)
            if (a instanceof GridLayout) return a
        return null
    }
    readonly property var view: {
        for (let a = root.parent; a; a = a.parent)
            if ("panelMask" in a && "containment" in a && "floating" in a) return a
        return null
    }
    function findBox(name: string): var {
        if (grid) {
            for (const entry of grid.children)
                if (entry.applet?.plasmoid?.pluginName === name) return entry
        }
        return null
    }
    readonly property var tray: findBox("org.kde.plasma.systemtray")
    readonly property var kickoff: findBox("org.kde.plasma.kickoff")
    readonly property var clock: findBox("org.kde.plasma.digitalclock")
    readonly property var weather: findBox("org.kde.plasma.weather")
    readonly property var speed: findBox("org.kde.netspeedWidget")
    readonly property var trayConfig: tray?.applet?.plasmoid?.configuration ?? null
    readonly property bool supported: !!view && !view.floating && !!kickoff && !!clock &&
        !!trayConfig && "extraItems" in trayConfig && Plasmoid.location === PlasmaCore.Types.TopEdge
    readonly property bool running: supported && !!options && !!stateMap.runToken && stateMap.runToken !== "off"
    Power.BatteryControlModel { id: battery }

    // Persist the pre-install list across shell restarts, never rewrite extraItems.
    function reconcile() {
        if (!trayConfig || !stateMap.runToken) return
        const keys = ["hiddenItems", "shownItems", "showAllItems", "scaleIconsToFit", "iconSpacing"]
        if (stateMap.runToken === "off") {
            if (stateMap.originalTray) {
                const start = JSON.parse(stateMap.originalTray)
                for (const k of keys) trayConfig[k] = start[k]
            }
            stateMap.ack = "off"
            return
        }
        if (!running) return
        if (!stateMap.originalTray) {
            const snapshot = {}
            for (const k of keys) snapshot[k] = trayConfig[k]
            stateMap.originalTray = JSON.stringify(snapshot)
        }
        const base = JSON.parse(stateMap.originalTray)
        base.extraItems = trayConfig.extraItems
        const desired = Logic.trayLists(base, options.visibleTray, battery.hasCumulative)
        for (const k of keys)
            if (JSON.stringify(desired[k]) !== JSON.stringify(trayConfig[k]))
                trayConfig[k] = desired[k]
        if ((surface.item as Surface)?.fits) stateMap.ack = stateMap.runToken
    }
    readonly property var inputs: [running, stateMap.runToken, options, trayConfig, battery.hasCumulative,
                                    trayConfig?.extraItems, (surface.item as Surface)?.fits]
    onInputsChanged: Qt.callLater(reconcile)
    Component.onCompleted: Qt.callLater(reconcile)
    Loader {
        id: surface
        active: root.running && !root.editing
        sourceComponent: Surface { host: root; cfg: root.options }
    }
    fullRepresentation: Text {
        text: root.editing ? "◉" : ""
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
}
