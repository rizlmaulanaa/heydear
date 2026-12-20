// SPDX-License-Identifier: GPL-3.0-or-later
#include <KWindowEffects>
#include <Plasma/Theme>
#include <QGuiApplication>
#include <QPainterPath>
#include <QPointer>
#include <QQmlExtensionPlugin>
#include <QQuickItem>
#include <QQuickWindow>

class PopupEffects : public QObject
{
    Q_OBJECT
    QPointer<QQuickWindow> m_window;

    void applyTheme(const QRegion &region, bool blur)
    {
        Plasma::Theme theme;
        KWindowEffects::enableBlurBehind(m_window, blur && theme.blurBehindEnabled(), region);
        KWindowEffects::enableBackgroundContrast(m_window, theme.backgroundContrastEnabled(),
            theme.backgroundContrast(), theme.backgroundIntensity(), theme.backgroundSaturation(), region);
    }

public:
    ~PopupEffects() override { restore(); }

    Q_INVOKABLE void restore()
    {
        if (!m_window)
            return;
        // Plasma still owns the original window mask and shadow.
        applyTheme(m_window->mask(), true);
        m_window = nullptr;
    }

    Q_INVOKABLE QRegion apply(QQuickItem *pane, qreal radius, bool blur)
    {
        if (!pane || !pane->window() || !pane->window()->isVisible())
            return {};
        auto *window = pane->window();
        if (window->objectName() != QStringLiteral("popupWindow"))
            return {};
        if (m_window && m_window != window)
            restore();
        m_window = window;
        const QRectF box = pane->mapRectToScene(pane->boundingRect()).adjusted(1, 1, -1, -1);
        if (box.isEmpty())
            return {};
        const qreal r = qMax(0.0, radius - 1);
        QPainterPath path;
        path.addRoundedRect(box, r, r);
        const QRegion region(path.toFillPolygon().toPolygon());
        if (region.isEmpty())
            return {};

        // Better Blur DX forces blur on plasmashell without an explicit request.
        // An empty region means the entire window. For Off, request a nonempty
        // region wholly outside the client, which KWin clips to zero pixels.
        const QRegion request = blur ? region : QRegion(-2, -2, 1, 1);
        KWindowEffects::enableBlurBehind(window, true, request);
        Plasma::Theme theme;
        KWindowEffects::enableBackgroundContrast(window, blur && theme.backgroundContrastEnabled(),
            theme.backgroundContrast(), theme.backgroundIntensity(), theme.backgroundSaturation(), region);
        window->update();
        return request;
    }
};

// Both panels live in plasmashell but may have separate QML engines.
// Only inspect direct window content children on the caller's screen.
// Nothing is cached across panel moves, edits or module removal.
class LauncherLink : public QObject
{
    Q_OBJECT
public:
    Q_INVOKABLE bool toggle(QQuickItem *anchor)
    {
        if (!anchor || !anchor->window())
            return false;
        const bool native = QGuiApplication::keyboardModifiers().testFlag(Qt::ShiftModifier);
        const auto windows = QGuiApplication::allWindows();
        for (auto *window : windows) {
            auto *panel = qobject_cast<QQuickWindow *>(window);
            if (!panel || !panel->contentItem() || panel == anchor->window()
                    || panel->screen() != anchor->window()->screen())
                continue;
            const auto children = panel->contentItem()->childItems();
            for (auto *item : children) {
                if (item->objectName() != QStringLiteral("io.github.heyrm.launcher.bridge.v1"))
                    continue;
                bool handled = false;
                QQuickItem *target = native ? nullptr : anchor;
                if (QMetaObject::invokeMethod(item, "toggleFromTop", Qt::DirectConnection,
                                              Q_RETURN_ARG(bool, handled), Q_ARG(QQuickItem *, target))
                        && handled)
                    return !native;
            }
        }
        return false;
    }
};

class PopupEffectsPlugin final : public QQmlExtensionPlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QQmlExtensionInterface_iid)
public:
    void registerTypes(const char *uri) override
    {
        qmlRegisterType<LauncherLink>(uri, 1, 0, "LauncherLink");
        qmlRegisterType<PopupEffects>(uri, 1, 0, "PopupEffects");
    }
};

#include "popupeffects.moc"
