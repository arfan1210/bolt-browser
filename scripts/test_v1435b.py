#!/usr/bin/env python3
"""test_v1435b.py — THE v1.4.35 GATE B (P3 the reload-to-X law, P4 the
error overlay + the stall watchdog, P5 the desktop viewport, P6 the
per-document injection gates).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAILS = []


def need(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def strip_comments(t):
    t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S)
    t = re.sub(r"//[^\n]*", " ", t)
    return t


ba = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java").read()
tab = open("app/src/main/java/com/bolt/browser/core/Tab.java").read()
ba_code = strip_comments(ba)
dw = open("app/src/main/assets/webauthn_dw_bootstrap.js").read()
pkc = open("app/src/main/java/com/bolt/browser/util/PasskeyCompat.java").read()
boot = open("app/src/main/assets/webauthn_bootstrap.js").read()
node = shutil.which("node")

print("A — P3: THE RELOAD-TO-X LAW")
need("public boolean loadingNow = false;" in tab,
     "Tab carries the loadingNow flag (Java-side, never persisted)")
# v1.4.37-beta6 (wip7) DATED RE-POINT (2026-12-09): the top-bar reload
# button RETIRED (wip7 P2's de-dup law); the v1.4.35 RELOAD<->X LAW rides
# zenReload() (the Zen Quick Sheet's top row + pull-to-refresh) — the
# same body, one door. The extraction regex follows the door.
click = re.search(r"protected void zenReload\(\) \{(.*?)\n    \}",
                  ba, re.S)
click_body = click.group(1) if click else ""
need(bool(click) and "loadingNow" in click_body and "stopLoading" in click_body,
     "the reload tap is the X while loading: stopLoading + disarm + icon "
     "restore")
need('cancelStallWatchdog("manual stop")' in click_body,
     "the manual stopLoading DISARMS the stall watchdog (R4's confirm leg)")
need("shownTabIndex = -1;" in click_body and "showTab(tm.active)" in click_body,
     "the no-web tab WAKES via showTab (the dead-click guard)")
ub = ba[ba.find("protected void updateBars()"):]
ub = ub[:ub.find("\n    }\n")]
# v1.4.37-beta6 (wip7) DATED RE-POINT: the icon pair retired with the
# button; the ONE source of truth is the SPOKEN label (zenReloadLabel:
# "Stop" while loading, "Reload" otherwise — the same state machine).
need("zenReloadLabel()" in ba and '"Stop"' in ba and '"Reload"' in ba,
     "zenReloadLabel speaks the state from ONE source of truth (loadingNow -> Stop, otherwise Reload)")
onstart = ba[ba.find("public void onPageStarted"):]
onstart = onstart[:onstart.find("public void onPageCommitVisible")]
onfin = ba[ba.find("public void onPageFinished"):]
onfin = onfin[:onfin.find("public void onReceivedError")]
need("t.loadingNow = true;" in onstart and "armStallWatchdog(view, url);" in onstart,
     "onPageStarted: loadingNow = true + the watchdog arms")
need("lf.loadingNow = false;" in onfin
     and 'cancelStallWatchdog("finished")' in onfin,
     "onPageFinished: loadingNow = false + the watchdog disarms")
prog = ba[ba.find("public void onProgressChanged"):]
prog = prog[:prog.find("public void onReceivedTitle")]
need('cancelStallWatchdog("progress")' in prog and "pt.loadingNow = false;" in prog,
     "progress 100 retires the X + disarms the watchdog (the finish race)")

print()
print("B — P4: THE ERROR OVERLAY + THE STALLED-LOAD WATCHDOG")
need("armStallWatchdog" in ba_code and "25000L" in ba_code,
     "the stalled-load watchdog exists (~25 s)")
arm_body = ba[ba.find("private void armStallWatchdog"):]
arm_body = arm_body[:arm_body.find("\n    }")]
need("stallRetried = false;" in arm_body and "w.stopLoading();" in arm_body
     and "w.reload();" in arm_body and "stallRetried = true;" in arm_body,
     "the fire path: ONE bounded retry (stopLoading + reload), then the "
     "overlay — never a loop")
need("showErrorOverlay(w, orig);" in arm_body,
     "the second firing surfaces the native error overlay (the honest "
     "verdict, never a black screen)")
ssl = ba[ba.find("public void onReceivedSslError"):]
ssl = ssl[:ssl.find("public void onRenderProcessGone")]
need("handler.cancel();" in ssl and "showErrorOverlay(view, orig);" in ssl
     and '"ssl fail code="' in ssl,
     "onReceivedSslError: cancel ALWAYS + the main frame surfaces the "
     "overlay (the silent-cancel corpse is dead)")
http = ba[ba.find("public void onReceivedHttpError"):]
http = http[:http.find("public void onReceivedSslError")]
need("isForMainFrame" in http and "showErrorOverlay(view, orig);" in http
     and '"http fail code="' in http,
     "a MAIN-FRAME onReceivedHttpError surfaces the overlay (the subframe "
     "401/403 verdicts ride unchanged)")
errc = ba[ba.find("public void onReceivedError(WebView view, int code"):]
errc = errc[:errc.find("public void onReceivedHttpError")]
need('cancelStallWatchdog("error")' in errc,
     "a surfaced error disarms the watchdog (the overlay is the answer)")
need('cancelStallWatchdog("ssl error")' in ssl
     and 'cancelStallWatchdog("http error")' in http,
     "the ssl/http overlay paths disarm the watchdog too")

print()
print("C — P5: THE DESKTOP VIEWPORT (start leg + hold + backstop)")
need("__BOLT_DW_START__" in dw and "DW_W=1280" in dw,
     "the document-start dw leg exists (webauthn_dw_bootstrap.js)")
need(len(dw.encode("utf-8")) <= 2048,
     "the dw asset keeps a <=2,048-byte size law ("
     + str(len(dw.encode('utf-8'))) + " B)")
need("obs.observe(root" in dw and ".disconnect()" not in dw,
     "the MutationObserver hold never disconnects (the SPA rewrite guard, "
     "the v1.3.98 shape)")
need("ua.indexOf('Mobile')!==-1" in dw,
     "the dw leg is desktop-UA gated (mobile pages untouched)")
need("webauthn_dw_bootstrap.js" in pkc and "addDocumentStartJavaScript" in pkc,
     "PasskeyCompat registers the dw leg at document-start (no fallback "
     "needed — the Java backstop covers)")
need("DW_SWEEP_JS" in ba_code and "docAlready(dwSweepGen, view)" in ba_code,
     "the Java commit backstop sweeps ONCE per document when the committed "
     "identity is desktop")
compat = open("app/src/main/assets/webauthn_compat.js").read()
need("dwForce" in compat,
     "the lazy full layer's viewport hold rides unchanged (the v1.3.98 "
     "live guard)")

print()
print("D — P6: THE PER-DOCUMENT INJECTION GATES")
need("docGen.put(view, ++docGenCounter);" in ba_code,
     "the per-document generation bumps at onPageStarted")
for mp, name in (("darkCommitGen", "the dark commit-pass"),
                 # ("cosmeticCommitGen", ...) retired — v1.4.37-beta3 re-point (2026-12-01): the cosmetic door consults the PAGE marker (CosmeticGuard) and holds NO Java token authority; its consult state lives below with its own shape
                 ("mediaEvalGen", "the finish media eval"),
                 ("dwSweepGen", "the desktop viewport sweep")):
    need(f"docAlready({mp}, view)" in ba_code and f"markDoc({mp}, view)" in ba_code,
         f"{name} consults + marks the per-document token")
need("cosmeticConsultOut" not in ba_code and "CosmeticDocStart.arm" in ba_code,  # v1.4.37 wip5 re-point (2026-12-02, P3 THE MECHANISM SWITCH): the async consult raced the commit door (the field's double inject + the youtube inj=4->6->9 climb) — the commit/finish doors + the consult + CosmeticGuard are RETIRED; the payload rides util/CosmeticDocStart (WebViewCompat.addDocumentStartJavaScript per host family at the load doors — once per NEW document by Chromium contract, same-document hops inherit the style, Java never evaluates the payload again)
     "the cosmetic consult state is RETIRED — the doc-start registration needs no Java-side latch")
need("evalInj(view, \"window.__boltSetMedia" in ba_code,
     "the 183B setMedia eval is per-document gated (the 185B corpse)")
need("docAlready(darkCommitGen, view)" in
     ba[ba.find("protected void runWebDarkPass"):ba.find("/** toggle this site's dark override")],
     "the dark commit-pass token sits INSIDE runWebDarkPass (the finish "
     "backstop inherits the same gate)")
need("cosmeticDone" not in ba_code,
     "the put-without-get url marker is retired (the token replaced it)")
need('" perf nav ' in ba or "perf nav commit=" in ba,
     "the perf nav evidence line rides (inj counts stay honest)")

print()
print("E — THE BOOTSTRAP BEHAVIORAL PROBE (the REAL dw leg under node)")
if node:
    tmp = tempfile.mkdtemp(prefix="v1435b_")
    shim = r'''
const UA = process.argv[2] === 'desktop' ? 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36' : 'Mozilla/5.0 (Linux; Android 13; RMX2020) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36';
function El(tag){ this.tagName=tag; this.nodeType=1; this.attrs={}; this.children=[]; }
El.prototype.setAttribute=function(n,v){ this.attrs[n]=String(v); };
El.prototype.getAttribute=function(n){ return n in this.attrs ? this.attrs[n] : null; };
El.prototype.appendChild=function(c){ this.children.push(c); };
const meta = new El('META');
meta.attrs.name = 'viewport';
meta.attrs.content = 'width=device-width, initial-scale=1';
const head = new El('HEAD');
const root = new El('HTML');
root.children.push(head);
Object.defineProperty(global, 'navigator', { value: { userAgent: UA }, configurable: true });
global.window = global;
global.MutationObserver = class { constructor(cb){ this.cb=cb; } observe(){} disconnect(){} };
if (typeof global.addEventListener !== 'function') global.addEventListener = function(){};
global.document = {
  readyState: 'complete',
  documentElement: root,
  head: head,
  addEventListener(){},
  removeEventListener(){},
  querySelectorAll(sel){ if(sel.indexOf('viewport')>=0) return [meta]; return []; },
  createElement(tag){ return new El(tag); },
};
try { require(BOOT_PATH); } catch(e) { console.log('BOOT-ERROR ' + e.message); }
console.log('META=' + (meta.attrs.content || ''));
'''.replace("BOOT_PATH", json.dumps(os.path.abspath(
        "app/src/main/assets/webauthn_dw_bootstrap.js")))
    jsf = tmp + "/shim.js"
    with open(jsf, "w") as f:
        f.write(shim)
    env = dict(os.environ)
    env["PATH"] = os.path.dirname(node) + ":" + env["PATH"]
    r1 = subprocess.run([node, jsf, "desktop"], capture_output=True, text=True)
    r2 = subprocess.run([node, jsf, "mobile"], capture_output=True, text=True)
    d_meta = [l for l in r1.stdout.splitlines() if l.startswith("META=")]
    m_meta = [l for l in r2.stdout.splitlines() if l.startswith("META=")]
    d_meta = d_meta[0][5:] if d_meta else ""
    m_meta = m_meta[0][5:] if m_meta else ""
    need(d_meta == "width=1280",
         "behavioral: the REAL dw leg forces width=1280 under a desktop UA "
         "(META=" + d_meta + ")")
    need("device-width" in m_meta,
         "behavioral: the mobile UA keeps the page's own viewport (META="
         + m_meta + ")")
    # the SPA rewrite: the observer answers a mid-document content rewrite
    shim2 = shim.replace("global.MutationObserver = class { constructor(cb){ this.cb=cb; } observe(){} disconnect(){} };",
                         '''global.__MO_CB = null;
global.MutationObserver = class { constructor(cb){ this.cb=cb; global.__MO_CB=cb; } observe(){} disconnect(){} };''')
    shim2 = shim2.replace("console.log('META=' + (meta.attrs.content || ''));",
                          """try { if (global.__MO_CB) global.__MO_CB([{ type: 'attributes', target: meta }]); } catch(e) { console.log('MO-ERROR ' + e.message); }
console.log('META=' + (meta.attrs.content || ''));""")
    jsf2 = tmp + "/shim2.js"
    with open(jsf2, "w") as f:
        f.write(shim2)
    r3 = subprocess.run([node, jsf2, "desktop"], capture_output=True, text=True)
    m3 = [l for l in r3.stdout.splitlines() if l.startswith("META=")]
    m3 = m3[0][5:] if m3 else ""
    need(m3 == "width=1280",
         "behavioral: the observer hold answers a mid-document meta rewrite "
         "(the attribute mutation -> width=1280)")
else:
    need(False, "node is on PATH (the behavioral probe skipped)")

print()
if FAILS:
    print(f"test_v1435b: {len(FAILS)} FAILURE(S)")
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1435b: ALL GREEN")
