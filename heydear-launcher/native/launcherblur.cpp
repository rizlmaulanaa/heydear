// SPDX-License-Identifier: GPL-3.0-or-later
#include <KWindowEffects>
#include <QPainterPath>
#include <QQmlExtensionPlugin>
#include <QQuickItem>
#include <QQuickWindow>
#include "packageremoval.h"

class LauncherBlur : public QObject
{
    Q_OBJECT
public:
    // Surface coordinates are logical pixels. Never send an empty region,
    // which would request blur across the entire window, including its shadow.
    Q_INVOKABLE QRegion apply(QQuickItem *pane, qreal radius)
    {
        if (!pane || !pane->window() || !pane->window()->isVisible())
            return {};
        const QRectF box = pane->mapRectToScene(pane->boundingRect()).adjusted(1, 1, -1, -1);
        if (box.isEmpty())
            return {};
        QPainterPath path;
        const qreal r = qMax(0.0, radius - 1);
        path.addRoundedRect(box, r, r);
        const QRegion region(path.toFillPolygon().toPolygon());
        if (!region.isEmpty()) {
            KWindowEffects::enableBlurBehind(pane->window(), true, region);
            pane->window()->update();
        }
        return region;
    }
};

class LauncherPlugin final : public QQmlExtensionPlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QQmlExtensionInterface_iid)
public:
    void registerTypes(const char *uri) override
    {
        qmlRegisterType<LauncherBlur>(uri, 1, 0, "LauncherBlur");
        qmlRegisterType<PackageRemoval>(uri, 1, 0, "PackageRemoval");
    }
};

#include "launcherblur.moc"
#include "packageremoval.moc"
