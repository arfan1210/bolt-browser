# HANDBACK.md — v1.4.37-beta79 (the brain's review channel)

THE FINAL PERF ROUND: THE DOUBLE-BAR uxBarAt GUARD + THE DIAGNOSTIC DIET +
THE CONSULT FAST-PATH (the brain's beta79 brief at MAINTAINER aaf81bf —
the owner's own words: "this will be the last performance round for now
so give your all"). The owner's beta78 field log: scores 15.14 / 15.62 /
16.35; THE CONTENT-CUT FIXED ('ux tail host=cricinfo.com
top=usestoryteller.com:sub:allowed x29 ... x11' — the stories load, the
beta78 revert worked) + TWO reports: "the double loading of the progress
bar still happens several times" + "Speedometer 3.1 score was a measly
3.18". THE LOOP LAW governed the whole round: plan -> produce from the
live tree + MAINTAINER + HANDBACK + the field log + the prompt -> review
-> re-review -> 3 consecutive clean reviews before the final push; the
round's catches ride section 6.

## (1) VERSION / IDs

- versionCode 226 / "1.4.37-beta79", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='226' versionName='1.4.37-beta79').
- APK 2,698,624 B (the 3,000,000 B law), md5
  53c0174cbce7c5c3fa134b0ea9f58bee — matched across the built APK, the
  staged download/ copy, BOTH repos' published assets AND the anonymous
  download-back (the pipeline's own verify + this hands' independent
  re-download).
- SOURCE release id 497526920, RELEASES release id 497527058 —
  prerelease=true on BOTH (the pipeline's own PATCH legs), asset name
  Bolt-v1.4.37-beta79.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (verified authenticated post-publish;
  the anonymous /latest read was rate-limited — the authenticated read
  is the truth); main UNMOVED (the owner's 3db4439 at the tip).
- THE TAG v1.4.37-beta79 at 1444dfa6 = THE WIP HEAD EXACTLY (the P2c
  transcript rider, code-tree-identical with the P2b tree — the beta71
  doc-rider law held), pushed BEFORE the release creation (the stage
  stamps: gates smoke build tag stage pubsrc pubrel — the tag leg
  precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST from the staged copy — the LEGACY store
  password opened the store the TWENTY-FIFTH straight round; the rotated
  offline file value stays STALE — the hands' own keytool check: BOTH
  32-char rotated tokens in Bolt-Keystore-Password.txt FAIL on the
  uploaded store, the legacy value opens it; the CERT fingerprint is the
  invariant; apksigner-verified on the built APK AND the anonymous
  download-back).
- The chain: 9f86f5d4 (CHANGELOG FIRST) + 8a916e11 (P1 the code, the
  compile leg GREEN before the push: BUILD SUCCESSFUL, APK 2,698,624 B,
  cert-verified, vc226/1.4.37-beta79 read from inside the built APK) +
  420ad897 (P2 the infra, 156 files) + b98c089d (P2b the transcripts) +
  1444dfa6 (P2c the RED transcript the P2 file-list missed — section 6
  names the class) + this handback commit — all pushed via the git-data
  API (blob->tree->commit->update ref, force=false; the standing recipe
  scripts/gitdata_push.py).
- The FULL 171-rung ladder ALL GREEN (rung #171 = test_v1500, counted
  from the run_gates extraction — 170 live before; the sliced run + the
  single tally: 171 PASS, 0 FAIL; the transcript
  scripts/v1437b38/ladder_171.txt) + the Robolectric suite 98/0/3
  (scripts/v1437b38/robolectric.txt WITH the XML counts line — the
  baseline held exactly, the round added NO Robolectric test) +
  release.sh exit 0 through ALL SEVEN stages (the pre-stamped
  gates+smoke fast path — both already green this session on this tree:
  the full 171-rung ladder + the Robolectric suite ran separately with
  their own transcripts).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The brief's ground truth (traced in the live code BEFORE any edit, all
three legs confirmed): (a) the onProgressChanged sub-100 show site
(L17819 in the beta78 tree) gated ONLY !(uxBarHop && barVisualHidden())
— NO uxBarAt check — exactly as the brain read it (the beta75/77 hop
laws never covered the COMPLETED bar); (b) the instrumentation is
ALWAYS-ON exactly as the brain read it (no debug gate anywhere: the
touch-drop ~800/~2400 ms evaluateJavascript re-checks, the DOWN
elementFromPoint read, the touch-latency Choreographer post per DOWN,
the per-gesture frame sampler, the ~700 ms x5 tail watcher, the
per-finish loadslow read — all unconditional); (c) the renderer
priority already correct (visible tab IMPORTANT, waive=false) — NOT
touched, per the brief's own law. NO correction to the brief's
diagnosis; the disagreements below are about the FIX's SHAPE, not the
diagnosis.

THE HANDS' SPLIT (the named judgment beyond the brief's letter, in its
spirit): the brief's diet list named "the touch-drop
__boltClickN/Pon/elementFromPoint evaluateJavascript checks + the
800/2400 ms re-checks" AND "the click-counter injection" as gated. The
beta74 KEYBOARD-OPEN CLICK GUARD (touchDropRepair — the el.click()
delivery) is a SHIPPED FIX, and its own safety reads the counters (a
counter-less repair cannot prove 'no click yet' — it would
double-deliver). THE SPLIT: the pure-diagnostic legs (the ~800 ms
check, the ~2400 ms late window, the latency probe, the sampler, the
tail watcher, the loadslow read) are gated behind diagInstrument()
(default FALSE); the repair stays; its __boltTD anchor read rides ONLY
the anchored class (the keyboard open at the DOWN — the repair's own
gate) or a field round, so a kb=0 tap pays ZERO page-side readtrips in
the lean release; the click-counter arm stays in the functional core
payload (three listeners + an increment — never the heavy leg).

THE SOUNDNESS FINDING (T3, correcting the brief's letter with
evidence): a HOST-ONLY pre-filter ("a request whose host is NOT in any
block list returns null") would be UNSOUND in the generic-rule world —
a /path/ pattern rule (the EasyList class the Fast preset has carried
since beta66's root-2) matches ANY host. FilterEngine.fastAllow re-runs
the engine's OWN probe legs (the AhoCorasick scan + the catch-all
regexes + the block bucket's host chain) and answers "provably clean"
only when ALL miss; a possible-match falls through to the full verdict
— the block decision NEVER changes (the probe's soundness leg models
the exact case: a clean host with /ad/banner.js — the naive host-only
shortcut answers allow (WRONG); fastAllow's scan leg sees the keyword
-> the full verdict blocks).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live files)

### T1 — THE COMPLETED-BAR GUARD, the progress door

```java
                // v1.4.37-beta79 (T1) — THE COMPLETED-BAR GUARD (the
                // double-bar root fix): the bar completes at USABLE
                // (completeLoadBar sets uxBarAt + hides it), but the
                // page's CONTINUED subresource loading keeps firing
                // sub-100 progress ticks — the beta75/77 hop gates only
                // covered the HOP class, so these same-document ticks
                // re-showed the strip at its low subresource width (the
                // owner's "the double loading of the progress bar still
                // happens several times"; the field log's second
                // progression). A bar that completed for THIS document
                // NEVER re-shows or resizes — it stays hidden until the
                // next onPageStarted resets uxBarAt=0 (the hop monotonic
                // law above stays for the in-flight hop; this guard
                // covers the COMPLETED bar).
                if (!(bt != null && bt.uxBarHop && barVisualHidden())
                        && !(bt != null && bt.uxBarAt != 0L)) {
```

### T1 — THE COMPLETED-BAR GUARD, the start door (belt-and-braces)

```java
            // v1.4.37-beta79 (T1) — THE COMPLETED-BAR GUARD rides the
            // start show site too (belt-and-braces: the per-doc reset above
            // already zeroes uxBarAt before this gate — the guard pins the
            // LAW at every show site; a completed bar never re-shows).
            if (!(t != null && t.uxBarHop && barVisualHidden())
                    && !(t != null && t.uxBarAt != 0L)) {
```

### T2 — the ~800 ms CHECK leg gated (the repair below stays ungated)

```java
            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the ~800 ms
            // CHECK leg (and the ~2400 ms late window it arms) is the
            // pure-diagnostic read — the drop/input/synth LINES. Gated
            // behind the field-diagnostics toggle (default OFF). The
            // ~450 ms REPAIR leg below stays ungated: the beta74
            // keyboard-open click guard is FUNCTIONAL (a real el.click()
            // delivery the owner's taps depend on — the diet never cuts
            // a shipped fix).
            if (prefs != null && prefs.diagInstrument()) {
                ui.postDelayed(() -> touchDropCheck(myDown), 800L);
            }
```

### T2 — THE DOWN-LEG SPLIT (the anchor read rides the anchored class)

```java
                // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET, the DOWN
                // leg's own split: the page-side read rides ONLY the
                // anchored class (the keyboard open at the DOWN — the
                // repair's own gate) or a field-diagnostics round; a kb=0
                // tap never pays the evaluateJavascript roundtrip in the
                // lean release (its only consumers were the now-gated
                // check legs; the __boltTD anchor the beta74 repair
                // delivers on is kb=1 by its own law).
                if (prefs != null
                        && (prefs.diagInstrument() || keyboardLikelyOpen()))
                    touchDropNoteDown(e);
```

### T2 — the ad-tail settle watcher gated (the ~700 ms x5 polls)

```java
                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:
                            // the loadslow resource-timing read (the
                            // per-finish evaluateJavascript + the ring
                            // walk) is instrumentation — gated behind the
                            // field-diagnostics toggle (default OFF in
                            // release; the measure itself stays for the
                            // field-log rounds that name a REAL hanger).
                            if (prefs != null && prefs.diagInstrument())
                                uxLoadSlowNote(rt, view, nowGen);
                            // v1.4.37-beta73 (T2) — THE AD-TAIL WATCHER
                            // (the finish-phase breakdown's last leg):
                            // after finish the ad/tracker subresources
                            // keep consulting the interceptor — poll the
                            // tab's own netIntercepts every ~700 ms; QUIET
                            // (no new consults between consecutive polls)
                            // = settled -> the 'ux phases' line. Bounded:
                            // 5 polls (~3.5 s cap; adTailSettle=-1 names
                            // the never-quiet tail), one watcher per tab.
                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:
                            // the ad-tail settle watcher (the ~700 ms x5
                            // polls + the 'ux phases'/'ux tail' lines) is
                            // pure instrumentation — gated behind the
                            // field-diagnostics toggle (default OFF; the
                            // release builds never pay the post-finish
                            // polls).
                            boolean tArmed = false;
                            if (prefs != null && prefs.diagInstrument())
                            synchronized (rt.netTallyMon) {
                                if (!rt.uxTailPending && rt.uxTailAt <= 0L) {
                                    rt.uxTailPending = true;
                                    rt.uxTailBase = rt.netIntercepts;
                                    rt.uxTailSeen = rt.netIntercepts;
                                    tArmed = true;
                                }
                            }
                            if (tArmed) {
```

### T2 — the loadslow resource-timing read gated (the measure stays)

```java
                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:
                            // the loadslow resource-timing read (the
                            // per-finish evaluateJavascript + the ring
                            // walk) is instrumentation — gated behind the
                            // field-diagnostics toggle (default OFF in
                            // release; the measure itself stays for the
                            // field-log rounds that name a REAL hanger).
                            if (prefs != null && prefs.diagInstrument())
                                uxLoadSlowNote(rt, view, nowGen);
```

### T2 — the scroll latch block gated (a Handler post per scroll event dies)

```java
            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the scroll latch +
            // the sampler arm + the idle re-post (a Handler post per scroll
            // event) feed ONLY the diagnostics (the sampler's samples +
            // the fling= field) — gated behind the field-diagnostics
            // toggle (default OFF; the release scrolls lean).
            if (prefs != null && prefs.diagInstrument()) {
                scrollLive = true;
                frameSamplerArm();
                try {
                    ui.removeCallbacks(scrollLiveIdle);
                    ui.postDelayed(scrollLiveIdle, 150L);
                }
```

### T3 — FilterEngine.fastAllow (the engine's own probe legs re-run)

```java
    /** v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH's engine-side
     *  pre-check: can this request host PROVABLY never match a block?
     *  The check re-runs the engine's OWN probe legs (the same legs
     *  blocked() consults), answering TRUE only when ALL of them miss:
     *  the AhoCorasick scan finds no generic keyword in the URL (a
     *  generic /path/ rule can match ANY host — the reason a host-only
     *  shortcut would be unsound), no catch-all regex matches, and no
     *  rule list sits at the host chain in the block bucket (the same
     *  byHost walk matchBucket probes). A possible-match answers FALSE
     *  and the caller falls through to the full verdict — the block
     *  decision NEVER changes, only the provably-clean request skips
     *  the app-side work (the allow bucket needs no consult: allow is
     *  the default verdict when nothing blocks; the $redirect family and
     *  $important both ride the same net surfaces this probe walks; the
     *  adult set + the owner's per-site rules are consulted by the
     *  caller BEFORE this check).
     *  Thread-safety: the same volatile-published containers the match
     *  path reads (no locks, no snapshot, no allocation beyond the
     *  scan's own sink). */
    public boolean fastAllow(String url, String reqHost, String pageHost,
                             Type type) {
        try {
            if (!ready || url == null || reqHost == null
                    || reqHost.isEmpty()) return false;
            String u = url.toLowerCase();
            if (!u.startsWith("http:") && !u.startsWith("https:")) return false;
            boolean third = pageHost != null && !pageHost.isEmpty()
                    && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(pageHost));
            // 1. the generic keyword surface: the automaton scan
            AhoCorasick a = ac;
            if (a.size() > 0) {
                AcScan s = new AcScan(u, reqHost, pageHost, type, third);
                a.scan(u, s);
                if (s.blockHit) return false;   // a possible block -> the full verdict
                // an allow hit alone never blocks: allow is the default
            }
```

### T3 — the interceptor's early null (before the verdict + the rings)

```java
                // v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH (the
                // per-request overhead diet): a request whose host is
                // PROVABLY rule-free — the engine's own probe legs found
                // NO rule that could match ANY URL on this host (the
                // automaton scan + the catch-all regexes + the host
                // chain) — returns null BEFORE the full verdict lookup +
                // the loadslow ring tracking + the DevLog ring write (the
                // app-side per-request work the diet cuts). A
                // possible-match falls through to the full verdict —
                // THE BLOCK DECISION NEVER CHANGES (a host-only shortcut
                // would be unsound: a generic /path/ rule can match ANY
                // host, so the fast check runs the engine's own cheap
                // probes instead of trusting the host set alone). The
                // owner's own per-site custom rules always fall through
                // — they ride their own priority surface.
                if ((siteRules == null || siteRules.isEmpty())
                        && FilterEngine.get().fastAllow(url, reqHost,
                                pageHost, type)) {
                    consultNs.addAndGet(
                            android.os.SystemClock.elapsedRealtimeNanos() - fp0);
                    consultN.incrementAndGet();
                    consultFast.incrementAndGet();
                    return null;   // provably clean — the lean pass
                }
```

### T3 — THE CONSULT DIET COUNTERS (the proving instrument)

```java
    // v1.4.37-beta79 (T3) — THE CONSULT DIET COUNTERS (the proving
    // instrument the fast-path must move): consultNs = the cumulative
    // app-side consult decision cost (the site-rules consult + the type
    // inference + the fast pre-filter OR the full verdict + the DevLog
    // ring write + the tally), consultN = the requests timed,
    // consultFast = the fast-path hits. The 'net consult' line at the
    // tab's finish reads them (avgNs= + fast=). IO-thread writes only —
    // plain atomics, NEVER the tally monitor: the diet never adds
    // monitor traffic to the path it is cutting.
    private final java.util.concurrent.atomic.AtomicLong consultNs =
            new java.util.concurrent.atomic.AtomicLong(0L);
    private final java.util.concurrent.atomic.AtomicInteger consultN =
            new java.util.concurrent.atomic.AtomicInteger(0);
    private final java.util.concurrent.atomic.AtomicInteger consultFast =
            new java.util.concurrent.atomic.AtomicInteger(0);

    // v1.4.37-beta60 — THE BUILT-IN FORCE-DARK PIN (the brain's beta60
    // brief, MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59 log:
    // "the playstore dark mode does not stick many times" — the store's
    // own theme is UNSTABLE: it alternates light/dark during the SPA
    // load and settles LIGHT, so every binary force/strip verdict
    // juggles or strands the sheet off a light page — the beta59
```

### T3 — the net-consult line's diet read (avgNs= + fast=)

```java
                                    // v1.4.37-beta79 (T3) — THE CONSULT
                                    // DIET READ (session-cumulative: the
                                    // avg app-side ns per TIMED request +
                                    // the fast-path hits; the fast path
                                    // must CUT the avg — the proving line
                                    // the beta79 field log reads).
                                    + " avgNs=" + (consultNs.get()
                                            / Math.max(1, consultN.get()))
                                    + " fast=" + consultFast.get());
```

### T2 — THE GATE + THE TOGGLE

```java
    /** v1.4.37-beta79 (T2) — THE FIELD-DIAGNOSTIC INSTRUMENT GATE (the
     *  diagnostic diet): the beta70-78 measurement subsystems found
     *  their bugs, but their always-on cost — per-tap evaluateJavascript
     *  re-checks, per-finish resource-timing reads, per-nav tail polls,
     *  per-gesture Choreographer posts — taxes every navigation on a
     *  3 GB device (the owner's Speedometer 3.1 read: 3.18). Default
     *  FALSE (the release runs lean); the Appearance toggle ("Field
     *  diagnostics") turns the instrumentation back on for a
     *  field-log round. The FUNCTIONAL legs never ride this gate (the
     *  E2 dark verdict probe, the cosmetic injection, the media hook,
     *  the userscripts, the load-bar usable poll, the beta74
     *  keyboard-open click guard); the cheap diag LINES (ux nav / load
     *  bar / net consult) stay ungated — only the heavy per-tap /
     *  per-request measurement is dieted. */
    public boolean diagInstrument() { return b("diagInstrument", false); }
    /** v1.4.37-beta4 (P5) — THE GLOBAL DEFAULT IS OFF (the maintainer's
     *  decision: background playback is OFF for ALL sites; the per-site
     *  whitelist is the only ON — siteBgAllowed). The old global true
     *  retires through the dated bgPlayMigration (one neutral toast). */
    public boolean bgPlay() { return b("bgPlay", false); }

    /** v1.4.37-beta4 (P5) — the per-site background-playback whitelist
```

```java
        // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET's own switch: the
        // field-log round's instrument toggle (default OFF — the release
        // runs lean; ON re-arms the per-tap / per-nav measurement the
        // DevLog field reads ride: the touch-drop checks, the latency
        // probe, the frame sampler, the tail watcher, the loadslow
        // read). The functional legs (the dark probe, the media hook,
        // the keyboard-open repair) never rode the gate.
        list.addView(rowWithSwitch("Field diagnostics",
                "Measurement instrumentation for field-log rounds (tap checks, timing polls, frame sampling) — off for a leaner, faster release",
```

### strings.xml — THE ABOUT ENTRY AT [0]

```xml
        <item>1.4.37-beta79|The progress bar ran twice on pages that keep loading content in the background after the page was already usable: the bar completed, then the background content\'s progress re-lit it at a low width and it filled again. A completed bar now stays hidden for that page — one bar per page; the next navigation shows it normally. The heavy debugging instruments that pinpointed earlier issues (per-tap checks, per-page timing polls, per-request measurements) now default off for a leaner release build — a Field diagnostics toggle in Appearance turns them back on when a field log is needed. Requests whose host provably matches no filter rule now skip the full filter-verdict work entirely, cutting per-request overhead on clean content. Please re-run the Speedometer 3.1 test — the score should rise toward the browser\'s real capability — and report how it looks.</item>
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta79.py — RED exit-1-by-design on the
pristine beta78 worktree (the tag v1.4.37-beta78 via `git worktree
add`): **15 failures** (no completed-bar guard, no
diagnostic gate, no fast path, the version pins 225/beta78, no rung
wiring; the count from the transcript, never prose). The transcript
rides scripts/v1437b38/red_instant_load_probe.txt (the tail: the
failure list + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins (the guard at BOTH
show sites, the eight diet gates, fastAllow's soundness shape, the
counters, the Appearance toggle, the version pins, the wiring) + THE
BAR SIM (the completed bar STAYS HIDDEN through the sub-100 tick burst
— the beta78 world re-shows; the next nav shows normally in both; the
in-flight hop keeps updating; the suppressed hop stays hidden) + THE
DIET SIM (a kb=0 tap pays 3 roundtrips + the latency post in beta78 /
ZERO in the lean release; a kb=1 tap keeps its ONE anchor read; a
finish pays 5 polls + 1 read in beta78 / ZERO here; the load-bar
usable poll + the E2 dark probe stay) + THE FAST-PATH SIM (the clean
content host fires with the identical decision; usestoryteller fires —
the content-integrity law holds THROUGH the fast path; doubleclick
falls through and blocks; THE SOUNDNESS LEG names the naive
host-only shortcut's wrong answer) + THE CONSULT COUNTER pins (both
legs' accounting + the timed region's opening).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE DOUBLE-BAR READ (field ask #1): the double progression STOPS —
  after the bar completes at usable, the background content's sub-100
  ticks no longer re-light the strip ('the double loading of the
  progress bar' gone; the next fresh navigation shows the bar
  normally). The 'load bar host= bar=usable|timeout|watchdog usable=
  finish=' lines stay the completion read (one bar per page).
- THE SPEEDOMETER READ (field ask #2): re-run Speedometer 3.1 — the
  diagnostic diet's claim rides ONLY a rising score (the owner's
  3.18 -> toward the device's Chrome baseline; the honest trade: the
  leaner the instrumentation, the closer to the real capability).
- THE PROVING CONSULT LINE (the fast-path's own proof): the 'net
  consult host= intercepts= mainframe= sub= blocked= allowed= avgNs=
  fast=' line — avgNs is the session-cumulative average app-side ns per
  timed request and fast= the fast-path hits; the fast path must CUT
  the avg as fast grows (the proving line the next field log reads).
- THE FIELD-DIAGNOSTIC NOTE: the drop/synth/input lines + the ux
  phases/ux tail lines + the loadslow line + fpsAvg/ftP95 ride the
  "Field diagnostics" toggle (Appearance, default OFF) — a field-log
  round turns it ON first; the touch repair lines ('touch repair
  kb-click') ride the anchored class and stay always-live.
- THE FROZEN SET READS UNCHANGED: the cricinfo stories load
  (usestoryteller allowed through the fast path too), 'dark e2
  host= engine=algdark' per nav, 'adprobe blocked=2/2', the standard
  hosts still blocked (doubleclick/googlesyndication fall through to
  the full verdict).
- THE HEAD-TO-HEAD (field ask #3): the content intact + the lean
  release — the stopwatch comparison rides the same pages.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE DOWN-READ SPLIT (the hands' judgment beyond the brief's
   letter, argued from the code)**: the brief's diet list named the
   elementFromPoint checks; the DOWN read is the beta74 repair's own
   anchor (__boltTD at the tap's own CSS point — the element the user
   SAW, captured at DOWN time; re-hitting at 450 ms could target a
   re-rendered element). The split: the read rides the anchored class
   (kb open at the DOWN) or a field round — a kb=0 tap pays ZERO
   page-side readtrips in the release, and the repair keeps everything
   it needs (its own gate is kb=1 by design).
2. **THE CLICK-COUNTER INJECTION KEPT (the named disagreement)**: the
   brief named it gated; the counters are the repair's own safety (a
   counter-less repair cannot prove "no click yet" — it would
   double-deliver a real click that landed). Three document listeners
   + an increment per event, riding the already-injected functional
   core payload — never the heavy leg. The heavy legs (the per-tap
   READS) are what the diet gated.
3. **THE FAST-PATH SOUNDNESS CORRECTION (the hands' correction of the
   brief's letter, with evidence)**: "a host-root bloom/set
   pre-filter" alone would be UNSOUND — a generic /path/ rule matches
   ANY host (the EasyList class the owner's Fast preset carries).
   fastAllow re-runs the engine's OWN probe legs (the automaton scan +
   the catch-all loop + the host-chain probe — the same legs blocked()
   consults); a possible-match falls through. The probe's soundness
   leg models the exact failing case; the block decision never
   changes.
4. **THE APPEARANCE ANCHOR'S OWN CATCH (the assert-first convention
   catching the hands)**: beta79_edits.py's first run died at the
   Appearance anchor — the class is LightningFx.Sfx, not Lightning.Sfx
   (the hands' own misread); beta79_edits2.py carries the corrected
   block. The convention worked exactly as designed: 15 blocks landed
   cleanly, the 16th refused to land on a mismatched anchor.
5. **THE P2 FILE-LIST CATCH (the untracked-dir collapse)**: the P2
   push's file list was built from `git status --porcelain`, which
   collapses untracked DIRECTORIES to one entry ('?? scripts/v1437b38/')
   — the dir-name filter then threw the RED transcript FILE out with
   the dir name. Caught by the release preconditions' dirty-tree law
   (the post-reset tree showed the file as untracked); P2c (1444dfa6)
   carries the transcript. The class is on the record: build the file
   list with `git status --porcelain -uall` (which lists untracked
   FILES) or list the new files explicitly.
6. **THE TOOLCHAIN REBUILD (the sandbox recycle paid once more)**: the
   recycle wiped gradle-8.9 + the Android SDK + the full JDK + the
   Robolectric m2 cache. All four rebuilt: gradle-8.9 re-downloaded,
   the SDK (platform-34 + build-tools 34.0.0) re-installed, the FULL
   JDK (Temurin 21.0.13.1) installed INSIDE the persisted tree
   (/home/z/my-project/jdk21 — the /home/z/jdk21 symlink now points
   there so the next recycle keeps it), and the android-all jar
   re-fetched from the aliyun mirror into
   /home/z/my-project/robolectric-deps (the build.gradle's own
   persistent-cache law — the ~/.m2 attempt was the wrong home + the
   repo1.maven.org fetch returned a 310-byte stub). First ladder
   slices failed 8 rungs on the missing javac (the JRE-only system
   JDK); the Robolectric first run failed 26 suites on the missing
   artifact — both environment-only, both fixed, the final runs green.
7. **THE LADDER'S TWO DRIFTS (the standing method)**: test_v1496's two
   show-site pins + test_v1498's frozen gate-count pin — the beta79
   guard rides the SECOND clause of each gate; the dated re-points ride
   the sweep (the pins now read the first clause byte-identical + the
   guard's clause, with the dated notes).
8. **THE SWEEP'S IDEMPOTENCE PROVEN THREE WAYS**: 150 files on the
   first run, 0 on the second, 2 after the drift pairs (the dated
   re-points), 0 on the final re-run.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta80+ (the brain's call, the field read decides): the element
  picker; THE BATCH-SELECTION UX (the owner's standing ask); the
  diagnostics round (the version-stamp chain, THE MAINTAINER
  COMPRESSION — the file is 663 KB now, the queued compression round
  the beta79 brief itself names; the sweep-docstring cleanup; the
  chain-debt doubles; the dual-python deps; the /latest-retry
  candidate).
- THE STANDING GATES ARE LIVE: any future ad-network addition MUST
  pass instant_load_probe_beta78 (a content widget is NEVER blocked);
  any future bar-show-site change must keep the completed-bar guard
  (instant_load_probe_beta79's static pins + test_v1500); any future
  consult fast-path change must keep the engine's own probe legs (the
  soundness shape) — a host-only shortcut fails the probe.
- The Speedometer claim law: the diagnostic-diet win is claimed ONLY
  from the owner's re-run score (a rising number, never prose).
- THE FUTURE-ADDITION GATE IS LIVE: any future ad-network addition
  MUST pass instant_load_probe_beta78 first.
- THE FUTURE-TOOLCHAIN NOTE: the sandbox recycle can wipe the
  toolchain again — the JDK now lives INSIDE /home/z/my-project (the
  persisted tree); the SDK + gradle live there too; the Robolectric
  jar rides /home/z/my-project/robolectric-deps. A future recycle
  needs only gradle-8.9 + the SDK re-download (or the bundle restore).
