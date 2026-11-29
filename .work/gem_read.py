import importlib.util, sys, time

spec = importlib.util.spec_from_file_location("cdp", ".work/cdp.py")
cdp = importlib.util.module_from_spec(spec); spec.loader.exec_module(cdp)

CONV = "1b7bfbfc24d3bc96"

# the conversation tab from the original task
t = cdp.find(f"gemini.google.com/app/{CONV}")
if not t:
    print("NO TAB for that conversation")
    for x in cdp.list_targets():
        if x.get("type") == "page":
            print("   page:", (x.get("url") or "")[:90])
    sys.exit(1)

tab = cdp.Tab(t)
try:
    time.sleep(2)
    # the conversation text: user + model message bubbles
    js = r"""
    (() => {
      const out = [];
      const nodes = document.querySelectorAll('user-query, .conversation-container, message-content, .query-text');
      nodes.forEach(n => {
        const txt = (n.innerText || '').trim();
        if (txt) out.push(txt);
      });
      if (!out.length) return (document.body.innerText || '').slice(0, 4000);
      return out.join('\n\n---\n\n');
    })()
    """
    txt = tab.js(js)
    print("=== CONVERSATION TEXT (len %s) ===" % len(txt or ""))
    print(txt)
finally:
    tab.close()
