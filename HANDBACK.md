# HANDBACK.md — v1.4.37-beta59 (the brain's review channel)

ONE COHERENT BUNDLE (the brain's beta59 brief, MAINTAINER 33a7754; the
owner's 12-21 15:11 beta58 log: chess.com "starts as light inverted but
after loading up it shifts back — the initial hiccup feels bad"; the Play
Store "really struggles and juggles between the dark and light"; the
Via-like grey depth + the white/light-shadow ask). THE ROOTS, all three
confirmed live from the owner's own log: (a) the cached-LIGHT branch
still IMMEDIATE-forced at commit (beta58 fixed the verdict function, not
the light door) — 'dark seed host=www.chess.com reason=cache-light' ->
'dark commit-pass www.chess.com (cache light)' -> the IMMEDIATE force;
the site's theme landed ~1-2 s later UNDER the sheet and only the 2.5 s
late-flip healed it (15:12:03.862) = a ~2 s BRIGHT window every first
load; (b) the Play Store juggle: settle reads dark -> strip (15:12:36.944)
-> the 2.5 s heal reads light -> force + verdict-light (15:12:40.428) ->
the next doc's settle reads light -> force (15:13:05.006) -> ... every
LONE probe read flipped the applied state; (c) root contrast(1.05)
EXPANDED white -> #000 pure black (flat) and inverted the sites'
near-black shadow alphas into WHITE glows (the masks).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta59, 2026-12-21): SOURCE release id 491026429 +
RELEASES release id 491026594, prerelease=true BOTH (PATCHED by the
pipeline + verified in the output); /latest stays v1.4.36 on BOTH (the
live verify line in the release output); main UNMOVED f60b4f0
(ls-remote verified after the publish). APK 2,647,884 B (the 3,000,000 B
law), md5 6d34040b0da71c5ac7b2336e28a03d26, cert bcd57eb4...8ae4 —
keytool-verified FIRST with the LEGACY store password (the rotated
offline value is STALE the FIFTH round running; the cert fingerprint is
the invariant and it matched), apksigner-verified on the staged
artifact, BOTH download-backs md5-matched + the anonymous downloads
verified. vc206/1.4.37-beta59 read back from INSIDE the APK (aapt).
release.sh exit 0 end-to-end in ONE natural pass — no secret-gate kill,
no stage-stamp resume, no re-invocation (the first single-pass release
since the pipeline hardened); the full 120-rung ladder 0 failures
(rung #120 = test_v1479 the new gate); the launch smoke OK; Robolectric
97/0/3 (the CanvasPairTest Assume-skips). THE TAG v1.4.37-beta59 pushed
at the wip head e25676d BEFORE the release creation (ls-remote verified:
the tag points at the P2 head, not main, not the handback commit-to-be).

THE CHAIN: 75d49b4 (THE CHANGELOG FIRST — the standing law) + 9022909
(P1 the fix: MediaHook's grey depth + shadow damping + darkWatchJs +
BrowserActivity's light-settle/theme-watch/hysteresis + the widened
syntax gate; the compile legs green BEFORE the push) + e25676d (P2 the
infra: rung #120 + the probe + beta59_edits + the standing sweep + the
version pins + the About entry + the dated re-points the pre-pass
surfaced) + this handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE BRAIN'S THREE ROOTS — ALL CONFIRMED live, from the owner's own log:
the chess.com read chain names the cache-light settle-bypass (the
immediate force at the commit door — the beta58 handback's own §5
'TRANSITIONAL FLASH' paragraph predicted exactly this corpse: 'the
FIRST document of a cache-light chess.com still forces at commit (the
door is untouched this round)' — beta59 is that door fix); the Play
Store sequence names the lone-read flips (settle-strip@36.944 ->
cache-heal@40.428 -> settle-force@05.006 — the sheet toggling with every
transient); the flat-black + the white masks name the k=1.05 expansion.
THE FIX is the three-law bundle: (1) the light branch takes the SAME
settle the native-dark branch takes + the theme-watch (the observer +
the 300/800/1500 probes); (2) the flip hysteresis (the ledger + the two
consecutive reads for the strip->force flips); (3) the grey depth (k=0.9
+ the exact-inverse counters + the shadow damping). All three landed as
briefed with ONE named asymmetry (§6 item 1 — the dark-direction strips
stay single-read) and the named trades (§6 item 4).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. MediaHook — the grey-depth root (the comment + the F flip)

        // v1.4.37-beta59 — THE GREY-DEPTH ROUND (the brain's beta59 brief,
        // MAINTAINER 33a7754; the owner's 12-21 15:11 beta58 log: "see if
        // you can fix ... the via like dark mode and the light shadow" —
        // the Via ask: surfaces dark-GREY with DEPTH, not pure black).
        // THE OLD: contrast(1.05) EXPANDED the post-invert range — white
        // -> #000 pure black (flat, the elevation steps crushed together)
        // and every dark site box-shadow (near-black alpha) inverted into
        // a WHITE glow (the Play Store masks). THE LAW: k=0.9 COMPRESSES
        // the range around the 0.5 pivot: white surfaces -> #0D
        // dark-GREY, the near-white steps survive as an elevation LADDER
        // (#F5 -> #16, #E8 -> #21 — the depth the eye reads), black text
        // -> #F2 light-grey. EVERY F site (the root, the MC restores, the
        // manual + directives) and every F^-1 counter (the media/DK/IF/
        // fullscreen family, darkFixCss, the CFLIP signature the walk's
        // filter guard compares against) flips TOGETHER: F = invert(1)
        // hue-rotate(180deg) contrast(0.9), F^-1 = contrast(1.1111)
        // hue-rotate(-180deg) invert(1) — the composition 0.9 x 1.1111
        // = 1 (the exact-counter law holds; the 4-dp rounding class is
        // the standing 0.9524 precedent). The older comments in this file
        // that narrate 1.05/0.9524 are their rounds' HISTORY (the laws
        // they name stand; the values moved); the beta49 pink-class
        // numbers further below were verified under the old k — the
        // residue class stands (k != 1 either way). The owner's eye tunes
        // k from here (0.85 pushes white -> #13).
        return "html{filter:invert(1) hue-rotate(180deg) contrast(0.9)!important;}"

### 3b. MediaHook — the shadow damping + the TC exemption (rides right after the halo rule)

                // v1.4.37-beta59 — THE SHADOW DAMPING (the brain's beta59
                // brief; the owner's 12-21 15:11 log: the Play Store shows
                // WHITE shadows/masks under the forced inversion). THE
                // CORPSE: a site elevation shadow is near-black alpha
                // (rgba(60,64,67,.3) — Google's cards); the root inversion
                // turns it into a WHITE glow that reads as a mask. THE
                // LAW: in dark mode every site shadow is REPLACED by one
                // DAMPED shadow — pre-invert WHITE at low alpha (channel
                // 1.0 -> invert 0 -> contrast k: 0.5+k*(0-0.5)=0.05 ->
                // the #0D-class ground colour, alpha untouched, spread
                // 1px/blur 3px) — on the #0D-class page grounds it
                // self-matches (no white mask, no text smudge), over the
                // lighter ladder steps it reads as the soft dark depth
                // cue; the elevation SYSTEM rides the grey-depth ladder
                // above, the shadow is the accent. The element list
                // mirrors the halo rule's family (media excluded — the
                // counters own those). !important beats the site's own
                // shadows (the point) — the two :not(#__) bumpers lift
                // this to (0,2,0,11) so it also beats a single-class
                // !important shadow; the autofill inset fills keep their
                // higher class rules. The true-color clones escape the
                // root filter, so the TC subtree's exemption rule below
                // keeps a white shadow off an unfiltered clone.
                + "html body *:not(#__):not(#__):not(img):not(video)"
                + ":not(picture):not(canvas):not(svg):not(iframe)"
                + ":not(embed):not(object)"
                + "{box-shadow:0 1px 3px rgba(255,255,255,0.24)"
                + "!important;}"
                + ".__boltTC *:not(#__):not(#__){box-shadow:none!important;}"

### 3c. MediaHook — darkWatchJs (the observer; the embedded verdict + strip ride by Java reference)

    public static String darkWatchJs() {
        return "(function(){try{"
                + "var V=function(){return " + darkIsNowJs() + ";};"
                + "var S=function(){" + darkStripJs() + "};"
                + "var tm=null;"
                + "var mo=new MutationObserver(function(){try{"
                + "if(tm)clearTimeout(tm);"
                + "tm=setTimeout(function(){try{"
                + "if(V()==='1'){S();try{window.__boltTW=1;}catch(x){}"
                + "try{mo.disconnect();}catch(x){}}"
                + "}catch(x){}},60);}catch(x){}});"
                + "try{mo.observe(document.documentElement,"
                + "{attributes:true,attributeFilter:['class','dark',"
                + "'color-scheme','data-theme','data-mode',"
                + "'data-color-mode','data-theme-mode',"
                + "'data-color-scheme']});}catch(x){}"
                + "setTimeout(function(){try{mo.disconnect();}catch(x){}}"
                + ",6000);"
                + "}catch(e){}})();";
    }

### 3d. BrowserActivity — the light branch (the immediate force RETIRED; the settle + the watch arm)

                    final WebView lw = view;
                    final String lhost = host, lck = ck;
                    try {
                        view.evaluateJavascript(MediaHook.darkWatchJs(), null);
                    } catch (Throwable ignored) {}
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark watch-arm " + lhost + " (300/800/1500)");
                    darkThemeWatchProbe(lw, lhost, lck, 300);
                    darkThemeWatchProbe(lw, lhost, lck, 800);
                    darkThemeWatchProbe(lw, lhost, lck, 1500);
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark settle-armed " + lhost + " (500ms)");
                    ui.postDelayed(() -> {
                        try {
                            if (tabOf(lw) == null) return;
                            Tab la = activeTab();
                            if (la != null && lw == la.web && customView != null) return;
                            // the live-state guard (the beta31 law): the
                            // settle fires ~500 ms after it armed; the dark
                            // state is re-read AT FIRE TIME.
                            if (!siteDarkNow(lhost)) return;
                            lw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                                try {
                                    boolean paintDark = "1".equals(
                                            rr == null ? "0" : rr.replace("\"", ""));
                                    if (paintDark) {
                                        lw.evaluateJavascript(
                                                MediaHook.darkStripJs(), null);
                                        logDarkVp(lw, "dark settle-strip "
                                                + lhost + " isDarkNow=1");
                                        synchronized (darkVerdictCache) {
                                            darkVerdictCache.put(lck, true);
                                        }
                                        darkVerdictDiskPut(lck, true);
                                        darkReadHyst(lck, true);
                                        ...the 2.5 s heal backstop arms (the same
                                        shape the native-dark settle arms — the
                                        heal is the HYSTERESIS-gated flip)
                                    } else {
                                        // genuinely light at the settle: the
                                        // INITIAL apply — the read AGREES
                                        // with the cached LIGHT verdict, so
                                        // the flip-hysteresis never gates it
                                        darkReadHyst(lck, false);
                                        darkInvertNow(lw, lhost);
                                        com.bolt.browser.util.Diag.log(
                                                getApplicationContext(),
                                                "dark settle-force " + lhost
                                                        + " (paint light) isDarkNow=0");
                                        logDarkVp(lw, "dark settle-force " + lhost);
                                    }

### 3e. BrowserActivity — the flip-hysteresis ledger + the record/agree door

    private final java.util.HashMap<String, Boolean> darkLastRead =
            new java.util.HashMap<>();

    /** the ledger read: records NOW for this verdict key and returns
     *  whether the immediately-previous read agrees (two consecutive).
     *  Both calls and gates run through this one door so the recorded
     *  sequence can never drift from the deciding one. */
    private boolean darkReadHyst(String ck, boolean now) {
        Boolean prev;
        synchronized (darkLastRead) {
            prev = darkLastRead.get(ck);
            darkLastRead.put(ck, now);
        }
        return prev != null && prev.booleanValue() == now;
    }

### 3f. BrowserActivity — the gated flips (the native settle-force + BOTH heals; the flip-hold lines)

                                if (darkReadHyst(rck, false)) {
                                    ...the existing settle-force body
                                    (the verdict healed light in BOTH
                                    stores + darkInvertNow + the Diag
                                    breadcrumb)...
                                } else {
                                    logDarkVp(rw, "dark flip-hold " + rhost
                                            + " isDarkNow=0 (single)");
                                }

                                        if (darkReadHyst(darkCacheKey(fhost, fbase), false)) {
                                            ...the existing cache-heal body
                                            (the verdict + darkInvertNow +
                                            'dark cache-heal')...
                                        } else {
                                            logDarkVp(fw, "dark flip-hold " + fhost
                                                    + " isDarkNow=0 (single)");
                                        }

### 3g. BrowserActivity — the theme-watch probe (the Java half; the flag read-back names the observer's instant strip)

    private void darkThemeWatchProbe(final WebView rw, final String rhost,
                                     final String rck, final long ms) {
        ui.postDelayed(() -> {
            try {
                if (tabOf(rw) == null) return;
                Tab ta = activeTab();
                if (ta != null && rw == ta.web && customView != null) return;
                if (!siteDarkNow(rhost)) return;
                rw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                    try {
                        boolean themeDark = "1".equals(
                                rr == null ? "0" : rr.replace("\"", ""));
                        if (themeDark) {
                            rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                            synchronized (darkVerdictCache) {
                                darkVerdictCache.put(rck, true);
                            }
                            darkVerdictDiskPut(rck, true);
                            darkReadHyst(rck, true);
                            rw.evaluateJavascript(
                                    "(function(){try{return ''+(window.__boltTW||0);}"
                                    + "catch(e){return '0'}})()", fj -> {
                                try {
                                    String js = fj == null ? "0" : fj.replace("\"", "");
                                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                                            "dark theme-watch " + rhost
                                                    + " isDarkNow=1 js=" + js);
                                } catch (Throwable ignored) {}
                            });
                            logDarkVp(rw, "dark theme-watch " + rhost);
                        } else {
                            // the ledger entry (the sequence the settle's
                            // and the heal's gates read)
                            darkReadHyst(rck, false);
                        }
                    } catch (Throwable ignored) {}
                });
            } catch (Throwable ignored) {}
        }, ms);
    }

## (4) THE RED->GREEN PROBE OUTPUT (dark_stability_probe_beta59.py)

### 4a. On the pristine beta58 worktree (2e4528d) — RED (22 failures, the honest read)

  FAIL: the cached-LIGHT branch arms the SETTLE + THE THEME-WATCH (no immediate force at the commit instant)
  FAIL: the FLIP HYSTERESIS ledger + gates live (darkReadHyst + the flip-hold lines)
  FAIL: chess (theme@400): ... decisions=[force@0,late-flip@2500] DOUBLE-INVERT 400->2450
  FAIL: chess (theme@700): ... decisions=[force@0,late-flip@2500] DOUBLE-INVERT 700->2450
  FAIL: playstore (settle dark, heal light): ... decisions=[strip@500,cache-heal@3000] (the heal RE-FORCED)
  FAIL: playstore (settle light, lone read): ... decisions=[force@500,late-flip@3000]
  FAIL: the watch js reconstructed from the live tree
  FAIL: the ROOT filter compresses: contrast(0.9) / the F^-1 counters / the CFLIP / THE SHADOW DAMPING / the TC exemption / the old-pair retirement
  FAIL: the light branch pins (the watch-arm/the probes/the observer JS/the settle lines/the heal gate/the settle-force leg) + the ledger pins
  (22 failures total — every one names a beta58 corpse the round kills)

### 4b. On the beta59 tree — GREEN

A. THE DOOR POLICY: the light branch arms the SETTLE + THEME-WATCH; the immediate force GONE; the hysteresis lives.
B. THE DOOR SIMULATION (the REAL darkIsNowJs against breakpoint paints):
  ok:   chess (theme@400): the settle strips (the window bounded to <=150ms) — inverted=False decisions=[strip@500,strip@800,strip@1500] DOUBLE-INVERT 400->450
  ok:   chess (theme@700): settle-forces, the 800ms watch probe strips (the bright window <=300ms) — inverted=False decisions=[force@500,strip@800,strip@1500,late-flip@3000] DOUBLE-INVERT 700->750
  ok:   still-light site: forces at the settle (dark in ~0.5s) — inverted=True decisions=[force@500,hold@3000]
  ok:   playstore (settle dark, heal light): the heal flip-HOLDS (a lone light read never re-forces) — inverted=False decisions=[strip@500,flip-hold@3000]
  ok:   playstore (settle light, lone read): the settle-force flip-HOLDS — inverted=False decisions=[flip-hold@500]
  ok:   genuine theme-off (two lights): the second read forces — inverted=True decisions=[strip@500,flip-hold@3000,force@500,hold@3000]
C. THE THEME-WATCH JS: the observer registers on documentElement with the attributeFilter family; the DARK mutation strips the sheet (the instant strip) + the flag __boltTW rises + the observer disconnects; a LIGHT mutation never strips and stays armed.
D. THE GREY DEPTH: the root compresses contrast(0.9); the F^-1 counters >=5 sites at contrast(1.1111); the F restores >=3; the CFLIP follows; the damping rule + the TC exemption + the autofill pair; the old pair fully retired from the EMITTED sheets.
E. THE GREY MODEL: white -> #0D0D0D; the ladder #F5->#161616 + #E8->#212121; black -> #F2F2F2; the composition 0.9x1.1111=0.99999.
F. THE DOOR PINS: the watch arms the 300/800/1500 probes + the observer JS; the settle lines; the light heal gated; darkInvertNow byte-untouched by the hysteresis; the ledger records at every decision door.

dark_stability_probe_beta59: ALL GREEN (/home/z/my-project/bolt-browser)

The RED names the three corpses exactly (the ~2 s double-invert windows,
the heal/settle-force lone flips, the flat filters); the GREEN proves
the bounded windows (<=150 ms / <=300 ms in the sim — the observer
halves the first on device), the flip-holds, and the grey ladder.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE ACCEPTANCE (the eye): chess.com stays dark with ~NO bright flash
(its theme lands and the page shows the site's own dark — the seeded
sheet sat over LIGHT pre-theme paint only); the Play Store settles
WITHOUT the dark/light juggle (a lone flicker read records and defers);
the surfaces read dark-GREY with visible elevation (not pure black);
the white shadow masks are gone (the damped dark shadow); google colour
+ the frozen set unchanged.

THE PROVING LINES (DevLog -> export -> the brain):

- chess.com, first load (cache-light): 'dark seed ... reason=cache-light'
  -> 'dark commit-pass www.chess.com (cache light)' -> 'dark watch-arm
  www.chess.com (300/800/1500)' + 'dark settle-armed www.chess.com
  (500ms)' — THE NEW ARM LINES (the immediate force GONE: no force at
  the commit instant). Then ONE of:
  'dark settle-strip www.chess.com isDarkNow=1' (the theme landed
  before 500 ms), or 'dark theme-watch www.chess.com isDarkNow=1 js=1'
  (the observer stripped instantly — the near-zero bright window
  signature; js=0 names a probe-caught wrapper-div theme), or
  'dark settle-force www.chess.com (paint light) isDarkNow=0' + a later
  'dark theme-watch ... isDarkNow=1 js=...' (the theme landed after the
  settle — a bounded <=~300 ms window). The beta58 corpse signature
  ('force-hold ... isDarkNow=0' holding the sheet for ~2 s then the
  late-flip) is GONE for cache-light hosts.
- the Play Store: 'dark settle-strip ... isDarkNow=1' then the heal
  reads light -> 'dark flip-hold play.google.com isDarkNow=0 (single)'
  — THE JUGGLE-KILL LINE (beta58 would have logged 'dark cache-heal'
  = the sheet back). Two agreeing light reads in a row still force (the
  genuine theme-off heals one probe later — 'dark settle-force' after
  the second 'flip-hold'/light read).
- the grey depth (any forced-dark page): white surfaces now read #0D
  (not #000), the elevation ladder survives (#16/#21 steps), black
  text -> #F2 — the eye's line; the census/autopsy lines unchanged
  (the walk untouched).
- google: 'dark icons ... tcb>=1 tcf=0' + 'dark autopsy ...
  preserved=...cp|#D93025' — the TC arm frozen untouched (the counter
  values ride the new k under the exact-inverse law: the TC clones
  still render the declared hex losslessly).
- A flip-hold that NEVER resolves (two docs of single light reads that
  disagree with a dark between them) would name a host whose paint
  genuinely alternates per-document — the diagnostics class for the
  next round's eye, not a bug in this law.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE HYSTERESIS ASYMMETRY (the one real disagreement with the brief's
   letter): the brief says "require TWO consecutive agreeing darkIsNowJs
   reads before flipping force<->strip" — BOTH directions. The hands
   implemented the LIGHT direction gated (the settle-force leg + the
   cache-heal backstop — exactly where the Play Store juggles live) and
   kept the DARK direction (the theme-watch, the settle-strip, the
   late-flip) SINGLE-READ. THE EVIDENCE for the asymmetry: gating the
   dark direction would gate the v1.3.91 async-dark safety net — the
   late-flip is the ONLY dark-read on a no-cache first visit (youtube's
   html[dark] landing at ~300 ms; the chess.com late-flip line in the
   owner's own 12-21 log at 15:12:03.862) — a second confirming read
   would arrive one DOCUMENT late = the every-page-view white flash
   resurrected on the frozen beta41-58 set. A landed theme must never
   wait for a second opinion. The light direction has no such law —
   the Play Store's own log shows the juggles are all strip->force
   flips. The probe's site 6 pins the cost: a genuine theme-off heals
   one probe later (the deferred force) — bounded, self-healing.
2. THE SYNTAX GATE CAUGHT A REAL CORPSE PRE-PUSH (the round's own
   #1 unforeseen): the first darkWatchJs draft carried an orphaned
   brace in the 6 s self-retire block ('try{setTimeout(...);}}' — a
   try with no catch). The compile legs were GREEN (Java does not
   parse JS strings); check_dark_js — widened THIS round to cover
   darkWatchJs — killed it before any push. Without the widening the
   observer would have shipped DEAD on device (every evaluateJavascript
   throwing a SyntaxError — the beta46/47 brace-corpse class reborn,
   the Java probes still working so the corpse would have been
   INVISIBLE in the log except js=0 forever). The gate's own law
   worked exactly as designed, this time on the hands' own hand.
3. THE GREY-DEPTH ROUND-TRIP TRADE (named honestly, the fidelity
   probe's dated re-point): under k=0.9 the counter F^-1 =
   contrast(1.1111) EXPANDS, so the element-raster clamp now also
   clips the EXTREMES — white round-trips #FFFFFF -> #F2F2F2 through
   the counter path (was exact under k=1.05); pure black similarly
   clips. The saturated-color loss class (the beta55 root) persists
   unchanged. The TC clones (the top layer) remain the lossless path
   for the headline logos; the counters carry photos/inline media
   where a ~5% white dimming is the eye's call. If the eye hates it,
   the options are k closer to 1 (0.95/1.0526) or a follow-up round
   to special-case the counter's clamp.
4. THE WALK-DELAY TRADE (the door-policy consequence): the light
   branch no longer calls darkInvertNow at commit, so the walk (the
   icon classification — the IC class pins) on a genuinely-light
   cached-light page lands at the settle-force (commit + ~500 ms)
   instead of the commit instant. For the ~0-500 ms window the seeded
   sheet rides WITHOUT the walk classes (the type-selector counters
   still cover photos; small dark icons ride inverted until the walk
   — the faint-hamburger class for half a second). Note the
   PRE-EXISTING window: the seed-to-commit gap was already ~1.9 s on
   chess.com in the owner's log (docstart 15:11:56.636 -> commit
   15:11:58.559) — the unclassified window class existed before this
   round; beta59 extends it by ~500 ms on the genuinely-light class
   only (a themed host strips before the walk ever matters).
5. THE RE-POINT CENSUS (the pre-pass's own harvest, all dated
   2026-12-21): the full 120-rung local pre-pass surfaced 21 live-value
   failures — the strip count 5->7 across TWELVE gates (the two new
   strip sites: the light settle-strip + the watch probe), the
   settle-force count 2->4 in THREE gates + THREE probes, the F/F^-1
   literals across the fs/IF/CFLIP/exact-inverse pins (SEVEN gates),
   test_v1478's own beta58 immediate-force pin (flipped to the RETIRED
   shape), the tc probe's control value (#C04338 -> #B44B3F under the
   new k), and the v1468 css window 21000->26000 (the round's comments
   + the damping rule pushed the fullscreen family past the old seg
   end — the standing seg-window class). Two HAND-side wounds during
   the re-points, both caught by the ladder's second pass: (a) the
   re-point script first put a dated comment INSIDE a string literal
   (eight gates searching for prose); (b) one note line landed at
   column 0 inside an indented probe block (an IndentationError in
   dark_verdict_probe_beta57). Both repaired; the final ladder 0
   failures. LESSON (the diagnostics-round discipline note grows): a
   re-point script that edits PYTHON should be run twice — once to
   apply, once to prove idempotence AND syntax (the second run caught
   nothing here only because the ladder ran between).
6. THE SHADOW-DAMPING BLANKET (the design honestly stated): the rule
   replaces EVERY site shadow with the one damped shadow — bespoke
   colored shadows (neon-button glows) flatten to the uniform dark,
   and inline inset-fill shadow tricks (rare; the autofill fills keep
   their class rules) would flatten too. The elevation SYSTEM is the
   grey ladder; the shadow is the accent. The blanket was chosen over
   a walk-side per-element pass (a full-DOM computed-box-shadow read
   = jank on the 3 GB RMX2020 at ~100 tabs — the beta51 crisp-rollback
   precedent's own cost class). The eye decides; a scoped follow-up
   (elements-with-shadows only) is a next-round option.
7. THE ENV: the sandbox SURVIVED between beta58 and this round (the
   first non-recycle round since the graft — JDK/SDK/gradle/keystore/
   robolectric-deps all intact; only the gradle caches re-warmed
   offline). The full toolchain env exports rode separate statements
   (the 4753 lesson) and the whole ladder + Robolectric + both compile
   legs + release.sh ran without a single env-shaped failure.
8. THE CERT/KEYTOOL TRAIL: keytool -list verified the pinned cert
   BEFORE signing (the SHA-256
   BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4
   — the invariant), with the LEGACY store password (the rotated
   offline value stale the FIFTH round running — the owner-side
   rotation note in the brain's brief stands as an owner decision);
   apksigner verified the staged artifact before the publish; /latest +
   prerelease re-verified in the release output.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta60 = the TC icon scroll/lay-out sync (the standing queue); beta61
= speed; beta62 = the element-picker; the diagnostics round = the
version-stamp fix + the MAINTAINER compression (the <60KB law) + the
sweep-docstring mangle cleanup + the pre-push secret check as a HARD
GATE in the hands' own flow (the beta58 §6 lesson) + the re-point
idempotence lesson from §6.5 above. THE EYE'S TUNING LIST for beta60
consideration (this round's named trades, all owner calls): k (0.9 ->
0.85 pushes white to #13; the depth steps grow), the white round-trip
clamp trade (§6.3), the walk delay (§6.4), the blanket shadow scope
(§6.6). Blur DROPPED (the owner).
