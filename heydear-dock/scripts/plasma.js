// Execute only in PlasmaShell.evaluateScript, with a JSON request from dock.py.
(function(r) {
    function output(value) { print("HEYRM_RESULT " + JSON.stringify(value)) }
    function describe(panel) {
        var list = panel.widgets(), entries = []
        for (var i = 0; i < list.length; ++i) {
            var w = list[i], item = {type:w.type, id:w.id}
            if (w.type === r.plugin) {
                w.currentConfigGroup = ["General"]
                item.enabled = String(w.readConfig("enabled", false)) === "true"
                item.attached = String(w.readConfig("attached", false)) === "true"
                item.style = String(w.readConfig("styleJson", ""))
            }
            entries.push(item)
        }
        return {id:panel.id, edge:panel.location, screen:panel.screen, height:panel.height,
                floating:panel.floating, widgets:entries}
    }
    try {
        var all = panels(), state = []
        for (var i = 0; i < all.length; i++) state.push(describe(all[i]))
        if (r.action === "inspect") return output(state)
        var panel = panelById(r.panel)
        if (!panel || panel.location !== "bottom" ||
            JSON.stringify(describe(panel)) !== JSON.stringify(r.expected))
            throw Error("Dock berubah, ulangi pemeriksaan")
        var matches = panel.widgets(r.plugin)
        if (matches.length > 1 || (matches.length && matches[0].type !== r.plugin))
            throw Error("Widget tidak cocok")
        var w = matches[0]
        if (r.action === "enable") {
            if (!w) w = panel.addWidget(r.plugin)
            if (!w || w.type !== r.plugin) throw Error("Widget gagal dimuat")
            w.currentConfigGroup = ["General"]
            w.writeConfig("enabled", true)
            w.reloadConfig()
            return output(w.id)
        } else if (r.action === "style" && w && typeof r.style === "string") {
            w.currentConfigGroup = ["General"]
            w.writeConfig("styleJson", r.style)
            w.reloadConfig()
        } else if (r.action === "disable" && w) {
            w.currentConfigGroup = ["General"]
            w.writeConfig("enabled", false)
            w.reloadConfig()
        } else if (r.action === "remove" && w) {
            w.currentConfigGroup = ["General"]
            w.writeConfig("enabled", false)
            w.reloadConfig()
            w.remove()
        } else throw Error("Aksi tidak berlaku")
        output("ok")
    } catch(e) { output({error:String(e)}) }
})(request)
