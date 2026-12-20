// Exercise the script contract against a copy of the user's on-disk panel inventory.
// This only tests selection, idempotence, guards and rollback, not Plasma itself.
const assert = require("node:assert/strict")
const vm = require("node:vm")
const fs = require("node:fs")
const script = fs.readFileSync("scripts/plasma.js","utf8")
const inventory = JSON.parse(fs.readFileSync(0,"utf8"))
const plugin = "io.github.heyrm.midnight"
const panels = inventory.map(p=>({
    ...p, location:p.edge, items:p.widgets.filter(w=>w.type!==plugin),
    widgets(type){return this.items.filter(w=>!type || w.type===type)},
    addWidget(type){
        const data = {}
        const w = {type, id:Math.max(...this.items.map(w=>w.id))+1,
            writeConfig(k,v){data[k]=v},readConfig(k,d){return data[k]??d},
            reloadConfig(){data.ack=data.runToken}, remove:()=>this.items.splice(this.items.indexOf(w),1)}
        this.items.push(w)
        return w
    }
}))
function evaluate(action, extra={}) {
    let result
    vm.runInNewContext(script, {request:{action,plugin,...extra}, panels:()=>panels,
        panelById:id=>panels.find(p=>p.id===id),
        print:s=>{result=JSON.parse(s.slice("HEYRM_RESULT ".length))}})
    return result
}
const before = evaluate("inspect")
function edit(action,extra={}) {
    const p = evaluate("inspect").find(p=>p.edge==="top")
    return evaluate(action,{panel:p.id,screen:p.screen,expected:p.widgets,...extra})
}
const configure={settings:"{}",height:42,token:"test"}
const savedGlass = JSON.stringify({linked:false,opacity:[22,42,78],blur:[true,false,true]})
const inspectGlass = () => evaluate("inspect").flatMap(p=>p.widgets).find(w=>w.type===plugin).glass
assert.equal(edit("configure",{...configure,glass:savedGlass}),"ok")
assert.equal(edit("configure",configure),"ok")
assert.equal(inspectGlass(),savedGlass)
assert.equal(edit("configure",{...configure,glass:""}),"ok")
assert.equal(inspectGlass(),"")
const preGlass = evaluate("inspect")
assert.equal(edit("glass",{settings:configure.settings,glass:savedGlass}),"ok")
assert.equal(inspectGlass(),savedGlass)
assert.equal(edit("glass",{settings:configure.settings,glass:""}),"ok")
assert.deepEqual(evaluate("inspect"),preGlass)
assert.ok(edit("configure",{...configure,expected:[]}).error)
const bottom = before.find(p=>p.edge==="bottom")
if(bottom) assert.ok(edit("configure",{...configure,panel:bottom.id}).error)
assert.equal(evaluate("inspect").flatMap(p=>p.widgets).filter(w=>w.type===plugin).length,1)
assert.ok(edit("restore").error)
assert.equal(edit("disable"),"ok")
assert.equal(edit("restore",{height:before.find(p=>p.edge==="top").height}),"ok")
assert.deepEqual(evaluate("inspect"),before)
console.log("Panel script contract passed, original inventory preserved")
