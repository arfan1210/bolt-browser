#!/usr/bin/env python3
"""build_handback_beta87.py — anchor-slices the beta87 feature regions out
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
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
TV = rd("scripts/test_v1508.py")
PRB = rd("scripts/instant_load_probe_beta87.py")

s_catalog = slice_between(FE, "            // v1.4.37-beta87 — THE CATALOG SCOPE (the owner's perf law,",
                          "            try {\n                org.json.JSONArray custom = p.customLists();")
s_corewave = slice_between(FE, "                // v1.4.37-beta87 — THE CORE WAVE (the owner's perf law",
                           "            jobs.add(new Object[]{text, source});")
s_pgen = slice_between(FE, "    /** v1.4.37-beta87 — THE PRESET GENERATION (the owner's live-apply law,",
                       "    /** v1.4.37-beta37 (P8) — the list-state fingerprint")
s_bumpcall = slice_between(FE, "    public static void bumpPresetGen() {",
                           "    /** v1.4.37-beta37 (P8) — the list-state fingerprint")
s_kick = slice_between(FE, "    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK: fire the pending",
                       "    /** Build lists on a background thread.")
s_supersede = slice_between(FE, "        // v1.4.37-beta87 — THE SUPERSEDE SKIP (the owner's directive 4,",
                            "        bb = null;")
s_fragrelease = slice_between(FE, "                // v1.4.37-beta87 — THE FRAGMENT RELEASE (the owner's",
                              "            } else {")
s_ready = slice_between(FE, "                        // v1.4.37-beta87 — THE STAGE WORD (the core-wave",
                        "        } else {\n            acBuild = null;")
s_sweepclear = slice_between(BA, "            // v1.4.37-beta87 — THE COSMETIC CACHE CLEAR (the owner's",
                             "            // v1.4.37-beta64 — THE TUNNEL SYNCS WITH THE WARM")
s_reloadleg = slice_between(BA, "            // v1.4.37-beta86 (P0-1) — THE ONE POST-PARSE RELOAD",
                            "            java.util.List<Tab> live = new ArrayList<>();")
s_commit_pill = slice_between(BA, "    protected void applyShieldDetent(int d) {",
                              "    protected void showInspectorDialog(String json) {")
s_wait = slice_between(BA, "                                // v1.4.37-beta87 — THE CORE WAIT (the core-wave",
                       "                                if (nowReady) {")
s_asyncfull = slice_between(BA, "                        // on the CORE (the ready wait above — wave 1 carries",
                           "                        armCosmeticDocStart(view, url);")
s_commit_picker = slice_between(FLA, "            // v1.4.37-beta87 — THE PRESET GEN BUMP (the owner's live-apply",
                                "            Fx.toast(this, name + \" — \" + trade);")
s_rung_doc = slice_between(TV, 'print("F. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")',
                           'print()\nif FAILS:')
s_probe_doc = slice_between(PRB, '"""', '"""', ) if False else slice_between(
    PRB, "The round (the owner's task book of 2026-12-27, base beta86 vc233",
    '"""')

HAND = """# HANDBACK.md — v1.4.37-beta87 (the adblock engine perf + live-apply
round: the catalog scoped to the top tier, the core wave, the 5 s
fullwait retired, the preset gen bump — the brain's review channel)

THE ROUND (the owner's task book of 2026-12-27, base beta86 vc233 — the
beta86 roadmap's feel half MOVES to beta88; the owner redirected beta87
to the engine perf + live-apply). THE LOOP LAW ran its full course
(three consecutive clean reviews; the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 234 / "1.4.37-beta87" — THE SEVENTH GITHUB-BUILT BETA,
  LIVE: SOURCE 499434463 + RELEASES 499434558 (prerelease=true BOTH),
  APK 2,875,763 B under the 3,000,000 B law (HEADROOM 124,237 B — the
  runner's own line), the asset Bolt-v1.4.37-beta87.apk (the 256-name
  law) with the sha256 6e62cd2e05fa73c091d16152e29a6d792f1eab89a92e79
  0150b847ea3a85585 IDENTICAL on both repos' download-backs AND the
  signer cert PINNED on BOTH downloaded-back APKs (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT — the beta88 round's PART T re-verified both, byte-identical
  APKs); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser
  3db44398; the releases repo's own main c87a9d2a). THE GREEN RUN
  52095139335 at the tag v1.4.37-beta87 = the head ae3a75b7 (ONE run,
  ZERO corpse runs this round): the cert pins FIRST, GATE SLICE
  [1..186] ALL GREEN (rung #180 = test_v1508; the extraction: 186
  commands), ROBOLECTRIC TALLY 98/0/0/3 (the workflow's own tally
  line), the live-version guard OK, the /latest law OK, the runner's
  download-backs OK (md5 0d7a40c502a04284da7be98b19684c5a both), the
  secret gate CLEAN. The code+gates commits (f598779d P1+P2 + ae3a75b7
  P2b) PUSHED to wip/v1437; THIS P3 commit carries the records you are
  reading.
- THE LOCAL EVIDENCE (the P2b record): the FULL ladder 186/186 ALL
  GREEN — including the environmental pair (test_sitewipe/
  test_reloadgate) GREEN for the first time locally (the canonical-path
  symlink — the CI's own staging method); compileDebug +
  assembleRelease BUILD SUCCESSFUL (APK 2,875,763 B, headroom 124,237
  B, the signer cert PINNED); ROBOLECTRIC 98/0/0/3
  (scripts/v1437b87/robolectric_tally.txt — the exact baseline).
- THE KEYSTONE INVARIANTS (the twenty-ninth straight round): the
  keystore file SHA-256 0eadc7c2...edec3948 EXACT; the LEGACY store
  password opens the store while the rotated offline-file value FAILS
  AGAIN — the store-password rotation question stays OPEN for the
  maintainer (the cert is the invariant).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta87 — RED 20 failures on
  the pristine beta86 worktree (scripts/v1437b87/red_perf_probe.txt —
  the count from the transcript), GREEN on the shipping tree.
- THE HONEST TRADE (the round's own scope admission, recorded): the
  beta86 score-100 full-build first read retired WITH the owner's
  order — a cold first read at strong now rides the ~71K-rule core
  (the ~1 s class); wave 2 lands mid-page. The owner's words govern:
  "REMOVE the 5s filters fullwait blocking first paint. Readiness
  async: first-frame CSS immediate, network gate ready before first
  subresource without blocking navigation."
- THE MEASURED FIXTURES (the weight round's own numbers, re-read this
  round): adguardbase 33,955 + hageziult 272,457 net rules (the 306K
  "300k catalog" pair); the fast4+easylist core = 70,737 net +
  ~24K cosmetic selectors; strong's own built-ins ~367K (hzpro
  233,781 + easyprivacy 57,004 + the core) — the 10 s parse class the
  catalog scope cut back to ~367K, the REMAINING corpse beta88's
  shrink round kills (hzpro out of strong/ultra: strong ~70K class).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### (3a) FilterEngine — the catalog scope (D1: the catalog rows parse ONLY under ultra/ublock/custom; balanced/strong/fast parse NONE)

```java
{s_catalog}```

### (3b) FilterEngine — the core wave (D2: wave 1 == the FAST_SET at every protection tier; fast/ublock byte-identical)

```java
{s_corewave}```

### (3c) FilterEngine — the preset generation + the bump door (D3: `coalesce skip=unchanged` never skips a commit)

```java
{s_pgen}```

```java
{s_bumpcall}```

### (3d) FilterEngine — the first-doc kick + the fullwait retirement comment (the kick outlives its wait)

```java
{s_kick}```

### (3e) FilterEngine — the supersede skip (D4: a state-moved parse abandons; the floor exempt)

```java
{s_supersede}```

### (3f) FilterEngine — the fragment release (D4: the merge peak bounds)

```java
{s_fragrelease}```

### (3g) FilterEngine — the ready line's stage word (the core wave honestly names itself)

```java
{s_ready}```

### (3h) BrowserActivity — the sweep's cosmetic cache clear (D3: every publish kills the dead-generation sheets)

```java
{s_sweepclear}```

### (3i) BrowserActivity — the beta86 post-parse reload leg (the tier-to-tier apply door the beta88 round will RE-EXAMINE — the owner's Round 1.1 order retires the delayed reload for the instant swap)

```java
{s_reloadleg}```

### (3j) BrowserActivity — the pill's commit channel (the bump + the fetch + the debounced parse)

```java
{s_commit_pill}```

### (3k) BrowserActivity — the first-doc CORE wait (1200 -> 1800 ms)

```java
{s_wait}```

### (3l) BrowserActivity — the honest non-blocking asyncfull read

```java
{s_asyncfull}```

### (3m) FilterListsActivity — the picker's commit channel (the same bump law)

```java
{s_commit_picker}```

## (4) THE PROOF INSTRUMENT

### (4a) the rung (test_v1508, section F — the wiring + the RED transcript + the probe)

```python
{s_rung_doc}```

### (4b) the probe (instant_load_probe_beta87 — RED-on-pristine-beta86 / GREEN-on-this-tree)

```python
{s_probe_doc}```

## (5) THE OWNER STEPS (the acceptance reads)

- THE CATALOG READ: at strong/balanced the tester's score no longer
  rides the owner's opted-in catalog pair — the state line reads
  `preset=strong` with NO cat= legs in the weight line; the picker's
  catalog rows name "rides in Ultra (+ uBlock) tiers only".
- THE CORE READ: a cold start + the first navigation — the app-start
  diag stamps 1.4.37-beta87 vc234; NO "filters fullwait" line EVER
  (the block is gone); the one-shot "filters asyncfull host=<base>
  pending=1" names the wave-2 state honestly; the ready line reads
  `stage=core` at the protection tiers (`stage=light` stays fast's
  own word).
- THE LIVE-APPLY READ: drag the pill — the sheet stays open; the
  visible page reloads ONCE after the coalesced parse ("preset apply
  reload-once" in the diag); the level applies WITHOUT an app
  restart, both directions; rapid switching neither stalls nor
  crashes (the supersede line may name an abandoned parse — that is
  the corpse-namer working, not a failure).
- THE ULTRA READ: the first switch to ultra fetches the catalog legs
  on demand; YouTube plays FIRST LOAD through the player guard (the
  @@ player?/get_watch?/videoplayback allows; the ad paths stay
  blocked — the tester's ad rows keep losing).
- THE HONEST EXPECTATION to carry into beta88: strong's parse is still
  the ~367K class (hzpro rides STRONG_SET — the beta86 monotonic law
  kept every built-in there); the 6-8 s parse + the heavy PSS read
  the owner's Round 1.1 task book names is exactly this residue —
  beta88 (vc235) shrinks the tiers (strong ~70K NO hz; ultra <=150K
  NO catalog/hz), pre-compiles each tier ONCE in the background, and
  swaps the active compiled set INSTANTLY on commit.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

- THE SCOPE DISAGREEMENT, RESOLVED BY THE OWNER'S OWN REDIRECT: the
  beta86 roadmap named beta87 as the FEEL half; the owner's beta87
  task book redirected to the engine perf (the feel half moves to
  beta88) — recorded in the rung docstring + this handback's state
  section.
- THE HONEST TRADE (named above, section 2): retiring the beta86
  score-100 full-build first read was the owner's own order; the
  cold-first-read-at-strong now rides the core — the beta88 shrink
  round closes the residue.
- THE LOOP'S PASS-1 CATCHES (the P1+P2 commit's own record): the
  fetchMissingAsync ultra gate (the beta86 P0-2 loop catch — without
  it ultra's catalog legs would never fetch and the parse would ride
  empty legs silently); the fullWaitLogged set deleted WITH its
  writer (no caller-less corpse); the one-shot honest non-blocking
  asyncfull read REPLACING the block (not just deleting it).
- THE P2b LADDER CATCHES (the full local ladder's tail slice, both
  DATED RE-POINTS at era rungs whose pinned targets the round
  legitimately moved): (1) test_beta97_round — the cold-engine
  first-doc wait pin rode the retired 1200 ms literal; re-pointed
  onto the 1800 ms core wait with the dated note (a LATENT
  BETA86-SHIPPED pin, caught by beta87's ladder — the beta86 P3
  records commit moved targets AFTER the green run's tag). (2)
  test_v1505's C6 — ANOTHER LATENT BETA86-SHIPPED FAILURE (the CI-
  migration record moved to the archive; the rung read a MOVED
  target; no ladder ran after the P3 commit). THE NAMED LESSON: a
  records commit (P3) that moves a pinned target MUST run the tail
  rungs locally before the tag — the era rungs do not read the
  archive+live concatenation until a later round re-points them.

## (7) THE ROADMAP

- BETA88 = ROUND 1.1 (the owner's task book, already in hand): the
  tier shrink (REMOVE hz + the 300k catalog from strong/ultra
  DEFAULTS; strong ~70K; ultra <=150K; ULTRA_SET must NOT alias
  STRONG_SET), the pre-compile + instant swap (compile each tier's
  bucket+AhoCorasick ONCE in the background; ATOMIC swap on commit;
  NO reparse on switch; NO delayed reload-once; the cosmetic cache
  clear + the immediate re-inject), the YouTube ultra/strong player
  whitelist, the memory bounds (active + spare; no 527MB; no
  trim-storm).
- THE FEEL HALF of the iron-out (beta86's P1, still awaiting its
  round): the slider's tier colors + the sensitivity/tap-commit laws,
  the press linger, the notif next/prev, the settings search, the
  SponsorBlock retirement, the container border law.
- THE WARM-CACHE ROUND (the serialized parsed Build — the named
  follow-up); the OfflinePages batch; THE TWO OWNER DECISIONS AWAITED
  (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0);
  the store-password rotation question (the maintainer decides).
"""

out = HAND.format(
    s_catalog=s_catalog, s_corewave=s_corewave, s_pgen=s_pgen,
    s_bumpcall=s_bumpcall, s_kick=s_kick, s_supersede=s_supersede,
    s_fragrelease=s_fragrelease, s_ready=s_ready, s_sweepclear=s_sweepclear,
    s_reloadleg=s_reloadleg, s_commit_pill=s_commit_pill, s_wait=s_wait,
    s_asyncfull=s_asyncfull, s_commit_picker=s_commit_picker,
    s_rung_doc=s_rung_doc, s_probe_doc=s_probe_doc)

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written: %d B" % len(out.encode("utf8")))
