#!/usr/bin/env bun
/**
 * gpt_send_relay.ts -- relay-compatible twin of .work/gpt_send.ts.
 *
 * The upstream script talks raw CDP per tab (http://host/json/list -> tab.webSocketDebuggerUrl).
 * The omp browser relay exposes a browser-level websocket (ws://host/cdp) instead, so we:
 *   Target.getTargets -> pick the target whose url contains --url -> Target.attachToTarget(flatten)
 *   -> Runtime.evaluate with that sessionId.
 *
 * Same discipline as upstream: insert, verify every non-empty line reached the composer,
 * REFUSE to send when a line is missing (exit 3), and verify the composer cleared afterwards.
 */

interface InsertPayload {
	ok: boolean;
	why?: string;
	len: number;
	missing: number;
	missingHead: string[];
	hasButton: boolean;
}

interface TargetInfo {
	targetId: string;
	url: string;
}

interface SessionResult {
	sessionId?: string;
}

interface SendPayload {
	ok?: boolean;
	composerLen?: number;
}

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
const file = typeof args.get("file") === "string" ? args.get("file")! : "";
const host = typeof args.get("cdp") === "string" ? args.get("cdp")! : "127.0.0.1:9224";
const urlNeedle = typeof args.get("url") === "string" ? args.get("url")! : "chatgpt.com";
const doSend = args.get("send") === true;
if (!file) { console.error("usage: bun gpt_send_relay.ts --file <msg> [--send] [--url <needle>]"); process.exit(2); }

const text = await Bun.file(file).text();
const lines = text.split("\n").filter((l) => l.trim());
console.log(`  message: ${text.length} chars, ${lines.length} non-empty lines`);

const ws = new WebSocket(`ws://${host}/cdp`);
let nextId = 1;
const pending = new Map<number, (v: unknown) => void>();
ws.onmessage = (m: MessageEvent<string>) => {
	const parsed: unknown = JSON.parse(m.data);
	if (typeof parsed === "object" && parsed !== null && "id" in parsed && typeof parsed.id === "number" && pending.has(parsed.id)) {
		const p = parsed as { result?: unknown };
		pending.get(parsed.id)!(p.result !== undefined ? p.result : parsed);
		pending.delete(parsed.id);
	}
};
await new Promise<void>((resolve, reject) => {
	ws.onopen = () => resolve();
	ws.onerror = () => reject(new Error("ws error"));
});

function cmd(method: string, params: Record<string, unknown> = {}, sessionId?: string): Promise<unknown> {
	const id = nextId++;
	const payload: Record<string, unknown> = { id, method, params };
	if (sessionId) payload.sessionId = sessionId;
	const { promise, resolve } = Promise.withResolvers<unknown>();
	pending.set(id, resolve);
	ws.send(JSON.stringify(payload));
	return promise;
}

const targetsPayload = (await cmd("Target.getTargets")) as { targetInfos?: TargetInfo[] };
const target = (targetsPayload.targetInfos ?? []).find((t) => (t.url ?? "").includes(urlNeedle));
if (!target) { console.error(`  no target matching ${urlNeedle}`); process.exit(5); }
console.log(`  target: ${target.url}`);
const attached = (await cmd("Target.attachToTarget", { targetId: target.targetId, flatten: true })) as SessionResult;
if (!attached.sessionId) { console.error("  no sessionId"); process.exit(5); }
const sessionId = attached.sessionId;

async function evalIn(expression: string): Promise<unknown> {
	const r = (await cmd("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true }, sessionId)) as {
		result?: { value?: unknown };
		exceptionDetails?: { text?: string };
	};
	if (r.exceptionDetails) throw new Error("page: " + (r.exceptionDetails.text ?? "?"));
	return r.result?.value;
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
  return {ok:true, len: got.length, missing: missing.length, missingHead: missing.slice(0,3), hasButton: !!btn};
})()`;

// The page returns a JSON object we do not control; checked for the "ok" discriminant once, then read by field.
const rawInsert = await evalIn(INSERT.replace("__MSG_JSON__", JSON.stringify(text)));
const ins = (typeof rawInsert === "object" && rawInsert !== null && "ok" in rawInsert ? rawInsert : {}) as InsertPayload;
console.log(`  composer: len=${ins.len} missing=${ins.missing} sendButton=${ins.hasButton}`);
if (ins.missingHead?.length) console.log(`  missing head: ${JSON.stringify(ins.missingHead)}`);
if (ins.missing > 0) {
	console.error(`  REFUSING to send: ${ins.missing} line(s) did not reach the composer.`);
	process.exit(3);
}
if (!doSend) {
	await evalIn(`(async()=>{const c=[...document.querySelectorAll('div.ProseMirror')].find(e=>e.closest('form'));c.focus();document.execCommand('selectAll');document.execCommand('delete');return {ok:true}})()`);
	console.log("  --check-only: verified OK, composer cleared");
	process.exit(0);
}
const sent = (await evalIn(`(async()=>{const b=document.querySelector('button[aria-label="Send"]');if(!b)return {ok:false,why:'no send button'};b.click();await new Promise(r=>setTimeout(r,2500));const c=[...document.querySelectorAll('div.ProseMirror')].find(e=>e.closest('form'));return {ok:true, composerLen: c? (c.innerText||'').length : -1};})()`)) as SendPayload;
console.log(`  sent: ${sent.ok === true} composerLen after: ${sent.composerLen ?? -1}`);
ws.close();
process.exit(sent.ok === true ? 0 : 4);
