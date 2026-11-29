# 🖱️ Pocket Touchpad

**Turn your phone into a touchpad and media remote for your computer, with no app to install and no pairing.**
A tiny Python server runs on your computer, and your phone's browser becomes the controller over your local Wi-Fi.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![aiohttp](https://img.shields.io/badge/aiohttp-WebSocket-2C5BB4?logo=aiohttp&logoColor=white)
![pynput](https://img.shields.io/badge/pynput-input%20control-4B8BBE)
![Platforms](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux%20(X11)-supported-lightgrey)
![No build step](https://img.shields.io/badge/Frontend-plain%20HTML%2FCSS%2FJS-F7DF1E?logo=javascript&logoColor=black)

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/home.png" width="240" alt="Touchpad and control grid"><br><sub><b>Touchpad + 3×3 controls</b></sub></td>
    <td align="center"><img src="docs/screenshots/active.png" width="240" alt="Active touch and animated volume icon"><br><sub><b>Touch feedback + animated icons</b></sub></td>
  </tr>
</table>

> Built for lying in bed and watching videos on a PC without a wireless mouse, and to stop re-pairing every time.

## ✨ Features

- **Touchpad**: smooth cursor movement with pointer acceleration and a sensitivity slider (remembered on your phone)
- **Gestures**: tap to left-click, two-finger tap to right-click, two-finger drag to scroll, double-tap and drag to click-and-drag
- **3×3 control grid**: left / middle / right click, seek back / forward, play / pause, volume down / mute / volume up
- **Hold to repeat**: hold the seek and volume buttons to keep sending the key
- **Animated icons**: volume waves pulse, arrows nudge, the mute cross wiggles, the pressed mouse button lights up
- **No pairing**: a secret token is generated on first run and stored locally, so one bookmark works forever
- **Auto-start**: one command to launch the server when you log in (Windows, macOS, Linux)
- **Comfort details**: automatic reconnect, screen wake lock, haptic feedback on Android, phone safe-area support

## 🧱 Tech stack

| Part | Tools |
| --- | --- |
| Phone (controller) | Plain HTML, CSS and JavaScript, Touch Events, WebSocket, Vibration API, Screen Wake Lock API |
| Computer (server) | Python 3.9+, [aiohttp](https://docs.aiohttp.org/) (HTTP + WebSocket), [pynput](https://pynput.readthedocs.io/) (mouse and keyboard) |

## 🏗️ Architecture

```mermaid
flowchart LR
    Phone["📱 Phone browser<br/>(touchpad UI)"] -- "WebSocket · JSON · token" --> Server["⚙️ server.py<br/>(aiohttp)"]
    Server -- "pynput" --> OS["🖥️ Mouse and keyboard events"]
    Server -- "serves index.html" --> Phone
```

- The server serves `index.html` and a single WebSocket endpoint on port `8765`.
- Touch gestures are turned into small JSON messages on the phone. The server replays them as real mouse and keyboard input.
- Movement is batched once per animation frame, and fractional pixels are accumulated on the server so slow movement stays smooth.

## 🚀 Getting started

You need Python 3.9+ on the computer, and the phone and computer on the **same Wi-Fi network**.

```bash
pip install aiohttp pynput
python server.py
```

The server prints an address like this and also saves it to `address.txt`:

```
http://192.168.0.5:8765/?k=YOUR_SECRET_TOKEN
```

Open it on your phone and **bookmark it** (or add it to the home screen). That is the whole setup.

### Start automatically at login

```bash
python install_autostart.py            # install
python install_autostart.py --remove   # uninstall
```

| OS | How it starts |
| --- | --- |
| Windows | A hidden launcher in the Startup folder (no console window) |
| macOS | A LaunchAgent. Grant **Accessibility** permission to Python on first run |
| Linux | An autostart entry for the graphical session (needs X11) |

Stop any server you started by hand first, otherwise the port will be in use.

### Keep the address from changing

The bookmark uses your computer's local IP. If your router hands out a new IP after a restart, the bookmark breaks. Give the computer a fixed address:

1. **Router reservation** (best): bind the computer's MAC address to a fixed IP in the router's DHCP settings.
2. **Static IP in the OS**: choose an address *outside* the router's DHCP pool (for example `192.168.0.5` when the pool starts at `.10`), and set the subnet prefix `24` and the router as gateway.

`address.txt` also contains a second, hostname-based address (`computername.local`) that survives IP changes on devices that support mDNS.

## 🎮 Controls

| Input | Action |
| --- | --- |
| One-finger drag | Move the cursor |
| Tap | Left click |
| Two-finger tap | Right click |
| Two-finger drag | Scroll (natural direction) |
| Double-tap, then drag | Click and drag |
| **Left / Middle / Right** | Mouse buttons |
| **Back 5s / Forward 5s** | `←` / `→` arrow keys (5 seconds in YouTube, depends on the player elsewhere) |
| **Play / Pause** | Media play/pause key |
| **Volume down / Mute / Volume up** | System media volume keys |

## 🔌 Protocol

One WebSocket at `/ws?k=<token>`. Every message is a JSON object with a type field `t`:

| `t` | Fields | Effect |
| --- | --- | --- |
| `move` | `dx`, `dy` | Move the cursor by a relative amount |
| `scroll` | `dy` | Scroll vertically |
| `click` | `b`: `left` \| `middle` \| `right` | Click a mouse button |
| `down` / `up` | none | Press / release the left button (drag) |
| `key` | `k`: `left`, `right`, `space`, `play_pause`, `vol_up`, `vol_down`, `mute`, … | Press and release a key |

To add a key, add it to the `KEYS` map in `server.py` and a button in `index.html`.

## 🗂️ Project structure

```
pocket-touchpad/
├── server.py              # aiohttp server: auth, WebSocket, mouse/keyboard control
├── index.html             # the phone UI (touchpad, grid, animated icons)
├── install_autostart.py   # start-at-login installer for Windows / macOS / Linux
├── docs/screenshots/      # README images
├── token.txt              # generated on first run (secret, do not commit)
├── address.txt            # generated on every start: the URL to open on your phone
└── server.log             # only written when running without a console
```

Settings live at the top of `server.py` (for example `PORT = 8765`).

## 🔒 Security

- The server listens on your **local network only** and every request needs the secret token. Without the right `?k=` value, both the page and the WebSocket return `403`.
- Traffic is plain HTTP/WS, not encrypted. That is fine on a home Wi-Fi, but **do not expose the port to the internet** and avoid shared or public networks.
- Anyone holding the URL can control your computer's mouse and keyboard, so keep it private. To rotate the token, delete `token.txt` and restart the server.
- If you publish this project, add `token.txt`, `address.txt` and `server.log` to `.gitignore`.

## ⚠️ Known limitations

- On **Linux with Wayland**, `pynput` cannot inject input. Use an X11 session, or swap the input layer for `ydotool` / `evdev`.
- On **macOS**, the terminal or Python needs the Accessibility permission.
- Windows Firewall may ask to allow Python on the first run. Allow it on **private networks**.

## 🗺️ Possible next steps

- On-screen keyboard and text input
- Fullscreen and space buttons as an optional second page of controls
- Light theme and a customizable button grid
- Optional HTTPS for encrypted traffic

## 🙏 Credits

The volume icons are adapted from [AnimateIcons](https://animateicons.in) by Avijit Dey ([@avijit07x](https://github.com/Avijit07x/animateicons), MIT license), based on [Lucide](https://lucide.dev). The other icons follow the same Lucide style.
