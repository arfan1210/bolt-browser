#!/usr/bin/env python3
"""adblock_consult_probe_beta69.py — the v1.4.37-beta69 RED->GREEN
instrument (THE ADBLOCK CONSULT FIX; the brain's brief, MAINTAINER
ee3b015). The beta68 measurement caught the bug: the consult counter
fires (intercepts=152/197) but blocked=0 AND allowed=0 — every request
returned BEFORE the verdict via the silent catch-all. The prime
suspect, code-anchored: pageHost = view.getUrl() (UI-thread-only) /
activeTab().url (NPE mid-switch) on the WebView IO thread.

RED (the pristine beta68 tree): the thrower rides (the IO-thread
derivation), the catch is SILENT (no ERR line can name a residual
throw), no baseline guard (the github finish=39884739 garbage class),
no usable= — the probe exits 1 BY DESIGN (a tree with the corpse is a
failing tree; the transcript names the corpse leg by leg).
GREEN (this tree): the tab-derived pageHost (tabOf — the entry
counter's own thread-safe reader), the named catch
('net consult ERR host= n= ex=<ClassName>' once per host per session,
bounded), the baseline guard (never uptimeMillis()-0), usable= beside
ready= — plus the SIMS: the swallow corpse vs the fixed consult path
(the verdict REACHES the tally; blocked>0 on the ad fixture), the ERR
naming, the baseline guard's -1s + the skipped median, the usable
arithmetic (the dhakatribune numbers).

THE CONSULT SIM (tree-independent — the probe's own transcription of
the live Java, the beta57 fake-clock-door pattern): every scenario
drives the SAME path the interceptor rides (the entry counter, the
pageHost derivation, the verdict, the tally)."""

import os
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
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")

# the feature marker owns the tree detection (the recovery_probe_beta66
# law: a version-literal probe breaks on every later tree)
is69 = ('Tab consultTab = tabOf(view);' in BA and 'noteConsultErr' in BA)
TREE = "beta69" if is69 else "beta68"

# ============================================================
# 1. THE FIX WIRING (static — GREEN here / RED on beta68)
# ============================================================
print("== 1. THE CONSULT FIX (T1) — tree=%s ==" % TREE)
if is69:
    need('Tab consultTab = tabOf(view);' in BA
         and 'String pageHost = Fx.hostOf(consultTab != null && consultTab.url != null' in BA
         and '? consultTab.url : url);' in BA,
         "1 GREEN: pageHost derives from the OWNING TAB's tracked url "
         "(tabOf — the tabs-monitor reader the entry counter already "
         "rode; thread-safe), fallback the request's own URL")
    need('view.getUrl() != null ? view.getUrl() : activeTab().url' not in BA,
         "1 GREEN: the IO-thread thrower is GONE from the main interceptor "
         "(NO view.getUrl()/activeTab() on the IO thread — the round's law)")
    need('} catch (Throwable consultEx) {' in BA
         and 'noteConsultErr(consultEx, request);' in BA,
         "1 GREEN: the silent catch-all is DEAD — the named catch rides "
         "(the residual throw names itself)")
    need('"net consult ERR host="' in BA and '" n=" + n' in BA
         and '" ex="' in BA and 't.getClass().getSimpleName()' in BA,
         "1 GREEN: 'net consult ERR host=<base> n=<n> ex=<ClassName>' — "
         "the exception CLASS named")
    need('consultErrCounts' in BA and 'size() >= 128' in BA
         and 'synchronized (consultErrCounts)' in BA,
         "1 GREEN: the bounded per-host counter (128-host cap, its own "
         "monitor — a pathological page cannot grow it)")
    need('String rd = FilterEngine.get().verdict(url, pageHost, type, siteRules);' in BA
         and 'ct.netIntercepts++' in BA
         and 'if (carriesBody) return null;' in BA,
         "1 GREEN: the verdict chain BYTE-IDENTICAL (the fix moved only "
         "the pageHost source + the catch diag; the body-carrier law and "
         "the entry counter untouched)")
else:
    need('view.getUrl() != null ? view.getUrl() : activeTab().url' in BA,
         "1 RED (beta68): the IO-thread pageHost derivation rides — the "
         "thrower (every verdict dies at this line)")
    need('noteConsultErr' not in BA and 'net consult ERR' not in BA,
         "1 RED (beta68): the catch is SILENT — no ERR line can ever name "
         "the swallow (the 152-intercepts/0-blocked corpse is unnameable)")
    need('usable=' not in BA and 'noBase' not in BA,
         "1 RED (beta68): no baseline guard, no usable= — the "
         "finish=39884739 garbage class rides unguarded")

print("== 2. THE UX-NAV GUARDS (T2/T3) — tree=%s ==" % TREE)
if is69:
    need('boolean noBase = uxStartAt <= 0L;' in BA
         and 'noBase || uxCommitAt <= 0L ? -1' in BA
         and 'noBase || uxFinishAt <= 0L ? -1' in BA
         and '(noBase ? "-1" : (timeout ? "timeout"' in BA,
         "2 GREEN: the baseline guard — unset start reads -1s (never "
         "uptimeMillis()-0 garbage)")
    need('if (!timeout && !noBase) {' in BA,
         "2 GREEN: the median feed skipped for a no-baseline nav (a "
         "src=none prefetch never pollutes uxReadyMed)")
    need('" usable=" + usableD' in BA
         and 'Math.max(uxCommitAt, uxDarkAt) - ref) + 400L' in BA
         and 'if (!noBase && uxCommitAt > 0L) {' in BA,
         "2 GREEN: usable= = max(commit, dark) + the 400 ms stability "
         "window beside ready= (-1 when no base or no commit)")
else:
    need('boolean noBase' not in BA and '" usable=" + usableD' not in BA,
         "2 RED (beta68): neither guard rides — the diag's own corpse "
         "(the github garbage line) still emits")

# ============================================================
# 3. THE CONSULT SIM (tree-independent — the arithmetic law)
# ============================================================
print("== 3. THE CONSULT SIM (the fake-clock transcription) ==")

U = 0


def now():
    return U


class View:
    def __init__(self, name, tab):
        self.name = name
        self.tab = tab          # the OWNING tab (tabOf(view) reads this)
        self.ui_thread_only = True   # getUrl() may only answer on the UI thread


class Tab:
    def __init__(self, url):
        self.url = url
        self.netIntercepts = 0
        self.netBlocked = 0
        self.netAllowed = 0


def tab_of(view):
    """the transcription of tabOf(view) — the tabs-monitor reader, safe
    from ANY thread (the beta68 entry counter already rode it)."""
    return view.tab


class UIThreadOnly(Exception):
    pass


def view_getUrl(view, on_io_thread):
    """the transcription of view.getUrl() — the UI-thread-only WebView
    getter: on the IO thread it THROWS (the beta68 corpse's thrower)."""
    if on_io_thread and view.ui_thread_only:
        raise UIThreadOnly()
    return view.tab.url


def active_tab_or_none(tabs, mid_switch):
    """the transcription of activeTab() — tm.current(); NPEs (None) mid-
    switch when current() is null."""
    if mid_switch:
        return None
    return tabs[0]


def page_host_OLD(view, tabs, mid_switch, on_io_thread):
    """the beta68 derivation — the thrower: view.getUrl() (UI-thread-
    only) with the activeTab().url fallback that NPEs mid-switch. A
    getUrl() THROW aborts the WHOLE line straight to the outer catch
    (the interceptor's catch-all) — the fallback only runs when
    getUrl() answers null."""
    gu = view_getUrl(view, on_io_thread)   # may THROW (the outer catch)
    if gu is None:                        # the null case -> the fallback
        at = active_tab_or_none(tabs, mid_switch)
        if at is None:
            raise TypeError("NPE: activeTab().url mid-switch")
        gu = at.url
    return gu.split("/")[2]


def page_host_NEW(view, request_url):
    """the beta69 derivation — tabOf(view).url (thread-safe), fallback
    the request's own URL."""
    t = tab_of(view)
    src = (t is not None and t.url is not None) and t.url or request_url
    return src.split("/")[2] if "://" in src else ""


# --- 3a. THE SWALLOW CORPSE (the beta68 field log, transcribed) ---
tab = Tab("https://www.dhakatribune.com/articles/1")
view = View("main", tab)
blocked = allowed = 0
swallowed = 0
err_lines = []
for i in range(152):     # the 152 subresource consults (the field log)
    tab.netIntercepts += 1
    try:
        ph = page_host_OLD(view, [tab], False, on_io_thread=True)
        # (the verdict would run here — it NEVER did on beta68)
        allowed += 1
    except Exception:
        swallowed += 1   # the silent catch: return null (allow, uncounted)
        continue
need(tab.netIntercepts == 152 and blocked == 0 and allowed == 0,
     "3a: the OLD path transcribed — intercepts=152 blocked=0 allowed=0 "
     "(every verdict died BEFORE the tally; the beta68 corpse exact)")
need(swallowed == 152,
     "3a: all 152 swallowed by the catch-all (the silent return null — "
     "no block, no tally)")

# --- 3b. the NAMED catch (the residual throw names itself, once per
#          host per session, bounded) ---
consult_err_counts = {}
err_lines = []


def note_consult_err(exc, request_url):
    base = request_url.split("/")[2].split(".")[-2] if "://" in request_url else "(unknown)"
    c = consult_err_counts.get(base)
    if c is None:
        if len(consult_err_counts) >= 128:
            return
        c = [0]
        consult_err_counts[base] = c
    c[0] += 1
    if c[0] == 1:
        err_lines.append("net consult ERR host=%s n=1 ex=%s"
                         % (base, type(exc).__name__))


for i in range(197):     # the github field count, one host
    try:
        ph = page_host_OLD(view, [tab], False, on_io_thread=True)
    except Exception as e:
        note_consult_err(e, "https://github.com/x.js")
        continue
need(len(err_lines) == 1 and err_lines[0].startswith("net consult ERR host=github n=1 ex=")
     and "UIThreadOnly" in err_lines[0],
     "3b: the NAMED catch — ONE line per host per session, the exception "
     "CLASS named (197 throws -> 1 line: 'net consult ERR host=github "
     "n=1 ex=UIThreadOnly')")
need(len(consult_err_counts) == 1 and consult_err_counts["github"][0] == 197,
     "3b: the bounded counter counts on (197 for the host; the line fired "
     "once — the consult line's intercepts= carries the scale)")

# --- 3c. THE FIXED CONSULT PATH (the verdict REACHES the tally) ---
AD_RULES_HOSTS = {"doubleclick.net", "googlesyndication.com",
                   "googleads.g.doubleclick.net", "adservice.google.com"}


def verdict(request_url, page_host):
    """the transcription of the verdict call's HOST-ROOT core (||host^
    rules — the EasyList display-ad core the Fast preset carries): the
    request's own host on the block list reads rd='' (a plain block)."""
    req_host = request_url.split("/")[2]
    base = ".".join(req_host.split(".")[-2:])
    if req_host in AD_RULES_HOSTS or base in AD_RULES_HOSTS:
        return ""      # block
    return None        # allow


def consult_NEW(view, request_url):
    """the beta69 interceptor's path, transcribed end-to-end: the entry
    counter -> the tab-derived pageHost (NO UI-thread read) -> the
    verdict -> the tally."""
    t = tab_of(view)
    if t is not None:
        t.netIntercepts += 1
    ph = page_host_NEW(view, request_url)
    rd = verdict(request_url, ph)
    if t is not None:
        if rd is None:
            t.netAllowed += 1
        else:
            t.netBlocked += 1
    return rd


tab2 = Tab("https://example-ad-page.com/index")
view2 = View("main", tab2)
for req in ("https://securepubads.doubleclick.net/tag/js/gpt.js",
            "https://pagead2.googlesyndication.com/pagead/js/ads.js",
            "https://cdn.example-ad-page.com/app.js"):
    consult_NEW(view2, req)
need(tab2.netIntercepts == 3 and tab2.netBlocked == 2
     and tab2.netAllowed == 1,
     "3c: the FIXED path — the verdict REACHES the tally (intercepts=3 "
     "blocked=2 allowed=1; the ad fixture blocks, the first-party "
     "resource allows)")
need(tab2.netBlocked > 0,
     "3c: blocked>0 on the ad fixture (the ad-probe verification read "
     "the brief demands — doubleclick/googlesyndication blocked)")

# --- 3d. the mid-switch NPE the OLD fallback rode (killed by construction) ---
# the null-getUrl leg: the fallback runs -> activeTab() NPEs mid-switch
null_view = View("main", tab2)
null_view.ui_thread_only = False
null_view.get_url_null = True


def view_getUrl_null(view, on_io_thread):
    if getattr(view, "get_url_null", False):
        return None
    return view_getUrl(view, on_io_thread)


_orig_page_host_OLD = page_host_OLD


def page_host_OLD_null(view, tabs, mid_switch, on_io_thread):
    gu = view_getUrl_null(view, on_io_thread)
    if gu is None:
        at = active_tab_or_none(tabs, mid_switch)
        if at is None:
            raise TypeError("NPE: activeTab().url mid-switch")
        gu = at.url
    return gu.split("/")[2]


raised = False
try:
    ph = page_host_OLD_null(null_view, [tab2], True, on_io_thread=True)
except TypeError:
    raised = True
need(raised,
     "3d: the OLD activeTab().url fallback NPEs mid-switch (current() "
     "null — the second thrower of the beta68 corpse)")
# the throw leg: getUrl() throwing on the IO thread aborts the whole
# line to the outer catch (the FIRST thrower — the 3a swallow)
raised2 = False
try:
    ph = page_host_OLD(view2, [tab2], False, on_io_thread=True)
except UIThreadOnly:
    raised2 = True
need(raised2,
     "3d: the OLD getUrl() throw aborts the whole pageHost line (the "
     "outer catch-all — never the ternary's own fallback)")
ph2 = page_host_NEW(view2, "https://securepubads.doubleclick.net/x.js")
need(ph2 == "example-ad-page.com",
     "3d: the NEW derivation reads the OWNING tab's url mid-switch too "
     "(the active-tab race is gone by construction)")

# --- 3e. THE BASELINE GUARD (the github corpse class) ---
def emit_line_OLD(uxTapAt, uxStartAt, uxCommitAt, uxFinishAt, uxDarkAt,
                  now_ms):
    ref = uxTapAt if uxTapAt > 0 else uxStartAt
    return dict(
        start=max(0, uxStartAt - ref),
        commit=(uxCommitAt - ref) if uxCommitAt > 0 else -1,
        finish=(uxFinishAt - ref) if uxFinishAt > 0 else -1,
        dark=(uxDarkAt - ref) if uxDarkAt > 0 else 0,
        ready=now_ms - ref)


def emit_line_NEW(uxTapAt, uxStartAt, uxCommitAt, uxFinishAt, uxDarkAt,
                  now_ms, timeout=False):
    ref = uxTapAt if uxTapAt > 0 else uxStartAt
    no_base = uxStartAt <= 0
    usable = -1
    if not no_base and uxCommitAt > 0:
        usable = max(0, max(uxCommitAt, uxDarkAt) - ref) + 400
    return dict(
        start=max(0, uxStartAt - ref),
        commit=-1 if (no_base or uxCommitAt <= 0) else max(0, uxCommitAt - ref),
        finish=-1 if (no_base or uxFinishAt <= 0) else max(0, uxFinishAt - ref),
        dark=(-1 if no_base and uxDarkAt > 0 else 0) if no_base
             else ((uxDarkAt - ref) if uxDarkAt > 0 else 0),
        usable=usable,
        ready="-1" if no_base else ("timeout" if timeout else now_ms - ref))


# the github field corpse: src=none tap=0 start=0 commit=-1
# finish=39884739 ready=39885139 (uptimeMillis()-0 garbage)
old = emit_line_OLD(0, 0, 0, 39884739, 0, 39885139)
need(old["finish"] == 39884739 and old["ready"] == 39885139,
     "3e: the OLD builder on the no-baseline nav — finish/ready read "
     "uptimeMillis()-0 (the ~11 hours of garbage, transcribed)")
new = emit_line_NEW(0, 0, 0, 39884739, 0, 39885139)
need(new["commit"] == -1 and new["finish"] == -1 and new["ready"] == "-1"
     and new["dark"] == 0 and new["usable"] == -1,
     "3e: the NEW guard — commit=-1 finish=-1 ready=-1 (never a garbage "
     "delta; the honest no-baseline line)")

median_vals = []


def feed_median(timeout, no_base, ready_ms):
    if not timeout and not no_base:
        median_vals.append(ready_ms)


feed_median(False, True, 39885139)
feed_median(False, False, 1575)
need(median_vals == [1575],
     "3e: the median feed SKIPPED for the no-baseline nav (the prefetch "
     "never pollutes uxReadyMed; the honest nav feeds)")

# --- 3f. the usable= arithmetic (the dhakatribune field numbers) ---
# tap-> commit=779 dark=1290 finish=15479 ready=15924 (the field log)
d = emit_line_NEW(1050, 1120, 1829, 16529, 2340, 16524 + 400)
need(d["commit"] == 779 and d["finish"] == 15479 and d["dark"] == 1290,
     "3f: the deltas hold (tap=1050: commit=779 finish=15479 dark=1290 — "
     "the dhakatribune field line transcribed)")
need(d["usable"] == 1690,
     "3f: usable = max(commit, dark) + 400 = 1690 (the FIRST-usable "
     "point — the page is visually ready at ~1.3 s while finish rides "
     "the unblocked ad tail)")
need(d["ready"] == 16524 - 1050 + 400,
     "3f: ready stays the all-resources point (max(finish, dark) + the "
     "400 ms stability — the owner's fully-loaded stopwatch unchanged)")
d2 = emit_line_NEW(1050, 1120, 0, 16529, 2340, 16924, timeout=True)
need(d2["usable"] == -1 and d2["ready"] == "timeout",
     "3f: an uncommitted page reads usable=-1 (the visual anchor is "
     "commit); the timeout arm unchanged")
d3 = emit_line_NEW(0, 0, 0, 39884739, 0, 39885139)
need(d3["usable"] == -1,
     "3f: a no-baseline nav reads usable=-1 (never garbage)")

# ============================================================
# 4. THE VERSION PINS
# ============================================================
print("== 4. THE VERSION PINS ==")
if is69:
    need('versionCode 264' in GRADLE
         and 'versionName "1.4.37-beta117"' in GRADLE,
         "V GREEN: versionCode 264 / versionName 1.4.37-beta117")
    need('## [1.4.37-beta69]' in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
         and chg85.find("## [1.4.37-beta69]") < chg85.find("## [1.4.37-beta68]"),
         "V GREEN: the About changelog's beta69 entry at [0]")
else:
    need('versionCode 215' in GRADLE,
         "V RED (beta68): versionCode 215 (the pristine RED tree)")

print()
if FAILS:
    print("adblock_consult_probe_beta69: %d FAILURE(S) — tree=%s"
          % (len(FAILS), TREE))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
if not is69:
    print("adblock_consult_probe_beta69: RED confirmed — tree=%s (the "
          "consult corpse: the IO-thread pageHost thrower + the silent "
          "catch-all + the unguarded garbage line — named leg by leg "
          "above)" % TREE)
    sys.exit(1)
print("adblock_consult_probe_beta69: ALL GREEN — the adblock consult "
      "fix (the tab-derived pageHost + the named catch + the baseline "
      "guard + usable=) — tree=%s" % TREE)
