import QtQuick
import QtCore as Core

// Local to each package so a standalone installation works without Control Center.
QtObject {
    property bool indonesian: false
    readonly property Core.Settings preferences: Core.Settings {
        location: Core.StandardPaths.writableLocation(Core.StandardPaths.GenericConfigLocation) + "/heydear.ini"
        category: "UI"
    }
    function reload() {
        preferences.sync()
        indonesian = preferences.value("language", "en") === "id"
    }
    function text(en: string, idText: string): string {
        return indonesian ? idText : en
    }
    Component.onCompleted: reload()
}
