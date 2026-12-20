pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: skins
    required property var host
    required property var cfg
    required property var style
    // Both items belong to the existing Plasma 6.8 popup windows. The tray
    // keeps its GridView in that window even when showing an individual applet.
    PopupGlass {
        objectName: "clockSkin"
        content: skins.host.clock?.applet?.fullRepresentationItem ?? null
        cfg: skins.cfg
        tint: skins.style.popupOpacity[0] / 100
        blur: skins.style.blur[1]
    }
    PopupGlass {
        objectName: "traySkin"
        content: skins.host.tray?.applet?.hiddenLayout ?? null
        page: skins.host.tray?.applet?.systemTrayState?.activeApplet ?? null
        cfg: skins.cfg
        tint: skins.style.popupOpacity[1] / 100
        blur: skins.style.blur[2]
    }
}
