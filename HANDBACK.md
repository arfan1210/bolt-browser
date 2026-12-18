# HANDBACK.md — v1.4.37-beta49 (the brain's review channel)

ONE COHERENT BUG (the brief's law): colorful raster data:URI favicons
rode the root inversion on google search results — the YouTube circle
PINK not red, the FB white-f BLACK-on-blue not white-on-blue, the IG
gradient off. No regression may touch beta41-48 (cricinfo force-hold +
flags, github native hold, TDS light, dhakatribune thumbs, the
rendered viewport, the fs pair, the disk layer, the seed reasons).
Perf and the element-picker are QUEUED (beta50/beta51 — the roadmap,
not this round).

## (1) VERSION / IDs

- versionName: **1.4.37-beta49** — versionCode: **196**
- Release tag `v1.4.37-beta49` at commit **6d84da5** (the round-infra
  commit: test_v1469 + repin_gates_1469 + the release.sh rung #110 +
  the version pins + the About entry + the CHANGELOG; the round's chain
  bb54477 (P1 — the raster-data split) → 6d84da5 (P2 — the infra) →
  this handback commit rides above on wip/v1437; the BRAIN's docs-only
  commits 912c162 + 49ac735 sit below P1)
- LIVE on BOTH: SOURCE id **487528529**, RELEASES id **487528687**,
  prerelease=true on BOTH (the beta law); APK **2,640,816 B** md5
  **e580e25033d251c5289d326f997881f4**; download-back verified +
  anonymous live download verified on BOTH; cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460829
  38ae4** (apksigner-verified BEFORE publish — the pinned key; the
  store opened with the LEGACY password again, keytool-verified first,
  the CERT fingerprint the invariant); /latest keeps **v1.4.36** on
  BOTH (re-verified after the publish); release.sh exited 0
  end-to-end.
- Gates: the FULL **110-rung** ladder green (test_v1469 is rung #110)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (testDebugUnitTest exit 0; the compile leg pre-fetched before the
  fresh-cache jar legs — the standing recycled-sandbox recipe).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE (no correction
needed — the brain's brief held on every point)

The round's first law: verify before editing. Verified, with evidence:
- THE ROOT: monoOf's IMG ladder carries EXACTLY the briefed shape
  (`var pm=pixMono(el); if(pm!==null)return pm;
  if(su.indexOf('data:')===0)return true;`) — a raster data: that
  pixMono could not sample (undecoded at walk time, or the PIX_MAX=48
  budget) got a STRONG mono verdict and rode F.
- THE DEFER GATE: `!rides` + (0-rect || undecoded) — a strong-true
  element was IC'd at the walk and NEVER queued (confirmed verbatim).
- THE BUDGET: NO cnt.pix reset anywhere in darkSmartJs (grep-verified)
  — the 1s/3s re-passes sampled NOTHING after a budget-exhausted walk.
- photoish EXCLUDES data: (confirmed: `if(!s||s.indexOf('data:')
  ===0)return false;`).
- THE LOG EVIDENCE: the attached log carries `dark icons
  www.google.com small=3064 ... mono=2073 ... pix=0 ... unk=1` and
  later `mono=2984 pix=2` — the shortcut's own signature (a
  cross-origin gstatic favicon would be tainted → unk, NOT mono; the
  mono bucket IS the data: path).
- THE MATH (verified numerically with the spec filter matrices this
  round): F = invert(1) hue-rotate(180deg) contrast(1.05) sends
  **#FF0000 → #FF9393 (PINK)**, **#FFFFFF → #000000**, **#1877F2 →
  #3DA0FF** — all three exactly as the brain computed, all three the
  owner's report.

## (3) THE VERBATIM FINAL CODE (every changed shape)

### 3a. monoOf's IMG ladder — THE RASTER-DATA SPLIT

```
                + "var pm=pixMono(el);"
                + "if(pm!==null)return pm;"
                // v1.4.37-beta49 — THE RASTER-DATA SPLIT (the brain's
                // brief; the 12-18 field log's brand-logo corpse: google
                // search favicons are raster data:URI PNGs — a YouTube
                // red circle read PINK, the FB white-f read BLACK-on-blue,
                // the IG gradient off. THE CORPSE: this branch treated
                // EVERY data: URI as a CLEAR glyph — a raster data: that
                // pixMono could not sample (undecoded at walk time, or the
                // PIX_MAX=48 budget) got a STRONG mono verdict, rode the
                // root inversion F, and the defer gate's !rides leg never
                // re-decided it — permanently inverted (the log's own
                // signature: small=3064 mono=2073 pix=0 unk=1). F is
                // hue-APPROXIMATE (invert(1) hue-rotate(180deg)
                // contrast(1.05) sends #FF0000->#FF9393 PINK,
                // #FFFFFF->#000000, #1877F2->#3DA0FF — verified
                // numerically this round): colorful content must NEVER
                // ride it (the beta47 tainted-preserve law) — the raster
                // data: class is the hole beta47 left. THE LAW: only
                // data:image/svg KEEPS the mono claim (a vector glyph is
                // mono-class; the SVG paint law also speaks); a raster
                // data: the pixels could not answer returns NULL
                // (UNKNOWN) + the __boltDR marker — ridesFlip's unknown
                // leg PRESERVES at face value and the defer queue re-
                // decides once the sampler can speak (pixMono samples the
                // clean same-origin raster: colorful->false stays
                // preserved; mono->true rides then). (no double quotes
                // in body comments — the extractor law)
                + "if(su.indexOf('data:image/svg')===0)return true;"
                + "if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}"
                // v1.4.37-beta47 (FIX 1) — THE TAINTED-PRESERVE LAW (the
                //  cricinfo country-flags corpse: colorful content must
                //  NEVER ride the inversion): the v1.4.24 intrinsic-size
                //  proxy is RETIRED from the mono claim — a country flag
                //  is intrinsically tiny (24x16 class) and the proxy read
                //  every tainted flag as an icon asset, so the ride
                //  inverted its colors. THE NEW LADDER: pixels decide when
                //  they can (pixMono); the CLEAR signals survive the
                //  unknown (a data: URI inline asset rides as a glyph; the
                //  photoish markers name content the other way); everything
                //  else unknowable (tainted cross-origin, undecoded, the
                //  sampler budget) PRESERVES at face value — the deferred
                //  queue re-decides honestly once the pixels land (a mono
                //  glyph rides then; a colorful photo stays) and the
                //  rescue pass still lifts DARK same-origin glyphs. Census:
                //  flg (marker preserves) + unk (unknown preserves), both
                //  deduped per element through the __boltSc census marker.
```

### 3b. ridesFlip's unknown-preserve leg — THE dur CENSUS

```

if(su.indexOf('data:image/svg')===0)return true;"
                + "if(su.indexOf('data:')===0){try{el.__boltDR=1;}catch(x){}return null;}"
                // v1.4.37-beta47 (FIX 1) — THE TAINTED-PRESERVE LAW (the
                //  cricinfo country-flags corpse: colorful content must
                //  NEVER ride the inversion): the v1.4.24 intrinsic-size
                //  proxy is RETIRED from the mono claim — a country flag
                //  is intrinsically tiny (24x16 class) and the proxy read
                //  every tainted flag as an icon asset, so the ride
                //  inverted its colors. THE NEW LADDER: pixels decide when
                //  they can (pixMono); the CLEAR signals survive the
                //  unknown (a data: URI inline asset rides as a glyph; the
                //  photoish markers name content the other way); everything
                //  else unknowable (tainted cross-origin, undecoded, the
                //  sampler budget) PRESERVES at face value — the deferred
                //  queue re-decides honestly once the pixels land (a mono
                //  glyph rides then; a colorful photo stays) and the
                //  rescue pass still lifts DARK same-origin glyphs. Census:
                //  flg (marker preserves) + unk (unknown preserves), both
                //  deduped per element through the __boltSc census marker.
                + "if(photoish(el)){try{if(el.__boltSc&&!el.__boltFG){el.__boltFG=1;cnt.flg++;}}catch(x){}return false;}"
                // the UNKNOWN stays tri-state (null): ridesFlip's unknown
                // leg owns the preserve decision (the named-wrapper ride +
                // the unk census) — a STRONG false here would kill the
                // clear-glyph survivors (the beta47 probe caught exactly
                // that: the named wrapper rides through mn===null).
                + "return null;}}catch(x){}"
                + "return false;}catch(e){return false}}"
                // v1.4.37-beta29 (P3) — THE SVG-TEXT RIDE (the
                // black-text-stays-black corpse, the svg half: a wordmark
                // or heading drawn as SVG <text>/<tspan> glyphs sat under
                // the media counter F^-1 at FACE VALUE — its black ink
                // stayed black on the inverted dark page, whatever its
                // size, because the >64px content
```

### 3c. The defer gate — THE RASTER-DATA DEFER LEG

```
try{if(el.__boltDR&&!el.__boltDU){el.__boltDU=1;cnt.dur++;}}catch(x){}"
                + "return false;}"
                + "return named&&!photoCtx(el);"
                + "}catch(e){return false}}"
                // v1.4.20 — the icon-font detector: glyphs drawn by an icon
                // FONT ride the text-color floors; the matcher only decides
                // whether the glyph-thickening / raise is safe to apply
                // (never on body text)
                + "function iconFont(cs){try{"
                + "var f=cs.fontFamily||'';"
                + "return /icon|glyph|awesome|feather|typicon|octicon|remix|dashicons|icomoon/i.test(f);"
                + "}catch(e){retur
```

### 3d. rePass — THE RE-PASS BUDGET RESET

```

try{if(el.__boltDR&&!el.__boltDU){el.__boltDU=1;cnt.dur++;}}catch(x){}"
                + "return false;}"
                + "return named&&!photoCtx(el);"
                + "}catch(e){return false}}"
                // v1.4.20 — the icon-font detector: glyphs drawn by an icon
                // FONT ride the text-color floors; the matcher only decides
                // whether the glyph-thickening / raise is safe to apply
                // (never on body text)
                + "function iconFont(cs){try{"
                + "var f=cs.fontFamily||'';"
                + "return /icon|glyph|awesome|feather|typicon|octicon|remix|dashicons|icomoon/i.test(f);"
                + "}catch(e){retur
```

### 3e. The census + the reader

```java
+ "var cnt={{small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,
  pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0}};"
```
(the dur:0 tail; the darkCountJs reader grew
`+' dur='+(o.dur||0)` after unk= — the acceptance's own decomposition:
`dark icons <host> ... flg=N unk=N dur=N`).

## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_logo_probe_beta49.py — the node mock-DOM
harness (the v1426/beta48 pattern), extended with the per-element
pixel-truth canvas mock (getImageData reads the element's __imgData)
and the controllable timer queue the deferred cases need (the census
readback lands between the 1s and 3s sweeps — the field's own
timing).**

**RED on the pristine beta48 worktree (the v1.4.37-beta48 tag,
measured live):**

```
THE LOGO PROBE (darkSmartJs walk + the deferred re-decide):
probe FAIL: case 1: colorful raster data: undecoded PRESERVES (no IC — the beta49 fix; the beta48 tree RODE it)
  probe FAIL: case 1: the dur census counts the raster-data unknown preserved
  ok: case 2: mono svg data: RIDES (the vector half keeps the mono claim)
  ok: case 3: mono raster data: icon-named wrapper RIDES (the named leg before the census)
  ok: case 4: decoded colorful raster data: PRESERVES (the pixel truth answered false)
  ok: case 4: no dur census (the pixels answered — not the unknown class)
  probe FAIL: case 5: decoded mono raster data: NOT IC at the walk (preserved — the fix)
  probe FAIL: case 5: decoded mono raster data: RIDES via the deferred re-decide (late>=1)
  probe FAIL: case 6: budget-exhausted decoded raster data: preserved at the walk (pixMono null at the dead budget)
  ok: case 6: the re-pass budget reset re-samples it -> RIDES (the stranding corpse dead)
  ok: case 6: the sampler actually sampled at the 1s sweep (pix= the sweep's own count — the readback moment)
  ok: case 6: the ride SURVIVES the 3s sweep (the IC latch — no churn)
PROBE: RED (the legacy law — the beta48 tree rides the colorful raster data:)
```

The honest read of case 6 on RED: its "rides" sub-assertion is VACUOUS
there — the favicon was already IC'd AT THE WALK by the shortcut, so
`contains(__boltIC)` is trivially true; the case's own RED tell is the
"preserved at the walk" sub-assertion failing (it was NOT preserved —
it rode at the walk). Cases 5 and 6 prove the same for the mono class:
on beta48 there WAS no preserve-then-re-decide — the shortcut decided
at the walk, and the "deferred leg" was vacuous.

**GREEN on this tree:**

```
THE LOGO PROBE (darkSmartJs walk + the deferred re-decide):
ok: case 1: colorful raster data: undecoded PRESERVES (no IC — the beta49 fix; the beta48 tree RODE it)
  ok: case 1: the dur census counts the raster-data unknown preserved
  ok: case 2: mono svg data: RIDES (the vector half keeps the mono claim)
  ok: case 3: mono raster data: icon-named wrapper RIDES (the named leg before the census)
  ok: case 4: decoded colorful raster data: PRESERVES (the pixel truth answered false)
  ok: case 4: no dur census (the pixels answered — not the unknown class)
  ok: case 5: decoded mono raster data: NOT IC at the walk (preserved — the fix)
  ok: case 5: decoded mono raster data: RIDES via the deferred re-decide (late>=1)
  ok: case 6: budget-exhausted decoded raster data: preserved at the walk (pixMono null at the dead budget)
  ok: case 6: the re-pass budget reset re-samples it -> RIDES (the stranding corpse dead)
  ok: case 6: the sampler actually sampled at the 1s sweep (pix= the sweep's own count — the readback moment)
  ok: case 6: the ride SURVIVES the 3s sweep (the IC latch — no churn)
PROBE: GREEN (the beta49 law holds)
```

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device
re-test list)

**GOOGLE SEARCH RESULTS (the three brand logos face value):** the
YouTube circle RED, the FB white-f WHITE-on-blue, the IG gradient its
own — no `__boltIC` on the favicons. The census line decomposes the
decisions: `dark icons www.google.com small=N ic=N ... mono=<DROPS>
... pix=<RISES> ... dur=<RISES>` — mono drops (the shortcut no longer
claims the raster data: class), pix rises (the deferred re-decide
SAMPLES the favicons once decoded — the budget reset), dur names the
raster-data unknowns preserved (the class the fix owns). A mono data:
glyph still rides late (`late>=1` per re-decided glyph — the deferred
leg, never stranded).

**UNCHANGED (the frozen set):** cricinfo force-hold (`force-apply/
force-hold ... isDarkNow=0 vp=d0l8x0`) + the flags at face value
(the flg/unk census); TDS light-under-dark-UI; the dhakatribune thumbs
(mc/mcl); github native hold (vp=d0l0x8); youtube/freebuff/anikoto
native-site + no seed line ever again (the disk layer); fullscreen
true colors (the fs dark strip/restore pair); no white pre-load flash
(the seed reasons); the vp tail on every decision line; the audit
family; Save-diagnostics (.txt) — all byte-untouched this round (the
frozen pins in the ladder re-verified green).

## (6) THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. **No diagnosis correction this round — the brief held on every
   point** (the first round since the beta48 precedent where the live
   tree verified the brain's root analysis verbatim: the anchor, the
   defer gate, the missing budget reset, the photoish exclusion, the
   log signature, and the math — all reproduced, the math
   NUMERICALLY). Recorded because the precedent demands the check,
   not because a correction was found.
2. **The deferred-leg fixtures were VACUOUS on beta48 — now REAL:**
   the standing v1426/v1427 gate probes' "plain undecoded icon becomes
   IC after its load" cases passed on beta48 without exercising the
   deferred leg at all — the data: shortcut IC'd their plainIcon
   fixtures AT THE WALK, so the load-listener path never ran. The
   re-point (the parity_probe_beta44 canvas-mock pattern + mono pixel
   truths on the fixtures) makes them REAL preserved-at-walk →
   re-decided-at-load tests, and their harnesses gain the pixel-truth
   canvas mock — the beta47 precedent applied again (the LAW is held
   by the PIXELS now). The brain did not name these; the round's own
   discovery while re-pointing.
3. **The census pix semantics after the reset: per-sweep, not
   cumulative.** cnt.pix=0 at each rePass makes the readback read the
   LAST sweep's sample count — in the field, the 2.5s readback lands
   BETWEEN the 1s and 3s sweeps, so it reads the 1s sweep's count (pix
   rises 0→~48 on google as the favicons decode; the pixCache holds
   the answered verdicts so the 3s sweep never churns). The probe
   models the field timing exactly (drain the 1s timer, assert, drain
   the rest). The brief's "pix must RISE" acceptance holds; the
   semantics are documented here so the next log is read correctly.
4. **The probe's case-6 vacuity on RED named honestly** (section 4):
   the ride assertion alone cannot distinguish RED from GREEN (IC at
   the walk vs IC after the re-pass) — the "preserved at the walk"
   sub-assertion is the real tell. Every RED case carries at least one
   non-vacuous failing assertion.

## (7) THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) THE RECYCLED SANDBOX again: checkout + toolchain + keystore gone —
restored from the github remote (the BRAIN's docs-only commits were
already on wip/v1437), toolchain re-grafted, keystore restored from
the offline backup (LEGACY password, keytool-verified first — the
cert the invariant). (b) THE STALE GRADLE TRANSFORMS again (the
beta48 lesson's sibling): `.gradle-home/caches/8.9/transforms`
metadata unreadable → rm the dir, gradle regenerates; the fresh-cache
jar legs needed the compile pre-fetch FIRST (v1426/v1427/v1435's jar
gates read the gradle cache — empty until a build runs). (c) THE
REPIN SELF-EXCLUDE near-miss: the generator's name-replace
('repin_gates_1468.py' → '1469') already rewrote the exclude line
globally, so the explicit exclude edit missed its anchor and the first
generator attempt died on the assert — the SECOND attempt (without
the redundant edit) landed correct (verified: the sweep excludes
itself; the frozen 1461-1464 stay frozen; 1465-1468's docstrings took
the standing 1-line cosmetic drift, branches verified intact). (d) THE
CENSUS-READBACK SEMANTICS bug in the probe's own first cut: the
assertion `pix>=49` assumed cumulative counts — after the reset the
readback reads per-sweep; the fix models the field timing (drain the
1s sweep first) — the assertion and the law now agree.
