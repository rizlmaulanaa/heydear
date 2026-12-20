// Plasma scripting contract test. No contact with the desktop.
const fs = require("node:fs")
const vm = require("node:vm")
const assert = require("node:assert/strict")
const code = fs.readFileSync("scripts/plasma.js", "utf8")
const top = {id: 7, location:"top", screen:0, widgets: () => []}
const originals = [{id:1, type:"org.kde.plasma.kickoff"}, {id:2, type:"org.kde.plasma.icontasks"}]
let items = originals.slice()
const dock = {
    id:21, location:"bottom", screen:0, height:42, floating:true,
    widgets: t => t ? items.filter(w => w.type === t) : items,
    addWidget: type => {
        const config = {}
        const w = {id:9, type,
            readConfig:(k, fallback) => config[k] ?? fallback,
            writeConfig:(k,v) => config[k] = v,
            reloadConfig:() => config.attached = config.enabled,
            remove:() => items = items.filter(other => other !== w)}
        items.push(w)
        return w
    }
}
function request(action, expected) {
    let result
    vm.runInNewContext(code, {
        request:{action, panel:21, plugin:"io.github.heyrm.launcher", expected},
        panels:() => [top, dock], panelById:() => dock,
        print:line => result = JSON.parse(line.slice("HEYRM_RESULT ".length))
    })
    return result
}
const before = request("inspect")
assert.equal(request("enable", before[1]), "ok")
assert.ok(request("enable", before[1]).error)
const active = request("inspect")
assert.equal(active[1].widgets[2].attached, true)
assert.equal(request("enable", active[1]), "ok")
assert.equal(items.length, 3)
assert.equal(request("remove", active[1]), "ok")
assert.deepEqual(request("inspect"), before)
assert.deepEqual(items, originals)
console.log("OK • panel adapter, duplicate prevention, stale state, rollback (test fixture)")
