function defaults() {
    return {opacity:62, radius:16, blur:true, indicators:true, divider:true, accent:"#00d4d8"}
}

function read(raw) {
    const result = defaults()
    if (!raw) return result
    try {
        const data = JSON.parse(raw)
        for (const key of ["blur","indicators","divider"])
            if (typeof data[key] === "boolean") result[key] = data[key]
        if (Number.isInteger(data.opacity) && data.opacity >= 0 && data.opacity <= 100)
            result.opacity = data.opacity
        if (Number.isInteger(data.radius) && data.radius >= 0 && data.radius <= 32)
            result.radius = data.radius
        if (/^#[a-f0-9]{6}$/i.test(data.accent)) result.accent = data.accent
    } catch (error) { console.warn("HeyDEar Dock: invalid settings", error) }
    return result
}
