pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import org.kde.plasma.private.sessions as Sessions

Item {
    id: view
    Language { id: lang }
    objectName: "launcher"
    readonly property alias pane: panel
    property var host: null
    property int maxHeight: 720
    property int maxWidth: 684
    property SessionButton activeMenu: null
    readonly property bool powerOpen: !!activeMenu
    readonly property bool windowActive: Window.active
    onWindowActiveChanged: if (!windowActive) {
        if (powerOpen) closeMenu()
        if (appMenu.visible) appMenu.close()
    }
    property bool browsing: false
    readonly property bool searching: search.text.trim().length > 0
    readonly property int total: searching ? matches.count : browsing ? grid.count : catalog.pins.count + catalog.recentCount
    readonly property int columns: panel.width >= 550 ? 5 : 4
    property int selection: -1
    readonly property bool small: panel.height < 375
    readonly property int pageHeight: Math.min(maxHeight, browsing || searching ? 714 : 423)
    implicitWidth: Math.min(maxWidth, 672)
    implicitHeight: pageHeight
    Layout.minimumWidth: implicitWidth
    Layout.maximumWidth: implicitWidth
    Layout.preferredWidth: implicitWidth
    Layout.minimumHeight: pageHeight
    Layout.maximumHeight: pageHeight
    Layout.preferredHeight: pageHeight
    signal dismissed()

    Gallery {
        id: catalog
        host: view.host
        query: search.text.trim()
        onUpdateQuery: text => {
            search.text = text
            search.cursorPosition = text.length
            view.begin()
        }
    }
    Sessions.SessionManagement { id: powerSession }

    function begin() {
        if (!powerOpen && !appMenu.visible) search.forceActiveFocus()
    }
    function closeMenu() {
        sessionMenu.pending = -1
        activeMenu = null
        begin()
    }
    function toggleMenu(button: SessionButton) {
        if (activeMenu === button) {
            closeMenu()
            return
        }
        // Never carry an action or confirmation over to the other group.
        sessionMenu.pending = -1
        activeMenu = button
        sessionMenu.open()
    }
    function requestPower(action: string) {
        // Only a confirmed choice in the installed popup may end the session.
        if (!host || !powerOpen || action !== sessionMenu.selected?.id) return
        const confirmed = Sessions.SessionManagement.ConfirmationMode.Skip
        if (action === "suspend" && powerSession.canSuspend) powerSession.suspend()
        else if (action === "reboot" && powerSession.canReboot) powerSession.requestReboot(confirmed)
        else if (action === "shutdown" && powerSession.canShutdown) powerSession.requestShutdown(confirmed)
        else if (action === "lock" && powerSession.canLock) powerSession.lock()
        else if (action === "switch" && powerSession.canSwitchUser) powerSession.switchUser()
        else if (action === "logout" && powerSession.canLogout) powerSession.requestLogout(confirmed)
        else return
        dismissed()
    }
    function back() {
        if (powerOpen) { sessionMenu.back(); return }
        if (search.text) search.clear()
        else if (browsing) browsing = false
        else dismissed()
        begin()
    }
    function reset() {
        if (appMenu.visible) appMenu.close()
        if (powerOpen) closeMenu()
        search.clear()
        browsing = false
        catalog.category = 0
        catalog.reverse = false
        selection = -1
        grid.positionViewAtBeginning()
    }
    function choose(index: int) {
        selection = Math.min(total - 1, Math.max(0, index))
        if (selection < 0) return
        if (searching) matches.positionViewAtIndex(selection, ListView.Contain)
        else if (browsing) grid.positionViewAtIndex(selection, GridView.Contain)
        else if (selection < favorites.count) favorites.positionViewAtIndex(selection, ListView.Contain)
    }
    function context(index: int, position: point) {
        if (powerOpen || index < 0) return
        const model = searching ? catalog.results : browsing ? catalog.apps : catalog.pins
        const row = !searching && browsing ? catalog.appRow(index) : index
        if (!catalog.appId(model, row)) return
        selection = index
        appMenu.open(model, row, position)
    }
    function keyboardContext() {
        if (selection < 0) return
        const list = searching ? matches : browsing ? grid : favorites
        const item = list.itemAtIndex(selection)
        if (item) context(selection, item.mapToItem(view, item.width / 2, item.height / 2))
    }
    function launch(model: var, row: int) {
        if (model && row >= 0 && row < model.count && model.trigger(row, "", null))
            dismissed()
    }
    function activate(i: int) {
        if (i < 0 || i >= total) return
        if (searching) {
            if (!catalog.busy) launch(catalog.results, i)
        } else if (browsing) launch(catalog.apps, catalog.appRow(i))
        else if (i < catalog.pins.count) launch(catalog.pins, i)
        else {
            const item = catalog.recent(i - catalog.pins.count)
            launch(item.source, item.row)
        }
    }
    onBrowsingChanged: {
        choose(browsing ? 0 : -1)
        if (!browsing) selection = -1
        begin()
    }
    onTotalChanged: {
        if (selection >= total || (searching && selection < 0)) selection = total ? 0 : -1
    }
    Keys.onEscapePressed: back()

    // Thin translucent outlines keep the shadow cheap on software renderers.
    Repeater {
        model: 9
        Rectangle {
            required property int index
            x: panel.x - index - 1
            y: panel.y - index + 2
            width: panel.width + (index + 1) * 2
            height: panel.height + (index + 1) * 2
            radius: panel.radius + index + 1
            color: "transparent"
            border.color: "#030718"
            opacity: (9 - index) * 0.021
        }
    }
    Rectangle {
        id: panel
        objectName: "glass"
        anchors.fill: parent
        anchors.margins: 14
        color: "#d1171d39"
        border.color: "#49c4d2ff"
        border.width: 1
        radius: 22

        Rectangle {
            id: bar
            anchors.top: parent.top
            anchors.topMargin: view.small ? 12 : 20
            anchors.horizontalCenter: parent.horizontalCenter
            width: parent.width - 42
            height: 44
            radius: 22
            color: "#48070e23"
            border.color: "#66c5c9df"
            Image {
                anchors.verticalCenter: parent.verticalCenter
                x: 18
                source: "icons/search.svg"
                width: 23
                height: 23
                sourceSize: Qt.size(46,46)
            }
            C.TextField {
                id: search
                objectName: "query"
                x: 55
                height: parent.height
                width: parent.width - 113
                padding: 0
                focus: true
                font.pixelSize: 16
                placeholderText: lang.text("Search apps, files, or commands…", "Cari aplikasi, berkas, atau perintah…")
                Accessible.name: placeholderText
                color: "#f8faff"
                selectionColor: "#315ea9"
                placeholderTextColor: "#bdc1d3"
                background: null
                Keys.priority: Keys.BeforeItem
                onTextChanged: {
                    view.selection = view.searching || view.browsing ? 0 : -1
                    matches.positionViewAtBeginning()
                    if (!view.searching) grid.positionViewAtBeginning()
                }
                Keys.onPressed: event => {
                    const key = event.key
                    const pos = view.selection
                    if (key === Qt.Key_Menu || (key === Qt.Key_F10 && event.modifiers & Qt.ShiftModifier))
                        view.keyboardContext()
                    else if (key === Qt.Key_Escape) view.back()
                    else if (key === Qt.Key_Return || key === Qt.Key_Enter) view.activate(pos)
                    else if (key === Qt.Key_Down || key === Qt.Key_Up) {
                        const down = key === Qt.Key_Down
                        const n = catalog.pins.count
                        if (pos < 0) view.choose(down ? 0 : view.total - 1)
                        else if (view.searching) view.choose(pos + (down ? 1 : -1))
                        else if (view.browsing) view.choose(pos + (down ? view.columns : -view.columns))
                        else if (down && pos < n && view.total > n) view.choose(n)
                        else view.choose(pos + (down ? 1 : -1))
                    } else if (!text && (key === Qt.Key_Left || key === Qt.Key_Right)) {
                        view.choose(pos + (key === Qt.Key_Right ? 1 : -1))
                    } else return
                    event.accepted = true
                }
            }
            C.AbstractButton {
                id: escButton
                width: 35
                height: 24
                anchors.verticalCenter: parent.verticalCenter
                anchors.right: parent.right
                anchors.rightMargin: 16
                text: "Esc"
                focusPolicy: Qt.NoFocus
                background: Rectangle {
                    radius: 5
                    color: escButton.hovered ? "#33ffffff" : "transparent"
                    border.color: "#aaccd3ed"
                }
                contentItem: Text {
                    text: "Esc"
                    color: "#f6f9ff"
                    font.pixelSize: 13
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                onClicked: view.back()
            }
        }

        Item {
            visible: !view.searching && !view.browsing
            anchors.top: bar.bottom
            anchors.bottom: bottomBar.top
            anchors.left: bottomBar.left
            anchors.right: bottomBar.right
            ListView {
                id: favorites
                objectName: "pins"
                width: parent.width
                height: Math.min(126, parent.height * 0.49)
                orientation: ListView.Horizontal
                boundsBehavior: Flickable.StopAtBounds
                clip: true
                model: catalog.pins
                readonly property int slots: Math.max(1, Math.min(6, count, Math.floor(width / 80)))
                delegate: Entry {
                    required property int index
                    required property var decoration
                    required property var model
                    objectName: "favorite" + index
                    width: favorites.width / favorites.slots
                    height: favorites.height - (favorites.count > favorites.slots ? 5 : 0)
                    size: view.small ? 36 : Math.min(48, width - 14)
                    picture: decoration
                    text: model.display
                    selected: view.selection === index
                    onClicked: view.activate(index)
                    onContextRequested: pos => view.context(index, mapToItem(view, pos.x, pos.y))
                }
                WheelHandler {
                    enabled: favorites.count > favorites.slots
                    onWheel: event => {
                        const step = event.pixelDelta.y || event.angleDelta.y / 120 * favorites.width / favorites.slots
                        if (!step) return
                        favorites.cancelFlick()
                        favorites.contentX = Math.max(favorites.originX, Math.min(favorites.contentX - step,
                            favorites.originX + favorites.contentWidth - favorites.width))
                        event.accepted = true
                    }
                }
                C.ScrollBar.horizontal: C.ScrollBar {
                    height: 5
                    padding: 0
                    policy: favorites.count > favorites.slots ? C.ScrollBar.AlwaysOn : C.ScrollBar.AlwaysOff
                    contentItem: Rectangle { radius: 3; color: "#77aebbd8" }
                    background: null
                }
                Text {
                    visible: !favorites.count
                    anchors.centerIn: parent
                    color: "#bdc9e0"
                    text: lang.text("Right-click an app to add a favorite.", "Klik kanan aplikasi untuk menambah favorit.")
                }
            }
            Rectangle { y: favorites.height; width: parent.width; height: 1; color: "#42c2d2ed" }
            Text {
                id: recentLabel
                y: favorites.height + (view.small ? 5 : 13)
                x: 6
                text: lang.text("Recently opened", "Terakhir dibuka")
                font.pixelSize: 16
                color: "#c2c7dc"
            }
            Column {
                anchors.top: recentLabel.bottom
                anchors.topMargin: view.small ? 0 : 6
                width: parent.width
                Repeater {
                    model: catalog.recentCount
                    Entry {
                        required property int index
                        readonly property var recent: catalog.recent(index)
                        width: parent.width
                        height: view.small ? 31 : 39
                        size: 22
                        horizontal: true
                        text: catalog.field(recent.source, recent.row, Qt.DisplayRole)
                        picture: catalog.field(recent.source, recent.row, Qt.DecorationRole)
                        selected: view.selection === catalog.pins.count + index
                        onClicked: view.activate(catalog.pins.count + index)
                    }
                }
                Text {
                    visible: !catalog.recentCount
                    x: 7
                    topPadding: 6
                    text: lang.text("No recent items", "Belum ada riwayat")
                    font.pixelSize: 15
                    color: "#adb6cd"
                }
            }
        }

        Item {
            id: library
            visible: view.browsing && !view.searching
            anchors.top: bar.bottom
            anchors.bottom: bottomBar.top
            anchors.left: bottomBar.left
            anchors.right: bottomBar.right
            Text {
                anchors.verticalCenter: filter.verticalCenter
                width: filter.x - 8
                elide: Text.ElideRight
                text: lang.text("All apps", "Semua aplikasi")
                color: "#f8faff"
                font.bold: true
                font.pixelSize: 20
            }
            FilterBox {
                id: filter
                objectName: "category"
                Accessible.name: lang.text("App category", "Kategori aplikasi")
                y: 19
                width: Math.min(174, Math.max(110, contentItem.implicitWidth + 46))
                anchors.right: order.left
                anchors.rightMargin: 14
                model: catalog.categories
                currentIndex: catalog.category
                onActivated: index => {
                    catalog.category = index
                    view.choose(0)
                    view.begin()
                }
            }
            FilterBox {
                id: order
                objectName: "sort"
                Accessible.name: lang.text("Sort by name", "Urutkan menurut nama")
                y: 19
                width: 76
                anchors.right: parent.right
                model: [{name: "A–Z"}, {name: "Z–A"}]
                currentIndex: catalog.reverse ? 1 : 0
                popup.width: width
                onActivated: index => {
                    catalog.reverse = index === 1
                    view.choose(0)
                    view.begin()
                }
            }
            Rectangle { y: 68; width: parent.width; height: 1; color: "#42c2d2ed" }
            GridView {
                id: grid
                objectName: "apps"
                anchors.fill: parent
                anchors.topMargin: 84
                anchors.bottomMargin: 16
                anchors.rightMargin: 5
                clip: true
                interactive: true
                boundsBehavior: Flickable.StopAtBounds
                cellWidth: Math.floor(width / view.columns)
                cellHeight: Math.floor(height / Math.max(1, Math.round(height / 110)))
                snapMode: GridView.NoSnap
                model: view.browsing ? (catalog.apps?.count ?? 0) : 0
                delegate: Entry {
                    required property int index
                    readonly property int row: catalog.appRow(index)
                    width: grid.cellWidth
                    height: grid.cellHeight
                    size: 50
                    objectName: "tile" + index
                    text: catalog.field(catalog.apps, row, Qt.DisplayRole)
                    picture: catalog.field(catalog.apps, row, Qt.DecorationRole)
                    selected: view.selection === index
                    onClicked: view.activate(index)
                    onContextRequested: pos => view.context(index, mapToItem(view, pos.x, pos.y))
                }
                C.ScrollBar.vertical: C.ScrollBar {
                    parent: library
                    x: library.width + 4
                    y: grid.y
                    height: grid.height
                    width: 7
                    padding: 0
                    policy: C.ScrollBar.AlwaysOn
                    visible: size < 1
                    contentItem: Rectangle { radius: 4; color: "#77aebbd8" }
                    background: Rectangle { radius: 4; color: "#24c2d1ff" }
                }
            }
        }

        ListView {
            id: matches
            objectName: "results"
            visible: view.searching
            anchors.top: bar.bottom
            anchors.bottom: bottomBar.top
            anchors.topMargin: 12
            anchors.bottomMargin: 10
            anchors.left: bottomBar.left
            anchors.right: bottomBar.right
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            model: view.searching ? catalog.results : null
            delegate: Entry {
                required property int index
                required property var model
                required property var decoration
                width: matches.width
                height: 60
                size: 32
                horizontal: true
                objectName: "match" + index
                text: model.display
                detail: model.description && model.description !== model.display ? model.description : ""
                enabled: !model.disabled
                picture: decoration
                selected: view.selection === index
                onClicked: view.activate(index)
                onContextRequested: pos => view.context(index, mapToItem(view, pos.x, pos.y))
            }
            C.ScrollBar.vertical: C.ScrollBar {}
            Text {
                visible: !matches.count
                anchors.centerIn: parent
                color: "#c1cce4"
                font.pixelSize: 16
                text: catalog.busy ? lang.text("Searching…", "Mencari…") : lang.text("No results", "Tidak ada hasil")
            }
        }

        Item {
            id: bottomBar
            anchors.bottom: parent.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            height: view.small ? 50 : 65
            width: parent.width - 48
            Rectangle { width: parent.width; height: 1; color: "#42c2d2ed" }
            FooterButton {
                objectName: "browse"
                anchors.verticalCenter: parent.verticalCenter
                x: -4
                caption: true
                symbol: view.browsing || view.searching ? "back" : "grid"
                text: view.browsing || view.searching ? lang.text("Back", "Kembali") : lang.text("All apps", "Semua aplikasi")
                onClicked: {
                    if (view.searching || view.browsing) view.back()
                    else view.browsing = true
                }
            }
        }

        FooterButton {
            anchors.verticalCenter: bottomBar.verticalCenter
            anchors.right: sessionButtons.left
            anchors.rightMargin: 8
            symbol: "settings"
            text: lang.text("System Settings", "Pengaturan Sistem")
            enabled: catalog.settings.count > 0
            onClicked: view.launch(catalog.settings, 0)
        }

        // Keep outside presses inside this window. Only the two triggers and
        // their shared menu sit above the shield, so no app receives the click.
        MouseArea {
            anchors.fill: parent
            anchors.margins: -14
            visible: view.powerOpen
            acceptedButtons: Qt.AllButtons
            hoverEnabled: true
            onPressed: view.closeMenu()
            onWheel: event => event.accepted = true
        }
        Row {
            id: sessionButtons
            anchors.verticalCenter: bottomBar.verticalCenter
            anchors.right: bottomBar.right
            anchors.rightMargin: -6
            spacing: 8
            SessionButton {
                id: power
                systemPower: true
                expanded: view.activeMenu === power
                onClicked: view.toggleMenu(power)
            }
            SessionButton {
                id: account
                systemPower: false
                expanded: view.activeMenu === account
                onClicked: view.toggleMenu(account)
            }
        }
        Rectangle {
            id: dropdown
            visible: view.powerOpen
            x: sessionButtons.x + (view.activeMenu?.x ?? 0) + (view.activeMenu?.width ?? 0) - width
            y: sessionButtons.y - height - 8
            width: sessionMenu.implicitWidth + 12
            height: sessionMenu.implicitHeight + 12
            radius: 14
            color: "#fa18213a"
            border.color: "#55bccdf5"
            Repeater {
                model: 6
                Rectangle {
                    required property int index
                    anchors.fill: parent
                    anchors.margins: -index - 1
                    radius: 15 + index
                    color: "transparent"
                    border.color: "#030719"
                    opacity: (6 - index) * 0.042
                }
            }
            MouseArea { anchors.fill: parent; acceptedButtons: Qt.AllButtons }
            PowerMenu {
                id: sessionMenu
                anchors.fill: parent
                anchors.margins: 6
                systemPower: power.expanded
                session: powerSession
                preview: !view.host
                onReturned: view.closeMenu()
                onConfirmed: action => view.requestPower(action)
            }
        }
    }

    AppMenu {
        id: appMenu
        anchors.fill: parent
        gallery: catalog
        tasks: view.host?.tasks ?? null
        preview: !view.host
        onClosed: view.begin()
        onLaunch: (source, row) => view.launch(source, row)
        onRemoving: view.dismissed()
    }
}
