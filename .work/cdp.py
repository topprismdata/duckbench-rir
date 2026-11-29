"""Minimal CDP client (no deps) for driving the user's Chrome on 127.0.0.1:9223.

Usage:  python cdp.py <tab-substr> <js-expression-file-or-inline>
Prints the evaluated result as JSON. Never touches tabs other than the matched one.
"""
import base64
import json
import os
import socket
import struct
import sys
import urllib.request


def list_targets():
    return json.load(urllib.request.urlopen("http://127.0.0.1:9223/json/list"))


def _recv_exact(sock, n):
    d = b""
    while len(d) < n:
        c = sock.recv(n - len(d))
        if not c:
            raise EOFError
        d += c
    return d


def _send_frame(sock, payload: bytes):
    hdr = bytearray([0x81])
    mask = os.urandom(4)
    n = len(payload)
    if n < 126:
        hdr.append(0x80 | n)
    elif n < 65536:
        hdr.append(0x80 | 126)
        hdr += struct.pack(">H", n)
    else:
        hdr.append(0x80 | 127)
        hdr += struct.pack(">Q", n)
    hdr += mask
    hdr += bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    sock.sendall(bytes(hdr))


def _recv_frame(sock):
    b1, b2 = _recv_exact(sock, 2)
    ln = b2 & 0x7F
    if ln == 126:
        ln = struct.unpack(">H", _recv_exact(sock, 2))[0]
    elif ln == 127:
        ln = struct.unpack(">Q", _recv_exact(sock, 8))[0]
    return _recv_exact(sock, ln).decode("utf-8", "replace")


class Tab:
    def __init__(self, target):
        url = target["webSocketDebuggerUrl"]
        hostport, path = url.split("://", 1)[1].split("/", 1)
        host, port = hostport.split(":")
        self.sock = socket.create_connection((host, int(port)))
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._id = 0

    def call(self, method, params=None):
        self._id += 1
        mid = self._id
        _send_frame(self.sock, json.dumps({"id": mid, "method": method, "params": params or {}}).encode())
        while True:
            msg = json.loads(_recv_frame(self.sock))
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result")

    def js(self, expression, timeout_ms=20000):
        self.call("Runtime.enable")
        r = self.call(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": True,
             "userGesture": True},
        )
        if r.get("exceptionDetails"):
            return {"__error__": str(r["exceptionDetails"].get("text")) +
                    " " + str(r["exceptionDetails"].get("exception", {}).get("description", ""))[:400]}
        return r.get("result", {}).get("value")

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def find(substr, exact=False):
    for t in list_targets():
        if t.get("type") != "page":
            continue
        if (t.get("url") == substr) if exact else (substr in t.get("url", "")):
            return t
    return None


if __name__ == "__main__":
    substr = sys.argv[1]
    expr = sys.argv[2]
    if os.path.exists(expr):
        expr = open(expr, encoding="utf-8").read()
    tgt = find(substr)
    if not tgt:
        print(json.dumps({"__error__": f"no tab matching {substr!r}",
                          "tabs": [t["url"][:80] for t in list_targets() if t.get("type") == "page"]},
                         ensure_ascii=False, indent=1))
        raise SystemExit(1)
    tab = Tab(tgt)
    try:
        out = tab.js(expr)
    finally:
        tab.close()
    print(json.dumps(out, ensure_ascii=False, indent=1)[:6000] if not isinstance(out, str) else out[:6000])
