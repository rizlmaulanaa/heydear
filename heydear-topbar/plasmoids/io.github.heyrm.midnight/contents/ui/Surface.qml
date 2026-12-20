pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.clock as PlasmaClock
import "Layout.js" as Logic
import "GlassStyle.js" as Styles

Item {
    id: surface
    Language { id: lang }
    required property var host
    required property var cfg
    readonly property var savedGlass: Styles.read(cfg, host.stateMap.glassJson)
    readonly property var tray: host.tray
    readonly property var kickoff: host.kickoff
    readonly property var clock: host.clock
    readonly property var speed: host.speed
    readonly property var view: host.view
    readonly property Item canvas: view?.containment?.parent ?? null
    readonly property string timeText: Qt.formatTime(ticker.dateTime, cfg.clockFormat)
    readonly property string stamp: cfg.dateFormat ?
        Qt.locale(lang.indonesian ? "id_ID" : "en_US").toString(ticker.dateTime, cfg.dateFormat) + "    " + timeText : timeText
    readonly property real speedWidth: cfg.networkSpeed && speed ? speed.width : 0
    readonly property real nativeHeight: Math.max(22, cfg.islandHeight - 6)
    readonly property real nativeY: cfg.top + (cfg.islandHeight - nativeHeight) / 2
    readonly property var geometryInfo: Logic.measure(canvas?.width ?? 0, cfg, workspaceInfo.ids.length,
        Math.ceil(fullMetrics.advanceWidth), Math.ceil(timeMetrics.advanceWidth), tray?.width ?? 0, speedWidth)
    readonly property bool fits: !!canvas && !!tray?.width && geometryInfo.fits
                                 && canvas.height >= cfg.top + cfg.islandHeight
    PlasmaClock.Clock {
        id: ticker
        property int lastMinute: -1
        onDateTimeChanged: {
            if (lastMinute !== dateTime.getMinutes()) {
                lastMinute = dateTime.getMinutes()
                lang.reload()
            }
        }
        trackSeconds: surface.cfg.clockFormat.includes("s")
    }
    TextMetrics {
        id: fullMetrics
        font.family: surface.cfg.font
        font.weight: Font.Medium
        font.pointSize: surface.cfg.pointSize
        text: surface.stamp
    }
    TextMetrics {
        id: timeMetrics
        font: fullMetrics.font
        text: surface.timeText
    }
    Desktops { id: workspaceInfo }

    Loader {
        active: surface.fits
        sourceComponent: Item {
            Loader {
                id: popupLoader
                active: false
                property Item clockAnchor
                onLoaded: (item as GlassPopup).show()
                sourceComponent: GlassPopup {
                    appletInterface: surface.host
                    visualParent: popupLoader.clockAnchor
                    cfg: surface.cfg
                    initial: surface.savedGlass
                    blurUnavailable: backdrop.blurUnavailable
                    onSaved: encoded => surface.host.stateMap.glassJson = encoded
                    onVisibleChanged: if (!visible) Qt.callLater(() => popupLoader.active = false)
                }
            }
            Background {
                id: backdrop
                style: (popupLoader.item as GlassPopup)?.visible ? (popupLoader.item as GlassPopup).draft : surface.savedGlass
                parent: surface.canvas
                anchors.fill: parent
                z: -1
                cfg: surface.cfg
                layoutInfo: surface.geometryInfo
                view: surface.view
            }
            // Isolate optional native styling from the panel. If the module
            // cannot load, Plasma keeps its standard popup and controls.
            Loader {
                Component.onCompleted: setSource("NativePopups.qml", {
                    host: surface.host,
                    cfg: Qt.binding(() => surface.cfg),
                    style: Qt.binding(() => backdrop.style)
                })
            }
            Controls {
                language: lang
                parent: surface.canvas
                anchors.fill: parent
                z: 2
                cfg: surface.cfg
                layoutInfo: surface.geometryInfo
                stamp: surface.stamp
                timeText: surface.timeText
                desktops: workspaceInfo
                logo: surface.host.options.logo
                launcherOpen: !!surface.kickoff?.applet?.expanded
                calendarOpen: !!surface.clock?.applet?.expanded
                onLaunch: surface.kickoff.applet.expanded = !surface.kickoff.applet.expanded
                glassOpen: !!(popupLoader.item as GlassPopup)?.visible
                onDismissGlass: (popupLoader.item as GlassPopup)?.hide()
                onOpenGlassSettings: anchor => {
                    if (popupLoader.active) {
                        (popupLoader.item as GlassPopup)?.hide()
                        return
                    }
                    surface.clock.applet.expanded = false
                    popupLoader.clockAnchor = anchor
                    popupLoader.active = true
                }
                onCalendar: surface.clock.applet.expanded = !surface.clock.applet.expanded
            }
            NativeSlot {
                box: surface.tray
                canvas: surface.canvas
                targetX: surface.geometryInfo.xRight + surface.cfg.padding + (surface.speedWidth ? surface.speedWidth + surface.cfg.spacing : 0)
                targetY: surface.nativeY
                targetHeight: surface.nativeHeight
            }
            NativeSlot {
                box: surface.kickoff
                canvas: surface.canvas
                targetX: surface.cfg.margin + surface.cfg.padding + (surface.cfg.iconSize - (box?.width ?? 0)) / 2
                targetY: surface.nativeY
                targetHeight: surface.nativeHeight
                conceal: true
            }
            NativeSlot {
                box: surface.clock
                canvas: surface.canvas
                targetX: ((canvas?.width ?? 0) - (box?.width ?? 0)) / 2
                targetY: surface.nativeY
                targetHeight: surface.nativeHeight
                conceal: true
            }
            NativeSlot {
                box: surface.cfg.networkSpeed ? surface.speed : null
                canvas: surface.canvas
                targetX: surface.geometryInfo.xRight + surface.cfg.padding
                targetY: surface.nativeY
                targetHeight: surface.nativeHeight
            }
            Reversible {
                target: surface.host.weather
                property: "visible"
                value: false
                when: !!surface.host.weather
            }
            Reversible {
                target: surface.speed
                property: "visible"
                value: false
                when: !!surface.speed && !surface.cfg.networkSpeed
            }
            NetSpeedGuard {
                applet: surface.cfg.networkSpeed ? null : (surface.speed?.applet ?? null)
            }
        }
    }
}
