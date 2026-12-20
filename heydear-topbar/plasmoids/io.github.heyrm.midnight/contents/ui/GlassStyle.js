// The panel and popup sliders use percentages. Profiles use a 0–1 panel alpha.
function defaultPopups() {
    return [88, 88] // calendar, tray
}

function validPercent(value) {
    return Number.isInteger(value) && value >= 0 && value <= 100
}

function defaults(cfg) {
    const percent = Math.round(cfg.opacity * 100)
    return { linked: true, opacity: [percent, percent, percent], blur: [cfg.blur, cfg.blur, cfg.blur],
             popupOpacity: defaultPopups() }
}

function read(cfg, raw) {
    if (raw) {
        try {
            const data = JSON.parse(raw)
            if (typeof data.linked === "boolean" &&
                    Array.isArray(data.opacity) && data.opacity.length === 3 &&
                    data.opacity.every(validPercent) &&
                    Array.isArray(data.blur) && data.blur.length === 3 &&
                    data.blur.every(x => typeof x === "boolean")) {
                // Profiles through 1.3 have only the three island values.
                const saved = Array.isArray(data.popupOpacity) ? data.popupOpacity : []
                data.popupOpacity = defaultPopups().map((value, i) =>
                    validPercent(saved[i]) ? saved[i] : value)
                return data
            }
        } catch (e) {
            console.warn("Midnight: invalid glass settings", e)
        }
    }
    return defaults(cfg)
}

// Copy on edit so canceled previews cannot leak. Linking applies only to islands.
function change(style, index, field, value) {
    const result = Object.assign({}, style)
    const linked = style.linked && field !== "popupOpacity"
    result[field] = style[field].map((old, i) => (linked || i === index) ? value : old)
    return result
}

function link(style, linked) {
    const result = Object.assign({}, style, {linked: linked})
    if (linked) {
        result.opacity = style.opacity.map(() => style.opacity[0])
        result.blur = style.blur.map(() => style.blur[0])
    }
    return result
}
