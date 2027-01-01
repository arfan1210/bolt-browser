#!/usr/bin/env python3
"""beta75_edits.py — THE EXACT-ANCHOR EDIT SCRIPT for v1.4.37-beta75
(THE EDGE-NAV TAP FIX + THE REDIRECT-BAR CONSOLIDATION + THE PRECONNECT
PROBE). The anti-recycle evidence: every edit asserts its anchor's
count BEFORE landing and verifies the write after — the script catches
its own author before a bad anchor lands (the beta74 precedent).

T1 — THE EDGE-NAV OBSERVE-ON-DOWN / INTERCEPT-ON-MOVE LAW (the anchored
pon=0 dispatch-drop fix; the owner's beta74 log: 'touch drop ... pon=0'
x3 + 'edgeNav down=1 side=left x=33 band=37'): the edgeNav overlay's
OnTouchListener that returned TRACKING (true) on every in-band DOWN is
RETIRED — the overlay becomes the exclusion-rects host only (a plain
View never consumes; the WebView beneath receives the touch and a TAP
CLICKS FIRST TRY). The gesture moves to the ACTIVITY level (the
toolbar-swipe's own pattern): dispatchTouchEvent observes the DOWN
(edgeNavObserveDown — arms only where the old overlay was hit-tested,
the z-faithful edgeNavOwnsPoint, the selection veto kept, the
down=/arm= diag lines byte-shaped) and lets it FALL THROUGH; only a
horizontal MOVE past slop (dx>14dp, dx>dy*1.5) pushes a synthetic
ACTION_CANCEL through super.dispatchTouchEvent (aborting the WebView's
pending click/scroll) and owns the swipe to the UP (EdgeNav.decide
commits back/forward, the haptic/spring/counters/commit-diag kept).

T2 — THE REDIRECT-BAR CONSOLIDATION (one bar per user tap): the
redirect-hop detector at the nav reset (src none|link + within ~6 s of
the previous hop's start-or-commit + NO user DOWN between the hops +
the same base domain OR an auth-shaped URL — the AUTH-HOLD law's own
classifiers) flags the doc (Tab.uxBarHop); the show sites (onPageStarted
+ onProgressChanged) skip ONLY the GONE->VISIBLE re-show when the hop is
flagged and the indicator is currently hidden (barVisualHidden — the
Volt sparkline on Volt, the classic strip otherwise); a hop whose bar
is still showing keeps updating it (one continuous bar). The per-hop
MEASUREMENT lines (ux nav / load bar) stay honest — only the visual
consolidates.

T3 — THE PRECONNECT PROBE (Via parity; NO blocking change): at the
SEARCH-RESULTS commit, the page's own top anchors (the first five
distinct external https hosts — /url?q= decoded, the engine host
skipped) warm through the same Profile.preconnect machinery the engine
leg rides (zero page bytes, the same feature gate + session dedupe);
'spec preconnect serp top=<n> hosts=<bases>' + the per-origin api=1
lines; a tap/link nav to a warmed base logs 'spec preconnect hit
host=<base>' — the ux-nav tap->commit deltas for hit vs non-hit taps
carry the proof (the connection setup rides inside tap->commit — the
honest measurable proxy; claim the win only if the log proves it)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BA_P = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
TAB_P = "app/src/main/java/com/bolt/browser/core/Tab.java"
GRADLE_P = "app/build.gradle"
STRS_P = "app/src/main/res/values/strings.xml"
REL_P = "scripts/release.sh"


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8").read()


def wr(p, s):
    open(os.path.join(ROOT, p), "w", encoding="utf8").write(s)


def assert_count(s, needle, n, what):
    c = s.count(needle)
    if c != n:
        print("ANCHOR FAIL (%s): %d != %d for %r" % (what, c, n, needle[:80]))
        sys.exit(1)


# ============================================================ T1 edits
def t1_overlay_plain(ba):
    """the overlay's touch consumption RETIRED (the plain View)."""
    a = ba.find("edgeNavView = new View(this) {")
    assert a != -1, "overlay anonymous class start not found"
    b = ba.find("            };", a)
    assert b != -1, "overlay anonymous class close not found"
    end = b + len("            };")
    repl = (
        "edgeNavView = new View(this);\n"
        "            // v1.4.37-beta75 (T1) — THE OBSERVE-ON-DOWN LAW: the overlay is\n"
        "            // now the EXCLUSION-RECTS HOST ONLY (the system-gesture\n"
        "            // exclusion machinery rides it, byte-untouched); its touch\n"
        "            // consumption is RETIRED — the anonymous OnTouchListener that\n"
        "            // returned TRACKING (true) on every in-band ACTION_DOWN consumed\n"
        "            // the whole 22dp edge band, so the WebView never saw the DOWN and\n"
        "            // an edge-band TAP on a clickable element never clicked (the\n"
        "            // owner's beta74 log: 'touch drop ... clickable=1 pon=0\n"
        "            // downToClick=-1' x3 + 'edgeNav down=1 side=left x=33 band=37'\n"
        "            // — the input never dispatched to the page). The gesture now\n"
        "            // lives at the ACTIVITY level (dispatchTouchEvent observes the\n"
        "            // DOWN, lets the touch FALL THROUGH — the tap clicks first try —\n"
        "            // and only a horizontal MOVE past slop pushes a synthetic\n"
        "            // ACTION_CANCEL and owns the swipe to the UP, the toolbar-swipe\n"
        "            // law). A plain View never consumes; the WebView beneath\n"
        "            // receives every touch the overlay used to eat.")
    out = ba[:a] + repl + ba[end:]
    assert "edgeNavView = new View(this);" in out
    assert "return tracking;" not in out
    return out


T1_FIELDS_AND_HELPERS = """
    // v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVER's own gesture state (the
    // activity-level observe-on-DOWN / intercept-on-MOVE law; edgeNavTracking
    // stays the armed flag the frame sampler's live guard reads).
    private float enDownX = 0f, enDownY = 0f;
    private boolean enHorizontal = false, enLeftEdge = false;

    /** v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVE-ON-DOWN leg: the
     *  activity-level DOWN observer. Arms ONLY where the old overlay was
     *  the hit target (edgeNavOwnsPoint — the z-faithful test: no view
     *  above it in flRoot contains the point; chrome bars, the FAB and
     *  every in-window sheet sit above it and keep their touches exactly
     *  as before), keeps the selection-actionMode arm veto (the beta2 P5
     *  law), stamps the gesture state, and FALLS THROUGH — the return
     *  feeds edgeNavTracking (the armed flag), the DOWN itself is never
     *  consumed: the WebView receives it and a TAP CLICKS (the pon=0
     *  dispatch-drop class dies here). The down=/arm= diag lines keep
     *  their exact shapes (the only-in-band DOWN-line-diet law, beta30
     *  P10b). */
    private boolean edgeNavObserveDown(android.view.MotionEvent e) {
        try {
            if (flRoot == null || prefs == null || !prefs.edgeNav()) return false;
            int edgeD = Fx.dp(this, 22);
            int w = flRoot.getWidth();
            if (w <= 0) return false;
            float downX = e.getX(), downY = e.getY();
            String side = downX <= edgeD ? "left"
                    : downX >= w - edgeD ? "right" : null;
            if (side == null) return false;
            if (!edgeNavOwnsPoint(e)) return false;
            try {
                com.bolt.browser.util.Diag.log(this,
                        "edgeNav down=1 side=" + side
                                + " x=" + (int) downX
                                + " band=" + edgeD
                                + " w=" + w
                                + " h=" + flRoot.getHeight());
            } catch (Throwable ignored) {}
            // v1.4.37-beta2 (P5) — THE HIT-TEST-BEFORE-ARMING LAW: a text
            // selection's ActionMode owns the long-press — the band never
            // steals it.
            Tab ct = activeTab();
            if (ct != null && ct.web instanceof BoltWeb
                    && ((BoltWeb) ct.web).actionModeActive) {
                return false;
            }
            enDownX = downX;
            enDownY = downY;
            enLeftEdge = "left".equals(side);
            frameSamplerArm();   // v1.4.37-beta4 (P10) — per-gesture sampler
            statAdd("edgeArms", 1);   // v1.4.37-beta4 (P10)
            try {
                com.bolt.browser.util.Diag.log(this,
                        "edgeNav arm=1 door=bolt side="
                                + (enLeftEdge ? "left" : "right"));
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta75 (T1) — the z-faithful hit test: no view ABOVE the
     *  edgeNav overlay in flRoot contains the point (translation-aware,
     *  the inChromeBarRect convention) — the exact set of points the old
     *  consuming overlay was hit-tested on. A conservative approximation:
     *  a non-consuming full-screen layer above would not have taken the
     *  touch in the old world either, but this test skips arming there —
     *  the only cost is the swipe not arming in that corner (the tap
     *  always falls through either way, the fix's own guarantee). */
    private boolean edgeNavOwnsPoint(android.view.MotionEvent e) {
        try {
            if (flRoot == null || edgeNavView == null) return false;
            int ovIdx = flRoot.indexOfChild(edgeNavView);
            if (ovIdx < 0) return false;
            int[] rl = new int[2];
            flRoot.getLocationInWindow(rl);
            float px = e.getX() - rl[0], py = e.getY() - rl[1];
            for (int i = flRoot.getChildCount() - 1; i > ovIdx; i--) {
                View c = flRoot.getChildAt(i);
                if (c == null || c.getVisibility() != View.VISIBLE) continue;
                int[] cl = new int[2];
                c.getLocationInWindow(cl);
                float l = cl[0] + c.getTranslationX();
                float t = cl[1] + c.getTranslationY();
                if (px >= l && px <= l + c.getWidth()
                        && py >= t && py <= t + c.getHeight()) {
                    return false;   // an overlay above owns this point
                }
            }
            return true;
        } catch (Throwable t) {
            return false;
        }
    }
"""


def t1_fields(ba):
    anchor = "    protected boolean edgeNavTracking;"
    assert_count(ba, anchor, 1, "t1 fields anchor")
    return ba.replace(anchor, anchor + "\n" + T1_FIELDS_AND_HELPERS)


T1_DISPATCH_BLOCK = """
            // v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVE-ON-DOWN /
            // INTERCEPT-ON-MOVE LAW (the anchored pon=0 dispatch-drop fix;
            // the toolbar-swipe's own pattern above): the DOWN arms the
            // gesture state but FALLS THROUGH (the WebView receives it — an
            // edge-band TAP on a clickable element CLICKS FIRST TRY, the
            // 'touch drop ... pon=0 downToClick=-1' class dies); only when
            // the MOVE is unmistakably horizontal (dx>14dp and dx>dy*1.5 —
            // the old overlay's own slop) does the observer push a synthetic
            // ACTION_CANCEL through super.dispatchTouchEvent (aborting the
            // WebView's pending click/scroll — the same interception the
            // toolbar-swipe performs) and own the swipe to the UP
            // (EdgeNav.decide commits back/forward). The arm veto + the
            // down/arm/commit diag lines + the sampler/stat counters keep
            // their exact shapes.
            if (act == android.view.MotionEvent.ACTION_DOWN) {
                enHorizontal = false;
                edgeNavTracking = edgeNavObserveDown(e);
            } else if (enHorizontal) {
                // the gesture is ours until the finger lifts
                if (act == android.view.MotionEvent.ACTION_MOVE) {
                    float dx = e.getX() - enDownX;
                    edgeSlide(dx);
                    showEdgeIndicator(enLeftEdge, dx);
                    return true;
                } else {
                    // the release decision (the old UP body, byte-identical
                    // in every law: decide + haptic + spring + the counters
                    // + the commit navigation)
                    float dx2 = e.getX() - enDownX;
                    int d = com.bolt.browser.util.EdgeNav.decide(
                            enLeftEdge, dx2, e.getY() - enDownY, 0f,
                            Fx.dp(this, 48), Fx.dp(this, 40));
                    boolean go = d == com.bolt.browser.util.EdgeNav.BACK
                            || d == com.bolt.browser.util.EdgeNav.FORWARD;
                    if (go) {
                        try { flRoot.performHapticFeedback(
                                android.view.HapticFeedbackConstants.KEYBOARD_TAP); }
                        catch (Throwable ignored) {}
                    }
                    edgeSpringBack(go);
                    statAdd(go ? (d == com.bolt.browser.util.EdgeNav.BACK
                            ? "edgeCommitBack" : "edgeCommitForward")
                            : "edgeCancel", 1);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "edgeNav commit=" + (go ? (d ==
                                        com.bolt.browser.util.EdgeNav.BACK
                                        ? "back" : "forward") : "cancel"));
                    } catch (Throwable ignored) {}
                    if (go) {
                        Tab et = activeTab();
                        if (enLeftEdge && dx2 > 0) {
                            goBack();   // the P9 spawned-child law rides inside
                        } else if (!enLeftEdge && dx2 < 0) {
                            if (et != null && et.web != null
                                    && et.web.canGoForward()) {
                                com.bolt.browser.util.HistoryNav.step(
                                        BrowserActivity.this, et.web, 1);
                            }
                        }
                    }
                    edgeNavTracking = false;
                    enHorizontal = false;
                    hideEdgeIndicator();
                    return true;
                }
            } else if (edgeNavTracking && act == android.view.MotionEvent.ACTION_MOVE) {
                // the confirming MOVE: declare ownership + cancel the child's
                // pending click/scroll — then this activity owns the gesture
                float dx = e.getX() - enDownX, dy = e.getY() - enDownY;
                if (Math.abs(dx) > Fx.dp(this, 14)
                        && Math.abs(dx) > Math.abs(dy) * 1.5f) {
                    enHorizontal = true;
                    try {
                        android.view.MotionEvent c = android.view.MotionEvent.obtain(
                                e.getDownTime(), e.getEventTime(),
                                android.view.MotionEvent.ACTION_CANCEL,
                                e.getX(), e.getY(), e.getMetaState());
                        super.dispatchTouchEvent(c);
                        c.recycle();
                    } catch (Throwable ignored) {}
                    edgeSlide(dx);
                    showEdgeIndicator(enLeftEdge, dx);
                    return true;
                }
            } else if ((act == android.view.MotionEvent.ACTION_UP
                    || act == android.view.MotionEvent.ACTION_CANCEL)
                    && edgeNavTracking) {
                // the plain in-band tap: disarm and fall through — the UP
                // dispatches to the child that took the DOWN, the click fires
                edgeNavTracking = false;
                hideEdgeIndicator();
            }
"""


def t1_dispatch(ba):
    anchor = (
        "            } else if (act == android.view.MotionEvent.ACTION_UP\n"
        "                    || act == android.view.MotionEvent.ACTION_CANCEL) {\n"
        "                tswipeArmed = false;              // never armed across gestures\n"
        "                releaseTswipeVT();\n"
        "            }\n"
        "        } catch (Throwable ignored) {}\n"
        "        return super.dispatchTouchEvent(e);")
    assert_count(ba, anchor, 1, "t1 dispatch anchor")
    repl = (
        "            } else if (act == android.view.MotionEvent.ACTION_UP\n"
        "                    || act == android.view.MotionEvent.ACTION_CANCEL) {\n"
        "                tswipeArmed = false;              // never armed across gestures\n"
        "                releaseTswipeVT();\n"
        "            }" + T1_DISPATCH_BLOCK +
        "        } catch (Throwable ignored) {}\n"
        "        return super.dispatchTouchEvent(e);")
    return ba.replace(anchor, repl)


# ============================================================ T2 edits
T2_TAB_FIELD = """
    /** v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION's own flag:
     *  this document is a REDIRECT HOP of the previous one on this tab
     *  (the www->m / auth chain — the same logical navigation: no user
     *  DOWN between the hops, the same base domain or an auth-shaped URL,
     *  within the chain window of the previous hop's start-or-commit).
     *  The visual loading bar does not RE-show for the hop (ONE bar per
     *  user tap — the owner's "a lot of sites' loading bar occurs twice;
     *  I count after the 2nd"); the per-hop measurement lines (ux nav /
     *  load bar) stay honest — only the visual consolidates. */
    public boolean uxBarHop = false;
"""


def t2_tab(tab):
    anchor = "    public long uxBarAt = 0L;"
    assert_count(tab, anchor, 1, "t2 tab field anchor")
    return tab.replace(anchor, anchor + "\n" + T2_TAB_FIELD)


T2_DETECTOR = """
                        // v1.4.37-beta75 (T2) — THE REDIRECT-HOP DETECTOR
                        // (one bar per user tap): this new nav is a REDIRECT
                        // CONTINUATION of the previous doc on this tab when
                        // (a) its own src is none (a JS/meta/30x redirect) or
                        // link (the auth chain's return hop), (b) it began
                        // within ~6 s of the previous hop's start-or-commit,
                        // (c) NO user DOWN landed between the hops (a fresh
                        // tap is a NEW logical load, never consolidated), and
                        // (d) the host family matches — the same base domain
                        // (www->m, the auth return) or an auth-shaped URL on
                        // either side (the AUTH-HOLD law's own classifiers).
                        // The flagged hop does not RE-show the bar (the show
                        // sites read the flag); the ux-nav/load-bar
                        // MEASUREMENT lines stay per hop (honest) — only the
                        // visual consolidates.
                        rst.uxBarHop = false;
                        try {
                            long nowH = android.os.SystemClock.uptimeMillis();
                            String prevU = rst.url == null ? "" : rst.url;
                            String newU = url == null ? "" : url;
                            boolean srcOk = rst.uxSrc == 0 || rst.uxSrc == 2;
                            boolean windowOk = oStart > 0L
                                    && (nowH - Math.max(oStart,
                                    oCommit > 0L ? oCommit : oStart)) <= 6000L;
                            boolean noUserDown = uxLastDownAt <= 0L
                                    || uxLastDownAt <= oStart;
                            boolean family = false;
                            try {
                                String pb = com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(prevU));
                                String nb = com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(newU));
                                family = pb != null && nb != null
                                        && !pb.isEmpty() && pb.equals(nb);
                            } catch (Throwable ignored2) {}
                            boolean auth = Tab.isAuthRequestUrl(newU)
                                    || Tab.isAuthResponseUrl(newU)
                                    || Tab.isAuthRequestUrl(prevU)
                                    || Tab.isAuthResponseUrl(prevU);
                            rst.uxBarHop = srcOk && windowOk && noUserDown
                                    && (family || auth);
                        } catch (Throwable ignored) {}
"""


def t2_detector(ba):
    anchor = ("                        if (rst.uxSrc == 0) rst.uxTapAt = 0L;"
              "   // none: start is the reference")
    assert_count(ba, anchor, 1, "t2 detector anchor")
    return ba.replace(anchor, anchor + "\n" + T2_DETECTOR)


T2_SHOWSITE_OLD = (
    "            vProgress.getLayoutParams().width = Fx.dp(BrowserActivity.this, 20);\n"
    "            vProgress.requestLayout();\n"
    "            vProgress.setVisibility(View.VISIBLE);\n"
    "            // WIP 6 P2: the load-start stub — Volt hides the classic strip\n"
    "            // and lights the sparkline at its 6dp floor instead\n"
    "            if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {\n"
    "                vProgress.setVisibility(View.GONE);\n"
    "                setCapsuleProgress(8);\n"
    "            }")
T2_SHOWSITE_NEW = (
    "            // v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION: a\n"
    "            // redirect hop of the current logical nav does not RE-show\n"
    "            // the bar (the qwen auth chain / the youtube www->m class —\n"
    "            // the owner's \"the loading bar occurs twice; I count after\n"
    "            // the 2nd\"). The gate is the GONE->VISIBLE transition only:\n"
    "            // a hop whose bar is STILL SHOWING (the chain outlived the\n"
    "            // first hop's usable) keeps updating it — ONE continuous\n"
    "            // bar; a hop after the first bar completed stays hidden —\n"
    "            // ONE flash per user tap. The per-hop measurement lines\n"
    "            // stay honest (completeLoadBar still emits per doc; only\n"
    "            // the visual consolidates).\n"
    "            if (!(t != null && t.uxBarHop && barVisualHidden())) {\n"
    "            vProgress.getLayoutParams().width = Fx.dp(BrowserActivity.this, 20);\n"
    "            vProgress.requestLayout();\n"
    "            vProgress.setVisibility(View.VISIBLE);\n"
    "            // WIP 6 P2: the load-start stub — Volt hides the classic strip\n"
    "            // and lights the sparkline at its 6dp floor instead\n"
    "            if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {\n"
    "                vProgress.setVisibility(View.GONE);\n"
    "                setCapsuleProgress(8);\n"
    "            }\n"
    "            }")


def t2_showsite(ba):
    assert_count(ba, T2_SHOWSITE_OLD, 1, "t2 show-site anchor")
    return ba.replace(T2_SHOWSITE_OLD, T2_SHOWSITE_NEW)


T2_BARVISUAL = """
    /** v1.4.37-beta75 (T2) — is the loading indicator CURRENTLY hidden?
     *  (the redirect-bar consolidation's own gate: a suppressed hop only
     *  skips the RE-show — the GONE->VISIBLE transition; Volt reads the
     *  sparkline, the classic strip otherwise). */
    private boolean barVisualHidden() {
        try {
            if (vProgress == null) return true;
            if (com.bolt.browser.util.Volt.isVolt(this)) {
                return vSpark == null || vSpark.getVisibility() != View.VISIBLE;
            }
            return vProgress.getVisibility() != View.VISIBLE;
        } catch (Throwable th) {
            return false;
        }
    }
"""


def t2_barvisual(ba):
    anchor = ("            return now < base + 400L;                  "
              "// usable still in the future\n"
              "        } catch (Throwable ignored) {\n"
              "            return false;\n"
              "        }\n"
              "    }")
    assert_count(ba, anchor, 1, "t2 barVisualHidden anchor")
    return ba.replace(anchor, anchor + "\n" + T2_BARVISUAL)


T2_PROGRESS_OLD = (
    "            } else {\n"
    "                vProgress.setVisibility(View.VISIBLE);\n"
    "                // WIP 6 P2 — the Volt skin hides the classic strip; the\n"
    "                // sparkline carries the load (spec §7.2: 0..100 -> 0f..1f)\n"
    "                if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {\n"
    "                    vProgress.setVisibility(View.GONE);\n"
    "                    setCapsuleProgress(newProgress);\n"
    "                }")
T2_PROGRESS_NEW = (
    "            } else {\n"
    "                // v1.4.37-beta75 (T2) — the redirect-hop consolidation\n"
    "                // at the progress door: the same GONE->VISIBLE gate (a\n"
    "                // suppressed hop keeps a hidden bar hidden — no second\n"
    "                // flash; a showing bar keeps updating — one continuous\n"
    "                // indicator).\n"
    "                Tab bt = tabOf(view);\n"
    "                if (!(bt != null && bt.uxBarHop && barVisualHidden())) {\n"
    "                vProgress.setVisibility(View.VISIBLE);\n"
    "                // WIP 6 P2 — the Volt skin hides the classic strip; the\n"
    "                // sparkline carries the load (spec §7.2: 0..100 -> 0f..1f)\n"
    "                if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {\n"
    "                    vProgress.setVisibility(View.GONE);\n"
    "                    setCapsuleProgress(newProgress);\n"
    "                }")


def t2_progressdoor(ba):
    assert_count(ba, T2_PROGRESS_OLD, 1, "t2 progress-door anchor")
    out = ba.replace(T2_PROGRESS_OLD, T2_PROGRESS_NEW)
    # close the added brace at the else-branch end (the width-math block's
    # closer) — the else branch's final "            }" after the width
    # requestLayout block
    tail_anchor = ("                if (vProgress.getLayoutParams().width != want) {\n"
                   "                    vProgress.getLayoutParams().width = want;\n"
                   "                    vProgress.requestLayout();\n"
                   "                }\n"
                   "            }\n"
                   "        }\n"
                   "\n"
                   "        @Override\n"
                   "        public void onReceivedTitle(WebView view, String title) {")
    assert_count(out, tail_anchor, 1, "t2 progress-door close anchor")
    repl = ("                if (vProgress.getLayoutParams().width != want) {\n"
            "                    vProgress.getLayoutParams().width = want;\n"
            "                    vProgress.requestLayout();\n"
            "                }\n"
            "                }\n"
            "            }\n"
            "        }\n"
            "\n"
            "        @Override\n"
            "        public void onReceivedTitle(WebView view, String title) {")
    return out.replace(tail_anchor, repl)


# ============================================================ T3 edits
T3_BASES_FIELD = """
    /** v1.4.37-beta75 (T3) — the bases of every origin preconnected this
     *  session (the SERP leg's own hit test: a tapped result whose base was
     *  warmed logs 'spec preconnect hit host=<base>' — the ux-nav line's
     *  tap->commit delta for hit vs non-hit taps is the field proof; the
     *  DNS+TLS setup rides inside tap->commit, unreachable from Java
     *  otherwise — the honest measurable proxy). */
    private final java.util.HashSet<String> specPreconnectedBases =
            new java.util.HashSet<String>();
"""


def t3_bases_field(ba):
    anchor = ("    private final java.util.HashSet<String> specPreconnected =\n"
              "            new java.util.HashSet<String>();")
    assert_count(ba, anchor, 1, "t3 bases field anchor")
    return ba.replace(anchor, anchor + "\n" + T3_BASES_FIELD)


T3_SERP_METHOD = """

    /** v1.4.37-beta75 (T3) — THE SEARCH-RESULT PRECONNECT (Via parity): at
     *  the SEARCH-RESULTS commit, the page's OWN top anchors (the first
     *  five distinct external https hosts — the /url?q= redirect form
     *  decoded, the engine's own host skipped) warm through the same
     *  Profile.preconnect machinery the engine leg rides (DNS + TCP/TLS
     *  handshake, ZERO page bytes — the same feature gate, the same
     *  session dedupe, the same api=1/0 lines per origin). The diag:
     *  'spec preconnect serp top=<n> hosts=<bases>' (base domains only —
     *  the no-secret-diag law). The preconnect is the SAFE speculative leg
     *  — NO blocking change rides it (the tail is the page's own CDN
     *  resources, not ads). The hit line + the ux-nav tap->commit deltas
     *  carry the proof; claim the win only if the log proves the delta. */
    private void specPreconnectSerp(WebView view, String url) {
        try {
            if (view == null || url == null || !url.startsWith("http")) return;
            Tab at = activeTab();
            if (at == null || at.web != view) return;   // the active tab's own SERP
            if (!androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.PRECONNECT)) return;
            // the engine's own base domain (the SERP identity — the engine
            // template's host equals the committed page's host)
            String[] engines = getResources().getStringArray(
                    R.array.search_engine_urls);
            int ei = prefs.searchEngine();
            String fmt = engines[Math.max(0,
                    Math.min(engines.length - 1, ei))];
            String engBase = "";
            try {
                engBase = com.bolt.browser.util.Fx.baseDomain(
                        com.bolt.browser.util.Fx.hostOf(
                                new java.net.URL(fmt.replace("%s", "x")).toString()));
            } catch (Throwable ignored2) {}
            String pageBase = com.bolt.browser.util.Fx.baseDomain(
                    com.bolt.browser.util.Fx.hostOf(url));
            if (engBase == null || engBase.isEmpty()
                    || pageBase == null || !engBase.equals(pageBase)) return;
            // the page-side extraction: the first five DISTINCT external
            // https hosts among the SERP's own anchors (privacy: hosts only,
            // no URLs; the /url?q= form decoded; the engine host skipped)
            final String serpJs =
                    "(function(){try{var out=[],seen={};"
                    + "var as=document.querySelectorAll('a[href]');"
                    + "for(var i=0;i<as.length&&out.length<5;i++){"
                    + "var h=as[i].getAttribute('href')||'';"
                    + "if(h.indexOf('/url?')===0){var m2=h.match(/[?&]q=([^&]+)/);"
                    + "if(m2){var q=decodeURIComponent(m2[1]);"
                    + "if(q.indexOf('http')===0)h=q;}}"
                    + "if(h.indexOf('https://')!==0)continue;"
                    + "try{var u=new URL(h,location.href);"
                    + "var b=u.hostname;"
                    + "var bb=b.replace(/^www\\\\./,'');"
                    + "if(!bb||seen[bb])continue;"
                    + "if(bb===location.hostname.replace(/^www\\\\./,''))continue;"
                    + "seen[bb]=1;out.push(b);}catch(e){}}"
                    + "return out.join(',');}catch(e2){return ''}})()";
            view.evaluateJavascript(serpJs, v -> {
                try {
                    String s = v == null ? "" : v.replace("\\"", "");
                    if (s.isEmpty()) return;
                    java.util.ArrayList<String> bases =
                            new java.util.ArrayList<>();
                    for (String h : s.split(",")) {
                        if (h == null || h.isEmpty()) continue;
                        try {
                            String origin = "https://" + h;
                            if (!specPreconnected.add(origin)) continue;
                            String base = com.bolt.browser.util.Fx.baseDomain(
                                    com.bolt.browser.util.Fx.hostOf(origin));
                            if (base != null && !base.isEmpty()) {
                                specPreconnectedBases.add(base);
                                if (!bases.contains(base)) bases.add(base);
                            }
                            // the same machinery the engine leg rides
                            androidx.webkit.ProfileStore ps =
                                    androidx.webkit.ProfileStore.getInstance();
                            androidx.webkit.Profile prof = ps == null
                                    ? null : ps.getOrCreateProfile("default");
                            if (prof == null) {
                                com.bolt.browser.util.Diag.log(
                                        BrowserActivity.this,
                                        "spec preconnect skip reason=no-profile");
                                return;
                            }
                            prof.preconnect(origin);
                            com.bolt.browser.util.Diag.log(
                                    BrowserActivity.this,
                                    "spec preconnect host=" + origin
                                            + " api=1");
                        } catch (Throwable th) {
                            com.bolt.browser.util.Diag.log(
                                    BrowserActivity.this,
                                    "spec preconnect host=https://" + h
                                    + " api=0 cls="
                                    + (th == null ? "?"
                                    : th.getClass().getSimpleName()));
                        }
                    }
                    if (!bases.isEmpty()) {
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "spec preconnect serp top=" + bases.size()
                                + " hosts=" + String.join(",", bases));
                    }
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }
"""


def t3_serp_method(ba):
    anchor = ("            } catch (Throwable t) {\n"
              "                com.bolt.browser.util.Diag.log(this,\n"
              "                        \"spec preconnect host=\" + origin + \" api=0 cls=\"\n"
              "                                + (t == null ? \"?\" : t.getClass().getSimpleName()));\n"
              "            }\n"
              "        } catch (Throwable ignored) {}\n"
              "    }")
    assert_count(ba, anchor, 1, "t3 serp method anchor")
    return ba.replace(anchor, anchor + T3_SERP_METHOD)


T3_COMMIT_HOOK = """
            // v1.4.37-beta75 (T3) — THE SEARCH-RESULT PRECONNECT: the SERP
            // commits -> the page's own top anchors warm (the Via-parity
            // speculative leg; zero page bytes; the hit line + the ux-nav
            // tap->commit deltas carry the proof — claim the win only if
            // the log proves the delta).
            try { specPreconnectSerp(view, url); } catch (Throwable ignored) {}
"""


def t3_commit_hook(ba):
    anchor = ("            try {\n"
              "                com.bolt.browser.adblock.FilterEngine.onFirstPaint(\n"
              "                        BrowserActivity.this);\n"
              "            } catch (Throwable ignored) {}")
    assert_count(ba, anchor, 1, "t3 commit hook anchor")
    return ba.replace(anchor, anchor + T3_COMMIT_HOOK)


T3_HIT_LINE = """
                    // v1.4.37-beta75 (T3) — THE PRECONNECT HIT LINE: a
                    // tap/link nav to a base warmed this session names the
                    // class (the ux-nav line's tap->commit delta for hit vs
                    // non-hit taps is the field proof of the preconnect's
                    // saved handshake — the connection setup rides inside
                    // tap->commit, the honest measurable proxy).
                    try {
                        if (rst.uxSrc == 1 || rst.uxSrc == 2) {
                            String hb = com.bolt.browser.util.Fx.baseDomain(
                                    com.bolt.browser.util.Fx.hostOf(
                                            url == null ? "" : url));
                            if (hb != null && !hb.isEmpty()
                                    && specPreconnectedBases.contains(hb)) {
                                com.bolt.browser.util.Diag.log(
                                        BrowserActivity.this,
                                        "spec preconnect hit host=" + hb);
                            }
                        }
                    } catch (Throwable ignored) {}
"""


def t3_hit_line(ba):
    anchor = "                    touchDropNoteNav(view, rst.uxSrc);"
    assert_count(ba, anchor, 1, "t3 hit line anchor")
    return ba.replace(anchor, anchor + "\n" + T3_HIT_LINE)


# ============================================================ version pins
ABOUT_ENTRY = ("        <!-- v1.4.37-beta75 lands at [0]; the real 1.4.37 keeps its slide -->\n"
               "        <item>1.4.37-beta75|Fixed taps being ignored near the screen edges: "
               "the edge back-swipe used to swallow every touch that landed inside its band, "
               "so links and inputs at the left or right edge needed several tries before "
               "they clicked. Edge taps now click on the first try, and the back/forward "
               "edge swipe still works once the drag is unmistakably horizontal. The "
               "loading bar no longer shows twice on redirect chains (a site hopping www "
               "to m, or a sign-in round trip) — one bar per tap. Google search result "
               "links now get their connection warmed the moment results appear, so "
               "tapping a result saves the connection handshake time. Please report how "
               "it looks.</item>\n")


def version_pins():
    g = rd(GRADLE_P)
    assert_count(g, "versionCode 221", 1, "gradle versionCode")
    assert_count(g, 'versionName "1.4.37-beta74"', 1, "gradle versionName")
    g = g.replace("versionCode 221", "versionCode 222")
    g = g.replace('versionName "1.4.37-beta74"', 'versionName "1.4.37-beta75"')
    wr(GRADLE_P, g)

    s = rd(STRS_P)
    old_comment = ("        <!-- v1.4.37-beta74 lands at [0]; "
                   "the real 1.4.37 keeps its slide -->")
    assert_count(s, old_comment, 1, "strings beta74 comment")
    s = s.replace(old_comment,
                  ABOUT_ENTRY +
                  "        <!-- v1.4.37-beta74 slid to [1]; "
                  "the real 1.4.37 keeps its slide -->")
    wr(STRS_P, s)


def release_wiring():
    r = rd(REL_P)
    anchor = "python3 scripts/test_v1495.py || { echo \"ERROR: beta74 gate failed\"; exit 1; }"
    assert_count(r, anchor, 1, "release wiring anchor")
    block = (
        "\n# ---- 1y-75. v1.4.37-beta75 — THE EDGE-NAV TAP FIX + THE REDIRECT-BAR\n"
        "# CONSOLIDATION + THE PRECONNECT PROBE (rung #167, counted from the\n"
        "# run_gates extraction — 166 live before; the brain's beta75 brief at\n"
        "# MAINTAINER b6abf28; the owner's beta74 field log anchored the pon=0\n"
        "# dispatch drop: the edgeNav OnTouchListener returned TRUE on DOWN\n"
        "# within the 22dp band, consuming edge taps — the WebView never saw\n"
        "# the DOWN). T1 the observe-on-DOWN / intercept-on-MOVE law: the\n"
        "# overlay is the exclusion-rects host only (a plain View never\n"
        "# consumes — the tap falls through and CLICKS first try); the\n"
        "# activity-level observer arms on the z-faithful band hit + the\n"
        "# selection veto, and only a horizontal MOVE past slop (dx>14dp,\n"
        "# dx>dy*1.5) pushes a synthetic ACTION_CANCEL and owns the swipe to\n"
        "# the UP (EdgeNav.decide commits back/forward; the toolbar-swipe's\n"
        "# own pattern); T2 the redirect-bar consolidation: the redirect-hop\n"
        "# detector (src none|link + within ~6s of the previous hop's\n"
        "# start-or-commit + NO user DOWN between + the same base domain or\n"
        "# an auth-shaped URL) flags the doc (Tab.uxBarHop) and the show\n"
        "# sites skip ONLY the GONE->VISIBLE re-show (one bar per user tap;\n"
        "# the per-hop measurement lines stay honest); T3 the preconnect\n"
        "# probe: the SERP's own top-5 external hosts warm at the search\n"
        "# commit (Profile.preconnect, zero page bytes) + the 'spec preconnect\n"
        "# serp/hit' lines — the ux-nav tap->commit deltas carry the proof, NO\n"
        "# blocking change (the tail is the page's own CDN resources).\n"
        "python3 scripts/test_v1496.py || { echo \"ERROR: beta75 gate failed\"; exit 1; }")
    r = r.replace(anchor, anchor + "\n" + block)
    wr(REL_P, r)


def main():
    ba = rd(BA_P)
    ba = t1_overlay_plain(ba)
    ba = t1_fields(ba)
    ba = t1_dispatch(ba)
    ba = t2_detector(ba)
    ba = t2_showsite(ba)
    ba = t2_barvisual(ba)
    ba = t2_progressdoor(ba)
    ba = t3_bases_field(ba)
    ba = t3_serp_method(ba)
    ba = t3_commit_hook(ba)
    ba = t3_hit_line(ba)
    wr(BA_P, ba)

    tab = rd(TAB_P)
    tab = t2_tab(tab)
    wr(TAB_P, tab)

    version_pins()
    release_wiring()

    # post-verify
    ba = rd(BA_P)
    for marker in [
        "edgeNavView = new View(this);",
        "private boolean edgeNavObserveDown(android.view.MotionEvent e)",
        "private boolean edgeNavOwnsPoint(android.view.MotionEvent e)",
        "edgeNavTracking = edgeNavObserveDown(e);",
        "enHorizontal = true;",
        "super.dispatchTouchEvent(c);",
        "rst.uxBarHop = srcOk && windowOk && noUserDown",
        "if (!(t != null && t.uxBarHop && barVisualHidden())) {",
        "if (!(bt != null && bt.uxBarHop && barVisualHidden())) {",
        "private boolean barVisualHidden()",
        "private void specPreconnectSerp(WebView view, String url)",
        "spec preconnect serp top=",
        "spec preconnect hit host=",
    ]:
        assert marker in ba, "post-verify missing: " + marker
    assert "return tracking;" not in ba
    assert ba.count('"edgeNav commit=" + (go') == 1
    assert ba.count('"edgeNav down=1 side=" + side') == 1
    assert ba.count('"edgeNav arm=1 door=bolt side="') == 1
    tab = rd(TAB_P)
    assert "public boolean uxBarHop = false;" in tab
    print("beta75_edits: ALL LANDED (BrowserActivity + Tab + gradle + "
          "strings + release.sh)")


if __name__ == "__main__":
    main()
