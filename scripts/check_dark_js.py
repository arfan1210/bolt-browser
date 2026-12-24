#!/usr/bin/env python3
"""v1.3.87 — syntax-check the new dark-mode JS payloads in MediaHook.java
(darkProbeJs / darkSmartJs / darkClearJs / styleRemoveJs) with node --check.
v1.3.92 — the scan became darkSmartJs (NI pin + the parity walk) and the
pull path became darkClearJs (style + class strip).
v1.4.37-beta48 — THE SYNTAX-GATE WIDENING (the beta46/47 corpse the 12-18
field log proved: darkIsNowJs shipped BRACE-BROKEN in BOTH rounds — one
extra closing brace, every evaluateJavascript threw a SyntaxError, every
res came back null, and every dark door read "light" -> force-invert
everywhere — the youtube/freebuff/anikoto corpse the brain's brief blamed
on the light-canvas veto while the probe itself was DEAD). The standing
gate now syntax-checks EVERY dark JS method that rides evaluateJavascript,
including the doc-start preseed, the fs door pair and the vp read-back —
the per-round node probes exercise their own round's shapes; THIS gate is
the one that must catch a broken probe before it ships twice again."""
import re, subprocess, sys
from pathlib import Path

src = Path(__file__).resolve().parent.parent / "app/src/main/java/com/bolt/browser/media/MediaHook.java"
text = src.read_text(encoding="utf-8")

def strip_comment_lines(body):
    # full-line // comments can carry quoted phrases the literal extractor
    # would swallow (the darkSchemeJs lesson) — drop them first
    return re.sub(r"(?m)^[ \t]*//.*$\n?", "", body)

def extract(method):
    m = re.search(r"public static String " + method + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        print(f"FAIL: {method} not found"); sys.exit(1)
    body = strip_comment_lines(m.group(1))
    # join Java string concatenation: pull every "..." literal
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    js = "".join(p for p in parts)
    # unescape Java string escapes
    js = js.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    return js

def extract_body(body):
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    js = "".join(p for p in parts)
    js = js.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    return js

def method_body(sig):
    m = re.search(sig + r"\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        print("FAIL: " + sig + " not found"); sys.exit(1)
    return strip_comment_lines(m.group(1))

def quote_js_as_java_literal(js):
    # embed a JS chunk as a Java string literal (for composition subs)
    lit = js.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return '"' + lit + '"'

ok = True

def check(name, js):
    global ok
    Path(f"/tmp/{name}.js").write_text(js, encoding="utf-8")
    r = subprocess.run(["node", "--check", f"/tmp/{name}.js"],
                       capture_output=True, text=True)
    status = "OK" if r.returncode == 0 else "SYNTAX ERROR\n" + r.stderr
    print(f"{name}: {len(js)} bytes -> {status}")
    if r.returncode != 0:
        ok = False

# v1.4.23 — darkCountJs (the census reader) joins the syntax gate
# v1.4.37-beta50 — the autopsy reader joins the standing syntax gate (the
# beta48 widening law: every dark JS method that rides evaluateJavascript
# is node-checked — a dead probe never ships twice)
for name in ("darkProbeJs", "darkSmartJs", "darkClearJs",
             "styleRemoveJs", "darkCountJs", "darkIsNowJs",
             "darkVpReadJs", "darkSpaProbeJs", "darkSchemeJs",
             "darkAutopsyJs",  # v1.4.37-beta52 — darkSvgCrispJs RETIRES
             "darkTcSampleJs",  # v1.4.37-beta55 — the composited-pixel sample geometry
             "darkCapableJs"):  # v1.4.37-beta64 — the ChatGPT capability consult
    # with the crisp rollback (the owner dropped blur; the method no
    # longer rides evaluateJavascript); darkSmartJs itself still carries
    # the edited monoOf/childPaintDark through this standing gate (the
    # beta52 brief's node-check ask). Every dark JS method that rides
    # evaluateJavascript is node-checked — a dead probe never ships twice.
    check(name, extract(name))

# the composed methods: substitute the inner calls the harness can name
# (cssInjectOnce / darkStripJs / darkFallbackCss) with neutral JS, then
# extract — the syntax of the WRAPPER is what this gate owns
pre = method_body(r"public static String darkPreseedJs\(String fixCss\)")
pre = re.sub(r'cssInjectOnce\("([^"]+)",\s*[^)]+\)',
             lambda m: '"inject();"', pre)
check("darkPreseedJs", extract_body(pre))

fsstrip = method_body(r"public static String darkFsStripJs\(\)")
fsstrip = re.sub(r"\+\s*darkStripJs\(\)",
                lambda m: "+ " + quote_js_as_java_literal(extract("darkStripJs")),
                fsstrip)
check("darkFsStripJs", extract_body(fsstrip))

fsrestore = method_body(r"public static String darkFsRestoreJs\(String fixCss\)")
fsrestore = re.sub(r'cssInjectOnce\("([^"]+)",\s*[^)]+\)',
                  lambda m: '"inject();"', fsrestore)
# the fix-css ternary's isEmpty() call becomes a literal the extractor reads
fsrestore = fsrestore.replace("fixCss == null || fixCss.isEmpty() ?",
                              "false ?")
check("darkFsRestoreJs", extract_body(fsrestore))

# v1.4.37-beta59 — the theme-watch joins the standing syntax gate (the
# beta48 widening law: every dark JS method that rides evaluateJavascript
# is node-checked — a dead probe never ships twice). darkWatchJs embeds
# darkIsNowJs + darkStripJs by Java reference — substitute both with
# their extracted literals and node-check the WRAPPER (the observer,
# the debounce, the strip-on-dark, the flag).
watch = method_body(r"public static String darkWatchJs\(\)")
watch = re.sub(r"\+\s*darkIsNowJs\(\)",
              lambda m: "+ " + quote_js_as_java_literal(extract("darkIsNowJs")),
              watch)
watch = re.sub(r"\+\s*darkStripJs\(\)",
              lambda m: "+ " + quote_js_as_java_literal(extract("darkStripJs")),
              watch)
check("darkWatchJs", extract_body(watch))

# behavioral smoke: the probe against light and dark fake styles
probe = extract("darkProbeJs")
node_simple = f"""
const fs = require('fs');
const probe = fs.readFileSync('/tmp/darkProbeJs.js', 'utf8');
const f = new Function('document', 'getComputedStyle', 'return ' + probe);
const mkDoc = (meta) => ({{
  documentElement: {{}}, body: {{}},
  querySelector: (s) => meta
}});
console.log('light body  ->', f(mkDoc(null), (el)=>({{backgroundColor:'rgb(255, 255, 255)'}})));
console.log('dark body   ->', f(mkDoc(null), (el)=>({{backgroundColor:'rgb(13, 17, 23)'}})));
console.log('transparent+nosig ->', f(mkDoc(null), (el)=>({{backgroundColor:'rgba(0, 0, 0, 0)'}})));
console.log('scheme dark ->', f(mkDoc(null), (el)=>({{backgroundColor:'rgba(0, 0, 0, 0)', colorScheme:'dark light'}})));
console.log('theme dark  ->', f(mkDoc({{getAttribute:()=> '#0d1117'}}), (el)=>({{backgroundColor:'rgba(0, 0, 0, 0)'}})));
console.log('theme light ->', f(mkDoc({{getAttribute:()=> '#ffffff'}}), (el)=>({{backgroundColor:'rgba(0, 0, 0, 0)'}})));
"""
Path("/tmp/probe_smoke.js").write_text(node_simple, encoding="utf-8")
r = subprocess.run(["node", "/tmp/probe_smoke.js"], capture_output=True, text=True)
print(r.stdout, r.stderr)
if r.returncode != 0:
    ok = False

sys.exit(0 if ok else 1)
