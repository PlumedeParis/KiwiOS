# SPDX-License-Identifier: MIT
"""The list of open windows, straight from the compositor.

A small Wayland client (no extra library) for the wlr-foreign-toplevel-management
protocol, which labwc offers to panels and docks. It opens its own connection
to the compositor and is driven by the GLib main loop: no polling.

    tl = Toplevels(on_change)      # on_change() is called after every update
    for w in tl.windows.values():  w.app_id, w.title, w.active, w.minimized
    tl.activate(w)  tl.minimize(w)  tl.close(w)
"""
import os
import socket
import struct

from gi.repository import GLib

MANAGER = "zwlr_foreign_toplevel_manager_v1"

# zwlr_foreign_toplevel_handle_v1 states
ST_MAXIMIZED, ST_MINIMIZED, ST_ACTIVATED, ST_FULLSCREEN = 0, 1, 2, 3


class Window:
    __slots__ = ("id", "app_id", "title", "states", "order")

    def __init__(self, oid, order):
        self.id = oid
        self.app_id = ""
        self.title = ""
        self.states = set()
        self.order = order

    @property
    def active(self):
        return ST_ACTIVATED in self.states

    @property
    def minimized(self):
        return ST_MINIMIZED in self.states


def _string(s):
    b = s.encode() + b"\0"
    pad = (-len(b)) % 4
    return struct.pack("<I", len(b)) + b + b"\0" * pad


class Toplevels:
    def __init__(self, on_change):
        self.on_change = on_change
        self.windows = {}             # object id -> Window (only after the first "done")
        self._pending = {}            # object id -> Window being described
        self._next_id = 2             # 1 is wl_display
        self._registry = None
        self._manager = None
        self._seat = None
        self._globals = {}
        self._buf = b""
        self._counter = 0
        self.connected = False
        path = os.environ.get("WAYLAND_DISPLAY", "wayland-0")
        if not path.startswith("/"):
            path = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), path)
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.sock.connect(path)
        except OSError:
            return
        self.connected = True
        self._registry = self._new_id()
        self._send(1, 1, struct.pack("<I", self._registry))          # wl_display.get_registry
        GLib.io_add_watch(self.sock.fileno(), GLib.PRIORITY_DEFAULT,
                          GLib.IOCondition.IN | GLib.IOCondition.HUP | GLib.IOCondition.ERR, self._readable)

    # -------------------------------------------------------------- wire format
    def _new_id(self):
        oid = self._next_id
        self._next_id += 1
        return oid

    def _send(self, obj, opcode, payload=b""):
        try:
            self.sock.sendall(struct.pack("<II", obj, ((8 + len(payload)) << 16) | opcode) + payload)
        except OSError:
            pass

    def _readable(self, _fd, cond):
        try:
            data = self.sock.recv(65536)
        except OSError:
            data = b""
        if not data or cond & (GLib.IOCondition.HUP | GLib.IOCondition.ERR):
            self.connected = False
            self.windows.clear()
            self.on_change()
            return False
        self._buf += data
        changed = False
        while len(self._buf) >= 8:
            obj, word = struct.unpack_from("<II", self._buf)
            size, opcode = word >> 16, word & 0xFFFF
            if size < 8 or len(self._buf) < size:
                break
            body, self._buf = self._buf[8:size], self._buf[size:]
            changed |= self._event(obj, opcode, body)
        if changed:
            self.on_change()
        return True

    @staticmethod
    def _read_string(body, off):
        n = struct.unpack_from("<I", body, off)[0]
        s = body[off + 4:off + 4 + max(n - 1, 0)].decode("utf-8", "replace")
        return s, off + 4 + n + ((-n) % 4)

    # ------------------------------------------------------------------ events
    def _event(self, obj, opcode, body):
        if obj == self._registry:
            if opcode == 0:                                   # global
                name = struct.unpack_from("<I", body)[0]
                iface, off = self._read_string(body, 4)
                version = struct.unpack_from("<I", body, off)[0]
                self._globals[iface] = (name, version)
                if iface == MANAGER and self._manager is None:
                    self._manager = self._bind(name, iface, min(version, 3))
                elif iface == "wl_seat" and self._seat is None:
                    self._seat = self._bind(name, iface, 1)
            return False
        if obj == self._manager:
            if opcode == 0:                                   # toplevel(new handle)
                hid = struct.unpack_from("<I", body)[0]
                self._counter += 1
                self._pending[hid] = Window(hid, self._counter)
            return False
        if obj == 1:                                          # wl_display error / delete_id
            return False
        w = self.windows.get(obj) or self._pending.get(obj)
        if w is None:
            return False
        if opcode == 0:                                       # title
            w.title = self._read_string(body, 0)[0]
        elif opcode == 1:                                     # app_id
            w.app_id = self._read_string(body, 0)[0]
        elif opcode == 4:                                     # state(array of uint32)
            n = struct.unpack_from("<I", body)[0]
            w.states = set(struct.unpack_from(f"<{n // 4}I", body, 4))
        elif opcode == 5:                                     # done
            if obj in self._pending:
                self.windows[obj] = self._pending.pop(obj)
            return True
        elif opcode == 6:                                     # closed
            self._pending.pop(obj, None)
            gone = self.windows.pop(obj, None)
            self._send(obj, 7)                                # destroy
            return gone is not None
        return False

    def _bind(self, name, iface, version):
        oid = self._new_id()
        self._send(self._registry, 0, struct.pack("<I", name) + _string(iface) + struct.pack("<II", version, oid))
        return oid

    # ---------------------------------------------------------------- requests
    def activate(self, w):
        if w.minimized:
            self._send(w.id, 3)                               # unset_minimized
        if self._seat:
            self._send(w.id, 4, struct.pack("<I", self._seat))

    def minimize(self, w):
        self._send(w.id, 2)

    def close(self, w):
        self._send(w.id, 5)

    def set_fullscreen(self, w, on):
        if on:
            self._send(w.id, 8, struct.pack("<I", 0))         # set_fullscreen(output: none)
        else:
            self._send(w.id, 9)                               # unset_fullscreen

    def active_window(self):
        for w in self.windows.values():
            if w.active:
                return w
        return None
