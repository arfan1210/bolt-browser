# HANDBACK.md — v1.4.37-beta70 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta70 brief CARRIED BY THE ROUND
PROMPT itself — the brain sandbox was down; recorded in MAINTAINER as
the brain's beta70 entry per the round's instruction. The owner's
09:48 beta69 field log: the consult fix CONFIRMED working (net consult
allowed=29/43/81 now counts; the IO-thread exception dead; the owner
tested adblock OFF so blocking wasn't exercised), ux nav reads usable
~1-3 s but finish 2-7.5 s (z.ai 6155, accounts.google 7552), Via's
"instant" = its indicator completes at first paint; vc217). THE LOOP
LAW (the owner's standing directive, MAINTAINER 9b5b3a4) governed the
whole round: plan first (T1+T2+T3, produced from the live tree +
MAINTAINER + the owner's field log + the prompt), then produce, then
review cycles to 3 consecutive clean passes before any push/publish —
the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 217 / "1.4.37-beta70", read back from inside the
  anonymously-downloaded published APK (aapt2 badging).
- APK 2,675,080 B (the 3,000,000 B law), md5
  c2f8be9c26673a082be74eba58bb6dcd — matched across the built APK,
  the staged download/ copy, and BOTH repos' published assets (the
  pipeline's own download-back verify + the anonymous live download).
- SOURCE release id 495663900, RELEASES release id 495664026 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the name
  "Bolt 1.4.37-beta70" (18 chars — the 256-char law), body 8,008
  chars (the CHANGELOG section).
- /latest stays v1.4.36 on BOTH (the pipeline's own beta-law check);
  main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta70 at fb79b033 (the wip head at release time —
  the MAINTAINER brain-entry commit riding above the P2 head f993634e;
  pushed BEFORE the release creation).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (the pinned key; keytool-verified FIRST — the LEGACY store password
  opened the store, the SIXTEENTH straight round; the rotated offline
  file value stays STALE; the CERT fingerprint is the invariant).
- The chain: 0e2f7783 (CHANGELOG FIRST) + 4ed088a2 (P1 the code, the
  compile leg GREEN before the push) + f993634e (P2 the infra) +
  fb79b033 (the MAINTAINER brain entry) + this handback commit.
- The FULL 162-rung ladder ALL GREEN (rung #162 = test_v1491; the
  transcript scripts/v1437b29/ladder_162.txt) + the Robolectric suite
  97/0/3 (scripts/v1437b29/robolectric.txt) + release.sh exit 0
  end-to-end through one recycle-class corpse (the single-branch
  clone's missing local main ref — the beta40 lesson paid again; the
  stage-stamp resume completed the publish).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1 — CONFIRMED WHERE THE INDICATOR CURRENTLY COMPLETED (the brief's
standing question, answered before any edit): onProgressChanged at
newProgress>=100 hid vProgress AND onPageFinished hid vProgress +
retired the Volt sparkline (setCapsuleProgress(100)) — the
ALL-RESOURCES instant. The page is visually usable at max(commit,
last-dark-settled) + a short stability window — the exact clock the
beta69 usable= field already computes (z.ai usable ~2.5 s vs finish
6.2 s; dhakatribune 1.7 vs 15.5). THE FIX: the bar completes at
USABLE (the Via-instant lever), the finish callbacks byte-untouched.

T2 — the beta69 consult fix made the engine's verdicts REACH the
tally; the live proof the field log lacked rides every filters-ready:
the two classic ad hosts probed through the LIVE engine (pure local
verdicts — no network, no page context).

T3 — the beta67 E2 lab verdict (the desktop chromium CANNOT engage
WebContentsForceDark — Android-WebView-only in the modern tree) means
the device is the only honest proof. THE SHIP: the GATED device-leg
toggle (never blind — the beta67 record honored BY the gate).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1 — the poll + the completion + the deferral (BrowserActivity)

```java
    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR POLL: the loading
     *  indicator completes at the USABLE point — max(commit,
     *  last-dark) + ~400 ms stability — the same clock the ux-nav
     *  usable= field names, NEVER at onPageFinished: between usable
     *  and finish the background resources keep loading while the page
     *  is already usable (the z.ai class: usable ~1-3 s, finish 6.2 s;
     *  accounts.google 7.5 s — the tail the indicator no longer waits
     *  for). Every dark mutation re-arms from its own instant (the
     *  settle tail); the hard deadline (finish+2.5 s / start+12 s,
     *  whichever first — the uxPollReady deadline family) guarantees
     *  the poll terminates and the bar never strands (bar=timeout
     *  names the fallback class in the diag). Self-reposting on the ui
     *  handler, one pending poll per document at most (the uxBarAt
     *  guard). */
    private void uxPollBar(final Tab t, final WebView w) {
        try {
            if (t == null || w == null) return;
            if (t.uxBarAt != 0L) return;           // completed for this doc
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
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta70 (T1) — the completion: retire the bar (and the Volt
     *  sparkline) when THIS tab still owns the shared strip, and emit
     *  the proving line — bar=usable|timeout usable=<the indicator's
     *  instant from the nav's own reference> finish=<ms|-1> (finish=-1
     *  names the honest state at completion: the background-resource
     *  tail still loading — the dhakatribune class: bar done ~1.7 s
     *  while finish rides 15.5 s of unblocked ads; the next field log
     *  reads the win directly on this line). */
    private void completeLoadBar(final Tab t, final WebView w, String kind) {
        try {
            if (t == null || w == null) return;
            synchronized (t.netTallyMon) {
                if (t.uxBarAt != 0L) return;
                t.uxBarAt = android.os.SystemClock.uptimeMillis();
            }
            Tab at = activeTab();
            if (at != null && at == t && at.web == w) {
                vProgress.setVisibility(View.GONE);
                setCapsuleProgress(100);
            }
            long ref = 0L, fin = 0L;
            synchronized (t.netTallyMon) {
                ref = t.uxTapAt > 0L ? t.uxTapAt : t.uxStartAt;
                fin = t.uxFinishAt;
            }
            long barMs = Math.max(0L, t.uxBarAt - ref);
            Diag.log(BrowserActivity.this, "load bar host="
                    + com.bolt.browser.util.Fx.baseDomain(
                            com.bolt.browser.util.Fx.hostOf(
                                    t.url == null ? "" : t.url))
                    + " bar=" + kind
                    + " usable=" + barMs
                    + " finish=" + (fin > 0L ? Math.max(0L, fin - ref) : -1));
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta70 (T1) — THE BAR DEFERRAL decision for the
     *  progress-100 / finish paths: defer the visual hide ONLY while
     *  the ACTIVE tab's own load has a committed baseline and its
     *  usable point (max(commit, dark) + ~400 ms) is still in the
     *  future. Everything else — a background tab's callbacks, a page
     *  that never committed, an already-completed bar — hides
     *  immediately (the old law, byte-identical). */
    private boolean deferLoadBar(Tab t, WebView w) {
        try {
            if (t == null || w == null) return false;
            if (t.uxBarAt != 0L) return false;         // already completed
            if (t.uxCommitAt <= 0L) return false;     // nothing usable to wait for
            if (t != activeTab()) return false;        // only the active tab's own bar
            final long now = android.os.SystemClock.uptimeMillis();
            final long base = Math.max(t.uxCommitAt, t.uxDarkAt);
            return now < base + 400L;                  // usable still in the future
        } catch (Throwable ignored) {
            return false;
        }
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
```

### T1 — the progress-100 door (the frozen full-width strip = the subtle cue)

```java
            if (newProgress >= 100) {
                // v1.4.37-beta70 (T1) — THE INSTANT-LOAD LAW: the
                // indicator's VISUAL completion moved to the USABLE
                // point (onPageCommitVisible + dark settled + ~400 ms
                // stability — the same instant the ux-nav usable= field
                // names). progress-100 is the all-resources instant, NOT
                // the usable one — the page is USABLE at ~1-3 s while
                // finish rides the unblocked ad tail to 2-7.5 s; the bar
                // no longer waits for it (Via's own indicator completes
                // at first paint; ours completes at usable, the honest
                // first-usable point). The frozen full-width strip
                // between progress-100 and usable IS the subtle 'still
                // loading' cue; the X/stop button + loadingNow keep the
                // all-resources state. Only the ACTIVE tab's own load
                // defers (a background tab's 100 hides exactly as
                // before); a page that never committed hides as always.
                Tab pt = tabOf(view);
                if (deferLoadBar(pt, view)) {
                    uxPollBar(pt, view);
                    // the frozen full-width strip (the subtle cue)
                    int w100 = flRoot.getWidth();
                    int want100 = Math.max(Fx.dp(BrowserActivity.this, 6), w100);
                    if (vProgress.getLayoutParams().width != want100) {
                        vProgress.getLayoutParams().width = want100;
                        vProgress.requestLayout();
                    }
                } else {
                    vProgress.setVisibility(View.GONE);
                }
                // v1.4.35 — progress 100 means the load is done even when
                // onPageFinished races late: the X retires, the watchdog
                // disarms (same law as onPageFinished).
                if (pt != null) pt.loadingNow = false;
```

### T1 — the finish boundary (the deferral holds; every finish law rides)

```java
        public void onPageFinished(WebView view, String url) {
            super.onPageFinished(view, url);
            // v1.4.37-beta70 (T1) — THE INSTANT-LOAD LAW at the finish
            // boundary: the visual indicator completed at the USABLE
            // point already (commit + dark + ~400 ms — see uxPollBar);
            // finish is the all-resources boundary the indicator no
            // longer waits for. The deferral holds ONLY for the active
            // tab's own load with a committed baseline still inside its
            // settle window — everything else (background tabs, error
            // pages, the exotic no-commit shapes) hides exactly as
            // before. The finish callbacks themselves are untouched:
            // background resources keep loading, every finish law rides.
            if (deferLoadBar(tabOf(view), view)) {
                uxPollBar(tabOf(view), view);
            } else {
                vProgress.setVisibility(View.GONE);
            }
            // v1.4.37-beta40 (P9) — THE PER-NAV REFUSAL COUNT (the brief's
            //  diag ask): the page's own block ring's size rides at the
            //  finish boundary — the per-nav telemetry (nav refused=N) that
```

### T3 — the commit door's E2 stand-down gate (runWebDarkPass)

```java
            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG'S COMMIT DOOR (the
            // bake-off's device half — the honest question the desktop
            // lab could never answer: WebContentsForceDark is
            // Android-WebView-only, the beta67 lab's structural
            // negative). When the debug pref is ON, the NATIVE darkener
            // owns the paint and this door — the whole E1 cascade behind
            // it: the off-clear, the probes, the settle, the watch, the
            // dedup, the verdict writes — STANDS DOWN. The allowed-bit
            // re-assert rides applyWebDark (allowed(true) for a
            // resolved-dark host whose learned verdict is not
            // native-dark; a native-dark verdict keeps allowed(false) —
            // the site's own dark, no double-dark); the verdict cache
            // never learns under the native paint (an E2-era verdict
            // would poison E1 when the owner flips back — every cache
            // write lives behind this return). The e2 line names the
            // state once per host per session; OFF (the default) never
            // reaches this gate.
            if (prefs.darkEngineE2()) {
                try {
                    Tab et = tabOf(view);
                    if (et != null) et.applyWebDark(BrowserActivity.this, view);
                } catch (Throwable ignored) {}
                try {
                    if (darkE2Logged.add(host)) {
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark e2 host=" + host + " engine=algdark");
                    }
                } catch (Throwable ignored) {}
                return;
            }
            // v1.4.37-beta28 (P4) — THE OFF-CLEAR LAW: dark is OFF for this
            // host (the exact-host resolver above) — the page keeps Bolt's
            // inversion from an earlier state ONLY if the clear never ran;
            // the honest move (and the field report's exact ask — "switching
            // off dark mode in site settings does not remove the forced
```

### T3 — the doc-start dark riders gated out (buildCosmeticPayload)

```java
            // v1.4.37-beta70 (T3) — the E2 stand-down at the payload's
            // dark half: the scheme ask + the doc-start seed are E1
            // machinery (Chromium's native darkener owns the paint —
            // its own scheme handling, no injection, no first-paint
            // sheet); the cosmetic/scriptlet/boost riders below are
            // dark-independent and keep riding (byte-identical payload
            // minus the dark riders — the signature re-registers on the
            // flip through the arm doors).
            if (siteDarkNow(host) && !prefs.darkEngineE2()) {
                String dj = MediaHook.darkSchemeJs();
                if (!dj.isEmpty()) dj = "try{" + dj + "}catch(e){}";
                bj = dj + (bj.isEmpty() ? "" : bj);
                // v1.4.37-beta29 (P4) — THE DARK DOCUMENT-START SEED (the
                // field report: "I want it to happen faster"): a host whose
```

### T3 — the sweep's e2 branch

```java
                        if (prefs.darkEngineE2()) {
                            // v1.4.37-beta70 (T3) — the toggle door under
                            // the device leg: the site's resolution moved —
                            // applyWebDark re-asserts the allowed bit from
                            // the FRESH resolution; any E1 paint the live
                            // document carried rides out; the re-armed
                            // doc-start carries no dark riders.
                            try {
                                t.applyWebDark(this, t.web);
                            } catch (Throwable ignored) {}
                            t.web.evaluateJavascript(
                                    MediaHook.darkClearJs(), null);
                            try {
                                armCosmeticDocStart(t.web, t.url);
                            } catch (Throwable ignored) {}
                        } else if (on) darkApplyOrHold(t.web, th, "site-toggle");
                        else {
                            t.web.evaluateJavascript(
                                    MediaHook.darkClearJs(), null);
                            // v1.4.37-beta33 (P3) — THE TOGGLE'S OWN RE-ARM
                            // (the light-mode residue's fourth home): the
                            // stale-script kill only ever fired at the NEXT
```

### T3 — Tab.applyWebDark's allowed-bit law + the verdict read

```java
            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG (the dark-engine
            // bake-off's device half; the desktop lab CANNOT engage
            // WebContentsForceDark — Android-WebView-only in the modern
            // tree, the beta67 lab's structural negative — so the
            // owner's device is the only honest proof). When the debug
            // pref darkEngineE2 is ON and THIS url resolves site-dark,
            // the NATIVE darkener owns the paint: allowed(true) for a
            // light/unknown-verdict host (Chromium's auto-dark applies
            // its own dark); a LEARNED native-dark verdict keeps
            // allowed(false) — the site's own dark paints, no
            // double-dark (the v1.3.90 corpse class, gated by the
            // verdict the E1 machinery learned; the disk store
            // survives processes). OFF (the default) keeps the
            // byte-identical E1 opt-OUT (the v1.3.91 law stands).
            boolean e2Allowed = false;
            try {
                Prefs pe = Prefs.get(c);
                e2Allowed = pe.darkEngineE2()
                        && pe.siteBool(Fx.hostOf(url == null ? "" : url),
                                "dark", pe.webDark())
                        && !nativeDarkVerdict(c, url);
            } catch (Throwable t) {}
            if (algDarkeningSupported()) {
                androidx.webkit.WebSettingsCompat
                        .setAlgorithmicDarkeningAllowed(w.getSettings(),
                                e2Allowed);
            } else if (android.os.Build.VERSION.SDK_INT >= 29) {
                w.getSettings().setForceDark(WebSettings.FORCE_DARK_OFF);
            }
        } catch (Throwable ignored) {}
        // v1.4.17 — THE DARK CANVAS (the white-flash report's native leg).
        // The report's proposed cure — setForceDark(FORCE_DARK_ON) plus
        // setAlgorithmicDarkeningAllowed(true) — is the exact pair this
        // method has retired since v1.3.81/v1.3.91, for documented
```

```java
    /** v1.4.37-beta70 (T3) — the E2 gate's verdict read: the E1
     *  machinery's disk store (bolt_dark_verdicts — the beta48 disk
     *  layer, written by every verdict write, survives processes)
     *  answers whether this host's LEARNED verdict is native-dark (its
     *  own dark paints — allowed(false), no double-dark); a
     *  light-verdict or unknown host opts IN to the native darkener.
     *  Pure local prefs read — no engine, no JS, never throws. */
    private static boolean nativeDarkVerdict(Context c, String url) {
        try {
            Prefs p = Prefs.get(c);
            String host = Fx.hostOf(url == null ? "" : url);
            boolean siteDark = p.siteBool(host, "dark", p.webDark());
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_dark_verdicts", android.content.Context.MODE_PRIVATE);
            if (sp == null) return false;
            String v = sp.getString(
                    "v:" + host + "|" + p.webDark() + "|" + siteDark, null);
            return "1".equals(v);
        } catch (Throwable t) {
            return false;
        }
    }
```

### T2 — the ad-probe (FilterEngine, at every filters-ready)

```java
            // v1.4.37-beta70 (T2) — THE AD-PROBE (the live-blocking
            // proof the field log never had): the beta69 consult fix
            // made the engine's verdicts REACH the tally — the owner's
            // adblock-ON re-test now needs the honest in-app read:
            // doubleclick.net + googlesyndication.com probed through
            // the LIVE engine at every filters-ready (blocked>0 proves
            // the parse blocks ads whatever the page-side Service-
            // Worker shapes do; 0/2 names a list-state corpse on the
            // spot — a missing/stale list, an over-thin preset). Pure
            // local verdicts, no network, no page context — the
            // classic ||host^ rules are party-agnostic. The light-stage
            // ready honestly reads its subset (peterlowe's doubleclick
            // class) and the full parse's line completes the pair.
            try {
                int adp = 0;
                if (this.blocked("https://doubleclick.net/",
                        "", Type.OTHER, null)) adp++;
                if (this.blocked("https://www.googlesyndication.com/",
                        "", Type.OTHER, null)) adp++;
                Diag.log(c, "adprobe blocked=" + adp + "/2"
                        + " preset=" + sPreset
                        + (lightStage ? " stage=light" : ""));
            } catch (Throwable ignored) {}
```

### T3 — the debug pref + the Appearance row

```java
    /** v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
     *  bake-off's device half): a DEBUG pref, default OFF. ON: the
     *  native Chromium darkener (setAlgorithmicDarkeningAllowed) owns
     *  the web paint for every resolved-dark host whose learned verdict
     *  is not native-dark, and the E1 filter cascade (the doc-start
     *  seed, the commit doors, the settle/watch/dedup probes) stands
     *  down — zero JS, zero settle tail (the per-page overhead the
     *  bake-off named: z.ai usable 5.4 s under engine=filter). The
     *  owner flips it for a ten-minute device read (images intact, no
     *  double-dark, no flash, fps>=55); the desktop lab cannot engage
     *  WebContentsForceDark (Android-WebView-only), so the device is
     *  the only honest proof. OFF returns the byte-identical E1 filter
     *  law; a flip bumps the webGen live-sweep channel. */
    public boolean darkEngineE2() { return b("darkEngineE2", false); }

    /** v1.4.37-beta39 (P1) — THE EXPLICIT-CHOICE MARKER: every EXPLICIT
     *  web-dark toggle (the Appearance "Darken websites" switch, the quick
     *  panel's webdark tile) stamps webDarkPinned from now on, so a
     *  future migration can tell a user's OWN pin from the pre-marker
```

```java
        // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
        // bake-off's device half; a DEBUG row, default OFF): when ON, the
        // native Chromium darkener owns the web paint for every
        // resolved-dark site whose learned verdict is not native-dark
        // (the E1 filter cascade stands down — zero JS, zero settle
        // tail — the per-page overhead the bake-off named). The owner
        // flips it for a ten-minute read: images intact, no double-dark,
        // no flash, fps>=55 — the desktop lab cannot engage
        // WebContentsForceDark (Android-WebView-only), so the device is
        // the only honest proof. OFF keeps the filter engine
        // (byte-identical E1); a flip live-sweeps the tabs (webGen).
        LinearLayout e2Row = rowWithSwitch("Native dark engine (device test)",
                "A ten-minute device test of the native darkening engine. "
                + "Off (default): the current filter engine. On: Chromium "
                + "darkens pages itself — testing whether it is faster and "
                + "smoother. Watch images, double-darkening and flashes, "
                + "then report",
                prefs.darkEngineE2(),
                on -> {
                    prefs.set("darkEngineE2", on);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "dark e2 toggle on=" + (on ? 1 : 0));
                    } catch (Throwable ignored) {}
                    // the LIVE channel: the resume sweep strips E1's paint
                    // + re-asserts the allowed bit + re-arms the payloads
                    Fx.webGen++;
                });
        list.addView(e2Row);

        // ---- Font size ----
        list.addView(section(getString(R.string.font_size)));
        final TextView fsVal = new TextView(this);
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta70.py — RED exit-1-by-design on the
pristine beta69 tree (git worktree at 329aa496): 22 failures (the
no-deferral bar policy — the hide at progress-100/finish; no
ad-probe; no E2 gates). The transcript rides
scripts/v1437b29/red_instant_load_probe.txt; the tail:

```
  - the commit door's e2 gate: the whole E1 cascade stands down + the e2 diag line (once per host per session)
  - the doc-start dark riders (the scheme ask + the seed) stand down under E2 — the cosmetic/scriptlet riders keep riding
  - the force-apply doors guard THEMSELVES (darkInvertNow + darkApplyOrHold — belt-and-braces beside the door gates)
  - the sweep + the site-toggle doors carry the e2 branch (strip E1's live paint + re-assert applyWebDark + re-arm the payloads)
  - the Appearance row: the ten-minute device read's own switch (the flip live-sweeps through the standing webGen channel)
  - versionCode 217 / versionName 1.4.37-beta70
```

GREEN on this tree:

```
  ok:   the 15 dark-mutation stamps + the definition stay (the flash law's own set)
  ok:   the beta69 consult fix stays whole (the tab-derived pageHost + the named catch)
  ok:   the preset derivation stays
  ok:   versionCode 217 / versionName 1.4.37-beta70

instant_load_probe_beta70: ALL GREEN — the bar completes at the usable point (the Via-instant lever), the ad-probe proves live blocking at every ready, the E2 device-leg toggle ships OFF with the whole E1 cascade gated behind it
```

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE BAR (the headline): on z.ai/dhakatribune-class pages the bar
  completes at the usable point while the resources tail loads on —
  the log reads `load bar host=<base> bar=usable usable=<ms>
  finish=<ms|-1>` (finish=-1 = the tail still loading at completion —
  the honest state; the win reads directly: usable ~1.7-2.9 s vs
  finish 6.2-15.5 s on the owner's own numbers). A frozen full-width
  strip + the X/stop button carry the subtle still-loading cue.
  The stopwatch should now FEEL instant against Via's indicator.
- THE AD-PROBE: `adprobe blocked=N/2 preset=<tier>` at every
  filters-ready — with adblock ON it must read blocked>0 (2/2 when
  the full parse lands; the light stage honestly reads its subset).
  0/2 names a list-state corpse on the spot. With ads blocked the
  ad-heavy finish collapses — the fair stopwatch rides the
  adblock-ON re-test the owner is running.
- THE E2 DEVICE LEG (ten-minute read): Appearance -> "Native dark
  engine (device test)" ON -> `dark e2 toggle on=1` + per-host
  `dark e2 host=<host> engine=algdark` (once per host per session) —
  then READ: images intact, no double-dark, no flash, fps>=55 on the
  usual 2-3 sites (z.ai + a news site + a native-dark site like
  github: its learned native-dark verdict keeps allowed(false) — its
  own dark, the no-double-dark guard). Flip OFF after — E1 returns
  byte-identical. The E2-era verdicts never poison E1 (no verdict
  writes under the native paint).
- THE FROZEN SET unchanged: cricinfo force-hold + flags, TBS,
  dhakatribune thumbs, github native, chess.com native, google
  tcb/tcpix, fps>=55, the Fast truth, the tunnel fastpath.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **The probe's deadline transcription was UNFAITHFUL to the live
   formula** (the loop's pass-1 catch, pre-push): the first sim
   capped the late-dark tail at finish+2.5 s only, missing the
   start+12 s leg of max(finish+2500, start+12000) — the late-tail
   fixture asserted 4500 where the live code completes at 9400
   (usable) and only a pathological 12.5 s tail reads bar=timeout.
   Fixed with the faithful formula + a second fixture (way_late)
   pinning the timeout leg by name.
2. **test_v1490's exclusion carried over from its own round's sweep**
   (the loop's catch): the cloned repin_gates_1491 excluded
   test_v1490 (it was beta69's OWN file then — it is a PREDECESSOR
   now). The sweep ran with the exclusion; the ladder caught
   test_v1490 unpinned; the exclusion died, the sweep re-ran, both
   gates green.
3. **The v1461 window re-point's first cut duplicated a continuation
   line** (my own wound, caught by the ladder's syntax error):
   beta70_repoints inserted `     "question, one truth)")` twice —
   the dup died, the re-point script carries the fix for the record.
4. **efficiency_probe_beta67's own E2 pin** (the v1488 twin — the
   ladder caught it): the probe pinned the swap-not-shipped record;
   re-pointed to the GATED law (same dated re-point as v1488/test_v1490).
5. **THE DISAGREEMENT WITH THE BRIEF (minor, kept on the record)**:
   the brief's T3 named "z.ai usable 5.4 s" — the owner's 09:48 log
   reads z.ai ux finish=6155 with usable ~1-3 s class; the round rode
   the field-log numbers (the sim's fixtures carry z.ai commit 900 /
   dark 2500 / finish 6155 → the bar at 2900). No mechanism
   disagreement — the number's era differed.
6. **THE env corpse, paid again** (the recycle class): the
   single-branch clone carried no local main ref — the release's
   designed main-no-op push died at "src refspec main does not match
   any" (the beta40 lesson, the 4th recycle class paid this round);
   `git fetch origin main:main` + the stage-stamp resume completed
   the publish end-to-end. Recorded so the next recycle expects it.
7. **The frozen sweep docstring chain grows** (the standing debt —
   the beta59-era wart: the version-chain prose labels accumulate the
   sweep's 1-line cosmetic replace; the assertions untouched, the
   162-rung ladder green is the proof). Named each round; the cleanup
   rides the standing diagnostics round.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta71 (the brain's call, read the field log first): if the
  instant-load read is GREEN and the adblock-ON stopwatch closed, the
  E2 DEVICE READ decides the dark-engine question — clean -> E2
  becomes the engine (the verdict-gated promotion round); residue ->
  the filter engine stays and the named corpse gets its own round.
- The element picker (queued since beta52's roadmap slides).
- The diagnostics round (version-stamp + the MAINTAINER compression +
  the sweep-docstring cleanup + the chain-debt doubles) unchanged.
- The switch-snap budget + bar-inset cover law stay deferred.
