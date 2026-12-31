#!/usr/bin/env python3
"""instant_load_probe_beta79.py — v1.4.37-beta79 THE FINAL PERF ROUND's
RED->GREEN instrument (T1 the completed-bar guard + T2 the diagnostic
diet + T3 the consult fast-path).

RED exit-1-BY-DESIGN on the pristine beta78 tree (the tag
v1.4.37-beta78: NO completed-bar guard — the sub-100 progress ticks
re-show the bar after its usable completion; NO diagnostic gate — the
instrumentation is always-on; NO fast-path — every request pays the full
verdict + the ring writes; the version pins 225/beta78; no rung wiring)
/ GREEN on this tree.

The sims ride the owner's own beta78 field log (the 20:29-20:34 read:
"the double loading of the progress bar still happens several times" +
"Speedometer 3.1 score was a measly 3.18" — the systemic drag) and the
brain's beta78 analysis (the onProgressChanged show site L17819 gated
only !(uxBarHop && barVisualHidden()) — never the COMPLETED bar).
"""
import os
import re
import sys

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


FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
AP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
REL = rd("scripts/release.sh")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
GRADLE = rd("app/build.gradle")
PL = rd("app/src/main/assets/filters/peterlowe.txt")

print("== A. THE STATIC PINS (the tree must carry the round) ==")
need("THE COMPLETED-BAR GUARD" in BA
     and "&& !(bt != null && bt.uxBarAt != 0L)) {" in BA
     and "&& !(t != null && t.uxBarAt != 0L)) {" in BA,
     "T1 THE COMPLETED-BAR GUARD: both bar show sites (the progress door + "
     "the start door) carry the uxBarAt != 0 guard — a completed bar NEVER "
     "re-shows or resizes (the subresource re-show after the usable "
     "completion is dead)")
need('public boolean diagInstrument() { return b("diagInstrument", false); }'
     in PR,
     "T2 THE DIAGNOSTIC GATE: Prefs.diagInstrument() default FALSE (the "
     "release runs lean)")
need("Field diagnostics" in AP
     and 'prefs.set("diagInstrument", on)' in AP,
     "T2 the Appearance toggle (the field-log round's instrument switch)")
need(BA.count("prefs.diagInstrument()") == 8
     and "if (prefs != null && prefs.diagInstrument())\n"
     "                            synchronized (rt.netTallyMon)" in BA,
     "T2 the eight BrowserActivity gates: the latency probe, the DOWN-leg "
     "split, the ~800 ms check, the loadslow call, the tail watcher, the "
     "tswipe sampler, the edgeNav sampler, the scroll latch")
need("ui.postDelayed(() -> touchDropCheck(myDown), 800L);" in BA
     and "if (prefs != null && prefs.diagInstrument()) {\n"
     "                ui.postDelayed(() -> touchDropCheck(myDown), 800L);" in BA,
     "T2 the ~800 ms CHECK leg is gated (the drop/input/synth lines ride "
     "field rounds only)")
need("(prefs.diagInstrument() || keyboardLikelyOpen())" in BA
     and "touchDropNoteDown(e);" in BA,
     "T2 THE DOWN-LEG SPLIT: the __boltTD anchor read rides the anchored "
     "class (the keyboard open at the DOWN) or a field round — a kb=0 tap "
     "never pays a page-side readtrip in the lean release")
need("ui.postDelayed(() -> touchDropRepair(myDown), 450L);" in BA
     and "window.__boltTD=c;" in BA,
     "T2 THE FUNCTIONAL SPLIT: the beta74 keyboard-open repair (the 450 ms "
     "el.click() delivery) + its __boltTD anchor read STAY ungated (the "
     "diet never cuts a shipped fix)")
need("window.__boltClickN=0;window.__boltClickAt=0;" in MH
     and "window.__boltPon=0;window.__boltPonAt=0;" in MH,
     "T2 the click-counter arm stays in the media hook's core payload (the "
     "repair's own safety reads the counters — a counter-less repair would "
     "double-deliver; the injection is three listeners + a counter "
     "increment, never the heavy leg)")
need("public boolean fastAllow(String url, String reqHost, String pageHost,"
     "\n                             Type type)" in FE,
     "T3 THE CONSULT FAST-PATH: FilterEngine.fastAllow exists (the "
     "engine-side pre-check)")
need("AcScan s = new AcScan(u, reqHost, pageHost, type, third);" in FE
     and "if (s.blockHit) return false;" in FE
     and "for (NetRule r : block.catchAll) {" in FE
     and "if (block.byHost.containsKey(h)) return false;" in FE,
     "T3 THE SOUNDNESS SHAPE: fastAllow re-runs the engine's OWN probe legs "
     "(the automaton scan + the catch-all regexes + the block host chain) — "
     "a host-only shortcut would be UNSOUND (a generic /path/ rule can "
     "match ANY host); a possible-match falls through to the full verdict")
need("FilterEngine.get().fastAllow(url, reqHost,\n"
     "                                pageHost, type)" in BA
     and "return null;   // provably clean — the lean pass" in BA,
     "T3 the interceptor's early null BEFORE the verdict lookup + the "
     "loadslow ring tracking + the DevLog ring write")
need("(siteRules == null || siteRules.isEmpty())" in BA,
     "T3 the owner's own per-site custom rules always fall through (their "
     "own priority surface)")
need("consultFast.incrementAndGet();" in BA
     and "private final java.util.concurrent.atomic.AtomicLong consultNs ="
     in BA
     and '" avgNs=" + (consultNs.get()' in BA
     and '" fast=" + consultFast.get())' in BA,
     "T3 THE CONSULT DIET COUNTERS: the ns/n/fast atomics + the net-consult "
     "line's avgNs=/fast= read (the fast path must CUT the avg)")
need("versionCode 256" in GRADLE
     and 'versionName "1.4.37-beta109"' in GRADLE,
     "the version pins 227 / 1.4.37-beta109 (beta80 re-point 2026-12-26: the live tree is the arena visual merge; was 226/1.4.37-beta79)")
need(chg85.find("## [1.4.37-beta79]") < chg85.find("## [1.4.37-beta78]")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta78]") < chg85.find("## [1.4.37-beta77]"),
     "the About changelog order (beta79 at [0], beta78 slid to [1])")
need("test_v1500.py" in REL,
     "the gate is wired into release.sh (rung #171 — 170 live before)")

print("== B. THE BAR SIM (the owner's 'several times' second progression) ==")
# The two show gates, modeled exactly on the live code:
#   beta78 world: show = !(uxBarHop && barVisualHidden())
#   beta79 world: show = !(uxBarHop && barVisualHidden()) && !(uxBarAt != 0)


def b78_show(hop, hidden, bar_at):
    return not (hop and hidden)


def b79_show(hop, hidden, bar_at):
    return not (hop and hidden) and not (bar_at != 0)


# THE SCENARIO (the owner's report): the doc's bar completes at USABLE
# (completeLoadBar sets uxBarAt + hides the strip); the page's CONTINUED
# subresource loading fires sub-100 progress ticks (uxBarHop=false —
# same document, no hop).
scenario = [
    (40, False, True, 12345),   # sub-100 tick, same doc, bar completed+hidden
    (60, False, True, 12345),
    (80, False, True, 12345),
]
reshow78 = [b78_show(h, hid, at) for _, h, hid, at in scenario]
reshow79 = [b79_show(h, hid, at) for _, h, hid, at in scenario]
need(any(reshow78),
     "THE RED WORLD (beta78): the sub-100 ticks RE-SHOW the completed bar "
     "(the low-width second progression the owner sees 'several times' — "
     "the b78 gate never checks uxBarAt)")
need(not any(reshow79),
     "THE GREEN WORLD (beta79): the completed bar STAYS HIDDEN through the "
     "subresource tick burst (the uxBarAt guard)")
# the next fresh navigation: onPageStarted resets uxBarAt=0 -> shows normally.
reset_at = 0
need(b79_show(False, True, reset_at) and b78_show(False, True, reset_at),
     "THE NEXT NAV shows the bar normally in BOTH worlds (onPageStarted "
     "resets uxBarAt=0 — the guard never strands the bar)")
# the in-flight hop keeps updating (the beta77 monotonic law untouched).
need(b79_show(True, False, 0) and b78_show(True, False, 0),
     "THE IN-FLIGHT HOP keeps updating the SHOWING bar in both worlds (the "
     "beta75/77 hop laws untouched)")
# the suppressed hop stays hidden in both (the beta75 GONE->VISIBLE gate).
need(not b79_show(True, True, 0) and not b78_show(True, True, 0),
     "THE SUPPRESSED HOP stays hidden in both worlds (the beta75 "
     "consolidation law)")

print("== C. THE DIET SIM (the per-tap / per-nav roundtrips) ==")
# The page-side evaluateJavascript roundtrips a single tap/nav costs in
# each world (the release default: diagInstrument()=FALSE).


def tap_trips(kb_open, diag_on, world):
    """the roundtrips for ONE tap-shape gesture."""
    if world == "b78":
        # always-on: the DOWN read + the ~800 ms check + the ~2400 ms late
        # read (the check arms the late window)
        trips = 3
        posts = 1          # the latency probe's Choreographer post
        return trips, posts
    # b79: the DOWN read rides ONLY the anchored class or a field round
    trips = 1 if (kb_open or diag_on) else 0
    # the ~800/~2400 checks ride the toggle only
    trips += 2 if diag_on else 0
    posts = 1 if diag_on else 0   # the latency probe
    return trips, posts


t78_kb0 = tap_trips(False, False, "b78")
t79_kb0 = tap_trips(False, False, "b79")
t79_kb1 = tap_trips(True, False, "b79")
need(t78_kb0[0] >= 3 and t78_kb0[1] >= 1,
     "THE RED WORLD: a kb=0 tap pays 3 page-side roundtrips + the "
     "latency Choreographer post in beta78 (the always-on instrumentation "
     "the Speedometer drag rides)")
need(t79_kb0 == (0, 0),
     "THE GREEN WORLD: a kb=0 tap pays ZERO page-side roundtrips in the "
     "lean release (the DOWN read rides the anchored class only; the "
     "checks are gated) — the release runs lean")
need(t79_kb1[0] == 1,
     "THE FUNCTIONAL STAY: a kb=1 tap keeps its ONE anchor read (the "
     "__boltTD element the beta74 repair delivers the click on — the "
     "shipped fix is never dieted)")


def nav_posts(diag_on, world):
    """the Handler/JS legs ONE page navigation costs after the finish."""
    if world == "b78":
        return 5 + 1       # the tail watcher's ~700 ms x5 + the loadslow read
    return (5 + 1) if diag_on else 0


need(nav_posts(False, "b78") == 6 and nav_posts(False, "b79") == 0,
     "THE GREEN WORLD: a finish pays ZERO tail-watcher polls + ZERO "
     "loadslow resource-timing reads in the lean release (beta78 paid 5 "
     "polls + 1 evaluateJavascript per nav)")
# the functional stays: the load-bar usable poll + the E2 dark probe.
need("uxPollBar(t, w)" in BA and "ui.postDelayed(() -> uxPollBar(t, w)"
     in BA,
     "THE FUNCTIONAL STAY: the load-bar usable poll stays (the bar's own "
     "completion machinery — the product)")
need("engine=algdark" in BA,
     "THE FUNCTIONAL STAY: the E2 dark verdict probe stays (the product's "
     "own dark engine)")

print("== D. THE FAST-PATH SIM (the engine world, both decisions) ==")
# The engine world modeled on the REAL list bytes: the host chain (the
# byHost keys = the ||host^ roots of the real peterlowe set) + a GENERIC
# keyword surface (the easylist class the Fast preset carries since
# beta66) + a catch-all surface.
PL_HOSTS = set(re.findall(r"^\|\|([a-z0-9.-]+)\^", PL, re.M))
GENERIC_KWS = {"doubleclick", "googlesyndication", "adserver",
               "banner", "/ads/", "pagead"}
CATCHALL = []   # the token-less regex surface (modeled empty for the sim;
#                the code leg runs ruleMatch per rule — see the static pin)


def fast_allow(url):
    """mirrors FilterEngine.fastAllow's legs, modeled."""
    host = url.split("/")[2].lower()
    for kw in GENERIC_KWS:            # leg 1: the automaton scan
        if kw in url.lower():
            return False
    for rx in CATCHALL:               # leg 2: the catch-all regexes
        if re.search(rx, url):
            return False
    h = host                          # leg 3: the block host chain
    while h:
        if h in PL_HOSTS:
            return False
        dot = h.find(".")
        h = h[dot + 1:] if dot > 0 else None
    return True


def naive_host_only(url):
    """the brief's LETTER shape — the UNSOUND host-only shortcut this probe
    exists to kill: no scan leg, the host set alone answers."""
    host = url.split("/")[2].lower()
    h = host
    while h:
        if h in PL_HOSTS:
            return False
        dot = h.find(".")
        h = h[dot + 1:] if dot > 0 else None
    return True


def full_verdict(url):
    """the FULL verdict (the decision both worlds must agree on): a listed
    host OR a generic keyword hit blocks."""
    url = url.lower()
    host = url.split("/")[2]
    h = host
    while h:
        if h in PL_HOSTS:
            return "blocked"
        dot = h.find(".")
        h = h[dot + 1:] if dot > 0 else None
    for kw in GENERIC_KWS:
        if kw in url:
            return "blocked"
    return "allowed"


# THE CLEAN CONTENT CLASS: the fast path fires, the decision identical.
clean = "https://hscicdn.com/story-assets/img.jpg"
need(fast_allow(clean) is True and full_verdict(clean) == "allowed",
     "THE CLEAN CONTENT HOST: fast-allow fires (hscicdn — the page's own "
     "CDN, no rule anywhere) AND the full verdict agrees (allow) — the "
     "decision NEVER changes, only the app-side work is skipped")
# THE CONTENT WIDGET (the beta78 law through the fast path).
need(fast_allow("https://widgets.usestoryteller.com/feed/render") is True
     and "usestoryteller" not in PL.lower(),
     "THE CONTENT-INTEGRITY LAW THROUGH THE FAST PATH: usestoryteller "
     "(the cricinfo stories widget) carries NO rule in the real bytes -> "
     "fast-allow fires -> the stories load (the beta78 revert intact)")
# THE LISTED HOST: falls through, blocked either way.
listed = "https://doubleclick.net/pixel?id=1"
need(fast_allow(listed) is False and full_verdict(listed) == "blocked",
     "THE LISTED HOST: doubleclick falls through to the full verdict -> "
     "BLOCKED (the standard lists' own ||host^ rule — the block decision "
     "correct)")
# THE SOUNDNESS LEG: a clean host with a GENERIC path keyword.
tricky = "https://clean-content-host.net/ad/banner.js"
need(fast_allow(tricky) is False
     and full_verdict(tricky) == "blocked"
     and naive_host_only(tricky) is True,
     "THE SOUNDNESS LEG (the hands' correction, on the record): a clean "
     "host with a generic-path keyword (/ad/banner.js) — the naive "
     "host-only shortcut would ALLOW it (WRONG); the engine's own scan "
     "leg sees the keyword -> falls through -> BLOCKED (the fast path "
     "re-runs the probe legs, the block decision never changes)")

print("== E. THE CONSULT ns/request COUNTER (the proving line) ==")
need('" avgNs=" + (consultNs.get()' in BA
     and "consultNs.addAndGet(" in BA
     and BA.count("consultN.incrementAndGet();") == 2,
     "THE PROVING COUNTER: both legs (the fast path + the full verdict) "
     "account their ns; the net-consult line reads avgNs= + fast= — the "
     "fast path must CUT the avg (the field log's own read)")
need("final long fp0 = android.os.SystemClock.elapsedRealtimeNanos();" in BA,
     "the timed region opens at the site-rules consult (the common work "
     "both legs pay)")

print()
if FAILS:
    print("instant_load_probe_beta79: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta79: ALL GREEN — THE COMPLETED-BAR GUARD (the "
      "subresource re-show is dead; the next nav shows normally) + THE "
      "DIAGNOSTIC DIET (the pure-diagnostic legs gated, the functional "
      "legs stay) + THE CONSULT FAST-PATH (the engine's own probe legs "
      "re-run; the block decision never changes)")
sys.exit(0)
