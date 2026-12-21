# HANDBACK.md — v1.4.37-beta57 (the brain's review channel)

ONE COHERENT BUG (the brain's beta57 brief, MAINTAINER 9015b0f; the
owner's 12-20 09:49 beta56 log: chess.com still inverts its default
dark to BRIGHT; the Play Store still does not reliably apply dark —
while google colour read FIXED, tcb=16 tcf=0). THE ROOT — THE
PRE-THEME RACE: chess.com/Play Store apply their dark theme via JS
AFTER the commit probe; at the commit instant the grounds AND the
viewport paint are still LIGHT (the log's own g=lt), so the beta56
grounds-veto never fired and the IMMEDIATE beta56 cache-override
force-applied on the PRE-THEME light; when the theme landed the page
sat dark UNDER Bolt's sheet = DOUBLE-INVERT = BRIGHT (chess.com) or
oscillated (the Play Store). The fix is ONE law — SETTLE BEFORE
DECIDING: the commit door never force-or-strips on the instant paint;
a ~500 ms settle re-probe (darkIsNowJs, the settle verdict function,
UNCHANGED) decides THEN — paint dark -> strip + the native-dark verdict
written BOTH stores; paint light -> force-apply + the light verdict
healed BOTH stores; the 2.5 s cache-heal stays as backstop; the
immediate cache-override is RETIRED. No regression may touch
beta41-56 (the frozen set). The TC icon scroll/lay-out sync stays
QUEUED beta58 (never this round); inversion speed beta59; the
element-picker beta60.

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta57, 2026-12-20): SOURCE release id 489787689 +
RELEASES release id 489787777, prerelease=true BOTH (PATCHED by the
pipeline + re-verified authenticated); /latest reads v1.4.36 on BOTH
repos (re-verified authenticated post-publish — the beta law held);
main UNMOVED f60b4f0. APK 2,646,728 B (the 3,000,000 B law), md5
9a12c387c92d46b91b0efb0d00ef54c6, cert bcd57eb4...8ae4
apksigner-verified on the staged artifact (keytool-verified FIRST —
the LEGACY store password opens the store; the rotated value in the
offline file is STALE — the THIRD round in a row), vc204/
1.4.37-beta57 read back from INSIDE the APK (aapt). release.sh exit 0
end-to-end in ONE natural run (no stage-stamp resumes this round —
the ladder, the smoke, the build, the tag, the dual publish and the
verifies all rode the single pass); the full 118-rung ladder 0
failures; Robolectric 97/0/3 (CanvasPairTest's three Assume-skips).
Both download-backs md5-matched; both assets downloaded ANONYMOUSLY
and matched. THE TAG v1.4.37-beta57 at e92bca1 (the wip release
tree) — the tag phase ran NATURALLY BEFORE the release creation
(the beta56 tag-at-main lesson CLOSED this round: no pre-stamped
'tag' stage, the tag pushed at the wip head first); the wip head
e92bca1 + the handback commit follows.

THE CHAIN: f22420f (THE CHANGELOG FIRST — the standing law) + fb3e647
(P1 the fix: the settle re-probe + the probe + the exact-anchor edit
script; the compile leg's own catch — the Tab at/ta lambda shadow)
+ f720b20 (P2 the infra: rung #118 + the standing sweep + the version
pins + the dated re-points of the v1476 gate + the beta56 probe) +
e92bca1 (P2b the sweep's tail: 150 files) + this handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE BRAIN'S ROOT — CONFIRMED live, from the owner's own log: 09:51:40.527
'dark commit-pass www.chess.com (cache native-dark)' -> .548 'dark
cache-override www.chess.com (paint light) isDarkNow=0' -> .609
vp=d0l8x0glt — g=lt AT THE COMMIT INSTANT: the grounds AND the paint
were PRE-THEME LIGHT (the site's dark theme lives on a wrapper/loads
via JS), the beta56 grounds-veto never fired, and the IMMEDIATE
override force-applied the sheet onto the pre-theme light; the theme
landed on top -> DOUBLE-INVERT -> BRIGHT (the brain's own why-beta56-
didn't-fix-it reading, proven by the round's log). THE FIX: ONE edit
in the cached-native-dark branch of the commit door (BrowserActivity)
— the settle scheduling reuses the SAME darkIsNowJs the uncached path
already runs (the parity the brief's law demands), the fire-time
guards mirror the heal leg's own (tabOf + customView + siteDarkNow
re-read AT FIRE TIME), and MediaHook is BYTE-UNTOUCHED (the settle
verdict function: the grounds-aware veto + the capability family —
the frozen beta56 set, the probe's Part A proof).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. The settle head — the door arms, the settle decides

```
                if (cached) {
                    // v1.4.37-beta57 — THE SETTLE RE-PROBE (the brain's
                    // beta57 brief, MAINTAINER 9015b0f; the owner's 12-20
                    // 09:51 chess.com corpse: the site applies its dark theme
                    // via JS AFTER the commit probe — at the commit instant
                    // the grounds AND the viewport paint are still LIGHT (the
                    // log's own g=lt), so beta56's grounds-veto never fires
                    // and its IMMEDIATE cache-override force-applied on the
                    // PRE-THEME light; when the theme lands the page sits
                    // dark UNDER Bolt's sheet = DOUBLE-INVERT = BRIGHT
                    // (chess.com; the Play Store oscillates the same race).
                    // THE LAW: the commit door NEVER forces or strips on the
                    // instant paint — the paint decision SETTLES: a ~500 ms
                    // re-probe (darkIsNowJs — the grounds-aware veto +
                    // capability family, the settle verdict function,
                    // unchanged) decides THEN: paint dark -> strip
                    // (native-dark) + the verdict written native-dark in
                    // BOTH stores; paint light -> force-apply + the verdict
                    // healed light in BOTH stores. A JS theme gets its
                    // half-second to land (chess.com -> dark -> strip, never
                    // bright) without the 2.5 s white wait (the Play Store
                    // mobile still light at settle -> force). Later commits
                    // of a settled-native-dark host STILL settle — the same
                    // re-probe catches a theme-off. The 2.5 s cache-heal
                    // stays as the backstop inside the paint-dark leg; the
                    // reverse direction keeps its late-flip inside
                    // darkInvertNow.
                    final WebView rw = view;
                    final String rhost = host, rbase = base, rck = ck;
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark settle-armed " + rhost + " (500ms)");
                    ui.postDelayed(() -> {
                        try {
                            if (tabOf(rw) == null) return;
                            Tab ta = activeTab();
                            if (ta != null && rw == ta.web && customView != null) return;
                            // v1.4.37-beta31 (P3) — THE LIVE-STATE GUARD: the
                            // settle fires ~500 ms after it was armed; the
                            // dark state is re-read AT FIRE TIME — an armed
                            // leg never outruns the user's hand.
                            if (!siteDarkNow(rhost)) return;
                            rw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                        try {
                            boolean paintDark = "1".equals(
                                    rr == null ? "0" : rr.replace("\"", ""));
                            if (paintDark) {
                                // v1.4.37-beta43 (P3) — the strip-not-clear
                                // law (see the native-site branch above): a
                                // settled-AND-paint-dark verdict rides the
                                // same scheme discipline.
                                rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                                logDarkVp(rw, "dark settle-strip " + rhost
                                                + " isDarkNow=1");
                                // v1.4.37-beta57 — ONCE SETTLED NATIVE-DARK
                                // the verdict is WRITTEN native-dark in BOTH
                                // stores (the settle's own confirm; a later
                                // commit still runs its settle to catch a
                                // theme-off, but the seed gate never seeds a
                                // settled-native-dark host).
                                synchronized (darkVerdictCache) {
                                    darkVerdictCache.put(rck, true);
                                }
                                darkVerdictDiskPut(rck, true);
```

### 3b. The 2.5 s heal (unchanged law, riding INSIDE the paint-dark leg — the backstop)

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

### 3c. The settle-force leg + the door's own close (the beta56 cache-override RETIRED)

```
                            } else {
                                // v1.4.37-beta57 — THE SETTLE-FORCE LEG (the
                                // beta56 cache-override RETIRED from the
                                // door — the immediate force raced the
                                // theme): the paint still reads LIGHT at the
                                // settle under the cached native-dark
                                // verdict (the Play Store mobile class: the
                                // desktop render poisoned the verdict, and
                                // no theme lands) — force-apply the
                                // inversion NOW and heal the verdict to
                                // light in BOTH stores so the next
                                // document's seed gate arms honestly; a
                                // theme landing AFTER the settle keeps its
                                // late-flip backstop inside darkInvertNow.
                                synchronized (darkVerdictCache) {
                                    darkVerdictCache.put(rck, false);
                                }
                                darkVerdictDiskPut(rck, false);
                                darkInvertNow(rw, rhost);
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark settle-force " + rhost
                                                + " (paint light) isDarkNow=0");
                                logDarkVp(rw, "dark settle-force " + rhost);
                            }
                        } catch (Throwable ignored) {}
                    });
                        } catch (Throwable ignored) {}
                    }, 500);
```

## (4) THE RED->GREEN PROBE OUTPUT

### 4a. On the pristine beta56 worktree (tag b2a2836) — RED (the honest 12-failure read)

```
  FAIL: the settle-force leg heals the verdict light in BOTH stores + force-applies
  FAIL: exactly one settle-force leg: the Diag breadcrumb + its logDarkVp vp tail
  ok:   the 2.5 s cache-heal stays as the BACKSTOP on the paint-dark leg (the late-settling corpse)
  FAIL: the beta56 immediate cache-override Diag literal is GONE (retired by the settle)
  FAIL: no immediate darkIsNowJs re-probe at the door (the commit instant never decides)
  ok:   the grounds segment rides the vp diag (g=dk|lt|tr — the settle verdict function untouched)
  ok:   the grounds-aware veto is unchanged (dark grounds -> native-dark)
FAILURES (12):
  - the live door is the SETTLE shape (the ~500 ms re-probe; the immediate beta56 re-probe at the door is GONE — the sim above shows the double-invert it caused)
  - Part B: the settle decides — the themed site strips at settle (never bright); the still-light site forces; the native-dark site strips
  - the cached-native-dark branch documents + schedules THE SETTLE RE-PROBE (~500 ms)
  - the settle re-probe closes at ~500 ms (the postDelayed delay pin)
  - the door logs the arm breadcrumb: 'dark settle-armed <host> (500ms)'
  - the settle rides the live-state guards at fire time (tabOf + customView + siteDarkNow)
  - the settle-strip leg writes the native-dark verdict in BOTH stores (once settled, cached native-dark)
  - the settle-strip breadcrumb: 'dark settle-strip <host> isDarkNow=1' (+ its logDarkVp vp tail)
  - the settle-force leg heals the verdict light in BOTH stores + force-applies
  - exactly one settle-force leg: the Diag breadcrumb + its logDarkVp vp tail
  - the beta56 immediate cache-override Diag literal is GONE (retired by the settle)
  - no immediate darkIsNowJs re-probe at the door (the commit instant never decides)
```

The sim detected the beta56 door policy (immediate) and SHOWED the
corpse: chess.com forced at t=0 (pre-theme light), the theme landed at
400 ms, the page sat dark UNDER the sheet — DOUBLE-INVERT@400ms; the
still-light/github sites decided at t=0 too (the wantDecision pins
name the settle timing); the static Part C pins failed wholesale (no
settle scheduling, no settle-armed breadcrumb, no guards at fire time,
no verdict writes, the cache-override literal still live).

### 4b. On the beta57 tree — GREEN

```
  ok:   the cached-native-dark branch documents + schedules THE SETTLE RE-PROBE (~500 ms)
  ok:   the settle re-probe closes at ~500 ms (the postDelayed delay pin)
  ok:   the door logs the arm breadcrumb: 'dark settle-armed <host> (500ms)'
  ok:   the settle rides the live-state guards at fire time (tabOf + customView + siteDarkNow)
  ok:   the settle-strip leg writes the native-dark verdict in BOTH stores (once settled, cached native-dark)
  ok:   the settle-strip breadcrumb: 'dark settle-strip <host> isDarkNow=1' (+ its logDarkVp vp tail)
  ok:   the settle-force leg heals the verdict light in BOTH stores + force-applies
  ok:   exactly one settle-force leg: the Diag breadcrumb + its logDarkVp vp tail
  ok:   the 2.5 s cache-heal stays as the BACKSTOP on the paint-dark leg (the late-settling corpse)
  ok:   the beta56 immediate cache-override Diag literal is GONE (retired by the settle)
  ok:   no immediate darkIsNowJs re-probe at the door (the commit instant never decides)
  ok:   the grounds segment rides the vp diag (g=dk|lt|tr — the settle verdict function untouched)
  ok:   the grounds-aware veto is unchanged (dark grounds -> native-dark)
dark_verdict_probe_beta57: ALL GREEN (/home/z/my-project/bolt-browser)
```

Part A (the seven frozen verdict cases — darkIsNowJs byte-untouched)
+ Part B (the fake-clock sim under the SETTLE policy: the themed site
strips at settle — never bright; the still-light site forces; the
native-dark site strips) + Part C (the static settle pins) ALL GREEN.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE ACCEPTANCE (the eye): chess.com stays DARK under Bolt dark (never
bright — the settle reads the landed theme and strips); the Play
Store mobile renders DARK within ~0.5 s (the settle reads still-light
and forces); no force/strip oscillation; google colour stays fixed;
the frozen set unchanged.

THE PROVING LINES (DevLog -> export -> the brain):

- chess.com (theme lands): NO 'dark cache-override' and NO force at
  the commit instant — instead `dark settle-armed www.chess.com
  (500ms)` followed ~0.5 s later by `dark settle-strip www.chess.com
  isDarkNow=1 vp=...gdk` — the page kept its native dark. A
  `settle-force` + `g=dk` pair would name a corpse (the settle raced
  a still-light paint that then themed — the late-flip backstop
  should follow: `dark late-flip ... isDarkNow=1`).
- play.google.com mobile (the poisoned desktop verdict, no theme):
  `dark settle-armed play.google.com (500ms)` then `dark settle-force
  play.google.com (paint light) isDarkNow=0` — dark within ~0.5 s, no
  white wait, no heal oscillation. The old corpse chain (commit-pass
  -> cache-override at the door -> white -> cache-heal 2.5 s) is GONE.
- Every cached-native-dark commit now logs TWO lines — the arm
  (settle-armed) + the decision (settle-strip | settle-force) — the
  door's own timing read-back, ~500 ms apart.
- google: `dark icons ... tcb>=1 tcf=0` + `dark autopsy ...
  preserved=...cp|#D93025` + `dark tcpix ... got==decl` — the TC arm
  frozen untouched (the regression guard; MediaHook byte-untouched).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE "LATER COMMITS MAY STRIP IMMEDIATELY" CLAUSE — implemented as
   NO door-time strip at all: a cache-native-dark document was never
   seeded (the seed gate seeds only cache-light), so there is nothing
   to strip at the door; EVERY cached-native-dark commit settles
   uniformly — the same re-probe catches a theme-off AND keeps ONE
   law (no trusted-entry fast path to mis-trust later). The clause was
   permissive ("may"); the uniform settle is the simpler shape. The
   settle-strip leg still WRITES native-dark to both stores (the
   brief's "Once settled native-dark, cache native-dark").
2. THE SCOPE: the brief's FIX LAW names "the commit door" — the edit
   is scoped to the CACHED-NATIVE-DARK branch ONLY (the corpse's own
   chain: commit-pass (cache native-dark) -> cache-override). The
   cached-LIGHT branch keeps its immediate darkInvertNow (its own
   force-hold + late-flip machinery, the standing law); the uncached
   path keeps its own probe. A blanket settle-everywhere would
   re-race the light path's existing guards for no corpse.
3. THE COMPILE LEG's catch (run BEFORE the first push — the
   anti-recycle law held): the settle lambda's `Tab at` shadowed the
   heal lambda's `Tab at` — the settle scheduling deepened the lambda
   nesting by one level and javac rejects the shadow across lambda
   scopes — renamed `ta` (the gate/probe guard pins updated with it).
4. THE RECYCLE (the env class): the whole tree restored from the
   remote (wip/v1437 at 9015b0f — the brain's brief was already
   there); the toolchain re-grafted via setup_toolchain.sh (JDK +
   Gradle + SDK in one pass); the Robolectric android-all jar
   re-seeded through the Aliyun mirror (the exact 150,646,262 B i6
   jar the MAINTAINER names) -> 97/0/3 first try; the keystore
   re-staged from upload/ and the LEGACY password verified the pinned
   cert (the rotated file value STALE the third round running); the
   .gradle-home SURVIVED the recycle with STALE 8.9 transforms (the
   beta56 P1b corpse repeated — purged the whole caches/8.9, the
   first re-resolve then ran clean).
5. THE TAG: the tag phase ran NATURALLY (no pre-stamped 'tag' stage)
   — v1.4.37-beta57 created at the wip head e92bca1 and pushed BEFORE
   the release creation; GitHub's release creation found the tag
   already on the remote (no auto-create at main's tip — the beta56
   tag-at-main corpse class did NOT recur; ls-remote verified after
   the publish).
6. THE RUN: release.sh ran its full ladder in ONE natural pass
   (exit 0; no stage-stamp resumes — the uncommitted-changes and
   GradleWorkerMain catches of the beta56 round did not recur; a
   clean .gradle-home + the fresh toolchain held through gates ->
   smoke -> build -> tag -> dual publish -> verifies).
7. THE GATE RE-POINTS (the ladder's own standard work, all dated):
   test_v1476's section B + dark_verdict_probe_beta56's Part B
   re-pointed to the settle shape — the window widened 9000->16000
   (the settle's comment block grew the region past the old edge —
   the beta56 round's own 900->2000 precedent), the re-probe now
   rides INSIDE the postDelayed settle, the override leg renamed
   settle-force; v1476's version pins slid via the standing sweep
   (repin_gates_1477: 150 files, idempotence verified — the second
   run repins 0); NOTHING semantic changed; every re-pointed gate
   GREEN in the ladder run.
8. THE SWEEP-DOCSTRING COSMETIC DEBT (observed, NAMED for the
   diagnostics round): the older repin_gates_* docstrings + a few gate
   MESSAGE labels carry an ACCUMULATED version-chain mangle
   ("1.4.37-beta57-beta57-beta56-...-beta25") — each round's
   paired-shape replace appends one suffix to any label that already
   carried a chain (it started rounds back; this round's sweep
   continued the pattern). The ASSERTIONS are untouched (the
   118-rung ladder's 0 failures is the proof; the mangle lives in
   prose only). The cleanup rides the diagnostics round with the
   MAINTAINER compression debt (the file is 317 KB vs the 60 KB law —
   still named, still parked).
9. THE PROBE's honest sim: the fake-clock door simulation's POLICY
   is DETECTED from the live Java (immediate vs settle) — the RED run
   on the beta56 worktree runs the immediate policy and SHOWS the
   double-invert corpse; the 2.5 s heal + the late-flip are NOT
   simulated (static-pinned instead: the heal's `}, 2500);` + the
   settle-force leg's `darkInvertNow(rw, rhost)` whose own late-flip
   is the standing net). The fake clock is PER-SITE (the cross-site
   `now` leak was caught and fixed during the round — the still-light
  /github cases decided at t=3000, the leftover clock from the
   previous site's loop).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta58 = TC icon scroll/lay-out sync (the beta55 regression — the
owner's own next-brief ask; + the chess.com tccap=338 over-cap churn);
beta59 = inversion speed; beta60 = element-picker; the version-stamp
fix + the MAINTAINER compression + the sweep-docstring cleanup ride a
diagnostics round. Blur DROPPED (the owner).
