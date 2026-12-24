#!/usr/bin/env python3
# scripts/beta68_edits3.py — BrowserActivity.java part 2 of 2:
# the trigger stamps, the onPageStarted reset + attribution, the commit
# stamp, the finish block (consult line + poll arm), the interceptor
# entry counter, the summary keys, and every dark-mutation stamp.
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

BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"

# ---- 1. dispatchTouchEvent DOWN: the user's clock stamp ----
sub(BA,
    """            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                armTouchLatencyProbe();
            }""",
    """            if (act == android.view.MotionEvent.ACTION_DOWN) {
                com.bolt.browser.core.WebPool.noteTouchActive(true);
                armTouchLatencyProbe();
                // v1.4.37-beta68 (T1) — the ux-nav attribution's DOWN
                // stamp (the user's clock; a fresh stamp on the ACTIVE
                // tab's own view reads src=tap at onPageStarted).
                uxLastDownAt = android.os.SystemClock.uptimeMillis();
            }""")

# ---- 2. shouldOverrideUrlLoading tail: the LINK trigger stamp ----
sub(BA,
    """            try { armCosmeticDocStart(view, url); } catch (Throwable ignored) {}
            // v1.4.37-beta28 (P1b) — the userscript doc-start rides the
            // SAME door
            try { armUserscriptsDocStart(view, url); } catch (Throwable ignored) {}
            return false;""",
    """            // v1.4.37-beta68 (T1) — the ux-nav LINK trigger stamp (the
            // explicit funnel beat a bare DOWN for attribution — this
            // door fires for link taps, form submits and JS redirects
            // alike; the stamp is the nav's own trigger instant).
            try {
                if (url.startsWith("http") ) {
                    uxTrigAt = android.os.SystemClock.uptimeMillis();
                    uxTrigSrc = 2;
                    uxTrigView = view;
                }
            } catch (Throwable ignored) {}
            try { armCosmeticDocStart(view, url); } catch (Throwable ignored) {}
            // v1.4.37-beta28 (P1b) — the userscript doc-start rides the
            // SAME door
            try { armUserscriptsDocStart(view, url); } catch (Throwable ignored) {}
            return false;""")

# ---- 3. loadInTab: the TYPED trigger stamp ----
sub(BA,
    """    protected void loadInTab(String input) {
        if (input == null || input.trim().isEmpty()) return;
        String url = resolveInput(input.trim());
        Tab t = activeTab();""",
    """    protected void loadInTab(String input) {
        if (input == null || input.trim().isEmpty()) return;
        String url = resolveInput(input.trim());
        Tab t = activeTab();
        // v1.4.37-beta68 (T1) — the ux-nav TYPED trigger stamp (the
        // omnibox GO funnel; view-agnostic — the fromHome rebuild swaps
        // the view under the load).
        try {
            uxTrigAt = android.os.SystemClock.uptimeMillis();
            uxTrigSrc = 3;
            uxTrigView = null;
        } catch (Throwable ignored) {}""")

# ---- 4. the restore door: the RESTORE trigger stamp ----
sub(BA,
    """                    boolean restored = false;
                    try { restored = t.restoreHist(w); } catch (Throwable ignored) {}""",
    """                    // v1.4.37-beta68 (T1) — the ux-nav RESTORE trigger
                    // stamp (the tab-history rebuild door — warm and
                    // cold restores both stamp; the rebuilt page's own
                    // trigger instant).
                    try {
                        uxTrigAt = android.os.SystemClock.uptimeMillis();
                        uxTrigSrc = 4;
                        uxTrigView = w;
                    } catch (Throwable ignored) {}
                    boolean restored = false;
                    try { restored = t.restoreHist(w); } catch (Throwable ignored) {}""")

# ---- 5. onPageStarted: the reset + the attribution ladder ----
sub(BA,
    """                Tab rst = tabOf(view);
                if (rst != null) {
                    synchronized (rst.netTallyMon) {
                        rst.netBlocked = 0;
                        rst.netAllowed = 0;
                    }
                }""",
    """                Tab rst = tabOf(view);
                if (rst != null) {
                    // v1.4.37-beta68 (T1) — snapshot the previous
                    // document's ux state BEFORE the reset (an
                    // un-emitted doc with a finish force-emits its
                    // timeout line at THIS start — no nav's truth dies
                    // silently; the snapshot keeps the old numbers
                    // honest while the fields roll to the new doc).
                    long oTap = 0L, oStart = 0L, oCommit = 0L, oFinish = 0L, oDark = 0L;
                    int oSrc = 0, oFlashes = 0, oEmitted = 0, oNb = 0, oNa = 0;
                    synchronized (rst.netTallyMon) {
                        oTap = rst.uxTapAt; oStart = rst.uxStartAt;
                        oCommit = rst.uxCommitAt; oFinish = rst.uxFinishAt;
                        oDark = rst.uxDarkAt; oSrc = rst.uxSrc;
                        oFlashes = rst.uxFlashes; oEmitted = rst.uxEmitted;
                        oNb = rst.netBlocked; oNa = rst.netAllowed;
                        rst.netBlocked = 0;
                        rst.netAllowed = 0;
                        // v1.4.37-beta68 (T2) — the RAW consult counters
                        // reset with the tally (per page; counted at the
                        // interceptor's ENTRY — the 0/0-vs-bypass
                        // discriminator's own truth).
                        rst.netIntercepts = 0;
                        rst.netMain = 0;
                        rst.netSub = 0;
                        // the new document's timeline starts here
                        rst.uxEmitted = 0;
                        rst.uxTapAt = 0L;
                        rst.uxStartAt = android.os.SystemClock.uptimeMillis();
                        rst.uxCommitAt = 0L;
                        rst.uxFinishAt = 0L;
                        rst.uxDarkAt = 0L;
                        rst.uxDarkFam = 0;
                        rst.uxSeenA = false;
                        rst.uxSeenS = false;
                        rst.uxFlashes = 0;
                        rst.uxSrc = 0;
                        // THE ATTRIBUTION LADDER (the freshest wins): an
                        // EXPLICIT funnel stamp within ~2.5 s whose view
                        // matches (or is view-agnostic) -> that src; else
                        // a fresh DOWN (<=1.2 s) when the starting view IS
                        // the active tab's own -> src=tap; else src=none
                        // (a JS/redirect/meta nav — the honest fifth
                        // value; the deltas read from the nav's own
                        // start, tap=0 start=0, so the tap-latency
                        // numbers are never poisoned).
                        long now2 = android.os.SystemClock.uptimeMillis();
                        if (uxTrigAt > 0L && now2 - uxTrigAt <= 2500L
                                && (uxTrigView == null || uxTrigView == view)) {
                            rst.uxSrc = uxTrigSrc;
                            rst.uxTapAt = uxTrigAt;
                        } else if (uxLastDownAt > 0L
                                && now2 - uxLastDownAt <= 1200L) {
                            Tab at2 = activeTab();
                            if (at2 != null && at2.web == view) {
                                rst.uxSrc = 1;
                                rst.uxTapAt = uxLastDownAt;
                            }
                        }
                        if (rst.uxSrc == 0) rst.uxTapAt = 0L;   // none: start is the reference
                    }
                    if (oFinish > 0L && oEmitted == 0) {
                        emitUxNavVals(rst, oTap, oStart, oCommit, oFinish, oDark,
                                oSrc, oFlashes, oNb, oNa, true);
                    }
                }""")
print("PART 2b-1 DONE")
