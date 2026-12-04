#!/usr/bin/env python3
"""Drive a QEMU virtual machine through its QMP socket (screenshots, keyboard, mouse).

    vmctl.py SOCKET shot FILE.png          screenshot
    vmctl.py SOCKET keys KEY [KEY...]      press keys, e.g. ret, tab, ctrl-alt-f2, shift-a
    vmctl.py SOCKET type "some text"       type text (US keyboard layout)
    vmctl.py SOCKET click X Y [WIDTH HEIGHT]  left click at screen pixel X,Y (needs -device usb-tablet)
    vmctl.py SOCKET rclick X Y [WIDTH HEIGHT] right click
    vmctl.py SOCKET move X Y [WIDTH HEIGHT]   move the pointer
    vmctl.py SOCKET drag X1 Y1 X2 Y2       press at X1,Y1, move in steps to X2,Y2, release
    vmctl.py SOCKET reset                  hard reset (like the reset button)
    vmctl.py SOCKET quit                   stop the VM

Used by the automated tests and to take the screenshots in docs/screenshots.
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

SHIFTED = {'!': '1', '@': '2', '#': '3', '$': '4', '%': '5', '^': '6', '&': '7', '*': '8', '(': '9', ')': '0',
           '_': 'minus', '+': 'equal', '{': 'bracket_left', '}': 'bracket_right', ':': 'semicolon',
           '"': 'apostrophe', '~': 'grave_accent', '|': 'backslash', '<': 'comma', '>': 'dot', '?': 'slash'}
PLAIN = {' ': 'spc', '-': 'minus', '=': 'equal', '[': 'bracket_left', ']': 'bracket_right', ';': 'semicolon',
         "'": 'apostrophe', '`': 'grave_accent', '\\': 'backslash', ',': 'comma', '.': 'dot', '/': 'slash',
         '\n': 'ret', '\t': 'tab'}


class QMP:
    def __init__(self, path):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(path)
        self.f = self.s.makefile("rw")
        self.f.readline()
        self.cmd("qmp_capabilities")

    def cmd(self, name, **args):
        self.f.write(json.dumps({"execute": name, "arguments": args}) + "\n")
        self.f.flush()
        while True:
            reply = json.loads(self.f.readline())
            if "return" in reply or "error" in reply:
                if "error" in reply:
                    raise RuntimeError(reply["error"])
                return reply["return"]


def key(q, combo):
    keys = [{"type": "qcode", "data": k} for k in combo.split("-")]
    q.cmd("send-key", keys=keys, **{"hold-time": 60})
    time.sleep(0.08)


def type_text(q, text):
    for ch in text:
        if ch.isalpha() and ch.isupper():
            key(q, "shift-" + ch.lower())
        elif ch in SHIFTED:
            key(q, "shift-" + SHIFTED[ch])
        elif ch in PLAIN:
            key(q, PLAIN[ch])
        else:
            key(q, ch)


def screen_size(q):
    with tempfile.NamedTemporaryFile(suffix=".ppm") as f:
        q.cmd("screendump", filename=f.name)
        with open(f.name, "rb") as img:
            img.readline()
            w, h = map(int, img.readline().split())
    return w, h


def move(q, x, y, w=None, h=None):
    if not w:
        w, h = screen_size(q)
    ax, ay = int(x * 32767 / (w - 1)), int(y * 32767 / (h - 1))
    q.cmd("input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": ax}},
                                      {"type": "abs", "data": {"axis": "y", "value": ay}}])


def click(q, x, y, w=None, h=None, button="left"):
    move(q, x, y, w, h)
    time.sleep(0.1)
    for down in (True, False):
        q.cmd("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": button}}])
        time.sleep(0.08)


def drag(q, x1, y1, x2, y2, steps=12):
    w, h = screen_size(q)
    move(q, x1, y1, w, h)
    time.sleep(0.2)
    q.cmd("input-send-event", events=[{"type": "btn", "data": {"down": True, "button": "left"}}])
    time.sleep(0.3)
    for i in range(1, steps + 1):
        move(q, x1 + (x2 - x1) * i // steps, y1 + (y2 - y1) * i // steps, w, h)
        time.sleep(0.12)
    time.sleep(0.4)
    q.cmd("input-send-event", events=[{"type": "btn", "data": {"down": False, "button": "left"}}])


def main(argv):
    q = QMP(argv[0])
    op, args = argv[1], argv[2:]
    if op == "shot":
        ppm = args[0] + ".ppm"
        q.cmd("screendump", filename=os.path.abspath(ppm))
        time.sleep(0.3)
        subprocess.run(["convert", ppm, args[0]], check=True)
        os.remove(ppm)
    elif op == "keys":
        for k in args:
            key(q, k)
    elif op == "type":
        type_text(q, " ".join(args))
    elif op == "click":
        click(q, *map(int, args))
    elif op == "rclick":
        click(q, *map(int, args), button="right")
    elif op == "move":
        move(q, *map(int, args))
    elif op == "drag":
        drag(q, *map(int, args))
    elif op == "reset":
        q.cmd("system_reset")
    elif op == "quit":
        q.cmd("quit")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
