#!/usr/bin/env python3
"""test_v1486.py — the v1.4.37-beta65 gate (THE CLEVER-WORKAROUND
SPEED ROUND — instant dark + the two-scheme pool + the official
cold-start APIs; rung #157). The owner's 23:14 beta64 field log: Via 29s,
Bolt 38s — "optimise more, find clever workarounds without breaking
existing stuff, use online sources". beta64 WON the filter weight
(8178/482ms/77.2MB); the remaining felt gap = the dark settle/juggle +
the scheme-miss cold construct + the app init.

THIS ROUND (MAINTAINER a5a15b0's five legs, critically reviewed):
(A) THE INSTANT-SEED + THE JUGGLE FIX — the docstart instant-dark premise
    VERIFIED against live code (the preseed has carried the FULL
    darkFallbackCss sheet — measured 3,556 B — at document-start since
    beta47 FIX 3; the brief's 'seed is 186 BYTES (a marker)' premise was
    REFUTED): the new instant-seed diag line names the verdict + the
    sheet bytes; the google force->strip->force juggle dies through the
    CACHED-FORCE LATE-FLIP HYSTERESIS (a stored-LIGHT verdict's 2.5 s
    late-flip strip now needs TWO consecutive dark reads — a single
    transient dark read holds + re-arms ONE confirm probe; unknown-
    verdict hosts + the watch probes + the settles stay byte-identical
    so the chatgpt capability-settle's 500 ms strip is untouched).
(B) THE startUpWebView API — androidx.webkit 1.15.0 -> 1.18.0; the
    official cold-start recipe at BoltApp.onCreate (before the
    provider-loading diag block, after the incognito suffix — the
    suffix-first law), executor-carried, api=1/api=0 lines; the WebPool
    prewarm stays the fallback.
(C) THE TWO-SCHEME WEBPOOL — a second idle spare born the OPPOSITE
    scheme arms through the guarded refill (one construction per idle
    window); onTrim>=60 shrinks back to one; a light take HITS the day
    spare (take=hit want=light — the scheme-miss construct dies); the
    scheme-truth law stays byte-identical per spare.
(D) THE DEFERRED ONCREATE RESTORE — the main pass parses ONLY the
    active entry (the phoenix law: its metadata + blob synchronous);
    the background tabs fill off-main and merge behind the first paint;
    THE PARTIAL-LIST SAVE GATE (a debounced save holds while the fill
    runs; the onStop flush completes the fill synchronously first — a
    partial session can NEVER reach tabs.json).
(E) THE SPECULATIVE-LOAD EVAL — PRECONNECT adopted (the engine origin
    warms at the omnibox open, feature-gated on the default profile,
    deduped per session); PREFETCH/PRERENDER refused with reasons (their
    page bytes ride Chromium's own loader where the per-site
    noAds/tunnel-tier guards cannot see them; the resource weight fights
    the low-RAM law; Bolt's own 8 s idle tab-prefetch already warms the
    likely-next tab).
RED->GREEN (scripts/instant_speed_probe_beta65.py): RED confirmed on
the pristine beta64 tree / GREEN here."""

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
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")

print("A. THE JUGGLE FIX (the cached-force late-flip hysteresis)")
need('boolean cachedForce = false;' in BA,
     "the cached-force read (the stored verdict LIGHT = a forced site)")
need('if (cachedForce && !darkReadHyst(' in BA,
     "the hysteresis gate: the strip needs TWO consecutive dark reads "
     "(the beta59 flip-hold dwell)")
need('"dark late-flip-hold "' in BA and '" (cached-force "' in BA,
     "the hold line (dark late-flip-hold <host> (cached-force hysteresis))")
need('isDarkNow=1 (single)' in BA and '}, 2500);' in BA,
     "a single dark read holds + re-arms ONE +2.5 s confirm probe")
need('isDarkNow=0 ' in BA and '(transient)' in BA,
     "the confirm's transient pass (the forced state holds)")
need('(interleaved)' in BA,
     "the interleaved read class (an alternating paint never strips)")
need('" isDarkNow=1 "' in BA and '"(hysteresis)"' in BA,
     "the confirm's real flip strips + heals the verdict (RARE, not primary)")
need('darkThemeWatchProbe(lw, lhost, lck, 300);' in BA
     and 'darkThemeWatchProbe(lw, lhost, lck, 1500);' in BA,
     "the watch probes stay byte-identical (the single-read theme law — "
     "the chatgpt settle path untouched)")
need('darkLightSettleArm(view, host, ck);' in BA,
     "the light-settle arm call site unchanged (the beta64 law)")

print("B. THE INSTANT-SEED (the docstart leg, honestly verified)")
need('"dark instant-seed "' in BA and '" verdict=" + (willForce' in BA
     and '" css=" + (willForce' in BA,
     "the instant-seed line: verdict=force|strip css=<bytes> (deduped per host)")
need('darkInstantLogged' in BA,
     "the instant-seed's dedupe set (one line per host per session)")
# the measured truth: the preseed carries the FULL sheet at doc-start
import re
m = re.search(r"public static String darkFallbackCss\([^)]*\)\s*\{(.*?)\n    \}", MH, __import__("re").S)
if m:
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    css = "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    need(len(css) > 3000,
         "the docstart sheet is the FULL inversion (measured %d B — the "
         "brief's '186B marker' premise refuted; dark from frame 1)" % len(css))
else:
    need(False, "darkFallbackCss extracted for the measurement")
pre = re.search(r"public static String darkPreseedJs\(String fixCss\)\s*\{(.*?)\n    \}", MH, __import__("re").S)
need(pre is not None and 'cssInjectOnce("bolt-darkcss", darkFallbackCss())' in (pre.group(1) if pre else ""),
     "the preseed injects the full sheet under bolt-darkcss at doc-start")
need('if (dkCached == null || !dkCached || darkPinnedForce(host)) {' in BA,
     "the seed gate: cached-native-dark seeds NOTHING (the beta56 "
     "no-double-dark law rides unchanged)")
need('__boltDkPre=0' in MH,
     "the seed guard's own dark-skip (a page painting dark is never seeded)")

print("C. THE startUpWebView API (the official cold-start leg)")
need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE,
     "androidx.webkit back at 1.15.0 (the beta66 revert — the beta65 "
     "bump was needed only for the removed startup API)")
need('WebViewCompat.startUpWebView' not in APP
     and 'WebViewStartUpConfig.Builder(' not in APP,
     "the startup call is REMOVED (beta66: the app-start diag block "
     "loaded the provider on main and defeated the off-thread init)")
need('"startup webview api=removed"' in APP,
     "the revert's own evidence line (once per process — beta66)")
need('"startup webview api=1 ms="' not in APP,
     "the api=1/api=0 lines are gone with the call (the beta66 revert)")
need('"startup webview api=removed"' in APP
     and '"startup webview api=1 ms="' not in APP,
     "the api=removed line replaces the api=1/api=0 pair (the beta66 "
     "revert — the provider race dies)")
need('WebPool.prewarm(BoltApp.this)' in APP,
     "the WebPool prewarm stays the cold-start damper (the fallback leg)")

print("D. THE TWO-SCHEME POOL (the scheme-miss construct dies)")
need('private static WebView spareAlt;' in WP and 'spareAltNight' in WP,
     "the second spare (the opposite-scheme slot)")
need('boolean altHit = !hit && spareAlt != null && spareAltNight == wantNight;' in WP,
     "the two-slot take: the alt serves the scheme-matched want")
need('"webview= door=spare2 scheme="' in WP,
     "the alt's construction joins the webview= family (door=spare2)")
need('"web pool shrink alt=dropped trim="' in WP,
     "the shrink-back law: onTrim>=60 drops the second spare")
need('return;   // one construction per idle window' in WP,
     "one ~300 ms construction per idle window (the pool's own cost law)")
need('take(Context real, boolean wantNight)' in WP and 'scheme-miss' in WP,
     "the scheme-truth law stays (a take wanting light NEVER takes the "
     "night spare — the honest decline)")
need('static WebView spare;' in WP,
     "the package-visible primary slot (the Robolectric context probe)")
need('nightCfgContext(appCtx, altNight)' in WP,
     "the alt is born through the same night-config resolver")

print("E. THE DEFERRED ONCREATE RESTORE (the launch diet)")
need('parseTabsMetadata(' in TM and ', aIdx, true)' in TM,
     "the active-only main pass (the ~1-5 ms critical path)")
need('private void armDeferredRestore(String staged, int aIdx)' in TM,
     "the deferred fill's arm (off-main metadata + blobs)")
need('if (bgRestorePending) { bgSaveHeld = true; return; }' in TM,
     "THE PARTIAL-LIST SAVE GATE: a save armed mid-fill never writes")
need('private void completeBgRestoreNow()' in TM,
     "the flush completion (a backgrounding mid-fill completes first)")
need('"launch deferred restore="' in TM and '" blobs="' in TM,
     "the fill's own diag line (restore=N blobs=N ms=)")
need('merged.add(live);   // the LIVE object keeps its slot' in TM,
     "the merge splices around the LIVE active tab (the phoenix law)")
need('Tab.bumpTidSeq(maxTid);' in TM and 'java.util.regex.Pattern' in TM,
     "the tid sequence lifted from the staged text (no new-tab collisions)")
need('"bolt-restore-fill"' in TM,
     "the fill thread's own name (the off-main pass)")
need('"perf launch ms="' in BA and '" restore=" + ' in BA,
     "the perf launch line keeps its breakdown legs")

print("F. THE SPECULATIVE-LOAD EVALUATION (the clean leg adopted)")
need('private void specPreconnectEngine()' in BA,
     "the engine preconnect (the omnibox-open door)")
need('WebViewFeature.PRECONNECT' in BA and 'getOrCreateProfile("default")' in BA,
     "the PRECONNECT feature gate on the default profile")
need('"spec preconnect host=" + origin + " api=1"' in BA
     and 'api=0 cls=' in BA,
     "the preconnect diag (api=1 / the refusal names its class)")
need('"spec preconnect skip reason=feature"' in BA,
     "the feature-gate's negative probe (an unsupported build names the skip)")
need('prefetchUrlAsync' not in BA and 'prerenderUrlAsync' not in BA,
     "PREFETCH + PRERENDER refused (Chromium-internal bytes the "
     "noAds/tunnel-tier guards cannot see — the brief's own guard)")
need('try { specPreconnectEngine(); } catch (Throwable ignored) {}' in BA,
     "the omnibox open arms the preconnect (the next likely host)")

print("G. THE FROZEN SET (the brief's own guards)")
need('case "fast": return 0;' in rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java"),
     "the preset table + picker (beta63/64) untouched")
need('boolean waive = !media && !visible;' in BA,
     "the waive belt + crash-guard untouched")
need('fpsFromSamples' in rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java"),
     "the beta61 fps envelope untouched")
# v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's
# direct strip for the stable native-dark verdict + its dedup-strip confirm;
# the retired settle legs took their calls with them — the LAW rides)
need(BA.count("MediaHook.darkStripJs()") == 9,
     "the NINE strip branches (the dedup's direct + confirm strips; the "
     "capability legs keep theirs — the dated re-point)")
need('## [1.4.37-beta65]' in chg85,  #   # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog entry landed at [0]")

print("H. THE VERSION PINS + THE PROBE")
need("versionCode 247" in GRADLE and 'versionName "1.4.37-beta100"' in GRADLE,
     "the version pins (219 / 1.4.37-beta100-beta72-beta71-beta70-beta69-beta68-beta66)")
need('python3 scripts/test_v1486.py || { echo "ERROR: beta65 gate failed"; exit 1; }' in REL
     and REL.find("python3 scripts/test_v1486.py") > REL.find("python3 scripts/test_v1485.py"),
     "release.sh runs this gate AFTER the beta64 gate (rung #157 — "
     "before the single 'mark gates' close)")
pr = os.path.join(ROOT, "scripts", "instant_speed_probe_beta65.py")
need(os.path.exists(pr), "the instant-speed probe rides the repo")
if os.path.exists(pr):
    r = subprocess.run([sys.executable, pr, ROOT], capture_output=True,
                       text=True, cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    print("      " + "\n      ".join(out.strip().split("\n")[-4:])[:900])
    need(r.returncode == 0,
         "the instant-speed probe is GREEN (the sheet measurement + the "
         "ledger sim + the five legs)")

print()
if FAILS:
    print("test_v1486: %d FAILURE(S)" % len(FAILS))
    sys.exit(1)
print("test_v1486: ALL GREEN — the clever-workaround round's laws hold")
