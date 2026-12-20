import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import "../plasmoids/io.github.heyrm.midnight/contents/ui" as Midnight
import "../plasmoids/io.github.heyrm.midnight/contents/ui/GlassStyle.js" as Styles

Window {
    id: root
    Midnight.Language { id: lang }
    required property var profile
    required property string saved
    required property bool olderCache
    property string errorText: ""
    signal applySettings(string encoded)
    title: "HeyDEar Midnight Glass"
    color: Kirigami.Theme.backgroundColor
    minimumWidth: sheet.implicitWidth
    minimumHeight: layout.implicitHeight
    width: minimumWidth
    height: minimumHeight
    ColumnLayout {
        id: layout
        anchors.fill: parent
        spacing: 0
        PC.Label {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.largeSpacing
            wrapMode: Text.WordWrap
            visible: root.olderCache
            text: lang.text("Plasma may still be running an older version. Enable “Link islands” for immediate changes. Individual settings take effect after reloading Plasma.", "Plasma mungkin masih memuat versi lama. Pilih “Samakan pulau” agar perubahan langsung terlihat. Pengaturan terpisah tersedia setelah Plasma dimuat ulang.")
        }
        Midnight.GlassEditor {
            id: sheet
            Layout.fillWidth: true
            Layout.fillHeight: true
            cfg: root.profile
            initial: Styles.read(cfg, root.saved)
            onSave: encoded => root.applySettings(encoded)
            onCancel: root.close()
        }
        PC.Label {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.largeSpacing
            visible: text.length > 0
            text: root.errorText
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
            color: Kirigami.Theme.negativeTextColor
        }
    }
    onVisibleChanged: if (visible) sheet.forceActiveFocus()
}
