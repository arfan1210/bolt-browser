# HANDBACK.md — v1.4.37-beta68 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta68 brief, MAINTAINER de3bbc7 —
THE REAL-IMPACT MEASUREMENT ROUND; the owner's 18:43 beta67 field log:
Via ~30 s, Bolt 55 s — "There is a chance you can only detect when I
tap for link to open but not how long it took the resulting link to
open and load up fully including the ads filter, dark mode
applied-removed-applied flashes etc. Update the log too to be able to
record these data to actually be able to measure the real user
impact."; vc215). THE LOOP LAW (the owner's standing directive,
MAINTAINER 9b5b3a4) governed the whole round: plan first (T1+T2,
produced from the live tree + MAINTAINER + the field log + the prompt),
then produce, then review cycles — the round's review cycles caught and
fixed (the paper trail, §6): the darkInvertNow/darkSheetWalkReassert
IDENTICAL-ANCHOR double-stamp (the two methods carry byte-identical
injection code; the first edit stamped the WRONG one — double-counting
the dedup confirm and leaving the force machine unstamped), the missing
uxSrc FIELD (the reset block read a field the Tab never declared — the
compile leg caught it), the Tab DEDUP (the edit script's first run
died at DiagSummary AFTER writing Tab.java; the re-run re-applied the
Tab block — a duplicate-fields compile corpse), the FLASH COUNTER'S
FALSE POSITIVE (the first cut counted every family re-entry as a flash
— the seed->force-apply re-assert of the SAME sheet would have read 1
flash on EVERY forced page; the reversal law now requires the family to
CHANGE), the confirm-only TAIL (the native-dark dedup's ~500 ms
agreeing probe mutates nothing but the ready window must still cover it
— the uxDarkTouch), the DiagSummary DANGLING-COMMENT fragment (the
partial anchor left a stray comment tail — javac), and the seg-window
class (v1394/v1398 — the ux reset + the commit stamp rode the doors'
heads; the windows widen with dated notes, the laws unchanged).

## (1) VERSION / IDs

- PUBLISHED: **SOURCE 494665044 + RELEASES 494665239, prerelease=true
  BOTH** (the PATCH leg rode clean; verified authenticated via the API
  after the publish).
- /latest **stays v1.4.36 (150)** on BOTH (RELEASES 464296257 / SOURCE
  464296160 — re-verified authenticated; the beta law held).
- main **UNMOVED** — the owner's 3db4439 at the remote tip (the
  designed no-op push stayed a no-op; the local main fetched+aligned
  before the release).
- The tag **v1.4.37-beta68 at the wip P2 head d23cada**, pushed BEFORE
  the release creation (ls-remote verified: the tag and the wip branch
  both at d23cada).
- APK **2,673,304 B** (< 3,000,000 B — the size law; +988 B over
  beta67's 2,672,312 — the measurement layer's own weight). md5
  **d0d98cf701e197e6b928e24dd1689ec5**, matched on the download-back
  AND the anonymous live download.
- cert **bcd57eb4...8ae4** — keytool-verified BEFORE signing (the
  LEGACY store password opened the store — the FOURTEENTH straight
  round; the rotated file value still stale; the CERT fingerprint is
  the invariant).
- **versionCode 215 / versionName 1.4.37-beta68 read from INSIDE the
  APK** (aapt2 badging on the staged asset — byte-identical to the
  anonymous download by md5).
- The chain: f97e191 (CHANGELOG FIRST + the .ghtoken gitignore home) →
  9a0e4ad (P1 the code, the compile leg green before the push, an
  ADDITIVE-ONLY diff — zero removed lines) → d23cada (P2 the infra +
  the sweep + the transcripts) → this handback commit. The bundles:
  download/bolt-wip-v1437-beta68-p0/p1/p2.bundle + the final below;
  BACKUP-INDEX.md updated.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The brief's two roots were verified against the live beta67 tree BEFORE
any edit (the standing review law):

- **T1's premise CONFIRMED**: the standing `perf nav commit/finish`
  line measures WebView CALLBACKS ONLY (BrowserActivity's
  onPageCommitVisible/onPageFinished accumulators — read at the sites);
  the tap that STARTED the nav, the dark-settle tail AFTER finish, the
  apply->strip->apply flashes and the adblock phase at ready are all
  UNMEASURED — six rounds of perf work aimed at numbers that never
  captured the felt gap. The instrumentation list the brief specified
  (tap/start/commit/finish/dark/ready + flashes + blocked/allowed) was
  implemented exactly.
- **T2's premise CONFIRMED**: `net tally host= blocked=0 allowed=0`
  on every page of the beta66/67 logs while `ssl fail sub code=4
  host=colossusssp.com` proves an AD HOST reached the network
  unblocked — the raw shouldInterceptRequest invocation counter the
  brief named DOES NOT EXIST on the tree (verified by grep); the
  per-tab tally wiring itself is correct (beta67's noteNetTally at
  every verdict site — re-verified live). The colossusssp witness
  could not be decided on the beta67 tree — intercepts was unmeasurable.
- **The attribution doors exist and were read live**: the DOWN stamp
  (dispatchTouchEvent's beta67 block), the link fall-through
  (shouldOverrideUrlLoading's tail — the armCosmeticDocStart site), the
  omnibox funnel (loadInTab), the restore door (the hist-rebuild site
  at showTab). Every stamp rides the door the live tree already owns.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

**3a — the flash-reversal law + the mutation stamp** (the loop's own
catch — the FIRST cut counted re-entries and would have read a false
flash on every forced page):

```java
    private void noteUxDark(WebView w, boolean applyFamily) {
        try {
            if (w == null) return;
            Tab t = tabOf(w);
            if (t == null) return;
            synchronized (t.netTallyMon) {
                // THE REVERSAL LAW: a flash is a FAMILY CHANGE that
                // returns to a state already seen (apply->strip->apply).
                // A same-family re-assert (the doc-start seed then the
                // commit force-apply of the SAME sheet; the dedup's
                // confirm re-assert) is idempotent — the applied state
                // never changed — and is NOT a flash.
                if (applyFamily) {
                    if (t.uxDarkFam == 2 && t.uxSeenA) t.uxFlashes++;
                    t.uxSeenA = true;
                    t.uxDarkFam = 1;
                } else {
                    if (t.uxDarkFam == 1 && t.uxSeenS) t.uxFlashes++;
                    t.uxSeenS = true;
                    t.uxDarkFam = 2;
                }
                t.uxDarkAt = android.os.SystemClock.uptimeMillis();
            }
            if (t.uxFinishAt > 0L && t.uxEmitted == 0) uxPollReady(t, w);
        } catch (Throwable ignored) {}
    }
```

**3b — the ready poll** (max(finish, last-dark) + ~400 ms; the
finish+2 s timeout; the self-reposting poll):

```java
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
    }
```

**3c — the timeline line** (the brief's exact channel; every ms a
delta from the tap; ready=timeout the fallback's own mark):

```java
            Diag.log(BrowserActivity.this, "ux nav host="
                    + com.bolt.browser.util.Fx.baseDomain(
                            com.bolt.browser.util.Fx.hostOf(
                                    t.url == null ? "" : t.url))
                    + " src=" + srcWord
                    + " tap=0"
                    + " start=" + Math.max(0L, uxStartAt - ref)
                    + " commit=" + (uxCommitAt > 0L ? Math.max(0L, uxCommitAt - ref) : -1)
                    + " finish=" + (uxFinishAt > 0L ? Math.max(0L, uxFinishAt - ref) : -1)
                    + " dark=" + (uxDarkAt > 0L ? Math.max(0L, uxDarkAt - ref) : 0)
                    + " ready=" + (timeout ? "timeout"
                            : String.valueOf(Math.max(0L, now - ref)))
                    + " flashes=" + uxFlashes
                    + " blocked=" + nb + " allowed=" + na);
```

**3d — the reset + the attribution ladder** (the onPageStarted block;
the pre-reset snapshot feeds the supersede line):

```java
                    long oTap = 0L, oStart = 0L, oCommit = 0L, oFinish = 0L, oDark = 0L;
                    int oSrc = 0, oFlashes = 0, oEmitted = 0, oNb = 0, oNa = 0;
                    synchronized (rst.netTallyMon) {
                        oTap = rst.uxTapAt; oStart = rst.uxStartAt;
                        /* ... the snapshot of the previous document ... */
                        rst.netIntercepts = 0;
                        rst.netMain = 0;
                        rst.netSub = 0;
                        /* the new document's timeline starts here */
                        rst.uxEmitted = 0;
                        rst.uxStartAt = android.os.SystemClock.uptimeMillis();
                        /* ... the phase-field resets ... */
                        long now2 = android.os.SystemClock.uptimeMillis();
                        if (uxTrigAt > 0L && now2 - uxTrigAt <= 2500L
                                && (uxTrigView == null || uxTrigView == view)) {
                            rst.uxSrc = uxTrigSrc;
                            rst.uxTapAt = uxTrigAt;
                        } else if (uxLastDownAt > 0L
                                && now2 - uxLastDownAt <= 1200L) {
                            Tab at2 = activeTab();
                            if (at2 != null && at2.web == view) {
                                rst.uxSrc = 1;
                                rst.uxTapAt = uxLastDownAt;
                            }
                        }
                        if (rst.uxSrc == 0) rst.uxTapAt = 0L;   // none: start is the reference
                    }
                    if (oFinish > 0L && oEmitted == 0) {
                        emitUxNavVals(rst, oTap, oStart, oCommit, oFinish, oDark,
                                oSrc, oFlashes, oNb, oNa, true);
                    }
```

**3e — the raw consult counter** (the ENTRY, before every early
return; the IO-thread-safe tab lookup the tally already owns):

```java
                try {
                    Tab ct = tabOf(view);
                    if (ct != null) synchronized (ct.netTallyMon) {
                        ct.netIntercepts++;
                        if (request.isForMainFrame()) ct.netMain++;
                        else ct.netSub++;
                    }
                } catch (Throwable ignored) {}
```

**3f — the consult line** (at finish, beside the tally; the 3-way
discriminator's own channel):

```java
                            Diag.log(BrowserActivity.this, "net consult host="
                                    + com.bolt.browser.util.Fx.baseDomain(
                                            com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                    + " intercepts=" + ni
                                    + " mainframe=" + nm
                                    + " sub=" + nsub
                                    + " blocked=" + nb2 + " allowed=" + na2);
```

(The per-tab fields on Tab.java and the DiagSummary.median helper ride
the diff — anchor-sliced in the P1 commit; the fifteen noteUxDark call
sites + the uxDarkTouch ride the sites named in the gate's section B.)

## (4) THE RED->GREEN PROBE OUTPUT

`scripts/realimpact_probe_beta68.py` — **RED exit-1-by-design on the
pristine beta67 tree** (the worktree at tag v1.4.37-beta67; the wiring
legs name the unmeasured path leg by leg: no ux-nav line, no timeline
machinery, no consult counter, no consult line; the transcript
`/tmp/red68.txt` — captured in this session):

```
  ok:   1 RED (beta67): no ux-nav line exists — the tap->usable path
        is UNMEASURED (the optimizing-blind corpse the round kills)
  ok:   1 RED (beta67): no timeline machinery at all (no stamps, no
        ready poll, no flash counter)
  ok:   1 RED (beta67): no raw consult counter — the 0/0-vs-bypass
        question is unanswerable on this tree
  ok:   1 RED (beta67): no consult line (the adblock truth rides the
        tally alone — the SW-bypass class invisible)
realimpact_probe_beta68: RED confirmed — tree=beta67 ... exit 1
```

**GREEN here** (exit 0): the wiring legs + the fake-clock timeline sim
(3a the happy link nav — the 2400 ready read with the exact deltas;
3b the juggle A->S->A = 1 flash; 3c the idempotent A->A->A = 0
flashes; 3d the past-window mutation reads ready=timeout; 3e the
supersede force-emit; 3f the attribution precedence incl the
stale-trigger and the background-view guards; 3g the median
arithmetic; 3h the 3-way consult table). The gate (test_v1489) runs it
as its section G.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE NEXT FIELD LOG READS (the brief's own acceptance):

- **the ux-nav line per navigation**:
  `ux nav host=<base> src=tap|link|typed|restore|none tap=0 start=<ms>
  commit=<ms> finish=<ms> dark=<ms> ready=<ms|timeout> flashes=<n>
  blocked=<n> allowed=<n>` — the owner reads tap->start (the tap
  latency), start->commit->finish (the load phases), finish->ready
  (the dark tail + the adblock phase) and the flash count per page.
  **WHERE THE 25s LIVES becomes a number, per phase, per site.**
- **the consult line per page**: `net consult host=<base> intercepts=
  mainframe= sub= blocked= allowed=` — the colossusssp witness
  decides: intercepts=0 on a subresource page = the consult NEVER
  FIRES (the SW-bypass class — the honest hooks named in the CHANGELOG:
  a Service Worker owning the scope answers fetches from its own
  Cache Storage — the fix family that survives a SW is the
  CONNECTION-level one, the tunnel's refused CONNECT; per-site SW
  denial is a heavy round of its own); intercepts>0 blocked=0 = the
  verdict path; intercepts>0 blocked>0 = all three work.
- **the session summary keys**: `uxReadyMed` (the median ready — the
  number the stopwatch actually feels), `uxFlashMax` (the worst nav),
  `uxBlockedTot` — three numbers comparable across betas.
- The known bounds (honest, on the record): the SUPERSEDE line's host
  reads the tab's CURRENT url (the new page's base) while its numbers
  are the old doc's snapshot — a rare interrupted-nav edge, named;
  the doc-start SEED's own stamp rides the registration door that
  builds the payload after the reset (a signature-cache hit at the
  link door wipes the pre-reset stamp — the seed is pre-start so
  ready/dark are unaffected, only the dark= value may read the first
  post-start mutation instead); a doc whose finish never fires (an
  aborted load) drops silently at the next start (by design — no
  honest finish, no honest line).
- FROZEN everything (the round changed ZERO decisions — the additive
  law is pinned by the gate's section E: the strip evals unchanged in
  count, the counter block returns nothing, the body-carrier/noAds/
  userscript arms byte-identical).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. **The brief's tap= field**: "All ms = delta from tap" — the tap
   field itself is the reference instant; its own delta is 0 by
   definition, so the line reads `tap=0` (the ATTRIBUTION is carried
   by src=, which the brief itself asked for). No disagreement, just
   the reading named.
2. **src=none — the fifth value**: the brief named four sources
   (tap|link|typed|restore); JS/redirect/meta-refresh navs carry NO
   user trigger and mislabeling them as tap would poison the
   tap-latency numbers — the honest `src=none` (deltas from the nav's
   own start, tap=0 start=0) was added and documented. The redirect
   chain also re-stamps src=link at each hop (the last hop attributes
   the doc) — the doc's own trigger, named.
3. **The identical-anchor double-stamp** (the round's biggest loop
   catch): darkInvertNow and darkSheetWalkReassert carry BYTE-IDENTICAL
   sheet-injection code; the anchor for the force-machine stamp
   matched the WALK-REASSERT's copy (an earlier-in-file occurrence) —
   double-stamping the dedup confirm while the force machine went
   unstamped. Fixed: one internal stamp per method (the walk-reassert
   covers its callers; the force machine stamps its own body).
4. **The flash counter's first cut was wrong** (the loop's second
   catch): counting family RE-ENTRIES would have read 1 flash on EVERY
   forced page (the doc-start seed's APPLY followed by the commit
   force-apply's APPLY — the same sheet, re-asserted). THE REVERSAL
   LAW: a flash requires the family to CHANGE and return.
5. **efficiency_probe_beta67's versionCode pin** (the ladder's catch):
   the prior round's probe pinned `versionCode 214` LITERALLY — it
   breaks on every later tree (beta68's ladder named it). The dated
   re-point retired the version literal into the feature marker (the
   recovery_probe_beta66 precedent: `is66 = feature in tree`, not a
   version). Also its lab-verdict path read /tmp (the recycle class —
   the repo-committed transcript is now the fallback).
6. **test_v1488 un-excluded from the beta68 sweep**: the beta67 sweep
   excluded its own new files; the beta68 sweep initially inherited
   that exclusion — but test_v1488 is a PRIOR gate now (the standing
   law re-points every prior gate to the current version). The sweep's
   path list gained efficiency_probe_beta67 (the probes ride the
   sweep's explicit list, not a glob).
7. **THE .ghtoken HOME**: the release reads `$BASE/.ghtoken` — the
   recycled sandbox had it only in the repo dir; the first release
   invocation died at the cat. Copied to BASE (gitignored homes both
   — the file itself rides the repo's .gitignore from the P0 commit).
8. **The seg-window class, third round running** (v1394/v1398): the
   ux reset + the commit stamp rode the two doors' heads — the windows
   widen (7600->10600, 2600->3600, 2000->4000) with dated notes, the
   laws unchanged. The standing class; the ladder catches it every
   time an insertion rides a pinned door's head.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- **beta69 = the fix the ux-nav names** (the brain's own roadmap):
  the dark tail / the adblock consult / the tap latency — whichever
  the measurement exposes. THE E2 DEVICE-LEG TOGGLE also waits (the
  beta67 protocol: a debug-build toggle + a 10-minute owner read —
  images intact, no double-dark, no flash).
- **THE CONSULT FIX follows the diagnosis**: if intercepts=0 on the
  SW-heavy pages (google/youtube/cricinfo), the honest options are
  named in the CHANGELOG (the SW's own cache answering fetches; the
  connection-level tunnel refusal as the SW-immune leg; per-site SW
  denial as its own round). Any consult fix KEEPS the
  body-carrier/noAds/userscript arms byte-identical (the frozen set).
- beta70 = the element picker (the standing queue); the diagnostics
  round (version-stamp + the MAINTAINER compression + the sweep
  docstring cleanup) unchanged.
- THE NEXT FIELD READ: the ux-nav phase breakdown per site + the
  consult line + the summary's uxReadyMed/uxFlashMax/uxBlockedTot +
  the stopwatch. The measurement IS the round's deliverable — the
  fix rides the number it names.
