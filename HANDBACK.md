# HANDBACK.md — v1.4.37-beta74 (the brain's review channel)

THE KEYBOARD-OPEN CLICK FIX + THE TAIL-REQUEST BREAKDOWN ROUND (the
brain's beta74 brief, MAINTAINER 1828442; the owner's beta73
head-to-head: Bolt 12.55 / 9.47 / 17.37 s vs Via 10.68 / 6.80 / 14.17
— Via wins every site; the beta73 ux-phases line proves FIRST PAINT
COMPETITIVE (commitToPaint 5-51 ms), the gap is the TAIL
(paintToFinish 1.4-5.3 s + adTailSettle 1.4-3.5 s, tailReq up to 107);
the beta73 click-registration diagnostic ANCHORED the touch drop:
'touch drop host=qwen.ai kb=1 load=done renderer=idle clickable=1
fling=0 pon=1 downToClick=-1' — the keyboard-open tap->click
synthesis failure. THE LOOP LAW governed the whole round: plan ->
produce from the live tree + MAINTAINER + HANDBACK + the field log +
the prompt -> review -> re-review -> 3 consecutive clean reviews
before every push and the publish; the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 221 / "1.4.37-beta74", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='221' versionName='1.4.37-beta74').
- APK 2,694,756 B (the 3,000,000 B law), md5
  93cf98e55936a5c0ac1f596aad06e148 — matched across the built APK,
  the staged download/ copy, BOTH repos' published assets AND the
  anonymous live download (the pipeline's own download-back verify +
  the anonymous re-download).
- SOURCE release id 496523048, RELEASES release id 496523194 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the asset
  name Bolt-v1.4.37-beta74.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (the pipeline's own beta-aware
  verification leg); main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta74 at the wip P2 head 3b3e5d6b exactly
  (code-tree-identical — no doc riders after P2), pushed BEFORE the
  release creation (the stage stamps: gates smoke build tag stage
  pubsrc pubrel — the tag leg precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the TWENTIETH straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant).
- The chain: bf907188 (CHANGELOG FIRST) + 8ecf2552 (P1 the code, the
  compile leg GREEN before the push: BUILD SUCCESSFUL, APK 2,694,756 B,
  cert-verified on the built APK; the exact-anchor edits ride
  scripts/beta74_edits.py, the anti-recycle evidence) + 3b3e5d6b (P2
  the infra) + this handback commit.
- The FULL 166-rung ladder ALL GREEN (rung #166 = test_v1495, counted
  from the run_gates extraction — 165 live before; the transcript
  scripts/v1437b33/ladder_166.txt: 166 rungs, 166 PASS, 0 FAIL, the
  sliced three-chunk run) + the Robolectric suite 98/0/3
  (scripts/v1437b33/robolectric.txt WITH the test-results XML counts
  line — the beta73 baseline held; the round added NO Robolectric test:
  the repair + the breakdown are probe-instrumented) + release.sh exit
  0 in ONE natural invocation (all seven stages stamped).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (verified BEFORE any edit): the beta73 diagnostic's
anchored line decodes exactly as the brief read it — touchDropCheck
L4389-4425's ladder: clickable=1 (the hit-test gate passed: the tap
hit the a/button/role/onclick/input/select/textarea/label family),
pon=1 (the pointerup/touchend counter incremented: the input ARRIVED
at the page — NOT a dispatch drop), kb=1 (keyboardLikelyOpen at the
DOWN), downToClick=-1 (no DOM click fired in the ~800 ms window) —
the input arrives but the click never synthesizes while the IME is
open. The brief's candidate #1 (defer the IME-hide resize) was
INVESTIGATED against the live tree and REFUTED (§6.1): the activity
is windowSoftInputMode=adjustResize — the system's own window resize
on IME-hide is not deferrable from the app side; Bolt's OWN padding
contribution already rides the beta36 MID-IME HOLD (verified live: the
kbBarHidden release converges to the pre-IME values — applyContent-
Insets' curT==tp && curB==bp early-return fires, NO Bolt-side resize
in the common path). The implemented fix is the brief's own candidate
#2: anchor the synthesized click to the DOWN hit-test target.

T2's ground truth: no per-consult breakdown existed — the beta73
watcher counted consults (tailReq) but never named them; the verdict
sites all rode noteNetTally (the ONE chokepoint — the ring rides it
with no new call arms).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1a — THE DOWN-TARGET ANCHOR (the DOWN read stores __boltTD)

```java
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
                    + "window.__boltTD=c;"
                    + "return Date.now()+':'+(window.__boltClickN||0)"
                    + "+':'+(window.__boltPon||0)+':'+(c?1:0);"
                    + "}catch(e){return ''}})()",
                    v -> {
                try {
                    if (tdropAt != myDown || tdropView != dw) return;  // stale
                    String s = v == null ? "" : v.replace("\"", "");
                    String[] p = s.split(":");
                    if (p.length == 4) {
                        tdropPage0 = Long.parseLong(p[0]);
                        tdropClick0 = Long.parseLong(p[1]);
                        tdropPon0 = Long.parseLong(p[2]);
                        tdropHit = Integer.parseInt(p[3]);
                    }
    ```

### T1b — THE REPAIR ARM (the tap-shape UP gates both legs)

```java
            final long myDown = tdropAt;
            ui.postDelayed(() -> touchDropCheck(myDown), 800L);
            // v1.4.37-beta74 (T1) — THE KEYBOARD-OPEN CLICK GUARD: the
            // repair leg arms at the same tap-shape gate, ~350 ms ahead
            // of the check (the native synthesis — when it works — lands
            // within a frame or two of the UP, so a click that has not
            // landed by ~450 ms post-DOWN is dead for the anchored
            // class; the check at ~800 ms stays the failure channel).
            ui.postDelayed(() -> touchDropRepair(myDown), 450L);```

### T1c — THE KEYBOARD-OPEN CLICK GUARD (the anchored repair)

```java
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
                    String s = v == null ? "" : v.replace("\"", "");
                    if (!"1".equals(s)) return;   // gone / a click landed / no input
                    long ms = android.os.SystemClock.uptimeMillis() - myDown;
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch repair kb-click host=" + tdropHost
                            + " downToClick=" + ms);
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }
```

### T2a — THE TAIL RING CHOKEPOINT (noteNetTally)

```java
    /** count one verdict for THIS VIEW's tab's tally (IO thread safe —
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
    }```

### T2b — ONE OF THE SIX VERDICT CALL SITES (the block leg)

```java
                    // v1.4.37-beta66 — the tally counts the verdict class
                    // from here (a refused request, whether the interceptor
                    // answers it or the tunnel's refusal is the block)
                    noteNetTally(view, true, Fx.baseDomain(u.getHost()),
                            request.isForMainFrame());```

### T2c — THE RING'S PER-NAV RESET

```java
                        rst.netIntercepts = 0;
                        rst.netMain = 0;
                        rst.netSub = 0;
                        // v1.4.37-beta74 (T2) — the tail ring resets with
                        // the counters (the breakdown is per-document).
                        rst.netTailRing.clear();```

### T2d — THE SETTLE WATCHER'S BREAKDOWN EMIT

```java
                        + " tailReq=" + Math.max(0, ni - t.uxTailBase));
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
                            String[] f = rec.split("\\|");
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
            } else {```

### T2e — THE TAB FIELD

```java
    // v1.4.37-beta74 (T2) — THE TAIL-REQUEST BREAKDOWN's own ring: the
    // bounded 128-entry verdict-consult log ("base|type|verdict|atMs",
    // base domains only — the no-secret-diag law) under netTallyMon;
    // recorded at noteNetTally (the ONE chokepoint every verdict site
    // rides), reset with the document beside the counters, read by the
    // settle watcher's breakdown at the tail's settle. The bound keeps
    // a pathological tail honest (the oldest entries evict; the phases
    // line's tailReq stays the full count).
    public final java.util.ArrayDeque<String> netTailRing =
            new java.util.ArrayDeque<>();
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta74.py — RED exit-1-by-design on the
pristine beta73 worktree (the tag v1.4.37-beta73 = b29a4759 via `git
worktree add`): **20 failures** — no repair leg, no __boltTD anchor,
no repair expression, no Java gates, no proof line, no tail ring, no
breakdown line, the version pins 220/beta73, the wiring absent. The
transcript rides scripts/v1437b33/red_instant_load_probe.txt (the
tail: the version-pin failures + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins + node --check on the
assembled repair expression (the standing beta48 syntax law) + THE
REPAIR POLICY SIM (node, the REAL extracted counter + the mock DOM
whose elementFromPoint+closest resolves the clickable el with
isConnected + click()): the anchored tap's input arrives (pon+2, no
native click) -> the repair fires el.click() on the DOWN target ->
__boltClickN increments -> the ~800 ms check reads it -> clean SILENT
(the drop line stops for the covered class); the element-gone repair
declines ('0' — the drop line stays its channel); a click that landed
first declines ('c' — NO double); the pon=0 dispatch drop declines
('p'); THE BETA73-POLICY SIM (the repair leg absent) reads clickN ==
baseline at the check -> the drop line fires — the RED outcome the
instrument discriminates on; + the aggregation sim (the top-2 groups +
the blocked/allowed counts + the slowest holder + the pre-finish
filter + the no-consults emit gate).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE KEYBOARD-OPEN TAP TEST (field ask #1): open the keyboard on a
  page (type in the page's own search field), tap a link/button — it
  clicks FIRST TRY now. The deciding lines: `touch repair kb-click
  host=<base> downToClick=<ms>` (the fix's own proof — the anchored
  drop detected + the click delivered on the DOWN target at the ms
  named); the `touch drop ... clickable=1 pon=1 downToClick=-1` line
  STOPS for the covered class (a surviving line + no repair line =
  the element-left-the-document class — an SPA re-render between the
  tap and the repair, the named next-corpse channel); a normal clean
  tap stays SILENT.
- THE HEAD-TO-HEAD STOPWATCH (field ask #2): dhakatribune/yt/cricinfo
  vs Via. The deciding line: `ux tail host=<base> top=<host:type:
  verdict xN>[;<entry2>] blocked=<n> allowed=<n> slowest=<host> <ms>`
  — the ad-initiator chain BY NAME (blockable — the beta75 lever)
  vs the page's own lazy resources (the careful trade); the slowest
  holder names which host held the tail open longest past the finish.
  The `ux phases host= commitToPaint= paintToFinish= adTailSettle=
  tailReq=` line rides unchanged (the code phases vs the network
  variance).
- The frozen set reads unchanged: `dark e2 host= engine=algdark`
  per nav, the E2 default, the load-bar lines, `filters ready ...`,
  fpsAvg>=55.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE REFUTED CANDIDATE #1 (defer the IME-hide resize) — the
   round's material disagreement, evidence on the record**: the
   brief's first candidate is NOT implementable app-side — the
   activity is adjustResize (the system's own window resize on
   IME-hide cannot be deferred from the app), Bolt's OWN padding
   contribution already rides the beta36 mid-IME hold (verified live:
   the kbBarHidden release converges to the pre-IME values — the
   padding early-return fires, no Bolt-side resize in the common
   path), and flipping windowSoftInputMode mid-gesture (the runtime
   adjustNothing dodge) is the beta36 IME-corpse class — refused.
   The shipped fix is the brief's own candidate #2 (anchor the
   synthesized click to the DOWN hit-test target), armed as the
   ~450 ms repair.
2. **THE REPAIR TIMING (~450 ms, not the 800 ms check)**: the brief
   demanded the click "MUST synthesize on the DOWN target" without a
   moment; arming the repair at ~450 ms post-DOWN (the tap-shape UP
   confirmed the tap; the native synthesis — when it works — lands
   within a frame or two of the UP, so a click that has not landed by
   ~450 ms is dead for the anchored class) means the counter read at
   the ~800 ms check goes clean-SILENT — meeting the brief's own
   "the drop line stops on keyboard-open clickable taps" criterion. A
   repair at the 800 ms check itself would have logged the drop line
   beside the repair — the criterion unmet. The named trade: a native
   click arriving AFTER the repair would double the click — bounded
   by the anchored class's observed behavior (the beta73 log: every
   anchored read was downToClick=-1 with ZERO late lines in the
   class).
3. **THE TOP-2 EXTENSION**: the brief's line named a single top entry;
   the emit carries the top-2 groups (one host rarely names a chain —
   the brief's own "names the ad-initiator chain" ask). Additive; the
   field label unchanged.
4. **THE SLOWEST PROXY**: the renderer-side fetch durations are not
   visible to the interceptor — slowest= carries the
   latest-arriving consult's delay past the finish (the honest
   measurable proxy; the host that held the tail open longest), named
   in the code's own comment.
5. **The loop's catches (the paper trail)**:
   (a) beta74_edits.py's first draft died at its own Python syntax
       error (an unclosed triple-quote in the DOWN-read edit) AND its
       first anchor mis-read the comment style (` * ` javadoc vs the
       file's `//` lines — the anchor count asserted 0 and refused to
       land the edit: the assert-first edit script catching its own
       author, the standing pattern).
   (b) THE v1488 RE-POINT CORPSE (the ladder's own catch): my first
       dated re-point of the adult-leg pin dropped the contiguous arm
       and re-anchored the split window on the FIRST isAdultHost —
       which is the shouldOverrideUrlLoading site, NOT the
       interceptor's (BA.split('isAdultHost')[1] stops before the
       interceptor's own adult block). Repaired to the contiguous
       4-arg form + the [2] window re-anchored on the interceptor's
       own isAdultHost; the correction recorded in
       scripts/beta74_repoints.py itself.
   (c) The first compile died at the recycled sandbox's stale
       .gradle-home transforms metadata (the beta43 law paid again:
       rm caches/8.9/transforms + workerMain, they re-seed).
   (d) The probe's refutation pin first hunted the CHANGELOG's
       wrapped phrase (it wraps across lines — the contiguous needle
       could never match); re-cut to line-safe fragments.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta75 (the brain's call, the field read decides): THE TAIL PERF FIX
  from the breakdown's data (block the ad-initiator chain earlier /
  the careful lazy-resource trade — NO blind blocking change, the b64
  Fast-truth lesson); the BATCH-SELECTION UX (the owner's standing
  ask: downloads multi-select, the settings darkening/desktop
  per-site batch); the element picker; the diagnostics round
  (version-stamp + the sweep-docstring chain + the chain-debt
  doubles + the dual-python deps).
- THE E2-era watch items (carried): the wrong-verdict heal question on
  a fresh host; the repair's double-click residue class (a native
  click surviving past 450 ms — the field log's late lines would
  name it).
