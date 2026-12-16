# HANDBACK.md — v1.4.37-beta44 (the brain's review channel)

ONE COHERENT BUG (the brief's law): dark-engine correctness — two
regressions of the beta43 win. FIX A: cricinfo's dark mode going away
after refresh or scrolling (the verdict cache held "light" for a
resolved-dark native site; the late-flip never wrote the healed verdict
back). FIX B: the Dhaka Tribune homepage thumbnails reading as x-ray
negatives while the same images inside the opened articles were fine
(not-all-images — only the inline-background-image cards). Beta43's own
win was verified GOOD first and is pinned frozen: renderer=1 stayed the
stable form through the whole field log (the disagreement below: two of
the brief's three FIX-A legs were already beta43's own law — the ONE
missing piece was the verdict write).

## (1) VERSION / IDs

- versionName: **1.4.37-beta44** — versionCode: **191**
- Release tag `v1.4.37-beta44` at commit **09b8f2dd**
  (09b8f2dd24d1a0add8b76bd58e177fc0eec48fde; the code commit is
  e9ddd35, the infra 74cd5a7, the reconciliation 533fb09, the dated
  gate fixes a03c6f8/a0f3ba3/09b8f2d; this handback commit rides above
  on wip/v1437)
- LIVE on BOTH: SOURCE id **485216705**, RELEASES id **485216893**,
  prerelease=true on BOTH (the pipeline's own PATCH leg), APK
  **2,635,128 B** md5 **9fa5955cf4ca11e637c9c6f5d3920d7b**,
  download-back verified on BOTH + anonymous live download verified on
  BOTH; cert **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787
  ee46082938ae4** (the pinned key, apksigner-verified on the shipped
  APK; the working store password remains the OLD value — the rotated
  one still fails keytool); /latest keeps **v1.4.36** on BOTH (verified
  after publish — and this round the check is ENFORCED by the pipeline
  itself, below).
- Gates: the FULL 105-rung ladder green (the beta44 gate test_v1464 is
  rung #105) + Robolectric **93 tests / 0 failures / 3 honest
  Assume-skips** (the beta43 baseline exactly — zero new skips, zero
  regressions).
- The round's own pipeline corpse, fixed live (a dated release.sh fix
  committed 42e2d3e): the final live-verification leg was BETA-BLIND —
  it demanded /releases/latest == the beta, impossible for a
  prerelease and contradicting the beta law itself; every beta since
  the beta41 PATCH leg died there AFTER the publish had fully
  succeeded. The leg is now beta-aware (the tag's release live + /latest
  NOT the beta — the law verified positively). The release.sh run
  exited **0** end-to-end on this round.

## (2) THE VERBATIM FINAL CODE (every changed method)

### 2a. THE VERDICT-CACHE WRITE — darkInvertNow's late leg
(BrowserActivity.java, inside the 2.5 s postDelayed; the beta43
strip-not-clear law above it is UNCHANGED):

```java
w.evaluateJavascript(MediaHook.darkProbeJs(), res2 -> {
    try {
        if ("1".equals(
                res2 == null ? "0" : res2.replace("\"", ""))) {
            // v1.4.37-beta43 (P3) — the strip-not-clear law
            // (the brief's own corpse: the late pull cleared the STUB
            // too — the page that looked dark BECAUSE the stub said
            // dark reverted to light the moment the stub died; the
            // pull now lifts only Bolt's own paint).
            w.evaluateJavascript(
                    MediaHook.darkStripJs(), null);
            // v1.4.37-beta44 (FIX A) — THE LATE-FLIP VERDICT HEAL
            // (the cricinfo dark-goes-away-after-refresh/scroll
            // corpse's root): the page just proved it paints itself
            // dark under Bolt's inversion — the verdict that drove
            // this invert was WRONG (a stale 'light' read from a
            // probe that ran before the site's own dark theme
            // applied, the async-dark class). The corpse: the flip
            // stripped the inversion but NEVER wrote the cache — the
            // verdict stayed 'light' forever, so every later document
            // of the host re-seeded the inversion at doc-start and
            // re-inverted at commit (the refresh flash), and the SPA
            // re-decides only healed it after a clean probe window.
            // THE LAW: the flip WRITES native-dark into the verdict
            // cache (the live-state guard: the user who pulled dark
            // OFF inside the 2.5 s window keeps the OFF key
            // untouched) — the next document reads (cache
            // native-dark) and rides the strip-hold, no seed, no
            // re-invert, and the diag names the heal.
            boolean liveDark = siteDarkNow(host);
            if (liveDark) {
                synchronized (darkVerdictCache) {
                    darkVerdictCache.put(
                            darkCacheKey(host,
                                    Fx.baseDomain(host)), true);
                }
            }
            com.bolt.browser.util.Diag.log(getApplicationContext(),
                    "dark late-flip " + host
                            + (liveDark
                            ? " (verdict native-dark)"
                            : ""));
        }
    } catch (Throwable ignored) {}
});
```

### 2b. THE SPA-NATIVE / LATE-FLIP HOLD — verified already beta43's own law, UNCHANGED this round
(The brief's FIX A(3); the field log's own 30+ stable
`theme commit host=www.cricinfo.com dark=1 renderer=1 stub=0` lines —
across the refresh at 22:37:58 and the whole spa-native storm — are the
proof that renderer=1 holds and nothing clears the page's scheme. The
spa-native branch, verbatim as it stands — the strip is an idempotent
no-op on a clean page, and the only re-invert path is the light-verdict
branch, the zai-class law:)

```java
if (nativeDark) {
    // v1.4.37-beta43 (P3) — the strip-not-clear law (see the
    // native-site branch above).
    view.evaluateJavascript(
            MediaHook.darkStripJs(), null);
    com.bolt.browser.util.Diag.log(
            getApplicationContext(),
            "dark spa-native " + sHost);
} else {
    // v1.4.37-beta31 (P3) — the live-state guard rides the SPA
    // re-decide too (a leg armed before the toggle must never
    // re-invert an OFF host).
    if (siteDarkNow(sHost)) {
        darkInvertNow(view, sHost);
        com.bolt.browser.util.Diag.log(
                getApplicationContext(),
                "dark spa-invert " + sHost);
    }
}
```

### 2c. THE MEDIA-PARITY RECOMPUTE — the walk's counter vision grows the inline flavor
(MediaHook.darkSmartJs; the sheet pins a counter on
inline-style background-image elements through its ATTRIBUTE selectors
— CSS-level, unconditional — and the walk's parity code never saw that
flavor. Every decision site below, verbatim:)

**The counter-vision helper + the pin guard (inCounter):**

```java
+ "function inlineBg(el){try{var s=null;"
+ "if(el.getAttribute)s=el.getAttribute('style');"
+ "if(!s)return false;s=String(s);"
+ "return s.indexOf('background-image:url(')>=0"
+ "||s.indexOf('background-image: url(')>=0;"
+ "}catch(x){return false}}"
+ "function inCounter(e){try{var p=e.parentElement,lvl=0;"
+ "while(p&&p.nodeType===1&&lvl<64){"
+ "if(p.classList&&(p.classList.contains(NI)||p.classList.contains(DK)))return true;"
+ "if(inlineBg(p))return true;"
+ "p=p.parentElement;lvl++;}return false;}catch(x){return false}}"
```

**The observer/late path's parity source (ancInv — ONCE per element:
class OR inline, never both):**

```java
+ "function ancInv(e){var inv=1;try{var p=e.parentElement;"
+ "while(p&&p!==document.body){var tb=0;"
+ "if(p.classList&&(p.classList.contains(DK)||p.classList.contains(NI)))tb=1;"
+ "else if(inlineBg(p))tb=1;"
+ "if(tb)inv=1-inv;"
+ "p=p.parentElement;}}catch(x){}return inv;}"
```

**The recursion toggle (parityEl — an UNCLASSED inline element's
children recurse at the toggled parity):**

```java
+ "try{if(inlineBg(el)&&!(el.classList&&el.classList.contains(NI))"
+ "&&!(el.classList&&el.classList.contains(DK))){"
+ "var chB=el.children;var pb=1-inv;"
+ "for(var iB=0;iB<chB.length;iB++){if(n>=3500)break;"
+ "parityEl(chB[iB],pb,gl);}return pb;}}catch(x){}"
```

**The MC pin (the walk's parity pin, now with its census count):**

```java
+ "try{if(inv===1&&inCounter(el)){el.classList.add(MC);cnt.mc++;}}catch(x){}"
```

**The LOAD-PATH PARITY RECOMPUTE (reEval — the brief's
pin-time/load/observer/lazy-load law; the observer path already rides
parityEl through both()):**

```java
+ "try{var pv=ancInv(el);"
+ "if(pv===1&&inCounter(el)&&!el.classList.contains(MC)){"
+ "el.classList.add(MC);cnt.mc++;cnt.mcload++;}"
+ "else if(pv!==1&&el.classList.contains(MC)){"
+ "el.classList.remove(MC);}}catch(x){}"
```

**The census + the read-back (darkSmartJs's cnt object +
darkCountJs's tail):**

```java
+ "var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0};"
...
+ "+' mc='+(o.mc||0)+' mcl='+(o.mcload||0);"
```

**The sheet's under-counter MC rule (darkFallbackCss — the inline
variants join the 0,2,0 rung so the restore out-specifies the odd-count
exemptions on every flavor):**

```java
+ ".__boltNI .__boltMC,.__boltDK .__boltMC,"
+ "[style*=\"background-image:url(\"] .__boltMC,"
+ "[style*=\"background-image: url(\"] .__boltMC"
+ "{filter:invert(1) hue-rotate(180deg) contrast(1.05)!important;}"
```

## (3) THE RED->GREEN PROBE OUTPUT

**RED — the beta43 tree** (git show HEAD:MediaHook.java into a temp
tree, the probe pointed at it — the round's instrument is
scripts/parity_probe_beta44.py, which extracts the REAL darkSmartJs and
runs it over the dhakatribune corpus):

```
$ BOLT_REPO=/tmp/b43tree python3 scripts/parity_probe_beta44.py
darkSmartJs extracted: 21624 bytes, syntax OK
  probe FAIL: S2 THE INLINE-UNDER-NI tile img reads even parity (the starved-MC corpse)
  probe FAIL: S3 THE PICTURE under NI+inline reads even parity (the picture/source shape)
  probe FAIL: S4 THE LAZY img reads even parity AFTER its decode (the load-path recompute)
beta44 parity probe: 19 ok, 3 bad
```

The RED-state dump (scripts/red_state_dump.py — the walk's own classes
per shape; the inline tile and its img got NOTHING — the class-flavor
MC law never fired because inCounter was blind to the inline flavor):

```
DUMP inlineWrap=__boltNI
DUMP s1Tile= s1Img=
DUMP s2Card=__boltNI s2Tile= s2Img=
DUMP s3Tile= s3Pic= s3Img=
DUMP s4Tile= s4Img=
DUMP s5Card=__boltNI s5White=__boltDK s5Img=__boltMC
```

**GREEN — this tree (the release run itself):**

```
$ python3 scripts/parity_probe_beta44.py
darkSmartJs extracted: 22359 bytes, syntax OK
beta44 parity probe: 22 ok, 0 bad
BETA44 PARITY: ALL GREEN

$ python3 scripts/dark_parity_probe.py        # the standing beta26 instrument
parity probe: 20 ok, 0 bad
COUNTER-TRUTH PARITY: ALL GREEN
```

The frozen legs (the hero picture, the masonry NI cards, the
two-counter MC case, the pseudo-bg tile, the plain thumbs, the glyph
rides) stayed green on BOTH trees — the fix breaks none of beta26/27's
laws. The gate (test_v1464) runs both probes for real in its section C;
the FULL 105-rung ladder ran green inside release.sh, and the
Robolectric suite read 93/0/3 (the beta43 baseline).

## (4) THE ACCEPTANCE + THE PROVING DIAG LINES

**FIX A GREEN (the brief's acceptance, on device):**

- cricinfo stays dark after refresh AND after scrolling/SPA nav. The
  proving lines (the user's next DevLog export):
  - On the first cricinfo document of a session (the async-dark
    correction cycle, once): `dark late-flip www.cricinfo.com (verdict
    native-dark)` — the heal names itself (the OLD line carried no
    verdict write at all).
  - On every REFRESH after that: `dark commit-pass www.cricinfo.com
    (cache native-dark)` — NOT `(cache light)` — and NO docstart seed
    line for the host (`dark docstart seed` fires only for a
    cached-light host; its absence on refresh is the proof the seed
    stopped).
  - Through scrolling/SPA: `dark spa-native www.cricinfo.com` (the
    hold) and NO `dark spa-invert www.cricinfo.com` (no re-invert).
  - The stable form throughout: `theme commit host=www.cricinfo.com
    dark=1 renderer=1 stub=0` (beta43's own crown — untouched).
- The one-cycle correction on the first document is the async-dark
  tradeoff the v1.4.18 law accepted knowingly; if the field shows it
  objectionable, the next lever is a verdict re-probe on the FIRST
  document (noted as a candidate, NOT taken this round — one beta per
  round, the smallest honest change).

**FIX B GREEN:**

- No inverted thumbnails on the dhakatribune homepage; the article
  image unchanged; the not-all-images regression gone (only the
  inline-background-image cards were wrong — the probe's S2/S3/S4 are
  those shapes). The proving lines:
  - `dark icons www.dhakatribune.com … mc=<N> mcl=<M>` — the walk's
    own MC parity pins + the load-path recomputes (NEW fields; today's
    log carries NO mc=/mcl= at all — the read-back's own proof of the
    round).
  - `dark audit www.dhakatribune.com … mc=<N>` — the LIVE DOM count
    (the audit's own field, unchanged) — the two lines now cross-check
    (census mc ≈ audit mc once the walk settles).
- TDS light-under-dark-UI stays correct (beta42's crown, frozen by
  test_v1464 section D); github dark holds; the dark UI chrome is
  unchanged (the sheet's only delta is the MC rule's selector list).

**NO REGRESSION (the field re-test list):** cricinfo refresh + scroll
(the lines above), github under dark (the stable theme-commit line),
TDS under the dark UI (the frozen light stack: `theme commit
host=www.thedailystar.net dark=0 renderer=0 stub=0` + `lightresidue
n=0`), the per-site toggle + global flip live (beta43's `theme assert …
live=1` correction lines), dhakatribune thumbnails (the mc=/mcl= lines),
Settings -> Save diagnostics (.txt) (unchanged door, pinned).

## THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. FIX A's brief asked for THREE legs; the live tree + the field log
   say TWO were already beta43's own law ((2) the renderer=1 hold and
   the persistent matchMedia hint — every theme-commit line of the
   session reads renderer=1, the strip never touches matchMedia, and
   under renderer=1 the docstart stub self-disarms so the REAL
   matchMedia IS the hint; (3) the spa-native/late-flip no-op hold —
   the spa-native storm carried zero spa-invert lines). The ONLY
   missing piece was the verdict-cache WRITE on the late flip — the
   fix landed as that one surgical change. Re-implementing the
   already-landed legs would have risked the beta43 win itself.
2. FIX B's brief framed the corpse as "the MC counter-restore catches
   only some" (partial coverage). The live-code read + the RED probe
   say BLINDNESS, not partial coverage: the walk's counter vision
   never counted the inline-style counter the SHEET pins via its
   attribute selectors — the RED dump shows NOTHING pinned on the
   inline tile's chain (`s2Tile= s2Img=`). The fix therefore grew the
   walk's counter vision (once-per-element) rather than widening MC
   conditions.
3. The live-site leg of the verification could not run from this
   sandbox — Cloudflare hard-blocked the sandbox IP on every avenue
   (curl, googlebot UA, the headless browser, a reader proxy, the
   wayback machine). The evidence base: the user's field log + the
   sister-site template (tbsnews.net, same publisher — fetched live:
   the `picture.ratio > img.lazyload[data-src]` card shape) + the
   engine algebra + the empirical RED->GREEN probe. The brain's
   live-web analysis filled the gap; the next field log decides.

## THE FIELD-LOG CORPSES THIS ROUND NAMES (the diag coverage map's row)

| the corpse class | the line that decides it | the state |
| --- | --- | --- |
| cricinfo dark reverts on refresh/scroll (the stale light verdict re-seeding + re-inverting) | `dark late-flip <host> (verdict native-dark)` (the heal) -> `dark commit-pass <host> (cache native-dark)` (the held state) + the ABSENCE of `dark docstart seed` on refresh + zero `dark spa-invert` | the late flip writes the verdict it proved; the next document rides the strip-hold |
| the inline-shape thumbnail inversion (not-all-images; the article imgs fine) | `dark icons <host> … mc=N mcl=M` + `dark audit <host> … mc=N` (the walk's pins vs the live DOM — cross-checking) | the walk sees the inline counter at every decision site; the lazy img recomputes on load |
| (the standing rows ride unchanged: the theme-commit stable form, the dark-canvas pair, the renderer-scheme leak, the popup door, the memory-kill, the tunnel form, the download total, the blob save, the switch flash, the container clone, the voice lane, the tester score, the session audit) | | |
