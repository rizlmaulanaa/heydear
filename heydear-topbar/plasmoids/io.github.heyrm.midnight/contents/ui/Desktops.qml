pragma ValueTypeBehavior: Addressable
import QtQuick
import org.kde.taskmanager as TaskManager
import org.kde.plasma.workspace.dbus as DBus

Item {
    id: root
    // libtaskmanager needs a real Wayland client for desktopNames.
    Loader {
        id: backend
        active: Qt.platform.pluginName.startsWith("wayland")
        sourceComponent: TaskManager.VirtualDesktopInfo {}
    }
    readonly property var info: backend.item
    readonly property var ids: info?.desktopIds ?? []
    readonly property var names: ids.length ? info.desktopNames : []
    readonly property int index: ids.length ? ids.indexOf(info.currentDesktop) : -1

    function activate(position: int) {
        if (position < 0 || position >= ids.length || position === index)
            return
        // VirtualDesktopInfo::requestActivate is not invokable from QML in Plasma 6.8.
        DBus.SessionBus.asyncCall({
            service: "org.kde.KWin",
            path: "/VirtualDesktopManager",
            iface: "org.freedesktop.DBus.Properties",
            member: "Set",
            arguments: ["org.kde.KWin.VirtualDesktopManager", "current",
                        new DBus.variant(String(ids[position]))]
        }, () => {}, error => console.warn("Midnight: KWin", error.message))
    }

    function step(delta: int) {
        const n = ids.length
        if (n && index >= 0)
            activate(info.navigationWrappingAround ? (index + delta + n) % n : index + delta)
    }
}
