#!/usr/bin/env python3
"""build_handback_beta86.py — anchor-slices the beta86 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:70]
    b = src.find(end, a + len(start))
    assert b > a, "end anchor not found: " + end[:70]
    return src[a:b]


FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
TV = rd("scripts/test_v1507.py")
PRB = rd("scripts/instant_load_probe_beta86.py")

s_sets = slice_between(FE, "    /** v1.4.37-beta86 (P0-2) — THE EXPLICIT TIER SETS",
                       "    public static boolean presetListOn(String preset, String key) {")
s_window = slice_between(FE, "    /** v1.4.37-beta86 (P0-1) — THE PRESET WINDOW",
                         "    private static final Runnable reloadRun = new Runnable() {")
s_catalog = slice_between(FE, "     *  v1.4.37-beta86 (P0-2) — ULTRA DERIVES THE FULL CATALOG TOO",
                          "    /** v1.4.37-beta72 (uBlock round) — THE uBLOCK HOST COVER:")
s_guard = slice_between(FE, "    /** v1.4.37-beta86 (P0-3) — THE ULTRA PLAYER GUARD",
                        "    /** v1.4.37-beta23 (P2) — the four DNS-grade legs")
s_fullready = slice_between(FE, "    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOCUMENT FULL-READY WAIT",
                            "    /** Build lists on a background thread.")
s_kick = slice_between(FE, "    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK: fire the pending",
                       "    public boolean awaitFullReady(long maxMs) {")
s_covers = slice_between(FE, "        // v1.4.37-beta86 (P0-2 + P0-3) — THE COVER SET RIDES ULTRA TOO",
                         "        {")
s_adblock = slice_between(BA, "        // v1.4.37-beta86 (P0-1) — THE ULTRA SHEET NEVER BUILDS ON",
                         "    /** v1.4.37-beta98 — saved element zaps for a page")
s_prewarm = slice_between(BA, "    /** v1.4.37-beta86 (P0-1) — THE COSMETIC PREWARM",
                         "    /** v1.4.37-beta86 (P0-1) — THE PREWARM LATE LEG")
s_lateleg = slice_between(BA, "    /** v1.4.37-beta86 (P0-1) — THE PREWARM LATE LEG",
                         "    /** v1.4.37-beta98 — saved element zaps for a page")
s_fullwait = slice_between(BA, "                        // v1.4.37-beta86 (P0-4) — THE FIRST-DOCUMENT",
                          "                        armCosmeticDocStart(view, url);")
s_pagecss = slice_between(BA, "                // v1.4.37-beta86 (P0-4) — THE BRIDGE'S BOUNDED FULL-READY",
                          "                String css = adblockCssFor(host, base);")
s_onereload = slice_between(BA, "            // v1.4.37-beta86 (P0-1) — THE ONE POST-PARSE RELOAD",
                           "            java.util.List<Tab> live = new ArrayList<>();")
s_phoenix = slice_between(MCS, "        /** v1.4.37-beta86 (P0-5) — THE BOUND TAB replaces the position",
                         "        @Override\n        public boolean shouldOverrideUrlLoading")
s_startguard = slice_between(MCS, "            // v1.4.37-beta86 (P0-5) — the BOUND tab + the http guard",
                            "        @Override\n        public void onPageCommitVisible")
s_visitguard = slice_between(MCS, "            // v1.4.37-beta86 (P0-5) — the BOUND tab + the http guard (this",
                            "        @Override\n        public android.webkit.WebResourceResponse")
s_heal = slice_between(TM, "    /** v1.4.37-beta86 (P0-5) — THE BLANK-HOME RESTORE HEAL",
                      "    /** v1.4.37-beta4 (P7) — THE STREAMING METADATA PASS")
s_rungA = slice_between(TV, 'print("A. P0-1 PRESET LIVE-APPLY (no restart, no stall, no crash)")',
                        'print("B. P0-2 MONOTONIC TIERS + ULTRA = uBlock FULL + content-integrity")')
s_probeA = slice_between(PRB, 'print("== A. P0-1 THE PRESET LIVE-APPLY ==")',
                         'print("== B. P0-2 MONOTONIC TIERS + ULTRA = uBlock FULL ==")')

HB = """# HANDBACK.md — v1.4.37-beta86 (the iron-out round part 1 — stability +
correctness: preset live-apply, monotonic tiers, the ultra player
guard, first-frame readiness, the home-blank corpse — the brain's
review channel)

THE ROUND (the task book of 2026-12-27, base beta85 vc232): THE
IRON-OUT ROUND was split per the task book's own clause — beta86 =
P0 stability/correctness (this round), beta87 = feel (the follow-up;
BOTH fully gated, never half). THE LOOP LAW ran its full course (three
consecutive clean reviews; the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 233 / "1.4.37-beta86" — THE SIXTH GITHUB-BUILT BETA. The
  code+gates commit 784c9de1 PUSHED to wip/v1437 (ecb9126b..784c9de1;
  main UNMOVED). The tag v1.4.37-beta86 pushed at 784c9de1; the CI run
  52082211749 at the tag (the publish trail rides the P3 record once
  green: SOURCE + RELEASES prerelease=true BOTH, /latest keeps v1.4.36,
  the asset sha256 the download-backs name).
- THE LOCAL EVIDENCE (all on this tree, this session): the FULL ladder
  185 commands, 183 GREEN + THE 2 IDENTICAL-ON-PRISTINE environmental
  failures (test_sitewipe + test_reloadgate — the canonical-path
  /home/z/my-project/bolt-browser class, documented since beta84;
  verified failing identically on the pristine beta85 worktree; the
  CI's symlink staging covers them — the BOLT_TEST_BASE differential
  covers test_fs); THE COMPILE LEG: compileDebugJavaWithJavac + Kotlin
  BUILD SUCCESSFUL (it caught the BUILTIN_KEYS duplicate — fixed in
  code); assembleRelease BUILD SUCCESSFUL, APK 2,875,763 B under the
  3,000,000 B law (HEADROOM 124,237 B; the byte count coincides with
  beta85's APK but the sha256 DIFFERS — the added source minified
  within the same alignment envelope), the signer cert PINNED
  (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460
  82938ae4 EXACT), the local sha256 6601c6c4fbfe0d2fe1e5f09223f0aefc3a
  325e722c308bbf2cdb7c067a4888fe; ROBOLECTRIC TALLY tests=98 failures=0
  errors=0 skipped=3 (the exact baseline;
  scripts/v1437b86/robolectric_tally.txt); the changed-area checks GREEN
  (check_js, test_media_hook.js, picker, beta97/98/99, shield_compat,
  the side gates — ladder commands [180..185]); SECRET GATE CLEAN.
- THE KEYSTONE INVARIANTS (the twenty-eighth straight round): the
  keystore file SHA-256 0eadc7c27a60a8f72a7b4fd54fd590a49e12aeaae42b
  658ee0f5f370edec3948 EXACT; the LEGACY store password opens the
  store (keytool, alias bolt) while the rotated offline-file value
  FAILS AGAIN — the store-password rotation question stays OPEN for
  the maintainer (the cert is the invariant).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta86 — RED 26 failures on
  the pristine beta85 worktree at ecb9126b (the transcript
  scripts/v1437b86/red_ironout_probe.txt — re-run with the FINAL
  instrument, the count from the transcript) / GREEN on this tree.
- THE SWEEP: repin_gates_1507 — 154 files re-pointed 232/1.4.37-beta85
  -> 233/1.4.37-beta86, IDEMPOTENT (the second run repins 0), the F-run
  family re-pointed onto instant_load_probe_beta86 (test_v1502 +
  test_v1503 + test_v1504 + test_v1505's H5 + test_v1506's F10 — the F10
  pair's FIRST SHAPE WAS WRONG (the os.path.join two-line form; the
  pass-1 catch — the sweep was edited + re-run), NO About-index slide
  (the STABLE-ONLY law), the sweep FREEZES 1421..1506 and its own
  family.
- THE DATED RE-POINTS (the standing method, 13 files): the explicit
  FAST_SET moved the fast tier's pinned literals — v1484 + v1487 +
  v1488 + v1489/1490/1491/1492/1493 + preset_probe_beta63 +
  recovery_probe_beta66 re-pointed onto the set form with dated notes
  (the LAW unchanged: fast still carries EasyList from page 1 — the
  body reads the set); v1483's fetchMissingAsync window widened
  [:1200] -> [:1700] (the ultra-catalog join grew the block).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### FilterEngine — the explicit tier sets (P0-2)

```java
""" + s_sets + """```

### FilterEngine — the reason-aware coalesce window (P0-1)

```java
""" + s_window + """```

### FilterEngine — ultra derives the full catalog (P0-2)

```java
""" + s_catalog + """```

### FilterEngine — the covers ride ultra beside the guard (P0-2 + P0-3)

```java
""" + s_covers + """```

### FilterEngine — BOLT_PLAYER_GUARD (P0-3)

```java
""" + s_guard + """```

### FilterEngine — fullReady + awaitFullReady (P0-4)

```java
""" + s_fullready + """```

### FilterEngine — the first-doc kick (P0-4; the pass-1 catch)

```java
""" + s_kick + """```

### BrowserActivity — the ultra sheet never builds on a caller thread (P0-1)

```java
""" + s_adblock + """```

### BrowserActivity — the cosmetic prewarm (P0-1)

```java
""" + s_prewarm + """```

### BrowserActivity — the prewarm late leg (P0-1)

```java
""" + s_lateleg + """```

### BrowserActivity — the first-document full-ready wait, tier-scoped (P0-4)

```java
""" + s_fullwait + """```

### BrowserActivity — the pageCss bridge's bounded wait (P0-4)

```java
""" + s_pagecss + """```

### BrowserActivity — the one post-parse reload (P0-1)

```java
""" + s_onereload + """```

### MediaControlService — PhoenixClient binds the tab by identity (P0-5)

```java
""" + s_phoenix + """```

### MediaControlService — the http-only guard on onPageStarted (P0-5)

```java
""" + s_startguard + """```

### MediaControlService — the http-only guard on doUpdateVisitedHistory (P0-5)

```java
""" + s_visitguard + """```

### TabManager — the blank-home restore heal (P0-5)

```java
""" + s_heal + """```

## (4) THE PROOF INSTRUMENT

- rung #179 test_v1507, wired in release.sh after test_v1506 (the
  extraction: 185 commands), section A pins the live-apply (the short
  window + the ultra off-caller-thread law + the prewarm + the one
  post-parse reload + the in-flight skip), B the monotone sets + the
  ultra catalog/covers + content-integrity, C the player guard (the
  rules + the parse site + allow-precedes-block + the ad_break
  fixture), D the first-frame readiness (fullReady + the bounded waits
  + the kick + the fast tier scope), E the phoenix identity binding +
  the heal, F the stamp + the wiring + the probe:

```python
""" + s_rungA + """```

- instant_load_probe_beta86 (the RED-26-on-pristine-beta85 instrument),
  section A:

```python
""" + s_probeA + """```

## (5) THE OWNER STEPS (the acceptance reads)

1. Install beta86 OVER beta85 in place (the same cert; the update
   installs clean).
2. THE LIVE-APPLY READ — open the Shield sheet, drag the pill between
   tiers: the sheet STAYS OPEN (the beta85 law), the visible page
   reloads ONCE shortly after you let go ("preset apply reload-once"
   in the DevLog) and the new level's blocking applies WITHOUT an app
   restart; rapid back-and-forth does not stall or crash; at ULTRA a
   page load no longer freezes while the sheet builds ("cosmetic
   prewarm host= ..." replaces the stall).
3. THE ULTRA READ — set Ultra: the catalog (uBlock Origin lists +
   AdGuard Base + HaGeZi Multi Ultimate) fetches on the first switch
   ("filters" downloads); YouTube PLAYS FIRST LOAD at ultra (the
   player guard); ads still lose (the tester's ad rows).
4. THE MONOTONIC READ — the tester's first read after a RESTART rides
   the full build ("filters fullwait host= ms= ok=1"; ok=0 names an
   expiry honestly); the block score never reads balanced above
   strong.
5. THE HOME-BLANK READ — restart the browser with media playing (the
   phoenix path): no home tab turns into a blank about:blank page; a
   tabs.json already poisoned by the pre-beta86 builds heals to the
   home view on the FIRST restart under beta86.
6. Export the DevLog after a day of use — the diag lines this round
   rides: "filters coalesce ... window=short|long", "filters fullwait
   host= ms= ok=", "filters heavy warm fire trigger=firstDoc",
   "cosmetic prewarm ...", "preset apply reload-once", the app-start
   line stamps 1.4.37-beta86 vc233.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

DISAGREEMENTS (each with evidence):
1. THE "WARM CACHE" IS A NAMED FOLLOW-UP, NOT THIS ROUND. The task
   book offers "warm cache / awaitReady" for the cold-lag; a TRUE
   warm cache (a serialized parsed Build restored at cold start)
   needs its own round — the AhoCorasick payload re-linking, the
   versioning, the integrity law. The SHIPPED half is the
   awaitReady-family: the first-doc kick + the bounded awaitFullReady
   + the tier scope — the cold first read never rides a partial
   build, and the wait ENDS the moment the full build lands (the
   publish monitor). The named follow-up rides the roadmap.
2. THE FAST TIER OPTS OUT OF THE FIRST-FRAME WAIT (the task book says
   "lists ready before first paint" without naming the tier): waiting
   for easylist at fast would break the standing "fast keeps beating
   Via" law (beta67's first-paint trigger IS the fast tier's design).
   Fast keeps its instant first paint; every protection tier
   (balanced/strong/ultra/custom) kicks + waits. Recorded as the
   honest tier scope, not a silent cut.
3. THE 2755ms SYNC REBUILD IS THE ULTRA CLASS. The bounded tiers'
   sync builds (0/32/96 KB budgets) are sub-frame and keep building
   synchronously (the first-frame capability's cache-hit path needs
   them); ONLY the uncapped ultra walk moved to the background
   prewarm. If the field still names a stall at a bounded tier, the
   diag line ("cosmetic prewarm"/"theme arm") will name it and the
   bounded-sync law moves next round — no blind fix now.
4. THE ULTRA-CATALOG FETCH CORPSE (the loop's own pass-1 find, not
   the book's): the book said "import the UBLOCK_* covers under
   ultra" but fetchMissingAsync gated its catalog legs on
   "ublock".equals(preset) — under ULTRA the files would NEVER fetch
   and the parse would ride empty legs silently (ultra = strong-only,
   the exact broken-ladder corpse the round set out to kill). BOTH
   legs (the missing-check + the worker's fetch loop) now join ultra.
5. THE WAVE-2 DEAD-WAIT CORPSE (pass 1): the book's "awaitReady
   before first inject" would have dead-waited the full bound —
   the heavy wave by LAW starts only AT the first paint, so a
   request-time wait had nothing to wait for. The first-doc kick
   (fires the wave at the request) is the missing half the book did
   not name; without it the fix would have ADDED a 5s cold-start
   delay to every protection-tier load.

THE LOOP'S CATCHES (three passes; each pass's finds):
- PASS 1 (the whole-diff review): the ultra-catalog fetch corpse
  (disagreement 4); the wave-2 dead-wait (disagreement 5); the sweep
  F10 pair's wrong os.path.join shape; the A4 pin's window literal.
- PASS 2 (the compile leg — the gates' blind spot): the BUILTIN_KEYS
  duplicate (my new array collided with the engine's own
  line-1122 declaration; the original kept, mine removed — the
  comment now names the single source).
- PASS 3 (the ladder + the artifact): the era-rung drift family — 13
  dated re-points (the explicit FAST_SET moved the pinned literals);
  the environmental pair verified IDENTICAL on the pristine tree;
  the probe re-run RED-26 with the FINAL instrument after the D4/D5
  additions (the first transcript's 24 retired honestly).

## (7) THE ROADMAP

- THE BETA87 ROUND (the split's second half, feel, fully gated): the
  slider's tier colors + the sensitivity/tap-commit/same-level no-op
  laws, the press-feedback linger, the notif next/prev (next/previous
  VIDEO, not ±10s) + the metadata refresh hardening, the settings
  search indexing, the SponsorBlock retirement (the feature + its
  rows + its gates), the container cookie isolation hardening + the
  border-in-group law.
- THE WARM-CACHE ROUND (named, disagreement 1): the serialized parsed
  Build restored at cold start (the AhoCorasick re-link design + the
  versioning + the integrity law).
- THE STORE-PASSWORD ROTATION QUESTION (standing, the offline file vs
  the store; the cert is the invariant — the maintainer decides).
- THE TWO STANDING OWNER DECISIONS (unchanged): the .so ABI set
  (81,572 B) + the git-history purge at c8cf8a0.
- The OfflinePages batch stays the named candidate round.
"""

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf-8").write(HB)
print("HANDBACK.md written: %d bytes" % len(HB))
