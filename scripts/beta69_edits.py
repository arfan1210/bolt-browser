#!/usr/bin/env python3
# scripts/beta69_edits.py — v1.4.37-beta69 (THE ADBLOCK CONSULT FIX — the
# beta68 measurement CAUGHT the bug: intercepts fire (152/197) but
# blocked=0 AND allowed=0 = an exception swallows every verdict before it
# counts; the ad-heavy finish gap). The edits:
#  T1 (headline) the interceptor survives the IO thread: pageHost derives
#     from tabOf(view).url (thread-safe — the entry counter already rides
#     tabOf), fallback the request's own URL; NO view.getUrl()/activeTab()
#     on the IO thread. The silent catch-all becomes the NAMED catch:
#     'net consult ERR host= n= ex=<ClassName>' once per host per session
#     (bounded). The verdict/block logic is byte-identical (never reached
#     before — now it is).
#  T2 the ux-nav baseline guard: a prefetch/restore nav with unset
#     start/commit emits commit=-1 finish=-1 ready=-1 (never
#     uptimeMillis()-0 garbage) and never pollutes uxReadyMed.
#  T3 'usable=<ms>' = max(commit, dark) + the 400 ms stability window,
#     beside 'ready=' (the first-usable point vs all-resources).
# Every edit rides an EXACT anchor from the live tree (the anti-misread
# law). ADDITIVE-ONLY diff outside the one dead derivation line + the
# one silent catch (the fix's own two moves).
import sys

def sub(path, old, new, count=1):
    with open(path, 'r', encoding='utf-8') as f:
        s = f.read()
    n = s.count(old)
    if n < count:
        print("ANCHOR-MISS in %s (%d found, need %d): %r" % (path, n, count, old[:70]))
        sys.exit(1)
    s = s.replace(old, new, count)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)
    print("ok %s (%d hits)" % (path, n))

BASE = "app/src/main/java/com/bolt/browser/"
BA = BASE + "ui/BrowserActivity.java"

# ============ 1. T1a — THE PAGEHOST DERIVATION (the IO-thread law) ============
sub(BA,
    """                if (carriesBody) return null;   // the body-carrier law, enforced
                String pageHost = Fx.hostOf(view.getUrl() != null ? view.getUrl() : activeTab().url);""",
    """                if (carriesBody) return null;   // the body-carrier law, enforced
                // v1.4.37-beta69 (T1) — THE CONSULT FIX: this method runs
                // on the WebView IO THREAD and the old derivation read
                // view.getUrl() (a UI-thread-only WebView getter) with
                // the activeTab().url fallback that NPEs mid-switch — the
                // throw fell to the silent catch-all and returned null
                // for EVERY request: no verdict, no tally, no block (the
                // beta68 corpse: intercepts=152 blocked=0 allowed=0 —
                // the ad-heavy finish gap). pageHost now derives from
                // the OWNING TAB's tracked url (tabOf is the tabs-list
                // monitor's own reader, thread-safe — the entry counter
                // already rides it), falling back to the request's own
                // URL when the view has no tab yet (the nav racing its
                // own tab wiring). NO view.getUrl()/activeTab() on the
                // IO thread — the law this round writes.
                Tab consultTab = tabOf(view);
                String pageHost = Fx.hostOf(consultTab != null && consultTab.url != null
                        ? consultTab.url : url);""")

# ============ 2. T1b — THE NAMED CATCH (the silent swallow dies) ============
sub(BA,
    """                    return rd.isEmpty() ? FilterEngine.blockedResponse(type)
                            : redirectResponse(rd);
                }
            } catch (Throwable ignored) {}
            return null;""",
    """                    return rd.isEmpty() ? FilterEngine.blockedResponse(type)
                            : redirectResponse(rd);
                }
            } catch (Throwable consultEx) {
                // v1.4.37-beta69 (T1) — THE NAMED CATCH: the silent
                // swallow that hid the beta68 corpse (an exception
                // between the entry counter and the verdict returned
                // null for every request — no block, no tally) can
                // never hide again: the residual throw NAMES itself,
                // once per host per session, the counter bounded.
                noteConsultErr(consultEx, request);
            }
            return null;""")

# ============ 3. the bounded counter field (beside tunnelFastLogged) ============
sub(BA,
    """    private final java.util.HashSet<String> tunnelFastLogged =
            new java.util.HashSet<>();""",
    """    private final java.util.HashSet<String> tunnelFastLogged =
            new java.util.HashSet<>();

    // v1.4.37-beta69 (T1) — THE CONSULT CATCH COUNTER (the named-catch
    // law's own state): per-host counts of swallowed interceptor
    // exceptions, bounded at 128 hosts (a pathological page cannot
    // grow it), read under its own monitor (the IO thread is the only
    // writer — shouldInterceptRequest's catch is the sole caller).
    private final java.util.HashMap<String, int[]> consultErrCounts =
            new java.util.HashMap<>();""")

# ============ 4. the noteConsultErr helper (beside noteNetTally) ============
sub(BA,
    """    private void noteNetTally(WebView view, boolean blocked) {
        try {
            Tab t = tabOf(view);
            if (t == null) return;   // a view with no tab is dead (or a popup child) — nothing counts
            synchronized (t.netTallyMon) {
                if (blocked) t.netBlocked++;
                else t.netAllowed++;
            }
        } catch (Throwable ignored) {}
    }""",
    """    private void noteNetTally(WebView view, boolean blocked) {
        try {
            Tab t = tabOf(view);
            if (t == null) return;   // a view with no tab is dead (or a popup child) — nothing counts
            synchronized (t.netTallyMon) {
                if (blocked) t.netBlocked++;
                else t.netAllowed++;
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta69 (T1) — THE NAMED CONSULT CATCH: 'net consult ERR
     *  host=<base> n=<n> ex=<ClassName>' — once per host per session,
     *  the residual interceptor throw NAMES itself (the silent swallow
     *  that hid the beta68 corpse — every verdict dead before the tally
     *  — dies with this line). host= is the throwing REQUEST's base
     *  domain (the page's own host may be exactly what the dead
     *  derivation could not read; the privacy law holds — base domain
     *  only); n= the per-host count at the fire instant (1 — the first
     *  occurrence names it; the count rides on bounded for any later
     *  round to surface); ex= the exception's class. Bounded (the host
     *  map caps at 128); IO-thread safe (the map's own monitor + the
     *  never-throwing Diag.log); never itself throws (the catch's
     *  catch). */
    private void noteConsultErr(Throwable t, WebResourceRequest request) {
        try {
            String base = "(unknown)";
            try {
                base = com.bolt.browser.util.Fx.baseDomain(
                        com.bolt.browser.util.Fx.hostOf(request.getUrl().toString()));
            } catch (Throwable ignored) {}
            if (base == null || base.isEmpty()) base = "(unknown)";
            int n = 0;
            boolean fire = false;
            synchronized (consultErrCounts) {
                int[] c = consultErrCounts.get(base);
                if (c == null) {
                    if (consultErrCounts.size() >= 128) return;   // the bounded law
                    c = new int[1];
                    consultErrCounts.put(base, c);
                }
                c[0]++;
                n = c[0];
                fire = (n == 1);   // ONCE per host per session
            }
            if (fire) {
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "net consult ERR host=" + base
                        + " n=" + n
                        + " ex=" + (t == null ? "null"
                                : t.getClass().getSimpleName()));
            }
        } catch (Throwable ignored) {}
    }""")

# ============ 5. T2 + T3 — the baseline guard + usable= (emitUxNavVals) ====
sub(BA,
    """        try {
            if (t == null) return;
            long now = android.os.SystemClock.uptimeMillis();
            long ref = uxTapAt > 0L ? uxTapAt : uxStartAt;
            String srcWord = "none";""",
    """        try {
            if (t == null) return;
            long now = android.os.SystemClock.uptimeMillis();
            long ref = uxTapAt > 0L ? uxTapAt : uxStartAt;
            // v1.4.37-beta69 (T2) — THE BASELINE GUARD: a prefetch or
            // restore nav with NO committed start leaves uxStartAt=0, so
            // ref=0 and every delta reads uptimeMillis()-0 (the github
            // corpse: finish=39884739 — ~11 hours of garbage). With the
            // baseline unset the phase deltas read -1 (never a garbage
            // delta) and the median feed is SKIPPED (a src=none
            // prefetch must never pollute uxReadyMed).
            boolean noBase = uxStartAt <= 0L;
            // v1.4.37-beta69 (T3) — THE FIRST-USABLE POINT: usable =
            // max(commit, dark) + the 400 ms stability window — the
            // visually-usable instant beside the all-resources ready= (a
            // page is USABLE at ~1.3 s while finish rides the unblocked
            // ad tail); -1 when the baseline is unset or the page never
            // committed.
            long usableD = -1L;
            if (!noBase && uxCommitAt > 0L) {
                usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L;
            }
            String srcWord = "none";""")

sub(BA,
    """                    + " commit=" + (uxCommitAt > 0L ? Math.max(0L, uxCommitAt - ref) : -1)
                    + " finish=" + (uxFinishAt > 0L ? Math.max(0L, uxFinishAt - ref) : -1)
                    + " dark=" + (uxDarkAt > 0L ? Math.max(0L, uxDarkAt - ref) : 0)
                    + " ready=" + (timeout ? "timeout"
                            : String.valueOf(Math.max(0L, now - ref)))""",
    """                    + " commit=" + (noBase || uxCommitAt <= 0L ? -1
                            : Math.max(0L, uxCommitAt - ref))
                    + " finish=" + (noBase || uxFinishAt <= 0L ? -1
                            : Math.max(0L, uxFinishAt - ref))
                    + " dark=" + (noBase ? (uxDarkAt > 0L ? -1 : 0)
                            : (uxDarkAt > 0L ? Math.max(0L, uxDarkAt - ref) : 0))
                    + " usable=" + usableD
                    + " ready=" + (noBase ? "-1" : (timeout ? "timeout"
                            : String.valueOf(Math.max(0L, now - ref))))""")

sub(BA,
    """                statMax("uxFlashMax", uxFlashes);
                statAdd("uxBlockedTot", nb);
                if (!timeout) {""",
    """                statMax("uxFlashMax", uxFlashes);
                statAdd("uxBlockedTot", nb);
                if (!timeout && !noBase) {   // the baseline guard rides the median""")

# ============ 6. the version pins (build.gradle) ============
sub("app/build.gradle",
    """        versionCode 215
        versionName "1.4.37-beta68\"""",
    """        versionCode 216
        versionName "1.4.37-beta69\"""")

# ============ 7. the About slide (strings.xml — beta69 lands at [0]) ============
sub("app/src/main/res/values/strings.xml",
    """        <!-- v1.4.37-beta68 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta68|The measurement round:""",
    """        <!-- v1.4.37-beta69 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta69|The ad-block repair: the measurements from the last release caught a real bug — Bolt's ad blocker was being consulted on every request of a page but a silent crash meant it never actually answered, so nothing was ever blocked. Ads, trackers and their slow third-party scripts all loaded on ad-heavy sites — the reason some pages felt ready in about a second but kept loading for fifteen. The check now runs where it belongs (on the thread it is allowed to), so blocking works again from the first page you open, and any future failure of this kind will name itself in the diagnostics instead of dying silently. The navigation timing line gained honesty fixes too: pages that load in the background (prefetches) no longer report nonsense timings, and a new "usable" mark tells you when a page became visually ready — distinct from when every last resource finished arriving.</item>
        <!-- v1.4.37-beta68 lands at [1]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta68|The measurement round:""")

print("PART 1 DONE")
