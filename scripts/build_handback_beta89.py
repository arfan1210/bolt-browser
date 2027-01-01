#!/usr/bin/env python3
"""build_handback_beta89.py — anchor-slices the beta89 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim.
The publish-trail constants live at the top — this P3 run fills them
from the finished CI legs."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- the publish trail (this round's own verify legs; edit + re-run) ----
TRAIL = {
    "source_id": "499743200",
    "releases_id": "499743243",
    "asset_sha": "920f07335c4194a200f9ad1994f5dec56a00fd3b7a20076f39059b5b2e978f3c",
    "green_run": "52134724547",
    "gate_slice": "188",
    "asset_bytes": "2,875,759",
    "headroom": "124,241",
    "apm": "920f07335c4194...",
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
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
TPI = rd("THIRDPARTY.md")
TV = rd("scripts/test_v1510.py")
PRB = rd("scripts/instant_load_probe_beta89.py")

s_names = slice_between(SLC, "    /** v1.4.37-beta89 (P0) — Bolt's own FOUR preset names",
                        "        /** beta89 P0 — THE DISTINCT THUMB COLORS")
s_fill = slice_between(SLC, "        /** beta89 P0 — THE DISTINCT THUMB COLORS",
                       "        /** the active label's color for a detent")
s_badge = slice_between(SLC, "        /** the sheet's status chip background for a detent",
                        "    }\n}")
s_finger = slice_between(SLC, "    /** beta89 P1 — THE 1:1 CONTINUOUS DRAG POSITION",
                         "    /** a drag frame:")
s_drag = slice_between(SLC, "    /** a drag frame:", "    /** a detent CHANGE:")
s_detent = slice_between(SLC, "    /** a detent CHANGE:", "    private fun commit() {")
s_commit = slice_between(SLC, "    private fun commit() {",
                         "    /** beta85 a11y — THE ONE COMMIT DOOR")
s_spring = slice_between(SLC, "    /** beta89 P1 — THE RELEASE SPRING:",
                         "    /** beta89 P1 — THE 1:1 CONTINUOUS DRAG POSITION")
s_linger = slice_between(SLC, "    /** beta89 P2 — THE PRESS LINGER:",
                         "    private fun cancelLinger()")
s_touch = slice_between(SLC, "    override fun onTouchEvent(e: MotionEvent): Boolean {",
                        "    override fun onDraw(canvas: Canvas) {")
s_press = slice_between(PFX, "                MotionEvent.ACTION_DOWN -> {",
                        "            false   // OBSERVE ONLY")
s_migration = slice_between(PR, "    public String filterPreset() {",
                           "    /** the preset write (the picker's single write")
s_static = slice_between(FE, "    /** the load-time preset snapshot (the runtime gates",
                        "    /** v1.4.37-beta63 — the preset read for a context")
s_alias = slice_between(FE, "    public static final String[] FAST_SET = {",
                       "    private static boolean in(String[] set, String key) {")
s_arm = slice_between(FE, "            // v1.4.37-beta89 (P0) — THE LEGACY-ALIAS ARM:",
                     "            case \"strong\":")
s_ladder = slice_between(FE, "                // beta89 P0 — the 4-stop spare ladder",
                         "                final String key = tierStateKey(app, up);")
s_cancel = slice_between(FE, "            // v1.4.37-beta89 (P3) — THE SWAP CLEANUP",
                         "            return true;")
s_fetch = slice_between(FE, "                // v1.4.37-beta89 (P0, zai's residue catch) — THE BODY",
                        "            } finally {\n                fetchInFlight = false;")
s_door = slice_between(BA, "    protected void applyShieldDetent(int d) {",
                      "    protected void showInspectorDialog(String json) {")
s_detmap = slice_between(BA, "    protected int detentOfPreset(String p) {",
                        "    /**\n     * v1.4.37-beta81 (P1) — THE LIVE DETENT APPLY")
s_captions = slice_between(BA, "        // beta89 P0 — the 4-stop captions:",
                          "    /** v1.4.37-beta81 (P1) — the detent for a preset id")
s_sb_doc = slice_between(BA, "            // v1.4.37-beta89 (P4) — THE SPONSORBLOCK RETIREMENT",
                        "            // v1.4.37-beta43 (P1) — THE DOC-START SCHEME DOOR")
s_sb_spa = slice_between(BA, "            // v1.4.37-beta89 (P4) — the SPA re-arm that fired here is",
                         "            // v1.3.88 — THE DOWNLOAD-COMMIT HOOK")
s_picker = slice_between(FLA, "        // v1.4.37-beta89 (P0) — THE BALANCED ROW RETIRES",
                         "        String preset = prefs.filterPreset();")
s_rowdrop = slice_between(FLA, "        rows.add(presetRow(preset, \"fast\", \"Low\",",
                          "        if (\"custom\".equals(preset)) {")
s_bounded = slice_between(FLA, "        // v1.4.37-beta89 (P0) — the balanced arm of the detector RETIRES",
                          "        String state = on")
s_ride = slice_between(FLA, "        // v1.4.37-beta89 (P0) — the caption word rides the 4-stop pill:",
                       "        r.sub = o.optString(\"url\")")
s_tpi = slice_between(TPI, "- v1.4.37-beta89: the SponsorBlock feature",
                      "")
s_rung_doc = slice_between(TV, "print(\"G. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT\")",
                           "print()\nif FAILS:")
s_probe_doc = slice_between(PRB, "The round (the owner's task book of 2026-12-27, Round 2):",
                           '"""')

HAND = """# HANDBACK.md — v1.4.37-beta89 (Round 2: the balanced retirement, the
slider feel, the press linger, the swap cleanup, the SponsorBlock
removal — the brain's review channel)

THE ROUND (the owner's task book of 2026-12-27, "Round 2", base beta88
vc235 — the beta86 iron-out split's FEEL half). THE LOOP LAW ran its
full course (the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 236 / "1.4.37-beta89" — THE NINTH GITHUB-BUILT BETA,
  LIVE: SOURCE {source_id} + RELEASES {releases_id} (prerelease=true
  BOTH, the order held), APK {asset_bytes} B under the 3,000,000 B law
  (HEADROOM {headroom} B — the local build's own line; the CI is the
  builder of record), the asset Bolt-v1.4.37-beta89.apk with the
  sha256 {asset_sha} IDENTICAL on both repos' download-backs AND the
  signer cert PINNED on BOTH downloaded-back APKs (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT — the P3 verify leg's own downloads); /latest keeps v1.4.36 on
  BOTH; main UNMOVED (bolt-browser 3db44398). THE GREEN RUN
  {green_run} at the tag v1.4.37-beta89 = the head b7587398 (the
  P1+P2 code+gates commit — NO corpse this round, ONE run): the cert
  pins FIRST (the file hash + the keytool cert + the apksigner cert on
  the final APK), GATE SLICE [1..{gate_slice}] ALL GREEN (rung #182 =
  test_v1510; the extraction: {gate_slice} commands), the ROBOLECTRIC
  TALLY 98/0/0/3, the live-version guard OK ("live v1.4.36 <
  releasing v1.4.37-beta89"), the /latest law OK, the secret gate
  CLEAN.
- THE LOCAL EVIDENCE (scripts/v1437b89/): the FULL ladder 188/188
  ALL GREEN (three fresh slices, zero failures — the count from
  scripts/.gate-results.txt; rung #154's dated re-point re-verified
  inside the fresh run); compileDebugKotlin +
  compileDebugJavaWithJavac BUILD SUCCESSFUL; assembleRelease BUILD
  SUCCESSFUL (APK {asset_bytes} B, HEADROOM {headroom} B, the local
  sha256 57b4bc2394be53730c8efeb6d7cf62aa7973c8df3236b36fb1d924e9ddb7e8c5,
  the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline;
  scripts/v1437b89/robolectric_tally.txt).
- THE KEYSTONE INVARIANTS (the thirty-first straight round): the
  keystore file SHA-256 0eadc7c2...edec3948 EXACT; the LEGACY store
  password opens the store (keytool, alias bolt) while the rotated
  offline-file value FAILS AGAIN — the store-password rotation
  question stays OPEN for the maintainer (the cert is the invariant).
- THE SANDBOX CORPSES MET + KILLED (the anti-recycle law's own list):
  the workerMain stale cache (the gradle test workers died on
  "Could not find or load main class GradleWorkerMain" — cleared per
  law #6, the bootstrap jar re-seeded); the eaten robolectric-deps dir
  (the android-all refetch through the aliyun mirror per law #5, the
  isDirectory() gate applied once the dir was re-created).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta89 — RED 33 failures on
  the pristine beta88 worktree at 375c2a53
  (scripts/v1437b89/red_feel_probe.txt — the count from the
  transcript; 9 pins of PRESERVED law pass on both trees by design:
  the beta86-88 laws beta89 keeps), GREEN on the shipping tree.
- THE BALANCED RETIREMENT MAP (every legacy path named): the pill
  never offers the stop; the picker's row is gone; the ONE read door
  (Prefs.filterPreset) migrates a stored "balanced" -> "strong" and
  WRITES (the same write-once law as the beta63 derivation); every
  derivation branch (profile ON/OFF — the beta88 shrink made the
  distinction obsolete, dated, files-on-disk, fresh install, the catch
  fallback) lands on "strong"; the engine's pre-parse sPreset reads
  "strong"; the precompile spare ladder rides the 4-stop pill; the
  picker's boundedTier detector drops the dead arm.
- THE HONEST ALIAS CHOICE (the task book's own "remove/alias"): the
  ALIAS reading was taken — BALANCED_SET stays with its beta88 body
  (byte-identical to STRONG_SET's) as the honest backstop for a
  resurfaced legacy value (a restored backup), while NO named surface
  can ever commit the tier again. The alternative (a
  `BALANCED_SET = STRONG_SET` alias line) would have broken EIGHT era
  files' pinned shapes (v1484/v1487/v1507/v1508/test_v1509 +
  preset_probe_beta63 + the beta88 probe) for zero safety gain — the
  set IS strong's list either way.
- THE 4-STOP TAP LAW (a found-and-fixed corpse inside the round): the
  beta82 detentAt used round((x-pad)/segW) — a TAP on the right half
  of a label selected the NEXT stop (round(2.5)=3). The beta89 tap
  map is floor — the segment UNDER the finger. The task book's own
  "clean TAP commits tapped segment" is the pointer; the rung pins
  the floor literal.

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### (3a) ShieldLevelControl — the 4-stop NAMES + the distinct colors (P0)

```kotlin
{s_names}
{s_fill}
{s_badge}
```

### (3b) ShieldLevelControl — the 1:1 drag + the clean tap (P1)

```kotlin
{s_spring}
{s_finger}
{s_drag}
{s_detent}
```

### (3c) ShieldLevelControl — the commit-only-on-release + the micro no-op (P1)

```kotlin
{s_commit}
```

### (3d) ShieldLevelControl — the press linger + the touch paths (P2)

```kotlin
{s_linger}
{s_touch}
```

### (3e) PressFx — the pressed state + the linger after lift (P2)

```kotlin
{s_press}
```

### (3f) Prefs — the migration at the one read door (P0)

```java
{s_migration}
```

### (3g) FilterEngine — the static default + the legacy-alias sets + the arms (P0)

```java
{s_static}
{s_alias}
{s_arm}
```

### (3h) FilterEngine — the 4-stop precompile ladder + the fetch-body residue fix (P0)

```java
{s_ladder}
{s_fetch}
```

### (3i) FilterEngine — the swap cleanup: the cancel brace (P3)

```java
{s_cancel}
```

### (3j) BrowserActivity — both commit surfaces + the caption family (P0)

```java
{s_door}
{s_detmap}
{s_captions}
```

### (3k) BrowserActivity — the SponsorBlock retirement sites (P4)

```java
{s_sb_doc}
{s_sb_spa}
```

### (3l) FilterLists — the row retirement + the ride words (P0)

```java
{s_picker}
{s_rowdrop}
{s_bounded}
{s_ride}
```

### (3m) THIRDPARTY — the disclosure retirement (P4)

```markdown
{s_tpi}
```

## (4) THE PROOF INSTRUMENT

- Rung #182 = scripts/test_v1510.py (sections A-G, wired after
  test_v1509; the ladder's own extraction ran it as the 188th rung):

```python
{s_rung_doc}
```

- The probe (instant_load_probe_beta89 — RED 33 on the pristine beta88
  worktree, GREEN on this tree):

```python
{s_probe_doc}
```

## (5) THE OWNER STEPS (the beta89 field read)

- THE PILL READ: open Shield — the FOUR stops (Off/Fast/Strong/Ultra;
  no Balanced). Each stop its OWN color: the thumb grey/teal-green/
  amber-orange/red-magenta + the badge chip the same family. Drag:
  the thumb follows the finger CONTINUOUSLY (never snapping between
  stops mid-drag); the badge/caption flip at the crossings with a
  FIRMER tick. Release: the thumb springs to the nearest stop; the
  level applies (the instant swap; the diag "preset swap instant
  tier=..." per cached switch). Tap: the TAPPED segment commits (the
  segment under the finger). Same stop twice: no change (no haptic).
- THE MIGRATION READ (if the device rode "balanced"): the pill opens
  at STRONG and the stored pref now reads strong — protection
  preserved (balanced's beta88 lists WERE strong's lists).
- THE PRESS READ: press any row/icon/tile — the press is DEEPER than
  before (scale 0.90/alpha 0.60) and STAYS pressed a beat after the
  finger lifts, then springs home. Click + long-press still fire
  (rows enter, tiles open, the sheet scrolls).
- THE SWITCH READ (the P3 proof): switch among cached tiers rapidly —
  the DevLog shows the "preset swap instant tier=..." lines and NO
  "filters coalesce reason=preset" + NO "filters reload debounced" +
  NO "coalesce skip=unchanged" after them; the cancel names itself
  ("filters coalesce cancelled by swap") only when a pending preset
  reload actually died. A first-ever tier commit may show ONE
  debounced parse (the miss path — its publish records the build).
- THE YOUTUBE READ (the P4 proof): play a video with segments — the
  video plays STRAIGHT THROUGH (no auto-skip, no badge); seek back —
  it PLAYS (no re-skip). The DevLog carries no "sponsor sb" line.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES

THE DISAGREEMENTS WITH THE TASK BOOK (evidence-first, per the standing
law):

1. "keep STRONG 67k/ULTRA 125k" — the brain's rounded approximations
   of the beta88 ladder; the LIVE sets read strong 77,551 / ultra
   137,914 net on the fixtures (the beta88 record's own measured
   table). The sets were kept BYTE-IDENTICAL (the owner's "keep");
   the rung pins the measured classes (the v1509 A7/A8 bands still
   hold — the ladder proved them).
2. "remove ... the forced-skip + the seek-back re-skip logic ... any
   MediaHook arm" — the LIVE beta88 tree carried NO seek-back
   re-skip and NO MediaHook arm (the beta75-79 shapes: one
   timeupdate skipper + two BrowserActivity arms; the seek-back class
   was an older era's, retired long ago). The removal deleted what
   EXISTS end-to-end; the rung's comment-stripped walk proves the
   zero-reference state. No settings rows/toggles ever existed (the
   feature was silent since beta79) — removed = the util + the arms +
   the disclosure.
3. "distinct colors ... (thumb+badge+caption)" — the CAPTION (the
   one-line trade text under the pill) stays the dim readable grey;
   the distinct color set rides the THUMB + the BADGE CHIP + the
   badge TEXT (the caption's own readability law from beta82 kept).
   A per-stop colored caption line would trade readability for
   redundancy — the badge already names the stop.
4. The brain's "ULTRA_SET must NOT alias STRONG_SET" law (beta88)
   rides unchanged; the beta89 alias decision applies ONLY to
   BALANCED_SET (the task book's own "remove/alias" choice) — the two
   laws never conflict: ultra's array stays its OWN (ep its named
   extra).

THE LOOP'S CATCHES (the passes' own findings, the paper trail):

1. PASS 1 caught the ORDER hazard in the drag design: userDetent's
   first shape called moveTo on the drag path — the 180ms animator
   would have fought the finger's 1:1 writes every frame. Restructured
   BEFORE the compile: userDetent(n, move=false) never touches the
   position on the drag path; the release owns springTo.
2. PASS 2 caught the beta82 tap corpse (the round() half-segment miss
   above) — the floor map is the fix, pinned by the rung + the probe.
3. PASS 2 caught the fetch-body residue (the beta88 record CLAIMED
   "ultra's catalog legs retired" but the fetch THREAD kept the ultra
   arm — a beta86 shape left behind the beta88 head fix). Fixed with
   a dated note; the rung's B8 pins the honest body.
4. PASS 3 (the ladder itself) caught FOUR stale era pins the plan
   missed — v1483's picker pin + weight_probe_beta62's profile-row pin
   (both pinned the Balanced row's presence) + the v1484/v1487 probe
   family — all re-pointed dated INSIDE the round (the beta87 P2b
   lesson: a records commit that moves a pinned target MUST run the
   tail rungs — the fresh 188-rung ladder ran AFTER every re-point).
5. The probe's own first shape was too strict (5b/5d failed on the
   DATED RETIREMENT COMMENTS naming the feature) — re-scoped to the
   comment-stripped CODE walk: the paper trail is comments, not
   references.
6. The Robolectric workerMain corpse (the gradle workers died on the
   missing bootstrap class) — killed per the anti-recycle law #6
   before the suite could run; the first two attempts' fast-fails
   are the corpse's own transcript.

## (7) THE ROADMAP

- THE STANDING OWNER DECISIONS: the .so ABI set (81,572 B stored — the
  one real size lever, fenced by the v1.3.73 universal-APK law); the
  git-history purge at c8cf8a0; the store-password rotation question
  (the offline note says rotated; the store says the legacy value
  opens it — re-rotate or fix the note).
- THE WARM-CACHE ROUND (the named follow-up): a serialized parsed
  Build restored at cold start — the beta88 compiled-set cache is the
  natural halfway house; the beta89 swap-cancel makes the cache's
  lifecycle quieter still.
- THE FIELD HALF AWAITED: the beta89 feel reads (the pill 1:1, the
  press linger, the swap silence, the no-auto-skip) — the next task
  book rides the owner's field log.
- The OfflinePages batch stays the named candidate round.

(scripts/build_handback_beta89.py composed this file; the slices are
the live tree's own text at the P3 commit.)
"""

out = HAND.format(**{**TRAIL, **{k: v for k, v in locals().items() if k.startswith("s_")}})
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written: %d B" % len(out))
