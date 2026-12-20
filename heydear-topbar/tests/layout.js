const assert = require("node:assert/strict")
const fs = require("node:fs")
const vm = require("node:vm")
const cfg = require("../config/midnight.json")
const logic = {}
vm.runInNewContext(fs.readFileSync("plasmoids/io.github.heyrm.midnight/contents/ui/Layout.js", "utf8"), logic)
let checks = 0
for (const width of [320, 640, 960, 1280, 1366, 1536, 1745, 1920, 2560])
for (const desktops of [1, 2, 3, 8, 24, 99])
for (const tray of [64, 162, 252, 460])
for (const speed of [0, 84])
for (const workspaceStyle of ["numbers", "dots"]) {
    const m = logic.measure(width, {...cfg, workspaceStyle}, desktops, 134, 39, tray, speed)
    assert.ok(m.count >= 1 && m.count <= 3)
    assert.equal(m.xCenter + m.center/2, width/2)
    assert.equal(m.xRight + m.right, width - cfg.margin)
    if (m.fits) {
        assert.ok(m.left + cfg.margin + cfg.spacing <= m.xCenter)
        assert.ok(m.xCenter + m.center + cfg.spacing <= m.xRight)
        for (let i=0;i<desktops;i++) {
            const first = logic.startIndex(i, desktops, m.count)
            assert.ok(first <= i && i < first + m.count)
        }
    }
    if (width >= 1280 && tray <= 252) assert.ok(m.fits && m.withDate)
    checks++
}
function visible(total, active) {
    const m = logic.measure(1920, cfg, total, 134, 39, 162, 0)
    const first = logic.startIndex(active - 1, total, m.count)
    return Array.from({length:Math.min(total, m.count)}, (_, i) => first + i + 1)
}
assert.deepEqual(visible(0, 0), [])
assert.deepEqual(visible(1, 1), [1])
assert.deepEqual(visible(2, 2), [1, 2])
for (const active of [1, 2, 3]) assert.deepEqual(visible(9, active), [1, 2, 3])
assert.deepEqual(visible(9, 4), [2, 3, 4])
assert.deepEqual(visible(9, 5), [3, 4, 5])
assert.deepEqual(visible(12, 12), [10, 11, 12])
assert.deepEqual(visible(4, 4), [2, 3, 4])
assert.deepEqual(visible(3, 3), [1, 2, 3])
console.log("Workspace window follows the active desktop through additions and removals")
const battery = "org.kde.plasma.battery"
const initial = {hiddenItems:["flameshot"],shownItems:["org.kde.plasma.bluetooth"],extraItems:cfg.visibleTray}
for (const present of [true,false]) {
    const result = logic.trayLists(initial,cfg.visibleTray,present)
    assert.equal(result.shownItems.includes(battery),present)
    assert.equal(result.hiddenItems.includes(battery),!present)
    assert.ok(result.hiddenItems.includes("flameshot"))
    assert.ok(result.hiddenItems.includes("org.kde.plasma.bluetooth"))
    assert.ok(!result.hiddenItems.some(id=>result.shownItems.includes(id)))
}
console.log(checks, "geometry cases plus battery and tray policy passed")
