#!/usr/bin/env bash
# avd-tray installer. Works two ways:
#   • locally:   ./install.sh        (uses the emulator_tray.py sitting next to it)
#   • one-liner: curl -fsSL <raw>/install.sh | bash   (downloads what it needs)
# Idempotent — safe to re-run.
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/tuzkituan/avd-tray/main"
APP_DIR="${HOME}/.local/share/avd-tray"
APP="${APP_DIR}/emulator_tray.py"
PY="$(command -v python3 || true)"
AUTOSTART="${HOME}/.config/autostart/avd-tray.desktop"
LAUNCHER="${HOME}/.local/share/applications/avd-tray.desktop"

[ -n "${PY}" ] || { echo "python3 not found on PATH." >&2; exit 1; }

mkdir -p "${APP_DIR}" "$(dirname "${AUTOSTART}")" "$(dirname "${LAUNCHER}")"

# Obtain emulator_tray.py: prefer a copy next to this script (local checkout),
# otherwise download it from the repo (curl | bash install).
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" 2>/dev/null && pwd || true)"
if [ -n "${SRC_DIR}" ] && [ -f "${SRC_DIR}/emulator_tray.py" ]; then
  cp "${SRC_DIR}/emulator_tray.py" "${APP}"
else
  curl -fsSL "${REPO_RAW}/emulator_tray.py" -o "${APP}"
fi
chmod +x "${APP}"

# Generate the .desktop entries (app launcher + autostart) pointing at APP.
gen_desktop() {
  cat <<EOF
[Desktop Entry]
Type=Application
Name=AVD Tray
Comment=Launch/close all Android emulators from the system tray
Exec=${PY} ${APP}
Icon=phone
Terminal=false
Categories=Development;
X-GNOME-Autostart-enabled=true
EOF
}
gen_desktop > "${AUTOSTART}"
gen_desktop > "${LAUNCHER}"

# Drop entries from the pre-rename version so login doesn't start two icons.
rm -f "${HOME}/.config/autostart/emulator-tray.desktop" \
      "${HOME}/.local/share/applications/emulator-tray.desktop"

# Start it now (detached) unless it's already running.
if pgrep -f "${APP}" >/dev/null 2>&1; then
  echo "avd-tray is already running — left in place."
else
  setsid "${PY}" "${APP}" >/dev/null 2>&1 < /dev/null &
  disown 2>/dev/null || true
  echo "avd-tray installed and started — look for the phone icon in your system tray."
fi

echo "Installed to : ${APP}"
echo "Uninstall    : curl -fsSL ${REPO_RAW}/uninstall.sh | bash"
