#!/usr/bin/env python3
"""beta71_edits.py — v1.4.37-beta71 THE LOAD-INDICATOR ROBUSTNESS ROUND's
exact-anchor edits (the brain's beta71 brief, applied verbatim; the
anti-recycle evidence — every anchor asserts itself once against the live
file before the edit lands).

T1 (a) uxPollBar: the start-anchored watchdog + the first-usable clamp.
T1 (b) deferLoadBar: the identical clamp (the guards STAY).
T1 (c) the START-ARM in onPageStarted's per-nav reset.
T1 (d) the immediate-hide completion mark at BOTH doors.
T1 (e) completeLoadBar: the watchdog kind named.
T2 the tcpix hot-path retirement (the method stays).
+ versionCode 218 / versionName 1.4.37-beta71 + the About [0] slide."""
import sys

BA_P = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
GR_P = "app/build.gradle"
ST_P = "app/src/main/res/values/strings.xml"


def edit(path, old, new, name):
    src = open(path, encoding="utf8").read()
    if old not in src:
        if new in src:
            print(f"skip [{name}] (already applied)")
            return
        print(f"ANCHOR MISSING [{name}] in {path}")
        sys.exit(1)
    if src.count(old) != 1:
        print(f"ANCHOR NOT UNIQUE ({src.count(old)}x) [{name}] in {path}")
        sys.exit(1)
    open(path, "w", encoding="utf8").write(src.replace(old, new, 1))
    print(f"ok  [{name}] {path}")


# ---- T1 (a): uxPollBar — the brief's start-anchored body, verbatim ----
edit(BA_P,
     """            if (t.uxBarAt != 0L) return;           // completed for this doc
            if (t.uxCommitAt <= 0L) return;        // never committed — armed at commit
            final long now = android.os.SystemClock.uptimeMillis();
            final long base = Math.max(t.uxCommitAt, t.uxDarkAt);
            final long deadline = Math.max(
                    (t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L,
                    t.uxStartAt + 12000L);
            if (now >= base + 400L) {
                completeLoadBar(t, w, "usable");
            } else if (now >= deadline) {
                completeLoadBar(t, w, "timeout");
            } else {
                final long wait = Math.min(base + 400L, deadline) - now;
                ui.postDelayed(() -> uxPollBar(t, w), Math.max(20L, wait));
            }""",
     """            if (t.uxBarAt != 0L) return;           // completed for this doc
            if (t.uxStartAt <= 0L) return;         // beta71: anchor at START, not commit
            final long now = android.os.SystemClock.uptimeMillis();
            // beta71 T1 FIRST-USABLE LAW: usable anchors at the FIRST commit; a late
            // dark correction (the 2.5 s re-probe / confirm touch) never pushes it past
            // commit + 1200 ms (the first-settle window). With NO commit-visible (the
            // SPA/redirect strand class) base anchors at START so the hard deadline is
            // ALWAYS reachable - the bar never strands.
            final long commit = t.uxCommitAt;
            final long base = commit > 0L
                    ? Math.max(commit, Math.min(t.uxDarkAt, commit + 1200L))
                    : t.uxStartAt;
            final long deadline = Math.max(
                    (t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L,
                    t.uxStartAt + 12000L);
            if (commit > 0L && now >= base + 400L) {
                completeLoadBar(t, w, "usable");
            } else if (now >= deadline) {
                completeLoadBar(t, w, commit > 0L ? "timeout" : "watchdog");
            } else {
                final long target = commit > 0L ? Math.min(base + 400L, deadline) : deadline;
                ui.postDelayed(() -> uxPollBar(t, w), Math.max(20L, target - now));
            }""",
     "T1a-uxPollBar-body")

# ---- T1 (a) javadoc rider: the robust-bar law on the record ----
edit(BA_P,
     """     *  handler, one pending poll per document at most (the uxBarAt
     *  guard). */""",
     """     *  handler, one pending poll per document at most (the uxBarAt
     *  guard).
     *  v1.4.37-beta71 (T1) — THE ROBUST BAR: the poll anchors at START
     *  (the SPA/redirect strand class — the owner's bmd read commit=-1,
     *  no bar line ever; the deadline is ALWAYS reachable, commit or
     *  not); the FIRST-USABLE CLAMP caps the dark settle at commit+1200
     *  (the 2.5 s late re-probe no longer delays the bar); the deadline
     *  completes bar=timeout (committed, slow) or bar=watchdog (the
     *  commit-less backstop class). */""",
     "T1a-uxPollBar-javadoc")

# ---- T1 (b): deferLoadBar — the identical clamp (guards STAY) ----
edit(BA_P,
     """            final long now = android.os.SystemClock.uptimeMillis();
            final long base = Math.max(t.uxCommitAt, t.uxDarkAt);
            return now < base + 400L;                  // usable still in the future""",
     """            final long now = android.os.SystemClock.uptimeMillis();
            // beta71 T1: the first-usable clamp — a late dark correction never
            // pushes the deferral's usable past commit+1200 (the same law as
            // uxPollBar's base; commit>0 is guaranteed by the guard above).
            final long base = Math.max(t.uxCommitAt, Math.min(t.uxDarkAt, t.uxCommitAt + 1200L));
            return now < base + 400L;                  // usable still in the future""",
     "T1b-deferLoadBar-clamp")

# ---- T1 (b) javadoc rider: the clamped usable point ----
edit(BA_P,
     """     *  progress-100 / finish paths: defer the visual hide ONLY while
     *  the ACTIVE tab's own load has a committed baseline and its
     *  usable point (max(commit, dark) + ~400 ms) is still in the
     *  future.""",
     """     *  progress-100 / finish paths: defer the visual hide ONLY while
     *  the ACTIVE tab's own load has a committed baseline and its
     *  usable point (max(commit, min(dark, commit+1200)) + ~400 ms —
     *  the beta71 first-usable clamp) is still in the future.""",
     "T1b-deferLoadBar-javadoc")

# ---- T1 (c): the START-ARM (onPageStarted's per-nav reset) ----
edit(BA_P,
     """                        if (rst.uxSrc == 0) rst.uxTapAt = 0L;   // none: start is the reference
                    }
                    if (oFinish > 0L && oEmitted == 0) {""",
     """                        if (rst.uxSrc == 0) rst.uxTapAt = 0L;   // none: start is the reference
                    }
                    // beta71 T1: the watchdog arms at START — the deadline
                    // is reachable even if onPageCommitVisible never fires
                    // (the poll's base anchors at uxStartAt until the commit).
                    uxPollBar(rst, view);
                    if (oFinish > 0L && oEmitted == 0) {""",
     "T1c-start-arm")

# ---- T1 (d): the immediate-hide mark — the progress-100 door ----
edit(BA_P,
     """                } else {
                    vProgress.setVisibility(View.GONE);
                }""",
     """                } else {
                    vProgress.setVisibility(View.GONE);
                    // v1.4.37-beta71 (T1d) — the immediate-hide completion
                    // mark: the old path hid the bar visually; under the
                    // start-armed watchdog a pending poll would otherwise
                    // run on to its deadline and complete its diag AFTER
                    // the visual hide. When the hiding tab is the active
                    // tab's own load the mark stops the poll here; a
                    // background tab's hide stays byte-identical (no mark).
                    if (pt != null && pt == activeTab() && pt.web == view) {
                        synchronized (pt.netTallyMon) {
                            if (pt.uxBarAt == 0L)
                                pt.uxBarAt = android.os.SystemClock.uptimeMillis();
                        }
                    }
                }""",
     "T1d-progress-door-mark")

# ---- T1 (d): the immediate-hide mark — the finish door ----
edit(BA_P,
     """            if (deferLoadBar(tabOf(view), view)) {
                uxPollBar(tabOf(view), view);
            } else {
                vProgress.setVisibility(View.GONE);
            }""",
     """            if (deferLoadBar(tabOf(view), view)) {
                uxPollBar(tabOf(view), view);
            } else {
                vProgress.setVisibility(View.GONE);
                // v1.4.37-beta71 (T1d) — the immediate-hide completion mark
                // (the finish door's twin of the progress-100 mark): when the
                // hiding tab is the active tab's own load the mark stops the
                // start-armed watchdog at the visual hide (no diag completes
                // after it); a background tab's hide stays byte-identical.
                Tab pt = tabOf(view);
                if (pt != null && pt == activeTab() && pt.web == view) {
                    synchronized (pt.netTallyMon) {
                        if (pt.uxBarAt == 0L)
                            pt.uxBarAt = android.os.SystemClock.uptimeMillis();
                    }
                }
            }""",
     "T1d-finish-door-mark")

# ---- T1 (e): completeLoadBar — the watchdog kind named ----
edit(BA_P,
     """     *  sparkline) when THIS tab still owns the shared strip, and emit
     *  the proving line — bar=usable|timeout usable=<the indicator's""",
     """     *  sparkline) when THIS tab still owns the shared strip, and emit
     *  the proving line — bar=usable|timeout|watchdog usable=<the indicator's""",
     "T1e-completeLoadBar-kind")

edit(BA_P,
     """     *  while finish rides 15.5 s of unblocked ads; the next field log
     *  reads the win directly on this line). */""",
     """     *  while finish rides 15.5 s of unblocked ads; the next field log
     *  reads the win directly on this line).
     *  v1.4.37-beta71 — bar=watchdog names the COMMIT-LESS backstop class:
     *  the start-anchored deadline completing a nav that never fired
     *  onPageCommitVisible (the bmd strand hole closed — every nav emits
     *  its bar line now, one way or another). */""",
     "T1e-completeLoadBar-watchdog-rider")

# ---- T2: the tcpix hot-path retirement (the method STAYS) ----
edit(BA_P,
     """                    // clone must read the declared hex. tcpix=none when no
                    // clone is in the viewport (honest).
                    logDarkTcpix(w, host);""",
     """                    // clone must read the declared hex. tcpix=none when no
                    // clone is in the viewport (honest).
                    // v1.4.37-beta71 (T2) — the tcpix composited-pixel proof
                    // RETIRES from the production hot path: it software-drew
                    // the WHOLE WebView into a ~4.4 MB ARGB bitmap on the
                    // main thread per dark late-re-probe (the 3 GB device
                    // jank+churn). The verdict never depended on it (a
                    // beta55 fix proof); logDarkTcpix stays for manual diag
                    // — the auto-call is gone.""",
     "T2-tcpix-retirement")

# ---- the version pins ----
edit(GR_P,
     """        versionCode 217
        versionName "1.4.37-beta70\"""",
     """        versionCode 218
        versionName "1.4.37-beta71\"""",
     "version-218")

# ---- the About changelog: beta71 lands at [0], beta70 slides to [1] ----
edit(ST_P,
     """    <string-array name="about_changelog">
        <!-- v1.4.37-beta70 lands at [0]; the real 1.4.37 keeps its slide -->""",
     """    <string-array name="about_changelog">
        <!-- v1.4.37-beta71 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta71|The robustness follow-up for the loading bar: it can no longer get stuck. The last release made the bar finish when a page becomes usable, but a page that never reaches that first milestone (some single-page apps and sites that never signal a first paint) left the spinner hanging indefinitely. Now the bar is armed from the moment navigation starts and always clears at a hard deadline, while still completing at the earliest usable moment — and it no longer waits out a 2.5-second dark-mode re-check that needlessly delayed it (dark pages now show a completed bar up to 1.3 seconds sooner). A heavy diagnostic routine that drew the entire page into memory on the main thread during dark-mode checks — one cause of stutter on this memory-tight phone — has been removed from the normal path. Please report how it looks.</item>
        <!-- v1.4.37-beta70 lands at [1]; the real 1.4.37 keeps its slide -->""",
     "about-beta71-at-0")

print("beta71_edits: done")
