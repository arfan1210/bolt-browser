# HANDBACK.md — v1.4.37-beta72 (the brain's review channel)

THE NATIVE-DARK PROMOTION + THE TOUCH-DROP DIAGNOSTIC ROUND (the brain's
beta72 brief, MAINTAINER b2d13b9; the owner's beta71 E2-DEVICE-READ
field log: Bolt(E2) 33.13 s vs Via 29.87 s — near parity, cricinfo
FASTER (13.77 vs 14.67); the E1 filter engine WAS the ~15 s culprit;
the new headline TOUCH RESPONSIVENESS — "I had to click multiple times
and retries to ensure the touch was registered" — with the objective
metrics CLEAN). THE LOOP LAW governed the whole round: plan -> produce
from the live tree + MAINTAINER + the field log + the prompt -> review
-> re-review -> 3 consecutive clean reviews before any push/publish;
the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 219 / "1.4.37-beta72", read back from inside the
  anonymously-downloaded published APK (aapt2 badging).
- APK 2,676,612 B (the 3,000,000 B law), md5
  b0829e83802191921703af38154d7f0d — matched across the built APK,
  the staged download/ copy, BOTH repos' published assets (the
  pipeline's own download-back verify + the anonymous live download).
- SOURCE release id 495987441, RELEASES release id 495987603 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the asset
  name Bolt-v1.4.37-beta72.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (API-verified: the LIVE OK
  [/RELEASES /latest] line — the beta law's own check leg); main
  UNMOVED (the owner's 3db4439 at the tip).
- THE TAG v1.4.37-beta72 at 1881cb480c = THE WIP P2 HEAD EXACTLY
  (code-tree-identical; the beta71 doc-rider law held — the tagged
  tree IS the P2 tree), pushed BEFORE the release creation (the stage
  stamps order the tag leg before pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the EIGHTEENTH straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant).
- The chain: 7e7ae8df37 (CHANGELOG FIRST) + 12473350f0 (P1 the code,
  compile leg GREEN before the push: BUILD SUCCESSFUL, APK 2,676,612 B,
  cert-verified) + 1881cb480c (P2 the infra) + this handback commit.
- The FULL 164-rung ladder ALL GREEN (rung #164 = test_v1493, counted
  from the run_gates extraction — 163 live before; the transcript
  scripts/v1437b31/ladder_164.txt — the sliced three-chunk run, 164
  rung lines, 0 failures) + the Robolectric suite 98/0/3
  (scripts/v1437b31/robolectric.txt — WITH the test-results XML counts
  line; the suite GREW: darkCommitPass_nativeDefault is the
  promotion's own Robolectric pin) + release.sh exit 0 in ONE
  invocation (all seven stages stamped: gates smoke build tag stage
  pubsrc pubrel).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1 — the promotion's ground truth (live before any edit): the E2
device-leg ALREADY existed whole from beta70 (Tab.applyWebDark's
allowed-bit law + the verdict gate reading the disk store;
runWebDarkPass's E2 branch with the allowed-bit re-assert + the
'dark e2 host= engine=algdark' diag + the return-before-learning; the
E1 paint legs gated at their own doors — the two return-guards, the
three branch-doors, the armCosmeticDocStart dark-half gate) — with the
default OFF and the verdict-learning STOOD DOWN under E2 (the beta70
comment's stance: "an E2-era verdict would poison E1 when the owner
flips back — every cache write lives behind this return"). The beta72
brief's promotion = flip the default + close the E2-trap by LEARNING
instead of standing down — verified against the live probe:
darkIsNowJs is pure getComputedStyle/elementFromPoint reads (the
applied-theme consult reads computed color-scheme tokens), so the
native darkener's compositor-time filter NEVER reaches the probe's
reads — the E2-era verdict is the site's own native-dark-vs-light
truth, engine-neutral. The ONE behavioral hole the promotion left:
the Robolectric darkCommitPass_oncePerDocument test pinned the E1
chain's commit-pass breadcrumb, which never fires under the native
default — §6.3.

T2 — the touch-drop diagnostic's ground truth: the objective metrics
were already clean (fps 60/59 ftJank=0; no touch-latency line; the
b66 touch latch rides WebPool.noteTouchActive on DOWN/UP; the activity
dispatchTouchEvent observers only arm on toolbar-swipe + the 24dp
scroll-show drag — neither intercepts content taps). The remaining
suspects (renderer-busy during load/E2 settling; double-tap-zoom
detection on non-strict viewports; the Google results re-focus) are
NOT observable without an instrument — the diagnostic ships it,
measurement-only.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1 — the promotion (Prefs.darkEngineE2 — the default flips ON)

```java
     *  bake-off's device half). v1.4.37-beta72 (T1) — THE PROMOTION:
     *  the owner's E2 device read validated the native paint (Bolt
     *  33.13 s vs Via 29.87 s — cricinfo FASTER than Via; the E1
     *  filter engine was the ~15 s culprit), so the NATIVE Chromium
     *  darkener (setAlgorithmicDarkeningAllowed) is the DEFAULT —
     *  VERDICT-GATED, never blind: it owns the web paint for every
     *  resolved-dark host whose learned verdict is not native-dark
     *  while the verdict probe KEEPS LEARNING under the native paint
     *  (session + disk) — a NEW native-dark host heals after its
     *  first visit (the named trade: one brief first-visit
     *  double-dark). The E1 filter cascade (the doc-start seed, the
     *  commit-door paint chain, the settle/watch/dedup probes, the
     *  late re-probe, the lightresidue walks) stands DOWN — zero JS,
     *  zero settle tail (the per-page overhead the bake-off named:
     *  z.ai usable 5.4 s under engine=filter). Classic (the E1 filter
     *  engine, the beta71 default) stays reachable in Appearance's
     *  engine-choice row (the 2-tap law); a flip bumps the webGen
     *  live-sweep channel. */
    public boolean darkEngineE2() { return b("darkEngineE2", true); }
```

### T1 — THE VERDICT-LEARNING LEG (runWebDarkPass's E2 branch; the
E2-trap guard the promotion rides)

```java
                // v1.4.37-beta72 (T1) — THE VERDICT-LEARNING LEG (the
                // E2-trap guard the promotion rides): the probe runs
                // ONLY for a still-unlearned host (no session verdict,
                // no disk verdict — the first-visit chain stays, the
                // verdict must be born); the born verdict rides BOTH
                // stores and the allowed-bit re-asserts against it right
                // here (the in-document heal). The E1 paint legs (the
                // inversion sheet, the settle, the watch, the walks)
                // never run under the native engine.
                try {
                    if (siteDarkNow(host)) {
                        final String ck = darkCacheKey(host, base);
                        Boolean e2vc;
                        synchronized (darkVerdictCache) {
                            e2vc = darkVerdictCache.get(ck);
                        }
                        if (e2vc == null) e2vc = darkVerdictDiskGet(ck);
                        if (e2vc == null) {
                            view.evaluateJavascript(
                                    MediaHook.darkIsNowJs(), ev -> {
                                try {
                                    boolean nativeDark = "1".equals(
                                            ev == null ? "0" : ev.replace("\"", ""));
                                    // the pin law rides the E2 probe too
                                    // (a pinned host's verdict writes LIGHT —
                                    // the darkener stays forced on it)
                                    if (nativeDark && darkPinnedForce(host)) {
                                        nativeDark = false;
                                    }
                                    synchronized (darkVerdictCache) {
                                        darkVerdictCache.put(ck, nativeDark);
                                    }
                                    darkVerdictDiskPut(ck, nativeDark);
                                    // the allowed-bit re-reads the BORN
                                    // verdict: a native-dark host's own
                                    // paint takes over (the first-visit
                                    // heal, in-document)
                                    try {
                                        Tab vt = tabOf(view);
                                        if (vt != null) {
                                            vt.applyWebDark(
                                                    BrowserActivity.this, view);
                                        }
                                    } catch (Throwable ignored) {}
                                } catch (Throwable ignored) {}
                            });
                        }
                    }
                } catch (Throwable ignored) {}
                return;
```

### T1 — the allowed-bit law (Tab.applyWebDark — the gate itself
byte-identical from beta70; the comment re-points to the promotion)

```java
            boolean e2Allowed = false;
            try {
                Prefs pe = Prefs.get(c);
                e2Allowed = pe.darkEngineE2()
                        && pe.siteBool(Fx.hostOf(url == null ? "" : url),
                                "dark", pe.webDark())
                        && !nativeDarkVerdict(c, url);
            } catch (Throwable t) {}
```

### T1 — THE ENGINE CHOICE (AppearanceActivity — the 2-tap law: one
tap cycles Native (default) / Classic E1)

```java
        final TextView e2Val = new TextView(this);
        e2Val.setTextColor(Fx.accentText(this));
        e2Val.setTextSize(13);
        e2Val.setTypeface(com.bolt.browser.util.Ui.medium());
        e2Val.setMaxLines(1);
        e2Val.setText(prefs.darkEngineE2() ? "Native" : "Classic");
        ...
        e2Row.setOnClickListener(v -> {
            try {
                boolean on = !prefs.darkEngineE2();
                prefs.set("darkEngineE2", on);
                e2Val.setText(on ? "Native" : "Classic");
                try {
                    com.bolt.browser.util.Diag.log(this,
                            "dark e2 toggle on=" + (on ? 1 : 0));
                } catch (Throwable ignored) {}
                // the LIVE channel: the resume sweep strips E1's paint
                // + re-asserts the allowed bit + re-arms the payloads
                Fx.webGen++;
            } catch (Throwable ignored) {}
        });
```

### T2 — the touch-drop diagnostic's legs (BrowserActivity;
measurement-only — taps fall through untouched)

```java
                // v1.4.37-beta72 (T2) — the touch-drop diagnostic's DOWN
                // leg (measurement-only; taps fall through untouched).
                touchDropNoteDown(e);
```

```java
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
```

```java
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
```

### T2 — THE VIEWPORT-META RECORD (per nav, at the commit door — the
double-tap-zoom correlation)

```java
            // v1.4.37-beta72 (T2) — THE VIEWPORT-META RECORD (per nav —
            // the double-tap-zoom correlation leg of the touch-drop
            // diagnostic): a page WITHOUT a strict width=device-width
            // viewport keeps the WebView's double-tap-zoom detection
            // armed — its ~300 ms hold on a single tap is a named
            // touch-drop suspect; the per-nav strictness line rides
            // beside the touch-drop lines so the next field log
            // correlates them directly (strict = device-width, loose =
            // a viewport meta without it, none = no meta).
            try {
                view.evaluateJavascript(
                        "(function(){try{var m=document.querySelector("
                        + "'meta[name=viewport]');if(!m)return 'none';"
                        + "var c=(m.getAttribute('content')||'');"
                        + "return /width\\s*=\\s*device-width/i.test(c)"
                        + "?'strict':'loose';}catch(e){return 'none'}})()",
                        vr -> {
                    try {
                        com.bolt.browser.util.Diag.log(
                                getApplicationContext(), "viewport host="
                                + com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(
                                                url == null ? "" : url))
                                + " meta=" + (vr == null ? "none"
                                : vr.replace("\"", "")));
                    } catch (Throwable ignored) {}
                });
            } catch (Throwable ignored) {}
```

### THE ROBOLECTRIC PIN OF THE PROMOTION (ViewportGatesTest — the
suite's own evidence channel)

```java
    @Test
    public void darkCommitPass_nativeDefault() {
        ...
        client().onPageCommitVisible(t.web, "https://chat.example.com/room");
        assertTrue("the E2 diag line fired for the host under the default "
                + "engine (the allowed-bit re-assert's own breadcrumb)",
                diagCount("dark e2 host=chat.example.com engine=algdark") >= 1);
        assertEquals("the E1 chain's commit-pass breadcrumb NEVER fires "
                + "under the native default (the cascade stood down)",
                0, diagCount("dark commit-pass"));
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta72.py — RED exit-1-by-design on the
pristine beta71 worktree (the pre-P1 local tree, byte-identical to
1881cb48's parent code): 13 failures — the E1 default (the device-test
debug switch), the stand-down learning (no verdict leg at the commit
door), the device-test switch row, no touch-drop diagnostic, no
viewport record, the version pins 218/beta71. The transcript rides
scripts/v1437b31/red_instant_load_probe.txt; the tail:

```
  - the drop line: touch drop host=<base> kb=<0|1> load=<phase> renderer=<busy|idle> downToNav=-1 — ...
  - versionCode 219 / versionName 1.4.37-beta72
```

GREEN on this tree (ALL GREEN; the four sims over the owner's own
device-read numbers: the first-visit heal — visit 1 unknown verdict ->
allowed(1) (the brief double-dark window) -> the verdict born
native-dark -> allowed(0) in-document and on every later visit; the
light host keeps the native paint; the Classic opt-out byte-identical;
the settle-tail root kill — the E1 dark tail rode commit+2900, under
E2 dark=0 on every nav).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE NATIVE DEFAULT (the headline): every dark host now paints
  Chromium's own darkening — zero JS, zero settle tail (the field read
  already proved the shape under the device-test toggle: dark=0 on
  every nav, usable google 1454 / dhakatribune 2048 / youtube 1590 /
  cricinfo 1565). The deciding lines: `dark e2 host= engine=algdark`
  per host (the default now emits it WITHOUT the toggle) + the
  per-site stopwatch (field ask #1).
- THE FIRST-VISIT HEAL (the named trade): a FRESH native-dark host's
  first visit reads `dark e2 host=<host>` + the verdict born (the
  probe leg) — the double-dark window ends when the allowed-bit
  re-asserts; the next visit rides the disk verdict (the site's own
  dark). The deciding read: images intact, no double-dark after the
  heal, no flash, fps>=55 on a FRESH host (field ask #1).
- THE TOUCH-DROP DIAGNOSTIC (the pinpoint): reproduce the "click
  multiple times" on Google results; the log reads `touch drop
  host=google.com kb=<0|1> load=<phase> renderer=<busy|idle>
  downToNav=<ms|-1>` — downToNav=-1 = input-dispatch (the tap never
  clicked); downToNav=<ms> (late) = renderer-busy (the click
  delayed); kb=1 = the keyboard-re-focus suspect; the paired
  `viewport host= meta=` line carries the double-tap-zoom correlation
  (meta=loose/none + downToNav~300-600 = the zoom-detection hold).
  `touch latency=<ms>` (the main-thread leg) stays the pairing. The
  FIX rides beta73 from this evidence — no blind fix shipped.
- The engine fallback: Appearance -> Dark engine -> one tap -> Classic
  (the 2-tap law) — E1 returns byte-identical, `dark e2 toggle on=0`
  on the flip.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **The beta70 "E2-era verdict would poison E1" stance is REFUTED by
   the probe's own reads** (and the brain's beta72 law was RIGHT): the
   beta70 comment claimed the verdict cache "never learns under the
   native paint" because an E2-era verdict "would poison E1 when the
   owner flips back". Verified against the live MediaHook: darkIsNowJs
   is exclusively getComputedStyle/elementFromPoint reads (luminance
   of computed backgroundColors + the applied-theme computed tokens) —
   Chromium's algorithmic darkening rides the compositor and never
   rewrites the computed styles, so the E2-era verdict IS the site's
   own truth, engine-neutral, and flipping back to E1 consumes it
   identically. zai agrees with the brain's promotion on this point,
   WITH EVIDENCE (the probe source); the comment re-point rides
   runWebDarkPass's promotion block. The residual honest nuance: a
   WRONG first-visit verdict (content not yet painted at the commit
   instant) has no E1-era sub-second heal legs under E2 — the next
   visit re-decides only if the cache drops; the fresh-host field ask
   covers the class.
2. **THE LADDER'S 12-RUNG CHANGELOG-SECTION CATCH** (the loop's own):
   the first ladder run died at rungs 97-108 (the v1437f-q family):
   those gates pin the LIVE version's CHANGELOG section — the CHANGELOG
   entry must exist in the local tree BEFORE the ladder run (the
   CHANGELOG-FIRST law is load-bearing for the LADDER, not just the
   repo history). The entry landed; the re-run read 164/164 ALL GREEN
   (the transcript is the clean one).
3. **THE ROBOLECTRIC DEFAULT-FLIP PIN CLASS**: darkCommitPass_oncePerDocument
   FAILED under the promotion (the E1 commit-pass breadcrumb never
   fires when the default engine is native). The honest fix is NOT
   deleting the test: the test measures the CLASSIC engine's own
   per-document law, so it pins the engine (`prefs.set
   ("darkEngineE2", false)`, restored to true at the end) — and the
   promotion gained its OWN Robolectric pin (darkCommitPass_
   nativeDefault: the E2 line fires once per host; the E1 breadcrumb
   never fires). The suite grew 97/0/3 -> 98/0/3. The standing lesson:
   a behavior test measuring X must pin X's enabling flag when X's
   default flips.
4. **THE WORKERMAIN RECYCLE CORPSE** (the fresh-sandbox class): gradle
   testDebugUnitTest died with "Could not find or load main class
   worker...GradleWorkerMain" — the recycled sandbox left
   .gradle-home/caches/8.9/workerMain EMPTY (lock file, no jar). rm
   -rf workerMain + .tmp healed it (the second run went green). Same
   family as the beta71 transforms catch. Recorded for the next fresh
   sandbox.
5. **THE PIN-WRAP RE-CUTS** (the beta71 javadoc-spacing class again):
   the probe's first draft pinned "THE PROMOTION'S LEARNING LAW" — the
   comment wraps it across two lines ("...LEARNING\n// LAW:"); caught
   by the first GREEN run (1 failure), re-cut to the contiguous
   "THE PROMOTION'S LEARNING". Two test_v1493 pins hit the same class
   ("the allowed-bit re-reads the BORN verdict" wraps; the Prefs
   comment phrase wraps) — all caught by the gate's own run before any
   push. The standing rule stands: pin the WRAPPED text, never the
   prose across the wrap.
6. **THE P2 PUSH'S DIRECTORY-ENTRY ABORT**: the first P2 push died on
   `scripts/v1437b31/` (IsADirectoryError — git status reports the
   untracked DIR, not its files). The ref never moved (force=false
   held; the aborted attempt minted only orphan blobs, content-addressed
   and reused). The file list expanded to the three transcript files;
   the push landed. The gitdata script now takes FILES ONLY — the
   standing recipe note.
7. **THE renderer=busy PROXY HONESTY**: Java cannot read the WebView
   renderer's own queue on API 29 — the drop line's renderer= field
   reads the DOCUMENT LOAD WINDOW in flight (loadingNow || commit
   without finish — the named-suspect window "busy during load/E2
   settling"). The next field log decides whether the proxy
   discriminates; if the drops fire with renderer=idle + downToNav=-1,
   the input-dispatch leg strengthens. Named here so the brain reads
   the field log with the proxy's definition, not the renderer's own
   state.
8. **THE TOUCH-NOISE CLASS**: the -1 drop line fires for ANY tap that
   yields no nav — including taps on plain text (a reading tap is not
   a dropped touch). The tap-shape gate keeps scrolls/flings/long-
   presses silent, but the text-tap lines WILL appear in the next
   field log. Read them as context (the load= renderer= fields), not
   as drops; the Google-results reproduction (the owner's own ask) is
   the discriminating read.
9. **The batch-selection feature ask** (the owner's) stays QUEUED
   beta73+ per the brain's brief (one bug per beta; the touch fix
   first) — no disagreement, on the record.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta73 (the brain's call, the field read decides): THE TOUCH FIX from
  the touch-drop diagnostic's evidence (input-dispatch vs
  renderer-busy vs keyboard-re-focus vs double-tap-zoom — the four
  classes the line family discriminates; the viewport-meta line
  carries the zoom correlation); the BATCH-SELECTION UX (downloads
  multi-select, the per-site desktop/darken batch — the owner's ask).
- The element picker (queued since beta52); the diagnostics round (the
  version-stamp, the sweep-docstring chain, the chain-debt doubles,
  the dual-python deps — MAINTAINER compression + the Robolectric
  counts line are CLOSED).
- The E2-era wrong-verdict heal question (a first-visit verdict born
  wrong has no sub-second E1-era heal legs under the native paint) —
  watch the fresh-host field ask; a late-confirm probe under E2 is a
  candidate if the field log names it.
