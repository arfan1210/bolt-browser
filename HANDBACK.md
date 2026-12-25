# HANDBACK.md — v1.4.37-beta77 (the brain's review channel)

THE MONOTONIC REDIRECT-BAR FIX + THE TAP UP-ARRIVAL PROBE + THE
REDIRECT-CHAIN COLLAPSE ROUND (the brain's TWO beta77 briefs — the
user prompt's monotonic-bar brief at MAINTAINER 4cebc1a + the repo-head
redirect-chain-collapse brief at 6a6436bd; the union the hands shipped
after reconciling both against the live code — the reconciliation is
section 6's central entry. The owner's beta76 field log: scores 12.33 /
13.91 / 13.45 IMPROVED — the beta76 ad-network coverage WORKED
(hanging=none everywhere, cricinfo 13.45 BEATS Via 14.17); the two
remaining complaints: (1) "the second reloads give the illusion that
bolt is not loading as fast — it is really just loading fully during
the SECOND progression of the top progress bar" — the google-result
tap rode google /url?q= -> www.youtube.com -> m.youtube.com: THREE
documents, a bar run per hop, and the beta75 consolidation gated the
bar VISIBILITY on a hop but NOT the WIDTH — onPageStarted reset
vProgress to 20dp on the www->m hop and the bar re-progressed; (2)
"tap registering still feels like an issue" — the beta76 input probe
names arrived=1 pon=0 + a 1052 ms late nav: the tap REGISTERED, the
delay was the CHAIN resolving, not a dropped touch.) THE LOOP LAW
governed the whole round: plan -> produce from the live tree +
MAINTAINER + HANDBACK + the field log + the prompt -> review ->
re-review -> 3 consecutive clean reviews (passes #2, #3, #4 — pass #1
found and fixed the preconnect-origin catch) before the push and the
publish; the round's catches ride section 6.

## (1) VERSION / IDs

- versionCode 224 / "1.4.37-beta77", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='224' versionName='1.4.37-beta77').
- APK 2,696,916 B (the 3,000,000 B law), md5 8afdefb3bf195c29cfeaf0821b205c2a
  — matched across the built APK, the staged download/ copy, BOTH
  repos' published assets AND the anonymous download-back (the
  pipeline's own download-back verify + this hands' independent
  re-download).
- SOURCE release id 497242171, RELEASES release id 497242294 —
  prerelease=true on BOTH, asset name Bolt-v1.4.37-beta77.apk (23
  chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (verified authenticated post-publish);
  main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta77 pushed BEFORE the release creation (the stage
  stamps: gates smoke build tag stage pubsrc pubrel — the tag leg
  precedes pubsrc/pubrel), riding the commit whose tree
  d33da71ad5b0b6767cbf9a61bd87fd79eade4aec is IDENTICAL to the
  remote wip P2 head 5f9f416b's tree (code-tree-identical — the beta76
  law).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST from the upload copy — the LEGACY store
  password opened the store the TWENTY-THIRD straight round; the
  rotated offline file value stays STALE; the CERT fingerprint is the
  invariant; apksigner-verified on the built APK AND the anonymous
  download-back).
- The chain: 7a5d3808 (CHANGELOG FIRST) + 0b2cc2ea (P1 the code, the
  compile leg GREEN before the push) + 5f9f416b (P2 the infra: rung
  #169 + the probe + the sweep + the dated re-points + the wiring + the
  transcripts) + this handback commit — all pushed via the git-data API
  (blob->tree->commit->update ref, force=false) onto the live head
  6a6436bd; the remote P2 tree verified byte-identical to the local
  build tree.
- The FULL 169-rung ladder ALL GREEN (rung #169 = test_v1498, counted
  from the run_gates extraction — 168 live before; the sliced run + the
  latest-per-gate tally; the transcript scripts/v1437b36/ladder_169.txt)
  + the Robolectric suite 98/0/3 (scripts/v1437b36/robolectric.txt WITH
  the test-results XML counts line — the baseline held, the round added
  NO Robolectric test: the fixes are probe-instrumented) + release.sh
  exit 0 through ALL SEVEN stages (the first invocation died in-gates on
  the env-class PATH mangling — section 6f; the clean-env re-run ran
  end-to-end: gates smoke build tag stage pubsrc pubrel).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (traced in the live code BEFORE any edit): the beta75
consolidation block reads `if (!(t != null && t.uxBarHop &&
barVisualHidden())) { vProgress...width = Fx.dp(...,20); ... }` — on
the www->m hop (uxBarHop=true, family=youtube.com, no user DOWN) with
the bar STILL SHOWING (the redirect outran the www usable),
barVisualHidden()=false -> the gate is TRUE -> the block RAN and reset
the width to 20dp; onProgressChanged then followed the m document's
newProgress from ~10 — the bar JUMPED BACK and re-progressed (the
owner's second progression, named at the source). The fix gates the
width reset (and the Volt spark floor) by !uxBarHop and clamps the
progress ticks to max(current, new) while uxBarHop; the GONE->VISIBLE
gate stays byte-identical (a hop whose bar completed stays hidden).

T3's ground truth (the UA investigation, verified against the live
code): uaIndex() defaults to 0 ("Default (mobile)" — the ua_names
array's first entry) -> applyUaFor falls to PasskeyCompat.chromeUa() =
"Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 ...
Mobile Safari/537.36" — the MOBILE Chrome UA. The per-site desktop
override (`siteBool(host, "desktop", false)`) only applies when the
OWNER set it. So Bolt ALREADY requests youtube with the mobile UA, and
the www->m hop is youtube's OWN server redirect FOR that UA — a UA
change cannot remove it. THE REFUTATION of the prompt's T3 hypothesis
("if a desktop UA triggers the redirect" — NO, the mobile UA does) is
on the record in the code comment + the rung + the CHANGELOG; the
parity Via ships is the CLIENT-SIDE mobile-URL handling (the rewrite),
which is what this round delivers: the same m document the chain ended
on, minus the two hops.

The chain-collapse mechanism (brief #2's anchor, verified): the google
SERP result link is a /url?q=<target> indirection; shouldOverrideUrlLoading
saw the /url link and fell through (return false — the WebView rode
the server's 302 chain: /url -> www.youtube.com -> m.youtube.com,
three docstarts, three bar runs, the 'late nav 1052 ms'). The collapse:
unwrap the /url indirection + rewrite the known desktop->mobile host at
the tap, then load the target ONCE (return true + view.loadUrl — the
same pattern the intent-fallback and the tracker-cleaner legs already
ride; a programmatic load never re-enters the callback, no loop).

T2's ground truth: the beta76 stamp already planted inputUpSeq (the
"release witness — a future round's read" — THIS round reads it); the
page-side counters carried __boltClickAt (the click's page-clock ms)
but NO pointer stamp — __boltPonAt now rides both pointerup and
touchend listeners (downToPointer's source).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1a — THE MONOTONIC START GATE (onPageStarted, inside the frozen beta75 block)

```java
            if (!(t != null && t.uxBarHop && barVisualHidden())) {
            // v1.4.37-beta77 (T1a) — THE MONOTONIC REDIRECT-BAR: the
            // width reset is now gated by !uxBarHop — a FRESH load floors
            // the strip at 20dp exactly as always; a redirect HOP of the
            // same logical nav (uxBarHop=true, the bar still showing —
            // the beta75 gate let this block run) KEEPS ITS CURRENT
            // WIDTH: the www->m chain progresses ONCE, never jumps back
            // to 20dp and re-progresses (the owner's "the second
            // reloads ... during the SECOND progression of the top
            // progress bar"). The beta75 GONE->VISIBLE gate above stays
            // byte-identical (a hop whose bar already completed stays
            // hidden); the Volt sparkline floors at 8 the same way only
            // on a fresh load (a hop keeps its level — the monotonic law
            // holds on both skins).
            if (t == null || !t.uxBarHop) {
                vProgress.getLayoutParams().width = Fx.dp(BrowserActivity.this, 20);
                vProgress.requestLayout();
            }
            vProgress.setVisibility(View.VISIBLE);
            // WIP 6 P2: the load-start stub — Volt hides the classic strip
            // and lights the sparkline at its 6dp floor instead
            if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {
                vProgress.setVisibility(View.GONE);
                if (t == null || !t.uxBarHop) setCapsuleProgress(8);
            }
            }
```

### T1b — THE MONOTONIC HOP WIDTH + THE VOLT FLOOR (onProgressChanged)

```java
                if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {
                    vProgress.setVisibility(View.GONE);
                    // v1.4.37-beta77 (T1b) — the sparkline's own monotonic
                    // hop floor: while uxBarHop the level never rolls back
                    // below its current value (the m doc's progress ticks
                    // continue from where the www doc left the spark — the
                    // one-progression law on the Volt skin too).
                    int pct = newProgress;
                    if (bt != null && bt.uxBarHop) {
                        int fl = capsuleFloorPct();
                        if (pct < fl) pct = fl;
                    }
                    setCapsuleProgress(pct);
                }
                int w = (int) (flRoot.getWidth() * newProgress / 100f);
                int want = Math.max(Fx.dp(BrowserActivity.this, 6), w);
                // v1.4.37-beta77 (T1b) — THE MONOTONIC HOP WIDTH: while
                // uxBarHop the strip NEVER shrinks below its current width
                // (the m doc's progress ticks continue from the width the
                // www doc left — width=max(current, newProgress-width);
                // a fresh load keeps the exact old math — zero regression
                // outside the hop class).
                if (bt != null && bt.uxBarHop) {
                    int cur = vProgress.getLayoutParams().width;
                    if (want < cur) want = cur;
                }
                if (vProgress.getLayoutParams().width != want) {
                    vProgress.getLayoutParams().width = want;
                    vProgress.requestLayout();
                }
```

### T1b — THE VOLT SPARK'S OWN FLOOR

```java
    /** v1.4.37-beta77 (T1b) — the Volt sparkline's MONOTONIC HOP FLOOR:
     *  the spark's current width read back as its level percent (the same
     *  base derivation setCapsuleProgress itself uses), so a redirect
     *  hop's progress ticks clamp to max(current, new) — the spark never
     *  rolls back mid-chain. 0 when unreadable (a hidden/unmeasured spark
     *  clamps to nothing — the fresh-load math stays exact). */
    private int capsuleFloorPct() {
        try {
            if (vSpark == null) return 0;
            int cur = vSpark.getLayoutParams().width;
            if (cur <= Fx.dp(this, 6)) return 0;
            int base = urlCapsule != null && urlCapsule.getWidth() > 0
                    ? urlCapsule.getWidth() : flRoot.getWidth() - Fx.dp(this, 96);
            if (base <= 0) return 0;
            return (int) (cur * 100f / base);
        } catch (Throwable th) {
            return 0;
        }
    }
```

### T2 — THE UP BASELINE + THE SYNTH LINE (touchDropNoteDown / touchDropCheck)

```java
            // v1.4.37-beta77 (T2) — the UP baseline rides beside the DOWN
            // one (the release witness: the check's up= bit reads it —
            // the UP that never reaches the WebView names the release-
            // consumed class against the renderer-synth one).
            if (at.web instanceof BoltWeb) {
                try { tdropUpArr0 = ((BoltWeb) at.web).inputUpSeq; }
                catch (Throwable ignored) {}
            } else tdropUpArr0 = -1L;
```

```java
                    long up1 = -1L;
                    try { if (w instanceof BoltWeb) up1 = ((BoltWeb) w).inputUpSeq; }
                    catch (Throwable ignored) {}
                    int upBit = (tdropUpArr0 >= 0L && up1 > tdropUpArr0) ? 1 : 0;
                    long downToPointer = -1L;
                    if (ponN > tdropPon0 && ponAt > 0L && tdropPage0 > 0L
                            && ponAt >= tdropPage0) {
                        downToPointer = Math.max(0L, ponAt - tdropPage0);
                    }
                    // ... the drop line + the beta76 companion line stay
                    // byte-identical, then:
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "touch synth arrived=" + arrivedBit
                            + " up=" + upBit
                            + " downToPointer=" + downToPointer
                            + " downToClick=-1"
                            + " host=" + tdropHost);
```

### T2 — THE POINTER STAMP (MediaHook.clickCounterJs)

```java
        return "try{"
                + "window.__boltClickN=0;window.__boltClickAt=0;"
                + "window.__boltPon=0;window.__boltPonAt=0;"
                + "document.addEventListener('click',function(){"
                + "try{window.__boltClickN++;window.__boltClickAt=Date.now();}"
                + "catch(x){}},true);"
                + "document.addEventListener('pointerup',function(){"
                + "try{window.__boltPon++;window.__boltPonAt=Date.now();}"
                + "catch(x){}},true);"
                + "document.addEventListener('touchend',function(){"
                + "try{window.__boltPon++;window.__boltPonAt=Date.now();}"
                + "catch(x){}},true);"
                + "}catch(e){}";
```

### T3 — THE REDIRECTS CLASS (util/Redirects.java — the two public methods' cores)

```java
    public static String unwrapGoogle(String url) {
        try {
            if (url == null) return null;
            if (!(url.startsWith("http://") || url.startsWith("https://"))) return null;
            Uri u = Uri.parse(url);
            String host = u.getHost();
            if (host == null || host.isEmpty()) return null;
            // the google family by BASE domain (google.com, google.co.uk,
            // google.com.bd — every SERP regional host); googleusercontent
            // and googleapis never match ("google." prefix + the dot).
            String base = Fx.baseDomain(host);
            if (base == null || base.isEmpty() || !base.startsWith("google.")) return null;
            String path = u.getPath();
            if (path == null || !path.equals("/url")) return null;
            String target = u.getQueryParameter("q");
            if (target == null || target.isEmpty()) {
                target = u.getQueryParameter("url");
            }
            if (target == null || target.isEmpty()) return null;
            // THE OPEN-REDIRECT GUARD: only an absolute http(s) target ever
            // loads directly (a search string, a relative path, or any
            // other scheme stays wrapped — the WebView's own doors then
            // handle the server's honest redirect).
            if (!(target.startsWith("http://") || target.startsWith("https://"))) return null;
            Uri t = Uri.parse(target);
            String th = t.getHost();
            if (th == null || th.isEmpty()) return null;
            return target;
        } catch (Throwable th) {
            return null;
        }
    }

    public static String mobileRewrite(Context c, String url) {
        try {
            if (url == null) return null;
            if (!(url.startsWith("http://") || url.startsWith("https://"))) return null;
            Uri u = Uri.parse(url);
            String host = u.getHost();
            if (host == null || host.isEmpty()) return null;
            String to = null;
            if ("www.youtube.com".equals(host)) to = "m.youtube.com";
            if (to == null) return null;
            // THE DESKTOP-PREF GUARD: the per-site desktop toggle owns the
            // layout — a site set to desktop is never rewritten.
            try {
                if (c != null && Prefs.get(c).siteBool(host, "desktop", false)) {
                    return null;
                }
            } catch (Throwable ignored) {}
            return swapHost(url, host, to);
        } catch (Throwable th) {
            return null;
        }
    }
```

(the swapHost raw-authority law: the authority must equal the host
case-insensitively — a userinfo/port-carrying authority never swaps;
the path/query/fragment bytes stay untouched, no Uri re-encode.)

### T3 — THE TRANSFORM (shouldOverrideUrlLoading, after the otpauth doors)

```java
            String navUrl = url;
            try {
                String uw = com.bolt.browser.util.Redirects.unwrapGoogle(navUrl);
                if (uw != null) {
                    try {
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "redirect unwrap from=google q="
                                + com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(uw)));
                    } catch (Throwable ignored) {}
                    navUrl = uw;
                }
            } catch (Throwable ignored) {}
            try {
                String rw = com.bolt.browser.util.Redirects.mobileRewrite(
                        BrowserActivity.this, navUrl);
                if (rw != null) {
                    try {
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "mobile rewrite host=www.youtube.com->m.youtube.com");
                    } catch (Throwable ignored) {}
                    navUrl = rw;
                }
            } catch (Throwable ignored) {}
            // ... every door below reads navUrl (the REAL target): the
            // userscript door, the media-stop door, the adult door, the
            // non-web door, block3rd, the tracker cleaner, navTab.url,
            // the noJs/zoom application, the ux-nav LINK stamp, the
            // cosmetic/userscript doc-start arms — then:

            if (!navUrl.equals(url)) {
                view.loadUrl(navUrl);
                return true;
            }
            return false;
```

### T3 — THE PRECONNECT FOLLOWS THE REWRITE (specPreconnectSerp's loop)

```java
                            String origin = "https://" + h;
                            // v1.4.37-beta77 (T3) — THE PRECONNECT FOLLOWS
                            // THE REWRITE: the collapsed load opens the
                            // rewritten host (m.youtube.com for the
                            // rewritten set) — the warm must hit the SAME
                            // origin the tap will actually open (the TLS
                            // SNI differs between www and m; a www-warmed
                            // connection cannot serve the m load). The
                            // desktop-pref guard rides the same
                            // mobileRewrite, so a desktop-forced site warms
                            // its own www origin exactly as its load does.
                            try {
                                String rw = com.bolt.browser.util.Redirects
                                        .mobileRewrite(BrowserActivity.this, origin);
                                if (rw != null) origin = rw;
                            } catch (Throwable ignored) {}
                            if (!specPreconnected.add(origin)) continue;
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta77.py — RED exit-1-by-design on the
pristine beta76 worktree (the tag v1.4.37-beta76 = 8fc0e9f2 via `git
worktree add`): **12 failures** — no monotonic start gate, no max-clamp,
no Volt floor, no synth line/UP baseline, no __boltPonAt stamp, no
Redirects class, no navUrl transform, no diag lines, the version pins
223/beta76, no release.sh wiring (the GONE->VISIBLE gate legitimately
PASSES there — the beta75 gates live on the pristine tree; the count
from the transcript, never prose). The transcript rides
scripts/v1437b36/red_instant_load_probe.txt (the tail: the failure
list + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins + THE UNWRAP TRUTH
TABLE (the classic /url?q= and the sa=t&url= shapes unwrap; the
regional google hosts; googleusercontent/googleapis/duckduckgo NEVER;
the /search path never; the search-string and the ftp:// q targets
NEVER — the open-redirect guard; no q/url param -> the honest
fall-through) + THE REWRITE POLICY SIM (the curated hop; the
desktop-pref guard; the already-m host; the bare youtube.com and
facebook NOT in the set — the widen-never-blind law; the
port-carrying authority NEVER — the raw-authority law; the bare-host
authority still rewrites) + THE CHAIN-COLLAPSE SIM (the owner's own
serp link: the beta76 world = 3 docstarts; the beta77 world = ONE
direct load of the FINAL address — the Via parity) + THE MONOTONIC BAR
SIM (the beta76 model's width sequence [108,432,756,1080,20,108,...]
DROPS on the hop — the owner's second progression named at the
source; the beta77 model NEVER decreases; the fresh-load
zero-regression guard — the tick sequence identical in both eras; the
GONE->VISIBLE suppression stays) + THE SYNTH 2x2 (the three classes:
up=0 UP-never-arrived / up=1 downToPointer=-1 renderer-synth /
downToPointer=50 downToClick=-1 SPA-preventDefault) + THE STAMP RUN
(node, the REAL assembled counter JS over a mock document:
__boltClickAt + __boltPonAt stamp — clickN=1 clickAt=1000 pon=1
ponAt=1050) + node --check on the assembled JS (the standing beta48
syntax law).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE YT READ (field ask #1): a google-result tap now logs 'redirect
  unwrap from=google q=youtube.com' + 'mobile rewrite
  host=www.youtube.com->m.youtube.com' at the tap, ONE docstart for
  m.youtube.com (the cosmetic docstart swap GONE), ONE bar run for the
  tap, and the YT stopwatch should drop toward Via's (the www hop +
  the indirection round-trip eliminated; the gstatic tail = the page's
  own CDN, a preconnect candidate, never blocked). The bar on any
  residual server redirect: the width NEVER jumps back mid-chain.
- THE TAP READ (field ask #2): a missed tap now logs the synth line
  'touch synth arrived= up= downToPointer= downToClick=-1 host='
  beside the drop/companion lines: up=0 = the UP never reached the
  WebView (the release-consumed class — the fix's own site); up=1 +
  downToPointer=-1 = the renderer never synthesized the pointer (the
  renderer-synth class); downToPointer>=0 + downToClick=-1 = the page
  pointer landed but the click died in the page's own handler (the
  SPA preventDefault class). NO blind touch fix rode this round — the
  witness lines name the class; the fix rides beta78 from this data.
- THE HEAD-TO-HEAD (field ask #3): Dhakatribune + cricinfo should hold
  the beta76 wins (hanging=none, the adnet coverage; cricinfo stays
  ahead of Via); the preconnect hit line now reads the m host's warm
  (the preconnect follows the rewrite — the hit read stays honest).
- The frozen set reads unchanged: 'dark e2 host= engine=algdark' per
  nav, the ux tail/loadslow lines, 'adprobe blocked=2/2', fpsAvg>=55,
  the preconnect lines.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE TWO-BRIEF RECONCILIATION (the round's central judgment, named
   with evidence)**: the user prompt pinned the FIRST brain brief
   (4cebc1a — the monotonic bar + the UP probe + the YT UA parity) but
   the live repo head (6a6436bd) carried a SECOND, later brief built on
   a second field-log read (the redirect-chain collapse). The two are
   COMPLEMENTARY, not conflicting: brief #2's own T1c keeps "the
   beta75 redirect-bar consolidation as the belt for any residual
   server-side redirect" — the monotonic width work EXTENDS exactly
   that belt; brief #2's T2 (tap verification after the collapse) IS
   the UP-arrival probe's purpose. The union shipped: the monotonic
   bar (the prompt's headline) + the UP-arrival/synth probe (the
   prompt's T2) + the chain collapse (the prompt's T3 GOAL "one
   document, the www hop eliminated" via the evidence-correct
   mechanism). Reported to the brain: BOTH briefs are satisfied by one
   beta, as both numbered them.
2. **THE UA-PARITY HYPOTHESIS REFUTED (with live code, not prose)**:
   the prompt's T3 said "If a desktop UA triggers the www->m redirect,
   the mobile UA for youtube (Via parity) gets m directly". The live
   tree says the default UA is ALREADY the mobile chromeUa (uaIndex()
   -> 0 -> PasskeyCompat.chromeUa, "Linux; Android 10; K ... Mobile
   Safari") — the www->m hop is the server's redirect FOR that UA.
   The parity Via ships is client-side mobile-URL handling — the
   rewrite delivers it; NO UA change rode (a UA change could not have
   removed the hop). The refutation is pinned by the rung (the
   chromeUa line + uaIndex reads) and the code comment.
3. **THE /goto LEG NOT IMPLEMENTED (the honest scope cut)**: brief #2
   named a "/goto" google shape; NO evidence of that shape exists in
   the field log or the verifiable surface (the field-proven shapes
   are /url?q= and /url?sa=t&url=). Only the verifiable shapes ride;
   the belt (monotonic bar) covers any residual server redirect.
4. **THE PRECONNECT-ORIGIN CATCH (the loop's pass-1 find, fixed
   in-round)**: the SERP preconnect warms the link's target origin
   (www.youtube.com) while the collapsed load opens m.youtube.com — a
   DIFFERENT TLS origin; a www-warmed connection cannot serve the m
   load. The warm now follows the same mobileRewrite (the desktop-pref
   guard rides it too — a desktop-forced site warms its own www
   origin, exactly as its load does). Without this the collapse would
   have silently retired the beta75 preconnect win.
5. **THE LAYOUT CORPSE (the inherited-failure misdirection, diagnosed
   with the pristine tree)**: test_sitewipe + test_reloadgate FAILED on
   both the working AND the pristine beta76 tree — the gates read
   absolute paths under /home/z/my-project/bolt-browser, which held a
   STALE MAIN checkout (3db4439 — pre-re-point content). The standing
   layout (the wip tree AT /home/z/my-project/bolt-browser) restored;
   both gates green; the ladder's 2 "failures" were layout artifacts,
   never code regressions. The earlier rounds' handbacks' "absolute
   path" convention is a standing trap for any round that restores
   the tree elsewhere — the diagnostics-round candidate.
6. **THE FIRST release.sh INVOCATION'S ENV MANGLE (the environment
   class)**: one export statement set JAVA_HOME and PATH=$JAVA_HOME/...
   together — bash expanded $JAVA_HOME BEFORE the assignment landed,
   the JDK fell out of PATH, and the v1428 gate's javac probe died
   in-gates (nothing published; no stage stamps existed). The re-run
   with properly sequenced exports ran ALL SEVEN stages to exit 0.
   Lesson: sequence env exports; the recycle-set candidate for the
   diagnostics round (the release pre-flight could sanity-check javac
   before the gates).
7. **The probe's own false-GREEN/RED bugs (fixed BEFORE its results
   were trusted — the beta76 law again)**: (a) the console.log compose
   missing the `+` joiners; (b) the port-authority case — the mirror
   rewrote where the live swapHost law refuses (the raw-authority
   check added to the mirror); (c) the clickCounterJs extraction regex
   truncating at the first `;` INSIDE a string literal (the
   brace-delimited capture); (d) the stamp-run expectation pon=2 where
   the mock fires one pointerup (pon=1 — the honest expectation); (e)
   the zero-regression assertion checking the 20dp floor on the first
   TICK (the floor rides the START gate; the ticks compare
   era-to-era); (f) the GONE->VISIBLE count per-site (1+1, not 2-of-
   the-same). Each fix moved the RED count 13 -> 12; the transcript's
   count is the truth, never the prose.
8. **THE MULTIEDIT PARTIAL-APPLY CORPSE (the standing tool-behavior
   class, caught AGAIN)**: a three-edit MultiEdit reported no-replacement
   while the FIRST two edits HAD landed; the file state was verified
   after the failure and the third edit applied singly (the beta76
   handback's own standing lesson — verify after every reported edit
   failure).
9. **THE HEREDOC PYTHON-ESCAPE COLLAPSE (the standing class, the
   FOURTH occurrence)**: the repin-generation transform died in a
   heredoc (multiline strings + inner triple-quotes collapsed); the
   file-based script via the Write tool is the reliable path — named
   each time, still binding.
10. **THE seg-window DATED RE-POINTS (the standing method)**: the
    __boltPonAt stamp split MediaHook's init literal across two concat
    lines — test_v1494/95/96/97's click-counter pins re-anchored on
    the split form with the dated note; the v1437f sparkline pin
    re-anchored on setCapsuleProgress(pct) (the monotonic clamp). The
    ladder named both in-round; both fixed with the dated note at the
    rung.
11. **THE RED-COUNT drift named honestly**: the first RED transcript
    said 13 failures; after the probe's own bug fixes the final RED is
    12 (the GONE->VISIBLE assertion legitimately passes on the
    pristine tree — the beta75 gates live there). Every prose mention
    carries the 12 (the transcript's own count).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta78 (the brain's call, the field read decides): the tap FIX from
  the synth-probe data (up=0 = the release-consumed class dies at its
  own site; up=1+downToPointer=-1 = the renderer synth; the
  SPA-preventDefault class); THE BATCH-SELECTION UX (the owner's
  standing ask); the element picker; the diagnostics round (the
  absolute-path gate trap (6e/section-6 #5) + the local-main
  pre-flight + the release-env pre-flight (the javac sanity check) +
  the version-stamp chain + the chain-debt doubles + the
  /latest-retry candidate).
- The rewrite set's widening (facebook/twitter classes) — ONLY from
  field evidence of www->m hops actually ridden (the
  widen-never-blind law; the set's maintain point: the rewrite diag
  line hardcodes the youtube pair — parameterize on the first
  widening).
- The preconnect hit-read now rides the m origin: the field log's hit
  vs non-hit tap->commit deltas carry the proof (the beta75 win's
  claim still needs the log's own numbers).
- THE E2-era watch items (carried): the wrong-verdict heal on a fresh
  host; the beta74 repair's double-click residue class.
