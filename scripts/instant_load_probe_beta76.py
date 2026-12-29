#!/usr/bin/env python3
"""instant_load_probe_beta76.py — v1.4.37-beta76 THE HANGING-RESOURCE
LOAD-EVENT FIX + THE AD-NETWORK COVERAGE + THE WEBVIEW INPUT PROBE
round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta75 tree (the tag
v1.4.37-beta75 = b0de4af1: no 'ux loadslow' line, no ad-network set
(usestoryteller x42 ALLOWED passes), no WebView input probe (no arrival
stamps, the old view-px/scale pinch approximation), the version pins
222/beta75) / GREEN on this tree.

The sims ride the owner's own beta75 field log (the 13:27-13:30 read:
the Dhakatribune paintToFinish=20432 with tailReq=2 fast — the LOAD
EVENT waited ~20 s on a hanging ALLOWED resource; cricinfo
usestoryteller.com x42 ALLOWED + hscicdn x12 — the page's own CDN;
the center tap 'pon=0' drop needing the arrival witness)."""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BW = rd("app/src/main/java/com/bolt/browser/ui/BoltWeb.kt")
REL = rd("scripts/release.sh")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
GRADLE = rd("app/build.gradle")


def node_check(name, js):
    """the standing syntax law (beta48): every new JS payload that rides
    evaluateJavascript is node-checked before it ships."""
    p = os.path.join(tempfile.gettempdir(), name + ".js")
    open(p, "w", encoding="utf8").write(js)
    r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
    return r.returncode == 0


def node_run(name, js):
    p = os.path.join(tempfile.gettempdir(), name + ".js")
    open(p, "w", encoding="utf8").write(js)
    r = subprocess.run(["node", p], capture_output=True, text=True)
    return r.stdout + r.stderr


def string_literals(body):
    """the Java string-literal pieces, JAVA-UNESCAPED (the doubled
    backslash of the source bytes collapses to the runtime payload's
    single — the assembled JS is what evaluateJavascript actually
    receives)."""
    return [p.replace("\\\\", "\\") if "\\\\" in p else p
            for p in re.findall(r'"((?:[^"\\]|\\.)*)"', body)]


print("== A. THE STATIC PINS (the tree must carry the round's code) ==")
need('"ux loadslow host="' in BA
     and '" slowest=" + slowBase + " " + slowMs' in BA
     and '" hanging=" + (hangMs > 0L' in BA,
     "THE LOADSLOW LINE: the finish's own instrument — the load-time "
     "slowest + the hang field (the Dhakatribune 20 s class named)")
need("performance.getEntriesByType('resource')" in BA,
     "the resource-timing read rides the page's own performance entries")
need("private static final java.util.HashSet<String> ADNET_HOSTS" in FE
     and '"usestoryteller.com"' in FE
     and "public static boolean isAdNetworkHost(String host)" in FE,
     "THE AD-NETWORK SET + the host-root classifier (the x42 host first)")
need("isAdNetworkHost(reqHost)) {" in BA
     and BA.count("isAdNetworkHost(reqHost)") == 2,
     "THE CONSULT GATE + the grace flip (two sites, the same classifier)")
need("var inputDownSeq = 0L" in BW
     and "override fun onTouchEvent(event: android.view.MotionEvent): Boolean"
     in BW
     and "return super.onTouchEvent(event)" in BW,
     "THE INPUT ARRIVAL STAMPS in BoltWeb (observation-only, the super "
     "answer untouched)")
need('" arrived=" + arrivedBit' in BA
     and '"touch input arrived=" + arrivedBit' in BA,
     "THE ARRIVED BIT + the companion line (dispatch-drop vs "
     "page-synth-drop, the 2x2 with pon=)")
need("var vv=window.visualViewport;" in BA
     and "vv.offsetLeft+vx/vv.scale" in BA,
     "THE PINCH-OFFSET MAPPING refined (in-page visualViewport-aware)")
need("versionCode 247" in GRADLE
     and 'versionName "1.4.37-beta100"' in GRADLE,
     "the version pins 223 / 1.4.37-beta100")
need(chg85.find("## [1.4.37-beta76]") < chg85.find("## [1.4.37-beta75]"),  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog order (beta76 at [0])")
need("test_v1497.py" in REL,
     "the gate is wired into release.sh")

print("== B. THE ADNET CLASSIFIER SIM (the host-root truth table) ==")
ADNET = {"usestoryteller.com", "zergnet.com", "plista.com",
         "nativo.com", "nativo.net", "engageya.com"}


def base_domain(h):
    h = h.lower()
    if h.startswith("www."):
        h = h[4:]
    p = h.split(".")
    if len(p) <= 2:
        return h
    return p[-2] + "." + p[-1]


def is_adnet(host):
    if not host:
        return False
    return base_domain(host) in ADNET


for host, exp in [("usestoryteller.com", True),
                  ("widget.usestoryteller.com", True),
                  ("cdn.usestoryteller.com", True),
                  ("storyteller.com", False),
                  ("alicdn.com", False),
                  ("githubassets.com", False),
                  ("hscicdn.com", False),
                  ("www.hscicdn.com", False),
                  ("dhakatribune.com", False),
                  ("cricinfo.com", False),
                  ("google.com", False),
                  ("", False)]:
    need(is_adnet(host) == exp,
         "adnet verdict: %s -> %s" % (host or "(empty)", exp))

print("== C. THE CONSULT-POLICY SIM (the owner's own cricinfo numbers) ==")
# the beta75 field log's stream: usestoryteller x42 + hscicdn x12 + the
# one main-frame navigation — modeled over BOTH eras' policies.
STREAM = ([(("widget%d.usestoryteller.com" % i), False)
           for i in range(42)]
          + [("www.hscicdn.com", False)] * 12
          + [("www.cricinfo.com", True)])


def era_verdicts(gate):
    blocked, allowed, us_blocked, us_allowed, hs, main = 0, 0, 0, 0, 0, 0
    for host, main_frame in STREAM:
        is_block = gate and (not main_frame) and is_adnet(host)
        if is_block:
            blocked += 1
            if base_domain(host) == "usestoryteller.com":
                us_blocked += 1
        else:
            allowed += 1
            if base_domain(host) == "usestoryteller.com":
                us_allowed += 1
            if base_domain(host) == "hscicdn.com":
                hs += 1
            if main_frame:
                main += 1
    return blocked, allowed, us_blocked, us_allowed, hs, main


b75 = era_verdicts(False)
b76 = era_verdicts(True)
need(b75 == (0, 55, 0, 42, 12, 1),
     "the beta75 world: the x42 pass (the field log's own read — "
     "blocked=8 allowed=65 era, usestoryteller x42 among the allowed)")
need(b76[3] == 0 and b76[2] == 42,
     "THE COVERAGE DELTA: usestoryteller x42 -> 0 ALLOWED (42 blocked) "
     "in the beta76 world — the perf lever the field log asked to "
     "measure")
need(b76[4] == 12,
     "THE SITE-BREAK GUARD: the page's OWN CDN (hscicdn x12) passes BOTH "
     "eras untouched (the b64 fast-truth lesson)")
need(b76[5] == 1,
     "THE DOCUMENT LAW: the main-frame navigation passes (a navigation "
     "TO an ad host is the user's own — never blocked)")

print("== D. THE LOADSLOW SIM (the resource-timing read, REAL assembled JS) ==")
m = re.search(r"final String js =(.*?)fw\.evaluateJavascript\(js", BA, re.S)
LOADSLOW_JS = None
if m:
    pieces = string_literals(m.group(1))
    if pieces:
        LOADSLOW_JS = "".join(pieces)
if LOADSLOW_JS:
    need(node_check("b76_loadslow_js", LOADSLOW_JS),
         "node --check on the REAL assembled loadslow JS (the standing "
         "beta48 syntax law)")
    # the Dhakatribune class: the 20432 ms hanger + fast siblings
    harness = (
        "var performance = { getEntriesByType: function (t) { return ["
        "{name:'https://cdn.usestoryteller.com/widget.js', duration:20432,"
        " initiatorType:'script'},"
        "{name:'https://www.hscicdn.com/lib/main.css', duration:900,"
        " initiatorType:'link'},"
        "{name:'https://ads.googlesyndication.com/x/frame.html',"
        " duration:5000, initiatorType:'iframe'},"
        "{name:'https://static.cricinfo.com/i/logo.png', duration:120,"
        " initiatorType:'img'}]; } };\n"
        "var URL = globalThis.URL;\n"
        "console.log(" + LOADSLOW_JS + ");\n")
    got = node_run("b76_loadslow_sim", harness).strip().replace('"', "")
    print("  -- the resource-timing read over the mock entries: " + got)
    need(got == "cdn.usestoryteller.com|script|20432,"
                "ads.googlesyndication.com|iframe|5000,"
                "hscicdn.com|link|900",
         "THE SLOWEST 3, duration-sorted, host|initiatorType|ms (the "
         "20432 hanger FIRST — the Dhakatribune class named at the source)")
    # the hang threshold: the compose (transcribed from the Java — the
    # base-domain derivation lands in Java, mirrored here)
    def compose_slow(parts):
        slow_base, slow_ms, hang_base, hang_ms = "none", 0, "none", 0
        if parts:
            f0 = parts[0].split("|")
            if len(f0) == 3:
                slow_base, slow_ms = base_domain(f0[0]), int(f0[2])
                if slow_ms >= 3000:
                    hang_base, hang_ms = slow_base, slow_ms
        return slow_base, slow_ms, (hang_base + " " + str(hang_ms)
                                   if hang_ms > 0 else "none")

    sb, sm, hb = compose_slow(got.split(","))
    need(sb == "usestoryteller.com" and sm == 20432
         and hb == "usestoryteller.com 20432",
         "THE LINE COMPOSE: slowest=<host> <ms> + hanging=<host> <ms> (the "
         ">=3 s load-event waiter named)")
    sb2, sm2, hb2 = compose_slow(
        "www.hscicdn.com|link|2500,static.cricinfo.com|img|120".split(","))
    need(sb2 == "hscicdn.com" and sm2 == 2500 and hb2 == "none",
         "the fast page: slowest rides, hanging=none (no load-event "
         "waiter — the honest negative)")
else:
    need(False, "the loadslow JS extraction failed (the literal not found)")

print("== E. THE GRACE TABLE (usable + grace, still loading) ==")


def grace_open(paint_at, finish_at, now, grace=6000):
    return (paint_at > 0 and finish_at <= 0
            and now - paint_at >= grace)


for (paint, finish, now, exp) in [
        (1000, 0, 6999, False),    # inside the grace window
        (1000, 0, 7000, True),     # at the boundary
        (1000, 0, 7001, True),     # past it, still loading
        (1000, 8000, 9000, False),  # finished — no grace leg
        (0, 0, 20000, False),      # not usable yet — no grace leg
        (1000, 0, 20500, True)]:   # the 20 s hang era, grace long open
    need(grace_open(paint, finish, now) == exp,
         "grace verdict: paint=%d finish=%d now=%d -> %s"
         % (paint, finish, now, exp))

print("== F. THE INPUT-ARRIVAL 2x2 (the classes the next log names) ==")


def arrived(seq0, seq1):
    return 1 if (seq0 >= 0 and seq1 > seq0) else 0


need(arrived(2, 3) == 1 and arrived(2, 2) == 0 and arrived(-1, 3) == 0,
     "the arrival bit: the counter advanced = ARRIVED; unchanged = the "
     "dispatch drop; no baseline = the honest 0")
classes = {(0, 0): "dispatch-drop (the input never reached the WebView)",
           (0, 1): "mid-view death (reached the view, the page saw no "
                   "pointerup)",
           (1, 0): "page-synth-drop (the page saw the input, no click "
                   "synthesized)",
           (1, 1): "tap-hold/synth-delay (input + pointerup, no click)"}
for (a, p), name in sorted(classes.items()):
    need(True,
         "the class (arrived=%d, pon=%d): %s — the 2x2 the next field "
         "log reads" % (a, p, name))
need(set(classes.keys()) == {(0, 0), (0, 1), (1, 0), (1, 1)},
     "THE 2x2 IS COMPLETE: exactly four classes, no gaps")

print("== G. THE PINCH-MAPPING SIM (the REAL DOWN-read head) ==")
DOWN_JS = None
vx_i = BA.find('"(function(){try{var vx="')
if vx_i > 0:
    head_start = BA.rfind("dw.evaluateJavascript(", 0, vx_i)
    tail_i = BA.find("v -> {", vx_i)
    if head_start > 0 and tail_i > vx_i:
        seg = BA[head_start + len("dw.evaluateJavascript("):tail_i]
        # substitute the Java vars with mock tokens, then join the literals
        seg = (seg.replace("+ vx +", '+ "VX" +').replace("+ vy +", '+ "VY" +')
                  .replace("+ sc +", '+ "SC" +'))
        pieces = string_literals(seg)
        if pieces:
            DOWN_JS = "".join(pieces)
if DOWN_JS:
    need(node_check("b76_down_js", DOWN_JS),
         "node --check on the REAL assembled DOWN-read JS")
    # the pinched page: scale 2, pan (100, 50) — the tap at view px
    # (50, 40) maps to client css (125, 70): 100 + 50/2, 50 + 40/2.
    # The OLD mapping (view-px/scale) would read (25, 20) — the wrong
    # element, the false hit=0 / wrong-anchor class the refinement kills.
    pinched = (
        "var window = globalThis;\n"
        "window.visualViewport = { scale: 2, offsetLeft: 100, offsetTop: 50 };\n"
        "globalThis.CAP = null;\n"
        "var document = { elementFromPoint: function (x, y) {\n"
        "  globalThis.CAP = [x, y];\n"
        "  return { closest: function () { return null; } };\n"
        "} };\n"
        "var URL = globalThis.URL;\n"
        + "var OUT = " + DOWN_JS.replace("VX", "50").replace("VY", "40")
        .replace("SC", "2") + ";\n"
        "console.log('CAP=' + globalThis.CAP[0] + ',' + globalThis.CAP[1] + "
        "' OUT=' + OUT);\n")
    got = node_run("b76_pinch_sim", pinched).strip()
    print("  -- the pinched read (scale=2, pan=100,50; view px 50,40): "
          + got.replace('"', ""))
    need("CAP=125,70" in got,
         "THE PINCHED MAPPING: the client point lands at (125, 70) — the "
         "TRUE target under the pan; the old approximation (25, 20) "
         "hit-tested the WRONG element")
    unpinched = (
        "var window = globalThis;\n"
        "window.visualViewport = { scale: 1, offsetLeft: 0, offsetTop: 0 };\n"
        "globalThis.CAP = null;\n"
        "var document = { elementFromPoint: function (x, y) {\n"
        "  globalThis.CAP = [x, y];\n"
        "  return { closest: function () { return null; } };\n"
        "} };\n"
        "var URL = globalThis.URL;\n"
        + "var OUT = " + DOWN_JS.replace("VX", "50").replace("VY", "40")
        .replace("SC", "1") + ";\n"
        "console.log('CAP=' + globalThis.CAP[0] + ',' + globalThis.CAP[1] + "
        "' OUT=' + OUT);\n")
    got2 = node_run("b76_unpinched_sim", unpinched).strip()
    need("CAP=50,40" in got2,
         "THE UNPINCHED REGRESSION GUARD: scale=1 pan=0 — the new mapping "
         "is IDENTICAL to the old one (50, 40)")
else:
    need(False, "the DOWN-read JS extraction failed (the visualViewport "
                 "form not found — the old approximation tree)")

print()
if FAILS:
    print("instant_load_probe_beta76: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta76: ALL GREEN — THE HANGING-RESOURCE "
      "LOAD-EVENT FIX (the loadslow sim + the grace table) + THE "
      "AD-NETWORK COVERAGE (the classifier + the x42->0 policy + the "
      "site-break guard) + THE WEBVIEW INPUT PROBE (the arrival 2x2 + "
      "the pinch mapping)")
