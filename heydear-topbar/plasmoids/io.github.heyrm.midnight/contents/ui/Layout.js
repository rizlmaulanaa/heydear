// Logical coordinates relative to the entire non-floating panel.
function measure(width, cfg, desktops, stamp, time, tray, speed) {
    const gap = cfg.spacing
    const pad = cfg.padding
    const right = tray + pad * 2 + (speed > 0 ? speed + gap : 0)
    const half = width / 2 - cfg.margin - gap
    const button = cfg.workspaceStyle === "dots" ? 20 : Math.ceil(cfg.pointSize * 1.6) + 2 * Math.min(gap, 10)
    const fixed = pad * 2 + cfg.iconSize + gap * 2 + 1
    const step = button + Math.floor(gap / 2)
    const minLeft = fixed + button
    const room = 2 * (half - Math.max(right, minLeft))
    const clockExtras = 2 * pad + cfg.iconSize + gap
    const withDate = stamp + clockExtras <= room
    const center = (withDate ? stamp : time) + clockExtras
    // Limit visible buttons only. KWin remains the source of all desktop IDs.
    const capacity = Math.floor((half - center / 2 - fixed + step - button) / step)
    const count = Math.min(3, Math.max(1, capacity))
    const displayed = Math.min(desktops, count)
    const left = fixed + Math.max(0, displayed * step - (step - button))
    return { left, center, right, button, step, count, withDate,
             xCenter: (width - center) / 2, xRight: width - cfg.margin - right,
             fits: center <= room && desktops > 0 }
}

function startIndex(index, total, count) {
    // Keep 01–03 stable until the user reaches 04, then show 02–04, etc.
    return Math.max(0, Math.min(total - count, index - count + 1))
}

function trayLists(base, visible, battery) {
    const power = "org.kde.plasma.battery"
    const shown = visible.filter(id => battery || id !== power)
    const hidden = [...new Set([...base.hiddenItems, ...base.shownItems, ...base.extraItems, power])]
        .filter(id => !shown.includes(id))
    return { shownItems: shown, hiddenItems: hidden, showAllItems: false,
             scaleIconsToFit: false, iconSpacing: 2 }
}
