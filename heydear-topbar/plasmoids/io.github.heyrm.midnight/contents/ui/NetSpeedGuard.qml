import QtQuick

// NetSpeed 3.1 declares a static data source in Item.data. Qt does not notify
// changes to that list. Inspect it once after attachment, outside a binding.
QtObject {
    id: guard
    required property var applet

    function inspect() {
        for (const entry of applet?.data ?? []) {
            if (entry?.engine === "executable" && "connectedSources" in entry) {
                pause.target = entry
                pause.when = true
                return
            }
        }
    }

    onAppletChanged: {
        // Release the binding while its previous target is still available.
        pause.when = false
        pause.target = null
        if (applet) Qt.callLater(inspect)
    }

    readonly property Binding pause: Reversible {
        target: null
        property: "connectedSources"
        value: []
        when: false
    }
}
