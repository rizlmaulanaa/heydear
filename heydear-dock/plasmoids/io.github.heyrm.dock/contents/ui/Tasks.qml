pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: tasks
    required property var list
    required property var style
    // Only decorate delegates in the main row. Never insert into the GridLayout
    // itself, which calculates its capacity from the direct children.
    readonly property var entries: {
        const result = []
        if (list && list.rows === 1) {
            for (const task of list.children)
                if ("isWindow" in task && "highlighted" in task && "model" in task)
                    result.push(task)
        }
        return result
    }
    Instantiator {
        model: tasks.entries
        delegate: Highlight {
            id: light
            required property var modelData
            readonly property var frame: {
                if (modelData) {
                    for (const item of modelData.children)
                        if (item.imagePath === "widgets/tasks") return item
                }
                return null
            }
            parent: modelData ?? null
            anchors.fill: parent
            z: -1
            visible: !!frame
            style: tasks.style
            hovered: modelData?.highlighted ?? false
            running: !!(modelData?.isWindow || modelData?.model?.IsGroupParent)
            selected: !!modelData?.model?.IsActive
            minimized: !!modelData?.model?.IsMinimized
            urgent: !!(modelData?.model?.IsDemandingAttention || modelData?.smartLauncherItem?.urgent)
            // The original frame also owns the drag handler. Leave it enabled.
            Reversible {
                when: !!light.frame
                target: light.frame
                property: "opacity"
                value: 0
            }
        }
    }
}
