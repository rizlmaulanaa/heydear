pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: controller
    preferredRepresentation: fullRepresentation
    readonly property bool editing: Plasmoid.containment?.corona?.editMode ?? false
    Plasmoid.status: editing ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    Layout.minimumWidth: editing ? 28 : 0
    Layout.preferredWidth: Layout.minimumWidth
    Layout.maximumWidth: Layout.minimumWidth
    Layout.fillHeight: true
    fullRepresentation: Text {
        text: controller.editing ? "H" : ""
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    readonly property var settings: Plasmoid.configuration
    // Plasma 6.8 panel internals. Resolve only siblings in this containment.
    function sibling(plugin: string): var {
        for (let p = controller.parent; p; p = p.parent) {
            if (!(p instanceof GridLayout)) continue
            for (const box of p.children)
                if (box.applet?.plasmoid?.pluginName === plugin) return box.applet
            break
        }
        return null
    }
    readonly property var kickoff: sibling("org.kde.plasma.kickoff")
    readonly property var tasks: sibling("org.kde.plasma.icontasks")
    readonly property bool activeHere: !!settings.enabled && !editing && !!kickoff
        && Plasmoid.location === PlasmaCore.Types.BottomEdge && !!controller.Window.window
    DockBridge {
        id: bridge
        host: controller
        kickoff: controller.kickoff
        activeHere: controller.activeHere
        function report() { controller.settings.attached = attached }
        onAttachedChanged: Qt.callLater(report)
        Component.onCompleted: Qt.callLater(report)
    }
}
