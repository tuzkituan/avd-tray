# avd-tray

Launch and close all your Android emulators from a Linux system tray. No window — just a tray icon and a right-click menu.

![Tray menu preview](preview.png)

## Features

- **Launch all** / **Close all** emulators
- Per-AVD toggle inline (`●` running, `○` stopped)
- Live running count, refreshed every few seconds
- **Run on startup** toggle (on by default)
- Error notifications only

## Requirements

- A Linux tray that supports StatusNotifierItem (KDE works out of the box; GNOME needs an extension — see below)
- Python 3 + PyGObject + AppIndicator:
  - Fedora: `sudo dnf install python3-gobject libayatana-appindicator-gtk3`
  - Ubuntu/Debian: `sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1`
  - Arch: `sudo pacman -S python-gobject libayatana-appindicator`
- Android SDK. `emulator` and `adb` are auto-detected from `$ANDROID_HOME` / `$ANDROID_SDK_ROOT` / `~/Android/Sdk` and `PATH`.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/tuzkituan/avd-tray/main/install.sh | bash
```

Installs to `~/.local/share/avd-tray/` and starts the tray. Re-run to update. Cloned the repo? `./install.sh` does the same.

## Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/tuzkituan/avd-tray/main/uninstall.sh | bash
```

Removes the app and its autostart entry. Your emulators, AVDs and SDK are untouched.

## GNOME

GNOME has no tray by default. Install the extension once:

```bash
sudo dnf install gnome-shell-extension-appindicator   # Fedora
sudo apt install gnome-shell-extension-appindicator   # Ubuntu/Debian
```

Enable **AppIndicator and KStatusNotifierItem Support** in the Extensions app, then log out and back in.

## Notes

- Emulators run detached, so quitting the tray leaves them running.
- Running AVDs are matched via `adb -s <serial> emu avd name`.
