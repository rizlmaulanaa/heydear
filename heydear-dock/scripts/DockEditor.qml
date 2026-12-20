pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls.Fusion as Fusion
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import "../plasmoids/io.github.heyrm.dock/contents/ui" as Dock
import "../plasmoids/io.github.heyrm.dock/contents/ui/Style.js" as Style

FocusScope {
    id: editor
    Language { id: lang }
    property bool embedded: false
    component EditorButton: Fusion.Button {
        id: actionButton
        horizontalPadding: 14
        verticalPadding: 8
        hoverEnabled: true
        palette.buttonText: highlighted ? "#092a37" : editor.embedded ? "#eff5ff" : Kirigami.Theme.textColor
        background: Rectangle {
            radius: 8
            color: actionButton.highlighted ? (actionButton.hovered ? "#9bf4e9" : "#68e4da") :
                   actionButton.flat && !actionButton.hovered ? "transparent" :
                   Qt.alpha(actionButton.palette.buttonText, actionButton.hovered ? .14 : .07)
            border.color: actionButton.visualFocus ? "#7bbaff" : Qt.alpha(actionButton.palette.buttonText, .14)
            opacity: actionButton.down ? .78 : 1
        }
    }
    required property bool preview
    required property string saved
    required property int thickness
    required property string wallpaper
    required property var pins
    property string errorText: ""
    property var draft: Style.read(saved)
    signal commit(string encoded)
    function setValue(key: string, value: var) {
        const next = Object.assign({}, draft)
        next[key] = value
        draft = next
    }
    signal cancel()
    implicitWidth: Math.max(494, column.implicitWidth + 32)
    implicitHeight: column.implicitHeight + 32
    Keys.onEscapePressed: cancel()
    ColumnLayout {
        id: column
        anchors { left: parent.left; top: parent.top; right: parent.right; margins: 16 }
        spacing: 12
        RowLayout {
            PC.Label { text: "HeyDEar Dock"; font.bold: true; font.pointSize: 13 }
            Item { Layout.fillWidth: true }
            PC.Label { text: "Midnight Glass"; opacity: .78 }
        }
        Item {
            id: stage
            objectName: "stage"
            Layout.fillWidth: true
            Layout.preferredHeight: 148
            clip: true
            Rectangle { anchors.fill: parent; color: "#223562" }
            Image {
                anchors.fill: parent
                source: editor.wallpaper
                sourceSize.width: 1280
                fillMode: Image.PreserveAspectCrop
                verticalAlignment: Image.AlignBottom
            }
            Dock.Glass {
                style: editor.draft
                anchors.centerIn: parent
                width: row.width + 14
                height: Math.max(24, Math.min(96, editor.thickness))
                scale: Math.min(1, (stage.width - 22) / width)
                Row {
                    id: row
                    anchors.centerIn: parent
                    height: parent.height
                    Repeater {
                        model: editor.pins
                        delegate: Item {
                            required property int index
                            required property string modelData
                            width: height + (index === 0 ? 5 : 14)
                            height: row.height
                            Dock.Highlight {
                                anchors.fill: parent
                                style: editor.draft
                                hovered: hover.hovered
                                launcher: parent.index === 0
                                HoverHandler { id: hover }
                            }
                            Kirigami.Icon {
                                roundToIconSize: false
                                anchors.centerIn: parent
                                width: Math.max(16, row.height - (parent.index === 0 ? 16 : 12))
                                height: width
                                source: parent.modelData
                                isMask: parent.index === 0 && parent.modelData.endsWith("-symbolic")
                                color: "#f1f5ff"
                                active: hover.hovered
                            }
                        }
                    }
                }
            }
        }
        PC.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            opacity: .78
            text: lang.text("Preview of KDE pins. Blur and window status appear on the active dock.", "Pratinjau pin KDE. Blur dan status jendela tampil di dock aktif.")
        }
        GridLayout {
            Layout.fillWidth: true
            columns: 3
            columnSpacing: 12
            PC.Label { text: lang.text("Opacity", "Opasitas") }
            PC.Slider {
                objectName: "opacitySlider"
                Layout.fillWidth: true
                Accessible.name: lang.text("Opacity", "Opasitas")
                from: 0; to: 100; stepSize: 1
                value: editor.draft.opacity
                onMoved: editor.setValue("opacity", Math.round(value))
            }
            PC.Label { text: editor.draft.opacity + "%"; Layout.minimumWidth: 48 }
            PC.Label { text: "Radius" }
            PC.Slider {
                objectName: "radiusSlider"
                Layout.fillWidth: true
                Accessible.name: "Radius"
                from: 0; to: Math.min(32, Math.floor(editor.thickness / 2)); stepSize: 1
                value: editor.draft.radius
                onMoved: editor.setValue("radius", Math.round(value))
            }
            PC.Label { text: editor.draft.radius + " px" }
            PC.Label { text: lang.text("Active accent", "Aksen aktif") }
            Row {
                spacing: 10
                Repeater {
                    model: ["#00d4d8", "#168bff", "#b49bff", "#ffab70", "#f1f5ff"]
                    delegate: PC.ToolButton {
                        id: swatch
                        required property string modelData
                        width: 32; height: 32
                        Accessible.name: modelData
                        checked: editor.draft.accent === modelData
                        onClicked: editor.setValue("accent", modelData)
                        contentItem: Item {
                            Rectangle {
                                anchors.centerIn: parent
                                width: 16; height: 16; radius: 8
                                color: swatch.modelData
                            }
                        }
                    }
                }
            }
            Item {}
        }
        RowLayout {
            Layout.fillWidth: true
            PC.CheckBox {
                text: lang.text("Blur", "Buram"); checked: editor.draft.blur
                onToggled: editor.setValue("blur", checked)
            }
            Item { Layout.fillWidth: true }
            PC.CheckBox {
                text: lang.text("Divider", "Pemisah"); checked: editor.draft.divider
                onToggled: editor.setValue("divider", checked)
            }
            Item { Layout.fillWidth: true }
            PC.CheckBox {
                text: lang.text("Window indicators", "Indikator jendela"); checked: editor.draft.indicators
                onToggled: editor.setValue("indicators", checked)
            }
        }
        PC.Label {
            Layout.fillWidth: true
            visible: text.length > 0
            wrapMode: Text.Wrap
            text: editor.errorText
            color: Kirigami.Theme.negativeTextColor
        }
        RowLayout {
            Layout.fillWidth: true
            EditorButton { objectName: "reset"; text: lang.text("Reset", "Atur ulang"); onClicked: editor.draft = Style.defaults() }
            Item { Layout.fillWidth: true }
            EditorButton { text: editor.preview ? lang.text("Close preview", "Tutup pratinjau") : lang.text("Cancel", "Batal"); onClicked: editor.cancel() }
            EditorButton {
                objectName: "save"
                visible: !editor.preview
                text: lang.text("Save", "Simpan")
                highlighted: true
                onClicked: editor.commit(JSON.stringify(editor.draft))
            }
        }
    }
}
