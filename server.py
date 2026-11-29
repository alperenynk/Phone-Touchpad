#!/usr/bin/env python3
"""Use your phone as a touchpad and media remote for this computer.

Install:   pip install aiohttp pynput
Run:       python server.py
Open the printed address on your phone (same Wi-Fi network).
"""
import asyncio
import os
import secrets
import socket
import sys

from aiohttp import web, WSMsgType
from pynput.keyboard import Controller as Keyboard, Key
from pynput.mouse import Button, Controller as Mouse

PORT = 8765
HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(HERE, "token.txt")

mouse = Mouse()
kb = Keyboard()

KEYS = {
    "space": Key.space, "left": Key.left, "right": Key.right,
    "up": Key.up, "down": Key.down, "esc": Key.esc, "enter": Key.enter,
    "vol_up": Key.media_volume_up, "vol_down": Key.media_volume_down,
    "mute": Key.media_volume_mute, "play_pause": Key.media_play_pause,
    "f": "f", "m": "m", "j": "j", "l": "l", "k": "k",
}
BUTTONS = {"left": Button.left, "right": Button.right, "middle": Button.middle}


def load_token() -> str:
    if os.path.exists(TOKEN_FILE):
        return open(TOKEN_FILE).read().strip()
    token = secrets.token_urlsafe(12)
    with open(TOKEN_FILE, "w") as f:
        f.write(token)
    return token


TOKEN = load_token()


def local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def authorized(request) -> bool:
    return secrets.compare_digest(request.query.get("k", ""), TOKEN)


async def index(request):
    if not authorized(request):
        return web.Response(status=403, text="Unauthorized")
    html = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
    return web.Response(text=html, content_type="text/html")


async def ws_handler(request):
    if not authorized(request):
        return web.Response(status=403, text="Unauthorized")
    ws = web.WebSocketResponse(heartbeat=20)
    await ws.prepare(request)
    rx = ry = 0.0  # accumulate fractions so slow movement stays smooth

    async for msg in ws:
        if msg.type != WSMsgType.TEXT:
            continue
        try:
            d = msg.json()
            t = d.get("t")
            if t == "move":
                rx += float(d["dx"])
                ry += float(d["dy"])
                ix, iy = int(rx), int(ry)
                rx -= ix
                ry -= iy
                if ix or iy:
                    mouse.move(ix, iy)
            elif t == "scroll":
                mouse.scroll(0, int(d["dy"]))
            elif t == "click":
                mouse.click(BUTTONS[d["b"]])
            elif t == "down":
                mouse.press(Button.left)
            elif t == "up":
                mouse.release(Button.left)
            elif t == "key":
                k = KEYS.get(d["k"])
                if k is not None:
                    kb.press(k)
                    kb.release(k)
        except Exception as e:  # a malformed message must not crash the server
            print("Error:", e)
    return ws


def main():
    # When running in the background (no console), log to a file
    if sys.stdout is None or sys.stderr is None:
        log = open(os.path.join(HERE, "server.log"), "a", buffering=1, encoding="utf-8")
        sys.stdout = sys.stderr = log

    app = web.Application()
    app.add_routes([web.get("/", index), web.get("/ws", ws_handler)])
    url = f"http://{local_ip()}:{PORT}/?k={TOKEN}"
    alt = f"http://{socket.gethostname()}.local:{PORT}/?k={TOKEN}"
    with open(os.path.join(HERE, "address.txt"), "w", encoding="utf-8") as f:
        f.write(url + "\n" + alt + "\n")
    print("\nOpen this address on your phone and bookmark it:\n\n  " + url)
    print("  (alternative) " + alt + "\n")
    web.run_app(app, host="0.0.0.0", port=PORT, print=None)


if __name__ == "__main__":
    main()
