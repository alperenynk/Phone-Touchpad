#!/usr/bin/env python3
"""Starts server.py automatically when you log in.

Install:  python install_autostart.py
Remove:   python install_autostart.py --remove
"""
import os
import platform
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(HERE, "server.py")
REMOVE = "--remove" in sys.argv
SYSTEM = platform.system()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def remove_file(path):
    if os.path.exists(path):
        os.remove(path)
        print("Removed:", path)
    else:
        print("Nothing to remove:", path)


def windows():
    startup = os.path.join(
        os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\Startup"
    )
    target = os.path.join(startup, "TouchpadSunucu.vbs")
    if REMOVE:
        return remove_file(target)
    py = sys.executable
    pyw = os.path.join(os.path.dirname(py), "pythonw.exe")  # does not open a console window
    if os.path.exists(pyw):
        py = pyw
    write(target, f'CreateObject("Wscript.Shell").Run """{py}"" ""{SERVER}""", 0, False\n')
    print("Installed:", target)
    subprocess.Popen([py, SERVER], creationflags=0x00000008 | 0x00000200)  # also start it right now


def mac():
    plist = os.path.expanduser("~/Library/LaunchAgents/com.touchpad.sunucu.plist")
    if REMOVE:
        subprocess.run(["launchctl", "unload", plist], check=False)
        return remove_file(plist)
    write(plist, f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.touchpad.sunucu</string>
  <key>ProgramArguments</key><array>
    <string>{sys.executable}</string><string>{SERVER}</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>{HERE}/server.log</string>
  <key>StandardErrorPath</key><string>{HERE}/server.log</string>
</dict></plist>
""")
    subprocess.run(["launchctl", "unload", plist], check=False, stderr=subprocess.DEVNULL)
    subprocess.run(["launchctl", "load", "-w", plist], check=False)
    print("Installed:", plist)
    print("macOS may ask for Accessibility permission on first run:")
    print("System Settings > Privacy & Security > Accessibility > enable Python.")


def linux():
    # Starts with the graphical session (needs DISPLAY, so autostart instead of systemd)
    target = os.path.expanduser("~/.config/autostart/touchpad-sunucu.desktop")
    if REMOVE:
        return remove_file(target)
    write(target, f"""[Desktop Entry]
Type=Application
Name=Touchpad Server
Exec={sys.executable} {SERVER}
Path={HERE}
Terminal=false
X-GNOME-Autostart-enabled=true
""")
    print("Installed:", target)
    subprocess.Popen([sys.executable, SERVER], stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)


{"Windows": windows, "Darwin": mac, "Linux": linux}.get(
    SYSTEM, lambda: print("Unsupported system:", SYSTEM)
)()

if not REMOVE:
    print("\nDone. Your phone address is in: " + os.path.join(HERE, "address.txt"))
