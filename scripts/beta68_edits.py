#!/usr/bin/env python3
# scripts/beta68_edits.py — v1.4.37-beta68 (THE REAL-IMPACT MEASUREMENT ROUND)
# ADDITIVE diagnostics only (zero behavior change):
#  T1 the 'ux nav' per-nav timeline (tap->start->commit->finish->dark->ready,
#     flash counter, blocked/allowed at ready, the summary aggregates).
#  T2 the raw shouldInterceptRequest consult counter ('net consult').
# Every edit rides an EXACT anchor from the live tree (the anti-misread law).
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

# ============ 1. Tab.java — the per-tab UX fields (the beta67 per-tab law) ====
sub(BASE + "core/Tab.java",
    """    public int netBlocked = 0;
    public int netAllowed = 0;
    public final Object netTallyMon = new Object();""",
    """    public int netBlocked = 0;
    public int netAllowed = 0;
    public final Object netTallyMon = new Object();
    // v1.4.37-beta68 (T1) — THE UX-NAV TIMELINE FIELDS (the real-impact
    // measurement round; ADDITIVE diag only — nothing here gates any
    // decision). Per-tab, per-document: uxTapAt is the attributed
    // trigger instant (tap/link/typed/restore; the start instant when
    // unattributed), uxStartAt/uxCommitAt/uxFinishAt the WebView
    // callback instants, uxDarkAt the LAST dark mutation for the
    // document, uxDarkFam/uxSeenA/uxSeenS/uxFlashes the reversal
    // counter's own state (a mutation re-entering an already-seen
    // family is one flash — the apply->strip->apply the owner named),
    // uxEmitted the once-per-document emit guard. netIntercepts/
    // netMain/netSub (T2) are the RAW shouldInterceptRequest counters —
    // counted at the method ENTRY (every invocation, before any early
    // return), reset at the tab's own start, read at its own finish.
    // The IO thread mutates the consult counters under the same
    // netTallyMon the verdict counters ride; the UX fields touch only
    // the UI thread (the dark decisions and JS callbacks all land there).
    public long uxTapAt = 0L;
    public long uxStartAt = 0L;
    public long uxCommitAt = 0L;
    public long uxFinishAt = 0L;
    public long uxDarkAt = 0L;
    public int uxDarkFam = 0;            // 0 none, 1 apply family, 2 strip family
    public boolean uxSeenA = false, uxSeenS = false;
    public int uxFlashes = 0;
    public int uxEmitted = 0;
    public int netIntercepts = 0, netMain = 0, netSub = 0;""")

# ============ 2. DiagSummary.java — the median helper (PURE, gate-compiled) ====
sub(BASE + "util/DiagSummary.java",
    """    /** the percentile of a sample array (sorted copy; linear scan —""",
    """    /** v1.4.37-beta68 (T1) — the MEDIAN of the session's ux-nav ready
     *  deltas (the number the owner's stopwatch actually feels — the
     *  summary's uxReadyMed key). PURE math on a sorted copy; null when
     *  there are no samples. The even-length middle averages the two
     *  center values (rounded), the odd length reads the center itself. */
    public static Integer median(int[] samples) {
        try {
            if (samples == null || samples.length == 0) return null;
            java.util.Arrays.sort(samples);
            int n = samples.length;
            if (n % 2 == 1) return samples[n / 2];
            return (int) Math.round((samples[n / 2 - 1] + samples[n / 2]) / 2.0);
        } catch (Throwable t) {
            return null;
        }
    }

    /** the percentile of a sample array (sorted copy; linear scan —
     * 512 samples max, trivial). Returns int[2] = {p50, p95}; null
     * when there are no samples. */""")

# ============ 3. build.gradle — the version pins 214 -> 215 ====================
sub("app/build.gradle",
    '        versionCode 214\n        versionName "1.4.37-beta67"',
    '        versionCode 215\n        versionName "1.4.37-beta68"')

# ============ 4. strings.xml — the About slide (beta68 at [0]) ==================
sub("app/src/main/res/values/strings.xml",
    """        <!-- v1.4.37-beta67 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta67|The efficiency round:""",
    """        <!-- v1.4.37-beta68 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta68|The measurement round: Bolt now records what you actually experience when you open a link. Every navigation logs one timeline line — from the tap itself to the page being fully loaded, usable and stable: how long until the page starts arriving, until content is visible, until it finishes loading, until the dark-mode treatment settles, and until everything is quiet for good (that last number is what your stopwatch actually feels). It also counts the dark-mode flashes per page (the applied-then-removed-then-applied-again flicker you reported) and reads the ad-blocking totals on the same line. A second new line counts how many times the ad-blocker is actually consulted per page (with the split between the page itself and its sub-resources) — so the next round can tell whether an ad that got through slipped past the filter rules or was never checked at all. This release changes no behavior; it measures, so the next fixes aim at the real gap.</item>
        <!-- v1.4.37-beta67 lands at [1]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta67|The efficiency round:""")
print("PART 1 DONE")
