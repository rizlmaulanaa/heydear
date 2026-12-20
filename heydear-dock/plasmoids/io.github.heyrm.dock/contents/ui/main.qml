pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import "Style.js" as Style

PlasmoidItem {
    id: host
    preferredRepresentation: fullRepresentation
    readonly property var settings: Plasmoid.configuration
    readonly property bool editing: Plasmoid.containment?.corona?.editMode ?? false
    Plasmoid.status: editing ? PlasmaCore.Types.ActiveStatus : PlasmaCore.Types.HiddenStatus
    Layout.minimumWidth: editing ? 28 : 0
    Layout.preferredWidth: Layout.minimumWidth
    Layout.maximumWidth: Layout.minimumWidth
    Layout.fillHeight: true
    fullRepresentation: Text {
        text: host.editing ? "D" : ""
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    readonly property var grid: {
        for (let p = parent; p; p = p.parent)
            if (p instanceof GridLayout) return p
        return null
    }
    readonly property var view: {
        for (let p = parent; p; p = p.parent)
            if ("panelMask" in p && "floatingTranslucentItemOffset" in p && "containment" in p) return p
        return null
    }
    function sibling(plugin: string): var {
        if (grid) {
            for (const box of grid.children)
                if (box.applet?.plasmoid?.pluginName === plugin) return box.applet
        }
        return null
    }
    readonly property var kickoff: sibling("org.kde.plasma.kickoff")
    readonly property var tasks: sibling("org.kde.plasma.icontasks")
    readonly property var options: Style.read(settings.styleJson)
    Loader {
        id: backdropLoader
        active: !!host.settings.enabled && !host.editing && !!host.view?.containment?.parent
                && !!host.kickoff && !!host.tasks && Plasmoid.location === PlasmaCore.Types.BottomEdge
        sourceComponent: Backdrop {
            view: host.view
            style: host.options
            kickoff: host.kickoff
            list: host.tasks?.taskList ?? null
        }
    }
    readonly property bool attached: backdropLoader.status === Loader.Ready && !!host.view?.containment?.parent?.width
    function report() { if (settings.attached !== attached) settings.attached = attached }
    onAttachedChanged: Qt.callLater(report)
    Component.onCompleted: Qt.callLater(report)
}
