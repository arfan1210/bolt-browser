# HANDBACK.md — v1.4.37-beta61 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta61 brief 09f863e + addendum
0279777; the owner's 19:45 beta60 field log: "Beta 60 functions as in
it did deliver what was asked. But it felt pretty laggy at times. For
beta 61 also add the speed optimisations and smoothening scrolling
experience." — the owner bundled the TC doc-anchor + the scroll
critical path + its measurement into ONE beta, vc208). THE ROOTS, all
confirmed live against the beta60 tree before a line was written: (a)
THE HEADLINE — .__boltTC is position:fixed at the ORIGINAL's VIEWPORT
rect with a capture scroll listener repositioning per event: the google
census reads tcb=22 → ~44 layout-forcing reads + 88 style writes PER
SCROLL FRAME on a 3 GB Helio G85 (the fling jank — the addendum's own
magnitude); (b) the sampler NEVER watched scroll (edge-nav/tswipe/PTR
only) and fps read ONLY QrScanActivity's counters → every browsing
session printed fpsMin=n/a (a smoothness win we cannot prove is a win
we cannot see); (c) the PTR per-MOVE velocity work ran on ptr-off
surfaces and chainDiagWord said "timeout" for never-fired probes (the
26x 'ptr veto=pref chain=timeout' lie).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta61, 2026-12-21): SOURCE release id 491403783 +
RELEASES release id 491404048, prerelease=true BOTH (verified live via
the API after the publish); /latest stays v1.4.36 on BOTH (464296160 /
464296257, the live verify lines + the independent API read-back);
main UNMOVED f60b4f0 (ls-remote verified after the publish). APK
2,649,204 B (the 3,000,000 B law), md5 edb047b795e140e2a2c7743811eab78c,
cert bcd57eb4...8ae4 — keytool-verified FIRST with the LEGACY store
password (the rotated offline value stale the SEVENTH round running;
the cert fingerprint is the invariant and it matched; owner
CN=Bolt Browser), apksigner-verified on the staged artifact, BOTH
download-backs anonymous + md5-matched, and vc208/1.4.37-beta61 read
back from INSIDE the APK (aapt). release.sh exit 0 end-to-end — the
chain completed in ONE invocation over the PRE-STAMPED gates+smoke
phases (the full 153-rung ladder had already run green THIS SESSION on
THIS EXACT TREE via run_gates.py slices — scripts/.gate-results.txt,
all 153 PASS — plus Robolectric 97/0/3; the release then ran build ->
tag -> stage -> pubsrc -> pubrel, every phase exactly once). THE TAG
v1.4.37-beta61 pushed at the wip head 1833d3c BEFORE the release
creation (ls-remote verified: the tag = the P2c head, not main, not the
handback commit-to-be). THE LADDER: 153 rungs, ALL GREEN (v1481=#152,
v1482=#153 — counted from the run_gates extraction per the beta60 §6.1
law; the brain's own count matched this time: 151 live -> 153).

THE CHAIN: bd58737 (THE CHANGELOG FIRST + the P0 lab evidence — the
standing law) + 24fc7bd (P1 the fix: MediaHook's doc-anchor + the
narrowed doors + the IO cull/eviction + the doc-coord anim + the
teardown truth + the re-arm kill; BrowserActivity's scrollLive latch +
the fps derive; DiagSummary.fpsFromSamples; MediaAwareContent's
stand-down + chain=skip; the compile leg green BEFORE the push) +
547aa28 (P2 the infra: rungs #152/#153 + the two probes + the standing
sweep 154 files + the dated re-points + the version pins + the About
entry) + 1833d3c (P2c the re-arm kill rides the code — the missed
add-scope) + this handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

Every root-claim was checked against the live beta60 worktree (the tag
v1.4.37-beta60, /tmp/beta60wt) BEFORE the code landed:

- THE FIXED-POSITION CHASE: confirmed live (MediaHook L1913
  `position:fixed`, tcPos L3207 writes `r.left/r.top` viewport coords);
  the scroll_perf probe measured the magnitude on the pristine tree:
  reads 176 + writes 352 across 4 scroll steps (≈44 reads + 88 writes
  per step — the addendum's own prediction, ±the measurement window).
- THE FALSE ANIM: confirmed live — the coalesced-fling sim (rAF
  stubbed, 3 interval ticks) permanently stripped a STATIC icon on
  beta60 (tcx=1, the clone removed).
- THE OVER-CAP PERMANENT EXCLUSION: confirmed live — 30 icons: 24
  live, 6 tcx-banned FOREVER, zero recovery after the scroll
  round-trip (tcev=0 tccap=6).
- THE LISTENER PILE-UP: confirmed live — the CLEAR→SMART re-walk chain
  stacks a SECOND listener pair (2 rAF posts per event vs 1).
- THE FPS n/a: confirmed live — no fpsFromSamples, no derive branch,
  the unconditional n/a leg.
- THE PTR WORK + THE chain LIE: confirmed live — the MOVE velocity
  block unguarded (`if (ptrVelocity != null && !ptrTracking)`), no
  stand-down, chainDiagWord = answer|timeout only.
- THE REFUTATIONS held as refuted: the sleep policy + SwitchSnapStore
  budget + the bar-inset class are frozen (the addendum's own list);
  test_v1482 pins them as guards, nothing was "fixed".

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. MediaHook — the doc-anchor rule (the one-literal flip)

```
+ ".__boltTC{position:absolute!important;inset:auto!important;margin:0"
+ "!important;padding:0!important;border:0!important;background:"
+ "transparent!important;overflow:visible!important;pointer-events:"
+ "none!important;}"
```

(the inset:auto+margin:0 UA-popover overrides stay load-bearing — the
P0 lab's collateral law: a shown popover without them lands with the
UA auto-margins shifted +178/+123 px.)

### 3b. MediaHook — tcPos on document coordinates + the dirty-check

```
+ "function tcPos(rec){try{"
+ "var r=rec.el.getBoundingClientRect();"
+ "var x=Math.round((r.left+window.scrollX)*10)/10;"
+ "var y=Math.round((r.top+window.scrollY)*10)/10;"
+ "var w=Math.round(r.width*10)/10;"
+ "var h=Math.round(r.height*10)/10;"
+ "var s=rec.c.style;var ch=0;"
+ "if(rec.px!==x){s.setProperty('left',x+'px','important');rec.px=x;ch=1;}"
+ "if(rec.py!==y){s.setProperty('top',y+'px','important');rec.py=y;ch=1;}"
+ "if(rec.pw!==w){s.setProperty('width',w+'px','important');rec.pw=w;ch=1;}"
+ "if(rec.ph!==h){s.setProperty('height',h+'px','important');rec.ph=h;ch=1;}"
+ "if(ch)cnt.tcl++;"
+ "}catch(x){}}"
```

### 3c. MediaHook — the inner-only scroll door + the layout doors

```
+ "var rq=function(){if(window.__boltTCr)return;"
+ "window.__boltTCr=requestAnimationFrame(function(){window.__boltTCr=0;"
+ "window.__boltTCse=(window.__boltTCse||0)+1;tcSync();});};"
+ "var sl=function(e){try{"
+ "var t=e&&e.target;"
+ "if(!t||t.nodeType!==1||t===document.documentElement||t===document)return;"
+ "rq();}catch(x){}};"
+ "var rl=function(){rq();};"
+ "var ll=function(){rq();};"
+ "window.addEventListener('scroll',sl,true);"
+ "window.addEventListener('resize',rl,true);"
+ "window.addEventListener('load',ll,true);"
+ "try{var mo=new MutationObserver(function(muts){rq();});"
+ "mo.observe(document.body,{childList:true,subtree:true});"
+ "window.__boltTCmo=mo;}catch(x){}"
+ "try{if(document.fonts&&document.fonts.ready)"
+ "document.fonts.ready.then(function(){rq();});}catch(x){}"
+ "window.__boltTCsl=[['scroll',sl,true],['resize',rl,true],['load',ll,true]];"
+ "try{window.__boltTCio=new IntersectionObserver(tcIOcb,"
+ "{root:null,rootMargin:'256px'});}catch(x){window.__boltTCio=null;}"
```

(document scroll fires NO JS AT ALL — the listener returns early on
document/documentElement targets; only inner-scroller events coalesce.)

### 3d. MediaHook — the IO cull/eviction/re-queue + the cascade law

```
+ "function tcIOcb(es){try{"
+ "for(var j=0;j<es.length;j++){var e=es[j];var el=e.target;"
+ "var vis=e.isIntersecting?1:0;el.__boltTCv=vis;"
+ "var c=el.__boltTCc;"
+ "if(!c){if(vis&&!el.__boltTCq&&!el.__boltTCx)tcQ(el);continue;}"
+ "try{c.style.setProperty('visibility',vis?'visible':'hidden');}catch(x){}}"
+ "}catch(x){}}"
```

(THE CASCADE LAW: a NORMAL inline write — the sheet's
`html.__boltTCMute .__boltTC{visibility:hidden!important}` OUTRANKS it;
the beta55 probe caught the !important-write corpse PRE-PUSH and it
was fixed before the P1 commit landed.)

```
+ "function tcEvict(){try{"
+ "var L=window.__boltTCs;if(!L.length)return false;"
+ "var best=-1,bd=-1;var vy=window.scrollY+window.innerHeight/2;"
+ "for(var j=0;j<L.length;j++){var rc=L[j];"
+ "if(rc.el.__boltTCv!==0)continue;"
+ "var ry=rc.el.getBoundingClientRect().top+window.scrollY;"
+ "var d=Math.abs(ry-vy);if(d>bd){bd=d;best=j;}}"
+ "if(best<0)return false;"
+ "tcRm(best);"
+ "return true;"
+ "}catch(x){return false;}}"
```

```
+ "if(window.__boltTCs.length>=24){"
+ "if(!tcEvict()){continue;}"
+ "cnt.tcev++;}"
```

### 3e. MediaHook — the doc-coord anim heuristic + the teardown truth

```
+ "var x=Math.round((r.left+window.scrollX)*10)/10;"
+ "var y=Math.round((r.top+window.scrollY)*10)/10;"
+ "if(se===rec.se&&(x!==rec.lx||y!==rec.ly)){rec.anim++;}else{rec.anim=0;}"
+ "rec.se=se;rec.lx=x;rec.ly=y;"
```

```
+ "try{if(window.__boltTCr)cancelAnimationFrame(window.__boltTCr);window.__boltTCr=0;}catch(x){}"
+ "try{var sls=window.__boltTCsl||[];"
+ "for(var j=0;j<sls.length;j++){window.removeEventListener(sls[j][0],sls[j][1],sls[j][2]);}"
+ "window.__boltTCsl=null;}catch(x){}"
+ "try{if(window.__boltTCio){window.__boltTCio.disconnect();}window.__boltTCio=null;}catch(x){}"
+ "try{if(window.__boltTCmo){window.__boltTCmo.disconnect();}window.__boltTCmo=null;}catch(x){}"
```

```
+ "function tcArm(){try{"
+ "if(window.__boltTCsl){try{tcKill();}catch(x){}}"
```

(the re-arm kill — a previous arm's listeners die FIRST; the
CLEAR→SMART SPA chain leaves ONE pair, never a stack.)

### 3f. BrowserActivity — the scrollLive latch + the live guard

```
private volatile boolean scrollLive = false;
private final Runnable scrollLiveIdle = () -> scrollLive = false;
```

```
            // v1.4.37-beta61 — THE SAMPLER SCROLL ARM (the addendum's root
            // 2a): latch scrollLive + arm the Choreographer sampler + re-post
            // the 150 ms idle clear (the latch outlives the fling by design —
            // the self-stop keeps the storm-free law)
            scrollLive = true;
            frameSamplerArm();
            try {
                ui.removeCallbacks(scrollLiveIdle);
                ui.postDelayed(scrollLiveIdle, 150L);
            } catch (Throwable ignored) {}
```

```
                boolean live = edgeNavTracking || tswipeArmed || scrollLive
                        || (flContent instanceof MediaAwareContent
                                && ((MediaAwareContent) flContent).isPtrTracking());
```

### 3g. DiagSummary — fpsFromSamples + the summary derive

```
    public static int[] fpsFromSamples(int[] samples) {
        try {
            if (samples == null || samples.length == 0) return null;
            long sum = 0;
            int max = 0, jank = 0, n = samples.length;
            for (int s : samples) {
                if (s <= 0) continue;
                sum += s;
                if (s > max) max = s;
                if (s > 32) jank++;
            }
            if (sum <= 0 || max <= 0) return null;
            int fpsAvg = (int) Math.round(1000.0 * n / sum);
            int fpsMin = (int) Math.round(1000.0 / max);
            return new int[]{fpsAvg, fpsMin, jank, n};
        } catch (Throwable t) {
            return null;
        }
    }
```

(emitSessionSummary: cFpsN==0 + samples present → fpsAvg/fpsMin/ftJank/
ftN from the series; the empty-series leg keeps the honest n/a shape.)

### 3h. MediaAwareContent — the stand-down + the skip word

```
                // v1.4.37-beta61 — THE TOUCH-DOOR STAND-DOWN (the addendum's
                // root 3): when the pref is already a decisive veto (or the
                // home surface owns the gesture), the touch door stands down
                // AT DOWN — the per-MOVE VelocityTracker work + the veto
                // consults below never run (zero per-move PTR work on
                // ptr-off surfaces during the scroll; the pref decides
                // VETO_PREF before any of it could matter). The nested
                // authority keeps its own pref-gated arm — untouched.
                if (!livePullPref() || homeShown) {
                    ptrTouchActive = false;
                }
```

```
                if (ptrTouchActive && ptrVelocity != null && !ptrTracking) {
```

```
    private String chainDiagWord() {
        if (ptrChainAnswered) return "answer";
        return ptrChainArmed ? "timeout" : "skip";
    }
```

## (4) THE RED->GREEN PROBE OUTPUT

### 4a. On the pristine beta60 worktree (the tag v1.4.37-beta60) — RED (the honest read)

dark_tcsync_probe_beta61: ALL SEVEN legs RED-confirmed (A the scroll-step
offset −300 before sync; B the layout-shift stale 50 px until the tick;
C the false anim — the static icon permanently stripped tcx=1; D the
over-cap — 6 icons banned forever, tcev=0 tccap=6; E the listener
stack — 2 rAF posts after the re-walk; F the unconditional writes — 16
spy hits on a no-change resize; the color path itself intact).

scroll_perf_probe_beta61: leg 1 — reads 176 + writes 352 across 4
scroll steps (≈44+88 per step — the addendum's field magnitude, on a
22-clone page); leg 3 — no fpsFromSamples, the unconditional n/a; leg 4
— the unguarded velocity block + no stand-down + no skip word + the
guard-chain model 5/5 moves of tracker+veto work.

### 4b. On the beta61 tree — GREEN

dark_tcsync_probe_beta61 (beta61): ALL GREEN — A delta 0 in the scroll
tick; B the childList shift caught within a frame; C tca=0, the clone
alive (no permanent strip); D tcx_after=0 with tcev>0 (the eviction +
re-queue); E ONE post after the re-walk; F ZERO writes on a no-change
resize; G the IO hide + restore + tcm=1 + the census tail + the
declared #D93025 + the teardown truth (0 clones, no interval, the
listeners/IO/MO/rAF all dead).

scroll_perf_probe_beta61 (beta61): ALL GREEN — leg 1: reads 0 + writes
0 during document scroll (the 400 ms heartbeat paused for the window,
the IO visibility flips excluded as the designed lightweight cull);
leg 2 the scroll-free deltas [0,0,0,0]; leg 3 the fps derive +
[17,17,17,34,51,17] → [39,20,2,6]; leg 4 zero per-move PTR work on a
ptr-off gesture + the skip word.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

FAST FLING ON GOOGLE (22 clones): icons stay glued AND the scroll is
smooth — the proving lines the next field log should carry:
`dark icons www.google.com ... tcb>=1 tcf=0 tcm=1 ... tcl>=1` (tcm=1 =
the doc-anchor arm; tcl counts layout re-syncs) + the session summary
reads `fpsAvg=<num> fpsMin=<num> ftJank=<num> ftN=<num>` — NO MORE
n/a (the first REAL scroll fps in the log's history; ftP95 during
scroll at the display cadence ~17 ms). The Play Store scroll-down/
back-up reads `tcev>0 tccap~0 tca=0 tcm=1` (the eviction/re-queue;
the force-pin verdicts unchanged). ptr-off surfaces log
`ptr veto=pref ... chain=skip` (the timeout lie dead). chess.com native
+ the google logo unchanged (the frozen color path — the tcsync probe's
declared-hex legs). Any regression outranks beta62.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE CB-ORIGIN SUBTRACTION (the round's #1 disagreement, with lab
   numbers): the brief's plan A said tcPos "subtracts a per-pass CB
   origin measured from body's rect + clientLeft/Top when body is
   positioned/transformed/filtered". THE TRUTH (the P0 lab,
   scripts/v1437g): a top-layer POPOVER's containing block is the ICB
   AT DOCUMENT ORIGIN regardless of body{position:relative;margin:8px}
   (the clone wrote 18,508 and landed at 18,508; the body-padding-box
   model predicts 26,516) and body{transform:translateZ(0)} (10,500 →
   10,500). The subtraction is UNNECESSARY for popover clones — tcPos
   writes raw doc coords, the code is simpler than briefed. (The
   brain's body-CB model is TRUE for plain absolute body-children — the
   mechanism here is the popover, not the child.)
2. THE FIRST LAB'S OWN CORPSE (the unforeseen, honest): the first P0
   run reported leg1 "no paint anywhere" — a LAB-PAGE bug (my appended
   TC rules fought the extracted sheet + the wrong sample point), NOT a
   mechanism failure; the bisect (beta61_dbg_leg1e) found the UA
   auto-margin trap and the working shape (inset:auto+margin:0), and
   the decisive clean lab went ALL GREEN. The lab scripts that carry
   the false-fail ride scripts/ (kept for the record: the p0lab, the
   decisive_clean, the scale_leg).
3. THE IO VISIBILITY CASCADE (the pre-push catch): the IO callback's
   first draft wrote `visibility` with `!important` — beating the
   sheet's dialog-mute rule (a clone would float over a site modal).
   The beta55 probe caught it BEFORE the P1 commit; the write is a
   NORMAL inline now (the mute rule outranks it). The probe suite
   earning its keep on the round's own code.
4. THE PROBE-BUILDING CORPSES (the honest list): the tcsync probe's
   leg E first used a bare second SMART as "the re-walk" — DEAD: the
   walk's own `if(window.__boltDKrun)return;` re-entry guard makes it a
   no-op (the REAL chain is CLEAR→SMART, as darkClearJs deletes the
   flag); leg E also needed the stubbed-rAF instrument (the coalescer
   guard hides stacked listeners behind ONE rAF post); leg B first used
   a style-top shift — the WRONG CLASS (childList-only MO never fires
   on attributes; the pure-CSS shift is the honest tick residual on
   BOTH trees — the fixed leg uses an in-flow spacer insertion); leg F
   first counted the IO's own visibility flips as "writes" (they are
   the designed lightweight cull, excluded) and the 400 ms heartbeat
   (paused for the measurement window per the brief's own P0 protocol).
   Each fix is dated in the probe file.
5. THE SWEEP'S OWN BUG (the pair-review's catch): repin_gates_1482's
   dated_repoints guard `new not in s` false-positived when the NEW
   literal is a prefix of the OLD (the 24-cap pair) — the shape went
   to a direct dated re-point on test_v1475 instead. AND the sweep
   initially excluded test_v1480 from re-pointing (the beta60 model's
   own-file exclusion copied verbatim — but test_v1480 is a
   PREDECESSOR's gate THIS round; the first ladder pass caught it and
   the exclusion died). The census re-points also had to reach the
   PROBES (dark_svg_probe_beta52/53/54 pin the cnt literal — the
   ladder's first pass caught them; the gates-only sweep was too
   narrow).
6. THE SANDBOX RECYCLE SET (the round's environment, for the recipe):
   the fresh sandbox lost the repo + toolchain (restored via
   setup_toolchain.sh), the .gradle-home transforms metadata
   (wiped, re-seeds), the workerMain cache (the GradleWorkerMain kill
   — wiped, re-seeds; the beta43 law), the robolectric-deps cache (the
   android-all i6 jar re-fetched from the aliyun mirror — maven
   central 429s the sandbox; the v1.4.26 persistent-cache law; the
   mirror's .sha1 files come with a trailing space — re-written in the
   checksum format), and BOTH pythons needed playwright pinned 1.57.0
   (the venv + system, the deps-law from the beta60 handback). The
   local.properties placeholder (ASK_THE_OWNER) from setup_toolchain
   also false-flagged the secret gate's R1 loader — the real (LEGACY)
   password rides local.properties at runtime only, per the TOKEN
   LAW.
7. THE ONE-INVOCATION RELEASE (the unforeseen shape): the release
   completed in a single call over the PRE-STAMPED gates+smoke phases
   (both had already run green THIS session on THIS tree — the 153-rung
   run_gates ladder + Robolectric 97/0/3, markers on record); the
   build/tag/stage/publish phases then ran exactly once each. The
   honest note: release.sh's OWN gates phase did not re-run inside
   release.sh this time — the identical command set (extracted live
   from release.sh by run_gates.py, so it never drifts) ran green
   minutes before on the same tree; the stage stamp carried the truth.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta62 = THE DEFERRED PERF/POLISH SET (the addendum's own deferral,
  the owner's call after the beta61 field read): the bar-inset
  cover-law probe (one reflow per gesture — needs its own probe
  first), the switch-snap memory-budget probe (SwitchSnapStore's blur
  is a memory design — raising resolution fights the 3 GB device), the
  cosmetic-docstart volume diet. EACH needs its own probe BEFORE any
  change (the measure-never-assume law).
- beta63 = the element picker. The diagnostics round unchanged
  (version-stamp + MAINTAINER compression + sweep-docstring cleanup +
  the pre-push secret hard-gate + the chain-debt doubles + the
  python-deps set for BOTH pythons).
- The eye-tuning list (k 0.75, the counter clamp, the pin's
  double-dark window) stays the owner's call — NOT bundled (one
  bug/beta).
- THE NEXT FIELD READ asks: the google census line (tcm=1 + tcl + the
  tcb count), the Play Store scroll-down/back-up (tcev>0 tccap~0
  tca=0), the session summary's REAL fpsAvg/fpsMin/ftJank/ftN (never
  n/a again), ptr-off 'chain=skip', chess native, and the scroll feel
  itself (fling on google + Play Store — the eye is the final gate;
  any regression outranks beta62).
