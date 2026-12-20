pragma ComponentBehavior: Bound
import QtQuick
import org.kde.kirigami as Kirigami
import "Layout.js" as Logic

Item {
    id: bar
    property Language language: Language {}
    required property var cfg
    required property var layoutInfo
    required property Desktops desktops
    required property string stamp
    required property string timeText
    required property string logo
    property bool launcherOpen: false
    property bool calendarOpen: false
    property bool glassOpen: false
    signal dismissGlass()
    // A sibling widget can receive a press without deactivating the panel.
    TapHandler {
        enabled: bar.glassOpen
        acceptedButtons: Qt.AllButtons
        onPressedChanged: if (pressed) bar.dismissGlass()
    }
    // Keep native Kickoff available if the optional helper cannot load.
    Loader {
        id: launcherLink
        source: "LauncherLink.qml"
        readonly property var endpoint: item
    }
    signal launch()
    signal calendar()
    signal openGlassSettings(anchor: Item)
    readonly property int first: Logic.startIndex(desktops.index, desktops.ids.length, layoutInfo.count)

    Item {
        x: bar.cfg.margin
        y: bar.cfg.top
        width: bar.layoutInfo.left
        height: bar.cfg.islandHeight
        WheelHandler {
            property real delta: 0
            onWheel: event => {
                delta += event.angleDelta.y || event.angleDelta.x
                if (Math.abs(delta) >= 120) {
                    bar.desktops.step(delta > 0 ? -1 : 1)
                    delta = 0
                }
                event.accepted = true
            }
        }
        PillButton {
            id: menu
            objectName: "launcherButton"
            cfg: bar.cfg
            x: cfg.padding - 4
            width: cfg.iconSize + 8
            height: parent.height - 6
            anchors.verticalCenter: parent.verticalCenter
            label: bar.language.text("Open application launcher", "Buka peluncur aplikasi")
            property bool previouslyOpen: false
            onPressed: previouslyOpen = bar.launcherOpen
            onClicked: {
                if (previouslyOpen && !bar.launcherOpen) return
                if (bar.launcherOpen || !launcherLink.endpoint?.toggle(menu)) bar.launch()
            }
            Keys.onReturnPressed: click()
            contentItem: Item {
                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: bar.cfg.iconSize
                    height: width
                    source: bar.logo
                }
            }
        }
        Rectangle {
            id: line
            x: menu.x + menu.width - 4 + bar.cfg.spacing
            anchors.verticalCenter: parent.verticalCenter
            width: 1
            height: Math.min(18, parent.height - 8)
            color: Qt.alpha(bar.cfg.secondary, 0.48)
        }
        Repeater {
            model: Math.min(bar.desktops.ids.length, bar.layoutInfo.count)
            delegate: PillButton {
                required property int index
                readonly property int position: index + bar.first
                x: line.x + 1 + cfg.spacing + index * bar.layoutInfo.step
                width: bar.layoutInfo.button
                height: parent.height - 10
                anchors.verticalCenter: parent.verticalCenter
                cfg: bar.cfg
                text: String(position + 1).padStart(2, "0")
                label: bar.desktops.names[position] || "Desktop " + text
                dot: cfg.workspaceStyle === "dots"
                selected: position === bar.desktops.index
                Accessible.checkable: true
                Accessible.checked: selected
                onClicked: bar.desktops.activate(position)
                Keys.onLeftPressed: bar.desktops.step(-1)
                Keys.onRightPressed: bar.desktops.step(1)
                Keys.onReturnPressed: click()
            }
        }
    }
    PillButton {
        cfg: bar.cfg
        x: bar.layoutInfo.xCenter
        y: cfg.top
        width: bar.layoutInfo.center
        height: cfg.islandHeight
        text: bar.layoutInfo.withDate ? bar.stamp : bar.timeText
        id: clockButton
        label: bar.language.text("Calendar ", "Kalender ") + bar.stamp
        Accessible.description: bar.language.text("Right-click or press Shift+F10 to adjust glass settings", "Klik kanan atau Shift+F10 untuk mengatur tampilan kaca")
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.RightButton
            onClicked: bar.openGlassSettings(clockButton)
        }
        Keys.onPressed: event => {
            if (event.key === Qt.Key_Menu || (event.key === Qt.Key_F10 && (event.modifiers & Qt.ShiftModifier))) {
                event.accepted = true
                bar.openGlassSettings(clockButton)
            }
        }
        property bool previouslyOpen: false
        onPressed: previouslyOpen = bar.calendarOpen
        onClicked: if (!previouslyOpen || bar.calendarOpen) bar.calendar()
        leftPadding: cfg.iconSize + cfg.spacing
        Kirigami.Icon {
            x: bar.cfg.padding
            anchors.verticalCenter: parent.verticalCenter
            width: bar.cfg.iconSize
            height: width
            isMask: true
            color: bar.cfg.primary
            source: Qt.resolvedUrl("../icons/clock.svg")
        }
        Keys.onReturnPressed: click()
    }
}
