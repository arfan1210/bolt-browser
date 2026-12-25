# HANDBACK.md — v1.4.37-beta78 (the brain's review channel)

THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY PROBE round (the brain's
beta78 brief at MAINTAINER 5b9ecbb — the SEVENTH BRAIN SELF-CORRECTION:
the beta76 ADNET_HOSTS curated set over-blocked CONTENT). The owner's
beta77 field log: scores 16.47 / 14.67 / 22.16 + "THE ADBLOCK THIS TIME
CUT WEBSITE CONTENT. The stories in cricinfo did not load at all with
adblock on" (the log's own anchor: 'ux tail host=cricinfo.com
top=hscicdn.com:sub:allowed x15;usestoryteller.com:sub:blocked x2') +
the double progress bar (the cricinfo DOUBLE BAR IS THE CONTENT-CUT
RETRY: load #1 src=link then load #2 src=tap — the stories were
missing). THE LOOP LAW governed the whole round: plan -> produce from
the live tree + MAINTAINER + HANDBACK + the field log + the prompt ->
review -> re-review -> 3 consecutive clean reviews before the push and
the publish; the round's catches ride section 6.

## (1) VERSION / IDs

- versionCode 225 / "1.4.37-beta78", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='225' versionName='1.4.37-beta78').
- APK 2,697,720 B (the 3,000,000 B law), md5
  bced71a7de7911810e1aaef897ef01fc — matched across the built APK, the
  staged download/ copy, BOTH repos' published assets AND the anonymous
  download-back (the pipeline's own verify + this hands' independent
  re-download).
- SOURCE release id 497387049, RELEASES release id 497387296 —
  prerelease=true on BOTH (the pipeline's own PATCH legs), asset name
  Bolt-v1.4.37-beta78.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (verified authenticated post-publish);
  main UNMOVED (the owner's 3db4439 at the tip).
- THE TAG v1.4.37-beta78 at 586aef7bf2 = THE WIP P2B HEAD EXACTLY
  (code-tree-identical; the beta71 doc-rider law held — the tagged tree
  IS the P2b tree), pushed BEFORE the release creation (the stage
  stamps: gates smoke build tag stage pubsrc pubrel — the tag leg
  precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST from the staged copy — the LEGACY store
  password opened the store the TWENTY-FOURTH straight round; the
  rotated offline file value stays STALE; the CERT fingerprint is the
  invariant; apksigner-verified on the built APK AND the anonymous
  download-back).
- The chain: fa2fb20e (CHANGELOG FIRST) + 00f2d8c1 (P1 the code, the
  compile leg GREEN before the push: BUILD SUCCESSFUL, APK 2,697,720 B,
  cert-verified, vc225/1.4.37-beta78 read from inside the built APK) +
  efc53dae (P2 the infra) + 586aef7b (P2b the ladder's own catch: the
  test_v1495 call-site re-point + the transcripts) + this handback
  commit — all pushed via the git-data API
  (blob->tree->commit->update ref, force=false; the recipe rode back
  into the tree as scripts/gitdata_push.py).
- The FULL 170-rung ladder ALL GREEN (rung #170 = test_v1499, counted
  from the run_gates extraction — 169 live before; the sliced run + the
  single tally: 170 PASS, 0 FAIL; the transcript
  scripts/v1437b37/ladder_170.txt) + the Robolectric suite 98/0/3
  (scripts/v1437b37/robolectric.txt WITH the XML counts line — the
  baseline held exactly, the round added NO Robolectric test: the
  revert is probe-instrumented) + release.sh exit 0 through ALL SEVEN
  stages (the pre-stamped gates+smoke fast path — both already green
  this session on this tree).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The brief's ground truth (traced in the live code BEFORE any edit): the
beta76 T2 machine was exactly as the brief read it — FilterEngine's
curated ADNET_HOSTS set (usestoryteller/zergnet/plista/nativo/engageya)
+ the isAdNetworkHost classifier, the engine's last-resort leg after
every allow, the interceptor's consult gate BEFORE the DOCUMENT
early-return, and the load-event grace flip (uxGraceOpen/uxGraceNote +
Tab.uxGraceNoted + UX_LOAD_GRACE_MS). NO correction to the brief's
diagnosis — the seventh self-correction stands. The owner's own words
decide: usestoryteller.com IS the cricinfo stories widget ("the stories
in cricinfo did not load at all with adblock on"); the beta76 'cricinfo
beats Via' win was ARTIFICIAL (the stories did not load, so the page
finished faster); the b64 site-break probe FAILED (it checked 'the main
content loads' but the stories ARE the main content for the owner).

THE HANDS' EXTENSION (a named judgment beyond the brief's letter, in
its spirit): the brief said "REMOVE the ADNET_HOSTS set and its
isAdNetworkHost consult leg" — the classifier's THIRD consult leg (the
grace flip) plus its machinery (uxGraceOpen/uxGraceNote/Tab.uxGraceNoted/
UX_LOAD_GRACE_MS) would have been DEAD CODE with the set gone (the
method's removal is also the only compilable shape). The beta76
handback's own dormant-analysis had already named the grace "no
residual yield" (the always-on gate answered every consult the grace
could ever see). The whole machine RETIRED WHOLE; every removal site
carries its dated tombstone naming the CONTENT-INTEGRITY LAW.

THE HONEST FIXTURE FIND (the round's own, on the record): the in-repo
peterlowe.txt (a Fast-preset light list) carries HOST-ROOT rules for
engageya.com^ / plista.com^ / taboola / outbrain / mgid / revcontent
but NOT usestoryteller / zergnet / nativo — after the revert the
STANDARD LISTS' OWN VERDICTS STAND: plista/engageya stay blocked BY THE
LISTS' choice (the revert removed BOLT's over-block, never the lists'
own coverage), and the cricinfo stories widget host (usestoryteller)
carries no rule anywhere in the Fast set -> ALLOWED -> the stories
load. The deciding case is the widget the owner reads.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live files)

### FilterEngine — THE ADNET SECTION RETIRED (the tombstone carries the law)

```java
    // ------------------------------------------------------------------ adnet

    // v1.4.37-beta78 (T1) — THE AD-NETWORK HOST SET IS RETIRED (the beta76
    // ADNET_HOSTS + isAdNetworkHost + every consult leg reverted): the set
    // over-blocked CONTENT — usestoryteller.com IS the cricinfo stories
    // widget the owner reads ("the stories in cricinfo did not load at all
    // with adblock on"); zergnet/plista/engageya are the same
    // content-recommendation class and nativo is native-ad/content-shaped —
    // blocking them cut the page's own content widgets (the b64
    // site-break lesson repeated). THE CONTENT-INTEGRITY LAW: the standard
    // EasyList/EasyPrivacy block the unambiguous ad/tracker hosts; a
    // CONTENT widget is NEVER blocked — instant_load_probe_beta78 gates
    // every future ad-network addition (an addition that cuts a content
    // widget fails the probe and dies).
```

### FilterEngine — THE ENGINE LEG RETIRED (the engine's whole answer is the lists' verdict again)

```java
        // v1.4.37-beta78 (T1) — THE ADNET REVERT: the beta76 engine leg is
        // RETIRED with the curated set (the over-block cut CONTENT —
        // usestoryteller.com IS cricinfo's stories widget, and the beta76
        // 'cricinfo beats Via' win was ARTIFICIAL because the stories did
        // not load — the b64 lesson repeated, the SEVENTH brain
        // self-correction). The standard lists' own verdict is the
        // engine's whole answer again.
        return matchBucket(block, u, reqHost, pageHost, type, third);
```

### BrowserActivity — THE CONSULT GATE RETIRED (the escapes above stay whole)

```java
                // v1.4.37-beta78 (T1) — THE ADNET CONSULT GATE IS RETIRED
                // (the beta76 over-block): the curated host-root set cut
                // CONTENT — usestoryteller.com IS the cricinfo stories
                // widget ("the stories in cricinfo did not load at all
                // with adblock on"), and the beta76 'cricinfo beats Via'
                // win was ARTIFICIAL (the stories did not load, so the
                // page finished faster — the b64 site-break lesson
                // repeated). The standard lists' own verdict rides below
                // alone; the escapes above stay whole (adblock off /
                // per-site noAds / site disabled). THE CONTENT-INTEGRITY
                // LAW: a content widget is NEVER blocked —
                // instant_load_probe_beta78 gates every future ad-network
                // addition.
```

### BrowserActivity — THE ESCAPES (byte-identical, immediately above the tombstone)

```java
                if (prefs.siteAdblock(pageHost) == 1) { /* site forces blocking */ }
                else if (!prefs.adblockEnabled()) { devAllow(request); noteNetTally(view, false, Fx.baseDomain(u.getHost()), request.isForMainFrame()); return null; }
                else if (prefs.siteBool(pageHost, "noAds", false)) { devAllow(request); noteNetTally(view, false, Fx.baseDomain(u.getHost()), request.isForMainFrame()); return null; } // allowlisted
                else if (prefs.siteAdblock(pageHost) == 0) { devAllow(request); noteNetTally(view, false, Fx.baseDomain(u.getHost()), request.isForMainFrame()); return null; }         // site disabled
```

### BrowserActivity — THE GRACE FLIP RETIRED (the loadslow MEASURE stays)

```java
                // v1.4.37-beta78 (T1) — the beta76 load-event GRACE flip is
                // RETIRED with the ADNET revert: its classifier WAS the
                // over-blocked set, and the beta76 handback's own
                // dormant-analysis had already named it "no residual
                // yield" (the always-on gate answered every consult the
                // grace could ever see). The 'ux loadslow' MEASURE below
                // the surface stays — the honest instrument that names any
                // REAL hanger; only its block half died with the
                // over-block.
```

### BrowserActivity — THE GRACE WINDOW CONSTANT (only the hang threshold remains)

```java
    // the hang threshold (a single load-time resource slower than this is
    // a load-event WAITER — the hanging= field names it; the Dhakatribune
    // 20 s class, a 3 s+ single resource on a still-loading page is a
    // hanger for this field's purpose). v1.4.37-beta78 (T1): the grace
    // window (UX_LOAD_GRACE_MS + uxGraceOpen/uxGraceNote + Tab.uxGraceNoted)
    // is RETIRED with the ADNET revert — the grace leg's classifier WAS
    // the over-blocked set itself.
    private static final long UX_HANG_MS = 3000L;
```

### Tab — THE NOTED-SET FIELD GONE (the ring above stays, the field below is the media flag)

```java
    public final java.util.ArrayDeque<String> netTailRing =
            new java.util.ArrayDeque<>();

    /** runtime-only: this tab's page last reported media PLAYING. Per-tab truth —
     *  the activity aggregates across tabs; the old single global flag took the
     *  LAST report from ANY tab, so with 2+ tabs it flickered false every second
```

### strings.xml — THE ABOUT ENTRY AT [0]

```xml
        <item>1.4.37-beta78|Ad blocking was too aggressive last time: it cut real content. The related-stories sections on cricinfo (and the same class of story and recommendation widgets elsewhere) did not load at all with blocking on, which also made those pages look like they loaded twice while you waited on content that was never coming. Those content widgets are no longer force-blocked: the standard filter lists still block plain ads and trackers, but story and recommendation widgets now load with blocking on. A new content-integrity check now guards every future block-list addition so a page\'s actual content is never cut again. The honest trade: pages that carry those widgets may take a little longer to finish, because their content actually loads now. Please report how it looks.</item>
        <item>1.4.37-beta77|Tapping a Google search result used to load through Google\'s redirect and then the site\'s own www-to-m hop (YouTube was the visible case), so the progress bar ran twice and the page felt like it loaded twice — the real page only loaded at the end. Result links now skip the redirect and go straight to the final mobile address in one load, one progress bar. The bar itself also never jumps backwards anymore mid-chain: any remaining server redirect keeps the bar progressing forward instead of restarting it. Missed taps now also report whether the finger\'s release ever reached the page and how long the page took to react to it, so the remaining tap issue can be pinpointed. Please report how it looks.</item>
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta78.py — RED exit-1-by-design on the
pristine beta77 worktree (the tag v1.4.37-beta77 via `git worktree
add`): **8 failures** (the extraction NAMES the six over-blocked
members: ['engageya.com', 'nativo.com', 'nativo.net', 'plista.com',
'usestoryteller.com', 'zergnet.com'] — the honest RED driver reads the
REAL tree bytes; the set present, the classifier present, the consult
gate present, the grace machinery present, the version pins 224/beta77,
no wiring; the count from the transcript, never prose). The transcript
rides scripts/v1437b37/red_instant_load_probe.txt (the tail: the
failure list + `exit=1`; exit-1 landed: True).

GREEN on this tree (ALL GREEN): the revert static pins (no set, no
classifier, no contains call; the tombstones; the call-site absence —
the tombstone comments name the retirement, the code shapes are gone) +
THE EXTRACTION (the tree carries NO host-root set) + THE
CONTENT-INTEGRITY TRUTH TABLE (the deciding class: usestoryteller.com +
its subdomain + zergnet + nativo — beta77 world BLOCKED / beta78 world
ALLOWED; THE HONEST SPLIT: plista + engageya stay blocked BY THE LISTS'
own host-root rules in the REAL peterlowe bytes) + THE CONTENT-CDN LAW
(alicdn/githubassets/hscicdn/gstatic never blocked in EITHER era) +
THE REAL FIXTURE LEG (doubleclick.net + googlesyndication.com untouched
in the standard bytes) + THE CRICINFO PAGE SIM (the beta77 world = the
widget legs blocked -> the stories DO NOT RENDER -> the owner retries
-> the double bar; the beta78 world = the stories RENDER -> one bar, no
retry) + THE GATE-KEEPER LAW (a content widget is NEVER blocked — any
future ad-network addition that puts a content-rec host back fails this
probe and dies).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE CONTENT READ (field ask #1): cricinfo with adblock ON — the
  STORIES LOAD. The 'ux tail host=cricinfo.com' line reads
  usestoryteller.com:sub:ALLOWED (x2+, NEVER :blocked) beside the
  hscicdn content rows; the eye confirms the related-stories section
  renders. THE HONEST TRADE: the cricinfo stopwatch will sit between
  the beta76 artificial 13.45 (stories cut) and the beta77 22.16 (the
  content-cut retry) — the stories load, no retry.
- THE DOUBLE-BAR READ (field ask #2): cricinfo shows ONE load bar (the
  content-cut retry is gone — the stories open on the first tap); the
  YT class stays beta77-fixed ('mobile rewrite
  host=www.youtube.com->m.youtube.com' + ONE youtube load).
- THE STANDARD-BLOCKING READ: plain ads/trackers still blocked
  (doubleclick/googlesyndication ride the standard lists' own
  host-root rules); 'adprobe blocked=2/2 preset=<tier>' unchanged.
- THE FROZEN SET READS UNCHANGED: 'dark e2 host= engine=algdark' per
  nav, the ux loadslow line (hanging= names any REAL hanger — the
  measure stayed, only its grace classifier died), the watchdog bar
  lines, 'touch synth' on a missed tap, fpsAvg>=55.
- THE NEXT FIELD ASK (the still-open item): "tap registering still
  feels like an issue" — the beta77 synth probe's data ('touch synth
  arrived= up= downToPointer=') names the class first; NO blind fix
  rode this round.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE GRACE-MACHINERY EXTENSION (the hands' judgment beyond the
   brief's letter, argued from the code)**: the brief named "the set
   and its consult leg"; the classifier's THIRD leg (the grace flip)
   + its machinery would have been dead code AND uncompilable-with —
   the whole machine retired, each site with its dated tombstone. The
   loadslow MEASURE stays (the frozen set's "load-time slowest").
2. **THE HONEST FIXTURE FIND (the round's own, correcting the
   narrative)**: the brief said "The standard EasyList/EasyPrivacy
   block the unambiguous ad/tracker hosts" — TRUE — but the in-repo
   fixture shows the standard set ALSO carries host-root rules for
   plista/engageya/taboola/outbrain/mgid/revcontent (the beta76
   evidence-check missed peterlowe's coverage). The probe names the
   split per host; the cricinfo widget host (usestoryteller) is the
   deciding case and it is CLEAN.
3. **THE PROBE'S OWN VACUOUS-EXTRACTION CATCH (the loop's pass-1
   find, fixed before trust)**: the first extraction regex used
   `.*?` without re.S — it could not cross the member list's
   newlines, so the "no set rides the engine" pin was VACUOUS on the
   RED tree (the exact probe-own-bug class the beta76/77 rounds paid
   for). Fixed to `([\s\S]*?)` — the RED then NAMED the six
   members. Second catch: the BA absence pins tripped on the
   tombstone comments' own mentions — re-pinned to the code-shaped
   forms (the call sites, the assignment, the def) that only live
   code can match.
4. **THE HEREDOC PYTHON-ESCAPE COLLAPSE (the standing class, the
   FOURTH occurrence)**: the repin pairs authored through a bash
   heredoc lost one escape layer — the `rd=\"` and `\n` sequences in
   the old-text pairs collapsed to plain quotes/newlines, so the two
   big re-point pairs never matched the gate files' bytes (the
   F-run pair + test_v1498's frozen pin DID land; the evidence: the
   pair-presence test). The byte-exact repair rode
   scripts/fix_repin_pairs.py (the file-based script — the standing
   law, named each time, still binding).
5. **THE LADDER'S OWN CATCH (the drift the ladder named)**:
   test_v1495's noteNetTally call-site count pin read 8 — the revert
   retired two of the beta76-added call sites (the consult gate's
   tally + the grace's noted-host line); re-pointed 8 -> 6 with the
   dated note (the beta76 note chain preserved in the comment). The
   P2b commit carries it.
6. **THE SECOND LADDER-NAMED CATCH (the honest-limit phrase)**:
   test_v1497's "cancellation for null-returning interceptor
   consults" pin rode the grace-flip comment (retired); the live copy
   rides the loadslow measure's own javadoc — the pin re-anchored on
   "completion callback exists for null-returning" with the dated
   note (the sweep's pair).
7. **THE E2BIG CORPSE (new, the tool class)**: the first API push
   died with `Argument list too long: 'curl'` — a large blob's JSON
   body as one argv element exceeds this sandbox's exec limit; the
   fix rides the body through a temp file (`curl -d @file`) in
   scripts/gitdata_push.py.
8. **THE BUNDLE-REF CORPSE (the standing anti-recycle law paid
   again)**: the first p1 bundle was cut from the LOCAL wip ref
   (5b9ecbb — three commits behind the API-pushed remote); re-cut
   from origin/wip/v1437 after the fetch. The local tree also needed
   the standing `git reset --hard origin/wip/v1437` sync before
   release.sh (the dirty-tree ERROR the pipeline itself caught).
9. **THE STAGE-STAMP FAST PATH (the standing law used as designed)**:
   release.sh ran over the pre-stamped gates+smoke (both already
   green THIS session on THIS tree — the full 170-rung ladder + the
   Robolectric suite ran separately with their own transcripts).
10. **THE SWEEP'S IDEMPOTENCE PROVEN THREE WAYS**: 149 files on the
    first run, 0 on the second, 1 (test_v1497) after the pair fix,
    0 on the final re-run — the idempotence guard held through the
    escape repair.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta79 (the brain's call, the field read decides): the content-safe
  speed levers (the preconnect widening — the gstatic-class CDN tails
  are preconnect candidates, never blocked; the redirect
  consolidation is beta77-done) + the tap fix from the synth-probe
  data (the 'touch synth arrived= up= downToPointer=' classes) + THE
  BATCH-SELECTION UX (the owner's standing ask) + the element picker
  + the diagnostics round (the version-stamp chain + the
  sweep-docstring cleanup + the chain-debt doubles + the dual-python
  deps + the /latest-retry candidate).
- THE FUTURE-ADDITION GATE IS LIVE: any future ad-network addition
  MUST pass instant_load_probe_beta78 first (a content widget is
  NEVER blocked) — the probe is the b64 guard, fixed, standing.
- The rewrite set's widening (facebook/twitter classes) — ONLY from
  field evidence (the widen-never-blind law; the
  parameterize-on-the-first-widening note stands).
- THE E2-era watch items (carried): the wrong-verdict heal on a fresh
  host; the beta74 repair's double-click residue class.
