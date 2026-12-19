# HANDBACK.md — v1.4.37-beta54 (the brain's review channel)

ONE COHERENT BUG (the brain's beta54 brief, MAINTAINER 8e7df56 — the
docs-only commit the brain pushed after the beta53 handback; the owner's
12-19 17:22 beta53 log: YouTube STILL purple + IMDb yellow now off
too — the log read vr=1 + vividride=svg|inline|sg|#D93025 while the
preserved list carried IMG|dsvg|pr|#EA4335, so the beta53 widening
fixed the root-none child door and the INLINE svg rode a DIFFERENT
door). The fix is ONE law — the vivid-child veto made UNIVERSAL: a
root-paint leg that would ride now consults childVividHex first, at
every door (monoOf's three legs + the rescue's root-paint half — the
hands' addition to the brief's wiring list, measured RED first). No
regression may touch beta41-53 (the frozen set below). Inversion speed
and the element-picker stay QUEUED (beta55/beta56 — the roadmap, not
this round); the version-stamp fix rides a diagnostics round. Blur
DROPPED (owner).

## (1) VERSION / IDs

- versionName: **1.4.37-beta54** — versionCode: **201**
- Release tag `v1.4.37-beta54` at commit **1cfc6aa** (the P2b tip); the
  round's chain 5b8f4fc (P1 — the universal vivid-child veto: the three
  root-paint legs + the rescue-door veto + the beta54 probe + the dated
  re-points: the beta52 + beta53 probes' case-6 other-door riders + their
  darkSvgEl window statics + their docstring notes) -> 6fef507 (P2 —
  test_v1474 the rung #115 + repin_gates_1474 (145 files, idempotence
  verified — the second run repins 0) + the release.sh rung #115 + the
  version pins + the About entry + the CHANGELOG section) -> 1cfc6aa
  (P2b — the ladder's own catch: four standing gates' darkSvgEl window
  pins (v1452/v1471/v1472/v1473) stopped seeing the cdk parity line
  when the beta54 rescue note landed between the function head and it;
  re-pointed to 2400 with dated notes, zero semantic change; the beta51
  P2b precedent).
- LIVE on BOTH: SOURCE id **489078292**, RELEASES id **489078410**,
  prerelease=true on BOTH (the beta law); APK **2,645,584 B** md5
  **fff4d26a75ba1f24184c34a6defc487e**; anonymous download-back verified
  byte-identical on BOTH (the live-asset md5 match); cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938
  ae4** (apksigner-verified BEFORE publish and re-verified on the
  published artifact; the store opened with the LEGACY password,
  keytool-verified FIRST — the rotated file value stays STALE, the
  beta52/53 verdict unchanged); /latest keeps **v1.4.36** on BOTH
  (re-verified after the publish via the live API checks: both /latest
  endpoints printed v1.4.36); main UNMOVED at **f60b4f0** (the local
  main ref fetched at the stable lineage for the release's no-op main
  push — the beta47 law); release.sh exited 0 end-to-end through one
  stage-stamp resume (gates -> smoke -> build -> tag -> stage -> pubsrc
  -> pubrel -> live verify); versionCode 201 / versionName
  1.4.37-beta54 read back from INSIDE the published APK (aapt2
  badging).
- Gates: the full ladder green (test_v1474 is rung #115; the local
  full-set run measured 0 failures across every gate script release.sh
  invokes) + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (CanvasPairTest's three, read from the run's own result XMLs — the
  baseline exact).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The round's first law: verify before editing. Verified, with evidence:

- THE ROOT-PAINT LEGS (the brief's §2 wiring, confirmed VERBATIM on the
  live tree): monoOf's SVG branch read `if(f&&!s){var g1=gray(f); ...}`
  / `if(!f&&s){var g2=gray(s); ...}` / `var g3a=gray(f);var g3b=gray(s);
  ...` — all three legs decide on gray(ROOT paint) alone and mark sg;
  ONLY the root-none leg (`if(!f&&!s){var cdk=childPaintDark(el); ...}`)
  consults child paints. A gray/dark ROOT fill with a vivid red child
  rode via the root-fill leg — childPaintDark NEVER called.
- THE BETA53 LOG (the brain's record, quoted in the brief): vr=1 +
  vividride=svg|inline|sg|#D93025 with preserved=IMG|dsvg|pr|#EA4335 —
  the ride MARK carried the vivid hex (the watchdog's mark half), the
  vividride sample named it, and the inline favicon still rode while
  the IMG-data half preserved — exactly the two-door split the root
  diagnosis predicts.
- THE PREDICTION: the beta53 handback §5 pinned it — "A NONZERO vr now
  names an OTHER-door corpse (a root-paint-door ride carrying a vivid
  child within 32 painted children — the verdict never consults that
  door)" — and the beta53 probe's case 6a asserted the rider as a
  GREEN case on that tree. The owner's beta53 log confirmed it on
  device.
- THE HANDS' ADDITION (the brief's wiring list named only monoOf —
  this door is mine, with evidence): darkSvgEl — the RESCUE pass's svg
  read — carries the SAME hole on its root-paint half (`(f!==null&&
  f<0.2)||(s!==null&&s<0.2)`, no child consult). Without the rescue
  veto, a svg the walk preserves through the universal veto gets
  RE-RIDDEN by rescuePass at its sweep. The beta54 probe's case 1e
  measured the class RED on the pristine beta53 tree FIRST: a
  saturated-dark root (spread>64 — the walk gv-preserves) with a vivid
  child got rescue-inverted over the child (cnt.rescue=1).
- NO CORRECTION to the brief: the root, the fix law (the universal
  veto + the cp preserve), and the perf bound (childVividHex only at
  ride decisions, 32 getComputedStyle reads, no root-none
  double-scan) all verified against the live tree before editing.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor
slicing — the beta49 garble class dead by construction)

### 3a. monoOf leg 1 (root-fill) — THE UNIVERSAL VIVID-CHILD VETO (the
beta54 fix; the beta52/53 root-none law above it rides unchanged)

```
                // v1.4.37-beta54 — THE UNIVERSAL VIVID-CHILD VETO (the
                //  brain's beta54 brief, MAINTAINER 8e7df56; the owner's
                //  12-19 17:22 beta53 log: the YouTube inline favicon STILL
                //  rode — vr=1 + vividride=svg|inline|sg|#D93025 — while the
                //  IMG-data-svg half now preserved (IMG|dsvg|pr|#EA4335),
                //  and IMDb yellow went off too. THE CORPSE: the ROOT-PAINT
                //  legs decide to ride on gray(root fill/stroke) WITHOUT
                //  consulting child paints — only the root-none leg calls
                //  childPaintDark — so a gray/dark ROOT fill with a vivid
                //  red child rode via the root-fill leg (the beta53
                //  handback's own probe case 6a pinned exactly this
                //  other-door rider; the 32-cap widening widened only the
                //  root-none door). THE LAW: when a root-paint leg would
                //  ride (gray true), consult childVividHex first — a vivid
                //  child paint ANYWHERE makes the SVG CONTENT (the beta47
                //  colorful-never-rides law, now universal): PRESERVE
                //  through the cp door with the REAL vivid hex; a
                //  no-vivid-child svg proceeds unchanged (the navy
                //  hamburger, the white knockout, the dark ink still ride).
                //  Bounded: childVividHex only at the ride decision (32
                //  getComputedStyle reads; root-none SVGs are never
                //  double-scanned — they return before these legs).
                //  (single-quoted JS only — the extractor law)
                + "if(f&&!s){var g1=gray(f);"
                + "if(g1){var vc1=childVividHex(el);"
                + "if(vc1){markP(el,'cp',hexOf(vc1));return false;}"
                + "mark(el,'sg',hexOf(f));}"
                + "else{markP(el,'gv',hexOf(f));}"
                + "return g1;}"
```

### 3b. monoOf legs 2 + 3 (root-stroke / both paints) — the same
veto at the remaining root-paint doors

```
                // v1.4.37-beta54 (leg 2) — the same universal veto on
                //  the root-STROKE leg: a gray root stroke under a vivid
                //  child preserves through cp with the vivid hex; the
                //  no-vivid class rides unchanged (the beta32 navy
                //  hamburger class rides through this leg today).
                + "if(!f&&s){var g2=gray(s);"
                + "if(g2){var vc2=childVividHex(el);"
                + "if(vc2){markP(el,'cp',hexOf(vc2));return false;}"
                + "mark(el,'sg',hexOf(s));}"
                + "else{markP(el,'gv',hexOf(s));}"
                + "return g2;}"
                // v1.4.37-beta54 (leg 3) — the same universal veto on
                //  the BOTH-paints leg (fill + stroke both gray): the
                //  vivid child still preserves; the no-vivid class rides
                //  unchanged.
                + "var g3a=gray(f);var g3b=gray(s);"
                + "if(g3a&&g3b){var vc3=childVividHex(el);"
                + "if(vc3){markP(el,'cp',hexOf(vc3));return false;}"
                + "mark(el,'sg',hexOf(f));}"
                + "else{markP(el,'gv',hexOf(g3a?s:f));}"
                + "return g3a&&g3b;}"
```

### 3c. darkSvgEl — THE RESCUE-DOOR VETO (the hands' addition; the
beta52 child-paint parity above it rides unchanged)

```
                // v1.4.37-beta54 — THE RESCUE-DOOR VETO (the hands'
                //  addition to the brief's wiring list, with evidence:
                //  darkSvgEl's ROOT-PAINT half answered dark on the root
                //  fill/stroke alone — no child consult — so a svg the
                //  walk now preserves through the universal veto would be
                //  RE-ridden by rescuePass at its sweep; the beta54 probe
                //  case 1e measured the class RED on the beta53 tree — a
                //  saturated-dark root (spread>64: the walk gv-preserves)
                //  with a vivid child got rescue-inverted over it,
                //  cnt.rescue=1). THE LAW: the rescue's dark verdict
                //  consults childVividHex too — a vivid child NEVER
                //  rescue-inverts (the beta47 law at the rescue door); a
                //  no-vivid-child dark svg still rescues (the beta29
                //  stroke-drawn icon's second chance unchanged). Bounded:
                //  the veto only when the root-paint half says dark (32
                //  getComputedStyle reads).
                + "if(f===null&&s===null){"
                + "var cdk=childPaintDark(el);"
                + "if(cdk!==null)return cdk;}"
                + "var rdt=(f!==null&&f<0.2)||(s!==null&&s<0.2);"
                + "if(rdt){var vcr=childVividHex(el);if(vcr)return false;}"
                + "return rdt;}catch(e){return false}}"
```

### 3d. THE DATED RE-POINTS (the beta53 probe's case-6 rider block +
its 0g window; the beta52 probe's case-6 block; the v1452 gate window)

```
// ---------------- CASE 6a: the OTHER-door rider (v1.4.37-beta54 re-point
// (2026-12-19): the universal vivid-child veto closed the root-paint
// door this instrument pinned — the rider PRESERVES now (vr=0; the cp
// entry names the vivid hex); the watchdog stays armed as the pure
// tripwire: a nonzero vr in a field log names a door the veto missed) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  // a root-DARK-fill svg with a vivid child: the rider the beta54
  // universal veto must catch (the beta53 tree rode it through the
  // root-paint leg, the verdict never consulted)
  const rd = link(body, el('svg', 20, 20));
  rd._cs = { fill: DK_INK };
  mkShapes(rd, [{ cs: { fill: NAVY } }, { cs: { fill: RED_FILL } }, { cs: { fill: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 6a: the root-dark-fill svg with a vivid child PRESERVES (v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto closed the root-paint door — the beta53 tree rode it, vr=1)',
    !rd.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
  t('case 6b: no vivid ride in this doc (v1.4.37-beta54 re-point (2026-12-19): vr=0 — the tripwire armed, nothing to count; the beta53 tree read vr=1 here)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
  t('case 6c: no vividride sample (the __boltVR array stays empty — no ride to sample) (v1.4.37-beta54 re-point (2026-12-19))',
    !(w.__boltVR || []).length);
  t('case 6d: no ride mark at all (the corpse class the watchdog hunted is dead at every root-paint door) (v1.4.37-beta54 re-point (2026-12-19))',
    !(w.__boltAU || []).length);
}

    ("case 0g: the rescue parity still rides the child-paint read (v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now; the parity + the veto both ride)",
     "var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400]),

// ---------------- CASE 6: THE VIVID-RIDE WATCHDOG (v1.4.37-beta53 re-point
// (2026-12-19): THE VERDICT-CAP WIDENING (seen<8 -> seen<32) closed the
// gap this case pinned — the 8-dark + vivid-9th svg now PRESERVES (the
// beta52 tree rode it, vr=1 — this very case predicted the gap). The
// watchdog's remaining purpose rides the added OTHER-door corpse: a
// root-dark-fill svg (rides through the root-paint leg, the verdict
// never consulted) carrying a vivid child — the watchdog names it.
// v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto
// closed that OTHER-door too — the rider PRESERVES now (vr=0, the cp
// entry names the vivid hex); the watchdog stays armed as the pure
// tripwire: a nonzero vr in a field log names a door the veto missed) ----------------
{
  const document = mkDoc();
  const body = el('body', 800, 1800);
  document.body = body;
  body.querySelectorAll = () => [];
  const gap = link(body, el('svg', 20, 20));
  const defs = [];
  for (let i = 0; i < 8; i++) defs.push({ cs: { fill: NAVY } });  // 8 dark children
  defs.push({ cs: { fill: RED_FILL } });                            // the vivid 9th — inside the widened (32) verdict window now
  mkShapes(gap, defs);
  const rd = link(body, el('svg', 20, 20));                         // the OTHER-door corpse: root-dark fill
  rd._cs = { fill: 'rgb(32, 33, 36)' };
  mkShapes(rd, [{ cs: { fill: RED_FILL } }, { cs: { fill: NAVY } }]);
  const w = { addEventListener: () => {}, removeEventListener: () => {} };
  mk()(w, document, MutationObserver, gcs);
  t('case 6a: the 8-dark + vivid-9th svg PRESERVES (v1.4.37-beta53 re-point (2026-12-19): the verdict-cap widening closed the gap — the beta52 tree rode it)',
    !gap.classList.contains('__boltIC'));
  t('case 6b: the OTHER-door rider now PRESERVES too (v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto closed the root-paint door — the beta53 tree rode it, vr=1)',
    !rd.classList.contains('__boltIC')
    && (w.__boltAP || []).some((x) => String(x).indexOf('cp|#EA4335') >= 0));
  t('case 6c: no vivid ride in this doc (v1.4.37-beta54 re-point (2026-12-19): vr=0 — the tripwire armed, nothing to count; the beta53 tree read vr=1 here)',
    ((w.__boltDarkCount || {}).vr || 0) === 0);
  t('case 6d: no vividride sample (v1.4.37-beta54 re-point (2026-12-19): the __boltVR array stays empty — no ride to sample)',
    !(w.__boltVR || []).length);
}

need("var cdk=childPaintDark(el);" in MH.split("function darkSvgEl")[1][:2400],  # v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now
     "the rescue's darkSvgEl rides the same truth")
```

## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_svg_probe_beta54.py — the node mock-DOM
harness (the beta50-53 pattern), the case set designed so every guard
case passes on BOTH trees (the blast radius proof) while the bug cases
pass only here.**

**RED on the pristine beta53 worktree (the v1.4.37-beta53 tag,
measured live — the honest 14-failure read: 8 behavioral + 6 static):**

```
THE SVG PROBE (darkSmartJs walk + the universal vivid-child veto + the rescue-door veto):
probe FAIL: case 1: the dark-root + vivid-#D93025-child svg PRESERVES (the universal veto at the root-fill leg — the beta53 tree rode it, vr=1)
  probe FAIL: case 1b: the cp preserve entry names the REAL vivid hex (the favicon preserved with its #D93025)
  probe FAIL: case 1c: no vivid ride in this doc (vr=0 — the acceptance census; the beta53 tree read vr=1 here)
  probe FAIL: case 1b-block: the dark-root + vivid-#F5C518-child svg PRESERVES (the IMDb class — the same root-paint door)
  probe FAIL: case 1c-block: the gray-root-STROKE + vivid-child svg PRESERVES (the universal veto at leg 2)
  probe FAIL: case 1d-block: the gray-fill + gray-stroke root with a vivid child PRESERVES (the universal veto at leg 3)
  probe FAIL: case 1e: THE RESCUE DOOR: the walk-preserved saturated-dark-root svg with a vivid child STAYS PRESERVED (the rescue pass never re-rides it — the beta53 tree had the walk preserve + the RESCUE invert it)
  probe FAIL: case 1e2: the rescue census stays 0 for it (cnt.rescue never counted the favicon)
  ok: case 2: a root-none svg with the vivid child FIRST still preserves (the beta52 child-paint law rides unchanged)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard)
  ok: case 5: a light child fill preserves at face value (the knockout class)
  ok: case 6: THE HONEST BOUND: the dark-root 32-painted-child + vivid-33rd svg RIDES (both scans cap at 32 — documented, not silent)
  ok: case 7a: census mg>=1 (a root-paint rider with NO vivid child still rides — the veto never over-reaches)
  ok: case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 8a: navy ROOT-stroke svg rides (the beta32 guard — no vivid children under it)
  ok: case 8b: white ROOT-fill knockout rides
  ok: case 8c: dark ROOT-fill ink rides (the veto never over-reaches a no-vivid-child svg)
  ok: case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)
  ok: case 8e: mono svg-data glyph RIDES (the frozen beta50 law)
  ok: case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 8g: the dur census counts it (the beta49 bucket)
  ok: case 8h: NO __boltCR class anywhere (the crisp arm stays retired — the beta52 rollback law)
  ok: case 9: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)
  ok: case 10a: the reader appends the vividride segment with the vivid hex (the tripwire channel lives)
  ok: case 10b: the reader omits the vividride segment when the watchdog never fired
  probe FAIL: case 0a: the leg-1 veto rides (root-fill gray -> childVividHex -> cp preserve)
  probe FAIL: case 0b: the leg-2 veto rides (root-stroke gray -> the same veto)
  probe FAIL: case 0c: the leg-3 veto rides (both-gray -> the same veto)
  probe FAIL: case 0d: the RESCUE veto rides (darkSvgEl's root-paint half -> the same veto — the hands' addition to the brief's wiring list)
  probe FAIL: case 0e: the old ride-first leg shapes are GONE (the three legs never ride before the child consult)
  probe FAIL: case 0f: the childVividHex call census (the definition + the mark watchdog + 3 legs + the rescue = 6)
  ok: case 0g: the beta52/53 laws survive (the 32-caps + the child-paint law + the vivid-ride diag)
  ok: case 0h: the crisp rollback stays retired (the beta52 law)
  ok: case 0i: the rescue parity survives beside the veto (darkSvgEl's child-paint read)
PROBE: RED (the beta53 tree rides the root-paint + rescue doors — the vivid child never consulted)
```

The honest read: 14 non-vacuous failures — THE BUG (case 1/1b/1c:
the dark-root + vivid-#D93025-child svg RODE with vr=1, no cp entry —
the YouTube class exactly as the log named it), THE IMDb PAIR (case
1b-block: the yellow #F5C518 child under a black root — the same
door), THE OTHER LEGS (1c-block root-stroke, 1d-block both), THE
RESCUE DOOR IN ISOLATION (1e/1e2: the walk gv-preserved a
saturated-dark root with a vivid child and the RESCUE inverted it,
cnt.rescue=1 — the hands' addition measured RED before it landed),
and THE LAW (0a-0f: no veto lines, the ride-first shapes present).
Every guard case (2/3/4/5/6/7/8/9/10) PASSED on the beta53 tree too —
the blast radius of the universal veto is exactly the root-paint +
rescue vivid-child class. A PROSE MISCOUNT ON THE RECORD: the round's
P1/P2 prose said "the honest 13-failure read" — the RED output
carries 14 probe FAIL lines; the assertions are exact, the prose
number was off by one; this handback records the true count.

**GREEN on this tree:**

```
THE SVG PROBE (darkSmartJs walk + the universal vivid-child veto + the rescue-door veto):
ok: case 1: the dark-root + vivid-#D93025-child svg PRESERVES (the universal veto at the root-fill leg — the beta53 tree rode it, vr=1)
  ok: case 1b: the cp preserve entry names the REAL vivid hex (the favicon preserved with its #D93025)
  ok: case 1c: no vivid ride in this doc (vr=0 — the acceptance census; the beta53 tree read vr=1 here)
  ok: case 1b-block: the dark-root + vivid-#F5C518-child svg PRESERVES (the IMDb class — the same root-paint door)
  ok: case 1c-block: the gray-root-STROKE + vivid-child svg PRESERVES (the universal veto at leg 2)
  ok: case 1d-block: the gray-fill + gray-stroke root with a vivid child PRESERVES (the universal veto at leg 3)
  ok: case 1e: THE RESCUE DOOR: the walk-preserved saturated-dark-root svg with a vivid child STAYS PRESERVED (the rescue pass never re-rides it — the beta53 tree had the walk preserve + the RESCUE invert it)
  ok: case 1e2: the rescue census stays 0 for it (cnt.rescue never counted the favicon)
  ok: case 2: a root-none svg with the vivid child FIRST still preserves (the beta52 child-paint law rides unchanged)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard)
  ok: case 5: a light child fill preserves at face value (the knockout class)
  ok: case 6: THE HONEST BOUND: the dark-root 32-painted-child + vivid-33rd svg RIDES (both scans cap at 32 — documented, not silent)
  ok: case 7a: census mg>=1 (a root-paint rider with NO vivid child still rides — the veto never over-reaches)
  ok: case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 8a: navy ROOT-stroke svg rides (the beta32 guard — no vivid children under it)
  ok: case 8b: white ROOT-fill knockout rides
  ok: case 8c: dark ROOT-fill ink rides (the veto never over-reaches a no-vivid-child svg)
  ok: case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)
  ok: case 8e: mono svg-data glyph RIDES (the frozen beta50 law)
  ok: case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 8g: the dur census counts it (the beta49 bucket)
  ok: case 8h: NO __boltCR class anywhere (the crisp arm stays retired — the beta52 rollback law)
  ok: case 9: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)
  ok: case 10a: the reader appends the vividride segment with the vivid hex (the tripwire channel lives)
  ok: case 10b: the reader omits the vividride segment when the watchdog never fired
  ok: case 0a: the leg-1 veto rides (root-fill gray -> childVividHex -> cp preserve)
  ok: case 0b: the leg-2 veto rides (root-stroke gray -> the same veto)
  ok: case 0c: the leg-3 veto rides (both-gray -> the same veto)
  ok: case 0d: the RESCUE veto rides (darkSvgEl's root-paint half -> the same veto — the hands' addition to the brief's wiring list)
  ok: case 0e: the old ride-first leg shapes are GONE (the three legs never ride before the child consult)
  ok: case 0f: the childVividHex call census (the definition + the mark watchdog + 3 legs + the rescue = 6)
  ok: case 0g: the beta52/53 laws survive (the 32-caps + the child-paint law + the vivid-ride diag)
  ok: case 0h: the crisp rollback stays retired (the beta52 law)
  ok: case 0i: the rescue parity survives beside the veto (darkSvgEl's child-paint read)
PROBE: GREEN (the beta54 law holds)
```

**The regression chain on THIS tree (the beta49 + beta50 + beta51 +
beta52 + beta53 probes — the beta52 + beta53 probes' case-6 other-door
riders dated re-pointed to the new law this round; both measured RED
before the re-point, the beta50 re-point-precedent class):**

```
THE SVG PROBE (darkSmartJs walk + the verdict-cap widening + the aligned watchdog):
ok: case 1: the 8-dark + vivid-9th svg PRESERVES (the verdict now reaches the 9th painted child — the beta52 tree rode it, vr=1)
  ok: case 1b: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)
  ok: case 1c: no vivid ride in this doc (vr=0 — the round's acceptance census; the beta52 tree read vr=1 here)
  ok: case 1d: the 24-dark + vivid-25th svg PRESERVES (the 32-painted-child window)
  ok: case 1e: THE HONEST BOUND: the 32-dark + vivid-33rd svg RIDES (the bounded scan stops at 32 painted children — documented, not silent)
  ok: case 2: a root-none svg with the vivid child FIRST still preserves (the beta52 child-paint law rides unchanged)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard — the navy ink within the first 8)
  ok: case 5: a light child fill preserves at face value (the knockout class)
  ok: case 6a: the root-dark-fill svg with a vivid child PRESERVES (v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto closed the root-paint door — the beta53 tree rode it, vr=1)
  ok: case 6b: no vivid ride in this doc (v1.4.37-beta54 re-point (2026-12-19): vr=0 — the tripwire armed, nothing to count; the beta53 tree read vr=1 here)
  ok: case 6c: no vividride sample (the __boltVR array stays empty — no ride to sample) (v1.4.37-beta54 re-point (2026-12-19))
  ok: case 6d: no ride mark at all (the corpse class the watchdog hunted is dead at every root-paint door) (v1.4.37-beta54 re-point (2026-12-19))
  ok: case 6e: the vivid 17th painted child under a dark root PRESERVES too (v1.4.37-beta54 re-point (2026-12-19): the universal veto sees it within the 32 window — the beta53 tree rode it, vr=1)
  ok: case 7a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 8a: navy ROOT-stroke svg rides (the beta32 guard)
  ok: case 8b: white ROOT-fill knockout rides
  ok: case 8c: dark ROOT-fill ink rides
  ok: case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)
  ok: case 8e: mono svg-data glyph RIDES (the frozen beta50 law)
  ok: case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 8g: the dur census counts it (the beta49 bucket)
  ok: case 8h: NO __boltCR class anywhere (the crisp arm stays retired — the beta52 rollback law)
  ok: case 9: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)
  ok: case 10a: the reader appends the vividride segment with the vivid hex
  ok: case 10b: the reader omits the vividride segment when the watchdog never fired
  ok: case 0a: the verdict loop reads seen<32 (childPaintDark — the widened scan)
  ok: case 0b: the watchdog scan reads seen<32 (childVividHex — the alignment)
  ok: case 0c: the old caps are GONE (seen<8 and seen<16 retire from the file)
  ok: case 0d: the beta52 child-paint law survives verbatim (the fills+strokes read + the vivid veto + the __boltVC side-channel)
  ok: case 0e: the vivid-ride diag survives (cnt.vr + __boltVR + the readback tail + the vividride reader)
  ok: case 0f: the crisp rollback stays retired (the beta52 law)
  ok: case 0g: the rescue parity still rides the child-paint read (v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now; the parity + the veto both ride)
PROBE: GREEN (the beta53 law holds)

THE SVG PROBE (darkSmartJs walk + the child-paint law + the vivid-ride watchdog):
ok: case 1: root-none inline SVG + red child FILL PRESERVES (the child-paint veto; the beta51 tree rode it via gray(cs.color) — PURPLE)
  ok: case 2: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)
  ok: case 2b: no vivid ride in this doc (vr=0 — the acceptance line)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard)
  ok: case 5: a light child fill preserves at face value (the knockout class — the beta32 stroke-law semantics, now the fill law too)
  ok: case 6a: the 8-dark + vivid-9th svg PRESERVES (v1.4.37-beta53 re-point (2026-12-19): the verdict-cap widening closed the gap — the beta52 tree rode it)
  ok: case 6b: the OTHER-door rider now PRESERVES too (v1.4.37-beta54 re-point (2026-12-19): the universal vivid-child veto closed the root-paint door — the beta53 tree rode it, vr=1)
  ok: case 6c: no vivid ride in this doc (v1.4.37-beta54 re-point (2026-12-19): vr=0 — the tripwire armed, nothing to count; the beta53 tree read vr=1 here)
  ok: case 6d: no vividride sample (v1.4.37-beta54 re-point (2026-12-19): the __boltVR array stays empty — no ride to sample)
  ok: case 7a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 7b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 8a: navy ROOT-stroke svg rides (the beta32 guard)
  ok: case 8b: white ROOT-fill knockout rides
  ok: case 8c: dark ROOT-fill ink rides
  ok: case 8d: red svg-data IMG PRESERVES (the beta50/51 paint-read law)
  ok: case 8e: mono svg-data glyph RIDES (the frozen beta50 law)
  ok: case 8f: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 8g: the dur census counts it (the beta49 bucket)
  ok: case 8h: NO __boltCR class anywhere (the crisp arm rolled back)
  ok: case 11: the pixel cache never samples/caches an svg-data src (the vector-first law rides this round)
  ok: case 10a: the reader appends the vividride segment with the vivid hex
  ok: case 10b: the reader omits the vividride segment when the watchdog never fired
  ok: case 0a: childPaintDark rides the walk (the fills+strokes child read)
  ok: case 0b: the vivid veto + the __boltVC side-channel ride it
  ok: case 0c: childVividHex rides the watchdog (v1.4.37-beta53 re-point (2026-12-19): the 32-cap alignment — the verdict and the watchdog now ride the same bound)
  ok: case 0d: the root-none leg consults child FILLS BEFORE gray(cs.color) + the cp door
  ok: case 0e: the mark watchdog counts vr + samples __boltVR + records the vivid hex
  ok: case 0f: the census carries vr:0 (the vivid-ride count)
  ok: case 0g: the readback tail carries the vr census beside mg/md/mp/mi
  ok: case 0h: the autopsy reader carries the vividride segment
  ok: case 0i: the crisp CSS rule is GONE (the beta51 experiment retired)
  ok: case 0j: the svgMedia scope test + the CR var + the walk pin are GONE
  ok: case 0k: the darkSvgCrispJs reader + the BA svgcrisp line are GONE
  ok: case 0l: check_dark_js drops darkSvgCrispJs from the standing syntax gate
  ok: case 0m: darkSvgEl rides the child-paint read too (v1.4.37-beta54 re-point (2026-12-19): the window widens — the dated rescue-veto note sits between the function head and the cdk line now; the parity + the veto both ride)
PROBE: GREEN (the beta52 law holds)

THE SVG PROBE (darkSmartJs walk + the vector-first law + the crisp arm):
ok: case 1: decoded red svg-data + MONO pixel context PRESERVES (the vector-first law; the beta50 tree rode it — PURPLE)
  ok: case 2: the pixel cache never samples/caches an svg-data src
  ok: case 3: the SAME red svg-data with a COLORFUL sample PRESERVES (the pair half — determinism)
  ok: case 4: the remote-.svg wordmark RIDES through pixLogo (the beta30/31 dailystar law — the skip never over-reaches)
  ok: case 5: mono svg-data payload RIDES (mono svg-data glyphs still ride — the frozen beta50 law)
  ok: case 6a: navy stroke svg RIDES (the beta32 guard)
  ok: case 6b: white knockout svg RIDES
  ok: case 6c: dark ink svg RIDES
  ok: case 7a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 7b: the dur census counts it (the beta49 bucket)
  ok: case 8a: NO __boltCR on the preserved svg-data IMG (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back — the owner dropped blur)
  ok: case 8b: NO __boltCR on the preserved inline svg (the gv door) (v1.4.37-beta52 re-point (2026-12-19): the rollback law)
  ok: case 8c: NO __boltCR on the RIDER (filter:none — no double raster)
  ok: case 8d: NO __boltCR on RASTER media (the FB/IG class stays out of the crisp arm)
  ok: case 8e: the cr census is RETIRED (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no cr key)
  ok: case 8f: the __boltCRE sample array is RETIRED (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no array)
  ok: case 8g: the preserved list keeps the paint-read door (the beta50 autopsy law intact)
  ok: case 8h: the darkSvgCrispJs reader is RETIRED (the rollback law)
  ok: case 10a: lenient (url-safe) red svg-data NOT IC at the walk (preserved — the strict atob was mute)
  ok: case 10a: lenient red svg-data PRESERVES through the deferred re-decide (the lenient decode + the paint-read; the beta50 tree RODE it through the pixel sample — PURPLE)
  ok: case 10b: lenient mono svg-data RIDES through the lenient paint-read (mono glyphs still ride)
  ok: case 10c: the pixel cache never held either lenient svg-data src
  ok: case 9a: census mg>=1 (the inline paint-law ride survives the round)
  ok: case 9b: census md>=1 (the svg-data paint-read mono survives — the glyphs still ride)
  ok: case 9c: the cr census is RETIRED in the mixed doc (v1.4.37-beta52 re-point (2026-12-19): no vivid ride here — the favicon class preserves)
  ok: case 0a: the crisp CSS rule is GONE (v1.4.37-beta52 re-point (2026-12-19): the crisp arm rolled back)
  ok: case 0b: the layer knobs are GONE (v1.4.37-beta52 re-point (2026-12-19): the rollback — no composited layers)
  ok: case 0c: the BrowserActivity 'dark svgcrisp' line is GONE (v1.4.37-beta52 re-point (2026-12-19): the rollback)
  ok: case 0d: pixMono skips svg sources BEFORE the cache read (the vector-first anchor)
  ok: case 0e: the CR pin law is GONE (v1.4.37-beta52 re-point (2026-12-19): the crisp rollback — no walk pin)
  ok: case 0f: the readback tail carries vr NOT cr (v1.4.37-beta52 re-point (2026-12-19): the vivid-ride census — the beta52 law)
PROBE: GREEN (the beta51 law holds)

THE LOGO PROBE (darkSmartJs walk + the paint-read + the gray law):
ok: case 1: red svg INLINE PRESERVES (the gray saturation bound; the beta49 tree RODE it)
  ok: case 2: red svg DATA: (base64) PRESERVES (the paint-read; the beta49 blanket RODE it)
  ok: case 3: red svg DATA: (utf8 form) PRESERVES (the decodeURIComponent path)
  ok: case 4: vivid keyword svg-data: (fill=red) PRESERVES (the KC map)
  ok: case 5: navy stroke svg RIDES (the bound keeps near-black ink — the beta32 guard)
  ok: case 6a: white knockout svg RIDES
  ok: case 6b: mono gray svg glyph RIDES
  ok: case 7: mono svg-data: payload RIDES (mono svg-data glyphs still ride)
  ok: case 8: unreadable svg-data: NOT IC at the walk (preserved — the beta49 tree RODE it at the walk)
  ok: case 8: unreadable svg-data: STAYS PRESERVED through the deferred re-decide (the beta51 vector-first law — the pixels never speak for SVG)
  ok: case 9a: census mg>=1 (the inline-svg paint-law mono verdicts)
  ok: case 9b: census md>=1 (the svg-data paint-read mono)
  ok: case 9c: census mp>=1 (the pixel-truth mono)
  ok: case 9d: census mi>=1 (the named-wrapper rides)
  ok: case 10a: the autopsy names the sg ride (tag|scheme|branch)
  ok: case 10b: the autopsy names the sd ride + the px ride
  ok: case 10c: the autopsy names the gv preserve with the #FF0000 hex (the gray veto door)
  ok: case 10d: the autopsy names the pr preserve with the #FF0000 hex (the paint-read door)
  ok: case 11a: colorful raster data: undecoded PRESERVES (the beta49 law holds — FB/IG fixed)
  ok: case 11b: the dur census counts it (the beta49 bucket)
  ok: case 12a: gray(#FF0000) FALSE (the vivid red preserves — THE beta50 law)
  ok: case 12b: gray(#FFFF00) FALSE (the latent twin)
  ok: case 12c: gray(#1877F2) FALSE and gray(#833AB4) FALSE (FB/IG stay preserved)
  ok: case 12d: gray(#040D33) TRUE (the TDS navy still rides)
  ok: case 12e: gray(#FFFFFF) TRUE and gray(#202124) TRUE (white knockout + dark ink ride)
PROBE: GREEN (the beta50 law holds)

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

**GOOGLE SEARCH RESULTS:** the YouTube circle RED and STABLE + the IMDb
wordmark YELLOW and STABLE across refresh/SPA/toggle — the favicon's
decision is DETERMINISTIC with the vivid-child veto consulted at every
root-paint door AND the rescue door. THE PROVING LINES:

- `dark autopsy <host> preserved=svg|inline|cp|#D93025` (the YouTube
  favicon's own door, named with its red hex — the acceptance line)
  and `preserved=svg|inline|cp|#F5C518` (the IMDb class) — PRESENT and
  STABLE across sweeps; any recurrence of off-colour with the entry
  present is a NEW corpse's address.
- `dark icons <host> ... vr=0` — THE acceptance census: vr is now the
  PURE TRIPWIRE (no svg door may ride a within-32 vivid child anymore —
  the walk legs and the rescue all carry the veto); vr=1 in any future
  log names a door the veto missed — the one known no-mark exception is
  the svgTextDark door (the beta29 text ride: a dark-inked wordmark
  rides with no mark and no watchdog; the field classes carry no dark
  text, and it is left frozen this round, named in §6).
- `vividride=svg|inline|sg|#<hex>` — the sample segment: EMPTY on the
  google/imdb sweeps is the expected read; any entry is a new door's
  address.
- The census buckets (mg/md/mp/mi) read unchanged on google sweeps, and
  the rescue census never counts the favicon (cnt.rescue stays 0 for
  it — probe case 1e2 pins the line).

**THE FROZEN SET:** navy/mono glyphs/FB/IG/flags/thumbs/TDS/github/the
fs pair/the disk layer/the seed reasons/the vp tail — byte-untouched
(the gate's section D + the beta49-53 probes GREEN). THE HONEST BOUNDS:
(1) an icon whose vivid paint sits beyond its 32nd painted shape still
rides (probe case 6 pins the class — both scans cap at 32; real
favicons do not carry 32 painted shapes before the vivid part);
(2) the svgTextDark door above. The next field log's vr census is the
channel that would surface either.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- NO correction to the brief: the root (the root-paint legs' wiring —
  read live, all three legs), the fix law (the universal veto + the cp
  preserve with the REAL vivid hex), and the perf bound all verified
  before editing and landed as briefed.
- THE HANDS' ADDITION, WITH EVIDENCE (the brief's wiring list named
  only monoOf; the brief's OWN law said "at EVERY SVG door"): the
  RESCUE door (darkSvgEl's root-paint half) carried the same hole —
  without it the fix would have FAILED on device (the walk preserve
  undone at the rescue sweep). Probe case 1e measured the class RED on
  the pristine beta53 tree FIRST (the walk gv-preserved a
  saturated-dark root with a vivid child; the rescue inverted it over
  the child, cnt.rescue=1); the veto landed as P1 with its dated note
  and the same bounded perf shape (only when the root-paint half says
  dark).
- THE svgTextDark EDGE (named, left frozen — the decision rides the
  next round's brief): the beta29 text door rides dark-inked wordmark
  svgs at any size with NO ride mark and NO watchdog — a dark-text +
  vivid-child svg rides there invisible to vr. No field class carries
  dark text (the YouTube play-button and the IMDb wordmark are shape
  paints, not text nodes); touching the beta29 text law is a frozen-set
  risk this round refused without field evidence.
- THE HONEST BOUND (recorded because it is a real limitation): a
  vivid child beyond the 32nd painted shape still rides, under a root
  paint or not — both scans cap at 32 by design; probe case 6 pins the
  class and the dated note names it in the code. If a field log ever
  shows an off-colour icon with vr=0 and the preserved list missing
  it, THIS bound is the first suspect.
- THE ROUND'S PROSE MISCOUNT (cosmetic, named): the P1/P2 prose said
  "the honest 13-failure read" — the RED output carries 14 probe FAIL
  lines (8 behavioral + 6 static); the assertions were exact, the
  prose number off by one. The handback and the MAINTAINER entry carry
  the true count.
- THE LADDER'S OWN CATCH (P2b, the beta51 P2b precedent): four
  standing gates' darkSvgEl window pins (test_v1452 [:700], test_v1471
  [:800], test_v1472 seg-800, test_v1473 seg-800) stopped seeing the
  `var cdk=childPaintDark(el);` parity line once the beta54 rescue
  note landed between the function head and it — the release died at
  the v1452 rung BEFORE any build/tag/publish (nothing staged). The
  windows re-pointed to 2400 with dated notes, zero semantic change
  (the checks pin the SAME lines), the full ladder measured 0
  failures, and the release re-ran clean. LESSON: a dated note inside
  a JS function pushes that function's pinned lines down the file —
  every window-shaped pin around an edited function needs the one
  re-point; grep the ladder for the function's windows BEFORE the
  release run.
- THE ENVIRONMENT (the recycle — a big one this session): the whole
  bolt-browser working tree was GONE (the recycle ate the repo dir
  itself; the anti-recycle system held — the tree restored from the
  remote + the final bundles, bit-exact: the beta53 probe measured
  GREEN on the restored tree before any edit); the toolchain re-built
  (the JDK graft re-ran — ~/jdk21 lives outside the kept zone by
  design; the modules-2 cache had lost the commonmark/zxing groups —
  the compile pre-fetch restored them, the beta49 lesson); the
  cryptography python package re-installed (the v1428 jar leg needs
  it); the workerMain corpse hit AGAIN (the beta46 lesson — rm the
  dir, gradle regenerates); NEW ENV LESSON: `export A=/path B=$A/...`
  expands B BEFORE A lands — export JAVA_HOME in a SEPARATE statement
  before PATH uses it, or javac never reaches PATH and nine jar/extraction
  gates fail env-shaped; the release's main push needed the local main
  ref fetched at the stable lineage (the beta47 no-op-push law); the
  release demanded a clean tree (P2b committed and pushed first).
- THE MAINTAINER DEBT (named for a diagnostics round): MAINTAINER.md
  is at 293KB — the <60KB law is 5x over; each round appends and no
  round has compressed (the beta41-53 precedent). The compression
  belongs to a docs/diagnostics round (with the version-stamp fix),
  not to a bugfix round whose diff should stay one law.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta55 = inversion speed; beta56 = element-picker darkfix; the
version-stamp fix + the MAINTAINER compression ride a diagnostics
round. Blur DROPPED (the owner).
