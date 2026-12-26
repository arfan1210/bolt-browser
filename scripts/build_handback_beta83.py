#!/usr/bin/env python3
"""build_handback_beta83.py — anchor-slices the beta83 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim."""
import os

ROOT = "/home/z/my-project/bolt-browser"


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:70]
    b = src.find(end, a + len(start))
    assert b > a, "end anchor not found: " + end[:70]
    return src[a:b]


PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
BB = rd("app/src/main/java/com/bolt/browser/util/BatchBar.kt")
BL = rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
DLAD = rd("app/src/main/java/com/bolt/browser/ui/DlAdapter.kt")
EN = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
SDX = rd("app/src/main/java/com/bolt/browser/ui/SiteDesktopActivity.kt")
TTS = rd("app/src/main/java/com/bolt/browser/util/TabTrash.kt")

s_pressfx = slice_between(PFX, "    @JvmStatic\n    fun attach(v: View?) {",
                          "    /** attach every pressable view under")
s_batchbar = slice_between(BB, "    @JvmStatic\n    fun show(act: Activity",
                          "    /** the live count (+ the DELETE label) after a toggle. */")
s_batchlaw = slice_between(BL, "    /** opt-in — false by default",
                           "    @Override\n    protected void onResume()")
s_selshape = slice_between(BL, "            // v1.4.37-beta83 (P1) — THE SELECTION SHAPE:",
                           "            } else if (r.switchRow) {")
s_dlsel = slice_between(DLAD, "    // ---- v1.4.37-beta83 (P1) — THE BATCH LAW on the downloads grid ----",
                        "    private val rows = ArrayList<Any>()")
s_cap = slice_between(EN, "            synchronized (lock) {\n                JSONArray a = new JSONArray();",
                      "            }\n        } catch (Throwable ignored) {}\n    }\n\n    // ------------------------------------------------------------ public API")
s_delwf = slice_between(EN, "    /** v1.4.37-beta83 (P2) — THE BATCH DELETE DOOR:",
                         "    /** remove a finished/cancelled item and its partial file */")
s_rsk = slice_between(PR, "    /** v1.4.37-beta83 (P1) — remove ONE override key from ONE site",
                      "    public List<String> knownDomains()")
s_sdx = slice_between(SDX, "class SiteDesktopActivity : BaseListActivity() {",
                      "    override fun onCreate(savedInstanceState: Bundle?)")
s_tts = slice_between(TTS, "    /** v1.4.37-beta83 (P1) — THE BATCH DELETE DOOR:",
                      "    /** restore everything (Close-all undo); returns the URL list. */")

HB = """# HANDBACK.md — v1.4.37-beta83 (the batch selection + per-site manage +
download caps + universal press restore round — the brain's review channel)

THE ROUND (the task book of 2026-12-26, GitHub CI LIVE): FIVE asks, one
beta, built+signed+published by the GitHub pipeline (the third
GitHub-built beta; release.sh stays the local fallback). THE LOOP LAW ran
its full course (plan from the live tree + MAINTAINER + HANDBACK ->
produce -> review -> re-review -> the local full-gate differential ZERO
DRIFT -> the runner's own compile-corpse run, caught BEFORE anything
published -> the green run 51957914345).

## (1) THE STATE / IDs

- versionCode 230 / "1.4.37-beta83" — THE THIRD GITHUB-BUILT BETA. THE
  CORPSE RUN 51957187488 (died at Build, NOTHING published, the pipeline
  law held) named THREE Java/Kotlin interop corpses — (a)
  DownloadEngine.deleteWithFile called getContentResolver() on the ENGINE
  (it HOLDS a Context field) -> ctx.getContentResolver(); (b)
  DownloadsActivity (Java) touched the Kotlin DlAdapter properties with
  field syntax ("has private access" x4) -> the generated accessors
  setSelMode/getSelIds/setOnSelChange; (c) the live-count lambda rode a
  Kotlin function type ("bad return type in lambda" — a Java lambda
  cannot target the Unit-returning Function1) ->
  java.util.function.IntConsumer. THE GREEN RUN 51957914345: GATE SLICE
  [1..176] ALL GREEN (rung #176 = test_v1504, the count from the run_gates
  extraction — 175 live before), the Robolectric XML tally 98/0/0/3 (the
  exact local baseline), the live-version guard OK (live v1.4.36 <
  releasing v1.4.37-beta83), the signer cert PINNED on the final APK, the
  APK 2,936,103 B under the 3,000,000 B law (63,897 B of headroom LEFT —
  named for roadmap #5's size-headroom item), the secret gate CLEAN.
- THE PUBLISH: SOURCE 498483796 (14:10:55Z) then RELEASES 498483834
  (14:11:02Z) — the order held; prerelease=true BOTH; md5
  a03cecb3f807032a690f6dc12f520fd4 matched on the runner's download-backs
  AND zai's independent ANONYMOUS download-back (the chain of custody);
  /latest keeps v1.4.36 on BOTH (the runner's checker legs); main UNMOVED
  at 3db4439. THE HONEST LIMIT (named, as the last two rounds did): the
  versionCode int read-back has no local aapt2 — it rides the workflow's
  own versionName equality guard (a real tag asserts it before building)
  + the tagged tree's build.gradle pin (230).
- THE CHAIN on wip/v1437: 31bc04b1 (P0-P8 the code + the gates) ->
  35fb23d5 (P8b the 148 sweep-re-pointed files) -> 61384287 (P8c the
  compile fixes; THE TAG v1.4.37-beta83 sits here — the failed tag at
  35fb23d5 was DELETED, 204-verified, then re-created) -> this P5
  handback commit.

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta83 — RED 41 failures on the
  pristine beta82 worktree (the tag v1.4.37-beta82's code tree 73af327;
  the transcript scripts/v1437b83/red_press_batch_probe.txt — the count
  from the transcript, never prose) / GREEN on the feature tree.
- THE LADDER: the local full-gate differential ZERO DRIFT — every rung
  run on BOTH the pristine beta82 tree (47 failures) and the feature tree
  (the IDENTICAL 47 — the environmental subset the sandbox lacks
  javac/gradle-cache for; the CI runner covers them 176/176 GREEN).
- THE SWEEP: repin_gates_1504 — 148 files re-pointed 229/1.4.37-beta82 ->
  230/1.4.37-beta83, idempotent (the second run repins 0); the dated
  family re-pointed BOTH live F-run rungs (test_v1503 AND test_v1502)
  onto instant_load_probe_beta83 (the retired-probe law extended — the
  beta82 probe RETIRES; see the loop catch #3 below); the 230s band
  joined test_v1390's versionCode pin with its dated note.
- THE REVIEWS: three consecutive clean passes (the task-book checklist;
  the full-file re-reads of every new file + every edited region; the
  whole-diff scan + the secret scan) — the catches each one landed are
  in section (6).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### PressFx.kt — the observe-only press helper (P0)

```kotlin
{s_pressfx}```

### BatchBar.kt — the shared bottom action bar (P1)

```kotlin
{s_batchbar}```

### BaseListActivity — the batch law (the machine every list rides)

```java
{s_batchlaw}```

### BaseListActivity — the selection shape in the bind

```java
{s_selshape}```

### DlAdapter — the downloads grid selection (the Java-interop law documented in place)

```kotlin
{s_dlsel}```

### DownloadEngine — the cap retirement + deleteWithFile (P2)

```java
{s_cap}

{s_delwf}```

### Prefs — removeSiteKey (the per-row return-to-default door, P3/P4)

```java
{s_rsk}```

### SiteDesktopActivity — the NEW per-site desktop manager (P3)

```kotlin
{s_sdx}```

### TabTrash — the one-cycle batch delete door (P5)

```kotlin
{s_tts}```

## (4) THE PROOF INSTRUMENT

- rung #176 test_v1504 (the count from the run_gates extraction — 175
  live before): A the press helper (the util package, the Motion-scaled
  durations, the haptics gate, the observe-only return-false, the
  WeakHashMap guards, the reserve door, the EditText skip); B the wiring
  + THE CLOBBER LAW (the house press listeners WIN — pinned on both
  sides: MenuCards.press + pressFxBar still present, the reservations +
  attachTree counted); C the shared batch law (the machine, the
  check-mark shape, the long-press entry only where no menu lived, the
  clean exit, THE SINGLE-TAP LAW — the normal wiring never overwrites the
  toggle listener); D the downloads (the cap gone, deleteWithFile, the
  adapter selection, the header Select, the grid shape, the honest
  no-per-day-cap record); E the per-site lists (the NEW desktop manager +
  the manifest + the Appearance row + removeSiteKey; the dark batch with
  the switch rows byte-identical); F the other lists; G the preservation
  list (the beta69-82 laws, fourteen pinned, none reverted); H the
  version pins 230/beta83 + the About slide + the rung wiring + the sweep
  pins + the RED transcript (41, the count from the transcript) + the
  probe GREEN.
- instant_load_probe_beta83 (the F-run instrument): the same sections at
  probe fidelity — RED 41 on pristine beta82 / GREEN here.

## (5) THE OWNER STEPS (the acceptance reads)

1. Install beta83 OVER beta82 in place (the same com.bolt.browser + the
   same cert — the runner machine-verified the cert pin; the update is
   the physical proof).
2. THE PRESS READ: tap-and-hold the refresh button, a quick-settings
   tile, a bookmark row, a downloads row, an Appearance row — every one
   should visibly depress (scale + slight fade) and spring back, with
   the tick if haptics are on; clicks and long-presses must still fire
   exactly as before (the observe-only law).
3. THE BATCH READ: Downloads — the new check-mark header button -> tap
   rows -> Select all -> Delete (confirm) — the entries AND the stored
   files leave; Bookmarks/History — long-press a row (or the header
   button) -> check marks -> Delete; Watch later + Recently closed ->
   "Select items" -> Delete. Single taps when NOT selecting must be
   unchanged.
4. THE PER-SITE READ: Appearance -> "Desktop sites" (the new row beside
   Per-site dark) — the host list, the batch delete returns sites to the
   global default; the same batch on Per-site dark.
5. THE CAP READ: downloads no longer trim at 200 entries (the registry
   persists whole — the honest record: nothing ever hid NEWER downloads
   via that cap; if the field still sees missing newer items the next
   corpse is named elsewhere — persist timing / display grouping, NOT a
   per-day limit, which does not exist in the live tree).

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

THE DISAGREEMENTS (with evidence):
1. THE CAP EVIDENCE vs the premise: the task book's "~201 cap hiding
   NEWER downloads" — the live cap is the bare literal 200 in
   DownloadEngine.persist() dropping the OLDEST tail (the registry is
   newest-first; remove(a.length()-1)); nothing ever hid a NEWER
   download through it. NO per-day/per-session limit exists (the greps
   name MAX_PARALLEL=3 as concurrent workers, not a count cap). Removed
   anyway per the ask; the field complaint's next corpse is named
   honestly (persist timing / display grouping).
2. THE PRESS-WIRING DEVIATION (the clobber law): the book said wire
   attachTree at Ui.showSheetView / showSheetRise / springAnimatedSheet +
   the zenTile funnel + every sheet builder — but those surfaces
   ALREADY carry house press listeners (MenuCards.press on
   zenTile/zenBarTile/actionSheet rows; BrowserActivity.pressFx on every
   showSheetMenu row — the site/3-dot/shield sheets; the quick-settings
   tiles ride zenTile) — a blanket attachTree would REPLACE them (the
   codebase's own twice-documented corpse: "the second
   setOnTouchListener SILENTLY REPLACED the first"). The wiring went to
   the listener-less surfaces (the five Ui sheet builders, iconify, the
   BaseListActivity/DlAdapter row holders, zenRowCard, the Appearance
   column, the reserved attachTree(flRoot) + the omnibox) — the named
   four sheets keep their OWN (richer) house feedback. THE PREMISE ITSELF
   was half-refuted by this evidence: the bar buttons and the sheet-menu
   rows already visibly press; the actual gap was the LISTS, rows, chips
   and the arena surfaces — exactly what this round covers.
3. THE ENTRY SEMANTICS: "long-press or Select action" — implemented
   per-list with evidence: long-press enters selection ONLY where the
   rows had no long-press menu (History, SiteDark, SiteDesktop); the
   lists whose rows carry their own menus (Bookmarks' options sheet,
   Downloads' DlSheet) enter via the header Select button — nothing is
   lost, and the menus stay reachable even while a selection is live.
4. Motion.scale does not exist — the live API is Motion.ms (the book's
   own caveat honored; the durations 110/160ms base as specified).
5. OfflinePages deliberately NOT wired (its soft-delete + capture/undo
   machine deserves its own round; the named lists are all covered);
   PasswordVault/FilterLists judged settings, not user-managed content
   lists. The downloads "clear-all": select-all + delete IS the asked
   clear-all (asked, confirmed); the scope-matched clear-finished kept
   byte-identical.

THE LOOP'S CATCHES (the full paper trail):
1. THE MULTIEDIT SEQUENTIAL-APPLICATION CORPSE AGAIN (the beta41/82
   class): the Ui.java batch aborted mid-sequence — edits 1-2 landed,
   3-5 did not; completed with single Edits + verified by rg.
2. THE SWEEP PAIR-TAIL MANGLE: the generator's quoting bug broke
   test_v1503's syntax (an extra paren) — the ladder's #175 FAIL named
   it; repaired + the pairs block rewritten cleanly.
3. THE RETIRED-PROBE CHAIN: test_v1502's F-run still rode the beta82
   probe (pins 229 — stale on the 230 tree) — the sweep's dated family
   now re-points EVERY live F-run rung onto the current probe (both
   test_v1502 and test_v1503), a convention extension recorded in the
   sweep's own docstring.
4. THE 230s BAND JOIN: the ladder's local differential named rung #40
   (test_v1390's versionCode band) — the 230s band joined with its dated
   note, restoring ZERO DRIFT.
5. THE COMPILE CORPSES (run 51957187488, the runner's own catch): the
   three Java/Kotlin interop classes in section (1) — fixed, run #2
   green, NOTHING had published on the corpse.
6. The plural-bug self-catch in the Appearance row ((dxN == 1) would
   have printed "true" — caught on re-read before any push).
7. The DlSheet attachTree placement bug (attached before the rows
   existed — relocated after the row loop).
8. The click-wiring overwrite bug in BaseListActivity's bind (the
   existing listener block would have overwritten the toggle listener —
   pinned by the rung's C8 and fixed before the ladder).
9. The WatchLater early-return bug (the selection row would have shown
   ONLY a check mark — restructured to keep the title column).

## (7) THE ROADMAP

- THE BETA83 FIELD READ (section 5's five reads) + its follow-ups.
- NEXT per MAINTAINER: roadmap #3 (the diagnostics/hygiene round — the
  version-stamp, the MAINTAINER compression, the sweep-docstring chain,
  the chain-debt doubles, the aliyun-retry candidate the beta82 502
  transient named) + #5 (THE TAP-REGISTRATION FIX, the history-purge
  decision, THE SIZE HEADROOM — 63,897 B left under the 3,000,000 B law
  at 2,936,103 B, the tightest yet; the next size-bearing round must
  diet first).
- The element picker rides GPT/feat (untouched); the visual layer is
  done/merged (untouched).
- The OfflinePages batch (the soft-delete/undo machine) + a possible
  downloads-display diagnosis (the newer-items field read) are the
  named candidates.
"""

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(HB)
print("HANDBACK.md written:",
      len(HB), "chars; slices:",
      "pressfx", len(s_pressfx), "batchbar", len(s_batchbar),
      "batchlaw", len(s_batchlaw), "selshape", len(s_selshape),
      "dlsel", len(s_dlsel), "cap", len(s_cap), "delwf", len(s_delwf),
      "rsk", len(s_rsk), "sdx", len(s_sdx), "tts", len(s_tts))
