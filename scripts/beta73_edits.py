#!/usr/bin/env python3
"""beta73_edits.py — the exact-anchor edits for v1.4.37-beta73
(THE TOUCH-CLICK REGISTRATION PINPOINT + THE DHAKATRIBUNE VARIANCE
BAND). Anchors copied byte-exact from the live tree at 9f02c89+CHANGELOG;
every edit asserts its anchor (a missing anchor aborts the whole script
BEFORE writing anything — the atomicity the MultiEdit corpse taught)."""
import sys

BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
MH = "app/src/main/java/com/bolt/browser/media/MediaHook.java"
TAB = "app/src/main/java/com/bolt/browser/core/Tab.java"
GRAD = "app/build.gradle"
STRS = "app/src/main/res/values/strings.xml"

EDITS = []  # (path, old, new)


def E(path, old, new):
    EDITS.append((path, old, new))


# ---------------- MediaHook.java ----------------
# 1. the clickCounterJs method (before core()'s javadoc)
E(MH,
  """    /** Core script injected at onPageStarted (v1.4.31: one fallback per
     *  document on non-document-start WebViews) or registered at document
     *  start. */
    public static String core(Prefs p) {""",
  """    /** v1.4.37-beta73 (T1a) — THE CLICK-COUNTER ARM: the page-side
     *  witness the touch-drop diagnostic reads (the brain's brief asked
     *  for it "via the media hook" — this IS the media hook's every-
     *  document payload). Three capture-phase document listeners, two
     *  counters: __boltClickN counts DOM 'click' events (with
     *  __boltClickAt = the page-clock ms each fired) and __boltPon
     *  counts pointerup/touchend (the synth path's own input-arrival
     *  witness). THE SPLIT is the hands' refinement over the brief's
     *  unified counter, named with evidence: a unified click+pointerup+
     *  touchend number would read a tap whose input ARRIVED but whose
     *  click never synthesized (the tap-detection-hold class — a prime
     *  suspect) as "registered" via the touchend increment — the exact
     *  false negative that would defeat the diagnostic's purpose. The
     *  split discriminates: no click + no input = the true dispatch
     *  drop; no click + input arrived = the synth/tap-hold class; click
     *  = registered. Bounded: three listeners, three numbers, no
     *  teardown (they die with the document); composed into core()
     *  behind the __boltCoreArmed guard (once per document, main
     *  frame only). */
    public static String clickCounterJs() {
        return "try{"
                + "window.__boltClickN=0;window.__boltClickAt=0;window.__boltPon=0;"
                + "document.addEventListener('click',function(){"
                + "try{window.__boltClickN++;window.__boltClickAt=Date.now();}"
                + "catch(x){}},true);"
                + "document.addEventListener('pointerup',function(){"
                + "try{window.__boltPon++;}catch(x){}},true);"
                + "document.addEventListener('touchend',function(){"
                + "try{window.__boltPon++;}catch(x){}},true);"
                + "}catch(e){}";
    }

    /** Core script injected at onPageStarted (v1.4.31: one fallback per
     *  document on non-document-start WebViews) or registered at document
     *  start. */
    public static String core(Prefs p) {""")

# 2. core(): compose the counter in behind the armed guard
E(MH,
  """                + "if(window.__boltCoreArmed||window.__boltCore)return;"
                + "window.__boltCoreArmed=1;window.__boltCore=1;\\n"
""",
  """                + "if(window.__boltCoreArmed||window.__boltCore)return;"
                + "window.__boltCoreArmed=1;window.__boltCore=1;\\n"
                // v1.4.37-beta73 (T1a) — THE CLICK-COUNTER ARM rides the
                // every-document core payload (behind the armed guard —
                // once per document, main frame only): the touch-drop
                // diagnostic's page-side witness.
                + clickCounterJs() + "\\n"
""")

# ---------------- Tab.java ----------------
# 3. the finish-phase breakdown fields
E(TAB,
  """    public long uxBarAt = 0L;
    public int netIntercepts = 0, netMain = 0, netSub = 0;
""",
  """    public long uxBarAt = 0L;
    public int netIntercepts = 0, netMain = 0, netSub = 0;
    // v1.4.37-beta73 (T2) — THE FINISH-PHASE BREAKDOWN FIELDS (the
    // Dhakatribune variance band): uxPaintAt is the first frame after
    // the commit (the ONE Choreographer frame callback at
    // onPageCommitVisible — the firstPaint proxy; the renderer's own
    // paint API is unreachable from Java on API 29, the stamp names its
    // own proxy honestly; once per document), uxTailAt the ad-tail
    // settle instant, uxTailBase the intercept count at the finish (the
    // tail's own size base), uxTailSeen the last poll's count (the
    // quiet comparator), uxTailPending the one-watcher-per-tab guard.
    // Reset at the tab's own onPageStarted with the ux family.
    public long uxPaintAt = 0L;
    public long uxTailAt = 0L;
    public int uxTailBase = 0, uxTailSeen = 0;
    public boolean uxTailPending = false;
""")

# ---------------- BrowserActivity.java ----------------
# 4. the touch-drop field block
E(BA,
  """    private WebView tdropView = null;      // the pending tap's view (the active tab's own)
    private long tdropAt = 0L;             // the tap's DOWN instant
    private float tdropX = 0f, tdropY = 0f;
    private int tdropKb = 0;               // the keyboard state at the DOWN
    private String tdropHost = "", tdropPhase = "none", tdropRenderer = "idle";
    private long tdropNavAt = 0L;          // a nav on the pending view within the window
    private long tdropFiredAt = 0L;         // the -1 line's own stamp
""",
  """    private WebView tdropView = null;      // the pending tap's view (the active tab's own)
    private long tdropAt = 0L;             // the tap's DOWN instant
    private float tdropX = 0f, tdropY = 0f;
    private int tdropKb = 0;               // the keyboard state at the DOWN
    private String tdropHost = "", tdropPhase = "none", tdropRenderer = "idle";
    // v1.4.37-beta73 (T1) — the click-registration leg's own state: the
    // DOWN-time page-side snapshot (the page clock + both counters + the
    // hit-test verdict; -1 = the read never landed — the honest silence),
    // the fling bit (scrollLive at the DOWN), and the src-gated answer
    // bit. downToNav is RETIRED (the beta72 false-positive signal).
    private long tdropClick0 = -1L;        // __boltClickN at the DOWN (-1 = no baseline)
    private long tdropPon0 = -1L;           // __boltPon at the DOWN
    private long tdropPage0 = 0L;            // the page's own clock at the DOWN
    private int tdropHit = 0;                // the DOWN hit-test verdict (clickable)
    private int tdropFling = 0;             // the page was scrolling at the DOWN
    private boolean tdropAnswered = false;  // a src=tap|link nav answered
    private long tdropFiredAt = 0L;         // the -1 line's own stamp
""")

# 5. touchDropNoteDown — the fling field + the page-side DOWN read
E(BA,
  """    /** v1.4.37-beta72 (T2) — the touch-drop diagnostic's DOWN leg:
     *  the hit-rect test names the ACTIVE tab's own WebView (raw
     *  screen coordinates — container-agnostic); the context snapshot
     *  rides the tab's own ux-nav fields at the DOWN instant. */
    private void touchDropNoteDown(android.view.MotionEvent e) {
        try {
            tdropView = null; tdropAt = 0L; tdropNavAt = 0L; tdropFiredAt = 0L;
            Tab at = activeTab();
            if (at == null || at.web == null) return;
            int[] loc = new int[2];
            at.web.getLocationOnScreen(loc);
            float rx = e.getRawX(), ry = e.getRawY();
            if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()
                    || ry < loc[1] || ry >= loc[1] + at.web.getHeight()) return;
            tdropView = at.web;
            tdropAt = android.os.SystemClock.uptimeMillis();
            tdropX = e.getX(); tdropY = e.getY();
            tdropKb = keyboardLikelyOpen() ? 1 : 0;
            tdropHost = com.bolt.browser.util.Fx.baseDomain(
                    com.bolt.browser.util.Fx.hostOf(
                            at.url == null ? "" : at.url));
            tdropPhase = uxPhaseWord(at);
            tdropRenderer = (at.loadingNow
                    || (at.uxStartAt > 0L && at.uxFinishAt <= 0L))
                    ? "busy" : "idle";
        } catch (Throwable ignored) {}
    }
""",
  """    /** v1.4.37-beta73 (T1) — the touch-drop diagnostic's DOWN leg: the
     *  hit-rect test names the ACTIVE tab's own WebView (raw screen
     *  coordinates — container-agnostic); the context snapshot rides
     *  the tab's own ux-nav fields + the scrollLive latch (the fling=
     *  field — the first-tap-stops-a-fling suspect) at the DOWN
     *  instant; the ONE page-side read snapshots the click counters +
     *  the hit-test verdict at the tap's own coordinates (CSS px —
     *  view px / page scale; the pinch-offset approximation named
     *  honestly). measurement-only; taps fall through untouched. */
    private void touchDropNoteDown(android.view.MotionEvent e) {
        try {
            tdropView = null; tdropAt = 0L; tdropFiredAt = 0L;
            tdropAnswered = false;
            tdropClick0 = -1L; tdropPon0 = -1L; tdropPage0 = 0L; tdropHit = 0;
            Tab at = activeTab();
            if (at == null || at.web == null) return;
            int[] loc = new int[2];
            at.web.getLocationOnScreen(loc);
            float rx = e.getRawX(), ry = e.getRawY();
            if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()
                    || ry < loc[1] || ry >= loc[1] + at.web.getHeight()) return;
            tdropView = at.web;
            tdropAt = android.os.SystemClock.uptimeMillis();
            tdropX = e.getX(); tdropY = e.getY();
            tdropKb = keyboardLikelyOpen() ? 1 : 0;
            tdropHost = com.bolt.browser.util.Fx.baseDomain(
                    com.bolt.browser.util.Fx.hostOf(
                            at.url == null ? "" : at.url));
            tdropPhase = uxPhaseWord(at);
            tdropRenderer = (at.loadingNow
                    || (at.uxStartAt > 0L && at.uxFinishAt <= 0L))
                    ? "busy" : "idle";
            // v1.4.37-beta73 (T1d) — THE FLING FIELD: the page was
            // actively scrolling/flinging at the DOWN instant (the
            // scrollLive latch — the beta61 sampler's own flag; the
            // first tap that stops a fling is the named suspect class).
            tdropFling = scrollLive ? 1 : 0;
            // v1.4.37-beta73 (T1a/T1b) — THE ONE PAGE-SIDE DOWN READ:
            // the page clock + both counters + the hit-test at the
            // tap's own CSS point. elementFromPoint+closest answers
            // "was the target CLICKABLE" (the a/button/role/onclick/
            // input/select/textarea/label family) — only a clickable
            // target arms the drop check (the qwen-chat / empty-area
            // false positives die here).
            final long myDown = tdropAt;
            final WebView dw = at.web;
            float sc = 1f;
            try { sc = dw.getScale(); } catch (Throwable ignored) {}
            if (sc <= 0.01f) sc = 1f;
            float cssX = (rx - loc[0]) / sc, cssY = (ry - loc[1]) / sc;
            dw.evaluateJavascript(
                    "(function(){try{var el=document.elementFromPoint("
                    + cssX + "," + cssY + ");"
                    + "var c=el&&el.closest?el.closest('a,button,"
                    + "[role=button],[onclick],input,select,textarea,"
                    + "label'):null;"
                    + "return Date.now()+':'+(window.__boltClickN||0)"
                    + "+':'+(window.__boltPon||0)+':'+(c?1:0);"
                    + "}catch(e){return ''}})()",
                    v -> {
                try {
                    if (tdropAt != myDown || tdropView != dw) return;  // stale
                    String s = v == null ? "" : v.replace("\\"", "");
                    String[] p = s.split(":");
                    if (p.length == 4) {
                        tdropPage0 = Long.parseLong(p[0]);
                        tdropClick0 = Long.parseLong(p[1]);
                        tdropPon0 = Long.parseLong(p[2]);
                        tdropHit = Integer.parseInt(p[3]);
                    }
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }
""")

# 6. touchDropCheck — the counter read-back decides; + touchDropLate
E(BA,
  """    /** v1.4.37-beta72 (T2) — the drop line itself: no click/nav within
     *  the ~800 ms window names the dropped-touch class; the ~3.2 s
     *  late window after it catches the DELAYED click (the
     *  renderer-busy suspect) as a nav with downToNav=<ms>, then the
     *  pending state dies for good (never a misattributed late nav). */
    private void touchDropCheck(long myDown) {
        try {
            if (tdropAt != myDown || tdropView == null) return;
            if (tdropNavAt > 0L) return;              // the nav answered in the window
            tdropFiredAt = android.os.SystemClock.uptimeMillis();
            com.bolt.browser.util.Diag.log(BrowserActivity.this,
                    "touch drop host=" + tdropHost
                    + " kb=" + tdropKb
                    + " load=" + tdropPhase
                    + " renderer=" + tdropRenderer
                    + " downToNav=-1");
            ui.postDelayed(() -> {
                if (tdropAt == myDown) tdropAt = 0L;  // the pending expires
            }, 3200L);
        } catch (Throwable ignored) {}
    }
""",
  """    /** v1.4.37-beta73 (T1) — the ~800 ms CHECK: the counter read-back
     *  decides. A src-gated nav answered, or a click registered
     *  in-window = a clean gesture (SILENT — the probe family's own
     *  law); no click on a CLICKABLE target = THE DROPPED TAP: the
     *  line fires with the input-arrival bit (pon=) — pon=0 = the
     *  input never dispatched (the true dispatch drop), pon=1 = the
     *  input arrived but no click synthesized (the tap-hold / synth
     *  class); the late window (~3.2 s) then names a DELAYED click or
     *  a delayed src-gated nav (downToClick=<ms> late) — the
     *  synth-delay class. A DOWN read that never landed (a busy
     *  renderer) leaves the honest silence: no baseline, no line. */
    private void touchDropCheck(long myDown) {
        try {
            if (tdropAt != myDown || tdropView == null) return;
            final WebView w = tdropView;
            w.evaluateJavascript(
                    "(function(){try{return Date.now()+':'+"
                    + "(window.__boltClickN||0)+':'+(window.__boltPon||0)"
                    + "+':'+(window.__boltClickAt||0);}catch(e){return ''}})()",
                    v -> {
                try {
                    if (tdropAt != myDown || tdropView != w) return;
                    String s = v == null ? "" : v.replace("\\"", "");
                    String[] p = s.split(":");
                    if (p.length != 4) { tdropAt = 0L; return; }   // unreadable
                    long clickN = Long.parseLong(p[1]);
                    long ponN = Long.parseLong(p[2]);
                    if (tdropAnswered) { tdropAt = 0L; return; }   // a src-gated nav answered
                    if (tdropClick0 < 0L) { tdropAt = 0L; return; } // no baseline
                    if (tdropHit == 0) { tdropAt = 0L; return; }   // THE HIT-TEST GATE
                    if (clickN > tdropClick0) { tdropAt = 0L; return; } // registered — clean
                    // THE DROPPED TAP
                    tdropFiredAt = android.os.SystemClock.uptimeMillis();
                    int ponBit = (ponN > tdropPon0) ? 1 : 0;
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch drop host=" + tdropHost
                            + " kb=" + tdropKb
                            + " load=" + tdropPhase
                            + " renderer=" + tdropRenderer
                            + " clickable=1"
                            + " fling=" + tdropFling
                            + " pon=" + ponBit
                            + " downToClick=-1");
                    ui.postDelayed(() -> touchDropLate(myDown), 2400L);
                } catch (Throwable ignored) { tdropAt = 0L; }
            });
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta73 (T1) — the LATE WINDOW: a click that lands in the
     *  ~3.2 s after the drop line names the synth-delay class with its
     *  own ms (the page-clock delta from the DOWN snapshot — the
     *  page's own clock, the honest per-page measure); the pending
     *  then dies for good (a later unrelated click/nav can never
     *  misattribute — the beta72 expiry law kept). */
    private void touchDropLate(long myDown) {
        try {
            if (tdropAt != myDown || tdropView == null || tdropFiredAt <= 0L) return;
            final WebView w = tdropView;
            w.evaluateJavascript(
                    "(function(){try{return (window.__boltClickN||0)"
                    + "+':'+(window.__boltClickAt||0);}catch(e){return ''}})()",
                    v -> {
                try {
                    if (tdropAt == myDown) {
                        String s = v == null ? "" : v.replace("\\"", "");
                        String[] p = s.split(":");
                        if (p.length == 2) {
                            long clickN = Long.parseLong(p[0]);
                            long clickAt = Long.parseLong(p[1]);
                            if (clickN > tdropClick0) {
                                long ms = Math.max(0L, clickAt - tdropPage0);
                                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                        "touch drop host=" + tdropHost
                                        + " kb=" + tdropKb
                                        + " load=" + tdropPhase
                                        + " renderer=" + tdropRenderer
                                        + " downToClick=" + ms + " (late)");
                            }
                        }
                    }
                } catch (Throwable ignored) {}
                if (tdropAt == myDown) tdropAt = 0L;   // the pending expires
            });
        } catch (Throwable ignored) { tdropAt = 0L; }
    }
""")

# 7. touchDropNoteNav — the src-gated rewrite
E(BA,
  """    /** v1.4.37-beta72 (T2) — the NAV leg: a nav on the pending tap's
     *  own view answers it — inside the window silently (a clean
     *  gesture stays silent, the probe family's own law), in the late
     *  window with the delayed line's own ms. */
    private void touchDropNoteNav(WebView view) {
        try {
            if (tdropAt <= 0L || tdropView == null || view != tdropView) return;
            long now = android.os.SystemClock.uptimeMillis();
            if (now - tdropAt <= 800L) {
                tdropNavAt = now;                     // clean — no line
                return;
            }
            if (tdropFiredAt > 0L) {
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "touch drop host=" + tdropHost
                        + " kb=" + tdropKb
                        + " load=" + tdropPhase
                        + " renderer=" + tdropRenderer
                        + " downToNav=" + (now - tdropAt) + " (late)");
            }
            tdropAt = 0L;                              // answered either way
        } catch (Throwable ignored) {}
    }
""",
  """    /** v1.4.37-beta73 (T1c) — the NAV leg, SRC-GATED: a nav answers
     *  the pending tap ONLY if it is tap-triggered — the ux-nav
     *  attribution ladder's src=tap (a fresh DOWN on the active tab's
     *  own view) or src=link (the shouldOverrideUrlLoading funnel) —
     *  NEVER src=typed/restore/none (the omnibox's typed nav never
     *  answers a home-screen tap again — the beta72 misattribution
     *  class). Called AFTER the attribution ladder computes this nav's
     *  own src (the call site moved from the top of onPageStarted,
     *  where the src was not yet computed — the misattribution root).
     *  In-window it answers silently (a clean gesture stays silent);
     *  in the late window it logs its own delayed line (a JS/touch
     *  handler navigated late — the delayed-registration evidence). */
    private void touchDropNoteNav(WebView view, int src) {
        try {
            if (tdropAt <= 0L || tdropView == null || view != tdropView) return;
            if (src != 1 && src != 2) return;      // typed/restore/none never answer
            long now = android.os.SystemClock.uptimeMillis();
            if (now - tdropAt <= 800L) {
                tdropAnswered = true;               // clean — no line
                return;
            }
            if (tdropFiredAt > 0L) {
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "touch drop host=" + tdropHost
                        + " kb=" + tdropKb
                        + " load=" + tdropPhase
                        + " renderer=" + tdropRenderer
                        + " downToClick=" + (now - tdropAt) + " (late nav)");
            }
            tdropAt = 0L;                           // answered either way
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta73 (T2) — THE AD-TAIL SETTLE WATCHER: polls the
     *  finishing tab's own netIntercepts (~700 ms apart, bounded at 5
     *  polls); QUIET (no new consults between consecutive polls) = the
     *  ad tail settled -> emit the per-nav finish-phase breakdown (the
     *  commit->firstPaint->finish->adTailSettle chain + the tail's own
     *  consult count) so the ad-tail network variance separates from
     *  the code-bound phases (the Dhakatribune variance band). A newer
     *  nav on the tab (the start instant moved) kills the watcher; the
     *  cap emits adTailSettle=-1 (the never-quiet tail named honestly).
     *  One watcher per tab (the uxTailPending guard). */
    private void uxTailWatch(final Tab t, final WebView w,
            final long myStart, final int poll) {
        try {
            if (t == null || w == null) return;
            long commitAt = 0L, paintAt = 0L, finishAt = 0L, tailAt = 0L;
            int ni = 0;
            synchronized (t.netTallyMon) {
                if (t.uxStartAt != myStart) {          // superseded by a newer nav
                    t.uxTailPending = false;
                    return;
                }
                ni = t.netIntercepts;
                commitAt = t.uxCommitAt; paintAt = t.uxPaintAt;
                finishAt = t.uxFinishAt;
            }
            boolean quiet = (ni == t.uxTailSeen);
            if (quiet || poll >= 5) {
                synchronized (t.netTallyMon) {
                    t.uxTailAt = android.os.SystemClock.uptimeMillis();
                    tailAt = t.uxTailAt;
                    t.uxTailPending = false;
                }
                String host = com.bolt.browser.util.Fx.baseDomain(
                        com.bolt.browser.util.Fx.hostOf(t.url == null ? "" : t.url));
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "ux phases host=" + host
                        + " commitToPaint=" + (paintAt > 0L && commitAt > 0L
                                ? Math.max(0L, paintAt - commitAt) : -1)
                        + " paintToFinish=" + (paintAt > 0L && finishAt > 0L
                                ? Math.max(0L, finishAt - paintAt) : -1)
                        + " adTailSettle=" + (quiet && finishAt > 0L
                                ? Math.max(0L, tailAt - finishAt) : -1)
                        + " tailReq=" + Math.max(0, ni - t.uxTailBase));
            } else {
                synchronized (t.netTallyMon) {
                    t.uxTailSeen = ni;                 // the quiet comparator rolls
                }
                ui.postDelayed(() -> uxTailWatch(t, w, myStart, poll + 1), 700L);
            }
        } catch (Throwable ignored) {
            try { synchronized (t.netTallyMon) { t.uxTailPending = false; } }
            catch (Throwable ignored2) {}
        }
    }
""")

# 8. the old nav-leg call at the top of onPageStarted — retire it
E(BA,
  """        public void onPageStarted(WebView view, String url, Bitmap favicon) {
            super.onPageStarted(view, url, favicon);
            // v1.4.37-beta72 (T2) — the touch-drop diagnostic's NAV leg:
            // a nav on the pending tap's own view answers it (the view
            // match filters background-tab loads).
            touchDropNoteNav(view);
""",
  """        public void onPageStarted(WebView view, String url, Bitmap favicon) {
            super.onPageStarted(view, url, favicon);
            // v1.4.37-beta73 (T1c) — the touch-drop diagnostic's NAV leg
            // moved BELOW (after the attribution ladder computes this
            // nav's own src — only a tap-triggered nav answers a pending
            // tap; the view match still filters background-tab loads).
""")

# 9. the post-attribution nav-leg call (before the beta71 watchdog arm)
E(BA,
  """                    // beta71 T1: the watchdog arms at START — the deadline
                    // is reachable even if onPageCommitVisible never fires
                    // (the poll's base anchors at uxStartAt until the commit).
                    uxPollBar(rst, view);
""",
  """                    // v1.4.37-beta73 (T1c) — the touch-drop diagnostic's
                    // NAV leg rides HERE, AFTER the attribution ladder
                    // computed this nav's own src: only a TAP-TRIGGERED
                    // nav (src=tap|link) answers a pending tap — the
                    // omnibox's typed nav never answers a home tap again
                    // (the beta72 misattribution class).
                    touchDropNoteNav(view, rst.uxSrc);
                    // beta71 T1: the watchdog arms at START — the deadline
                    // is reachable even if onPageCommitVisible never fires
                    // (the poll's base anchors at uxStartAt until the commit).
                    uxPollBar(rst, view);
""")

# 10. the finish-phase breakdown fields reset (beside the uxBarAt reset)
E(BA,
  """                        // v1.4.37-beta70 (T1): the bar-completion guard
                        // resets with the document (a superseded pending
                        // bar simply dies uncompleted — the new document's
                        // own bar cycle starts at its own commit).
                        rst.uxBarAt = 0L;
""",
  """                        // v1.4.37-beta70 (T1): the bar-completion guard
                        // resets with the document (a superseded pending
                        // bar simply dies uncompleted — the new document's
                        // own bar cycle starts at its own commit).
                        rst.uxBarAt = 0L;
                        // v1.4.37-beta73 (T2): the finish-phase breakdown
                        // fields reset with the document (the paint stamp +
                        // the ad-tail watcher state — a superseded watcher
                        // dies at the next poll's start-instant compare).
                        rst.uxPaintAt = 0L;
                        rst.uxTailAt = 0L;
                        rst.uxTailBase = 0; rst.uxTailSeen = 0;
                        rst.uxTailPending = false;
""")

# 11. the first-paint stamp at onPageCommitVisible
E(BA,
  """            try {
                Tab uxc = tabOf(view);
                if (uxc != null) synchronized (uxc.netTallyMon) {
                    uxc.uxCommitAt = android.os.SystemClock.uptimeMillis();
                }
                // v1.4.37-beta70 (T1) — THE USABLE CLOCK STARTS: the bar
                // poll arms at the commit stamp (the usable point is
                // max(commit, last-dark) + ~400 ms; the dark mutations
                // re-arm it, the finish backstop hides as before).
                uxPollBar(uxc, view);
            } catch (Throwable ignored) {}
""",
  """            try {
                Tab uxc = tabOf(view);
                if (uxc != null) synchronized (uxc.netTallyMon) {
                    uxc.uxCommitAt = android.os.SystemClock.uptimeMillis();
                }
                // v1.4.37-beta73 (T2) — THE FIRST-PAINT STAMP (the
                // finish-phase breakdown's second milestone): ONE
                // Choreographer frame callback at the commit — the first
                // frame after the committed content exists is the honest
                // firstPaint proxy (the renderer's own paint API is
                // unreachable from Java on API 29; the stamp names its own
                // proxy honestly). Once per document (the uxPaintAt==0
                // guard; reset at the nav's own start).
                try {
                    final Tab pt = uxc;
                    if (pt != null) synchronized (pt.netTallyMon) {
                        if (pt.uxPaintAt == 0L) {
                            android.view.Choreographer.getInstance()
                                    .postFrameCallback(ftn -> {
                                try {
                                    synchronized (pt.netTallyMon) {
                                        if (pt.uxPaintAt == 0L) {
                                            pt.uxPaintAt = android.os
                                                    .SystemClock.uptimeMillis();
                                        }
                                    }
                                } catch (Throwable ignored) {}
                            });
                        }
                    }
                } catch (Throwable ignored) {}
                // v1.4.37-beta70 (T1) — THE USABLE CLOCK STARTS: the bar
                // poll arms at the commit stamp (the usable point is
                // max(commit, last-dark) + ~400 ms; the dark mutations
                // re-arm it, the finish backstop hides as before).
                uxPollBar(uxc, view);
            } catch (Throwable ignored) {}
""")

# 12. the ad-tail watcher arm at the finish stamp block
E(BA,
  """                        try {
                            if (rt == null) throw new IllegalArgumentException("no tab");
                            synchronized (rt.netTallyMon) {
                                rt.uxFinishAt = android.os.SystemClock.uptimeMillis();
                            }
                            uxPollReady(rt, view);
                            // v1.4.37-beta70 (T1): the finish boundary
                            // re-arms the bar poll's deadline (a pending
                            // usable completes at finish+2.5 s worst case).
                            if (rt.uxBarAt == 0L) uxPollBar(rt, view);
                        } catch (Throwable ignored) {}
""",
  """                        try {
                            if (rt == null) throw new IllegalArgumentException("no tab");
                            synchronized (rt.netTallyMon) {
                                rt.uxFinishAt = android.os.SystemClock.uptimeMillis();
                            }
                            uxPollReady(rt, view);
                            // v1.4.37-beta70 (T1): the finish boundary
                            // re-arms the bar poll's deadline (a pending
                            // usable completes at finish+2.5 s worst case).
                            if (rt.uxBarAt == 0L) uxPollBar(rt, view);
                            // v1.4.37-beta73 (T2) — THE AD-TAIL WATCHER
                            // (the finish-phase breakdown's last leg):
                            // after finish the ad/tracker subresources
                            // keep consulting the interceptor — poll the
                            // tab's own netIntercepts every ~700 ms; QUIET
                            // (no new consults between consecutive polls)
                            // = settled -> the 'ux phases' line. Bounded:
                            // 5 polls (~3.5 s cap; adTailSettle=-1 names
                            // the never-quiet tail), one watcher per tab.
                            boolean tArmed = false;
                            synchronized (rt.netTallyMon) {
                                if (!rt.uxTailPending && rt.uxTailAt <= 0L) {
                                    rt.uxTailPending = true;
                                    rt.uxTailBase = rt.netIntercepts;
                                    rt.uxTailSeen = rt.netIntercepts;
                                    tArmed = true;
                                }
                            }
                            if (tArmed) {
                                final Tab tw = rt;
                                final long tStart = rt.uxStartAt;
                                ui.postDelayed(() ->
                                        uxTailWatch(tw, view, tStart, 1), 700L);
                            }
                        } catch (Throwable ignored) {}
""")

# ---------------- app/build.gradle ----------------
E(GRAD,
  """        versionCode 219
        versionName "1.4.37-beta72"
""",
  """        versionCode 220
        versionName "1.4.37-beta73"
""")

# ---------------- strings.xml ----------------
E(STRS,
  """        <!-- v1.4.37-beta72 lands at [0]; the real 1.4.37 keeps its slide -->
""",
  """        <!-- v1.4.37-beta73 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta73|The tap-registration follow-up: the previous release added a diagnostic for the \\"had to tap multiple times\\" issue, but it watched for page navigation — which chat pages never do — so it cried wolf on ordinary taps. It now watches for the actual CLICK on a tappable target (a link, button, or input): the page itself counts clicks and input events, and a tap that reaches a tappable target but produces no click is logged with exactly what surrounded it (keyboard state, load phase, whether the page was still scrolling from a fling, and whether the touch even reached the page) — the next field log names the precise cause and the fix lands in the following beta. Pages also gained a per-visit phase breakdown (first paint, full load, and how long the ad tail kept downloading afterwards) so an ad-heavy site\\'s slow loads can be told apart from a real slowdown — several runs of the same site now show whether the variance is the ads\\' network or the browser. Please report how it looks.</item>
        <!-- v1.4.37-beta72 slid to [1]; the real 1.4.37 keeps its slide -->
""")

# ---------------- run ----------------
def main():
    files = {}
    for path, old, new in EDITS:
        try:
            files.setdefault(path, open(path, encoding="utf8").read())
        except Exception as ex:
            print("ERROR reading %s: %s" % (path, ex)); sys.exit(1)
        if old not in files[path]:
            print("ERROR: anchor not found in %s:\n---\n%s\n---" % (path, old[:200]))
            sys.exit(1)
        if files[path].count(old) != 1:
            print("ERROR: anchor not unique in %s (%d hits):\n---\n%s\n---"
                  % (path, files[path].count(old), old[:200]))
            sys.exit(1)
    for path, old, new in EDITS:
        files[path] = files[path].replace(old, new, 1)
    for path, content in files.items():
        open(path, "w", encoding="utf8").write(content)
        print("EDITED", path)
    print("beta73_edits: %d edits applied" % len(EDITS))


if __name__ == "__main__":
    main()
