#!/usr/bin/env python3
"""System-tray app to launch/close all Android emulators on KDE Plasma.

No windowed UI — just a tray icon with a right-click menu. Uses the system
GTK3 + AppIndicator (StatusNotifierItem) stack, which is the correct tray
approach for KDE/Wayland. No third-party Python packages required.
"""

import os
import re
import shutil
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib  # noqa: E402

# AppIndicator: prefer Ayatana (current), fall back to legacy AppIndicator3.
AppIndicator = None
for _name in ("AyatanaAppIndicator3", "AppIndicator3"):
    try:
        gi.require_version(_name, "0.1")
        AppIndicator = getattr(__import__("gi.repository", fromlist=[_name]), _name)
        break
    except (ValueError, ImportError):
        continue

if AppIndicator is None:
    sys.stderr.write(
        "Error: neither AyatanaAppIndicator3 nor AppIndicator3 is available.\n"
        "Install one, e.g. on Fedora: sudo dnf install libayatana-appindicator-gtk3\n"
    )
    sys.exit(1)


# --------------------------------------------------------------------------
# SDK discovery
# --------------------------------------------------------------------------
def _find_emulator():
    candidates = []
    for env in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        root = os.environ.get(env)
        if root:
            candidates.append(os.path.join(root, "emulator", "emulator"))
    home = os.path.expanduser("~")
    candidates.append(os.path.join(home, "Android", "Sdk", "emulator", "emulator"))
    candidates.append(os.path.join(home, "Android", "sdk", "emulator", "emulator"))
    for path in candidates:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return shutil.which("emulator")


def _find_adb():
    which = shutil.which("adb")
    if which:
        return which
    emu = _find_emulator()
    if emu:
        # <sdk>/emulator/emulator  ->  <sdk>/platform-tools/adb
        sdk = os.path.dirname(os.path.dirname(emu))
        cand = os.path.join(sdk, "platform-tools", "adb")
        if os.path.isfile(cand):
            return cand
    return None


EMULATOR = _find_emulator()
ADB = _find_adb()

# How often (seconds) to poll emulator state to keep the menu live.
REFRESH_SECONDS = 3


# --------------------------------------------------------------------------
# Core actions
# --------------------------------------------------------------------------
def _run(cmd, timeout=15):
    """Run a command, return (rc, stdout). Never raises."""
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            text=True,
        )
        return proc.returncode, proc.stdout or ""
    except Exception as exc:  # noqa: BLE001
        return 1, str(exc)


def list_avds():
    """Return the list of AVD names known to the emulator."""
    if not EMULATOR:
        return []
    rc, out = _run([EMULATOR, "-list-avds"])
    if rc != 0:
        return []
    return [line.strip() for line in out.splitlines() if line.strip()]


def running_serials():
    """Return serials of running emulators, e.g. ['emulator-5554']."""
    if not ADB:
        return []
    rc, out = _run([ADB, "devices"])
    if rc != 0:
        return []
    serials = []
    for line in out.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[0].startswith("emulator-"):
            serials.append(parts[0])
    return serials


def avd_of_serial(serial):
    """Best-effort map a running serial to its AVD name (or None)."""
    if not ADB:
        return None
    rc, out = _run([ADB, "-s", serial, "emu", "avd", "name"], timeout=5)
    if rc != 0:
        return None
    for line in out.splitlines():
        line = line.strip()
        if line and line != "OK":
            return line
    return None


def running_avd_names():
    """Set of AVD names currently running (best-effort)."""
    names = set()
    for serial in running_serials():
        name = avd_of_serial(serial)
        if name:
            names.add(name)
    return names


def launch_avd(name):
    """Start an emulator detached so it outlives this tray app."""
    if not EMULATOR:
        return False
    try:
        devnull = subprocess.DEVNULL
        subprocess.Popen(
            [EMULATOR, "-avd", name],
            stdout=devnull,
            stderr=devnull,
            stdin=devnull,
            start_new_session=True,
        )
        return True
    except Exception:  # noqa: BLE001
        return False


def close_serial(serial):
    if not ADB:
        return False
    rc, _ = _run([ADB, "-s", serial, "emu", "kill"], timeout=10)
    return rc == 0


# --------------------------------------------------------------------------
# Autostart (run on login) — managed via a .desktop file in ~/.config/autostart
# --------------------------------------------------------------------------
AUTOSTART_PATH = os.path.join(
    os.path.expanduser("~"), ".config", "autostart", "avd-tray.desktop"
)


def autostart_enabled():
    return os.path.isfile(AUTOSTART_PATH)


def _autostart_desktop_contents():
    py = sys.executable or "/usr/bin/python3"
    app = os.path.abspath(__file__)
    return (
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=AVD Tray\n"
        "Comment=Launch/close all Android emulators from the system tray\n"
        f"Exec={py} {app}\n"
        "Icon=phone\n"
        "Terminal=false\n"
        "Categories=Development;\n"
        "X-GNOME-Autostart-enabled=true\n"
    )


def set_autostart(enabled):
    """Enable/disable run-on-login. Returns True on success."""
    try:
        if enabled:
            os.makedirs(os.path.dirname(AUTOSTART_PATH), exist_ok=True)
            with open(AUTOSTART_PATH, "w") as fh:
                fh.write(_autostart_desktop_contents())
        elif os.path.isfile(AUTOSTART_PATH):
            os.remove(AUTOSTART_PATH)
        return True
    except OSError:
        return False


# Marker recording that we've applied the default-on-first-run behaviour, so a
# later "untick" is respected instead of being re-enabled on every launch.
_INIT_MARKER = os.path.join(
    os.path.expanduser("~"), ".config", "avd-tray", "initialized"
)


def apply_default_autostart():
    """On the very first run, enable run-on-startup by default."""
    if os.path.exists(_INIT_MARKER):
        return
    set_autostart(True)
    try:
        os.makedirs(os.path.dirname(_INIT_MARKER), exist_ok=True)
        open(_INIT_MARKER, "w").close()
    except OSError:
        pass


# --------------------------------------------------------------------------
# Notifications
# --------------------------------------------------------------------------
def notify(title, body=""):
    sender = shutil.which("notify-send")
    if not sender:
        return
    try:
        subprocess.Popen(
            [sender, "-a", "Android Emulators", "-i", "phone", title, body],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:  # noqa: BLE001
        pass


# --------------------------------------------------------------------------
# Tray app
# --------------------------------------------------------------------------
class EmulatorTray:
    ICON_NAMES = ["phone", "smartphone", "phone-symbolic", "computer"]

    def __init__(self):
        self.indicator = AppIndicator.Indicator.new(
            "android-emulators-tray",
            self._pick_icon(),
            AppIndicator.IndicatorCategory.APPLICATION_STATUS,
        )
        self.indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)
        self.indicator.set_title("Android Emulators")

        self.menu = Gtk.Menu()
        self.indicator.set_menu(self.menu)

        # With AppIndicator the menu is exported to the panel over DBus, so the
        # GTK "show" signal never fires — we can't refresh on open. Instead poll
        # the emulator state and rebuild only when it actually changes.
        self._last_sig = None
        self.rebuild_menu()
        GLib.timeout_add_seconds(REFRESH_SECONDS, self._poll)

    def _poll(self):
        sig = self._state_signature()
        if sig != self._last_sig:
            self.rebuild_menu()
        return True  # keep the timer running

    @staticmethod
    def _state_signature():
        return (tuple(list_avds()), tuple(sorted(running_avd_names())),
                len(running_serials()))

    def _pick_icon(self):
        theme = Gtk.IconTheme.get_default()
        for name in self.ICON_NAMES:
            if theme.has_icon(name):
                return name
        return "application-x-executable"

    # -- menu construction --------------------------------------------------
    def rebuild_menu(self):
        for child in self.menu.get_children():
            self.menu.remove(child)

        if not EMULATOR:
            self._add_label("emulator not found — check Android SDK")
            self._add_separator()
            self._add_item("Quit", self.on_quit)
            self.menu.show_all()
            return

        avds = list_avds()
        running = running_avd_names()
        running_count = len(running_serials())
        self._last_sig = (tuple(avds), tuple(sorted(running)), running_count)

        header = self._add_label(f"Running: {running_count}")
        header.set_sensitive(False)
        self._add_separator()

        launch_all = self._add_item("Launch all", self.on_launch_all)
        close_all = self._add_item("Close all", self.on_close_all)
        # Disable actions that would be no-ops.
        stopped = [a for a in avds if a not in running]
        launch_all.set_sensitive(bool(stopped))
        close_all.set_sensitive(running_count > 0)

        self._add_separator()

        # Per-AVD items listed directly in the main menu. GTK makes the menu
        # scrollable automatically when it exceeds the screen height.
        if avds:
            for name in avds:
                is_running = name in running
                dot = "●" if is_running else "○"  # ● / ○
                item = Gtk.MenuItem(label=f"{dot}  {name}")
                item.connect("activate", self.on_toggle_avd, name, is_running)
                self.menu.append(item)
        else:
            empty = Gtk.MenuItem(label="(no AVDs found)")
            empty.set_sensitive(False)
            self.menu.append(empty)

        self._add_separator()

        # Run-on-startup toggle. Set state BEFORE connecting so the initial
        # set_active() doesn't trigger our handler and rewrite the file.
        startup = Gtk.CheckMenuItem(label="Run on startup")
        startup.set_active(autostart_enabled())
        startup.connect("toggled", self.on_toggle_autostart)
        self.menu.append(startup)

        self._add_item("Quit", self.on_quit)

        self.menu.show_all()

    def _add_item(self, label, callback):
        item = Gtk.MenuItem(label=label)
        item.connect("activate", callback)
        self.menu.append(item)
        return item

    def _add_label(self, text):
        item = Gtk.MenuItem(label=text)
        self.menu.append(item)
        return item

    def _add_separator(self):
        self.menu.append(Gtk.SeparatorMenuItem())

    # -- actions ------------------------------------------------------------
    def on_launch_all(self, _widget):
        running = running_avd_names()
        failed = [name for name in list_avds()
                  if name not in running and not launch_avd(name)]
        if failed:
            notify("Launch failed", "Could not launch: " + ", ".join(failed))

    def on_close_all(self, _widget):
        failed = [serial for serial in running_serials()
                  if not close_serial(serial)]
        if failed:
            notify("Close failed", "Could not stop: " + ", ".join(failed))

    def on_toggle_avd(self, _widget, name, is_running):
        if is_running:
            # Find the serial for this AVD and kill it.
            serials = [s for s in running_serials() if avd_of_serial(s) == name]
            if serials and not all(close_serial(s) for s in serials):
                notify("Close failed", f"Could not stop {name}.")
        else:
            if not launch_avd(name):
                notify("Launch failed", f"Could not launch {name}.")

    def on_toggle_autostart(self, widget):
        wanted = widget.get_active()
        if not set_autostart(wanted):
            notify("Startup", "Could not update run-on-startup setting.")
            # Revert the checkbox to reflect the real state.
            widget.handler_block_by_func(self.on_toggle_autostart)
            widget.set_active(autostart_enabled())
            widget.handler_unblock_by_func(self.on_toggle_autostart)

    def on_quit(self, _widget):
        Gtk.main_quit()


def main():
    if not EMULATOR:
        notify("Android Emulators Tray", "Emulator binary not found. Check your Android SDK.")
    apply_default_autostart()  # run-on-startup is on by default (first run only)
    EmulatorTray()
    # Ctrl-C friendly.
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, 2, Gtk.main_quit)  # SIGINT
    Gtk.main()


if __name__ == "__main__":
    main()
