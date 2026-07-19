#!/usr/bin/env bash
# Install the Android Emulators tray app: register it as an app launcher and
# enable autostart on login. Idempotent — safe to re-run.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(command -v python3)"
APP="${SCRIPT_DIR}/emulator_tray.py"

AUTOSTART_DIR="${HOME}/.config/autostart"
APPS_DIR="${HOME}/.local/share/applications"
DESKTOP_NAME="emulator-tray.desktop"

mkdir -p "${AUTOSTART_DIR}" "${APPS_DIR}"

# Generate a .desktop with absolute paths resolved for THIS machine.
gen_desktop() {
  cat <<EOF
[Desktop Entry]
Type=Application
Name=Android Emulators Tray
Comment=Launch/close all Android emulators from the system tray
Exec=${PY} ${APP}
Icon=phone
Terminal=false
Categories=Development;
X-GNOME-Autostart-enabled=true
EOF
}

gen_desktop > "${AUTOSTART_DIR}/${DESKTOP_NAME}"
gen_desktop > "${APPS_DIR}/${DESKTOP_NAME}"
chmod +x "${APP}"

echo "Installed:"
echo "  autostart : ${AUTOSTART_DIR}/${DESKTOP_NAME}"
echo "  launcher  : ${APPS_DIR}/${DESKTOP_NAME}"
echo

# Start the tray app now (detached) so it survives this shell. Skip if it is
# already running to avoid a duplicate tray icon.
if pgrep -f "emulator_tray.py" >/dev/null 2>&1; then
  echo "Already running — leaving the existing instance in place."
else
  setsid "${PY}" "${APP}" >/dev/null 2>&1 < /dev/null &
  disown 2>/dev/null || true
  echo "Started — look for the phone icon in your system tray."
fi

echo
echo "To uninstall:"
echo "  pkill -f emulator_tray.py"
echo "  rm -f ${AUTOSTART_DIR}/${DESKTOP_NAME} ${APPS_DIR}/${DESKTOP_NAME}"
