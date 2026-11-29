"""Send a question to Gemini in a fresh CDP tab and capture its answer.

Per skill://gemini-cdp-handoff: a new tab per handoff (reusing a tab makes the submit fail
silently), Input.insertText in ONE block (chunked inserts get reordered by Quill), real mouse
events to click send (a synthetic click does not submit), and poll for the reply by text
stability rather than by the stop button disappearing.
"""
import base64, json, os, socket, sys, time, urllib.request

PORT = 9223
GEM = "https://gemini.google.com/app"

QUESTION = open(os.path.join(os.path.dirname(__file__), "gem_question.txt"), encoding="utf-8").read()


def http(path):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}", timeout=10) as r:
        return json.loads(r.read())


def ws_connect(url):
    rest = url.split("://", 1)[1]
    hostport, path = rest.split("/", 1)
    host, port = hostport.split(":")
    s = socket.create_connection((host, int(port)))
    key = base64.b64encode(os.urandom(16)).decode()
    req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
    s.sendall(req.encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        buf += s.recv(4096)
    return s


def send_frame(s, payload: bytes):
    hdr = bytearray([0x81])
    n = len(payload)
    mask = os.urandom(4)
    if n < 126:
        hdr.append(0x80 | n)
    elif n < 65536:
        hdr.append(0x80 | 126); hdr += n.to_bytes(2, "big")
    else:
        hdr.append(0x80 | 127); hdr += n.to_bytes(8, "big")
    hdr += mask
    hdr += bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    s.sendall(bytes(hdr))


def recv_frame(s):
    def rd(n):
        d = b""
        while len(d) < n:
            c = s.recv(n - len(d))
            if not c:
                raise EOFError
            d += c
        return d
    b1, b2 = rd(2)
    ln = b2 & 0x7F
    if ln == 126:
        ln = int.from_bytes(rd(2), "big")
    elif ln == 127:
        ln = int.from_bytes(rd(8), "big")
    if b2 & 0x80:
        mask = rd(4)
        data = bytes(b ^ mask[i % 4] for i, b in enumerate(rd(ln)))
    else:
        data = rd(ln)
    return b1 & 0x0F, data


class Conn:
    def __init__(self, url):
        self.s = ws_connect(url)
        self.i = 0

    def call(self, method, params=None, session=None):
        self.i += 1
        msg = {"id": self.i, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        send_frame(self.s, json.dumps(msg).encode())
        while True:
            op, data = recv_frame(self.s)
            m = json.loads(data)
            if m.get("id") == self.i:
                if "error" in m:
                    raise RuntimeError(f"{method}: {m['error']}")
                return m.get("result", {})

    def js(self, expr, session=None, timeout_ms=20000):
        r = self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True,
                                           "awaitPromise": True, "userGesture": True}, session)
        if r.get("exceptionDetails"):
            return {"__error__": str(r["exceptionDetails"].get("text"))[:300]}
        return r.get("result", {}).get("value")


def main():
    ver = http("/json/version")
    b = Conn(ver["webSocketDebuggerUrl"])
    tgt = b.call("Target.createTarget", {"url": "about:blank"})["targetId"]
    print(f"[gem] new tab {tgt}")
    sess = b.call("Target.attachToTarget", {"targetId": tgt, "flatten": True})["sessionId"]
    time.sleep(0.5)
    b.call("Page.enable", {}, sess)
    b.call("Runtime.enable", {}, sess)
    b.call("Page.navigate", {"url": GEM}, sess)

    # wait for the composer
    comp = None
    for _ in range(60):
        time.sleep(1)
        found = b.js("""(() => {
            const e = document.querySelector('div.ql-editor[contenteditable="true"]');
            return e ? 'ok' : ((document.body.innerText||'').slice(0,200));
        })()""", sess)
        if found == "ok":
            comp = found
            break
    if not comp:
        print("[gem] NO COMPOSER:", str(b.js("(document.body.innerText||'').slice(0,400)", sess))[:400])
        b.call("Target.closeTarget", {"targetId": tgt})
        return 1
    print("[gem] composer ready")

    b.js("document.querySelector('div.ql-editor[contenteditable=\"true\"]').focus()", sess)
    time.sleep(0.4)
    # ONE block: chunked inserts get silently reordered by Quill
    b.call("Input.insertText", {"text": QUESTION}, sess)
    time.sleep(2)
    got = b.js("""(() => {
        const e = document.querySelector('div.ql-editor[contenteditable="true"]');
        return (e ? (e.innerText||'') : '').replace(/\\s+/g,'').length;
    })()""", sess)
    want = "".join(QUESTION.split())
    print(f"[gem] composer chars={got} want={len(want)}")

    # find the send button (it swaps in only after there is text) and click it with real mouse events
    btn = None
    for _ in range(30):
        r = b.js("""(() => {
            const bs = [...document.querySelectorAll('button[aria-label]')]
              .filter(x => /发送|Send/i.test(x.getAttribute('aria-label')||''));
            const b = bs[0]; if (!b) return null;
            const r = b.getBoundingClientRect();
            return {x: r.left + r.width/2, y: r.top + r.height/2, label: b.getAttribute('aria-label')};
        })()""", sess)
        if r:
            btn = r
            break
        time.sleep(1)
    if not btn:
        print("[gem] NO SEND BUTTON")
        b.call("Target.closeTarget", {"targetId": tgt})
        return 1
    print(f"[gem] clicking send ({btn['label']}) at {btn['x']:.0f},{btn['y']:.0f}")
    for typ, extra in (("mouseMoved", {}), ("mousePressed", {"button": "left", "buttons": 1, "clickCount": 1}),
                       ("mouseReleased", {"button": "left", "buttons": 0, "clickCount": 1})):
        b.call("Input.dispatchMouseEvent", dict(type=typ, x=btn["x"], y=btn["y"], **extra), sess)
        time.sleep(0.15)

    # confirm it landed
    landed = False
    for _ in range(40):
        time.sleep(1.5)
        st = b.js("""(() => {
            const c = document.querySelector('div.ql-editor[contenteditable="true"]');
            const mc = document.querySelectorAll('message-content');
            return {composer: (c?(c.innerText||''):'').replace(/\\s+/g,'').length,
                    msgs: mc.length, url: location.href};
        })()""", sess)
        if isinstance(st, dict) and st.get("composer") == 0 and st.get("msgs", 0) >= 1:
            landed = True
            print("[gem] landed:", st)
            break
    if not landed:
        print("[gem] did not confirm landing")
        b.call("Target.closeTarget", {"targetId": tgt})
        return 1

    # wait for the reply, by text stability
    last, stable, prev = "", 0, None
    for _ in range(240):
        time.sleep(4)
        t = b.js("""(() => {
            const ms = [...document.querySelectorAll('message-content')];
            if (!ms.length) return '';
            const m = ms[ms.length-1];
            return (m.innerText||'').trim();
        })()""", sess)
        if not isinstance(t, str) or not t:
            continue
        if t == last:
            stable += 1
            if stable >= 3 and len(t) > 200:
                break
        else:
            stable = 0
        last = t
    print("[gem] === ANSWER ===")
    print(last)
    print("[gem] === END ===")
    open(os.path.join(os.path.dirname(__file__), "gem_answer.txt"), "w", encoding="utf-8").write(last)
    b.call("Target.closeTarget", {"targetId": tgt})
    return 0


if __name__ == "__main__":
    sys.exit(main())
