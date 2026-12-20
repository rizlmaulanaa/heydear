pragma ComponentBehavior: Bound
import QtQuick
import org.kde.plasma.private.kicker as Kicker

Item {
    id: data
    Language { id: lang }
    property var host: null
    property string query
    property int category: 0
    property bool reverse: false
    property var categories: []
    property var apps: null
    readonly property alias pins: pins
    readonly property alias settings: settings
    readonly property alias busy: runner.querying
    readonly property var results: runner.count ? runner.modelForRow(0) : null
    signal updateQuery(string text)

    function rebuild() {
        const previous = categories[category]?.name
        const list = []
        for (let i = 0; i < root.count; ++i) {
            const group = root.modelForRow(i)
            if (group && group.count)
                list.push({name: i === 0 ? lang.text("Category", "Kategori") : root.labelForRow(i), row: i})
        }
        categories = list
        category = Math.max(0, list.findIndex(item => item.name === previous))
        select()
    }
    function select() {
        apps = categories.length ? root.modelForRow(categories[category]?.row ?? 0) : null
    }
    onCategoryChanged: select()

    // The model owns its entries. Never launch a cached desktop Exec string.
    function appRow(index: int): int {
        return reverse ? (apps?.count ?? 0) - index - 1 : index
    }
    function field(model: var, index: int, role: int): var {
        if (!model || index < 0 || index >= model.count) return ""
        return model.data(model.index(index, 0), role) ?? ""
    }
    // Plasma 6.8 Kicker::FavoriteIdRole. Ignore files, commands and non-app matches.
    function appId(model: var, row: int): string {
        const id = String(field(model, row, Qt.UserRole + 3))
        return /^applications:[^:/\\\r\n]+\.desktop$/.test(id) ? id : ""
    }

    // Keep the empty list distinct from the first run. Kickoff has its own favorites.
    property var preferences: host?.settings ?? null
    readonly property var defaults: ["firefox.desktop", "org.kde.dolphin.desktop", "org.kde.konsole.desktop",
                            "termius.desktop", "org.remmina.Remmina.desktop", "notzy.desktop"]
    function readFavorites(): var {
        if (preferences?.favoriteIds) {
            try {
                const ids = JSON.parse(preferences.favoriteIds)
                if (Array.isArray(ids) && ids.every(id => typeof id === "string" && /^[^/\\:\r\n]+\.desktop$/.test(id)))
                    return ids
            } catch (error) { console.warn("HeyDEar Launcher favorites:", error) }
        }
        return defaults
    }
    property var favoriteIds: readFavorites()
    function isFavorite(id: string): bool {
        return favoriteIds.includes(id.slice("applications:".length))
    }
    function setFavorite(id: string, add: bool) {
        const name = id.slice("applications:".length)
        if (!name || isFavorite(id) === add) return
        const next = add ? favoriteIds.concat([name]) : favoriteIds.filter(item => item !== name)
        if (preferences) preferences.favoriteIds = JSON.stringify(next)
        else favoriteIds = next
    }
    function recent(index: int): var {
        if (folders.count && index === 0) return {source: folders, row: 0}
        return {source: documents, row: index - (folders.count ? 1 : 0)}
    }
    readonly property int recentCount: Math.min(2, Math.min(1, folders.count) + documents.count)

    Kicker.RootModel {
        id: root
        appletInterface: data.host
        autoPopulate: false
        flat: true
        sorted: true
        showAllApps: true
        showAllAppsCategorized: false
        showSeparators: false
        showRootSeparator: false
        showFavoritesPlaceholder: false
        showTopLevelItems: true
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        onRefreshed: data.rebuild()
    }
    Kicker.SimpleFavoritesModel {
        id: pins
        favorites: data.favoriteIds
    }
    Kicker.SimpleFavoritesModel { id: settings; favorites: ["systemsettings.desktop"] }
    Kicker.RecentUsageModel {
        id: folders
        shownItems: Kicker.RecentUsageModel.OnlyFolders
        favoritesModel: root.favoritesModel
    }
    Kicker.RecentUsageModel {
        id: documents
        shownItems: Kicker.RecentUsageModel.OnlyDocs
        favoritesModel: root.favoritesModel
    }
    Kicker.RunnerModel {
        id: runner
        appletInterface: data.host
        mergeResults: true
        favoritesModel: root.favoritesModel
        query: data.query
        onRequestUpdateQuery: text => data.updateQuery(text)
    }
    Component.onCompleted: root.refresh()
}
