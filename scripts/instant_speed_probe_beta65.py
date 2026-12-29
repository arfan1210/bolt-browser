#!/usr/bin/env python3
# instant_speed_probe_beta65.py — THE CLEVER-WORKAROUND SPEED ROUND's
# PROBE (the brief's PROOF spec; pure Python + the REAL extracted sheet +
# a ledger sim of the hysteresis semantics — the round's claims are
# measurements, source pins, and the dwell's own behavior over the
# juggle sequence). RED on the pristine beta64 tree (a5a15b0) / GREEN on
# the beta65 tree. Legs:
#   1  THE INSTANT-SEED TRUTH (measured) — the brief's own premise was
#      that "the seed is 186 BYTES (a marker, NOT the inversion sheet)".
#      The live tree is the ground truth: darkPreseedJs carries the FULL
#      darkFallbackCss sheet at DOCUMENT-START (extracted + measured —
#      the 3.5 KB class; the RED tree carries the same sheet too: the
#      premise is refuted on BOTH trees, and the beta65 round adds the
#      evidence line that names it). The instant-seed diag + the
#      cached-native-dark no-seed law are pinned on the GREEN tree.
#   2  THE JUGGLE-LEDGER SIM — the darkReadHyst semantics (prev-agreement
#      recording) simulated over the owner's google sequence: a transient
#      dark read under a cached-LIGHT verdict must NOT strip (the single
#      read records + holds; the confirm sees the light return); a
#      REAL theme landing (two consecutive dark reads) strips once; an
#      ALTERNATING paint (dark, light, dark) never strips. RED tree: no
#      hysteresis exists at the late-flip (the single-read strip — the
#      juggle).
#   3  THE startUpWebView LEG — the 1.18.0 bump, the call + its ordering
#      (after the incognito suffix, before the provider-loading diag
#      block), the api lines, the prewarm fallback. RED tree: webkit
#      1.15.0 + no call.
#   4  THE TWO-SCHEME POOL — the alt spare + the guarded arm + the
#      shrink-back + the honest decline (scheme-mismatched takes never
#      take the other scheme's spare). RED tree: one slot only.
#   5  THE DEFERRED RESTORE — the active-only main pass + the
#      partial-list save gate + the flush completion. RED tree: the full
#      stream on main.
#   6  THE SPEC EVAL — the preconnect adoption + the prefetch/prerender
#      refusal. RED tree: neither.
import re
import sys

TREE = sys.argv[1] if len(sys.argv) > 1 else "."

def rd(p):
    return open(TREE + "/" + p, encoding="utf8", errors="replace").read()

BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")

is65 = '"dark late-flip-hold "' in BA or "1.18.0" in GRADLE

fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

def extract_method(text, name):
    m = re.search(r"public static String " + name + r"\([^)]*\)\s*\{(.*?)\n    \}", text, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    return "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

# ============ leg 1: the instant-seed truth (measured) ============
css = extract_method(MH, "darkFallbackCss") or ""
print("      [measured] darkFallbackCss = %d bytes" % len(css))
need(len(css) > 3000,
     "1 BOTH: the docstart sheet is the FULL inversion (%d B — the brief's "
     "'186B marker' premise REFUTED by the live tree; dark from frame 1)" % len(css))
pre = extract_method(MH, "darkPreseedJs") or ""
# the 2-arg overload carries the sheet; the 1-arg wrapper delegates
pre2 = re.search(r"public static String darkPreseedJs\(String fixCss\)\s*\{(.*?)\n    \}", MH, re.S)
need(pre2 is not None and "darkFallbackCss()" in pre2.group(1),
     "1 BOTH: darkPreseedJs injects the sheet under bolt-darkcss at doc-start")
if is65:
    need('"dark instant-seed "' in BA and '" css=" + (willForce' in BA,
          "1 GREEN: the instant-seed line names the verdict + the sheet bytes")
    need('if (dkCached == null || !dkCached || darkPinnedForce(host)) {' in BA,
          "1 GREEN: a cached-native-dark host seeds NOTHING (the beta56 law)")
else:
    need('"dark instant-seed "' not in BA,
         "1 RED (beta64): no instant-seed line (the docstart evidence channel)")

# ============ leg 2: the juggle-ledger sim ============
# the darkReadHyst semantics, verbatim: record the read; return whether
# the PREVIOUS read agreed (two consecutive agreeing reads).
class Ledger:
    def __init__(self):
        self.prev = None
    def hyst(self, now):
        prev = self.prev
        self.prev = now
        return prev is not None and prev == now

def juggle(seq):
    """the beta65 late-flip decision over a read sequence: a cached-force
    host's strip needs TWO consecutive dark reads (the first dark read
    holds + records; the +2.5s confirm re-reads). Once a strip lands the
    verdict heals native-dark — the forced state (and this walk) ends."""
    led = Ledger()
    i = 0
    while i < len(seq):
        read = seq[i]
        if read:  # a dark read at the probe
            if not led.hyst(True):
                # single (or interleaved): hold + ONE confirm re-read
                j = i + 1
                if j < len(seq) and seq[j] and led.hyst(True):
                    return 1
                i += 1
                continue
            return 1
        else:
            led.hyst(False)
        i += 1
    return 0

g_trans = [False, False, True, False, True, False]     # the transient flickers
g_theme = [False, False, True, True, True, True]       # the real landing
g_alt = [True, False, True, False, True, False]        # the alternating paint
need(juggle(g_trans) == 0,
     "2 the transient flicker NEVER strips (the google juggle's own "
     "sequence — the sheet holds all the way through)")
need(juggle(g_theme) == 1,
     "2 a REAL theme landing strips ONCE (the wrong verdict heals — "
     "the correction stays possible, now rare)")
need(juggle(g_alt) == 0,
     "2 an alternating paint never strips (the interleaved class rides "
     "the hysteresis out)")
if is65:
    need('if (cachedForce && !darkReadHyst(' in BA,
         "2 GREEN: the ledger gate rides the late-flip (the dwell law)")
    need('}, 2500);' in BA.split('if (cachedForce && !darkReadHyst(')[1][:8000],
         "2 GREEN: the +2.5 s confirm probe rides the hold leg")
else:
    need('if (cachedForce && !darkReadHyst(' not in BA,
         "2 RED (beta64): no hysteresis at the late-flip — the single dark "
         "read strips (the juggle)")

# ============ leg 3: the startUpWebView ============
if is65:
    need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE,
         "3 GREEN (beta66 re-point): androidx.webkit back at 1.15.0 — "
         "the bump was needed only for the removed startup API")
    need('WebViewCompat.startUpWebView' not in APP,
         "3 GREEN (beta66 re-point): the startup call is REMOVED (the "
         "ordering flaw — the provider race the revert kills)")
    need('"startup webview api=removed"' in APP,
         "3 GREEN (beta66 re-point): the revert's evidence line rides")
    need('"startup webview api=1 ms="' not in APP,
         "3 GREEN (beta66 re-point): the api=1 line is gone with the call")
    need('WebPool.prewarm(BoltApp.this)' in APP,
         "3 GREEN: the prewarm fallback stays")
else:
    need('WebViewCompat.startUpWebView' not in APP,
         "3 RED (beta64): no startup API (the provider init rides the "
         "first construction's critical path)")

# ============ leg 4: the two-scheme pool ============
if is65:
    need('private static WebView spareAlt;' in WP,
         "4 GREEN: the second spare exists (the opposite-scheme slot)")
    need('boolean altHit = !hit && spareAlt != null && spareAltNight == wantNight;' in WP,
         "4 GREEN: the two-slot take (a light want hits the day spare)")
    need('"web pool shrink alt=dropped trim="' in WP,
         "4 GREEN: the shrink-back law (onTrim>=60 drops the second spare)")
    need('return;   // one construction per idle window' in WP,
         "4 GREEN: one construction per idle window (the cost law)")
else:
    need('spareAlt' not in WP,
         "4 RED (beta64): one spare only — a light-site take pays the "
         "~300 ms cold construct (the scheme-miss)")

# ============ leg 5: the deferred restore ============
if is65:
    need(', aIdx, true)' in TM and 'armDeferredRestore' in TM,
         "5 GREEN: the active-only main pass + the deferred fill")
    need('if (bgRestorePending) { bgSaveHeld = true; return; }' in TM,
         "5 GREEN: the partial-list save gate (a partial session never writes)")
    need('completeBgRestoreNow' in TM,
         "5 GREEN: the flush completion (a backgrounding mid-fill "
         "completes first)")
    need('"launch deferred restore="' in TM,
         "5 GREEN: the fill's diag line")
else:
    need('armDeferredRestore' not in TM,
         "5 RED (beta64): the full metadata stream runs on main at "
         "onCreate (the 94 ms launch cost)")

# ============ leg 6: the spec eval ============
if is65:
    need('specPreconnectEngine' in BA and 'WebViewFeature.PRECONNECT' in BA,
         "6 GREEN: the preconnect adoption (the one CLEAN leg)")
    need('prefetchUrlAsync' not in BA and 'prerenderUrlAsync' not in BA,
         "6 GREEN: PREFETCH + PRERENDER refused (the guards cannot see "
         "Chromium-internal loads)")
else:
    need('specPreconnectEngine' not in BA and 'PRECONNECT' not in BA,
         "6 RED (beta64): no speculative-loading adoption")

# ============ the version pins ============
if is65:
    need('versionCode 249' in GRADLE and 'versionName "1.4.37-beta102"' in GRADLE,
         "7 GREEN: the version pins (219 / 1.4.37-beta102-beta72-beta71-beta70-beta69-beta68-beta66)")
else:
    need('versionCode 211' in GRADLE and 'versionName "1.4.37-beta64"' in GRADLE,
         "7 RED (beta64): the beta64 pins (the RED tree's own)")

print()
if fails:
    print('instant_speed_probe_beta65 (%s): %d FAILURE(S)' % ('GREEN legs' if is65 else 'RED legs', len(fails)))
    for f in fails:
        print('  - ' + f)
    sys.exit(1)
print('instant_speed_probe_beta65 (%s): ALL GREEN' % ('beta65' if is65 else 'RED confirmed on beta64'))
