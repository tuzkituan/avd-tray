#!/usr/bin/env bash
# avd-tray uninstaller. Stops the app and removes everything it installed.
# One-liner: curl -fsSL <raw>/uninstall.sh | bash
set -euo pipefail

APP_DIR="${HOME}/.local/share/avd-tray"
APP="${APP_DIR}/emulator_tray.py"

# Stop any running instance (new install path and legacy repo-based one).
pkill -f "${APP}" 2>/dev/null || true
pkill -f "emulator_tray.py" 2>/dev/null || true

# Remove autostart + launcher entries (current and pre-rename names).
rm -f "${HOME}/.config/autostart/avd-tray.desktop" \
      "${HOME}/.local/share/applications/avd-tray.desktop" \
      "${HOME}/.config/autostart/emulator-tray.desktop" \
      "${HOME}/.local/share/applications/emulator-tray.desktop"

# Remove the installed app.
rm -rf "${APP_DIR}"

echo "avd-tray uninstalled. (This does not touch your emulators, AVDs, or the SDK.)"
