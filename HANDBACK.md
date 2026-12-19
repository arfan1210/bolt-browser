# HANDBACK.md — v1.4.37-beta53 (the brain's review channel)

ONE COHERENT BUG (the owner's explicit ask on beta52, with the 12-19
14:18 log attached: "I am using beta 52. The youtube icon in google
search is still off-colour." — the beta52 vivid-ride watchdog had NAMED
the remaining door: vr=1 + vividride=svg|inline|sg|#D93025, Google
red, vivid, riding as svg|inline|sg; the beta52 handback §6/§8 + probe
case 6a predicted exactly this 8-cap gap). The fix is ONE line of law —
the verdict scan widens 8 -> 32 painted children — plus the watchdog
alignment the same bound. No regression may touch beta41-52 (the frozen
set below). Inversion speed and the element-picker stay QUEUED (beta54/
beta55 — the roadmap, not this round); the version-stamp fix rides a
diagnostics round. Blur DROPPED (owner). NOTE: the brain's beta53 brief
did NOT reach MAINTAINER.md this round (the brain's tool budget ran out
before the push) — THIS round's prompt was the brief, and the MAINTAINER
entry for it rides this round's P3.

## (1) VERSION / IDs

- versionName: **1.4.37-beta53** — versionCode: **200**
- Release tag `v1.4.37-beta53` at commit **cb5bd30** (the P2b tip); the
  round's chain bc200a1 (P1 — the verdict-cap widening seen<8 -> seen<32
  + the watchdog alignment 16 -> 32 + the beta53 probe + the dated
  re-points: test_v1472's watchdog pin + the beta52 probe's case-6 gap
  block + case-0c + the docstring note) -> f1f3f40 (P2 — test_v1473 the
  rung #114 + repin_gates_1473 (144 files, idempotence verified) + the
  release.sh rung #114 + the version pins + the About entry + the
  CHANGELOG section) -> cb5bd30 (P2b — the v1390 band join, the ladder's
  own catch: the 200s decade crossed and the one regex-band gate missed
  it; the beta51 P2b precedent).
- LIVE on BOTH: SOURCE id **488930914**, RELEASES id **488931034**,
  prerelease=true on BOTH (the beta law); APK **2,644,696 B** md5
  **b1e485bad556438975c811bddbc49fa1**; anonymous download-back verified
  byte-identical on BOTH (the live-asset md5 match); cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938
  ae4** (apksigner-verified BEFORE publish — the pinned key; the store
  opened with the LEGACY password, keytool-verified FIRST — the rotated
  file value stays STALE, the beta52 verdict unchanged); /latest keeps
  **v1.4.36** on BOTH (re-verified after the publish: the LIVE check
  printed "stays on v1.4.36" for RELEASES /latest; main UNMOVED at
  f60b4f0); release.sh exited 0 end-to-end (gates -> smoke -> build ->
  tag -> stage -> pubsrc -> pubrel -> live verify); versionCode 200 /
  versionName 1.4.37-beta53 read back from INSIDE the published APK
  (aapt2 badging).
- Gates: the FULL **114-rung** ladder green (test_v1473 is rung #114)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips** (the
  baseline exact, read from the run's own result XMLs).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The round's first law: verify before editing. Verified, with evidence:

- THE VERDICT'S OWN CAP: childPaintDark's loop read `seen<8` (the live
  line, grep single-hit) — the red play-button is the 9th+ PAINTED child
  (the mono circle/rect shapes paint first), so the loop exited at 8
  dark children with `dark=true` and returned TRUE -> the svg rode the
  sg door. The watchdog's `seen<16` (single-hit) found the vivid child —
  vr=1 — which is exactly how the log named the door the verdict missed.
- THE OWNER'S 12-19 14:18 LOG (the field evidence, verbatim): `dark
  icons www.google.com ... mg=1981 md=0 mp=0 mi=0 vr=1` + `dark autopsy
  ... ride=svg|inline|sg|#656773 ... svg|inline|sg|#D93025 ...
  preserved=svg|inline|gv|#0B57D0 ... vividride=svg|inline|sg|#D93025` —
  the ride MARK carried the vivid hex (the beta52 watchdog's mark half),
  the vividride sample named it, and the favicon still rode.
- THE PREDICTION: the beta52 handback §6 named the 8-cap verdict gap and
  §8 pinned "the vivid-ride diag will confirm on device before any
  claim of closure"; the beta52 probe's case 6a asserted the gap as a
  GREEN case ("the 8-dark + vivid-9th svg RIDES — the gap class"). Both
  confirmed by this round's device log.
- NO CORRECTION to the brief: the root, the fix law (the vivid veto
  already wins after the loop, so the widened cap alone closes the door),
  and the perf bound (32 getComputedStyle reads, root-none SVGs only)
  all verified against the live tree before editing.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor
slicing — the beta49 garble class dead by construction)

### 3a. childPaintDark — THE VERDICT-CAP WIDENING (the beta53 fix; the
beta52 law above it rides unchanged)

```
                // v1.4.37-beta52 (FIX 1) — THE CHILD-PAINT LAW (the
                //  brain's beta52 brief; the owner's 12-19 log: the
                //  favicon STILL intermittently purple on beta51 — mp=0
                //  md=0 mi=0, every ride svg|inline|sg, so the pixel door
                //  is CLOSED and this is a DIFFERENT door). THE CORPSE:
                //  the child read answered STROKES ONLY — a root-none svg
                //  whose colored paint lives on a child FILL (the
                //  play-button, stroke=none) read childStrokeDark null and
                //  fell to gray(cs.color) = the INHERITED text gray ->
                //  gray TRUE -> rode F -> PURPLE. THE LAW: the child read
                //  is FILLS+STROKES with the beta50 saturation bound — a
                //  VIVID child paint (spread > 64, the beta47 colorful-
                //  never-rides law) answers FALSE (the SVG is CONTENT,
                //  PRESERVED); a DARK child paint (lum < 0.35, spread
                //  <= 64) still answers TRUE (the beta32 dark-ink glyph
                //  rides); a light-inked set answers FALSE (the knockout
                //  class); no painted child at all answers NULL (the
                //  caller falls to gray(cs.color)). The vivid verdict
                //  sets window.__boltVC (the actual vivid paint) so the
                //  caller marks the preserve with the REAL child hex, not
                //  the inherited gray. Bounded (8 painted shapes,
                //  getComputedStyle each). (single-quoted JS only — the
                //  extractor law)
                // v1.4.37-beta53 — THE VERDICT-CAP WIDENING (the brain's
                //  beta53 brief; the owner's 12-19 14:18 log on beta52: the
                //  favicon STILL rode — vr=1, vividride=svg|inline|sg|#D93025
                //  — the beta52 vivid-ride watchdog NAMED the exact door
                //  the verdict's own cap missed; the beta52 handback §6/§8
                //  + probe case 6a predicted the gap). THE CORPSE: the
                //  verdict loop stopped at 8 painted children — the red
                //  play-button is the 9th+ painted child (the mono
                //  circle/rect shapes first), so the loop never reached it
                //  -> dark=true -> rode via sg (the 16-cap watchdog found
                //  it — vr=1). THE LAW: the verdict scan widens 8 -> 32 (>=
                //  the watchdog's 16, margin for deeper icons; bounded 32
                //  getComputedStyle reads, root-none SVGs only —
                //  negligible). The vivid veto already wins after the loop
                //  (if(viv)return false precedes if(dark)return true), so
                //  the widened cap alone closes the door: the vivid 9th
                //  child is now SEEN -> preserved through the cp door with
                //  the REAL vivid hex. The dark verdict stays sticky (a
                //  dark child anywhere in the widened window still rides —
                //  the beta32 hamburger guard); a vivid child beyond the
                //  32nd painted shape still rides (the honest bound — real
                //  favicons do not carry 32 painted shapes before the vivid
                //  part). (single-quoted JS only — the extractor law)
                + "function childPaintDark(el){try{"
                + "try{window.__boltVC=null;}catch(x){}"
                + "var sh=null;try{sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text');}catch(x){}"
                + "if(!sh||!sh.length)return null;"
                + "var seen=0,viv=null,dark=false;"
                + "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];"
                + "var fp=null,sp=null;"
                + "try{var c2=getComputedStyle(c);"
                + "if(c2.fill&&c2.fill!=='none')fp=c2.fill;"
                + "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;}catch(x){}"
                + "if(!fp&&!sp)continue;seen++;"
                + "var ps=[];if(fp)ps.push(fp);if(sp)ps.push(sp);"
                + "for(var j=0;j<ps.length;j++){var p1=ps[j];"
                + "var s1=spreadOf(p1);"
                + "if(s1!==null&&s1>64){if(!viv)viv=p1;continue;}"
                + "var l1=lumOf(p1);"
                + "if(l1!==null&&l1<0.35)dark=true;}}"
                + "if(viv){try{window.__boltVC=viv;}catch(x){}return false;}"
                + "if(dark)return true;"
                + "return seen>0?false:null;}catch(e){return null}}"
```

### 3b. childVividHex — THE WATCHDOG ALIGNMENT (the brief's optional
half, TAKEN; the beta52 16-cap note above it rides as history)

```
                // v1.4.37-beta52 (FIX 2) — THE VIVID-RIDE WATCHDOG (the
                //  diag-as-truth half of the child-paint law; the brain's
                //  blind-autopsy fix): the ride marks record the inherited
                //  gray under 825 gray-glyph rides and the first-8 autopsy
                //  cap was BLIND — the favicon's door never surfaced. The
                //  watchdog re-scans the child paints (to 16 — beyond the
                //  verdict's 8 cap) at the element's FIRST ride mark: a
                //  vivid child paint under a RIDING svg is the corpse
                //  signature — cnt.vr counts it, the first 8 ride into
                //  window.__boltVR for the darkAutopsyJs vividride
                //  segment, and the mark records the ACTUAL vivid hex (the
                //  sg ride names the vivid paint, never the inherited
                //  gray). (single-quoted JS only — the extractor law)
                // v1.4.37-beta53 — THE WATCHDOG ALIGNMENT (the beta53
                //  brief's optional half, TAKEN): the watchdog scan
                //  widens 16 -> 32, aligned with the verdict's new cap —
                //  the watchdog's coverage may never fall BELOW the
                //  verdict's (the verdict now preserves any svg with a
                //  vivid child among its first 32 painted children, so the
                //  rides that remain are doors the verdict never consults
                //  — the root-paint legs — and there the watchdog is the
                //  only diag voice; a vivid child beyond its old 16 cap
                //  under such a riding svg would have gone unnamed).
                + "function childVividHex(el){try{"
                + "var sh=null;try{sh=el.querySelectorAll('path,line,rect,circle,ellipse,polyline,polygon,text');}catch(x){}"
                + "if(!sh||!sh.length)return null;"
                + "var seen=0;"
                + "for(var i=0;i<sh.length&&seen<32;i++){var c=sh[i];"
                + "var fp=null,sp=null;"
                + "try{var c2=getComputedStyle(c);"
                + "if(c2.fill&&c2.fill!=='none')fp=c2.fill;"
                + "if(c2.stroke&&c2.stroke!=='none')sp=c2.stroke;}catch(x){}"
                + "if(!fp&&!sp)continue;seen++;"
                + "var ps=[];if(fp)ps.push(fp);if(sp)ps.push(sp);"
                + "for(var j=0;j<ps.length;j++){var p1=ps[j];"
                + "var s1=spreadOf(p1);"
                + "if(s1!==null&&s1>64)return p1;}}"
                + "return null;}catch(e){return null}}"
```

### 3c. THE DATED RE-POINTS (test_v1472's watchdog pin; the beta52
probe's case-6 gap block — the widening closed the gap it pinned, the
cases now assert the new law and carry the OTHER-door rider; the
case-0c label; the docstring note)

```
need("function childVividHex(el){try{" in MH
     and "seen<32" in seg(MH, "function childVividHex(el){try{", 900),
     "the watchdog scan (v1.4.37-beta53 re-point (2026-12-19): the 32-cap alignment — the verdict-cap widening round carried BOTH scans to the same 32 bound; the beta52 pair was 8 verdict / 16 watchdog)")

// ---------------- CASE 6: THE VIVID-RIDE WATCHDOG (v1.4.37-beta53 re-point
// (2026-12-19): THE VERDICT-CAP WIDENING (seen<8 -> seen<32) closed the
// gap this case pinned — the 8-dark + vivid-9th svg now PRESERVES (the
// beta52 tree rode it, vr=1 — this very case predicted the gap). The
// watchdog's remaining purpose rides the added OTHER-door corpse: a
// root-dark-fill svg (rides through the root-paint leg, the verdict
// never consulted) carrying a vivid child — the watchdog names it) ----------------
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
  t('case 6b: the watchdog still counts the OTHER-door vivid ride (v1.4.37-beta53 re-point (2026-12-19): cnt.vr >= 1 — the root-paint-door corpse surfaces; the verdict never consults that door)',
    ((w.__boltDarkCount || {}).vr || 0) >= 1);
  t('case 6c: the __boltVR sample names it with the vivid hex (v1.4.37-beta53 re-point (2026-12-19): on the other-door rider)',
    (w.__boltVR || []).some((x) => String(x).indexOf('sg|#EA4335') >= 0));
  t('case 6d: the RIDE MARK records the ACTUAL vivid hex (v1.4.37-beta53 re-point (2026-12-19): never the inherited gray — on the other-door rider)',
    (w.__boltAU || []).some((x) => String(x).indexOf('sg|#EA4335') >= 0));
}
```

    ("case 0c: childVividHex rides the watchdog (v1.4.37-beta53 re-point (2026-12-19): the 32-cap alignment — the verdict and the watchdog now ride the same bound)",

  v1.4.37-beta53 re-point (2026-12-19): THE VERDICT-CAP WIDENING
  (childPaintDark seen<8 -> seen<32, childVividHex aligned 16 -> 32)
  closed the case-6 gap this instrument pinned — the 8-dark + vivid-9th
  svg now PRESERVES; the case-6 block asserts the new law and carries
  the OTHER-door rider (a root-dark-fill svg with a vivid child rides
  through the root-paint door and the watchdog names it — the diag
  channel lives). Prints RED/LEGACY verdict lines; exit 0 only when
  every case matches the beta52 law as re-pointed by beta53."""
```

### 3d. THE P2b BAND JOIN (test_v1390 — the ladder's own catch; the
200s decade)

```
need(re.search(r"versionCode 10[3456789]\b|versionCode 1[23][0-9]\b|versionCode 1[45678][0-9]\b|versionCode 19[0-9]\b|versionCode 20[0-9]\b", gradle) is not None,  # v1.4.37-beta53 re-point (2026-12-19): the 200s band joins (beta53 = 200)  # v1.4.37-beta43 re-point (2026-12-16): the 190s band joins (beta43 = 190)  # v1.4.37-beta33 re-point (2026-12-14): the 180s band joins (beta33 = 180)  # v1.4.37-beta23 re-point (2026-12-12): the 170s band joins (beta23 = 170)  # v1.4.26 re-point (2026-11-21): the 140s band joined  # v1.4.36 re-point (2026-12-01): the 150s band joins
```

## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_svg_probe_beta53.py — the node mock-DOM
harness (the beta50-52 pattern), the case set designed so every guard
case passes on BOTH trees (the blast radius proof) while the bug cases
pass only here.**

**RED on the pristine beta52 worktree (the v1.4.37-beta52 tag,
measured live — the honest 8-failure read):**

```
THE SVG PROBE (darkSmartJs walk + the verdict-cap widening + the aligned watchdog):
probe FAIL: case 1: the 8-dark + vivid-9th svg PRESERVES (the verdict now reaches the 9th painted child — the beta52 tree rode it, vr=1)
  probe FAIL: case 1b: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)
  probe FAIL: case 1c: no vivid ride in this doc (vr=0 — the round's acceptance census; the beta52 tree read vr=1 here)
  probe FAIL: case 1d: the 24-dark + vivid-25th svg PRESERVES (the 32-painted-child window)
  ok: case 1e: THE HONEST BOUND: the 32-dark + vivid-33rd svg RIDES (the bounded scan stops at 32 painted children — documented, not silent)
  ok: case 2: a root-none svg with the vivid child FIRST still preserves (the beta52 child-paint law rides unchanged)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard — the navy ink within the first 8)
  ok: case 5: a light child fill preserves at face value (the knockout class)
  ok: case 6a: the root-dark-fill svg with a vivid child RIDES (the root-paint door — the verdict never consulted)
  ok: case 6b: the watchdog counts it (cnt.vr >= 1 — the other-door corpse signature surfaces)
  ok: case 6c: the __boltVR sample names it with the vivid hex
  ok: case 6d: the RIDE MARK records the ACTUAL vivid hex (never the root's dark hex)
  probe FAIL: case 6e: the aligned watchdog reaches the vivid 17th painted child (the 16-cap was blind there — vr=0 on beta52, vr>=1 here)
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
  probe FAIL: case 0a: the verdict loop reads seen<32 (childPaintDark — the widened scan)
  probe FAIL: case 0b: the watchdog scan reads seen<32 (childVividHex — the alignment)
  probe FAIL: case 0c: the old caps are GONE (seen<8 and seen<16 retire from the file)
  ok: case 0d: the beta52 child-paint law survives verbatim (the fills+strokes read + the vivid veto + the __boltVC side-channel)
  ok: case 0e: the vivid-ride diag survives (cnt.vr + __boltVR + the readback tail + the vividride reader)
  ok: case 0f: the crisp rollback stays retired (the beta52 law)
  ok: case 0g: the rescue parity still rides the child-paint read (darkSvgEl)
PROBE: RED (the beta52 tree caps the verdict at 8 painted children — the vivid 9th rides)
```

The honest read: 8 non-vacuous failures — THE BUG (case 1/1b/1c: the
8-dark + vivid-9th svg RODE with vr=1, no cp entry — the favicon class
exactly as the owner's log named it), THE DEEPER MARGIN (case 1d: the
24-dark + vivid-25th rode), THE ALIGNMENT (case 6e: the 16-cap
watchdog was BLIND to a vivid 17th painted child under a root-paint-
door ride), and THE LAW (0a/0b/0c: no seen<32, the old caps present).
Every guard case (2/3/4/5/6a-d/7/8/9/10) PASSED on the beta52 tree too
— the blast radius of the widening is exactly the vivid-beyond-8 class.

**GREEN on this tree:**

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
  ok: case 6a: the root-dark-fill svg with a vivid child RIDES (the root-paint door — the verdict never consulted)
  ok: case 6b: the watchdog counts it (cnt.vr >= 1 — the other-door corpse signature surfaces)
  ok: case 6c: the __boltVR sample names it with the vivid hex
  ok: case 6d: the RIDE MARK records the ACTUAL vivid hex (never the root's dark hex)
  ok: case 6e: the aligned watchdog reaches the vivid 17th painted child (the 16-cap was blind there — vr=0 on beta52, vr>=1 here)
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
  ok: case 0g: the rescue parity still rides the child-paint read (darkSvgEl)
PROBE: GREEN (the beta53 law holds)
```

**The regression chain on THIS tree (the beta49 + beta50 + beta51 +
beta52 probes — the beta52 probe's case-6 gap block dated re-pointed to
the new law this round; it measured RED before the re-point, the beta50
re-point-precedent class):**

```
THE SVG PROBE (darkSmartJs walk + the child-paint law + the vivid-ride watchdog):
ok: case 1: root-none inline SVG + red child FILL PRESERVES (the child-paint veto; the beta51 tree rode it via gray(cs.color) — PURPLE)
  ok: case 2: the cp preserve entry names the REAL vivid hex (the favicon preserved with its red hex)
  ok: case 2b: no vivid ride in this doc (vr=0 — the acceptance line)
  ok: case 3: a DARK child fill RIDES (the child-fill ride half — the dark ink still rides)
  ok: case 4: dark child STROKES ride (the frozen beta32 hamburger guard)
  ok: case 5: a light child fill preserves at face value (the knockout class — the beta32 stroke-law semantics, now the fill law too)
  ok: case 6a: the 8-dark + vivid-9th svg PRESERVES (v1.4.37-beta53 re-point (2026-12-19): the verdict-cap widening closed the gap — the beta52 tree rode it)
  ok: case 6b: the watchdog still counts the OTHER-door vivid ride (v1.4.37-beta53 re-point (2026-12-19): cnt.vr >= 1 — the root-paint-door corpse surfaces; the verdict never consults that door)
  ok: case 6c: the __boltVR sample names it with the vivid hex (v1.4.37-beta53 re-point (2026-12-19): on the other-door rider)
  ok: case 6d: the RIDE MARK records the ACTUAL vivid hex (v1.4.37-beta53 re-point (2026-12-19): never the inherited gray — on the other-door rider)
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
  ok: case 0m: darkSvgEl rides the child-paint read too (the rescue parity)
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

**GOOGLE SEARCH RESULTS:** the YouTube circle RED and STABLE across
refresh/SPA/toggle — the favicon's decision is DETERMINISTIC at the
child-paint layer with the verdict now REACHING the vivid 9th+ painted
child (the 32-window). THE PROVING LINES:

- `dark autopsy <host> preserved=svg|inline|cp|#D93025` (or #EA4335) —
  the favicon's own door, named with its red hex, PRESENT and STABLE
  across sweeps (the acceptance line); any recurrence of purple with
  this entry present is a NEW corpse's address.
- `dark icons <host> ... vr=0` — the vivid-ride census (THE acceptance
  line): vr=1 with the favicon riding was the beta52 corpse signature;
  vr=0 with the favicon preserved is this round's own proof. A NONZERO
  vr now names an OTHER-door corpse (a root-paint-door ride carrying a
  vivid child within 32 painted children — the verdict never consults
  that door; the aligned watchdog is the only diag voice there).
- `vividride=svg|inline|sg|#<hex>` — the sample segment: EMPTY on the
  google sweeps is the expected read; any entry is an other-door
  corpse's address (new information the alignment carries).
- The census line's mp/md/mi buckets read 0 on google svg rides (the
  pixel door closed in beta51); mg carries the gray glyphs (mg=1981 on
  the 12-19 log — unchanged by this round).

**THE FROZEN SET:** navy/mono glyphs/FB/IG/flags/thumbs/TDS/github/the
fs pair/the disk layer/the seed reasons/the vp tail — byte-untouched
(the gate's section D + the beta49/50/51/52 probes GREEN). THE HONEST
BOUND: an icon whose vivid paint sits beyond its 32nd painted shape
still rides (probe case 1e pins the class) — real favicons do not carry
32 painted shapes before the vivid part; the bound is named, not
silent, and the next field log's vr census is the channel that would
surface it.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- NO correction to the brief: the root (the 8-cap verdict loop + the
  16-cap watchdog, both single-hit greps on the live tree), the fix law
  (the vivid veto already wins after the loop — the widened cap alone
  closes the door) and the perf bound all verified before editing and
  landed as briefed.
- THE OPTIONAL HALF TAKEN, WITH EVIDENCE (the brief said "Optionally
  align childVividHex to the same bound"): TAKEN — and probe case 6e
  is the argument. On the beta52 tree a vivid child at painted-position
  17 under a ROOT-PAINT-DOOR ride (a root-dark-fill svg — a door the
  verdict never consults) was BLIND at the 16-cap: the watchdog's
  coverage fell below the verdict's own widened window. The watchdog
  is the diag channel for exactly those doors, so its coverage may
  never fall below the verdict's; the alignment is load-bearing, not
  cosmetic.
- THE HONEST BOUND (recorded because it is a real limitation): a vivid
  child beyond the 32nd painted shape still rides, and the watchdog
  (also 32) does not name it — the scan is bounded by design (32
  getComputedStyle reads, root-none SVGs / ride marks only); probe case
  1e pins the class and the dated note names it in the code. Real
  favicons do not carry 32 painted shapes before the vivid part; if a
  field log ever shows a purple icon with vr=0 and the preserved list
  missing it, THIS bound is the first suspect.
- THE beta52 PROBE WENT RED ON THIS TREE until the dated re-point (the
  widening closed the gap its case-6 pinned — the beta50
  re-point-precedent class): the case-6 block now asserts the preserve
  AND carries the OTHER-door rider (a root-dark-fill svg with a vivid
  child rides through the root-paint door and the watchdog names it),
  so the beta52 instrument keeps asserting the vivid-ride diag while
  asserting the new law. test_v1472's watchdog pin re-pointed seen<16 ->
  seen<32 the same round (its message carries the dated note).
- THE ROUND'S OWN CORPSE, caught by the ladder BEFORE any build, tag or
  publish (the beta51 P2b precedent, dc37b6c's class): the v1390 gate
  pins the versionCode band as a REGEX (`versionCode 10[3456789]|...
  |19[0-9]`) — the 200s decade crossed for the first time this round
  and NO alternative matched 200. The ladder died at the v1.3.90 rung
  with nothing staged, nothing published (the stage stamp never marked
  gates); the band joined as P2b (`|versionCode 20[0-9]`, following
  the beta43/beta33/beta23 comment chain) and the gate re-ran GREEN
  standalone, then the full ladder exited 0. LESSON: the standing repin
  sweep re-points LITERAL pins; a versionCode decade crossing needs the
  one band join — check it every ten versionCodes.
- A COSMETIC NOTE (left as-is): the repin sweep's paired-message shapes
  mangle one old gate's PASS message text (the suffix list doubles the
  new name — "200 / 1.4.37-beta53-beta53-beta52-..."), the same
  artifact the prior rounds' sweeps left; the CHECK itself reads the
  live gradle so nothing regresses — rewriting 138 old message strings
  is not this round's law.
- THE ENVIRONMENT (the recycle): the tree survived intact (repo,
  keystore, gradle-8.9, sdk, robolectric-deps, local.properties all
  present); the remote re-fetched (the tracking ref was stale — "ahead
  by 3" was a pre-push snapshot, origin already at the beta52 handback
  tip); the LEGACY keystore password verified FIRST with keytool (the
  pre-rotation value opens, the rotated file value fails — the beta52
  verdict unchanged); no toolchain rebuild needed this round.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta54 = inversion speed; beta55 = element-picker darkfix; the
version-stamp fix rides a diagnostics round. Blur DROPPED (the owner).
