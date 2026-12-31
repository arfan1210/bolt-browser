#!/usr/bin/env python3
"""test_v1490.py — the v1.4.37-beta69 gate (THE ADBLOCK CONSULT FIX;
rung #161, counted from the run_gates extraction — 160 live before this
round). The owner's 08:02 beta68 field log: Bolt 70 s — and the beta68
measurement WORKED: 'net consult host=dhakatribune.com intercepts=152
blocked=0 allowed=0' (github 197, cricinfo 44, qwen 43, youtube 10) —
shouldInterceptRequest IS consulted (the entry counter fires) but NOT
ONE request reached the verdict tally: the silent catch-all swallowed
an exception for EVERY request and returned null (allow, uncounted) —
NO block, NO tally. The prime suspect, code-anchored: pageHost =
Fx.hostOf(view.getUrl() != null ? view.getUrl() : activeTab().url) —
view.getUrl() is a UI-THREAD-ONLY WebView getter and the activeTab().url
fallback NPEs mid-switch; shouldInterceptRequest runs on the IO THREAD.
Under non-Fast the tunnel masked it; under Fast the interceptor is the
only block surface — hence nothing ever blocked on Fast, and the ad-heavy
finish gap (dhakatribune commit=779 dark=1290 ready=15924: usable at
~1.3 s, finish 15.5 s of unblocked ads).

THE FIX (T1): pageHost derives from tabOf(view).url (thread-safe — the
entry counter's own reader), fallback the request's own URL; NO
view.getUrl()/activeTab() on the IO thread; the silent catch becomes
the NAMED catch ('net consult ERR host=<base> n=<n> ex=<ClassName>' once
per host per session, the counter bounded at 128 hosts); the
verdict/block logic BYTE-IDENTICAL. T2 the ux-nav baseline guard (unset
start -> commit=-1 finish=-1 ready=-1, the median skipped — the github
finish=39884739 garbage class dies). T3 usable= beside ready= (max
(commit, dark) + the 400 ms stability window — the first-usable point).
RED->GREEN (scripts/adblock_consult_probe_beta69.py): RED exit-1-by-
design on the pristine beta68 tree (the thrower + the silent catch +
the unguarded garbage line) / GREEN here."""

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
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file
REL = rd("scripts/release.sh")

print("A. T1 — THE CONSULT FIX (the interceptor survives the IO thread)")
need('Tab consultTab = tabOf(view);' in BA
     and 'String pageHost = Fx.hostOf(consultTab != null && consultTab.url != null' in BA
     and '? consultTab.url : url);' in BA,
     "pageHost derives from the OWNING TAB's tracked url (tabOf — the "
     "tabs-monitor reader the entry counter already rode; thread-safe), "
     "fallback the request's own URL")
need('view.getUrl() != null ? view.getUrl() : activeTab().url' not in BA,
     "the IO-thread thrower is GONE from the main interceptor (NO "
     "view.getUrl()/activeTab() on the IO thread — the round's law)")
need('} catch (Throwable consultEx) {' in BA
     and 'noteConsultErr(consultEx, request);' in BA,
     "the silent catch-all is DEAD — the named catch rides (the "
     "residual throw can never hide again)")
need('"net consult ERR host="' in BA and '" n=" + n' in BA
     and '" ex=" + (t == null ? "null"' in BA
     and 't.getClass().getSimpleName()' in BA,
     "'net consult ERR host=<base> n=<n> ex=<ClassName>' — the named "
     "line (the exception CLASS, once per host per session)")
need('consultErrCounts' in BA
     and 'if (consultErrCounts.size() >= 128) return;' in BA
     and 'synchronized (consultErrCounts)' in BA
     and 'fire = (n == 1);' in BA,
     "the bounded per-host counter (128-host cap, its own monitor, the "
     "once-per-host fire rule — additive diag only)")
need(BA.count('noteConsultErr(') == 2,
     "noteConsultErr: 1 definition + the catch's 1 call — the counter "
     "has no other caller (the catch is the sole writer)")

print("B. THE BYTE-IDENTICAL LAW (the verdict chain untouched by the fix)")
need('String rd = FilterEngine.get().verdict(url, pageHost, type, siteRules);' in BA,
     "the verdict call byte-identical (it was never reached on beta68 — "
     "now it is)")
need('ct.netIntercepts++' in BA
     and 'if (request.isForMainFrame()) ct.netMain++;' in BA,
     "the entry counter block byte-identical (the beta68 truth layer "
     "rides unchanged)")
need('if (carriesBody) return null;' in BA
     and 'String method = null;' in BA
     and 'boolean carriesBody = method != null' in BA,
     "the body-carrier law byte-identical (the frozen set)")
need('prefs.siteAdblock(pageHost) == 1' in BA
     and 'prefs.siteBool(pageHost, "noAds", false)' in BA
     and 'prefs.siteAdblock(pageHost) == 0' in BA,
     "the site-prefs chain byte-identical (the pageHost source moved — "
     "the scoping itself unchanged)")
need('return rd.isEmpty() ? FilterEngine.blockedResponse(type)' in BA
     and ': redirectResponse(rd);' in BA,
     "the block arms byte-identical (the poison response + the "
     "redirect resource — never touched)")
need('String pageHost = Fx.hostOf(v.getUrl() != null ? v.getUrl() : "");' in BA,
     "the popup child's network pass UNTOUCHED this round (the honest "
     "out-of-scope record — a separate, unmeasured surface; its own "
     "IO-thread getUrl shape is the named beta70 candidate, pinned here "
     "so the next round SEES it rather than silently drifting)")

print("C. T2 — THE UX-NAV BASELINE GUARD (the diag's own corpse)")
need('boolean noBase = uxStartAt <= 0L;' in BA,
     "the baseline guard's own flag (unset start = no committed "
     "baseline — the prefetch/restore class)")
need('noBase || uxCommitAt <= 0L ? -1' in BA
     and 'noBase || uxFinishAt <= 0L ? -1' in BA
     and '(noBase ? "-1" : (timeout ? "timeout"' in BA,
     "the -1 arms (commit=-1 finish=-1 ready=-1 — never "
     "uptimeMillis()-0 garbage)")
need('if (!timeout && !noBase) {' in BA,
     "the median feed skipped for a no-baseline nav (a src=none "
     "prefetch never pollutes uxReadyMed)")

print("D. T3 — THE usable= POINT (the first-usable instant)")
need('" usable=" + usableD' in BA,
     "the usable= field rides beside ready= (the line gains the "
     "first-usable point)")
need('usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L;' in BA
     and 'long usableD = -1L;' in BA
     and 'if (!noBase && uxCommitAt > 0L) {' in BA,
     "usable = max(commit, dark) + the 400 ms stability window; -1 when "
     "the baseline is unset or the page never committed")

print("E. THE FROZEN SET (spot pins) — the fix touched NOTHING else")
# beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
need('"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"' in FE and 'in(FAST_SET, key)' in FE,
     "Fast still carries EasyList (beta66)")
need('listsFingerprint' in FE and 'sb.append("preset=")' in FE,
     "the preset fingerprint + the unchanged-skip law stay")
need('tunnel fastpath=1' in BA,
     "the tunnel fast-path law (Fast) stays")
need('private static WebView spareAlt;' in WP,
     "the two-scheme pool stays")
need('"startup webview api=removed"' in APP,
     "the beta66 startup revert stays whole")
need('"dark dedup "' in BA and 'darkDedupLogged' in BA,
     "the beta67 dedup stays whole")
need(BA.count('noteUxDark(') == 16,
     "the 15 dark-mutation stamps + the definition stay (the flash "
     "law's own set)")
need('e2Allowed = pe.darkEngineE2()' in TAB
     and '!nativeDarkVerdict(c, url)' in TAB,
     "the E2 swap ships GATED (beta70 re-point: the device-leg law — "
     "the debug toggle + the native-dark verdict gate; OFF keeps the "
     "byte-identical E1 opt-out — the desktop lab could never prove it "
     "blind, the beta67 record stands honored)")

print("F. THE VERSION PINS + THE WIRING")
need('versionCode 261' in GRADLE
     and 'versionName "1.4.37-beta114"' in GRADLE,
     "versionCode 261 / versionName 1.4.37-beta114")
need(CHG.find("## [1.4.37-beta69]") != -1  # v1.4.37-beta85 re-point (2026-12-27): the beta-entry pin rides CHANGELOG.md now — the About array is STABLE-ONLY (the array retirement law); the entries' ORDER lives in the full history file (newest section first)
     and CHG.find("## [1.4.37-beta69]") < CHG.find("## [1.4.37-beta68]"),
     "the About changelog order (beta69 at [0], beta68 slid to [1])")
need('test_v1490.py' in REL,
     "this gate is wired into release.sh (rung #161 — 160 live before)")

print("G. THE PROBE")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/adblock_consult_probe_beta69.py")],
                   capture_output=True, text=True)
tail = "\n".join((r.stdout + r.stderr).strip().split("\n")[-2:])
print(tail)
need(r.returncode == 0,
     "the adblock-consult probe is GREEN (the tab-derived pageHost + "
     "the named catch + the baseline guard + usable=; the swallow "
     "corpse + the garbage class both transcribed dead)")

print()
if FAILS:
    print("test_v1490: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1490: ALL GREEN — the adblock consult fix (the "
      "interceptor survives the IO thread; the verdict reaches the "
      "tally; the swallow is named, the garbage guarded, usable= rides "
      "beside ready=) — rung #161")
