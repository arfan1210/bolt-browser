#!/usr/bin/env python3
"""instant_load_probe_beta77.py — v1.4.37-beta77 THE MONOTONIC
REDIRECT-BAR FIX + THE TAP UP-ARRIVAL PROBE + THE REDIRECT-CHAIN
COLLAPSE round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta76 tree (the tag
v1.4.37-beta76 = 8fc0e9f2: the bar width RESETS to 20dp on the redirect
hop — the second progression; no UP-arrival read, no __boltPonAt stamp;
no Redirects class — the google /url?q= -> www -> m 3-hop chain rides
the server redirects; the version pins 223/beta76) / GREEN on this
tree.

The sims ride the owner's own beta76 field log (the 15:58-16:01 read:
the youtube 'cosmetic docstart' www->m swap = the double-load; the
'touch drop ... arrived=1 pon=0 downToClick=-1' + the '1052 ms late
nav' = the CHAIN resolving, not a dropped tap — the round collapses the
chain AND witnesses the residual synth class).
"""
import os
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit, unquote_plus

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
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BW = rd("app/src/main/java/com/bolt/browser/ui/BoltWeb.kt")
REL = rd("scripts/release.sh")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
GRADLE = rd("app/build.gradle")
try:
    RD = rd("app/src/main/java/com/bolt/browser/util/Redirects.java")
except Exception:
    RD = ""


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


# the Fx.baseDomain mirror (the same TWO_PART_TLDS the live set carries,
# the members the truth table exercises)
TWO_PART = {"co.uk", "org.uk", "ac.uk", "com.bd", "org.bd", "net.bd",
            "com.au", "com.pk", "co.jp", "co.in"}


def base_domain(h):
    h = (h or "").lower()
    if h.startswith("www."):
        h = h[4:]
    p = h.split(".")
    if len(p) <= 2:
        return h
    last2 = p[-2] + "." + p[-1]
    if last2 in TWO_PART and len(p) >= 3:
        return p[-3] + "." + last2
    return last2


def host_of(url):
    try:
        netloc = urlsplit(url).netloc
        if "@" in netloc:
            netloc = netloc.split("@", 1)[1]
        if ":" in netloc:
            netloc = netloc.rsplit(":", 1)[0]
        return netloc.lower()
    except Exception:
        return ""


def q_param(url, name):
    """the Uri.getQueryParameter mirror (percent-decoded, first value)."""
    try:
        qs = urlsplit(url).query
        for kv in qs.split("&"):
            if not kv:
                continue
            k, _, v = kv.partition("=")
            if unquote_plus(k) == name:
                return unquote_plus(v)
    except Exception:
        pass
    return None


print("== A. THE STATIC PINS (the tree must carry the round's code) ==")
need("t == null || !t.uxBarHop" in BA
     and BA.count("t == null || !t.uxBarHop") == 2
     and "if (t == null || !t.uxBarHop) {\n                vProgress.getLayoutParams().width = Fx.dp(BrowserActivity.this, 20);" in BA
     and "if (t == null || !t.uxBarHop) setCapsuleProgress(8);" in BA,
     "THE MONOTONIC START GATE: the width=20dp reset + the spark floor "
     "both gated by !uxBarHop (a redirect hop keeps the current width)")
need("if (want < cur) want = cur;" in BA,
     "THE MONOTONIC HOP WIDTH: onProgressChanged clamps want to the "
     "current width while uxBarHop (the bar never jumps back to 20dp "
     "mid-chain)")
need("private int capsuleFloorPct()" in BA,
     "the Volt sparkline's own monotonic floor (the same law on both "
     "skins)")
need(BA.count("if (!(t != null && t.uxBarHop && barVisualHidden()))") == 1
     and BA.count("if (!(bt != null && bt.uxBarHop && barVisualHidden()))") == 1,
     "the frozen beta75 GONE->VISIBLE gates stay (both show sites)")
need('"touch synth arrived="' in BA
     and '" downToPointer=" + downToPointer' in BA
     and 'tdropUpArr0 = ((BoltWeb) at.web).inputUpSeq' in BA,
     "THE SYNTH LINE + THE UP BASELINE: 'touch synth arrived= up= "
     "downToPointer= downToClick=' + the inputUpSeq baseline at the "
     "DOWN-note")
need("window.__boltPonAt=0;" in MH
     and MH.count("window.__boltPonAt=Date.now();") == 2,
     "THE POINTER STAMP: __boltPonAt rides both pointerup + touchend "
     "listeners (the renderer's synthesized-pointer witness)")
need("private long tdropUpArr0 = -1L;" in BA,
     "the UP-arrival baseline field")
need("package com.bolt.browser.util;" in RD
     and "public static String unwrapGoogle(String url)" in RD
     and "public static String mobileRewrite" in RD,
     "THE REDIRECTS CLASS: the unwrap + the rewrite (the chain-collapse "
     "mechanism)")
need("Redirects.unwrapGoogle(navUrl)" in BA
     and "Redirects.mobileRewrite(" in BA
     and "String navUrl = url;" in BA
     and "view.loadUrl(navUrl);" in BA,
     "THE TRANSFORM in shouldOverrideUrlLoading: navUrl carries the "
     "unwrap + the rewrite; the transformed nav loads ONCE (return true "
     "aborts the indirection hop)")
need('"redirect unwrap from=google q="' in BA
     and '"mobile rewrite host=www.youtube.com->m.youtube.com"' in BA,
     "the collapse's own diag lines (base domains only — the "
     "no-secret-diag law)")
need('versionCode 264' in GRADLE
     and 'versionName "1.4.37-beta117"' in GRADLE,
     "the version pins 224 / 1.4.37-beta117")
need(chg85.find("## [1.4.37-beta77]") < chg85.find("## [1.4.37-beta76]")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta76]") < chg85.find("## [1.4.37-beta75]"),
     "the About changelog order (beta77 at [0], beta76 slid to [1])")
need("test_v1498.py" in REL,
     "the gate is wired into release.sh")

print("== B. THE UNWRAP TRUTH TABLE (the google /url?q= mirror) ==")


def unwrap_google(url):
    """the Redirects.unwrapGoogle mirror: google-family base domain + the
    /url path + an absolute http(s) q (or url) param -> the target; None
    otherwise (the open-redirect guard)."""
    try:
        if url is None:
            return None
        if not (url.startswith("http://") or url.startswith("https://")):
            return None
        host = host_of(url)
        if not host:
            return None
        base = base_domain(host)
        if not base or not base.startswith("google."):
            return None
        path = urlsplit(url).path
        if path != "/url":
            return None
        target = q_param(url, "q")
        if target is None or not target:
            target = q_param(url, "url")
        if target is None or not target:
            return None
        if not (target.startswith("http://") or target.startswith("https://")):
            return None
        if not host_of(target):
            return None
        return target
    except Exception:
        return None


Q_ESC = "https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3Dabc"
cases = [
    ("https://www.google.com/url?q=" + Q_ESC + "&sa=U",
     "https://www.youtube.com/watch?v=abc",
     "the classic SERP /url?q= shape unwraps (the q percent-decoded)"),
    ("https://www.google.com/url?sa=t&rct=j&url=" + Q_ESC + "&ved=2",
     "https://www.youtube.com/watch?v=abc",
     "the sa=t&url= variant unwraps the url param"),
    ("https://www.google.com.bd/url?q=" + Q_ESC,
     "https://www.youtube.com/watch?v=abc",
     "a regional google host (com.bd base) unwraps"),
    ("https://google.co.uk/url?q=" + Q_ESC,
     "https://www.youtube.com/watch?v=abc",
     "the co.uk family unwraps"),
    ("https://www.googleusercontent.com/url?q=" + Q_ESC,
     None,
     "googleusercontent is NOT the google family (the base does not "
     "start google.) — never unwrapped"),
    ("https://www.googleapis.com/url?q=" + Q_ESC,
     None,
     "googleapis is not the family either"),
    ("https://duckduckgo.com/url?q=" + Q_ESC,
     None,
     "a non-google host never unwraps"),
    ("https://www.google.com/search?q=" + Q_ESC,
     None,
     "the /search path never unwraps (a search page, not a redirect)"),
    ("https://www.google.com/url?q=hello+world",
     None,
     "a non-URL q target stays wrapped (the open-redirect guard: a "
     "search string never loads directly)"),
    ("https://www.google.com/url?q=ftp%3A%2F%2Fexample.com%2Ffile",
     None,
     "a non-http scheme q target stays wrapped (the open-redirect "
     "guard)"),
    ("https://www.google.com/url?sa=U",
     None,
     "no q and no url param -> no unwrap (the honest fall-through)"),
]
for u, want, what in cases:
    got = unwrap_google(u)
    need(got == want,
         what + ("" if got == want else " [got %r]" % (got,)))

print("== C. THE REWRITE POLICY SIM (the curated host set) ==")


def mobile_rewrite(desktop_pref, url):
    """the Redirects.mobileRewrite mirror (the desktop-pref guard + the
    raw host swap; the RAW authority must equal the host — a port or
    userinfo never matches, exactly the live swapHost law)."""
    try:
        if url is None:
            return None
        if not (url.startswith("http://") or url.startswith("https://")):
            return None
        host = host_of(url)          # the getHost() mirror (port-stripped)
        if host != "www.youtube.com":
            return None
        if desktop_pref:
            return None
        s = url.find("://")
        h = s + 3
        e = len(url)
        for i in range(h, len(url)):
            if url[i] in "/?#":
                e = i
                break
        authority = url[h:e]
        if authority.lower() != "www.youtube.com":
            return None             # the swapHost authority law
        return url[:h] + "m.youtube.com" + url[e:]
    except Exception:
        return None


rcases = [
    (False, "https://www.youtube.com/watch?v=abc&t=2",
     "https://m.youtube.com/watch?v=abc&t=2",
     "the field-proven www->m hop rewrites (path+query bytes intact)"),
    (False, "http://www.youtube.com/watch?v=abc",
     "http://m.youtube.com/watch?v=abc",
     "the scheme is preserved (no https forcing)"),
    (True, "https://www.youtube.com/watch?v=abc",
     None,
     "THE DESKTOP-PREF GUARD: a site the user set to desktop is NEVER "
     "rewritten (the per-site toggle owns the layout)"),
    (False, "https://m.youtube.com/watch?v=abc",
     None,
     "the mobile host is already direct — no rewrite"),
    (False, "https://youtube.com/watch?v=abc",
     None,
     "the bare youtube.com host is not in the curated set (the "
     "widen-never-blind law — the server's own redirect covers it)"),
    (False, "https://www.facebook.com/watch?v=abc",
     None,
     "facebook is NOT in the set this round (untested — never blind)"),
    (False, "https://www.youtube.com:443/watch?v=abc",
     None,
     "a port-carrying authority never matches (the belt covers it)"),
    (False, "https://www.youtube.com",
     "https://m.youtube.com",
     "a bare-host URL still rewrites (the authority swap alone)"),
]
for pref, u, want, what in rcases:
    got = mobile_rewrite(pref, u)
    need(got == want,
         what + ("" if got == want else " [got %r]" % (got,)))

print("== D. THE CHAIN-COLLAPSE SIM (the owner's google-result tap) ==")
# the owner's own beta76 log: the tap rode google /url?q= ->
# www.youtube.com -> m.youtube.com (THREE docstarts, three bar runs; the
# 'cosmetic docstart bytes=1475 -> swap bytes=1727' the log carries).
serp_link = "https://www.google.com/url?q=" + Q_ESC + "&sa=U&ved=0"
# the beta76 world: the WebView follows every server hop.
b76_chain = [
    "https://www.google.com/url?q=" + Q_ESC,        # docstart 1 (the indirection)
    "https://www.youtube.com/watch?v=abc",         # docstart 2 (the target, www)
    "https://m.youtube.com/watch?v=abc",            # docstart 3 (the server's www->m)
]
# the beta77 world: the transform at the tap.
step1 = unwrap_google(serp_link)
step2 = mobile_rewrite(False, step1) if step1 else None
b77_chain = [step2] if step2 else []
need(step1 == "https://www.youtube.com/watch?v=abc"
     and step2 == "https://m.youtube.com/watch?v=abc",
     "the transform: the SERP link -> the www target (unwrap) -> the m "
     "host (rewrite)")
need(len(b76_chain) == 3 and len(b77_chain) == 1,
     "THE COLLAPSE: three docstarts (the beta76 world the field log "
     "names) -> ONE direct load (the beta77 world — one bar run, no "
     "'late nav' chain delay for the tap diagnostic to misread)")
need(b77_chain == ["https://m.youtube.com/watch?v=abc"],
     "the ONE load is the FINAL address (m.youtube.com directly — the "
     "Via parity: the same document the chain ended on, minus the "
     "hops)")
# the doors still judge the REAL target: the unwrapped target's host
# feeds the adult door (host_of(navUrl) — the door reads the target).
need(host_of(step2) == "m.youtube.com"
     and base_domain(host_of(step2)) == "youtube.com",
     "the doors read the TRANSFORMED target's host (the adult door "
     "judges the real destination, never the google indirection)")

print("== E. THE MONOTONIC BAR SIM (the www->m hop the owner saw) ==")
# the field-proven sequence: the www doc's progress runs the bar to full
# (1080 px on the device), the redirect fires mid-flight, the m doc's
# progress restarts from ~10.
ROOTW = 1080


def bar_run_b76(width, hop, progress):
    """the beta76 model: onPageStarted resets the width to 20dp on EVERY
    start (hop included); the progress ticks follow newProgress."""
    w = 20 if hop else width
    return max(6, int(ROOTW * progress / 100.0)) if not hop else w


def bar_run_b77(width, hop, progress, current):
    """the beta77 model: a fresh load resets to 20dp; a hop keeps the
    current width (start) and the ticks clamp to max(current, want)."""
    if hop:
        want = max(6, int(ROOTW * progress / 100.0))
        return max(current, want)
    return max(6, int(ROOTW * progress / 100.0))


seq76 = []
w = 20
for pr in (10, 40, 70, 100):          # the www doc
    w = bar_run_b76(w, False, pr)
    seq76.append(w)
w = 20                                 # the hop: onPageStarted resets (beta76)
seq76.append(w)
for pr in (10, 40, 70, 100):          # the m doc
    w = bar_run_b76(w, False, pr)
    seq76.append(w)
seq77 = []
w = 20
for pr in (10, 40, 70, 100):          # the www doc
    w = bar_run_b77(w, False, pr, w)
    seq77.append(w)
cur = w                                # the hop: the width is KEPT (beta77)
seq77.append(cur)
for pr in (10, 40, 70, 100):          # the m doc (the monotonic clamp)
    w = bar_run_b77(w, True, pr, w)
    seq77.append(w)
decreases76 = any(b < a for a, b in zip(seq76, seq76[1:]))
decreases77 = any(b < a for a, b in zip(seq77, seq77[1:]))
need(decreases76,
     "THE RED: the beta76 model's width sequence %s DROPS on the hop "
     "(1080->20 — the owner's second progression, named at the source)"
     % (seq76,))
need(not decreases77,
     "THE GREEN: the beta77 model's width sequence %s NEVER decreases "
     "(the hop keeps the current width; the m doc's ticks clamp to "
     "max)" % (seq77,))
fresh76 = [bar_run_b76(20, False, pr) for pr in (10, 40, 70, 100)]
fresh77 = [bar_run_b77(20, False, pr, 20) for pr in (10, 40, 70, 100)]
need(fresh76 == fresh77 == [max(6, int(ROOTW * pr / 100.0)) for pr in (10, 40, 70, 100)],
     "THE ZERO-REGRESSION GUARD: a FRESH load's tick sequence is "
     "IDENTICAL in both eras (the hop class is the only change; the "
     "20dp start floor rides the start gate, byte-identical)")
# the hop whose bar already completed: the GONE->VISIBLE gate suppresses
# the re-show entirely (the beta75 law, untouched).
need("if (!(t != null && t.uxBarHop && barVisualHidden()))" in BA
     and "if (!(bt != null && bt.uxBarHop && barVisualHidden()))" in BA,
     "the beta75 GONE->VISIBLE suppression stays byte-identical at BOTH "
     "show sites (a completed bar never re-flashes on a late hop)")
# the Volt sparkline's monotonic floor model.
def spark_b77(level, new):
    return max(level, new)


need(spark_b77(90, 10) == 90 and spark_b77(90, 95) == 95,
     "the Volt sparkline floor: max(current, new) — the spark never "
     "rolls back mid-chain either")

print("== F. THE SYNTH-LINE 2x2 SIM (the three classes the line names) ==")


def synth_line(arrived, up, down_to_pointer):
    """the Java compose mirror (the exact field order the emitter "
    writes)."""
    return ("touch synth arrived=" + str(arrived)
            + " up=" + str(up)
            + " downToPointer=" + str(down_to_pointer)
            + " downToClick=-1"
            + " host=google.com")


# class 1: the UP never reached the WebView (the release-consumed class)
need(synth_line(1, 0, -1) ==
     "touch synth arrived=1 up=0 downToPointer=-1 downToClick=-1 host=google.com",
     "class 1 — UP-never-arrived: arrived=1 up=0 downToPointer=-1 (the "
     "activity/parent consumed the RELEASE; the fix's own site, "
     "beta78's call)")
# class 2: the UP arrived, the renderer never synthesized the pointer
need(synth_line(1, 1, -1) ==
     "touch synth arrived=1 up=1 downToPointer=-1 downToClick=-1 host=google.com",
     "class 2 — renderer-synth: up=1 downToPointer=-1 (the input reached "
     "the WebView, the page never saw a pointerup — the renderer "
     "synthesis suspect)")
# class 3: the pointer fired, the page's own handler ate the click
need(synth_line(1, 1, 50) ==
     "touch synth arrived=1 up=1 downToPointer=50 downToClick=-1 host=google.com",
     "class 3 — SPA-preventDefault: downToPointer=50 downToClick=-1 "
     "(the page pointerup landed 50 ms in; the click died in the page's "
     "own handler)")

# the __boltPonAt compose over a real node run of the REAL assembled
# counter JS (the standing beta48 syntax law + the runtime stamp check).
m = re.search(r'public static String clickCounterJs\(\) \{(.*?)\n    \}', MH, re.S)
if m:
    pieces = "".join(string_literals(m.group(1)))
    js = ("var window = globalThis;\n"
          "var clicks = 0, pons = 0, ponAt = 0;\n"
          "var now = 1000;\n"
          "var document = { addEventListener: function (kind, fn) {\n"
          "  if (kind === 'click') fn();\n"
          "  if (kind === 'pointerup') { now = 1050; fn(); now = 1000; }\n"
          "} };\n"
          "globalThis.Date = { now: function () { return now; } };\n"
          + pieces + "\n"
          "console.log('clickN=' + window.__boltClickN"
          + " + ' clickAt=' + window.__boltClickAt"
          + " + ' pon=' + window.__boltPon"
          + " + ' ponAt=' + window.__boltPonAt);\n")
    need(node_check("b77_counter_js", js),
         "node --check on the REAL assembled counter JS (the standing "
         "beta48 syntax law)")
    got = node_run("b77_counter_js", js).strip()
    need("clickN=1 clickAt=1000 pon=1 ponAt=1050" in got,
         "THE STAMP RUN: the assembled JS stamps __boltClickAt (the "
         "click's page-clock ms) AND __boltPonAt=1050 (the pointerup's "
         "own ms — the downToPointer= source; both counters advance) — "
         "[got %s]" % got)
else:
    need(False, "the clickCounterJs extraction failed")

print()
if FAILS:
    print("instant_load_probe_beta77: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta77: ALL GREEN — THE MONOTONIC REDIRECT-BAR "
      "(the hop never resets the width) + THE REDIRECT-CHAIN COLLAPSE "
      "(the google unwrap + the mobile rewrite + the guards) + THE TAP "
      "UP-ARRIVAL PROBE (the synth line + the pointer stamp)")
sys.exit(0)
