pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C
import org.kde.kirigami as Kirigami

FocusScope {
    id: menu
    objectName: "appMenu"
    visible: false
    required property Gallery gallery
    required property var tasks
    required property bool preview
    property var sourceModel: null
    property int sourceRow: -1
    property string applicationId
    property string title
    property point anchor
    property bool pinned
    property bool reviewing: false
    property var removal: null
    property string packageName
    property string note
    readonly property bool favorite: gallery.isFavorite(applicationId)
    readonly property bool canPin: !!tasks && typeof tasks.hasLauncher === "function"
        && typeof tasks.addLauncher === "function" && typeof tasks.removeLauncher === "function"
    signal launch(var source, int row)
    signal closed()
    signal removing()
    Language { id: lang }

    function open(model: var, row: int, position: point) {
        sourceModel = model
        sourceRow = row
        applicationId = gallery.appId(model, row)
        title = gallery.field(model, row, Qt.DisplayRole)
        anchor = position
        pinned = canPin && tasks.hasLauncher(applicationId)
        visible = true
        openButton.forceActiveFocus(Qt.MouseFocusReason)
    }
    function cancelReview() {
        if (removal) {
            removal.resolved.disconnect(resolved)
            removal.unavailable.disconnect(unavailable)
            removal.destroy()
        }
        removal = null
        reviewing = false
        packageName = ""
    }
    function close() {
        visible = false
        cancelReview()
        sourceModel = null
        sourceRow = -1
        closed()
    }
    function current(): bool {
        return visible && !!applicationId && gallery.appId(sourceModel, sourceRow) === applicationId
    }
    function act(action: string) {
        if (!current()) { close(); return }
        const model = sourceModel
        const row = sourceRow
        if (action === "uninstall") { review(); return }
        if (action === "favorite") gallery.setFavorite(applicationId, !favorite)
        if (action === "dock" && canPin && pinned === tasks.hasLauncher(applicationId)) {
            if (pinned) tasks.removeLauncher(applicationId)
            else tasks.addLauncher(applicationId)
        }
        close()
        if (action === "open") launch(model, row)
    }
    function review() {
        reviewing = true
        cancel.forceActiveFocus(Qt.TabFocusReason)
        note = lang.text("Checking package…", "Memeriksa paket…")
        // Lazy loading keeps application and pin actions usable without the plugin.
        const component = Qt.createComponent("Removal.qml")
        if (component.status === Component.Ready) removal = component.createObject(menu)
        if (!removal) { unavailable(); return }
        removal.resolved.connect(resolved)
        removal.unavailable.connect(unavailable)
        removal.inspect(sourceModel, sourceRow)
    }
    function unavailable() {
        packageName = ""
        note = lang.text("No supported package found. Check your software manager.",
                         "Paket tidak didukung. Periksa di pengelola aplikasi.")
    }
    function resolved(backend: string, name: string) {
        if (!current()) { close(); return }
        const manager = backend === "pacman" ? "Pacman" : backend === "user"
            ? lang.text("Flatpak · User", "Flatpak · Pengguna") : lang.text("Flatpak · System", "Flatpak · Sistem")
        packageName = manager + "  ·  " + name
        note = preview ? lang.text("Preview only. No packages will be removed.", "Pratinjau saja. Paket tidak akan dihapus.")
            : lang.text("Review the entire package removal in Konsole before confirming.",
                        "Tinjau penghapusan seluruh paket di Konsole sebelum menyetujui.")
        arm.restart()
    }
    function proceed() {
        if (!current()) { close(); return }
        if (!reviewing || !proceedButton.enabled || preview || !removal) return
        if (!removal.continueInTerminal()) {
            note = lang.text("Could not open Konsole.", "Gagal membuka Konsole.")
            packageName = ""
            cancel.forceActiveFocus()
            return
        }
        close()
        removing()
    }

    readonly property var hints: Qt.styleHints
    Timer { id: arm; interval: menu.hints.mouseDoubleClickInterval }
    function move(step: int) {
        const buttons = reviewing ? [cancel, proceedButton] : [openButton, favoriteButton, dockButton, uninstallButton]
        let index = buttons.findIndex(button => button.activeFocus)
        for (let i = 0; i < buttons.length; ++i) {
            index = (index + step + buttons.length) % buttons.length
            if (buttons[index].enabled) {
                buttons[index].forceActiveFocus(Qt.TabFocusReason)
                return
            }
        }
    }
    Keys.onEscapePressed: {
        if (!reviewing) close()
        else {
            cancelReview()
            uninstallButton.forceActiveFocus(Qt.TabFocusReason)
        }
    }
    Keys.onDownPressed: move(1)
    Keys.onUpPressed: move(-1)
    Keys.onTabPressed: move(1)
    Keys.onBacktabPressed: move(-1)
    MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.AllButtons
        hoverEnabled: true
        onPressed: menu.close()
        onWheel: event => event.accepted = true
    }

    component Action: C.AbstractButton {
        id: button
        required property string symbol
        property bool danger: false
        property color ink: danger ? "#ffa5ad" : "#f1f5ff"
        width: parent.width
        height: 36
        hoverEnabled: true
        focusPolicy: Qt.StrongFocus
        opacity: enabled ? 1 : 0.48
        Accessible.name: text
        Keys.onPressed: event => {
            if (event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter) return
            event.accepted = true
            if (!event.isAutoRepeat) button.click()
        }
        background: Rectangle {
            radius: 8
            color: button.hovered || button.visualFocus ? (button.danger ? "#36ef5268" : "#403287ed") : "transparent"
            border.color: button.visualFocus ? "#8bcaff" : "transparent"
        }
        contentItem: Item {
            Kirigami.Icon {
                x: 10
                anchors.verticalCenter: parent.verticalCenter
                width: 18
                height: 18
                source: button.symbol
                isMask: true
                color: button.ink
            }
            Text {
                x: 39
                width: parent.width - 44
                anchors.verticalCenter: parent.verticalCenter
                font.pixelSize: 14
                text: button.text
                color: button.ink
                elide: Text.ElideRight
            }
        }
    }
    Rectangle {
        id: card
        objectName: "contextCard"
        x: Math.max(19, Math.min(menu.anchor.x, menu.width - width - 19))
        y: Math.max(19, Math.min(menu.anchor.y, menu.height - height - 19))
        width: Math.min(menu.width - 38, menu.reviewing ? 322 : lang.indonesian ? 248 : 229)
        height: body.height + 16
        color: "#fc18213a"
        border.color: "#60bccdf5"
        radius: 14
        MouseArea { anchors.fill: parent; acceptedButtons: Qt.AllButtons }
        Column {
            id: body
            x: 8
            y: 8
            width: card.width - 16
            spacing: 3
            Text {
                leftPadding: 10
                width: parent.width
                height: 30
                verticalAlignment: Text.AlignVCenter
                font.pixelSize: 14
                font.weight: Font.DemiBold
                color: "#9ed6ff"
                textFormat: Text.PlainText
                text: menu.title
                elide: Text.ElideRight
            }
            Rectangle { width: parent.width; height: 1; color: "#39bccdf5" }
            Column {
                width: parent.width
                visible: !menu.reviewing
                spacing: 2
                Action {
                    id: openButton
                    objectName: "appOpen"
                    symbol: "document-open"
                    text: lang.text("Open", "Buka")
                    onClicked: menu.act("open")
                }
                Action {
                    id: favoriteButton
                    objectName: "appFavorite"
                    symbol: menu.favorite ? "favorite-favorited" : "favorite"
                    text: menu.favorite ? lang.text("Remove from Favorites", "Hapus dari Favorit")
                                        : lang.text("Add to Favorites", "Tambah ke Favorit")
                    onClicked: menu.act("favorite")
                }
                Action {
                    id: dockButton
                    objectName: "appDock"
                    symbol: menu.pinned ? "window-unpin" : "window-pin"
                    text: menu.pinned ? lang.text("Unpin from Dock", "Lepas dari Dock")
                                      : lang.text("Pin to Dock", "Sematkan ke Dock")
                    enabled: menu.canPin
                    onClicked: menu.act("dock")
                }
                Rectangle { width: parent.width; height: 1; color: "#39bccdf5" }
                Action {
                    id: uninstallButton
                    objectName: "appUninstall"
                    danger: true
                    symbol: "edit-delete"
                    text: lang.text("Uninstall…", "Hapus instalasi…")
                    onClicked: menu.act("uninstall")
                }
            }
            Column {
                visible: menu.reviewing
                width: parent.width
                spacing: 5
                Text {
                    visible: !!menu.packageName
                    text: menu.packageName
                    textFormat: Text.PlainText
                    width: parent.width
                    padding: 6
                    color: "#ffc1c6"
                    font.pixelSize: 14
                    wrapMode: Text.Wrap
                }
                Text {
                    text: menu.note
                    width: parent.width
                    padding: 6
                    color: "#c4cfe6"
                    font.pixelSize: 14
                    wrapMode: Text.Wrap
                }
                Action {
                    id: cancel
                    objectName: "appCancel"
                    symbol: "dialog-cancel"
                    text: lang.text("Cancel", "Batal")
                    onClicked: menu.close()
                }
                Action {
                    id: proceedButton
                    objectName: "appContinue"
                    danger: true
                    symbol: "utilities-terminal"
                    text: lang.text("Continue in Konsole", "Lanjutkan di Konsole")
                    enabled: menu.reviewing && !menu.preview && !!menu.packageName && !arm.running
                    onClicked: menu.proceed()
                }
            }
        }
    }
}
