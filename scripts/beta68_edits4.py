#!/usr/bin/env python3
# scripts/beta68_edits4.py — BrowserActivity.java part 3: reshape
# emitUxNav into the parametrized core (the supersede line needs the OLD
# doc's snapshot), the commit/finish stamps, the consult line, the
# interceptor entry counter, the summary keys, and every dark stamp.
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

# ---- 1. reshape emitUxNav: wrapper + the parametrized core ----
sub(BA,
    """    private void emitUxNav(Tab t, WebView w, boolean timeout) {
        try {
            if (t == null) return;
            synchronized (t.netTallyMon) {
                if (t.uxEmitted != 0) return;   // once per document
                t.uxEmitted = 1;
            }
            long now = android.os.SystemClock.uptimeMillis();
            long ref = t.uxTapAt > 0L ? t.uxTapAt : t.uxStartAt;
            int nb = 0, na = 0;
            synchronized (t.netTallyMon) { nb = t.netBlocked; na = t.netAllowed; }""",
    """    private void emitUxNav(Tab t, WebView w, boolean timeout) {
        try {
            if (t == null) return;
            long sTap = 0L, sStart = 0L, sCommit = 0L, sFinish = 0L, sDark = 0L;
            int sSrc = 0, sFlashes = 0, nb = 0, na = 0;
            synchronized (t.netTallyMon) {
                if (t.uxEmitted != 0) return;   // once per document
                t.uxEmitted = 1;
                sTap = t.uxTapAt; sStart = t.uxStartAt; sCommit = t.uxCommitAt;
                sFinish = t.uxFinishAt; sDark = t.uxDarkAt;
                sSrc = t.uxSrc; sFlashes = t.uxFlashes;
                nb = t.netBlocked; na = t.netAllowed;
            }
            emitUxNavVals(t, sTap, sStart, sCommit, sFinish, sDark,
                    sSrc, sFlashes, nb, na, timeout);
        } catch (Throwable ignored) {}
    }

    /** the timeline line's own builder — parameterized so BOTH callers
     *  read honestly: the normal path passes the tab's live fields; the
     *  SUPERSEDED path (a newer nav interrupted an un-emitted doc)
     *  passes the snapshot taken before the reset. The timeout arm
     *  emits ready=timeout (the finish+2 s fallback / the supersede). */
    private void emitUxNavVals(Tab t, long uxTapAt, long uxStartAt, long uxCommitAt,
            long uxFinishAt, long uxDarkAt, int uxSrc, int uxFlashes,
            int nb, int na, boolean timeout) {
        try {
            if (t == null) return;
            long now = android.os.SystemClock.uptimeMillis();
            long ref = uxTapAt > 0L ? uxTapAt : uxStartAt;""")

# the body's tail (srcWord/line/stats) now rides in emitUxNavVals — close it
sub(BA,
    """            // the summary aggregates (the standing stats)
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
    }""",
    """            // the summary aggregates (the standing stats)
            try {
                statMax("uxFlashMax", uxFlashes);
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

# fix the line's field reads inside what is now emitUxNavVals
sub(BA,
    """                    + " src=" + srcWord
                    + " tap=0"
                    + " start=" + Math.max(0L, t.uxStartAt - ref)
                    + " commit=" + (t.uxCommitAt > 0L ? Math.max(0L, t.uxCommitAt - ref) : -1)
                    + " finish=" + (t.uxFinishAt > 0L ? Math.max(0L, t.uxFinishAt - ref) : -1)
                    + " dark=" + (t.uxDarkAt > 0L ? Math.max(0L, t.uxDarkAt - ref) : 0)""",
    """                    + " src=" + srcWord
                    + " tap=0"
                    + " start=" + Math.max(0L, uxStartAt - ref)
                    + " commit=" + (uxCommitAt > 0L ? Math.max(0L, uxCommitAt - ref) : -1)
                    + " finish=" + (uxFinishAt > 0L ? Math.max(0L, uxFinishAt - ref) : -1)
                    + " dark=" + (uxDarkAt > 0L ? Math.max(0L, uxDarkAt - ref) : 0)""")
sub(BA,
    """            String srcWord = "none";
            if (t.uxSrc == 1) srcWord = "tap";
            else if (t.uxSrc == 2) srcWord = "link";
            else if (t.uxSrc == 3) srcWord = "typed";
            else if (t.uxSrc == 4) srcWord = "restore";""",
    """            String srcWord = "none";
            if (uxSrc == 1) srcWord = "tap";
            else if (uxSrc == 2) srcWord = "link";
            else if (uxSrc == 3) srcWord = "typed";
            else if (uxSrc == 4) srcWord = "restore";""")
sub(BA,
    """                    + " flashes=" + t.uxFlashes
                    + " blocked=" + nb + " allowed=" + na);""",
    """                    + " flashes=" + uxFlashes
                    + " blocked=" + nb + " allowed=" + na);""")
# the uxPollReady reference to emitUxNav stays valid (wrapper kept)

print("PART 3-1 DONE")
