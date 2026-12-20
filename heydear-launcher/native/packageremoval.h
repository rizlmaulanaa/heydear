// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <QAbstractItemModel>
#include <QFileInfo>
#include <QProcess>
#include <QRegularExpression>
#include <QSettings>
#include <QStandardPaths>
#include <QTimer>
#include <QUrl>

// One instance per confirmation. Resolve the owner of the actual desktop
// entry, never an executable guessed from its display name or Exec field.
class PackageRemoval : public QObject
{
    Q_OBJECT
    QStringList command;
    bool started = false;

public:
    Q_INVOKABLE void inspect(QAbstractItemModel *model, int row)
    {
        if (started)
            return;
        started = true;
        if (!model || !QFileInfo("/usr/bin/konsole").isExecutable())
            return unavailable();
        const auto index = model->index(row, 0);
        const auto roles = model->roleNames();
        if (!index.isValid() || !roles.values().contains("url") || !roles.values().contains("favoriteId"))
            return unavailable();
        const QFileInfo file(index.data(roles.key("url")).toUrl().toLocalFile());
        if (!file.isFile() || file.suffix() != "desktop"
            || index.data(roles.key("favoriteId")).toString() != "applications:" + file.fileName())
            return unavailable();

        const auto userData = QStandardPaths::writableLocation(QStandardPaths::GenericDataLocation);
        // Kicker may return the resolved export target instead of the .desktop symlink.
        const auto exportedBy = [&file](const QString &root) {
            const QFileInfo exported(root + "/flatpak/exports/share/applications/" + file.fileName());
            return exported.exists() && exported.canonicalFilePath() == file.canonicalFilePath();
        };
        const bool user = exportedBy(userData);
        if (user || exportedBy("/var/lib")) {
            QSettings entry(file.filePath(), QSettings::IniFormat);
            const auto id = entry.value("Desktop Entry/X-Flatpak").toString();
            static const QRegularExpression validId(R"(^[a-zA-Z0-9_][a-zA-Z0-9_.-]+$)");
            if (!validId.match(id).hasMatch() || id != file.completeBaseName()
                || !QFileInfo("/usr/bin/flatpak").isExecutable())
                return unavailable();
            command = {"/usr/bin/flatpak", "uninstall", user ? "--user" : "--system", "--app", id};
            Q_EMIT resolved(user ? "user" : "system", id);
            return;
        }

        if (file.path() != "/usr/share/applications" || file.isSymLink()
            || !QFileInfo("/usr/bin/pacman").isExecutable() || !QFileInfo("/usr/bin/sudo").isExecutable())
            return unavailable();

        auto *query = new QProcess(this);
        connect(query, &QProcess::errorOccurred, this, [this](QProcess::ProcessError error) {
            if (error == QProcess::FailedToStart)
                unavailable();
        });
        connect(query, &QProcess::finished, this, [this, query](int code, QProcess::ExitStatus status) {
            const auto package = QString::fromUtf8(query->readAllStandardOutput()).trimmed();
            static const QRegularExpression validName(R"(^[a-zA-Z0-9_+][a-zA-Z0-9@._+-]*$)");
            if (code || status != QProcess::NormalExit || !validName.match(package).hasMatch())
                return unavailable();
            command = {"/usr/bin/sudo", "/usr/bin/pacman", "-R", "--", package};
            Q_EMIT resolved("pacman", package);
        });
        QTimer::singleShot(5000, query, [query] {
            if (query->state() != QProcess::NotRunning)
                query->kill();
        });
        query->start("/usr/bin/pacman", {"-Qqo", "--", file.filePath()});
    }

    // The package manager presents its own transaction and confirmation.
    // No shell, automatic yes, recursive removal or user-data deletion.
    Q_INVOKABLE bool continueInTerminal()
    {
        if (command.isEmpty())
            return false;
        const auto args = QStringList{"--hold", "-e"} + command;
        command.clear();
        return QProcess::startDetached("/usr/bin/konsole", args);
    }

Q_SIGNALS:
    void resolved(const QString &backend, const QString &package);
    void unavailable();
};
