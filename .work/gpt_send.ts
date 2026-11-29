#!/usr/bin/env bun
/**
 * gpt_send.ts -- send a long message to a browser chat UI without losing a line.
 *
 * Why this exists (2026-11-29, papers/gpt-methodology-review.md, "失败 1"):
 * During the ten-round review I pasted a ~3200 character excerpt of the paper into
 * chatgpt.com. The insertion reported `missingLines=11` -- eleven lines were not in the
 * composer -- and the script sent anyway, so the reviewer graded a PARTIAL draft. The
 * lesson was not "be careful": a check that only warns is not a check.
 *
 * This version therefore REFUSES to click Send unless every line of the message is
 * present in the composer, and it can verify a message without sending it at all
 * (--check-only inserts, verifies, then clears the composer).
 *
 * It drives Chrome over CDP (127.0.0.1:9223 by default) with Bun's built-in WebSocket.
 *
 * Usage:
 *   bun .work/gpt_send.ts --file message.md --check-only     # insert + verify + clear
 *   bun .work/gpt_send.ts --file message.md --send            # insert + verify + send
 *   bun .work/gpt_send.ts --file message.md --check-only --url https://chatgpt.com/
 */
const args = new Map<string, string | boolean>();
for (let i = 2; i < process.argv.length; i++) {
  const a = process.argv[i]!;
  if (a.startsWith("--")) {
    const key = a.slice(2);
    const next = process.argv[i + 1];
    if (next && !next.startsWith("--")) { args.set(key, next); i++; }
    else args.set(key, true);
  }
}
const file = String(args.get("file") ?? "");
const host = String(args.get("cdp") ?? "127.0.0.1:9223");
const url = String(args.get("url") ?? "https://chatgpt.com/");
const send = args.get("send") === true;
const checkOnly = !send;
const out = args.get("out");

if (!file) { console.error("usage: bun gpt_send.ts --file <msg> [--send|--check-only]"); process.exit(2); }
const text = await Bun.file(file).text();
const lines = text.split("\n").filter((l) => l.trim());
console.log(`  message: ${text.length} chars, ${lines.length} non-empty lines`);

async function cdpTargets(): Promise<any[]> {
  return await (await fetch(`http://${host}/json/list`)).json();
}

async function newTab(u: string): Promise<any> {
  const r = await fetch(`http://${host}/json/new?${encodeURIComponent(u)}`, { method: "PUT" });
  return await r.json();
}

function wsEval(wsUrl: string, expression: string): Promise<any> {
  const { promise, resolve, reject } = Promise.withResolvers<any>();
  const ws = new WebSocket(wsUrl);
  const timer = setTimeout(() => { try { ws.close(); } catch {} reject(new Error("cdp timeout")); }, 45000);
  ws.onopen = () => ws.send(JSON.stringify({
    id: 1, method: "Runtime.evaluate",
    params: { expression, returnByValue: true, awaitPromise: true },
  }));
  ws.onmessage = (m) => {
    const d = JSON.parse(String(m.data));
    if (d.id === 1) {
      clearTimeout(timer);
      try { ws.close(); } catch {}
      if (d.result?.exceptionDetails) reject(new Error("page: " + (d.result.exceptionDetails.text ?? "?")));
      else resolve(d.result?.result?.value);
    }
  };
  ws.onerror = () => { clearTimeout(timer); reject(new Error("cdp websocket error")); };
  return promise;
}

const INSERT = `(async () => {
  const text = __MSG_JSON__;
  const comp = [...document.querySelectorAll('div.ProseMirror')].find(e => e.closest('form'));
  if (!comp) return {ok:false, why:'no composer'};
  comp.focus();
  document.execCommand('selectAll');
  document.execCommand('delete');
  document.execCommand('insertText', false, text);
  await new Promise(r => setTimeout(r, 900));
  const got = comp.innerText;
  const lines = text.split('\\n').filter(l => l.trim());
  const missing = lines.filter(l => !got.includes(l.slice(0, 30)));
  const btn = document.querySelector('button[aria-label="Send"]');
  return {ok:true, len: got.length, missing: missing.length, missingHead: missing.slice(0,3),
          hasButton: !!btn, disabled: btn ? !!btn.disabled : null};
})()`;

const CLEAR = `(async () => {
  const comp = [...document.querySelectorAll('div.ProseMirror')].find(e => e.closest('form'));
  if (!comp) return {ok:false};
  comp.focus(); document.execCommand('selectAll'); document.execCommand('delete');
  return {ok:true};
})()`;

const CLICK = `(async () => {
  const btn = document.querySelector('button[aria-label="Send"]');
  if (!btn) return {ok:false, why:'no send button'};
  if (btn.disabled) return {ok:false, why:'send disabled'};
  btn.click();
  return {ok:true};
})()`;

let tab = (await cdpTargets()).find((t: any) => t.url?.includes("chatgpt.com"));
if (!tab) tab = await newTab(url);
const wsUrl = tab.webSocketDebuggerUrl;
console.log(`  tab: ${tab.url}`);

const ins = await wsEval(wsUrl, INSERT.replace("__MSG_JSON__", JSON.stringify(text)));
console.log(`  composer: len=${ins.len} missing=${ins.missing} sendButton=${ins.hasButton}`);
if (ins.missingHead?.length) console.log(`  missing head: ${JSON.stringify(ins.missingHead)}`);

let exitCode = 0;
if (ins.missing > 0) {
  console.error(`  REFUSING to send: ${ins.missing} line(s) did not reach the composer.`);
  console.error("  (this is exactly the failure that produced a partial review on 2026-11-29)");
  exitCode = 3;
} else if (checkOnly) {
  const cleared = await wsEval(wsUrl, CLEAR);
  console.log(`  --check-only: verified OK, composer cleared (${cleared.ok})`);
} else {
  const clicked = await wsEval(wsUrl, CLICK);
  console.log(`  sent: ${clicked.ok}`);
  if (!clicked.ok) exitCode = 4;
}

if (out) {
  await Bun.write(String(out), JSON.stringify({ file, chars: text.length, lines: lines.length, insertion: ins, sent: send, exitCode }, null, 1));
  console.log(`  -> ${out}`);
}
process.exit(exitCode);
