# Android Emulators — KDE System Tray

A tiny system-tray utility to **launch and close all Android emulators** from a
right-click menu. No windowed UI — just a tray icon.

Built for **KDE Plasma 6 (Wayland)** using the system GTK3 + AppIndicator
(StatusNotifierItem) stack. No `pip` / third-party Python packages required.

![Tray menu preview](preview.png)

## Features

- **Launch all** — starts every AVD that isn't already running.
- **Close all** — kills every running emulator.
- Each AVD listed inline — launch/stop individually; `●` = running, `○` = stopped.
- **Running: N** header — live count, auto-refreshed every few seconds.
- **Run on startup** — a checkbox toggle that enables/disables launching the
  tray app automatically on login.
- Desktop notifications only on errors.

## Requirements

- KDE Plasma (or any desktop with a StatusNotifierItem tray).
- Python 3 with PyGObject and an AppIndicator (`AyatanaAppIndicator3` preferred,
  legacy `AppIndicator3` also works).
  - Fedora: `sudo dnf install python3-gobject libayatana-appindicator-gtk3`
- Android SDK with `emulator` and `adb`. The app auto-detects them from
  `$ANDROID_HOME` / `$ANDROID_SDK_ROOT` / `~/Android/Sdk`, and `adb` from `PATH`.

## Run

```bash
python3 emulator_tray.py
```

A phone icon appears in the system tray — right-click it for the menu.

## Install (app launcher + autostart)

```bash
./install.sh
```

This registers the app in your application menu and enables autostart on login.

You can also toggle autostart at any time from the tray menu (**Run on startup**)
— no need to re-run the installer.

## Uninstall

1. **Quit the app** — right-click the tray icon → **Quit** (or `pkill -f emulator_tray.py`).
2. **Disable autostart** — either untick **Run on startup** before quitting, or:
   ```bash
   rm -f ~/.config/autostart/emulator-tray.desktop
   ```
3. **Remove the app-menu launcher**:
   ```bash
   rm -f ~/.local/share/applications/emulator-tray.desktop
   ```
4. **Remove the project files** (optional):
   ```bash
   rm -rf ~/projects/kde-android-emulators
   ```

Nothing is installed system-wide and no packages are added, so those files are
all there is to remove.

## Notes

- Emulators are launched **detached**, so quitting the tray app does not close
  running emulators.
- The per-AVD running status uses `adb -s <serial> emu avd name` to map running
  devices back to AVD names (best-effort).
