# SPDX-License-Identifier: MIT
"""Minimal client for the greetd IPC protocol (https://man.sr.ht/~kennylevinsen/greetd/).

Used by the login screen and by the first-start setup to log a user in.
Messages are JSON, prefixed with their length (32-bit, native byte order).
"""
import json
import os
import socket
import struct

SESSION_CMD = ["/usr/bin/kiwi-session"]


class GreetdError(Exception):
    pass


class _Connection:
    def __init__(self):
        path = os.environ.get("GREETD_SOCK")
        if not path:
            raise GreetdError("GREETD_SOCK is not set: not started by greetd")
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(path)

    def _recv(self, n):
        data = b""
        while len(data) < n:
            chunk = self.sock.recv(n - len(data))
            if not chunk:
                raise GreetdError("greetd closed the connection")
            data += chunk
        return data

    def request(self, message):
        payload = json.dumps(message).encode()
        self.sock.sendall(struct.pack("=I", len(payload)) + payload)
        (length,) = struct.unpack("=I", self._recv(4))
        return json.loads(self._recv(length))

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def login(username, password, env=None, cmd=None):
    """Authenticate `username` and start their desktop session.

    Returns (True, None) on success - greetd then ends the greeter - or
    (False, reason) where reason is "auth" for a wrong password.
    """
    conn = _Connection()
    try:
        reply = conn.request({"type": "create_session", "username": username})
        while reply.get("type") == "auth_message":
            kind = reply.get("auth_message_type")
            if kind == "secret":
                answer = password
            elif kind == "visible":
                answer = username
            else:                                   # info / error messages need no answer
                answer = None
            reply = conn.request({"type": "post_auth_message_response", "response": answer})
        if reply.get("type") == "success":
            reply = conn.request({"type": "start_session", "cmd": cmd or SESSION_CMD,
                                  "env": [f"{k}={v}" for k, v in (env or {}).items()]})
            if reply.get("type") == "success":
                return True, None
        conn.request({"type": "cancel_session"})
        if reply.get("error_type") == "auth_error":
            return False, "auth"
        return False, reply.get("description") or "error"
    finally:
        conn.close()
