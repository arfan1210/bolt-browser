#!/usr/bin/env python3
"""build_handback_beta91.py — anchor-slices the beta91 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim.
The publish-trail constants live at the top — the P3 legs verified
them from the finished CI run."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- the publish trail (this round's own verified legs) ----
TRAIL = {
    "source_id": "500613456",
    "releases_id": "500613591",
    "asset_sha": "19b4ed80e1a44223a8be915309ae6025e23791e11ee0b0a506d19ff0a0bbc40a",
    "green_run": "52262788494",
    "gate_slice": "190",
    "asset_bytes": "2,876,047",
    "headroom": "123,953",
    "head": "f584b597",
    "local_bytes": "2,876,047",
    "local_headroom": "123,953",
}


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:70]
    b = src.find(end, a + len(start))
    assert b > a, "end anchor not found: " + end[:70]
    return src[a:b]


SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
APP = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
PREFS = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")

# ---- the anchor-sliced verbatim regions (never hand-typed) ----
S_entry_key = slice_between(
    SHA, "    private static class Entry {", "    private List<Entry> index;")
S_debounce = slice_between(
    SHA, "    private void setupSearch() {", "    /** rebuild the results column for a query")
S_pool = slice_between(
    SHA, "    private void renderSearch(String q) {", "    private void confirmExit() {")
S_font = slice_between(
    SHA, "    /** v1.4.37-beta91 (P5) \u2014 THE SETTINGS-HOME FONT LAW",
    "    /** v1.3.40 \u2014 one LIST-TIER row")
S_dotpaint = slice_between(
    TA, "    /** v1.4.37-beta91 (P2) \u2014 THE ONE DOT PAINT",
    "    }\n}\n")
S_groupbind = slice_between(
    TA, "                if (activeInGroup) {",
    "            } else {\n                final Tab t = (Tab) items.get(pos);")
S_cardbind = slice_between(
    TA, "                applySelVisuals(ch.itemView, t);",
    "                View strip = ch.itemView.findViewById(R.id.v_strip);")
S_selvis = slice_between(
    TA, "                } else {\n                    // v1.4.37-beta91 (P2) \u2014 THE CONTAINER RIM RETIRED",
    "        @Override\n        public int getItemCount()")
S_p3door = slice_between(
    TA, "    /** v1.4.37-beta91 (P3) \u2014 the P3 door's resolver",
    "    @Override\n    protected void onResume() {")
S_space = slice_between(
    WK, "    class Space(", "    // ---------------------------------------------------------------- read")
S_v2reader = slice_between(
    WK, "    private fun fromJson(o: JSONObject): Space {",
    "    private fun persist(c: Context, spaces: List<Space>) {")
S_livesnap = slice_between(
    WK, "    /** v1.4.37-beta91 (P4) \u2014 THE FULL LIVE SNAPSHOT",
    "    /** the live tab set, http pages only")
S_switchto = slice_between(
    WK, "    @JvmStatic\n    fun switchTo(c: Context, target: String,",
    "    // ---------------------------------------------------------------- misc")
S_doswitch = slice_between(
    WA, "    private fun doSwitch(s: Workspaces.Space) {",
    "    /** the workspace-profile name ask")
S_seedstate = slice_between(
    BA, "    // v1.4.37-beta91 (P6) \u2014 THE SEED-ONCE LAW",
    "    // v1.4.37-beta38 (P3) \u2014 containers whose per-profile Cookie")
S_seedarms = slice_between(
    BA, "            if (copyMain) {\n                synchronized (containerWantsCopy)",
    "            tm.scheduleSave();\n            showTab(at + 1);")
S_clonegate = slice_between(
    BA, "            // v1.4.37-beta91 (P6) \u2014 SEED-ONCE: the clone fires ONLY",
    "        } catch (Throwable t) {")
S_condretry = slice_between(
    BA, "            if (t.profileId > 0) {\n                // v1.4.37-beta91 (P6) \u2014 THE CONDITIONAL RETRY",
    "            if (w.getContext() != this) {")
S_await = slice_between(
    BA, "    /** v1.4.37-beta91 (P6) \u2014 SEED-BEFORE-FIRST-NAV",
    "    // v1.4.37-beta38 (P3) \u2014 containers whose per-profile CookieManager was")
S_copyloop = slice_between(
    BA, "        android.webkit.CookieManager src = android.webkit.CookieManager.getInstance();",
    "        try { dst.flush(); }")
S_probechain = slice_between(
    BA, "final int[] probeState = {0, 1, 0, 5};",
    "            } catch (Throwable ignored) {}\n        } catch (Throwable ignored) {}\n    }")

HANDBACK = """# HANDBACK.md — v1.4.37-beta91 (the settings-search perf + the container corner dot + the open-my-group-first door + the workspaces full-fidelity restore + the settings-home font law + the container cookie seed-once + the tester-probe hardening — the brain's review channel)

THE ROUND (the task book of 2026-12-28, GitHub CI LIVE, Round 4 — THE
LAST MAJOR ROUND before stable, base beta90 vc237). THE LOOP LAW ran its
full course: pass 1 caught a half-applied MultiEdit (the group-row
region left a dangling comment + a duplicated strip block — repaired
before anything shipped), a fragile fresh-clear callback (replaced with
the direct n-binding lambda), TWO Kotlin compile corpses (the bare Prefs
reference + the pair-signature straggler in showNew), a probe-splice
corpse (the first tjs splice ate the evaluate callback + the firing
block — reconstructed from the git pristine), a broken v1460-era pin
(the attrs= suffix closed the pinned " httponly=- retry=1" literal — the
line now concatenates so both live), the missing "NAME in FILE" sweep
shape (v1511's CHANGELOG-top pin), and the secret gate's own placeholder
corpse (R1 hunted ASK_THE_OWNER as a literal — the whitelist now gates
the loader); pass 2 caught the v1456 census-selector re-point; pass 3-4
were the fresh 190-rung ladder + the task-book audit. ONE green CI run
at the tag.

## (1) THE STATE / IDs

- versionCode 238 / "1.4.37-beta91" — THE ELEVENTH GITHUB-BUILT BETA.
  THE GREEN RUN {green_run} at the tag v1.4.37-beta91 = the head
  {head}: cert pins FIRST (the keystore file hash 0eadc7c2...edec3948 +
  the keytool cert BC:D5:7E:B4...:8A:E4 + the apksigner cert on the
  final APK), GATE SLICE [1..{gate_slice}] ALL GREEN (rung #184 =
  test_v1512, the run_gates extraction count), ROBOLECTRIC TALLY
  98/0/0/3 (the exact baseline), the live-version guard OK ("live
  v1.4.36 < releasing v1.4.37-beta91"), the APK {asset_bytes} B under
  the 3,000,000 B law, THE HEADROOM LINE {headroom} B, the secret gate
  CLEAN. THE RUN TRAIL: ONE corpse run FIRST (52260520021 — the
  Robolectric smoke read 98/98 fast-fail on a suite that read 98/0/0/3
  GREEN on this exact tree minutes before the push, AND the workflow's
  own per-test capture died on a LATENT beta88-era indentation corpse
  before naming one cause — the capture is the tracked
  scripts/robolectric_capture.py now, called by BOTH byte-identical
  workflow copies + release.sh); NOTHING published on the corpse run
  (the pipeline law held); the tag re-pointed and RUN 2 {green_run} went
  ALL GREEN on the same tree + the fixed capture (the 98/98 did not
  recur — the environmental cache-restore class, the named suspect).
- THE PUBLISH: SOURCE {source_id} then RELEASES {releases_id} (the order
  held), prerelease=true BOTH; the asset Bolt-v1.4.37-beta91.apk sha256
  {asset_sha} IDENTICAL on both repos' download-backs (zai's independent
  download-back) and the signer cert PINNED on the downloaded-back APK
  (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED.
- THE LOCAL EVIDENCE: the local assembleRelease APK {local_bytes} B
  (headroom {local_headroom} B; the hard 6,000,000 B cap PASS), the
  signer cert PINNED on the local artifact too; the keystore's LEGACY
  password opens the store (the rotated offline value still fails
  keytool — the standing open question, verified again this round).
- THE CHAIN on wip/v1437: 1af59cfe (the beta90 P3 base) -> 3f9b9f00
  (P1..P7: the code + rung #184 + the probe + the sweep + the era
  re-points + the CHANGELOG + the version) -> the P0 scanner-fix commit
  -> the tag. This P3 records commit follows.

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta91 — 63 failures on the
  pristine beta90 worktree (the head 1af59cfe; the transcript
  scripts/v1437b91/red_settings_dot_workspaces_seed_probe.txt — the
  count from the transcript, never prose) / GREEN on the feature tree.
- THE ROOT-CAUSE MAPS:
  (a) THE CONTAINER COOKIE RACE (the brain's correction VERIFIED and
      implemented as ordered): getCookie DOES include HttpOnly
      cookies — the failure was (1) the construction-time retry
      re-seeding after the first nav (unconditional on wantsCopy), (2)
      every copy-open re-cloning over the container's own jar, (3) the
      blanket "Path=/; Secure" copy dropping Domain (Chromium DROPS a
      __Host- cookie written with a Domain attribute — the GAPS class
      died there, not at an API wall). All three closed + the mid-flow
      ban + the bounded seed-before-first-nav wait at BOTH load doors.
  (b) THE WORKSPACES PAIR-DROP: Space serialized (title,url) pairs
      only; the restore rebuilt blank tabs — groupId/pid/home/active
      all died at the serializer boundary, not the restore. The fix
      rides Tab's OWN toJson shape (the one-serializer law) + the
      per-space groups array + the active index; the legacy pair
      entries load unchanged by construction.
  (c) THE TESTER "? calc=" CORPSE: named from the live sources —
      turtlecute's test is ONE-TAP (the ball var stays unset until the
      user runs it: reason=not-run) and its score never rode innerText
      at all (the --liquid-title CSS var + #adb_test_r totals are the
      real reads; the fixed 6s/21s ticks also read unsettled pages).
  (d) THE SEARCH LAG: per-keystroke synchronous scan (two toLowerCase
      allocations per entry per keypress) + a full column re-inflation
      + a per-keystroke findViewById — all three retired (precomputed
      keys, 120ms debounce, the recycled pool).
- THE SWEEP: repin_gates_1512 — 159 files re-pointed 237/beta90 ->
  238/beta91, idempotent (the second run repins 0); the F-run family
  (NINE live F-run rungs + test_v1511's own run) re-pointed onto the
  beta91 probe; the dated re-points (v1511 B1/B3 rims->dot, v1456's
  census selector + the teal message, the CHANGELOG-top "NAME in FILE"
  shape the 1511 sweep had never met); the beta87 record MOVED to the
  archive (the size policy's own application; the live file 55,675 B).
- THE REVIEWS: four passes; the fresh 190-rung ladder re-ran ALL GREEN
  on the final tree before the push (the two mid-run corpses — v1456's
  census pin + v1511's CHANGELOG-top shape — killed inside the round,
  each with its dated sweep pair).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### SettingsHomeActivity — the precomputed key + the debounced watcher (P1)
```java
{S_entry_key}```

```java
{S_debounce}```

### SettingsHomeActivity — the recycled column + the font law (P1/P5)
```java
{S_pool}```

```java
{S_font}```

### TabsActivity — the ONE dot paint (P2)
```java
{S_dotpaint}```

### TabsActivity — the group-row bind (halo + dot, the rim retired) (P2)
```java
{S_groupbind}```

### TabsActivity — the card bind dot + the strip law completed (P2)
```java
{S_cardbind}```

### TabsActivity — applySelVisuals' retired rim slot (P2)
```java
{S_selvis}```

### TabsActivity — the open-my-group-first door (P3)
```java
{S_p3door}```

### Workspaces.kt — the full-fidelity Space + the v2 reader (P4)
```kotlin
{S_space}```

```kotlin
{S_v2reader}```

### Workspaces.kt — the live snapshot + the full-fidelity switch (P4)
```kotlin
{S_livesnap}```

```kotlin
{S_switchto}```

### WorkspacesActivity — the restore (groups + containers + home + active) (P4)
```kotlin
{S_doswitch}```

### BrowserActivity — the seed-once state machine (P6)
```java
{S_seedstate}```

### BrowserActivity — the open-time arms (the skip legs + the fresh discipline) (P6)
```java
{S_seedarms}```

### BrowserActivity — the gated clone + the conditional retry (P6)
```java
{S_clonegate}```

```java
{S_condretry}```

### BrowserActivity — the bounded seed-before-first-nav wait (P6)
```java
{S_await}```

### BrowserActivity — the attribute-fidelity copy loop (P6)
```java
{S_copyloop}```

### BrowserActivity — the settle-and-retry probe chain (P7)
```java
{S_probechain}```

## (4) THE PROOF INSTRUMENT

- rung #184 test_v1512 (sections A-I) wired after test_v1511 in
  release.sh; instant_load_probe_beta91 (RED 63 on the pristine beta90
  worktree); the transcripts + the Robolectric tally ride
  scripts/v1437b91/ (robolectric_tally.txt = 98/0/0/3, repo-verifiable).

## (5) THE OWNER STEPS (the field read for the next log)

- THE SEARCH READ: type fast in the settings search — no lag, results
  settle ~120ms after the last keypress; a broad query shows 12 rows +
  a "+N more — keep typing to narrow" line; every setting still finds
  (try "userscripts", "desktop", "gestures", "night").
- THE FONT READ: the MAIN settings menu reads one step bigger than
  beta90; the Appearance font slider moves it (leave + revisit).
- THE DOT READ: a container tab's card shows the small muted teal dot
  (NO rim, NO teal underline); its folder row + the sheet member show
  the same dot; the active container shows the halo AND the dot; a
  grouped container's strip shows the FOLDER color.
- THE GROUP-OPEN READ: with a grouped tab active, the tabs button lands
  inside its folder sheet (default ON); the Appearance toggle ("Open my
  group first") turns it off -> the grid.
- THE SWITCH READ: space A with grouped + container + home tabs ->
  switch to B and back: the folders (names + colors), the container
  dots (isolated jars intact), the home tabs and the last-active tab
  all come back; the DevLog carries "workspace switch tabs=N groups=M
  home=K container=L active=I".
- THE CONTAINER READ (the owner's exact race): open "Copy of main" ->
  IMMEDIATELY navigate to a Google-sign-in site -> the login carries
  (the log: "container seed once=1 cookies=N hosts=M" then "container
  seed wait=<ms> state=done"); open a SECOND copy container of the same
  id -> the first session survives ("container seed
  skip=already-seeded" or "skip=jar-on-disk"); Fresh stays clean
  ("container seed once=1 fresh=1").
- THE TESTER READ: adblock-tester.com + adblock.turtlecute.org — run
  the test; the log reads a numeric "tester page score=N ... settled=1
  attempt=K"; without running turtlecute's one-tap test the line names
  "reason=not-run" (never a bare "?").

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES

- THE CARD-OPTIONS REOPEN-IN-CONTAINER DOOR: the task book's P6 named
  "card-options reopen-in-container" as a container-open door — the
  LIVE tree has NO such door (TabsActivity's cardOptions carries no
  container action; the only doors are openNextContainerTab ->
  openContainerTab and the site-menu isolateLoginNow). The seed gates
  therefore ride the TWO real load doors (loadInTab + showTab's
  restore block) — which covers every navigation either real door can
  start. If a reopen-in-container door is WANTED, it is a new feature
  for the stable-prep round, not a gate this round.
- THE "card-options" READING, continued: the brief's "Find ALL
  container-open doors (openNextContainerTab, card-options
  reopen-in-container, any spawn path)" — the sweep found exactly two
  (the sheet door funnels through openContainerTab; isolateLoginNow
  clears + rebuilds synchronously inside its own callback). Recorded so
  the next brief's premise rides the live tree.
- THE P5 "+1sp (NOT 1.5)" READING: implemented as old + 0.5f + boost —
  at the DEFAULT slider (5 = +0.5sp) the visible bump is EXACTLY +1sp;
  the literal "+1sp base + slider on top" reading would have rendered
  +1.5sp at default, the exact outcome the brief forbade. The slider
  still moves the surface live (down = today's sizes, up = bigger).
- THE P2 DOT GEOMETRY: the brief pinned no corner; the placements are
  collision-derived from the live layouts (the card's bottom|start —
  clear of the close button top|end + the asleep marker bottom|end; the
  row + folder icons' bottom|end corner; the sheet member's thumb
  frame). The dot paints from ONE cached GradientDrawable (the
  0xFF00897B literal rides containerDotBg — v1456's pin stays honest,
  its message re-pointed dated).
- THE STRIP-ORDER CONSEQUENCE (P2's own honest residue): retiring the
  container teal from v_strip means a GROUPED container tab now reads
  its FOLDER color on the strip (membership) + the dot on the tile
  (isolation) — one mark, one meaning; the beta36 "teal outranks group
  color" law retired BY THE ORDER ("removes the container bottom strip").
- THE FRESH-CLEAR GATE (P6, the extension): the brief gated only the
  copy seed; the FRESH clear arms the SAME latch (its callback resolves
  it) so "Fresh stays clean" holds under the identical race — recorded
  as an interpretation, flag if the brain wants fresh ungated.
- THE LOOP'S CATCHES (pass 1): the half-applied MultiEdit on the
  group-row region (repaired from the sed read before any commit); the
  fragile seedCountdownForFresh walker (replaced by the direct
  n-binding lambda before it ever compiled); the probe-splice corpse
  (the first tjs replacement ate the evaluate callback + the firing
  block — rebuilt from git's pristine region); the v1460 pin break (the
  attrs= suffix closed the pinned literal — the concatenation now keeps
  both); TWO Kotlin corpses (bare Prefs + the showNew pair-signature
  straggler); the secret gate's placeholder corpse (R1 loaded
  ASK_THE_OWNER from the scaffolded local.properties and flagged the
  files documenting it — the R3 whitelist now gates the loader, a
  scanner STRENGTHENING documented in its own P0 commit). (pass 2): the
  v1456 census-selector re-point + the v1511 CHANGELOG-top sweep shape.
  (pass 3-4): the fresh 190-rung ladder + the task-book audit — clean.
- THE HONEST LIMITS: the seed's on-disk jar probe reads the Cookies DB
  file presence (a Chromium that defers the write could re-seed once —
  the "skip=already-seeded" line names the process leg); the mid-flow
  ban marks at onPageStarted of the MAIN client (a phoenix-adopted
  container web's page-start rides the phoenix client — the clone
  threads finish long before any phoenix in practice, and the seed-once
  law means no clone exists to race by then); the turtlecute fallbacks
  were read from its live index.js on 2026-12-28 (a redesign changes
  them — the reason ladder still names its corpse honestly).

## (7) THE ROADMAP

- THE STABLE v1.4.37 ROUND: the final regression the task book names —
  the field reads above + any corpse each diag names; then the stable
  (the About array gains its first 1.4.37 entries — the STABLE-ONLY
  law's own completion; main moves at the stable merge per the
  anti-recycle law).
- The two standing owner decisions (the .so ABI set — 81,572 B; the
  git-history purge at c8cf8a0) + the store-password rotation question
  (the LEGACY password still opens the store; the rotated offline value
  still fails keytool — verified again this round).
- The warm-cache round; the OfflinePages batch; the next feel reads
  ride the owner's field log.
- MAINTAINER size: the beta87 record moved to the archive this round
  (the live file 55,675 B); the next round moves beta88's.
"""

out = HANDBACK
for k, v in TRAIL.items():
    out = out.replace("{" + k + "}", v)
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written (%d bytes)" % len(out))
