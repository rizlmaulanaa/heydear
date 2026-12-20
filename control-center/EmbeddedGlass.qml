import QtQuick
import "../heydear-topbar/plasmoids/io.github.heyrm.midnight/contents/ui" as Midnight
import "../heydear-topbar/plasmoids/io.github.heyrm.midnight/contents/ui/GlassStyle.js" as Styles

Midnight.GlassEditor {
    required property string saved
    initial: Styles.read(cfg, saved)
}
