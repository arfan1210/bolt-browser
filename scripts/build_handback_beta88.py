#!/usr/bin/env python3
"""build_handback_beta88.py — anchor-slices the beta88 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim.
The publish-trail constants live at the top — this P3 run fills them
from the finished CI legs."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- the publish trail (this round's own verify legs; edit + re-run) ----
TRAIL = {
    "source_id": "499597816",
    "releases_id": "499597877",
    "asset_sha": "88595d71b3fb1f88865ae2c8945457b5a526bf467b06cb628a4d8de497aa0a35",
    "green_run": "52116534120",
    "gate_slice": "187",
}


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
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
TV = rd("scripts/test_v1509.py")
PRB = rd("scripts/instant_load_probe_beta88.py")

s_sets = slice_between(FE, "    /** v1.4.37-beta86 (P0-2) — THE EXPLICIT TIER SETS",
                       "    /** the preset's generic-sheet budget")
s_arms = slice_between(FE, "    /** v1.4.37-beta86 (P0-2) — the tiers' full universe IS",
                       "    /** the preset's generic-sheet budget")
s_catalogon = slice_between(FE, "    /** v1.4.37-beta72 (uBlock round) — THE CATALOG DERIVATION",
                            "    /** v1.4.37-beta72 (uBlock round) — THE uBLOCK HOST COVER")
s_cache = slice_between(FE, "    // v1.4.37-beta88 (Round 1.1) — THE PRE-COMPILED TIER SETS",
                        "    /** v1.4.37-beta37 (P8) — the list-state fingerprint")
s_swap = slice_between(FE, "    /** v1.4.37-beta88 — THE INSTANT TIER SWAP",
                       "    /** v1.4.37-beta88 — the singleton-load flag")
s_precomp = slice_between(FE, "    /** v1.4.37-beta88 — THE IDLE PRE-COMPILE SCHEDULER",
                          "    /** v1.4.37-beta88 — compile ONE pill tier's build OFF THE LIVE")
s_compile = slice_between(FE, "    /** v1.4.37-beta88 — compile ONE pill tier's build OFF THE LIVE",
                          "    /** v1.4.37-beta37 (P8) — the list-state fingerprint")
s_loadrec = slice_between(FE, "            // v1.4.37-beta88 (Round 1.1) — THE TIER-BUILD RECORD + THE IDLE",
                          "            // v1.4.31 — every rebuild invalidates the cosmetic CSS cache keys")
s_latch = slice_between(FE, "        // v1.4.37-beta88 — the parse-in-flight latch",
                        "        sPreset = preset(c);")
s_guard = slice_between(FE, "        // v1.4.37-beta88 (Round 1.1) — THE PLAYER GUARD'S OWN BRACE",
                        "        {\n            // v1.4.37-beta31 (P5) — THE PARSE-ORDER LAW")
s_guardset = slice_between(FE, "    /** v1.4.37-beta86 (P0-3) — THE ULTRA PLAYER GUARD",
                           "    /** v1.4.37-beta23 (P2) — the four DNS-grade legs")
s_catbrace = slice_between(FE, "            // v1.4.37-beta88 (Round 1.1, dated supersedes the beta87\n            // \"ultra/ublock/custom\" half)",
                           "            // custom downloaded lists")
s_commit_pill = slice_between(BA, "    protected void applyShieldDetent(int d) {",
                              "    protected void showInspectorDialog(String json) {")
s_commit_picker = slice_between(FLA, "            // v1.4.37-beta88 (Round 1.1) — THE INSTANT SWAP FIRST (the same",
                                "            refresh();")
s_sweepretire = slice_between(BA, "            // v1.4.37-beta88 (Round 1.1) — THE POST-PARSE RELOAD-ONCE",
                              "            java.util.List<Tab> live = new ArrayList<>();")
s_rung_doc = slice_between(TV, 'print("F. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")',
                           'print()\nif FAILS:')
s_probe_doc = slice_between(PRB, "The round (the owner's task book of 2026-12-27, Round 1.1):",
                           '"""')

HAND = """# HANDBACK.md — v1.4.37-beta88 (Round 1.1: the tier shrink, the
pre-compiled instant swap, the YouTube ultra/strong whitelist, the
memory bounds — the brain's review channel)

THE ROUND (the owner's task book of 2026-12-27, "Round 1.1", base
beta87 vc234 — "instant + small + no crash"). THE LOOP LAW ran its
full course (the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 235 / "1.4.37-beta88" — THE EIGHTH GITHUB-BUILT BETA,
  LIVE: SOURCE {source_id} + RELEASES {releases_id} (prerelease=true
  BOTH, the order held), APK 2,875,759 B under the 3,000,000 B law
  (HEADROOM 124,241 B — the local build's own line; the CI is the
  builder of record), the asset Bolt-v1.4.37-beta88.apk with the
  sha256 {asset_sha} IDENTICAL on both repos' download-backs AND the
  signer cert PINNED on BOTH downloaded-back APKs (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT — the P3 verify leg's own downloads); /latest keeps v1.4.36 on
  BOTH; main UNMOVED (bolt-browser 3db44398). THE GREEN RUN
  {green_run} at the tag v1.4.37-beta88 = the head c28511ca (the P2c
  corpse-capture commit atop the code+gates commit b1039596 PUSHED to
  wip/v1437; THIS P3 commit carries the records you are reading).
  THE CORPSE RUN 52114806452 (run 1, at b1039596): died at the
  Robolectric smoke with 98 tests completed + 98 failed in ~15 s,
  NOTHING published; the -q log ate the per-test causes and the
  step's set-e shape never reached its own tally — the P2c commit
  added the failure-path capture (the first per-test XML cause, both
  workflow copies + the release.sh mirror); run 2's clean 98/0/0/3
  on a fresh runner NAMED run 1's class: the android-all runtime
  fetch transient (the beta87 P2b corpse class met on the CI side —
  the ephemeral runner re-fetches the jar every run): the cert pins FIRST, GATE SLICE
  [1..{gate_slice}] ALL GREEN (rung #181 = test_v1509; the extraction:
  {gate_slice} commands), the ROBOLECTRIC TALLY 98/0/0/3, the
  live-version guard OK, the /latest law OK, the runner's own
  download-backs OK, the secret gate CLEAN.
- THE LOCAL EVIDENCE (scripts/v1437b88/): the FULL ladder {gate_slice}/
  {gate_slice} ALL GREEN (three slices, zero failures — the count from
  scripts/.gate-results.txt); compileDebugJavaWithJavac +
  compileDebugKotlin BUILD SUCCESSFUL (the leg caught the long->int
  swap corpse — fixed in code); assembleRelease BUILD SUCCESSFUL (APK
  2,875,759 B, HEADROOM 124,241 B, the local sha256
  5da651ced78399e8d9b3c081e8189fa87c6e2fc6bc647923be226bfe0e5d7b12,
  the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline;
  scripts/v1437b88/robolectric_tally.txt — the results-XML tally, the
  workflow's own counting).
- THE KEYSTONE INVARIANTS (the thirtieth straight round): the keystore
  file SHA-256 0eadc7c2...edec3948 EXACT; the LEGACY store password
  opens the store (keytool, alias bolt) while the rotated offline-file
  value FAILS AGAIN — the store-password rotation question stays OPEN
  for the maintainer (the cert is the invariant).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta88 — RED 26 failures on
  the pristine beta87 worktree at ae3a75b7
  (scripts/v1437b88/red_shrink_swap_probe.txt — the count from the
  transcript), GREEN on the shipping tree.
- THE MEASURED LADDER (the repo fixtures, net rules — the shrink's own
  numbers, asserted by the rung): fast 71,073 (unchanged — "as
  today") / balanced == strong 77,551 (fast + agcookie; NO hz) /
  ultra 134,555 + the UBLOCK_* covers 3,359 = 137,914 (inside the
  owner's own 100-150K band). THE RETIRED GIANTS: hzpro 233,781 +
  the catalog pair 306,402 (adguardbase 33,955 + hageziult 272,457)
  — the 6-8 s parse class (strong ~367K / ultra ~677K) and the 527MB
  PSS read are dead at every pill tier.
- THE TIER LADDER INTERPRETATION (recorded — the owner's bands admit
  exactly one monotone reading): "strong ~70k" + "ultra 100-150k" +
  the beta86 ⊆ law forced easyprivacy OUT of balanced/strong and INTO
  ultra (strong + the covers alone reads 80,910 — below the owner's
  own band; + ep reads 137,914 — inside it). balanced == strong in
  SET (the ~70K squeeze); their difference rides the runtime gates
  (the 32 KB grouped sheet + procedural OFF vs the 96 KB sheet +
  procedural ON + the player guard). The ⊆ assertions are over the
  arrays (equality included).
- THE HONEST PROTECTION MOVES (named, never silent): balanced/strong
  LOSE easyprivacy (57,004 net — the tracker leg rides
  ultra/custom/ublock; agurltrack — the mobile tracker family —
  still rides EVERY tier through fast); the pill tiers IGNORE the
  catalog rows' opt-in switches entirely (the owner's own device
  carries the opted-in pair — honoring the toggle at the pill tiers
  would re-create the 448K-rule / 527MB class at the very tier the
  shrink targets; the custom tier keeps the user's full control and
  the picker row names the real ride).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### (3a) FilterEngine — the shrunk tier sets + the honest arms (F-1)

```java
{s_sets}```

```java
{s_arms}```

### (3b) FilterEngine — the catalog scope: ultra derives NOTHING (F-1)

```java
{s_catalogon}```

### (3c) FilterEngine — the parse-site catalog brace (ublock derived + custom explicit only)

```java
{s_catbrace}```

### (3d) FilterEngine — the compiled-set cache (F-2/F-5: the TierBuild, the key, the bound)

```java
{s_cache}```

### (3e) FilterEngine — THE INSTANT TIER SWAP (F-2: the atomic swap + the threading law)

```java
{s_swap}```

### (3f) FilterEngine — the idle pre-compile (F-2: ONE spare pass, background, gated)

```java
{s_precomp}```

### (3g) FilterEngine — the off-live compiler (the scratch walk; loadInner's mirror)

```java
{s_compile}```

### (3h) FilterEngine — the record at every full publish (the missing-file + automaton-freshness guards) + the parse-in-flight latch

```java
{s_loadrec}```

```java
{s_latch}```

### (3i) FilterEngine — the player guard's own brace (F-4: strong+ultra)

```java
{s_guard}```

### (3j) FilterEngine — the guard set + the titles-feed allow (the beta86 set + the beta88 NEXT rule)

```java
{s_guardset}```

### (3k) BrowserActivity — the pill's commit door (F-2: swap FIRST, the debounced parse only on a miss)

```java
{s_commit_pill}```

### (3l) FilterListsActivity — the picker's commit door (the same swap-first law)

```java
{s_commit_picker}```

### (3m) BrowserActivity — the sweep's retirement note (the beta86 reload-once leg RETIRED by the owner's order)

```java
{s_sweepretire}```

## (4) THE PROOF INSTRUMENT

### (4a) the rung (test_v1509, section F — the wiring + the RED transcript + the probe)

```python
{s_rung_doc}```

### (4b) the probe (instant_load_probe_beta88 — RED-on-pristine-beta87 / GREEN-on-this-tree)

```python
{s_probe_doc}```

## (5) THE OWNER STEPS (the acceptance reads)

- THE SWITCH READ: drag the pill 20x rapidly — no stall, no crash, no
  queued parse; the field diag's "preset swap instant tier=... gen=...
  rules=..." lines name the O(1) switches; a FIRST-ever commit to a
  tier may show ONE debounced parse (the "filters coalesce reason=
  preset" + the ready line) — every commit after that swaps; the
  "preset precompile tier=... (idle spare)" line names the background
  spare build landing after a publish.
- THE LIVE-APPLY READ: the level applies BOTH directions without a
  restart; NO auto-reload fires after a commit (the beta86
  "preset apply reload-once" line is GONE) — the visible change rides
  the immediate cosmetic re-inject + the next MANUAL load; the pill's
  sheet stays open; the ad-score tester reads the new tier on a fresh
  manual load at both directions.
- THE PARSE READ: a cold start's first read paces the ~1 s core
  ("stage=core"); strong's full publish is the ~70K class (the weight
  line names el/am/pl/au/ak/ac — NO hz leg); the PSS stays sane (the
  ready line's pss= reads well under the beta87 333MB class); no
  trim storms.
- THE ULTRA/STRONG YOUTUBE READ: at ultra AND strong, YouTube videos
  AND titles load FIRST TRY (the player?/get_watch?/next? innertube
  calls + the /s/player/ scripts + the videoplayback stream paths are
  @@-allowed, domain=youtube.com-scoped — the tester's ad rows keep
  losing).
- THE CATALOG READ: the Filter Lists picker's catalog rows read
  "rides in Custom + uBlock tiers only"; a custom-tier user's opt-ins
  keep parsing there; the pill's four stops parse none of them.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

- THE TIER-LADDER READING (the task book's own numbers admit one
  monotone ladder): "strong≈fast+am+au+ac (~70k)" — am/au already
  ride fast ("as today"), so the named set is exactly fast+ac =
  77,551; "ultra=strong+UBLOCK_* covers (~100-150k)" — the formula
  alone reads 80,910, BELOW the task book's own band; easyprivacy at
  ultra is the only reading that fills it (137,914). Recorded with
  the measurement table in section 2; the balanced==strong set
  squeeze is named honestly (the gates differentiate).
- THE CATALOG OPT-INS: the task book says "DEFAULTS" — but the
  owner's device CARRIES the pair enabled, so honoring the toggle at
  the pill tiers would defeat the shrink on the very device that
  reported it. The pill tiers parse NONE; custom keeps full control.
- THE "active + spare" BOUND IS FOLLOWED LITERALLY (2 slots). A
  third-tier switch is ONE ~1-2.5 s background parse that re-fills
  the spare (never a queued ladder); every A<->B pair the user is
  actually switching between stays O(1).
- THE BETA86 RELOAD-ONCE RETIREMENT (the task book's own order:
  "NO delayed `preset apply reload-once`, NO auto-refresh wait") —
  the era rungs re-point dated (test_v1507 A9-A11, test_v1508
  D4/D6); the beta81 master-crossing immediate reload KEEPS its own
  law (a different door).
- THE LOOP'S CATCHES (the passes' own record): (1) sPreset is
  STATIC — the scratch compiler's first draft wrote it and would have
  corrupted the live runtime preset; caught in the source-review pass
  (the scratch NEVER writes static state now). (2) the swap's first
  draft took the load() monitor on the UI thread — a background
  parse would freeze the pill (the 20x ANR class); replaced with the
  parseInFlight decline + the beta87 supersede-skip cover. (3) the
  ac-freshness guard (a failed automaton drain must never pair an
  old automaton with a new cached Build). (4) the compile leg caught
  the long->int genBefore corpse. (5) the test_v1507 B1 pin's array
  brace typo (caught by the rung's own run). (6) the probe's RED leg
  crashed on the pristine tree (the cache-region split guard added —
  RED must be a clean FAIL count, never a traceback). (7) the
  fetch-window widen at test_v1483 (the beta88 comment pushed the
  pinned firstLanding literal past the 1700-char seg bound — the
  v1398 window-widening convention). (8) the secret_scan --pre-push
  STDIN lesson (the hook shape blocks on an interactive stdin; run
  it closed).

## (7) THE ROADMAP

- THE FEEL HALF of the iron-out (beta86's P1, still awaiting its
  round): the slider's tier colors + the sensitivity/tap-commit laws,
  the press linger, the notif next/prev, the settings search, the
  SponsorBlock retirement, the container border law.
- THE WARM-CACHE ROUND (the serialized parsed Build restored at cold
  start): the beta88 compiled-set cache is the natural halfway house
  — a cold start could read a serialized Build off disk into the
  cache before the first parse.
- The two standing owner decisions (the .so ABI set — 81,572 B; the
  git-history purge at c8cf8a0); the store-password rotation
  question; the OfflinePages batch.
- THE FIELD READ: the beta88 acceptance list (section 5) — the
  switch/live-apply/parse/YouTube/catalog reads; the next round's
  brief rides its results.
"""

out = HAND.format(
    source_id=TRAIL["source_id"], releases_id=TRAIL["releases_id"],
    asset_sha=TRAIL["asset_sha"], green_run=TRAIL["green_run"],
    gate_slice=TRAIL["gate_slice"],
    s_sets=s_sets, s_arms=s_arms, s_catalogon=s_catalogon,
    s_cache=s_cache, s_swap=s_swap, s_precomp=s_precomp,
    s_compile=s_compile, s_loadrec=s_loadrec, s_latch=s_latch,
    s_guard=s_guard, s_guardset=s_guardset, s_catbrace=s_catbrace,
    s_commit_pill=s_commit_pill, s_commit_picker=s_commit_picker,
    s_sweepretire=s_sweepretire, s_rung_doc=s_rung_doc,
    s_probe_doc=s_probe_doc)

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written: %d B" % len(out.encode("utf8")))
