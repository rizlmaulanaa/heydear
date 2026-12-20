#!/usr/bin/env node
// Panel fixture for the end-to-end test. Only available in its temporary PATH.
const fs = require("node:fs"), vm = require("node:vm")
const db = process.env.HEYRM_TEST_PANEL
if (!db || process.env.DBUS_SESSION_BUS_ADDRESS !== "unix:path=/dev/null") process.exit(2)
if (process.argv.at(-1) === "editMode") {
    console.log("false")
    process.exit(0)
}
const panels = JSON.parse(fs.readFileSync(db, "utf8"))
for (const p of panels) {
    function make(w) {
        w.data ??= {}
        w.readConfig = (key, fallback) => w.data[key] ?? fallback
        w.writeConfig = (key, value) => w.data[key] = value
        w.reloadConfig = () => {
            if ("enabled" in w.data) w.data.attached = w.data.enabled
            if ("runToken" in w.data) w.data.ack = w.data.runToken
        }
        w.remove = () => p.items.splice(p.items.indexOf(w),1)
        return w
    }
    p.items.forEach(make)
    p.widgets = type => p.items.filter(w=>!type || w.type===type)
    p.addWidget = type => {
        const w = make({type, id:++p.counter})
        p.items.push(w)
        return w
    }
}
vm.runInNewContext(process.argv.at(-1), {panels:()=>panels,
    panelById:id=>panels.find(p=>p.id===id),print:console.log})
fs.writeFileSync(db, JSON.stringify(panels))
