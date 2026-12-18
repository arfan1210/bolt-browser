# HANDBACK.md — v1.4.37-beta47 (the brain's review channel)

ONE COHERENT BUG (the brief's law): dark-first paint + content preserve
— the cricinfo flags inverted, the white pre-load screen, and the
white->invert flash. No regression may touch beta41-46 (cricinfo
force-hold, github native hold, TDS light-under-dark-UI, the
dhakatribune thumbs).

## (1) VERSION / IDs

- versionName: **1.4.37-beta47** — versionCode: **194**
- Release tag `v1.4.37-beta47` at commit **86cc30e** (the P2b infra
  commit; the round's chain ee28907 (P1 — the three laws) → 13ca140 (P2
  — test_v1467 + repin_gates_1467 (134 files 193→194) + the release.sh
  rung #108) → 556b662 (the CHANGELOG) → 86cc30e (P2b — the ladder's
  own catch); this handback commit rides above on wip/v1437)
- LIVE on BOTH: SOURCE id **487213946**, RELEASES id **487214078**,
  prerelease=true on BOTH (the beta law); APK **2,638,664 B** md5
  **316b82e0bf6e9d41c233cf04447c2990**; download-back verified +
  anonymous live download verified on BOTH; cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460829
  38ae4** (apksigner-verified BEFORE publish — the pinned key; the
  store opened with the LEGACY password again, keytool-verified first,
  the CERT fingerprint the invariant); /latest keeps **v1.4.36** on
  BOTH (re-verified after the publish); release.sh exited 0 end-to-end
  (one resume through the sandbox's background-reap — the STAGE STAMP
  design).
- Gates: the FULL **108-rung** ladder green (test_v1467 is rung #108)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips** (the
  beta46 baseline exactly).

## (2) THE VERBATIM FINAL CODE (every changed shape)

### 2a. FIX 1 — THE TAINTED-PRESERVE LAW — MediaHook.darkSmartJs

**photoish (the colorful-content markers):**

```java
                + "function photoish(el){try{"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "var s=(su||'').toLowerCase();"
                + "if(!s||s.indexOf('data:')===0)return false;"
                + "if(s.indexOf('googleusercontent')>=0)return true;"
                + "if(/\\.(jpe?g|webp)(\\?|$)/.test(s))return true;"
                + "if(s.indexOf('avatar')>=0||s.indexOf('profile')>=0"
                + "||s.indexOf('/photo')>=0||s.indexOf('logo')>=0"
                + "||s.indexOf('flag')>=0||s.indexOf('country')>=0"
                + "||s.indexOf('emoji')>=0||s.indexOf('sprite')>=0)return true;"
```

**monoOf's IMG ladder (the intrinsic proxy RETIRED; the tri-state
kept — null flows to ridesFlip so the NAMED-wrapper glyph still rides;
the probe caught the first cut that collapsed null->false and killed
that survivor):**

```java
                + "try{if(t==='IMG'){"
                + "var su='';try{su=(el.currentSrc||el.src||'');}catch(x){}"
                + "var pm=pixMono(el);"
                + "if(pm!==null)return pm;"
                + "if(su.indexOf('data:')===0)return true;"
                + "if(photoish(el)){try{if(el.__boltSc&&!el.__boltFG){el.__boltFG=1;cnt.flg++;}}catch(x){}return false;}"
                + "try{if(el.__boltSc&&!el.__boltUK){el.__boltUK=1;cnt.unk++;}}catch(x){}"
                + "return null;}}catch(x){}"
```

**ridesFlip's unknown leg (PRESERVE by default; the named wrapper is
the one clear-glyph signal that rides):**

```java
                + "if(mn===false)return false;"
                + "if(mn===true)return true;"
                + "if(named)return true;"
                + "try{if(el.__boltSc&&!el.__boltUK){el.__boltUK=1;cnt.unk++;}}catch(x){}"
                + "return false;}"
```

**The census + the readback tails:**

```java
                + "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0};"
                ...
                + "+' mc='+(o.mc||0)+' mcl='+(o.mcload||0)"
                + "+' flg='+(o.flg||0)+' unk='+(o.unk||0);"
```

### 2b. FIX 3 — THE SEED-FIRST LAW + THE SEED GUARD

**BrowserActivity.buildCosmeticPayload (the gate + the reason):**

```java
                    if (dkCached == null || !dkCached) {
                        ...the fixCss + preseed as before...
                            try {
                                if (darkSeedLogged.add(host)) {
                                    String seedReason = dkCached == null
                                            ? (siteDarkOverride(host)
                                            ? "override" : "unknown")
                                            : "cache-light";
                                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                            "dark seed host=" + host
                                            + " reason=" + seedReason);
                                }
                            } catch (Throwable ignored) {}
```

```java
    protected boolean siteDarkOverride(String host) {
        try {
            return prefs.siteBool(host, "dark", false)
                    == prefs.siteBool(host, "dark", true);
        } catch (Throwable t) {
            return false;
        }
    }
```

**MediaHook.darkPreseedJs(String fixCss) — THE SEED GUARD (the
doc-start isDarkNow; dark -> skip, else inject):**

```java
        return "(function(){try{"
                + "function lumOf(c){try{if(!c||c==='transparent')return null;"
                + "if(c.charAt(0)==='#'){var h=c.slice(1);"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===6&&!/[^0-9a-f]/i.test(h))"
                + "return (0.2126*parseInt(h.slice(0,2),16)+0.7152*parseInt(h.slice(2,4),16)"
                + "+0.0722*parseInt(h.slice(4,6),16))/255;return null;}"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;var a=m.length>4?parseFloat(m[4]):1;if(a<0.35)return null;"
                + "return (0.2126*parseFloat(m[1])+0.7152*parseFloat(m[2])+0.0722*parseFloat(m[3]))/255;}catch(e){return null}}"
                + "var dark=false,painted=false,bg=null;"
                + "try{var e0=document.documentElement;"
                + "var l0=lumOf(getComputedStyle(e0).backgroundColor);"
                + "if(l0!==null){if(l0<0.16)dark=true;else{bg=l0;painted=true;}}}catch(x){}"
                + "if(!dark&&document.body){try{"
                + "var l1=lumOf(getComputedStyle(document.body).backgroundColor);"
                + "if(l1!==null){if(l1<0.16)dark=true;else if(bg===null){bg=l1;painted=true;}}}}catch(x){}}"
                + "if(!dark&&document.body&&bg!==null&&bg<=0.35){try{"
                + "var t0=lumOf(getComputedStyle(document.body).color);"
                + "if(t0!==null&&t0>=0.55)dark=true;}catch(x){}}"
                // THE VETO: a painted LIGHT canvas silences the family
                + "if(!dark&&!(painted&&bg!==null&&bg>=0.16)){"
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))dark=true;}catch(x){}"
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var l2=lumOf(mt.getAttribute('content'));"
                + "if(l2!==null&&l2<0.16)dark=true;}}catch(x){}"
                + "try{var h=document.documentElement;"
                + "var ats=['data-theme','data-mode','data-color-mode','data-theme-mode','data-color-scheme','color-scheme'];"
                + "for(var a2=0;a2<ats.length;a2++){var v=h.getAttribute(ats[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))dark=true;}"
                + "if(h.hasAttribute('dark'))dark=true;"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))dark=true;}catch(x){}}"
                + "if(dark){try{window.__boltDkPre=0;}catch(x){}return;}"
                + cssInjectOnce("bolt-darkcss", darkFallbackCss())
                + (fixCss == null || fixCss.isEmpty() ? "" :
                        cssInjectOnce("bolt-darkfix", fixCss))
                + "window.__boltDkPre=1;"
                + "}catch(e){}})()";
```

darkClearJs AND darkStripJs both grew
`try{delete window.__boltDkPre;}catch(e){}` beside the run-flag delete
(a pulled inversion never reads seed=1).

### 2c. FIX 2 — THE CANVAS DOORS — BrowserActivity

```java
    protected void canvasDoorRepaint(Tab t, String door) {
        try {
            if (t == null || t.isHome || t.web == null) return;
            boolean wasDark = canvasIsDark(t.web);
            boolean sd = Tab.resolvedSiteDark(this, t.url == null ? "" : t.url);
            boolean rep = repaintCanvasNow(t);
            if (rep) {
                com.bolt.browser.util.Diag.log(this, "flash canvas="
                        + (wasDark ? "dark" : "light")
                        + " page=" + (sd ? "dark" : "light")
                        + " door=" + door + " repaint=1");
            }
        } catch (Throwable ignored) {}
    }
```

Called from applySiteDarkNow (both legs, right after the scheme
assert): `canvasDoorRepaint(t, "site-toggle");` and from
sweepWebPrefsAll (both halves, every live tab):
`canvasDoorRepaint(t, "sweep");`. The construction, the switch door,
the snap overlay and the skeleton already painted the page-resolved
pair (beta34/40/42 — the field log's own door=switch lines proved the
switch door live; addSwitchVeil is dead code, no callers).

## (3) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_flags_probe_beta47.py — the node
mock-DOM harness (the v1426 pattern; it extracts the LIVE darkSmartJs
+ darkPreseedJs from MediaHook and runs behavioral cases).**

**RED on the pristine beta46 tree (the worktree at fa05ca7, measured
before any edit):**

```
A. THE FLAGS PRESERVE (darkSmartJs walk):
probe FAIL: THE COUNTRY FLAG PRESERVES (no IC — face value, the cricinfo corpse)
probe FAIL: the tainted flag counts in the unk census (unk >= 1)
probe FAIL: the MARKER flag preserves (country marker in the URL — the flg census)
  census: {"small":4,"ic":4,"ni":0,"rescue":0,"mono":3,...}   ← the flags rode
B. THE SEED GUARD (darkPreseedJs):
probe FAIL: dark page (html bg dark) SKIPS (seeded=true DkPre=1)
probe FAIL: transparent + data-color-scheme=dark SKIPS (github first visit) (seeded=true DkPre=1)
probe FAIL: transparent + dark meta theme-color SKIPS (seeded=true DkPre=1)
probe FAIL: light text over dark ground SKIPS (seeded=true DkPre=1)
PROBE: RED (2 legs failing — the legacy law)
```

**GREEN on this tree:**

```
A. THE FLAGS PRESERVE (darkSmartJs walk):
  census: {"small":4,"ic":2,"ni":0,"rescue":0,"mono":1,...,"flg":1,"unk":1}
  (no probe FAIL lines: the tainted flag preserves via the unknown leg,
   the marker flag via flg, the data:URI + icon-named-wrapper glyphs ride)
B. THE SEED GUARD (darkPreseedJs):
  ok: light page (html bg white) SEEDS
  ok: dark page (html bg dark) SKIPS
  ok: transparent + data-color-scheme=dark SKIPS (github first visit)
  ok: transparent + dark meta theme-color SKIPS
  ok: LIGHT page with dark attrs STILL SEEDS (THE VETO — presence never overrides paint)
  ok: plain transparent page SEEDS (the first-visit white-flash kill)
  ok: light text over dark ground SKIPS (the text test)
PROBE: GREEN (the beta47 law holds)
```

The 108-rung ladder ran green inside release.sh (the grafted JDK on
PATH for the javac legs); the ladder's own catch: the first run died
at test_v1425 (the census pins — the per-gate spot checks had skipped
it) — v1425/v1464/v1465 + the two standing parity probes carry dated
re-points, and the FULL sweep now reads 0 bad by exit code.

## (4) THE ACCEPTANCE + THE PROVING DIAG LINES

**THE FLAGS (cricinfo renders normal in dark):** the country flags
PRESERVE at face value — the census line decomposes it:
`dark icons www.cricinfo.com ... mono=N flg=N unk=N` — the flg tail
counts the marker preserves (flag/country/emoji/sprite URLs), the unk
tail the tainted-unknown preserves, and mono DROPS where the intrinsic
proxy used to claim the flags. The glyph classes still lift (the
data:URI + icon-named + pixel-sampled mono classes ride — cricinfo's
icon row stays visible). Article images unchanged (photos were never
in the ride class).

**THE CANVAS (dark-resolved tab shows a DARK canvas before first
paint):** `dark site-toggle host=... on=true` now rides
`flash canvas=light page=dark door=site-toggle repaint=1` (the toggle
door re-painting the stale light canvas); the sweep's global flip logs
the same line with `door=sweep`; light-resolved tabs stay light
(`page=light`). The pre-load white window dies at the doors that armed
it.

**THE SEED (cricinfo/TDS inverted-dark from the first frame; github
not seeded):** the first visit of a dark-resolved host logs
`dark seed host=www.cricinfo.com reason=unknown` (or
`reason=override` when a per-site entry brought it, `reason=cache-light`
on repeat) — the sheet lands at doc-start and the audit reads
`seed=1`; github (native-dark, or cache unknown + already dark html)
never logs a seed line and its audit reads `seed=0` with no sheet (the
guard's skip); a native-dark host with a stale light cache flips via
the standing `dark late-flip` chain as before.

**NO REGRESSION:** the beta46 decision lines all survive verbatim
(`dark force-apply ... isDarkNow=0`, `dark force-hold ... isDarkNow=0`,
`dark native-apply ... isDarkNow=1`, the audit's sheet=/walk=/r=/stub=
family); TDS light-under-dark-UI unchanged (the lightresidue chain
untouched); the dhakatribune thumbnails unchanged (the
counter-truth/MC family untouched — dark_parity_probe +
parity_probe_beta44 both green with dated re-points); the
theme-commit stable form; Settings -> Save-diagnostics (.txt)
untouched.

## THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. FIX 1's "unless clearly a monochrome glyph" needed the TRI-STATE
   preserved: the first cut made monoOf return false (preserve) for the
   whole tainted class, which ALSO killed the named-wrapper survivor
   (an icon-named wrapper around a tainted img is a CLEAR glyph signal
   that must ride). The landed shape returns null for the tainted
   unknown and lets ridesFlip decide (`if(named)return true;` else
   preserve) — the probe caught the collapse before any build. The
   honest trade the brief chose is on the record: a tainted dark glyph
   with no wrapper/data:URI/pixel-truth now preserves (invisible-on-
   dark risk) instead of inverting (wrong colors always) — the unk
   census bucket reads that class back in the next field log.
2. FIX 2's door list was half-live already: the TAB-SWITCH door + the
   snap overlay + the skeleton have painted the page-resolved pair
   since beta39-42 (the 12-18 log's own `flash canvas=light page=
   light door=switch snap=1` lines prove the switch door; the
   construction paints at Tab.buildWeb). The genuinely-missing doors
   were the SITE-TOGGLE and the GLOBAL-FLIP (sweep) — both now ride
   canvasDoorRepaint. The brief's "+ snap overlay + skeleton" was
   verification, not change. The switch "veil" (addSwitchVeil) is DEAD
   CODE — no callers since the skeleton replaced it (named, untouched).
3. FIX 3 landed verbatim PLUS THE SEED GUARD: the brief's own
   acceptance pair (cricinfo's first visit seeds / github's first
   visit does NOT) is unsatisfiable on a cold verdict cache — both are
   cache-unknown at doc-start, and the 12-18 log proves cricinfo's
   first visit had NO seed line. The guard moves the native-dark
   protection INTO the injected script (the doc-start isDarkNow: paint
   lead + THE VETO + the transparent-ground family reading github's
   served html[data-color-scheme=dark]) so a page already painting
   dark is never seeded whatever the cache says — the same beta46
   presence-vs-paint law, carried to the one door it had not reached.
4. The crash rider: the pasted fragment (a bars-trigger line + a
   ptr-veto line) carries NO crash signature — named honestly. The
   attached log has zero UNCAUGHT/rendererGone lines; the pressure
   doors read awake=5-6 under trim level=80 (no storm, the cap held);
   beta46's crash guard (the loop-proofed recreate + the capture
   wiring) stays armed for the next crash class.

## THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) THE RECYCLED SANDBOX again: the repo checkout vanished between
sessions — restored from the github remote + the beta46 bundles (the
BACKUP-INDEX recipe). (b) THE FULL-LADDER DISCIPLINE PAID: the first
release.sh run died at test_v1425 — the per-gate spot checks had
skipped it (its census pins carry the flg/unk re-point now), plus
v1464/v1465's segment windows and the two standing parity probes'
IC-baseline glyphs (which now carry their pixel truth — a gray mono
sample — because an unsampleable glyph preserves under the new law).
(c) THE MAIN-PUSH LAW re-learned: a BETA never moves main — the
beta46 round's main push was a no-op with local main sitting on the
stable lineage; forcing local main to the round tip made the push
non-fast-forward. The tag carries the code; main stays on the stable
lineage until the real 1.4.37. (d) THE BACKGROUND-REAP: the resumed
release was reaped between shell invocations — the STAGE STAMP
carried it to completion (its own design law). (e) The Edit-tool
anchor escapes (em-dashes/spacing) — every source edit rode
exact-anchor python scripts; the probe extractor's greedy `(.*)` and
the dropped Java calls (cssInjectOnce) both bit once each (fixed with
`.*?` + quoted-JS substitution).
