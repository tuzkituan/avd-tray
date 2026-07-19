# avd-tray — Android Emulators System Tray

A tiny Linux system-tray utility to **launch and close all Android emulators**
from a right-click menu. No windowed UI — just a tray icon.

Works on any desktop with a StatusNotifierItem tray (KDE Plasma, and GNOME with
one extension — see below). Uses the system GTK3 + AppIndicator stack, so no
`pip` or third-party Python packages are required.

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

- A Linux desktop with a system tray that supports StatusNotifierItem
  (KDE Plasma works out of the box; GNOME needs an extension — see
  [Desktop support](#desktop-support)).
- Python 3 with PyGObject and an AppIndicator (`AyatanaAppIndicator3` preferred,
  legacy `AppIndicator3` also works):
  - Fedora: `sudo dnf install python3-gobject libayatana-appindicator-gtk3`
  - Ubuntu / Debian: `sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1`
  - Arch: `sudo pacman -S python-gobject libayatana-appindicator`
- Android SDK with `emulator` and `adb`. The app auto-detects them from
  `$ANDROID_HOME` / `$ANDROID_SDK_ROOT` / `~/Android/Sdk`, and `adb` from `PATH`.

## Run

```bash
python3 emulator_tray.py
```

A phone icon appears in the system tray — right-click it for the menu.

## Desktop support

The app is desktop-agnostic; what differs is whether the desktop shows an
AppIndicator/StatusNotifierItem tray icon.

- **KDE Plasma** — supported natively. Nothing extra to do.
- **GNOME** — stock GNOME Shell has no system tray and does not natively support
  AppIndicator, so the app runs but its icon is invisible. Enable it once:
  1. Install the AppIndicator extension:
     ```bash
     # Fedora
     sudo dnf install gnome-shell-extension-appindicator
     # Ubuntu / Debian
     sudo apt install gnome-shell-extension-appindicator
     ```
  2. Enable **"AppIndicator and KStatusNotifierItem Support"** in the Extensions app.
  3. Log out and back in.
- **Other desktops** (XFCE, Cinnamon, MATE, Budgie, …) — work as long as their
  panel has a StatusNotifierItem/legacy-tray applet enabled.

Everything else — autostart, notifications, the scrollable menu — follows
freedesktop standards and needs no per-desktop setup.

## Install (one command)

No zip, no clone needed — this downloads the app, registers an app-menu launcher,
enables autostart on login, and starts it right away:

```bash
curl -fsSL https://raw.githubusercontent.com/tuzkituan/avd-tray/main/install.sh | bash
```

The app installs to `~/.local/share/avd-tray/`. Re-running the command updates it
in place. You can toggle autostart any time from the tray menu (**Run on startup**).

> If you've cloned the repo, `./install.sh` does the same thing using the local files.

## Uninstall (one command)

Stops the app and removes everything it installed (your emulators, AVDs, and the
SDK are left untouched):

```bash
curl -fsSL https://raw.githubusercontent.com/tuzkituan/avd-tray/main/uninstall.sh | bash
```

Nothing is installed system-wide and no packages are added.

## Notes

- Emulators are launched **detached**, so quitting the tray app does not close
  running emulators.
- The per-AVD running status uses `adb -s <serial> emu avd name` to map running
  devices back to AVD names (best-effort).
