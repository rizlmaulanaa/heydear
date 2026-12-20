pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic as C

C.ComboBox {
    id: box
    height: 35
    width: 110
    focusPolicy: Qt.TabFocus
    textRole: "name"
    leftPadding: 12
    rightPadding: 31
    popup.popupType: C.Popup.Item
    onPressedChanged: if (pressed) Qt.callLater(() => {
        const list = popup.contentItem as ListView
        if (list && currentIndex < 6) list.positionViewAtBeginning()
    })
    popup.height: Math.min(240, popup.contentItem.implicitHeight + 6)
    popup.width: Math.max(width, 146)
    popup.background: Rectangle {
        radius: 10
        color: "#1a213c"
        border.color: "#55c3d1ff"
    }
    delegate: C.ItemDelegate {
        id: option
        required property int index
        width: box.popup.width - 4
        height: 34
        contentItem: Text {
            text: box.textAt(option.index)
            color: "white"
            font.pixelSize: 14
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 7
            color: box.highlightedIndex === option.index ? "#344f81" : "transparent"
        }
    }
    contentItem: Text {
        text: box.displayText
        font.pixelSize: 16
        color: "white"
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
    indicator: Image {
        width: 18
        height: 18
        source: "icons/down.svg"
        anchors.right: parent.right
        anchors.rightMargin: 9
        anchors.verticalCenter: parent.verticalCenter
    }
    background: Rectangle {
        radius: 10
        color: box.hovered ? "#14ffffff" : "#18090e20"
        border.color: box.visualFocus ? "#29acff" : "#55c7cfea"
    }
}
