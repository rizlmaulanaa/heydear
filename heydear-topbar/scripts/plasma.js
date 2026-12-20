// Runs inside PlasmaShell.evaluateScript. The caller supplies JSON as request.
(function (r) {
    function report(value) { print("HEYRM_RESULT " + JSON.stringify(value)) }
    function describe(p) {
        var entries = []
        var widgets = p.widgets()
        for (var j = 0; j < widgets.length; ++j) {
            var w = widgets[j]
            var item = {id: w.id, type: w.type}
            if (w.type === r.plugin) {
                w.currentConfigGroup = ["General"]
                item.settings = String(w.readConfig("settingsJson", ""))
                item.glass = String(w.readConfig("glassJson", ""))
                item.token = String(w.readConfig("runToken", ""))
                item.ack = String(w.readConfig("ack", ""))
            }
            entries.push(item)
        }
        return {id: p.id, edge: p.location, screen: p.screen, height: p.height,
                floating: p.floating, hiding: p.hiding, widgets: entries}
    }
    try {
        var all = panels()
        if (r.action === "inspect") {
            var result = []
            for (var i = 0; i < all.length; ++i) result.push(describe(all[i]))
            report(result)
            return
        }
        var panel = panelById(r.panel)
        if (!panel || panel.location !== "top" || panel.screen !== r.screen)
            throw Error("Panel atas berubah")
        var current = describe(panel)
        var found = panel.widgets(r.plugin)
        if ((found[0] && found[0].type !== r.plugin) || found.length > 1 || JSON.stringify(current.widgets) !== JSON.stringify(r.expected))
            throw Error("Daftar widget berubah, ulangi dry-run")
        var widget = found[0]
        if (r.action === "glass" && widget) {
            widget.currentConfigGroup = ["General"]
            widget.writeConfig("settingsJson", r.settings)
            widget.writeConfig("glassJson", r.glass)
            widget.reloadConfig()
        } else if (r.action === "configure") {
            if (!widget) widget = panel.addWidget(r.plugin)
            if (!widget || widget.type !== r.plugin) throw Error("Gagal memuat paket")
            panel.height = r.height
            widget.currentConfigGroup = ["General"]
            widget.writeConfig("settingsJson", r.settings)
            // Keep user's glass preferences on reapply, restore them on rollback.
            if (typeof r.glass === "string") widget.writeConfig("glassJson", r.glass)
            widget.writeConfig("runToken", r.token)
            widget.reloadConfig()
        } else if (r.action === "disable" && widget) {
            widget.currentConfigGroup = ["General"]
            widget.writeConfig("runToken", "off")
            widget.reloadConfig()
        } else if (r.action === "pausedHeight" && widget) {
            widget.currentConfigGroup = ["General"]
            if (widget.readConfig("ack", "") !== "off" || widget.readConfig("runToken", "") !== "off")
                throw Error("Tray belum dipulihkan")
            panel.height = r.height
        } else if (r.action === "restore") {
            if (widget) {
                widget.currentConfigGroup = ["General"]
                if (widget.readConfig("ack", "") !== "off")
                    throw Error("Tray belum dipulihkan")
                widget.remove()
            }
            panel.height = r.height
        } else throw Error("Aksi tidak valid")
        report("ok")
    } catch (e) { report({error: String(e)}) }
})(request)
