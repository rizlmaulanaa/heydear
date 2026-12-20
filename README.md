# HeyDEar

A modular control center for KDE Plasma 6. Give your existing panels a floating glass look, open the same launcher from either panel, or just change the dock. Install each module separately and switch it off whenever you want to return to the Plasma layout.

![HeyDEar Control Center on CachyOS with Top Bar, Launcher and Dock active](control-center/docs/heydear.png)

[**Bahasa Indonesia**](README.id.md) · [Installation](#installation) · [Settings](#settings) · [Troubleshooting](#troubleshooting)

## Features

- **[Top Bar](heydear-topbar/README.md)** groups workspaces, the clock and the system tray into three islands on one panel. The clock stays centered as the tray changes width. Scroll through desktops or use KDE shortcuts. The three visible numbers follow the active desktop.
- **[Launcher](heydear-launcher/README.md)** searches apps, files and commands. Browse by category, manage favorites and pin apps to the dock. Open it from the dock grid or the Top Bar logo. Shift-click either button to open KDE Kickoff.
- **[Dock](heydear-dock/README.md)** adds a rounded background and running-window indicators to the existing Icons-only Task Manager. KDE keeps your pinned apps, their order and the panel's visibility settings.
- **Control Center** puts installation, updates, backups and on/off switches in one place. Choose English or Bahasa Indonesia from the sidebar.

| Top Bar settings in Bahasa Indonesia | Launcher application menu |
| --- | --- |
| [![Separate opacity controls for the islands, calendar and tray](control-center/docs/settings-id.png)](control-center/docs/settings-id.png) | [![Firefox menu with favorite, pin and uninstall actions](heydear-launcher/docs/context.png)](heydear-launcher/docs/context.png) |

## Requirements

HeyDEar currently targets **CachyOS with KDE Plasma 6.8.x on Wayland**. The installers check package versions with `pacman` and use some private Plasma APIs. Other Plasma versions and Linux distributions are unverified.

Set up only the panel needed by the module you want. HeyDEar uses existing panels and leaves the global theme and wallpaper in place.

| Module | Existing KDE panel |
| --- | --- |
| Top Bar | One full-width, non-floating top panel set to **Always Visible**, with one Application Launcher (Kickoff), Digital Clock and System Tray. A spacer, Weather and NetSpeed are supported. |
| Launcher | One bottom panel with Kickoff and Icons-only Task Manager. The Dock module is optional. |
| Dock | One bottom panel with one Kickoff and one Icons-only Task Manager. Remove any Panel Colorizer widget from this panel before installing Dock. |

## Installation

On an existing CachyOS Plasma desktop, install the build tools and runtime dependencies.

```sh
sudo pacman -S --needed git base-devel python pyside6 qt6-base qt6-declarative qt6-tools qt6-svg \
  kpackage kwindowsystem kconfig kcoreaddons kirigami kcmutils libplasma krunner plasma-nm plasma-pa
```

Run the following as your desktop user. Top Bar and Launcher compile their Qt helpers locally. You can also run the build scripts again after switching to a fresh checkout.

```sh
git clone https://github.com/rizlmaulanaa/heydear.git
cd heydear
./heydear-topbar/scripts/build-popup.sh
./heydear-launcher/scripts/build-blur.sh
./heydear
```

1. Exit Plasma Edit Mode. Open a module in the sidebar and select **Check setup** to see which panel it will use.
2. Return to **Overview** and choose **Install** for that module. Review the proposed changes, then confirm. The installer backs up the panel configuration before changing it.
3. Choose **Settings** or **Preview** to try the result. Repeat for any other modules you want.

To add **HeyDEar Control Center** to the KDE application menu, run `python3 -B control-center/menu.py install`. Keep the checkout in place. The shortcut and module installers use files in this directory.

For a smaller setup, keep `heydear`, `control-center/` and only the module directories you need. Skip build commands for omitted modules. Dock needs no native build. See the [modular setup guide](control-center/docs/architecture.md).

## Settings

Open **Top Bar → Settings** to adjust opacity and blur for the workspace, clock and tray together or separately. If the calendar or network menu is hard to read over a light window, raise **Popup opacity** without darkening the bar. Right-click the clock for a quick preview. Click outside or press Esc to discard changes.

Open **Dock → Settings** to change the corner radius, opacity, accent and window indicators. [View the Dock editor](control-center/docs/settings-en.png).

In **Launcher**, right-click an app or press **Shift+F10** to open its menu. **Uninstall…** here refers to the selected application. Review the package before continuing in Konsole. Use the module details in Control Center to remove HeyDEar components.

| Control | Action |
| --- | --- |
| **On / Off** | Switch a module on or off and keep its settings. |
| **Refresh** or **F5** | Read the current Plasma session again. |
| **Alt+Left** | Leave the settings editor or return to Overview. |
| **Back up** | Save the panel configuration and show the backup location. |
| **Overview → Reload Plasma…** | Open a confirmation prompt in Konsole. After confirmation, back up the panels and restart Plasma Shell. Apps stay open while the panels briefly disappear. |

## Updates

```sh
git pull --ff-only
./heydear
```

Select **Update** for each module with a newer package. Once all updates finish, use **Overview → Reload Plasma…** once or wait until your next login. Changes to Control Center itself take effect when you reopen it.

Upgrading from HeyrmOS? Follow the [migration and recovery guide](control-center/docs/migration.md) before installing. The existing KDE widget IDs preserve panel associations and favorites.

## Troubleshooting

- **Saved configuration** means Control Center can only read settings from disk. Open it inside your Plasma session, exit Edit Mode and press **F5**.
- **Check setup** reports missing dependencies or incompatible panels. If several panels share the same edge, check the layout before applying changes.
- **Reload Plasma…** needs Konsole, a live session and at least one active module. Signing out and back in also loads updated widgets.
- KWin controls blur strength. The optional Panel Colorizer QML module supplies blur masks where available. You can still adjust opacity without it.

Language preferences live in `~/.config/heydear.ini`. Module preferences and backups are under `~/.local/state/heydear/`. Both locations follow XDG overrides. Keep backups private because they can contain desktop settings and local paths.

## Tests

Run from the project root with Node.js, Qt development tools and PySide6 installed.

```sh
./heydear-topbar/tests/run.sh
./heydear-launcher/tests/run.sh
./heydear-dock/tests/run.sh
python3 -B control-center/tests/cycle.py
python3 -B control-center/tests/modular.py
python3 -B control-center/tests/launcher_panels.py
```

These tests exercise QML, real KPackage installations in temporary directories, simulated panels, settings persistence and rollback. Check blur, popup placement and panel behavior in a live Wayland session as well.

## Uninstall

Open a module's details, choose **Manage module → Uninstall** and review the changes. Top Bar uses the original panel backup. Launcher and Dock detach their widgets from the bottom panel. Control Center can restore saved appearance settings on reinstallation.

After removing the modules you no longer need, run `python3 -B control-center/menu.py remove` to remove the menu shortcut. Keep your backups until you have verified the restored layout. See [Top Bar recovery](heydear-topbar/docs/RECOVERY.md) for manual recovery steps.

## License

[GNU General Public License v3](LICENSE).
