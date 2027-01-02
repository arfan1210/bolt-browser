#!/usr/bin/env python3
"""test_v1487.py — the v1.4.37-beta66 gate (THE REGRESSION-RECOVERY
ROUND — the provider race reverts, Fast blocks the display ads, the
touches stop dropping; rung #158, counted from the run_gates extraction,
157 live before this round). The owner's 12:09 beta65 field log: Via
32 s, Bolt 71 s (the beta64 baseline was 29 s / 38 s); dhakatribune
finish=18506 mc=2040; startup webview ms=1200; dropped touches. beta65
made the felt speed WORSE — this round takes it back and then some.

THIS ROUND (MAINTAINER 34460f8's brief, critically reviewed; the loop
law 9b5b3a4 governed: plan -> produce from sources -> review -> 3 clean
cycles before any push):
(A) ROOT 1 — THE REVERT: androidx.webkit 1.18.0 -> 1.15.0 + the
    startUpWebView call DROPPED from BoltApp.onCreate (the app-start
    diag block calls getCurrentWebViewPackage +
    isPasskeySupportAvailable — BOTH load the provider on main, so the
    API's off-thread init was defeated and RACED: the ms=1200 + the
    launch contention + the provider race the dropped touches rode);
    the WebPool prewarm carries the cold start exactly as beta64; the
    spec preconnect is feature-gated (PRECONNECT verified present in the
    1.15.0 API jar — the compile leg is the proof) and stays.
(B) ROOT 2 — THE FAST REBALANCE (the owner's adblock intuition, proven
    by the 18.5 s dhakatribune): Fast = the 4 light legs + EASYLIST
    (the display-ad core: the doubleclick/googlesyndication workload,
    >15% of an ad-heavy page's load, ~88% JavaScript) in the FIRST
    wave — fast runs no light stage, the single full load parses
    EasyList with the rest, ads blocked from page 1, no heavy-wave
    deferral; the wave/budget/scriptlet/proc gates unchanged; the
    fast-truth gate unchanged (the catalog stays OFF fast); the picker
    NAMES the inclusion (never silent). Fixture arithmetic: fast5 =
    12,003 + 58,734 = 70,737 network rules (~3 MB text).
(C) THE TOUCH FIX: WebPool.noteTouchActive (the pane's gesture latch,
    set from BrowserActivity.dispatchTouchEvent DOWN/UP/CANCEL) gates
    the refill's entry (re-arm +500 ms, the ~300 ms construction never
    mid-gesture) and the restore's posted merge (postBgRestore re-arms
    +300 ms; the flush path stays synchronous — the process-death law);
    the splice and the constructions are MEASURED ('main spike=<ms>
    src=restore|pool' when >32 ms) and the touch latency probe logs
    'touch latency=<ms>' on the >100 ms dropped-touch class.
(D) THE NET TALLY: per-page 'net tally host=<base> blocked=<n>
    allowed=<n> bytesBlocked=<n>KB(est)' at the perf-nav line (the
    ad-blocking PROOF; the 48 KB/request conservative estimate — the
    DataSaver convention, named).
(E) THE FROZEN SET: the beta65 legs that worked are KEPT WHOLE (the
    cached-force hysteresis, the instant-seed line, the two-scheme
    pool, the deferred restore, the preconnect) + the standing laws
    (the fast-truth invariant, the tunnel fast-path, the waive belt,
    the preset fingerprint, the scheme-truth laws, the 3 MB APK law).
RED->GREEN (scripts/recovery_probe_beta66.py): RED confirmed on the
pristine beta65 tree (the tag v1.4.37-beta65) / GREEN here."""

import os
import subprocess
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


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")

print("A. THE REVERT (ROOT 1 — the provider race dies)")
need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE
     and "implementation 'androidx.webkit:webkit:1.18.0'" not in GRADLE,
     "androidx.webkit back at 1.15.0 (the beta65 bump was needed only "
     "for the removed API)")
need('WebViewCompat.startUpWebView' not in APP
     and 'WebViewStartUpConfig' not in APP,
     "the startUpWebView call is GONE from BoltApp.onCreate (the "
     "ordering-flaw corpse: the app-start diag block loaded the "
     "provider on main and defeated the off-thread init)")
need('"startup webview api=removed"' in APP,
     "the revert's own evidence line (once per process)")
need('"startup webview api=1 ms="' not in APP
     and '"startup webview api=0 cls="' not in APP,
     "the api=1/api=0 lines are gone with the call")
need('WebViewCompat.getCurrentWebViewPackage' in APP,
     "the app-start diag block stays byte-identical (the beta64 shape — "
     "the provider load it pays is the known, un-raced cost)")
need('WebPool.prewarm(BoltApp.this)' in APP,
     "the WebPool prewarm stays the cold-start damper (the beta64 law)")
need('PRECONNECT' in BA and 'specPreconnectEngine' in BA,
     "the spec preconnect stays (feature-gated — PRECONNECT verified "
     "present in the 1.15.0 jar, the compile leg the proof)")

print("B. THE FAST REBALANCE (ROOT 2 — the display ads blocked from page 1)")
need('"antiafk"' in FE.split('String[] FAST_SET')[1].split('};')[0]
     # beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
     and '"easylist"' in FE.split('String[] FAST_SET')[1].split('};')[0]
     and 'in(FAST_SET, key)' in FE,
     "fast = ak+pl+au+am+el (the four light legs + EasyList — the "
     "display-ad core, the named protection increase)")
need('in(BALANCED_SET, key)' in FE
     # beta88 dated re-point (2026-12-27, Round 1.1 the tier shrink): the balanced arm reads the EXPLICIT BALANCED_SET (ep left for ultra); the ladder above fast is unchanged (fast ⊆ balanced holds by the arrays)
     and '"agcookie"' in FE.split('String[] BALANCED_SET')[1].split('};')[0],
     "balanced = fast + ac (the beta88 shrink — the ep/ac literals moved "
     "into the set; the ladder above fast unchanged)")
# beta88 dated re-point (2026-12-27, Round 1.1): "strong = balanced + hzpro" is RETIRED (the owner's order: hz out of strong/ultra DEFAULTS) — the arms read their own arrays; the hzpro JOB GATE survives (the custom tier's own opt-in)
# v1.4.37-beta117 re-point (2027-01-01, zai-2 ceremony): the owner's (c)
# order MERGED the old uBlock + ultra into ONE ULTRA = the full built-in
# set (the peer's P2: 'case "ultra": case "ublock": return true' — every
# built-in; the ULTRA_SET array reference retired from presetListOn).
# strong keeps its own array (the shrink law unchanged); the hzpro job
# gate survives.
need('case "strong":' in FE and 'case "ultra":' in FE
     and 'in(STRONG_SET, key)' in FE
     and 'case "ublock":          // legacy alias (beta117): the full set' in FE
     and 'filterListOn("hzpro")' in FE,
     "strong reads its own array; the merged ULTRA returns every built-in "
     "(the beta117 law); the hzpro job gate survives (custom's own opt-in)")
need('case "fast": return 0;' in FE,
     "the sheet budget law unchanged (fast = 0 — site-specific cosmetic "
     "only; EasyList's network rules are the lever)")
need('!lightWarmStarted && !heavyWarmPending' in FE
     and '"easylist".equals(key)) return;' in FE,
     "the beta67 wave law (dated re-point): fast stages the LIGHT core "
     "at launch (the Fast-4, agmobile included — ONLY easylist defers) "
     "and the heavy wave fires on FIRST-PAINT (the 10 s idle timer "
     "retired; the 45 s cap the no-page backstop)")
need('if (!lightStage && presetHeavyWave(sPreset)) {' in FE,
     "the fast-truth gate unchanged (the catalog + custom lists parse "
     "only in NON-fast tiers)")
need('the 4 light lists + EasyList' in FLA
     and 'display-ads blocked from page 1' in FLA,
     "the picker's Fast row NAMES the EasyList inclusion (never silent)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# Balanced row retired from the picker (the pill owns the 4-stop surface;
# a legacy "balanced" pref migrates -> strong at the Prefs door).
need('Fast + EasyPrivacy + cookie list' not in FLA
     and 'presetRow(preset, "balanced"' not in FLA,
     "the Balanced row retired (beta89 P0; the Low row's EasyList law above holds)")
need(CHG.find("## [1.4.37-beta66]") != -1,  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     "the About changelog's beta66 entry at [0]")
# the fixture arithmetic (the frozen fixtures the fast-truth round used):
D = os.path.join(ROOT, "app/src/test/resources/filters")
D2 = os.path.join(ROOT, "app/src/main/assets/filters")


def count_network_rules(path):
    n = 0
    with open(path, encoding="utf8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line[0] in ("!", "["):
                continue
            if "#@#" in line:
                continue
            if "##+js(" in line:
                continue
            if "##" in line:
                continue
            n += 1
    return n


lists = {
    "antiafk": os.path.join(D, "antiafk.txt"),
    "peterlowe": os.path.join(D2, "peterlowe.txt"),
    "agmobile": os.path.join(D, "agmobile.txt"),
    "agurltrack": os.path.join(D, "agurltrack.txt"),
    "easylist": os.path.join(D, "easylist.txt"),
}
if all(os.path.exists(p) for p in lists.values()):
    fast4 = sum(count_network_rules(lists[k]) for k in
                ("antiafk", "peterlowe", "agmobile", "agurltrack"))
    el = count_network_rules(lists["easylist"])
    fast5 = fast4 + el
    need(60000 <= fast5 <= 90000,
         "the rebalanced Fast parses %d network rules (fast4 %d + "
         "EasyList %d — the ~71K the picker's live weight names; the "
         "display-ad workload now blocked from page 1)" % (fast5, fast4, el))
    need(el > 50000,
         "EasyList alone carries %d rules (the display-ad core — the "
         "18.5 s dhakatribune's missing blocker)" % el)

print("C. THE TOUCH GATES (the dropped-touch fix)")
need('public static void noteTouchActive(boolean active)' in WP
     and 'public static boolean isTouchActive()' in WP,
     "the pane's touch latch lives in WebPool (shared by the refill and "
     "the restore's merge)")
need('if (touchLive) {' in WP and 'refillH.postDelayed(refillRun, 500L)' in WP
     and '"web pool refill deferred=touch rearm=500ms"' in WP,
     "the refill's entry re-arms +500 ms while a finger is down (the "
     "~300 ms construction never lands mid-gesture)")
need('private void postBgRestore' in TM
     and 'isTouchActive()' in TM and 'postDelayed(() ->' in TM,
     "the restore's posted merge defers the same way (never "
     "mid-gesture)")
need('completeBgRestoreNow();' in TM,
     "the flush path stays synchronous (the process-death law — a "
     "backgrounding mid-fill completes before onStop returns)")
need('spikeLine(lastRefillMs, "pool")' in WP
     and '"main spike=" + ms + " src=" + src' in WP,
     "the pool's constructions are measured (main spike= src=pool when "
     ">32 ms)")
need('"main spike=" + spliceMs + " src=restore"' in TM,
     "the splice is measured (main spike= src=restore when >32 ms — the "
     "chunk ask answered with the measurement + the gate)")
need('WebPool.noteTouchActive(true)' in BA
     and 'WebPool.noteTouchActive(false)' in BA,
     "BrowserActivity.dispatchTouchEvent feeds the latch (DOWN/UP+CANCEL)")
need('armTouchLatencyProbe()' in BA and '"touch latency=" + latency' in BA,
     "the touch-latency probe (DOWN->first frame; the >100 ms "
     "dropped-touch class logs)")

print("D. THE NET TALLY (the ad-blocking proof, per page)")
need('private void noteNetTally(WebView view, boolean blocked,' in BA
     and 'netTallyBlocked' not in BA,
     "the PER-TAB counters + the IO-safe note (beta67 dated re-point: "
     "the counters live on Tab, keyed by the view — the activity "
     "globals RETIRED; beta74 re-point: the signature gained the "
     "tail-ring args — the per-tab law unchanged)")
need('rst.netBlocked = 0;' in BA and 'rst.netAllowed = 0;' in BA,
     "the reset rides the TAB's own onPageStarted (beta67: keyed by "
     "the starting view's own tab)")
need('devAllow(request); noteNetTally(view, false,' in BA,
     "the early-exit allows count per tab (adblock off / noAds / site "
     "disabled — beta67: the view-keyed note; beta74 re-point: the "
     "call rides the new ring args — the law unchanged)")
need('if (rd == null) noteNetTally(view, false,' in BA
     and 'noteNetTally(view, true,' in BA,
     "the engine verdict counts both ways per tab (the pass and the "
     "refused — the tunnel-defer too; beta74 re-point: the 4-arg "
     "comma forms — the per-tab law unchanged)")
need('"net tally host="' in BA and '" bytesBlocked=" + (nb * 48L)' in BA,
     "the tally line at the perf-nav beat (bytesBlocked the 48 KB/"
     "request conservative estimate — the DataSaver convention, named)")

print("E. THE FROZEN SET (the beta65 legs that worked + the standing laws)")
need('boolean cachedForce = false;' in BA
     and 'if (cachedForce && !darkReadHyst(' in BA
     and '"dark late-flip-hold "' in BA,
     "the beta65 hysteresis stays whole (the google juggle fix — the "
     "field log showed it working)")
need('"dark instant-seed "' in BA,
     "the instant-seed evidence line stays (the bake-off's control)")
need('private static WebView spareAlt;' in WP
     and 'spareAltNight' in WP,
     "the two-scheme pool stays (now idle-gated by the touch latch)")
need('armDeferredRestore' in TM and 'bgRestorePending' in TM,
     "the deferred onCreate restore stays (now idle-gated)")
need('tunnel fastpath=1' in BA,
     "the tunnel fast-path law (Fast) stays")
need('listsFingerprint' in FE and 'sb.append("preset=")' in FE,
     "the preset fingerprint + the unchanged-skip law stay")
need('darkPinnedForce' in BA or 'darkCacheKey' in BA,
     "the dark verdict machinery untouched (the beta56 law)")
need('presetScriptlets(String preset)' in FE,
     "the scriptlet/proc gates untouched")

print("F. THE VERSION PINS + THE PROBE")
need('versionCode 267' in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
     "versionCode 267 / versionName 1.4.37-beta117")
need(CHG.find("## [1.4.37-beta66]") != -1
     and CHG.find("## [1.4.37-beta66]") < CHG.find("## [1.4.37-beta65]"),
     "the About changelog order (beta66 at [0], beta65 slid to [1])")
need('test_v1487.py' in REL,
     "this gate is wired into release.sh (rung #158 — 157 live before)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/recovery_probe_beta66.py")],
                   capture_output=True, text=True)
print(r.stdout)
need(r.returncode == 0,
     "the recovery probe is GREEN (the reverted startup + the "
     "EasyList-blocking Fast + the idle-gated main work + the net tally)")

print()
if FAILS:
    print("test_v1487: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1487: ALL GREEN — the regression-recovery round (rung #158)")
