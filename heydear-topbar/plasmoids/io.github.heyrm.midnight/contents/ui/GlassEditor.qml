pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls.Fusion as Fusion
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import "GlassStyle.js" as Styles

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
    required property var cfg
    required property var initial
    property var draft: initial
    property bool preview: false
    property bool blurUnavailable: false
    signal save(string encoded)
    signal cancel()
    readonly property int pad: Kirigami.Units.largeSpacing + Kirigami.Units.smallSpacing
    readonly property var names: [lang.text("Workspaces", "Ruang kerja"), lang.text("Clock", "Jam"), lang.text("Tray", "Baki")]
    implicitWidth: Math.max(390, Kirigami.Units.gridUnit * 23, content.implicitWidth + 2 * pad)
    implicitHeight: content.implicitHeight + 2 * pad
    Layout.minimumWidth: implicitWidth
    Layout.minimumHeight: implicitHeight
    Keys.onEscapePressed: cancel()

    function commit() {
        const encoded = JSON.stringify(draft)
        save(encoded === JSON.stringify(Styles.defaults(cfg)) ? "" : encoded)
    }

    ColumnLayout {
        id: content
        anchors.fill: parent
        anchors.margins: editor.pad
        spacing: editor.pad
        RowLayout {
            Layout.fillWidth: true
            PC.Label {
                text: lang.text("Glass settings", "Tampilan kaca")
                font.bold: true
                font.pointSize: Kirigami.Theme.defaultFont.pointSize + 2
                Layout.fillWidth: true
            }
            PC.CheckBox {
                objectName: "linkPanes"
                text: lang.text("Link islands", "Samakan pulau")
                checked: editor.draft.linked
                onToggled: editor.draft = Styles.link(editor.draft, checked)
            }
        }
        PC.Label {
            text: lang.text("Move left for a clearer background.", "Geser ke kiri agar latar lebih bening.")
            opacity: 0.8
        }
        RowLayout {
            spacing: Kirigami.Units.smallSpacing
            Repeater {
                model: [lang.text("Clear · 22%", "Bening · 22%"), lang.text("Medium · 42%", "Sedang · 42%"), lang.text("Dark · 78%", "Pekat · 78%")]
                delegate: EditorButton {
                    required property int index
                    required property string modelData
                    Layout.fillWidth: true
                    objectName: "preset" + index
                    readonly property int percent: [22, 42, 78][index]
                    text: modelData
                    highlighted: editor.draft.opacity.every(value => value === percent)
                    Accessible.description: lang.text("Apply opacity to all islands", "Terapkan opasitas ke semua pulau")
                    onClicked: {
                        const value = percent
                        editor.draft = Object.assign({}, editor.draft, {opacity: [value, value, value]})
                    }
                }
            }
        }
        GridLayout {
            Layout.fillWidth: true
            columns: 4
            columnSpacing: editor.pad
            rowSpacing: Kirigami.Units.largeSpacing
            PC.Label { text: lang.text("Island", "Pulau"); font.bold: true }
            PC.Label { text: lang.text("Opacity", "Opasitas"); font.bold: true; Layout.columnSpan: 2 }
            PC.Label { text: lang.text("Blur", "Buram"); font.bold: true; Layout.alignment: Qt.AlignHCenter }
            Repeater {
                model: 3
                delegate: PC.Label {
                    required property int index
                    Layout.row: index + 1
                    Layout.column: 0
                    text: editor.names[index]
                }
            }
            Repeater {
                model: 3
                delegate: PC.Slider {
                    required property int index
                    objectName: "opacity" + index
                    Layout.row: index + 1
                    Layout.column: 1
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    stepSize: 1
                    live: true
                    focus: index === 0
                    Accessible.name: lang.text("Opacity ", "Opasitas ") + editor.names[index]
                    value: editor.draft.opacity[index]
                    onMoved: editor.draft = Styles.change(editor.draft, index, "opacity", Math.round(value))
                }
            }
            Repeater {
                model: 3
                delegate: PC.Label {
                    required property int index
                    Layout.row: index + 1
                    Layout.column: 2
                    id: percentage
                    Layout.minimumWidth: percentMetrics.advanceWidth
                    horizontalAlignment: Text.AlignRight
                    text: editor.draft.opacity[index] + "%"
                    TextMetrics { id: percentMetrics; font: percentage.font; text: "100%" }
                }
            }
            Repeater {
                model: 3
                delegate: PC.Switch {
                    required property int index
                    objectName: "blur" + index
                    Layout.row: index + 1
                    Layout.column: 3
                    Layout.alignment: Qt.AlignHCenter
                    Accessible.name: lang.text("Blur ", "Buram ") + editor.names[index]
                    checked: editor.draft.blur[index]
                    enabled: !editor.blurUnavailable
                    onToggled: editor.draft = Styles.change(editor.draft, index, "blur", checked)
                }
            }
        }
        Rectangle {
            Layout.fillWidth: true
            implicitHeight: 1
            color: Qt.alpha(Kirigami.Theme.textColor, 0.16)
        }
        PC.Label {
            text: lang.text("Popup opacity", "Opasitas popup")
            font.bold: true
        }
        GridLayout {
            Layout.fillWidth: true
            columns: 3
            columnSpacing: editor.pad
            rowSpacing: Kirigami.Units.largeSpacing
            Repeater {
                model: [lang.text("Calendar", "Kalender"), lang.text("Tray", "Baki")]
                delegate: PC.Label {
                    required property string modelData
                    required property int index
                    Layout.row: index
                    Layout.column: 0
                    text: modelData
                }
            }
            Repeater {
                model: 2
                delegate: PC.Slider {
                    required property int index
                    objectName: "popupOpacity" + index
                    Layout.row: index
                    Layout.column: 1
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    stepSize: 1
                    live: true
                    Accessible.name: index === 0 ? lang.text("Calendar popup opacity", "Opasitas popup kalender") : lang.text("Tray popup opacity", "Opasitas popup baki")
                    value: editor.draft.popupOpacity[index]
                    onMoved: editor.draft = Styles.change(editor.draft, index, "popupOpacity", Math.round(value))
                }
            }
            Repeater {
                model: 2
                delegate: PC.Label {
                    id: popupPercentage
                    required property int index
                    Layout.row: index
                    Layout.column: 2
                    Layout.minimumWidth: popupMetrics.advanceWidth
                    horizontalAlignment: Text.AlignRight
                    text: editor.draft.popupOpacity[index] + "%"
                    TextMetrics { id: popupMetrics; font: popupPercentage.font; text: "100%" }
                }
            }
        }
        PC.Label {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            opacity: 0.8
            text: editor.blurUnavailable ? lang.text("The Panel Colorizer blur module is unavailable.", "Modul blur Panel Colorizer tidak tersedia.")
                  : lang.text("KWin controls blur strength for the entire desktop.", "Kekuatan blur diatur oleh KWin dan berlaku untuk seluruh desktop.")
        }
        EditorButton {
            text: lang.text("Open KDE desktop effects", "Buka efek desktop KDE")
            flat: true
            onClicked: KCM.KCMLauncher.openSystemSettings("kcm_kwin_effects")
        }
        RowLayout {
            Layout.fillWidth: true
            EditorButton {
                objectName: "resetGlass"
                text: lang.text("Reset", "Atur ulang")
                onClicked: editor.draft = Styles.defaults(editor.cfg)
            }
            Item { Layout.fillWidth: true }
            EditorButton { objectName: "cancelGlass"; text: editor.preview ? lang.text("Close preview", "Tutup pratinjau") : lang.text("Cancel", "Batal"); onClicked: editor.cancel() }
            EditorButton {
                objectName: "saveGlass"
                visible: !editor.preview
                text: lang.text("Save", "Simpan")
                highlighted: true
                onClicked: editor.commit()
            }
        }
    }
}
