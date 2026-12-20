pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C
import org.kde.kirigami as Kirigami

FocusScope {
    id: menu
    Language { id: lang }
    required property bool systemPower
    objectName: systemPower ? "powerMenu" : "sessionMenu"
    required property var session
    required property bool preview
    signal returned()
    signal confirmed(string action)
    property int pending: -1
    readonly property var selected: pending < 0 ? null : actions[pending]
    readonly property var actions: !systemPower ? [
        {id: "lock", name: lang.text("Lock", "Kunci"), available: session.canLock,
         question: lang.text("Lock the screen?", "Kunci layar?"), note: lang.text("Your apps will stay open.", "Aplikasi akan tetap terbuka.")},
        {id: "logout", name: lang.text("Log Out", "Keluar"), available: session.canLogout,
         question: lang.text("Log out?", "Keluar dari sesi?"), note: lang.text("Save your work before ending this session.", "Simpan pekerjaan sebelum mengakhiri sesi.")},
        {id: "switch", name: lang.text("Switch User", "Ganti pengguna"), available: session.canSwitchUser,
         question: lang.text("Switch user?", "Ganti pengguna?"), note: lang.text("Your session will stay open.", "Sesi Anda akan tetap terbuka.")}
    ] : [
        {id: "suspend", name: lang.text("Sleep", "Tidur"), available: session.canSuspend,
         question: lang.text("Put computer to sleep?", "Masuk ke mode tidur?"), note: lang.text("Wake your computer to resume this session.", "Bangunkan komputer untuk melanjutkan sesi.")},
        {id: "reboot", name: lang.text("Restart", "Mulai ulang"), available: session.canReboot,
         question: lang.text("Restart computer?", "Mulai ulang komputer?"), note: lang.text("Save your work before restarting.", "Simpan pekerjaan sebelum memulai ulang.")},
        {id: "shutdown", name: lang.text("Shut Down", "Matikan"), available: session.canShutdown,
         question: lang.text("Shut down computer?", "Matikan komputer?"), note: lang.text("Save your work before shutting down.", "Simpan pekerjaan sebelum mematikan komputer.")}
    ]
    implicitWidth: selected ? (lang.indonesian ? 298 : 261) : (lang.indonesian ? 180 : 153)
    implicitHeight: selected ? 144 : choices.count * 34

    function open() {
        pending = -1
        forceActiveFocus()
    }
    function back() {
        if (pending < 0) {
            returned()
            return
        }
        const previous = choices.itemAt(pending)
        pending = -1
        if (previous?.enabled) previous.forceActiveFocus(Qt.TabFocusReason)
        else forceActiveFocus()
    }
    function ask(index: int) {
        if (pending >= 0 || (!preview && !actions[index].available)) return
        pending = index
        arm.restart()
        cancel.forceActiveFocus(Qt.TabFocusReason)
    }
    function move(step: int) {
        if (selected) {
            if (cancel.activeFocus && accept.enabled) accept.forceActiveFocus(Qt.TabFocusReason)
            else cancel.forceActiveFocus(Qt.TabFocusReason)
            return
        }
        const n = choices.count
        let index = step > 0 ? -1 : 0
        for (let i = 0; i < n; ++i)
            if (choices.itemAt(i).activeFocus) index = i
        for (let i = 0; i < n; ++i) {
            index = (index + step + n) % n
            const next = choices.itemAt(index)
            if (next.enabled) {
                next.forceActiveFocus(Qt.TabFocusReason)
                return
            }
        }
    }
    readonly property var hints: Qt.styleHints
    Timer { id: arm; interval: menu.hints.mouseDoubleClickInterval }
    Keys.onEscapePressed: back()
    Keys.onLeftPressed: move(-1)
    Keys.onRightPressed: move(1)
    Keys.onDownPressed: move(1)
    Keys.onUpPressed: move(-1)
    Keys.onTabPressed: move(1)
    Keys.onBacktabPressed: move(-1)

    component MenuButton: C.AbstractButton {
        id: button
        hoverEnabled: true
        focusPolicy: Qt.StrongFocus
        Accessible.name: text
        opacity: enabled ? 1 : 0.44
        Keys.onPressed: event => {
            if (event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter) return
            event.accepted = true
            if (!event.isAutoRepeat) button.click()
        }
    }

    Item {
        anchors.fill: parent
        visible: !menu.selected
        Repeater {
            id: choices
            model: menu.actions
            delegate: MenuButton {
                id: option
                required property var modelData
                required property int index
                objectName: "action-" + modelData.id
                width: menu.width
                height: 34
                y: index * height
                text: modelData.name
                enabled: menu.preview || modelData.available
                onClicked: menu.ask(index)
                background: Rectangle {
                    radius: 8
                    color: option.down ? "#554385e2" : option.hovered || option.visualFocus ? "#344590e9" : "transparent"
                    border.color: option.visualFocus ? "#70bfff" : "transparent"
                    Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
                }
                contentItem: Item {
                    Image {
                        x: 10
                        anchors.verticalCenter: parent.verticalCenter
                        width: 18
                        height: 18
                        sourceSize: Qt.size(36,36)
                        source: "icons/" + option.modelData.id + ".svg"
                    }
                    Text {
                        x: 40
                        anchors.verticalCenter: parent.verticalCenter
                        font.pixelSize: 14
                        color: "#f1f5ff"
                        text: option.text
                    }
                }
            }
        }
    }

    component Pill: MenuButton {
        id: pill
        property bool primary: false
        implicitHeight: 34
        implicitWidth: Math.max(80, caption.implicitWidth + 24)
        background: Rectangle {
            radius: 10
            color: pill.primary ? (menu.selected?.id === "shutdown" ? "#ff9996" : "#85caff")
                                : pill.hovered ? "#22ffffff" : "#0affffff"
            opacity: pill.down ? 0.68 : 1
            border.width: pill.visualFocus ? 2 : 1
            border.color: pill.visualFocus ? "#edf6ff" : pill.primary ? "transparent" : "#47ccd7f6"
        }
        contentItem: Text {
            id: caption
            text: pill.text
            font.pixelSize: 14
            font.weight: Font.DemiBold
            color: pill.primary ? "#10172b" : "#edf3ff"
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
    }
    Item {
        anchors.fill: parent
        anchors.margins: 10
        visible: !!menu.selected
        Row {
            spacing: 9
            Image {
                width: 21
                height: 21
                sourceSize: Qt.size(42,42)
                source: menu.selected ? "icons/" + menu.selected.id + ".svg" : ""
            }
            Text {
                text: menu.selected?.question ?? ""
                color: "#f5f7ff"
                font.pixelSize: 16
                font.weight: Font.DemiBold
            }
        }
        Text {
            width: parent.width
            y: 32
            text: menu.preview ? lang.text("Preview only. Session actions are disabled.", "Mode pratinjau. Tindakan sesi dinonaktifkan.") : menu.selected?.note ?? ""
            color: "#bdcae2"
            font.pixelSize: 14
            wrapMode: Text.WordWrap
        }
        Row {
            anchors.bottom: parent.bottom
            anchors.right: parent.right
            spacing: 10
            Pill {
                id: cancel
                objectName: "cancelAction"
                text: lang.text("Cancel", "Batal")
                onClicked: menu.back()
            }
            Pill {
                id: accept
                objectName: "confirmAction"
                text: menu.selected?.name ?? ""
                primary: true
                enabled: !arm.running && !menu.preview && !!menu.selected?.available
                onClicked: if (enabled) menu.confirmed(menu.selected.id)
            }
        }
    }
}
