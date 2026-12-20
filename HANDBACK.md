# HANDBACK.md — v1.4.37-beta56 (the brain's review channel)

ONE COHERENT BUG (the brain's beta56 brief, MAINTAINER b0f050c; the
owner's 12-20 08:17 beta55 log: chess.com inverts its default dark to
bright; the Play Store mobile site stays white in dark mode — while
google colour read FIXED, tcb=5/9 tcf=0). The root: the dark verdict
mis-reads the CURRENT PAINT in OPPOSITE directions — (a) the
rendered-viewport light-veto counted chess.com's bright board as page
paint (false-light -> force-invert a native-dark UI to bright); (b) the
commit door applied a cached native-dark verdict (the desktop-UA
render's) to the light mobile render without re-probing (false-dark ->
strip -> white). The fix is ONE law — the current paint is
authoritative in both directions: the light-veto consults the PAGE
GROUNDS (a light viewport over dark grounds is a content island), and
the cached-native-dark commit branch re-probes before it strips. No
regression may touch beta41-55 (the frozen set). The TC icon
scroll/lay-out lag stays QUEUED beta57 (never this round); inversion
speed beta58; the element-picker beta59.

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta56, 2026-12-20): SOURCE release id 489669124 + RELEASES release id 489669195, prerelease=true BOTH (PATCHED by the pipeline + re-verified authenticated); /latest reads v1.4.36 on BOTH repos (re-verified authenticated post-publish — the beta law held); main UNMOVED f60b4f0. APK 2,646,372 B (the 3,000,000 B law), md5 30c24a78128fffd129c045c3112482bb, cert bcd57eb4...8ae4 apksigner-verified on the staged artifact after the publish (keytool-verified FIRST — the LEGACY store password opens the store; the rotated value in the offline file is STALE), vc203 / 1.4.37-beta56 read back from INSIDE the APK (aapt). release.sh exit 0 end-to-end through THREE stage-stamp resumes (the uncommitted-changes catch + the GradleWorkerMain catch + the resumed full run); the full 117-rung ladder 0 failures; Robolectric 97/0/3 (CanvasPairTest's three Assume-skips). Both download-backs md5-matched; both assets downloaded ANONYMOUSLY and matched. The tag v1.4.37-beta56 re-pointed to b2a2836 (the P2b commit — the tree the APK was built from; the auto-created tag GitHub made at main's tip during the release creation was force-moved — the tag-before-release lesson named in the handback); the wip head b2a2836 + the handback commit follows.


THE CHAIN: a10ab3f (THE CHANGELOG FIRST — the standing law) + cc93e69
(P2 the infra: the gate + the repin sweep + the probe + the rung + the
version pins) + 48345b0 (P1 the fix: the grounds-aware veto + the
commit re-probe) + 0ebf98b (P1b the compile leg's own catches: the
About apostrophe, the nowDark collision, the stale transforms cache) +
b2a2836 (P2b the repin sweep tail) + this handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE BRAIN'S (a) ROOT — CONFIRMED live: darkIsNowJs's viewport sample
(elementFromPoint center w4 + corners w1, first-opaque-ancestor) never
consults the page grounds; the veto `if(lw>=4&&lw>dw)return '0'`
answered for the whole capability family — the chess.com board (light
content on a native-dark site) read as a light page. The brain's (b)
ROOT — CONFIRMED live: the commit door's cached branch stripped
immediately on a cached TRUE verdict (the log's own chain: commit-pass
(cache native-dark) -> strip -> the 2.5 s cache-heal oscillation ->
late-flip), so the Play Store mobile light render sat white for
seconds. THE FIX: the grounds consult reuses the bodyBg read the text
test (signal 5) already computes at the top of the probe — the ONE
pre-existing grounds read; the commit re-probe is the same
darkIsNowJs the uncached path already runs at the door (the parity
the brief's law demands).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. darkIsNowJs — the grounds segment + the grounds-aware veto

```
                // v1.4.37-beta56 — THE GROUNDS SEGMENT (the brain's beta56
                // brief): the vp diag carries g=dk|lt|tr — the PAGE GROUNDS
                // the bodyBg read above already computes (html-FIRST: the
                // CSS canvas law — an opaque html background IS the page
                // ground; a transparent html falls to the body's; the brief
                // said body-first, the canvas order is the one that cannot
                // false-dark a white-html/dark-body-panel page — the
                // disagreement rides HANDBACK §6) — so the light-veto
                // below can consult it: a LIGHT viewport over DARK grounds
                // is a light CONTENT island, not a light page.
                + "var gd='tr';"
                + "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');"
                + "try{window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;}catch(e){}"
                + "if(dw>=4&&dw>lw)return '1';"
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
                + "return '0';}"
```

```
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
```

### 3b. BrowserActivity — the commit-door re-probe (the cached-native-dark branch)

```
                if (cached) {
                    // v1.4.37-beta56 (b) — THE COMMIT RE-PROBE (the brain's
                    // beta56 brief; the owner's 12-20 Play Store corpse: the
                    // cached native-dark verdict — earned by the DESKTOP-UA
                    // render — was applied BLIND to the LIGHT mobile render:
                    // strip -> WHITE for 2.5 s, then the heal oscillation).
                    // THE LAW: the cache is a SEED-GATE HINT, never the
                    // commit decision — the commit PAINT decision re-probes
                    // darkIsNowJs at the door itself. Paint DARK -> the
                    // strip-not-clear law below (a paint-dark document keeps
                    // its scheme) + the 2.5 s heal still guards the
                    // late-settling paint; paint LIGHT -> FORCE-APPLY now
                    // and the verdict heals to light in BOTH stores
                    // (memory + disk) with the cache-override breadcrumb.
                    final WebView rw = view;
                    final String rhost = host, rbase = base, rck = ck;
                    view.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                        try {
                            boolean paintDark = "1".equals(
                                    rr == null ? "0" : rr.replace("\"", ""));
                            if (paintDark) {
                                // v1.4.37-beta43 (P3) — the strip-not-clear
                                // law (see the native-site branch above): a
                                // cached-AND-paint-dark verdict rides the
                                // same scheme discipline.
                                rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                                logDarkVp(rw, "dark native-site " + rhost
                                                + " isDarkNow=1");
                                // v1.4.37-beta20 (P4) — THE CACHE HEAL (the
                                // field report: "sometimes [dark mode] does
                                // not activate/apply properly"). THE CORPSE:
                                // a probe that once read native-dark (a dark
                                // splash, a themed SPA that later served its
                                // light page) cached TRUE forever — every
                                // later light visit of that host sat
                                // un-inverted in dark mode, with no path
                                // back. THE LAW: the paint-dark leg keeps its
                                // OWN 2.5 s re-probe — a page that reads
                                // LIGHT under a verdict that said dark was a
                                // WRONG verdict: invert now and heal the
                                // cache entry so the next document is honest
                                // again. The reverse direction (inversion ->
                                // native dark) keeps its existing late-flip
                                // inside darkInvertNow.
                                final WebView fw = rw;
                                final String fhost = rhost, fbase = rbase;
                                ui.postDelayed(() -> {
                        try {
                            if (tabOf(fw) == null) return;
                            Tab at = activeTab();
                            if (at != null && fw == at.web && customView != null) return;
                            // v1.4.37-beta31 (P3) — THE LIVE-STATE GUARD: the
                            // heal leg fires up to 2.5 s after it was armed;
                            // if the user pulled dark OFF inside that window
                            // this leg would re-invert the page into the
                            // OFF-state residue (the field's OFF PDFs: the
                            // body inverted under a light header, nothing
                            // ever clears it again). The dark state is re-read
                            // AT FIRE TIME — an armed leg never outruns the
                            // user's hand.
                            if (!siteDarkNow(fhost)) return;
                            // v1.4.37-beta46 (P1) — the heal re-probe is
                            // darkIsNowJs (the presence-vs-paint law): a
                            // stale TRUE verdict must be healable by the
                            // page's CURRENT PAINT — under the old probe a
                            // capability-but-light page (the cricinfo class)
                            // kept answering dark and the wrong verdict was
                            // UNHEALABLE at this leg.
                            fw.evaluateJavascript(MediaHook.darkIsNowJs(), r -> {
                                try {
                                    boolean nowDark = "1".equals(
                                            r == null ? "0" : r.replace("\"", ""));
                                    if (!nowDark) {
                                        synchronized (darkVerdictCache) {
                                            darkVerdictCache.put(
                                                    darkCacheKey(fhost, fbase), false);
                                        }
                                        // v1.4.37-beta48 (FIX 1b) — the disk
                                        // layer rides the heal write.
                                        darkVerdictDiskPut(
                                                darkCacheKey(fhost, fbase), false);
                                        darkInvertNow(fw, fhost);
                                        logDarkVp(fw, "dark cache-heal " + fhost);
                                    }
                                } catch (Throwable ignored) {}
                            });
                        } catch (Throwable ignored) {}
                    }, 2500);
```

### 3c. The cache-override leg (paint light -> force-apply + heal BOTH stores)

```
                            } else {
                                // v1.4.37-beta56 — THE CACHE-OVERRIDE LEG:
                                // the CURRENT PAINT is LIGHT under a cached
                                // native-dark verdict (the Play Store mobile
                                // class: the desktop render poisoned the
                                // verdict) — force-apply the inversion NOW
                                // and heal the verdict to light in BOTH
                                // stores so the next document's seed gate
                                // arms honestly.
                                synchronized (darkVerdictCache) {
                                    darkVerdictCache.put(rck, false);
                                }
                                darkVerdictDiskPut(rck, false);
                                darkInvertNow(rw, rhost);
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark cache-override " + rhost
                                                + " (paint light) isDarkNow=0");
                                logDarkVp(rw, "dark cache-override " + rhost);

```

### 3d. The 2.5 s heal (unchanged law, now riding the paint-dark leg)

```
                                // v1.4.37-beta20 (P4) — THE CACHE HEAL (the
                                // field report: "sometimes [dark mode] does
                                // not activate/apply properly"). THE CORPSE:
                                // a probe that once read native-dark (a dark
                                // splash, a themed SPA that later served its
                                // light page) cached TRUE forever — every
                                // later light visit of that host sat
                                // un-inverted in dark mode, with no path
                                // back. THE LAW: the paint-dark leg keeps its
                                // OWN 2.5 s re-probe — a page that reads
                                // LIGHT under a verdict that said dark was a
                                // WRONG verdict: invert now and heal the
                                // cache entry so the next document is honest
                                // again. The reverse direction (inversion ->
                                // native dark) keeps its existing late-flip
                                // inside darkInvertNow.
                                final WebView fw = rw;
                                final String fhost = rhost, fbase = rbase;
                                ui.postDelayed(() -> {
                        try {
                            if (tabOf(fw) == null) return;
                            Tab at = activeTab();
                            if (at != null && fw == at.web && customView != null) return;
                            // v1.4.37-beta31 (P3) — THE LIVE-STATE GUARD: the
                            // heal leg fires up to 2.5 s after it was armed;
                            // if the user pulled dark OFF inside that window
                            // this leg would re-invert the page into the
                            // OFF-state residue (the field's OFF PDFs: the
                            // body inverted under a light header, nothing
                            // ever clears it again). The dark state is re-read
                            // AT FIRE TIME — an armed leg never outruns the
                            // user's hand.
                            if (!siteDarkNow(fhost)) return;
                            // v1.4.37-beta46 (P1) — the heal re-probe is
                            // darkIsNowJs (the presence-vs-paint law): a
                            // stale TRUE verdict must be healable by the
                            // page's CURRENT PAINT — under the old probe a
                            // capability-but-light page (the cricinfo class)
                            // kept answering dark and the wrong verdict was
                            // UNHEALABLE at this leg.
                            fw.evaluateJavascript(MediaHook.darkIsNowJs(), r -> {
                                try {
                                    boolean nowDark = "1".equals(
                                            r == null ? "0" : r.replace("\"", ""));
                                    if (!nowDark) {
                                        synchronized (darkVerdictCache) {
                                            darkVerdictCache.put(
                                                    darkCacheKey(fhost, fbase), false);
                                        }
                                        // v1.4.37-beta48 (FIX 1b) — the disk
                                        // layer rides the heal write.
                                        darkVerdictDiskPut(
                                                darkCacheKey(fhost, fbase), false);
                                        darkInvertNow(fw, fhost);
                                        logDarkVp(fw, "dark cache-heal " + fhost);
                                    }
                                } catch (Throwable ignored) {}
                            });
                        } catch (Throwable ignored) {}
                    }, 2500);
```

## (4) THE RED->GREEN PROBE OUTPUT

### 4a. On the pristine beta55 worktree (846e96a) — RED (the honest 16-failure read)

```
  FAIL: the override force-applies the inversion now
  FAIL: the blind strip (beta55 shape: darkStripJs before any re-probe) is GONE
  FAIL: exactly one override leg: the Diag breadcrumb + its logDarkVp vp tail
  FAIL: the grounds segment rides the vp diag (g=dk|lt|tr)
  FAIL: the veto is now the grounds-aware branch (dark grounds -> native-dark)
FAILURES (10):
  - Part A: the REAL darkIsNowJs reads the verdicts (the chess.com class '1' with vp g=dk; the light-grounds guards keep the veto; the youtube dw branch unchanged; transparent grounds keep the veto)
  - the cached-native-dark branch documents + runs the COMMIT RE-PROBE
  - the re-probe PRECEDES the strip; the 2.5 s heal rides the paint-dark leg after it
  - the paint-light leg logs 'dark cache-override <host> (paint light) isDarkNow=0'
  - the override heals the verdict in BOTH stores (memory + disk)
  - the override force-applies the inversion now
  - the blind strip (beta55 shape: darkStripJs before any re-probe) is GONE
  - exactly one override leg: the Diag breadcrumb + its logDarkVp vp tail
  - the grounds segment rides the vp diag (g=dk|lt|tr)
  - the veto is now the grounds-aware branch (dark grounds -> native-dark)
```

The chess.com class reads '0' with vp=d0l8x0 (no g segment — the
grounds the veto never consulted); every guard case's verdict is
RIGHT on both trees but the vp pin names the missing g segment; the
commit door: no re-probe, the blind strip, no override leg.

### 4b. On the beta56 tree — GREEN

```
  ok:   the override force-applies the inversion now
  ok:   the blind strip (beta55 shape: darkStripJs before any re-probe) is GONE
  ok:   exactly one override leg: the Diag breadcrumb + its logDarkVp vp tail
  ok:   the grounds segment rides the vp diag (g=dk|lt|tr)
  ok:   the veto is now the grounds-aware branch (dark grounds -> native-dark)
dark_verdict_probe_beta56: ALL GREEN (/home/z/my-project/bolt-browser)
```

Seven behavioural cases (the chess.com class '1' vp g=dk; the
cricinfo/anonymous-github light-grounds guards '0' g=lt; the youtube
dw branch '1'; the transparent-grounds veto '0' g=tr; the
dark-viewport dw '1' g=dk; the mixed-corner island '1') + the eight
static commit-door pins (the re-probe precedes the strip; the override
heals both stores; the blind strip is gone; the heal rides the
paint-dark leg).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE ACCEPTANCE (the eye): chess.com stays DARK under Bolt dark (its
native UI never inverted to bright); the Play Store mobile site
renders DARK immediately (no white flash, no 2.5 s heal wait); google
colour stays fixed; the frozen set unchanged.

THE PROVING LINES (DevLog -> export -> the brain):

- chess.com: NO 'dark force-apply ... src=commit' line and NO
  'dark force-hold' — instead the native-apply/commit-pass shape, with
  the vp line carrying `g=dk` (e.g. vp=d0l8x6gdk): the board read as
  a content island on dark grounds. A `force-apply` + `vp=...gdk`
  pair would name a corpse (the veto still riding somewhere).
- play.google.com mobile: `dark cache-override play.google.com (paint
  light) isDarkNow=0` followed by `dark force-apply` (inside
  darkInvertNow) — THE FIX PROOF. The old corpse chain (commit-pass
  (cache native-dark) -> white -> cache-heal 2.5 s later) is gone. On
  the DESKTOP render: the re-probe reads dark -> `dark native-site
  play.google.com isDarkNow=1` (the strip, unchanged).
- Every dark-decision line's vp segment now ends g=dk|lt|tr — the
  grounds the veto consulted, on the record in every host's diag.
- google: `dark icons ... tcb>=1 tcf=0` + `dark autopsy ...
  preserved=...cp|#D93025` + `dark tcpix ... got==decl` — the TC arm
  frozen untouched (the regression guard).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE GROUNDS ORDER — the brief said "body opaque backgroundColor,
   else html"; the implementation reads html-FIRST (the bodyBg the
   text test already computes — the CSS canvas law: an opaque html
   background IS the page ground; a transparent html falls to the
   body's). A body-first read would FALSE-DARK a white-html /
   dark-body-panel page; the canvas order cannot. The reuse also means
   ONE grounds read per probe, not two.
2. THE HEAL is NOT retired (the brief re-probes at the commit door —
   the heal's 2.5 s leg could read as redundant): the heal stays, but
   INSIDE the paint-dark leg only — it guards the late-settling dark
   paint (the beta20 law, the splash/SPA race) that a commit-time
   probe cannot. The oscillation corpse the owner's log showed
   (cache-heal -> late-flip) is bounded by the override healing the
   verdict to LIGHT on the mobile render — the next document's seed
   gate arms honestly, no more desktop-verdict poisoning.
3. THE FIRST PROBE'S CASE-1 vp pin: the mock answers ALL sample
   points with the board colour (lw=8) — a real board covers the
   centre + maybe one corner; the mixed-corner case (case 7) pins the
   lw=5 majority class so the pin covers the real geometry.
4. THE COMPILE LEG's catches (run BEFORE the first push — the
   anti-recycle law held): (i) the About entry's apostrophe broke
   aapt2 exactly as the brief warned ("About-string apostrophes =
   backslash escape in-file" — the NPE corpse class); (ii) the
   commit re-probe's nowDark collided with the heal callback's
   nowDark in the same scope (renamed paintDark); (iii) the recycled
   .gradle-home caches/8.9 went stale after the SDK re-download
   (transforms metadata.bin unreadable, then the test WORKERS failed
   with GradleWorkerMain ClassNotFoundException) — purged and
   rebuilt; the whole 8.9 cache dir, not just transforms, was the
   stale half.
5. THE TAG: the pre-stamped 'tag' stage (the no-main-move shape the
   beta55 round used) SKIPPED release.sh's own tag phase, and GitHub's
   release creation auto-created v1.4.37-beta56 at main's TIP
   (f60b4f0) on the source repo — force-moved to b2a2836 (the build
   tree) after the publish. THE LAW for the next round: push the tag
   BEFORE the release creation runs (or let the tag phase run and
   re-derive the stamp).
6. THE ENVIRONMENT (the recycle class, for the record): the whole tree
   restored from the remote (wip/v1437 at b0f050c + the brain's brief);
   the JDK graft re-ran; the keystore re-staged from upload/ and the
   LEGACY password verified the pinned cert again (the rotated value
   in the offline file is STILL stale — the second round in a row);
   the Robolectric android-all jar cache (robolectric-deps) SURVIVED
   the recycle (the v1.4.26 persistent-cache law held — no re-fetch
   needed); the GradleWorkerMain failure was the 8.9-cache staleness,
   NOT a workers-config corpse.
7. THE GATE RE-POINTS (the ladder's own catch, the beta54/55
   precedent): the DkVp literal gains the g segment in seven gates
   (v1468-v1474), v1466's veto pins re-point to the grounds-aware
   branch shape, the fs probe's four vp expectations gain their g
   suffixes (dated), the v1466/v1468 seg windows widen 900 chars (the
   grounds insertion) — nothing semantic changed; every re-pointed
   gate GREEN before the ladder ran.
8. THE MAINTAINER DEBT: MAINTAINER.md is 308 KB (the law says <60 KB)
   — not touched this round (the brain's roadmap parks the
   compression on a diagnostics round); named so it is not lost.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta57 = TC icon scroll/lay-out sync (the beta55 regression — the
owner's own next-brief ask); beta58 = inversion speed; beta59 =
element-picker; the version-stamp fix + the MAINTAINER compression
ride a diagnostics round. Blur DROPPED (the owner).
