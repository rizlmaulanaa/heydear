import QtQuick

// QQmlBinding does not automatically restore a previous binding on destruction.
// Explicitly disable it while its target is still alive.
Binding {
    Component.onDestruction: when = false
}
