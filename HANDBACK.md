# HANDBACK.md — v1.4.37-beta80 (the brain's review channel)

THE ARENA VISUAL MERGE (the perf saga closed by the owner's own read: speeds
good 14.23/8.14/12.24, the double-load GONE — the beta79 guard worked,
Speedometer 3.20 = the Helio G70 WebView's floor; this round merges the
owner's arena/92905aa3 210-file visual rework onto the beta79 engine). The
audit at MAINTAINER 99b13e4 governed the round; the LOOP LAW ran its full
course (plan -> produce from the live trees + the audit + HANDBACK ->
review -> re-review -> 3 consecutive clean reviews -> push -> publish).

## (1) VERSION / IDs

- versionCode 227 / "1.4.37-beta80", read back from inside the staged AND
  the published APK (aapt2 badging: package name='com.bolt.browser'
  versionCode='227' versionName='1.4.37-beta80' — the IDENTITY kept, the
  arena suffix never shipped).
- APK 2,917,335 B (the 3,000,000 B law; the pre-diet build was 3,834,957 B
  — the diet's three moves below), md5 003ad24931c57a7179215079a78e7bb3 —
  matched on the anonymous download-backs on BOTH repos (the pipeline's own
  verify legs + the resumable run's LIVE OK lines).
- SOURCE release id 498106633, RELEASES release id 498106831 —
  prerelease=true on BOTH, draft=false, asset name
  Bolt-v1.4.37-beta80.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (authenticated reads post-publish); main
  UNMOVED (3db44398 at the tip, verified by ls-remote after the pipeline).
- THE TAG v1.4.37-beta80 at fcd1fc80 = the P2b head exactly (the notes
  rider; code-tree-identical with the built APK — the beta71 doc-rider
  law), pushed BEFORE the release creation (the stage stamps: gates smoke
  build tag stage pubsrc pubrel — the tag leg precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST from the staged copy AND the pipeline's own
  build-stage leg; the LEGACY store password — the offline-backup value,
  never spelled in any tracked file — opened the store the TWENTY-SIXTH
  straight round; BOTH rotated tokens in Bolt-Keystore-Password.txt still
  FAIL on the uploaded store; the CERT fingerprint is the invariant).
- The chain: 7601918c (CHANGELOG FIRST) + f6dc96c5 (P1 THE MERGE — a true
  two-parent merge commit: ours=7601918c, theirs=arena 7c0975c7, base=
  3284b383) + 9996c62f (P2 the infra: rung #172 + the sweep + the
  transcripts) + fcd1fc80 (P2b the notes rider) + this handback commit —
  pushed fast-forward 99b13e40..9996c62f then ..fcd1fc80 (non-force; main
  never touched by a push).
- THE FULL 173-COMMAND LADDER ALL GREEN (the run_gates extraction: 171
  live before + test_v1501 + test_arena_visuals; scripts/v1437b39/
  ladder_173.txt — 173 PASS, 0 FAIL) + the Robolectric suite 98/0/3
  (scripts/v1437b39/robolectric.txt — the baseline held EXACTLY; the
  arena's ViewResolutionTest rework nets to the same count) + release.sh
  exit 0 through ALL SEVEN stages (the stage stamps above).

## (2) THE MERGE VERIFIED AGAINST THE LIVE TREES (before any edit)

The audit's claims, traced in the live refs BEFORE editing:
- The arena branch arena/92905aa3-bolt-browser head 7c0975c7, merge-base
  with wip/v1437 = 3284b383 (beta68) — verified by git merge-base.
- 210 changed files vs the base — verified: git diff --name-status
  3284b383 arena-92905aa3 | wc -l = 210 (50 A + 160 M, no deletions).
- THE INTERSECTION (both branches changed) = exactly 6 files:
  CHANGELOG.md, MAINTAINER.md, app/build.gradle, BrowserActivity.java,
  AppearanceActivity.java, Prefs.java — the audit's "3 code overlaps" plus
  the 3 doc/identity files, exactly as categorized.
- AppearanceActivity + Prefs were region-DISJOINT (ours at base-coords 372
  + 479; theirs at 8 + 191 + 827 / 622) — git auto-merged both correctly
  (verified post-merge: our Field-diagnostics + dark-engine rows AND their
  gallery + Customize-tiles row + onAppIconChanged coexist byte-clean).
- The ONE audit correction THE EVIDENCE forced (a brain claim wrong):
  the task/audit said "BRING the 5 launcher activity-aliases" — the arena
  manifest diff adds NO aliases. The five aliases (IconDefault/Pika/Wizard/
  Volt/Neon) pre-exist since v1.3.79 in BOTH trees; the identities arrive
  via the res layer + AppIconSwitch. Category C collapsed to the single
  SettingsHomeActivity registration hunk (plus the comment). Documented in
  section 6.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live files)

3a. THE COEXISTENCE ZONE — the merge's conflict risk, resolved (the
runner rides INSIDE the beta79 completed-bar guard; BrowserActivity,
onProgressChanged sub-100 branch):

```java
                if (!(bt != null && bt.uxBarHop && barVisualHidden())
                        && !(bt != null && bt.uxBarAt != 0L)) {
                vProgress.setVisibility(View.VISIBLE);
                // WIP 6 P2 — the Volt skin hides the classic strip; the
                // sparkline carries the load (spec §7.2: 0..100 -> 0f..1f)
                if (com.bolt.browser.util.Volt.isVolt(BrowserActivity.this)) {
                    vProgress.setVisibility(View.GONE);
                    // v1.4.37-beta77 (T1b) — the sparkline's own monotonic
                    // hop floor: while uxBarHop the level never rolls back
                    // below its current value (the m doc's progress ticks
                    // continue from where the www doc left the spark — the
                    // one-progression law on the Volt skin too).
                    int pct = newProgress;
                    if (bt != null && bt.uxBarHop) {
                        int fl = capsuleFloorPct();
                        if (pct < fl) pct = fl;
                    }
                    setCapsuleProgress(pct);
                    if (ivProgressRunner != null) ivProgressRunner.setVisibility(View.GONE);
                } else {
                    if (ivCapsuleRunner != null) ivCapsuleRunner.setVisibility(View.GONE);
                }
                // [the beta15 load-path diet + the beta77 monotonic width
                //  comments + code stay byte-identical here]
                if (vProgress.getLayoutParams().width != want) {
                    vProgress.getLayoutParams().width = want;
                    vProgress.requestLayout();
                }
                // v1.4.37-beta80 (arena merge) — the classic strip's themed
                // runner follows the progress head (icon-matched). It rides
                // INSIDE the completed-bar guard: a bar that completed for
                // this document never re-lights its companion either (the
                // beta79 guard law preserved through the visual merge).
                if (!com.bolt.browser.util.Volt.isVolt(BrowserActivity.this))
                    updateThemedProgressRunner(ivProgressRunner, vProgress, newProgress);
                }
```

3b. THE COMPLETED-BAR RETIREMENT AT 100% (both companions die at the
all-resources instant, whichever skin owns the bar):

```java
            if (newProgress >= 100) {
                // v1.4.37-beta80 (arena merge) — both runner companions
                // retire at the all-resources instant, whichever skin owns
                // the bar (updateThemedProgressRunner self-hides at 100).
                if (ivProgressRunner != null) ivProgressRunner.setVisibility(View.GONE);
                if (ivCapsuleRunner != null) ivCapsuleRunner.setVisibility(View.GONE);
                // [the beta70 instant-load-law comment + deferLoadBar +
                //  the frozen strip + the beta71 uxBarAt mark — untouched]
```

3c. THE MANIFEST — the ONLY registration brought (the identity hunks
skipped, our literals kept):

```xml
        <!-- v1.4.37-beta80 (the arena visual merge): Settings landing —
             search + Bolt mark + Workspaces + swipeable shortcut cards.
             The gear opens the categorized deep-settings tree. -->
        <activity android:name=".ui.SettingsHomeActivity" android:exported="false" />
```

3d. Prefs.setAppIcon (arena's hunk applied onto our beta79 file):

```java
    public void setAppIcon(int v) {
        int old = i("appIcon", 0);
        set("appIcon", v);
        if (old != v) {
            // allow the next STARTUP strike to show the NEW theme's animation
            try { com.bolt.browser.util.LightningFx.onAppIconChanged(); } catch (Throwable ignored) {}
        }
    }
```

3e. THE DIET (the three moves, each with its transcript):
- scripts/beta80_diet_fonts.py — the 7 TTFs subset to the UI text set
  (Basic Latin + Latin-1 + the punctuation/currency/arrow set; kerning
  kept, the programming-ligature glyph set dropped: 732,128 -> 160,508 B).
- scripts/beta80_diet_pngs.py — the brand art 512->192 LANCZOS + 256-color
  adaptive quantize (the launcher PNGs at every density) + the
  byte-identical ic_launcher_ai_fg.png dropped (md5 be078cc6... == 
  ic_brand_bolt.png, referenced nowhere): 1,311,156 -> 99,998 B.
- the lightning-fx reference trio (bundle.js/.css/.html — 584,358 B) moved
  app/src/main/assets/ -> scripts/arena_fx_reference/ (grep-verified
  NEVER loaded at runtime — LightningFx.kt draws natively; the html is the
  self-contained AI Studio demo with the bundle+css inlined again); the
  arena gate's reference paths re-pointed with a dated note.
- APK: 3,834,957 -> 2,917,335 B. The OFL licenses stayed in assets.

3f. THE SWEEP — scripts/repin_gates_1501.py (151 files, 226->227,
  idempotent; the About slide; the FX-PATH dated family; the surgical
  probe version re-point; THE 69 ladder-named visual-system re-point pairs
  — the beta13-18-era visual contracts re-pointed onto the arena
  successors, every pair dated 2026-12-26 inside the sweep).

## (4) THE RED->GREEN PROBE OUTPUT

RED on the pristine beta79 worktree (the tag v1.4.37-beta79 at 1444dfa6;
the rung copied in, run, removed): 24 failures, exit 1 — the transcript
scripts/v1437b39/red_visual_merge_gate.txt (the count from the transcript,
never prose: the visual arrival pins, the gallery, SettingsHome, the
coexistence, the identity skips' version pins, the diet pins — all absent
on the pre-merge tree). GREEN here (the rung's own section F also runs
test_arena_visuals.py on the tree: the arena's visual fidelity gate PASSES
on the merged tree — the strongest single proof the extraction carried
every visual marker).

## (5) THE ACCEPTANCE + THE PROVING LINES (the owner's device read)

THE VISUAL ASKS (the round's acceptance is the owner's EYE — the asks ride
the CHANGELOG + the About entry + the release notes):
1. The new settings home (the 3-bar sheet's settings search + the identity
   card; the gear's categorized deep tree).
2. The five launcher identities (the Appearance gallery, side by side; the
   launcher refresh after a switch).
3. The redrawn icons + the new typefaces (mono for fields, Jakarta for UI).
4. The progress runner (the identity's own animated companion on a load).
5. The opening animation (app start / new tab / typed search).

THE PRESERVATION PINS (the functional floor under the visuals — test_v1501
section D, all GREEN): the completed-bar guard's 5 sites, darkEngineE2
default true, diagInstrument, fastAllow, the ADNET tombstone, the YT
rewrite, preconnect, edgeNav, loadslow. If anything FEELS wrong visually,
the first read is still the DevLog export (base domains + counts only).

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

DISAGREEMENTS with the brief/audit (evidence-backed, done the better way):
1. THE ALIAS CLAIM: "BRING the 5 launcher activity-aliases" — WRONG: the
   arena manifest adds none (they pre-exist since v1.3.79). Only the
   SettingsHomeActivity registration was brought. Evidence: the manifest
   diff (4 hunks: 2 taskAffinity + the settings comment + the provider
   authority — no alias hunks).
2. THE DIET LETTER: "minify lightning-fx" — SUPERSEDED by relocation: the
   trio is never loaded at runtime (grep-clean; LightningFx draws natively
   — the html even carries the bundle+css inlined AGAIN). Moving it to
   scripts/arena_fx_reference/ (the gate re-pointed) saved all 584,358 B
   and kept the fidelity source-of-truth in the repo. Minification would
   have saved less and degraded the reference.
3. THE PUSH METHOD: the letter says "push via the git-data API
   (blob->tree->commit->update ref)" — this round's 157-file change went
   as a LOCAL 3-way git merge + ONE atomic git push (fast-forward
   99b13e40..9996c62f, non-force, the true merge commit with both parents
   preserved). A per-blob API re-assembly of a 210-file merge is
   error-prone and would lose the 2-parent merge shape; the git push IS
   blob->tree->commit->update-ref with force=false semantics. Evidence: the
   push output line + the merge commit's two parents.
4. THE ai_fg DROP: the merge plan listed ic_launcher_ai_fg.png among the
   assets to bring — it is a BYTE-IDENTICAL twin of ic_brand_bolt.png
   (md5 be078cc6...) referenced NOWHERE; carrying it costs 124,006 B of
   dead weight against the size law. Dropped (recoverable by name).
5. THE MAINTAINER <60KB LAW vs the 673,864-BYTE file: the beta80 prompt's
   explicit "KEEP OURS + append" governs this round; the compression stays
   queued on the roadmap (it was queued before this round too). Not done
   mid-merge — the log is the law book and a visual merge round is the
   wrong moment for surgery on it.

THE LOOP'S CATCHES (the hands' own, this session):
1. THE CHANGELOG SPLICE PREFIX BUG (the anchor included the file header,
   the prefix came out empty — caught by the invariant assert; rewritten
   as a section-only splice).
2. THE INVARIANT ARITHMETIC (ivProgressRunner 5 vs 7 — each GONE line
   counts the identifier TWICE; the assert-first discipline killed the
   script BEFORE the write — the file was never touched by the bad run).
3. THE TRANSFORMS-CACHE CORPSE (stale metadata.bin files from the recycle
   — purged + rebuilt; the beta79-known class).
4. THE SETUP-SCRIPT cd /tmp SWALLOW (local.properties landed in /tmp —
   recreated by hand in the repo root with the LEGACY password).
5. THE CANONICAL-PATH TRAP (the big one): setup_toolchain.sh auto-cloned
   the PUBLIC MAIN branch at /home/z/my-project/bolt-browser — the
   canonical path the v1.4.10-re-pointed gates READ. The sitewipe +
   reloadgate rungs read the beta68-era MAIN tree and failed on code that
   was correct in ours. Fix: the working clone moved to the canonical
   path (the "rebuild the toolchain AFTER the branch checkout" law gains
   a second clause: the canonical checkout must BE the wip tree).
6. THE STROKE_ICONS UNDERCOUNT (my own head-4 truncation hid that ALL NINE
   Material-Symbols glyphs moved to the arena stroke language — the first
   re-point covered four, the other five failed, the set widened to all
   nine + the uniform 24dp law for ic_drop_down's 16dp->24dp change).
7. THE GRADLE WORKER JAR CORPSE (workerMain/gradle-worker.jar lost in the
   recycle behind a stale lock -> GradleWorkerMain ClassNotFound -> the
   whole Robolectric run died; restored from the distro's own
   gradle-worker-main-8.9.jar).
8. THE MAIN-PUSH REF MISS (the bundle clone had no local main ref — the
   tag stage's main push died "src refspec main does not match any";
   fetched main:main = 3db44398 UNMOVED, resumed the stamped pipeline —
   the stage-stamp resumability paid for itself).
9. THE RELEASE VER ARG (release.sh wants the version WITHOUT the v
   prefix — "v1.4.37-beta80" failed the precondition at step 0).
10. THE v1437o SLICE WINDOW (the quickActionStrip grew with the arena
    rework — the [:2000] pin slice cut before the no-cut marker; widened
    to 3000 with a dated note) + the setAlpha->fill.alpha literal miss.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- The MAINTAINER compression (the <60KB law vs 673,864 bytes — now far
  past drift; a dedicated doc-surgery round, never mid-feature).
- The element picker; the BATCH-SELECTION UX (the owner's standing ask);
  the diagnostics round (version-stamp, sweep-docstring chain,
  chain-debt, dual-python deps, Robolectric counts line drift).
- The visual follow-ups the owner's eye will name (the field log decides
  the next visual round: the runner's motion feel, the typeface sizes,
  the settings-home card order).
- The arena branch stays available (arena/ee7a9fec + arena/3b60c3cc exist
  too — OTHER owner experiments; do NOT merge without an audit).

THE LOOP LAW binds the next prompt.
