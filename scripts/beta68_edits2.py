#!/usr/bin/env python3
# scripts/beta68_edits2.py — BrowserActivity.java, part 1 of 2:
# the activity fields, the noteUxDark/uxPollReady/emitUxNav methods,
# the trigger stamps (tap/link/typed/restore), the onPageStarted reset +
# attribution, the commit stamp, the finish block (consult line + poll arm),
# the interceptor entry counter, the summary keys.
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

# ---- A. the activity-level ux fields (the attribution ladder's state) ----
sub(BA,
    "    private volatile int[] lastPolicyCounts = new int[4];",
    """    private volatile int[] lastPolicyCounts = new int[4];
    // v1.4.37-beta68 (T1) — THE UX-NAV ATTRIBUTION STATE (additive diag
    // only). uxLastDownAt stamps every ACTION_DOWN (the user's clock);
    // uxTrigAt/Src/View stamp the explicit nav funnels (link = the
    // shouldOverrideUrlLoading fall-through, typed = the omnibox
    // loadInTab funnel, restore = the tab-history rebuild door) — the
    // LATEST explicit stamp fresh within ~2.5 s of onPageStarted wins
    // the attribution, else a fresh DOWN (<=1.2 s) on the ACTIVE tab's
    // own view reads src=tap, else src=none (a JS/redirect/meta nav with
    // no user trigger — the honest fifth value; its deltas read from the
    // nav's own start so the tap-latency numbers are never poisoned).
    // uxReadyVals carries the session's emitted ready deltas for the
    // summary's uxReadyMed (capped 256, oldest dropped).
    private volatile long uxLastDownAt = 0L;
    private volatile long uxTrigAt = 0L;
    private volatile int uxTrigSrc = 0;      // 0 none, 1 tap, 2 link, 3 typed, 4 restore
    private volatile WebView uxTrigView = null;
    private final java.util.ArrayList<Integer> uxReadyVals = new java.util.ArrayList<>();""")

# ---- B. the three ux methods after noteNetTally ----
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

    // ================= v1.4.37-beta68 (T1) — THE UX-NAV TIMELINE =================
    // ADDITIVE diagnostics only: every method below stamps fields, reads
    // counters and logs — NOT ONE decision anywhere changes. The
    // brief's own law: "ADDITIVE diag, no behavior change."

    /** ONE dark mutation for THIS VIEW's tab: family A (the sheet goes
     *  on — the seed, the force, the dedup light re-assert, the fs
     *  restore) or family S (the sheet goes off — native-site, the
     *  settle-strip, the late-flip, the theme-watch, the spa-native,
     *  the dedup native-dark strip, the clear). A mutation that
     *  RE-ENTERS a family already seen this document is one FLASH (the
     *  apply->strip->apply the owner named; A->S->A reads 1,
     *  A->S->A->S reads 2, the first application is not a flash).
     *  uxDarkAt is the document's LAST-mutation clock the ready
     *  window restarts from. If the document already FINISHED, the
     *  ready poll re-arms (a mutation after finish extends the
     *  stability window). UI thread only (the dark decisions and the
     *  JS callbacks all land here). */
    private void noteUxDark(WebView w, boolean applyFamily) {
        try {
            if (w == null) return;
            Tab t = tabOf(w);
            if (t == null) return;
            synchronized (t.netTallyMon) {
                if (applyFamily) {
                    if (t.uxSeenA) t.uxFlashes++;
                    t.uxSeenA = true;
                    t.uxDarkFam = 1;
                } else {
                    if (t.uxSeenS) t.uxFlashes++;
                    t.uxSeenS = true;
                    t.uxDarkFam = 2;
                }
                t.uxDarkAt = android.os.SystemClock.uptimeMillis();
            }
            if (t.uxFinishAt > 0L && t.uxEmitted == 0) uxPollReady(t, w);
        } catch (Throwable ignored) {}
    }

    /** the ready poll: the visually-usable point is max(finish,
     *  last-dark) + ~400 ms with NO further dark mutation (every
     *  mutation re-arms from its own instant). The 2 s fallback is
     *  anchored at the FINISH (an oscillating page reads its own name —
     *  ready=timeout — and the poll always terminates; a newer
     *  navigation superseding an un-emitted one force-emits the timeout
     *  line at its own start). Self-reposting on the ui handler, one
     *  pending poll per emission at most (guarded by the emit state). */
    private void uxPollReady(final Tab t, final WebView w) {
        try {
            if (t == null || w == null) return;
            if (t.uxEmitted != 0) return;          // already emitted for this doc
            if (t.uxFinishAt <= 0L) return;          // nothing to be ready FOR yet
            final long now = android.os.SystemClock.uptimeMillis();
            final long base = Math.max(t.uxFinishAt, t.uxDarkAt);
            final long deadline = t.uxFinishAt + 2000L;
            if (now >= base + 400L) {
                emitUxNav(t, w, false);
            } else if (now >= deadline) {
                emitUxNav(t, w, true);
            } else {
                final long wait = Math.min(base + 400L, deadline) - now;
                ui.postDelayed(() -> uxPollReady(t, w), Math.max(20L, wait));
            }
        } catch (Throwable ignored) {}
    }

    /** the ONE timeline line (the round's headline): every ms a delta
     *  from the tap; ready=timeout marks the finish+2 s fallback;
     *  blocked/allowed read the tab's own tally AT ready. Also feeds
     *  the summary aggregates (uxReadyMed/uxFlashMax/uxBlockedTot). */
    private void emitUxNav(Tab t, WebView w, boolean timeout) {
        try {
            if (t == null) return;
            synchronized (t.netTallyMon) {
                if (t.uxEmitted != 0) return;   // once per document
                t.uxEmitted = 1;
            }
            long now = android.os.SystemClock.uptimeMillis();
            long ref = t.uxTapAt > 0L ? t.uxTapAt : t.uxStartAt;
            int nb = 0, na = 0;
            synchronized (t.netTallyMon) { nb = t.netBlocked; na = t.netAllowed; }
            String srcWord = "none";
            if (t.uxSrc == 1) srcWord = "tap";
            else if (t.uxSrc == 2) srcWord = "link";
            else if (t.uxSrc == 3) srcWord = "typed";
            else if (t.uxSrc == 4) srcWord = "restore";
            Diag.log(BrowserActivity.this, "ux nav host="
                    + com.bolt.browser.util.Fx.baseDomain(
                            com.bolt.browser.util.Fx.hostOf(
                                    t.url == null ? "" : t.url))
                    + " src=" + srcWord
                    + " tap=0"
                    + " start=" + Math.max(0L, t.uxStartAt - ref)
                    + " commit=" + (t.uxCommitAt > 0L ? Math.max(0L, t.uxCommitAt - ref) : -1)
                    + " finish=" + (t.uxFinishAt > 0L ? Math.max(0L, t.uxFinishAt - ref) : -1)
                    + " dark=" + (t.uxDarkAt > 0L ? Math.max(0L, t.uxDarkAt - ref) : 0)
                    + " ready=" + (timeout ? "timeout"
                            : String.valueOf(Math.max(0L, now - ref)))
                    + " flashes=" + t.uxFlashes
                    + " blocked=" + nb + " allowed=" + na);
            // the summary aggregates (the standing stats)
            try {
                statMax("uxFlashMax", t.uxFlashes);
                statAdd("uxBlockedTot", nb);
                if (!timeout) {
                    synchronized (uxReadyVals) {
                        uxReadyVals.add((int) Math.max(0L, Math.min(now - ref, 60_000L)));
                        if (uxReadyVals.size() > 256) uxReadyVals.remove(0);
                    }
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }""")

print("PART 2a DONE")
