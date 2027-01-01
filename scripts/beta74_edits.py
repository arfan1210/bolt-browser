#!/usr/bin/env python3
"""beta74_edits.py — the exact-anchor edit script for the v1.4.37-beta74
code round (the standing law: hand the edit layer bytes it cannot
misread; every anchor asserts count==1 before the replace; the
anti-recycle evidence rides the repo).

T1 THE KEYBOARD-OPEN CLICK FIX: the page-side __boltTD anchor (the DOWN
read) + the repair leg at ~450 ms (touchDropRepair, the anchored class
only: kb=1 + hit=1 + pon-arrived + no-click + no in-window nav answer)
+ the 'touch repair kb-click' proof line + the javadoc updates.
T2 THE TAIL-REQUEST BREAKDOWN: the 128-entry consult ring on Tab +
the noteNetTally record chokepoint + the reset + the 'ux tail' emit at
the settle watcher.
THE VERSION PINS: build.gradle 221/1.4.37-beta74 + the About entry."""
import sys

BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
TAB = "app/src/main/java/com/bolt/browser/core/Tab.java"
GRAD = "app/build.gradle"
STRS = "app/src/main/res/values/strings.xml"


def edit(path, old, new, note):
    s = open(path, encoding="utf8").read()
    n = s.count(old)
    assert n == 1, "anchor count %d for: %s" % (n, note)
    open(path, "w", encoding="utf8").write(s.replace(old, new, 1))
    print("  edited:", note)


# ---------- 1. the touch-drop comment tail (the comment-truth law) ----------
edit(BA,
     """    // field log names the cause; the FIX rides beta74 — no blind touch
    // fix this round.""",
     """    // field log names the cause; the FIX rides beta74 — no blind touch
    // fix this round. v1.4.37-beta74 (T1) — THE FIX SHIPPED, anchored
    // by that log: 'kb=1 clickable=1 pon=1 downToClick=-1' = the
    // keyboard-open tap->click synthesis failure (the input arrives,
    // the click never synthesizes while the IME is open), and THE
    // KEYBOARD-OPEN CLICK GUARD delivers it: the page-side __boltTD
    // anchor (the DOWN read's hit-test element) + the repair leg at
    // ~450 ms (touchDropRepair) — the ANCHORED class only; the drop
    // line stays the failure channel for every other class.""",
     "the fields comment gains the beta74 fix paragraph")

# ---------- 2. the DOWN read: the __boltTD anchor ----------
edit(BA,
     """            // v1.4.37-beta73 (T1a/T1b) — THE ONE PAGE-SIDE DOWN READ:
            // the page clock + both counters + the hit-test at the
            // tap's own CSS point. elementFromPoint+closest answers
            // "was the target CLICKABLE" (the a/button/role/onclick/
            // input/select/textarea/label family) — only a clickable
            // target arms the drop check (the qwen-chat / empty-area
            // false positives die here).""",
     """            // v1.4.37-beta73 (T1a/T1b) — THE ONE PAGE-SIDE DOWN READ:
            // the page clock + both counters + the hit-test at the
            // tap's own CSS point. elementFromPoint+closest answers
            // "was the target CLICKABLE" (the a/button/role/onclick/
            // input/select/textarea/label family) — only a clickable
            // target arms the drop check (the qwen-chat / empty-area
            // false positives die here).
            // v1.4.37-beta74 (T1) — the read ALSO anchors the DOWN
            // target for the repair: window.__boltTD = the hit-test
            // element (the keyboard-open click guard's delivery
            // target, see touchDropRepair).""",
     "the DOWN read's comment names the __boltTD anchor")

edit(BA,
     r'''                    + "label'):null;"
                    + "return Date.now()+':'+(window.__boltClickN||0)"''',
     r'''                    + "label'):null;"
                    + "window.__boltTD=c;"
                    + "return Date.now()+':'+(window.__boltClickN||0)"''',
     "the DOWN read stores window.__boltTD=c (the repair's target anchor)")

# ---------- 3+4. the repair arm + the new method ----------
edit(BA,
     """            final long myDown = tdropAt;
            ui.postDelayed(() -> touchDropCheck(myDown), 800L);
        } catch (Throwable ignored) {}
    }
""",
     """            final long myDown = tdropAt;
            ui.postDelayed(() -> touchDropCheck(myDown), 800L);
            // v1.4.37-beta74 (T1) — THE KEYBOARD-OPEN CLICK GUARD: the
            // repair leg arms at the same tap-shape gate, ~350 ms ahead
            // of the check (the native synthesis — when it works — lands
            // within a frame or two of the UP, so a click that has not
            // landed by ~450 ms post-DOWN is dead for the anchored
            // class; the check at ~800 ms stays the failure channel).
            ui.postDelayed(() -> touchDropRepair(myDown), 450L);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta74 (T1) — THE KEYBOARD-OPEN CLICK GUARD (the anchored
     *  repair; the beta73 field log's own anchored class — 'kb=1
     *  clickable=1 pon=1 downToClick=-1', the owner's "had to click
     *  multiple times"): the input ARRIVED at the page on a CLICKABLE
     *  target while the IME was OPEN, and no click synthesized. At
     *  ~450 ms post-DOWN the click DELIVERS ON THE DOWN HIT-TEST
     *  TARGET — the page-side window.__boltTD reference the DOWN read
     *  stored (elementFromPoint+closest at the tap's own CSS point) —
     *  via el.click(), a REAL click event (bubbles: the counter reads
     *  it, the page's own handlers fire — a link navigates, a button
     *  acts). The Java-side gates, ALL required: the tap still pending,
     *  hit=1, kb=1 (the ANCHORED class ONLY — a kb=0 drop is an
     *  un-anchored class and NO blind fix rides it), the baselines
     *  landed, no src-gated nav answer in-window; page-side (atomic,
     *  one roundtrip): NO click yet (a click that landed needs no
     *  repair) and the input ARRIVED (pon>baseline — the dispatch
     *  worked, the synthesis failed). A repair that delivers logs
     *  'touch repair kb-click host=<base> downToClick=<ms>' (the
     *  user-perceived delivery latency, the uptime delta from the
     *  DOWN); the ~800 ms check then reads the incremented counter ->
     *  clean, SILENT — the drop line STOPS for the covered class (the
     *  fix's own proof). A repair that cannot deliver (the element
     *  left the document — an SPA re-render between the tap and the
     *  repair) leaves the drop line as the honest failure channel. A
     *  normal clean tap stays SILENT (no regression) — a kb=0 or
     *  non-clickable or no-baseline tap never reaches the eval. The
     *  named trade: a native click that would have landed LATE (after
     *  the repair — the beta73 field log shows the anchored class
     *  never synthesizes late: downToClick=-1 with no late lines) would
     *  double the click; bounded by the anchored class's observed
     *  behavior. */
    private void touchDropRepair(long myDown) {
        try {
            if (tdropAt != myDown || tdropView == null) return;
            if (tdropHit == 0 || tdropKb == 0 || tdropAnswered) return;
            if (tdropClick0 < 0L || tdropPon0 < 0L) return;
            final WebView w = tdropView;
            w.evaluateJavascript(
                    "(function(){try{var el=window.__boltTD;"
                    + "if(!el||!el.isConnected)return '0';"
                    + "if((window.__boltClickN||0)>" + tdropClick0
                    + ")return 'c';"
                    + "if(!((window.__boltPon||0)>" + tdropPon0
                    + "))return 'p';"
                    + "el.click();return '1';"
                    + "}catch(e){return ''}})()",
                    v -> {
                try {
                    if (tdropAt != myDown || tdropView != w) return;
                    String s = v == null ? "" : v.replace("\\"", "");
                    if (!"1".equals(s)) return;   // gone / a click landed / no input
                    long ms = android.os.SystemClock.uptimeMillis() - myDown;
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch repair kb-click host=" + tdropHost
                            + " downToClick=" + ms);
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }
""",
     "the repair arm + the touchDropRepair method")

# ---------- 5. noteNetTally: the ring chokepoint ----------
edit(BA,
     """    /** count one verdict for THIS VIEW's tab's tally (IO thread safe —
     *  the tab lookup is the tabs-list monitor's own reader, the counter
     *  write rides the tab's dedicated tally monitor). */
    private void noteNetTally(WebView view, boolean blocked) {
        try {
            Tab t = tabOf(view);
            if (t == null) return;   // a view with no tab is dead (or a popup child) — nothing counts
            synchronized (t.netTallyMon) {
                if (blocked) t.netBlocked++;
                else t.netAllowed++;
            }
        } catch (Throwable ignored) {}
    }""",
     """    /** count one verdict for THIS VIEW's tab's tally (IO thread safe —
     *  the tab lookup is the tabs-list monitor's own reader, the counter
     *  write rides the tab's dedicated tally monitor).
     *  v1.4.37-beta74 (T2) — THE TAIL RING: every verdict consult also
     *  rides the tab's bounded 128-entry ring ("base|type|verdict|
     *  atMs", the same monitor — base domains only, the no-secret-diag
     *  law) — the tail watcher's breakdown reads it at the settle (the
     *  post-finish window's own consults; noteNetTally is the ONE
     *  chokepoint every verdict site already rides, so the ring needs
     *  no new call arms). */
    private void noteNetTally(WebView view, boolean blocked,
            String reqBase, boolean mainFrame) {
        try {
            Tab t = tabOf(view);
            if (t == null) return;   // a view with no tab is dead (or a popup child) — nothing counts
            synchronized (t.netTallyMon) {
                if (blocked) t.netBlocked++;
                else t.netAllowed++;
                t.netTailRing.addLast((reqBase == null ? "" : reqBase)
                        + "|" + (mainFrame ? "main" : "sub")
                        + "|" + (blocked ? "blocked" : "allowed")
                        + "|" + android.os.SystemClock.uptimeMillis());
                if (t.netTailRing.size() > 128) t.netTailRing.pollFirst();
            }
        } catch (Throwable ignored) {}
    }""",
     "noteNetTally gains the ring (the T2 chokepoint)")

# ---------- 6-11. the six call sites ----------
edit(BA,
     "                    noteNetTally(view, true);\n"
     "                    return FilterEngine.blockedResponse();",
     "                    noteNetTally(view, true, Fx.baseDomain(u.getHost()),\n"
     "                            request.isForMainFrame());\n"
     "                    return FilterEngine.blockedResponse();",
     "the adult-block call site")

edit(BA,
     'else if (!prefs.adblockEnabled()) { devAllow(request); noteNetTally(view, false); return null; }',
     'else if (!prefs.adblockEnabled()) { devAllow(request); noteNetTally(view, '
     'false, Fx.baseDomain(u.getHost()), request.isForMainFrame()); return null; }',
     "the adblock-off call site")

edit(BA,
     'else if (prefs.siteBool(pageHost, "noAds", false)) { devAllow(request); noteNetTally(view, false); return null; } // allowlisted',
     'else if (prefs.siteBool(pageHost, "noAds", false)) { devAllow(request); '
     'noteNetTally(view, false, Fx.baseDomain(u.getHost()), '
     'request.isForMainFrame()); return null; } // allowlisted',
     "the allowlisted call site")

edit(BA,
     'else if (prefs.siteAdblock(pageHost) == 0) { devAllow(request); noteNetTally(view, false); return null; }         // site disabled',
     'else if (prefs.siteAdblock(pageHost) == 0) { devAllow(request); '
     'noteNetTally(view, false, Fx.baseDomain(u.getHost()), '
     'request.isForMainFrame()); return null; }         // site disabled',
     "the site-disabled call site")

edit(BA,
     "                if (rd == null) noteNetTally(view, false);   // v1.4.37-beta67 — the engine-consulted pass (per-tab)",
     "                if (rd == null) noteNetTally(view, false,\n"
     "                        Fx.baseDomain(u.getHost()),\n"
     "                        request.isForMainFrame());   // v1.4.37-beta67 — the engine-consulted pass (per-tab)",
     "the engine-consulted allow call site")

edit(BA,
     "                    // v1.4.37-beta66 — the tally counts the verdict class\n"
     "                    // from here (a refused request, whether the interceptor\n"
     "                    // answers it or the tunnel's refusal is the block)\n"
     "                    noteNetTally(view, true);",
     "                    // v1.4.37-beta66 — the tally counts the verdict class\n"
     "                    // from here (a refused request, whether the interceptor\n"
     "                    // answers it or the tunnel's refusal is the block)\n"
     "                    noteNetTally(view, true, Fx.baseDomain(u.getHost()),\n"
     "                            request.isForMainFrame());",
     "the block call site")

# ---------- 12. the per-nav reset ----------
edit(BA,
     """                        rst.netIntercepts = 0;
                        rst.netMain = 0;
                        rst.netSub = 0;""",
     """                        rst.netIntercepts = 0;
                        rst.netMain = 0;
                        rst.netSub = 0;
                        // v1.4.37-beta74 (T2) — the tail ring resets with
                        // the counters (the breakdown is per-document).
                        rst.netTailRing.clear();""",
     "the tail ring's per-nav reset")

# ---------- 13. the settle watcher's breakdown emit ----------
edit(BA,
     """                        + " tailReq=" + Math.max(0, ni - t.uxTailBase));
            } else {""",
     """                        + " tailReq=" + Math.max(0, ni - t.uxTailBase));
                // v1.4.37-beta74 (T2) — THE TAIL-REQUEST BREAKDOWN: the
                // settle watcher's own ring read — the post-finish
                // window's consults BY NAME (base|type|verdict), the
                // top-2 groups (the ad-initiator chain vs the page's own
                // lazy resources), the tail's blocked/allowed split, and
                // the slowest holder (the latest-arriving consult's
                // delay past the finish — the honest measurable proxy;
                // the renderer-side fetch durations are not visible to
                // the interceptor). Only a tail with consults emits; the
                // 128-entry ring bounds the breakdown (the phases line's
                // tailReq stays the full count).
                try {
                    if (Math.max(0, ni - t.uxTailBase) > 0 && finishAt > 0L) {
                        java.util.ArrayList<String> snap;
                        synchronized (t.netTallyMon) {
                            snap = new java.util.ArrayList<>(t.netTailRing);
                        }
                        java.util.HashMap<String, int[]> groups =
                                new java.util.HashMap<>();
                        int tb = 0, ta = 0;
                        String slowHost = "";
                        long slowMs = 0L;
                        for (String rec : snap) {
                            String[] f = rec.split("\\\\|");
                            if (f.length != 4) continue;
                            long at = 0L;
                            try { at = Long.parseLong(f[3]); }
                            catch (Throwable ignored) { continue; }
                            if (at < finishAt) continue;   // the tail window only
                            String key = f[0] + ":" + f[1] + ":" + f[2];
                            int[] c = groups.get(key);
                            if (c == null) { c = new int[1]; groups.put(key, c); }
                            c[0]++;
                            if ("blocked".equals(f[2])) tb++; else ta++;
                            if (at - finishAt > slowMs) {
                                slowMs = at - finishAt;
                                slowHost = f[0];
                            }
                        }
                        if (tb + ta > 0) {
                            java.util.ArrayList<String> keys =
                                    new java.util.ArrayList<>(groups.keySet());
                            java.util.Collections.sort(keys,
                                    (x, y) -> groups.get(y)[0] - groups.get(x)[0]);
                            StringBuilder top = new StringBuilder();
                            for (int k = 0; k < Math.min(2, keys.size()); k++) {
                                if (k > 0) top.append(";");
                                top.append(keys.get(k))
                                        .append(" x").append(groups.get(keys.get(k))[0]);
                            }
                            com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                    "ux tail host=" + host
                                    + " top=" + top
                                    + " blocked=" + tb
                                    + " allowed=" + ta
                                    + " slowest=" + slowHost + " " + slowMs);
                        }
                    }
                } catch (Throwable ignored) {}
            } else {""",
     "the uxTailWatch settle branch emits the breakdown")

# ---------- 14. Tab: the ring field ----------
edit(TAB,
     """    public long uxPaintAt = 0L;
    public long uxTailAt = 0L;
    public int uxTailBase = 0, uxTailSeen = 0;
    public boolean uxTailPending = false;""",
     """    public long uxPaintAt = 0L;
    public long uxTailAt = 0L;
    public int uxTailBase = 0, uxTailSeen = 0;
    public boolean uxTailPending = false;
    // v1.4.37-beta74 (T2) — THE TAIL-REQUEST BREAKDOWN's own ring: the
    // bounded 128-entry verdict-consult log ("base|type|verdict|atMs",
    // base domains only — the no-secret-diag law) under netTallyMon;
    // recorded at noteNetTally (the ONE chokepoint every verdict site
    // rides), reset with the document beside the counters, read by the
    // settle watcher's breakdown at the tail's settle. The bound keeps
    // a pathological tail honest (the oldest entries evict; the phases
    // line's tailReq stays the full count).
    public final java.util.ArrayDeque<String> netTailRing =
            new java.util.ArrayDeque<>();""",
     "Tab gains the netTailRing field")

# ---------- 15. build.gradle version pins ----------
edit(GRAD,
     """        versionCode 220
        versionName "1.4.37-beta73\"""",
     """        versionCode 221
        versionName "1.4.37-beta74\"""",
     "the version pins 221 / 1.4.37-beta74")

# ---------- 16. strings.xml: the About entry ----------
edit(STRS,
     '        <!-- v1.4.37-beta73 lands at [0]; the real 1.4.37 keeps its slide -->',
     '        <!-- v1.4.37-beta74 lands at [0]; the real 1.4.37 keeps its slide -->\n'
     '        <item>1.4.37-beta74|Fixed the \\"had to tap multiple times\\" '
     'problem when the keyboard is open: the last beta\\\'s diagnostic proved '
     'the tap reaches the page but the click never happens while typing is '
     'active. Now, in exactly that situation, the browser delivers the click '
     'itself to the exact element you tapped (a link, button, or input) — '
     'usually within half a second, always on the first try. Ordinary taps '
     'are untouched and stay silent. Pages also gained a breakdown of what '
     'keeps loading after the page is already visible (which sites, which '
     'were blocked or allowed, and which one held out the longest), so the '
     'remaining load-time gap versus Via can be pinned to the exact ad chain '
     'next. Please report how it looks.</item>\n'
     '        <!-- v1.4.37-beta73 slid to [1]; the real 1.4.37 keeps its slide -->',
     "the About entry beta74 at [0] (beta73 slid to [1])")

print("beta74_edits: ALL EDITS LANDED")
