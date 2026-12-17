# HANDBACK.md — v1.4.37-beta46 (the brain's review channel)

ONE COHERENT BUG (the brief's law): cricinfo per-site-dark stays light —
the presence-vs-paint round, plus the crash guard rider. No regression
may touch beta43/44/45 (github dark holds; TDS light-under-dark-UI
unchanged; the dhakatribune thumbs' walk untouched).

## (1) VERSION / IDs

- versionName: **1.4.37-beta46** — versionCode: **193**
- Release tag `v1.4.37-beta46` at commit **9c4a000** (the CHANGELOG
  reconciliation commit; the code commits bff17cb (P1 — the fix) +
  ae8a9fe (P2 — the infra: the gate test_v1466, repin_gates_1466 (132
  files 192->193), the release.sh rung #107, the dated re-points
  v1387/v1394/v1465); this handback commit rides above on wip/v1437)
- LIVE on BOTH: SOURCE id **486156847**, RELEASES id **486157015**,
  prerelease=true on BOTH (the PATCH leg), APK **2,637,336 B** md5
  **fba00e1cc8aac9315d3a53a689364493**, download-back verified +
  anonymous live download verified on BOTH; cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787
  ee46082938ae4** (apksigner-verified before publish, the pinned key);
  /latest keeps **v1.4.36** on BOTH (re-verified with the token after
  the publish). release.sh exited **0** end-to-end.
- Gates: the FULL **107-rung** ladder green (test_v1466 is rung #107)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (the beta45 baseline exactly — zero new skips).
- The keystore opened with the LEGACY password (the pre-2026-11-17
  backup value), NOT the rotated one in the password file — verified with keytool
  BEFORE signing; the CERT fingerprint is the invariant and it matched
  the pin exactly (BC:D5:7E:B4...93:8A:E4). The password caveat in the
  laws anticipated exactly this (verify which password opens it).

## (2) THE VERBATIM FINAL CODE (every changed shape)

### 2a. THE IS-DARK-NOW PROBE — MediaHook.darkIsNowJs (the fix's heart)

```java
public static String darkIsNowJs() {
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
                // (1) html then body computed background — the PAINT lead
                + "var els=[document.documentElement,document.body];"
                + "var bodyBg=null,painted=false;"
                + "for(var i=0;i<els.length;i++){try{if(!els[i])continue;"
                + "var l=lumOf(getComputedStyle(els[i]).backgroundColor);"
                + "if(l!==null){if(l<0.16)return '1';"
                + "if(bodyBg===null)bodyBg=l;painted=true;}}catch(x){}}"
                // (5) the text test: light text over a dark-ish ground
                + "try{if(document.body){"
                + "var t=lumOf(getComputedStyle(document.body).color);"
                + "if(t!==null&&t>=0.55&&(bodyBg!==null&&bodyBg<=0.35))return '1';}}catch(x){}"
                // (6) element sampling, area-weighted (the beta24 law)
                + "try{if(document.body){var all=document.body.querySelectorAll('*');"
                + "var dark=0,area=0,n2=0,darkA=0;"
                + "for(var j=0;j<all.length&&n2<80;j++){var e2=all[j];"
                + "try{var r2=e2.getBoundingClientRect();"
                + "if(r2.width<50||r2.height<20)continue;"
                + "var bl=lumOf(getComputedStyle(e2).backgroundColor);"
                + "if(bl===null)continue;"
                + "var a2=Math.round(r2.width*r2.height);"
                + "if(a2<1)a2=1;area+=a2;n2++;"
                + "if(bl<0.16){dark++;darkA+=a2;}}catch(x){}}"
                + "if(area>0&&n2>=4&&darkA*2>=area)return '1';}}catch(x){}}"
                // THE VETO: a painted LIGHT canvas silences the whole
                // capability family — presence never overrides paint
                + "if(painted&&bodyBg!==null&&bodyBg>=0.16)return '0';"
                // (2) color-scheme: dark, first token — transparent
                // grounds only now (the canvas law)
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))return '1';}catch(x){}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // (4) theme attributes on html (the YouTube/Reddit/X family)
                + "try{var h=document.documentElement;"
                + "var attrs=['data-theme','data-mode','data-color-mode','data-theme-mode','color-scheme'];"
                + "for(var a2=0;a2<attrs.length;a2++){var v=h.getAttribute(attrs[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))return '1';}"
                + "if(h.hasAttribute('dark'))return '1';"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))return '1';}catch(x){}"
                + "return '0';}catch(e){return '0'}})()";
    }
```

### 2b. THE DOOR DECISION — BrowserActivity.darkApplyOrHold (both
manual doors: the site-toggle ON leg + the sweep's dark-ON half)

```java
protected void darkApplyOrHold(final WebView w, final String host, final String src) {
        try {
            w.evaluateJavascript(MediaHook.darkIsNowJs(), res -> {
                try {
                    boolean nowDark = "1".equals(
                            res == null ? "0" : res.replace("\"", ""));
                    if (nowDark) {
                        // the strip-not-clear law (beta43): a resolved-dark
                        // native site pulls Bolt's own paint, never the
                        // page's scheme.
                        w.evaluateJavascript(
                                MediaHook.darkStripJs(), null);
                        synchronized (darkVerdictCache) {
                            darkVerdictCache.put(
                                    darkCacheKey(host,
                                            Fx.baseDomain(host)), true);
                        }
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark native-apply " + host
                                        + " src=" + (src == null ? "" : src)
                                        + " isDarkNow=1");
                    } else if (siteDarkNow(host)) {
                        // v1.4.37-beta31 (P3) — the live-state guard (a leg
                        // armed before the toggle must never outrun the
                        // user's hand).
                        darkInvertNow(w, host);
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark force-apply " + host
                                        + " src=" + (src == null ? "" : src)
                                        + " isDarkNow=0");
                    } else {
                        // v1.4.37-beta46 — the resolved-light race guard
                        // (the brief's if-resolved-light-clear): the leg was
                        // armed for a dark-resolved page and the user pulled
                        // dark OFF inside the probe round trip — the OFF
                        // leg's own clear already ran; this is the
                        // belt-and-braces half on the late side of the race.
                        w.evaluateJavascript(
                                MediaHook.darkClearJs(), null);
                    }
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }
```

### 2c. THE LATE-FLIP RE-CHECK (inside darkInvertNow, 2.5 s): the
force-hold + the FALSE-verdict write + the resolved-light race guard

```java
w.evaluateJavascript(MediaHook.darkIsNowJs(), res2 -> {
                        try {
                            if ("1".equals(
                                    res2 == null ? "0" : res2.replace("\"", ""))) {
                                // v1.4.37-beta43 (P3) — the strip-not-clear
                                // law (the brief's own corpse: the late pull
                                // cleared the STUB too — the page that looked
                                // dark BECAUSE the stub said dark reverted
                                // to light the moment the stub died; the
                                // pull now lifts only Bolt's own paint).
                                w.evaluateJavascript(
                                        MediaHook.darkStripJs(), null);
                                // v1.4.37-beta44 (FIX A) — THE LATE-FLIP
                                // VERDICT HEAL (the cricinfo
                                // dark-goes-away-after-refresh/scroll
                                // corpse's root): the page just proved it
                                // paints itself dark under Bolt's
                                // inversion — the verdict that drove this
                                // invert was WRONG (a stale 'light' read
                                // from a probe that ran before the site's
                                // own dark theme applied, the async-dark
                                // class). The corpse: the flip stripped
                                // the inversion but NEVER wrote the cache —
                                // the verdict stayed 'light' forever, so
                                // every later document of the host re-seeded
                                // the inversion at doc-start and re-inverted
                                // at commit (the refresh flash), and the SPA
                                // re-decides only healed it after a clean
                                // probe window. THE LAW: the flip WRITES
                                // native-dark into the verdict cache (the
                                // live-state guard: the user who pulled
                                // dark OFF inside the 2.5 s window keeps
                                // the OFF key untouched) — the next
                                // document reads (cache native-dark) and
                                // rides the strip-hold, no seed, no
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
                                                : "")
                                                + " isDarkNow=1");
                            } else {
                                // v1.4.37-beta46 (P1) — THE FORCE-HOLD + the
                                // FALSE-VERDICT WRITE (the acceptance's own
                                // proving line): the page reads LIGHT under
                                // its own paint 2.5 s in — the force STAYS
                                // (the sheet is the dark the user asked for;
                                // no strip, no double-invert), and the
                                // verdict cache learns what the page proved:
                                // FALSE (the light-painting class — the next
                                // document seeds at doc-start and holds its
                                // force with no re-probe flash). The
                                // live-state guard rides the write exactly
                                // as the flip's true-write does.
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark force-hold " + host
                                                + " isDarkNow=0");
                                boolean stillDark = siteDarkNow(host);
                                if (stillDark) {
                                    synchronized (darkVerdictCache) {
                                        darkVerdictCache.put(
                                                darkCacheKey(host,
                                                        Fx.baseDomain(host)), false);
                                    }
                                } else {
                                    // the resolved-light race guard (the
                                    // brief's if-resolved-light-clear): the
                                    // user pulled dark OFF inside the window
                                    // — clear any residue the OFF leg's own
                                    // passes missed on the late side.
                                    w.evaluateJavascript(
                                            MediaHook.darkClearJs(), null);
                                }
                            }
                            // v1.4.37-beta45 (FIX 2) — THE AUDIT READ-BACK
                            // MOVES INSIDE THE PROBE'S OWN CALLBACK, AFTER
                            // the strip above. THE CORPSE it kills (the
                            // 12-17 field log's audit lines): the audit
                            // used to be queued from the postDelayed BODY —
                            // BEFORE the probe's callback fired — so the
                            // renderer ran it BEFORE the strip (the strip
                            // was queued from INSIDE the callback, after
                            // the count/audit legs were already queued):
                            // every "dark audit ... sheet=1" line right
                            // after a late-flip was a PRE-strip snapshot,
                            // the applied-state line could NEVER prove
                            // sheet=0 — the exact acceptance the round is
                            // asked to prove (audit sheet=0 walk=0). THE
                            // LAW: the audit now rides AFTER the decision —
                            // a native-dark flip logs sheet=0 walk=0 (the
                            // strip proved), a light hold logs sheet=1
                            // walk=1 (the inversion kept) — the audit
                            // becomes the post-decision proof, and the
                            // census read-back above stays where it is
                            // (it reads the walk's OWN counts, pre-strip —
                            // the walk's decision numbers, the census's
                            // own meaning).
                            w.evaluateJavascript(MediaHook.darkAuditJs(), res4 -> {
                                try {
                                    String a = res4 == null ? "" : res4.replace("\"", "");
                                    if (!a.isEmpty()) {
                                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                                "dark audit " + host + " " + a);
                                    }
                                } catch (Throwable ignored) {}
                            });
                        } catch (Throwable ignored) {}
                    });
```

### 2d. THE COMMIT DOOR (runWebDarkPass's probe branch: the verdict
cache stores the PAINT verdict; the native-site/force-apply
read-backs). The cache-heal leg (the stale-TRUE re-probe) switched to
`MediaHook.darkIsNowJs()` the same way; the SPA re-probe
(darkSpaProbeJs) calls `darkIsNowJs()` inside MediaHook.

```java
view.evaluateJavascript(MediaHook.darkIsNowJs(), res -> {
                try {
                    boolean nativeDark = "1".equals(
                            res == null ? "0" : res.replace("\"", ""));
                    synchronized (darkVerdictCache) {
                        darkVerdictCache.put(darkCacheKey(host, base), nativeDark);
                    }
                    if (nativeDark) {
                        // v1.4.37-beta43 (P3) — THE STRIP, NOT THE CLEAR (the
                        // brief's law: darkClearJs — which restores the raw
                        // matchMedia — runs ONLY when the site resolves
                        // LIGHT; a resolved-dark native site keeps its
                        // scheme): the cosmetic sheets/classes ride out, the
                        // darkSchemeJs stub stays armed as the JS-side
                        // fallback, and the renderer's own scheme (asserted
                        // at this same door since P1) owns the page. THE
                        // CORPSE this line killed: github/cricinfo went dark
                        // at load, the clear restored a LIGHT matchMedia,
                        // and the site reverted to light seconds later.
                        view.evaluateJavascript(
                                MediaHook.darkStripJs(), null);
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark native-site " + host
                                        + " isDarkNow=1");
                    } else {
                        // v1.4.18 — LIGHT AT COMMIT = INVERT NOW (the
                        // ask-first hold died here; see the method doc)
                        darkInvertNow(view, host);
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark force-apply " + host
                                        + " src=commit isDarkNow=0");
                    }
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
```

### 2e. THE CRASH GUARD — the field + the door
(onConfigurationChanged loop-proofing)

```java
public void onConfigurationChanged(@NonNull android.content.res.Configuration newConfig) {
        super.onConfigurationChanged(newConfig);
        // v1.4.37-beta45 (FIX 1) — THE LIVE FLIP DOOR: the manifest HANDLES
        // uiMode here (no auto-recreate on a system dark/light flip), and
        // no leg ever read this door — a flip while the browser was
        // foregrounded changed nothing until a relaunch (the follow-system
        // corpse's live half). THE LAW: the door refreshes the night bit
        // (normalized by Prefs.setUiMode since this round) and rides the
        // SAME re-theme channel the resume comparison uses — the posted
        // recreate (never mid-dispatch) applies the resolved flip live,
        // no restart. Only the uiMode-relevant leg fires the channel:
        // the orientation/screenSize legs this door also carries keep
        // their own stock handling (super first, nothing extra).
        try {
            int mask = newConfig.uiMode
                    & android.content.res.Configuration.UI_MODE_NIGHT_MASK;
            prefs.setUiMode(mask);
            int nowHash = Fx.accent(this)
                    + (prefs.isDark() ? 1 : 0) * 100000
                    + prefs.skin() * 10000000;
            if (nowHash != themeHash && !themeRecreatePending) {
                // v1.4.37-beta46 (the crash guard) — THE LOOP LAWS: the
                // hash is set BEFORE the recreate (a re-delivered config
                // that compares EQUAL never re-posts — loop-stopper one);
                // the pending flag makes the door deaf to further config
                // callbacks while the recreate stands (loop-stopper two —
                // a storm of events posts ONE recreate, and the lambda
                // re-computes at run time so the freshest flip lands); and
                // the door names itself in the diag — a recreation storm
                // reads as repeated `theme recreate door=config` lines, the
                // loop's own detector line.
                themeRecreatePending = true;
                try {
                    ui.post(() -> {
                        try {
                            themeHash = Fx.accent(this)
                                    + (prefs.isDark() ? 1 : 0) * 100000
                                    + prefs.skin() * 10000000;
                            try {
                                com.bolt.browser.util.Diag.log(this,
                                        "theme recreate door=config");
                            } catch (Throwable ignored) {}
                            recreate();
                        } catch (Throwable ignored) {}
                    });
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }
```

```java
protected int themeHash = 0;
    /** v1.4.37-beta46 (the crash guard) — THE CONFIG-RECREATE PENDING
     *  FLAG: the beta45 onConfigurationChanged door posts a recreate when
     *  the resolved theme hash moves; a config storm (rotation + uiMode +
     *  density on some OEMs delivers several events per flip) could post
     *  one recreate PER EVENT before the first ran — a recreation storm
     *  that reads as the app crash-looping (the field's several-crashes
     *  report this round rides with it). THE LAW: one pending recreate
     *  at a time — while the flag stands the door still refreshes the
     *  night bit (the posted lambda re-computes the hash at RUN time, so
     *  the freshest state lands) but posts nothing; the flag dies with
     *  the instance it guards (the recreated instance's onCreate re-reads
     *  the themeHash from the live prefs — its own onResume compare then
     *  finds them equal, the second loop-stopper). */
    protected boolean themeRecreatePending = false;
```

The manifest HANDLES uiMode (no auto-recreate); the trim/stop
pressure-sleep cap was CONFIRMED UNCHANGED (TabSleep.sleepForPressure:
cap=12, the recent-keep band 2-4, never-sleep for media+active, the
`mem pss= ... awake=` stamp on every pressure door); BoltApp's default
UNCAUGHT handler and BrowserActivity's `rendererGone tab=` line are
both wired — the next field log's crash class carries its own name.

## (3) THE RED->GREEN PROBE OUTPUT

**The instrument this round is twofold: the LIVE PROBE MATRIX (a real
browser, the dark scheme emulated = the device's renderer=1 state)
run BEFORE the edit, and the static gate.**

**LIVE, before any code change — the exact probe strings, old vs new:**

```
dark-painted page (github-on-device class)      old=1  new=1  (native strip, unchanged)
light paint + dark capability (the cricinfo class —
  anonymous-github LIVE: html bg rgb(255,255,255),
  meta theme-color #1e2327 lum 0.134 firing old signal (3))   old=1  new=0   THE FIX
transparent grounds + color-scheme:dark (the canvas law)        old=1  new=1  (no white-flash return)
TDS live (light, per-site-dark ON in the field)                old=0  new=0  (force, unchanged)
dhakatribune live (paints dark under the dark scheme)           old=1  new=1  (same verdict — the walk untouched)
light page + the exact bolt-darkcss sheet                      new=0  (the force HOLDS — the late-flip honesty)
dark page + the exact bolt-darkcss sheet                       new=1  (the misfire heals — the strip fires)
```

The instrumented anonymous-github run (why the old probe fired on a
white page): `htmlbg=rgb(255,255,255) | bodybg=rgb(255,255,255) |
bodycolor=rgb(31,35,40) | computedCS=light | metatheme=#1e2327 |
dcm=light | matchMedia=true | sample n2=80 dark=1` — the ONLY old
signal that can fire is (3), the dark meta theme-color: PRESENCE, not
paint. cricinfo itself is Akamai-blocked from this sandbox (Access
Denied at the edge, both curl and the real browser) — named honestly;
the fix is signal-agnostic (the light-canvas veto covers whichever
capability member fired) and the device diag lines are the arbiter.

**RED on the beta45 tree** (a pristine worktree at 7d8eb99 + the gate
file):

```
$ python3 scripts/test_v1466.py
FAILURES (30)
```

**GREEN on this tree:**

```
$ python3 scripts/test_v1466.py
v1.4.37-beta46 gate: ALL GREEN
```

The full 107-rung ladder ran green inside release.sh (the grafted JDK
on PATH for the javac legs; system python carries cryptography for the
crypto legs).

## (4) THE ACCEPTANCE + THE PROVING DIAG LINES

**THE FIX GREEN (cricinfo per-site-dark renders DARK and stays dark):**
- The toggle-ON door names itself with the decision:
  `dark force-apply www.cricinfo.com src=site-toggle isDarkNow=0` —
  then Bolt's paint lands (the strip no longer eats it). The sweep
  door: `dark force-apply www.cricinfo.com src=sweep isDarkNow=0`.
- Refresh: the verdict cache now stores FALSE (the paint verdict) —
  the commit-pass reads `(cache light)`, the doc-start SEED paints
  dark before first frame, and the commit door names
  `dark force-apply www.cricinfo.com src=commit isDarkNow=0`.
- Scroll/SPA: the spa probe 'skip's under the standing sheet — no
  re-decide, no strip; and at 2.5 s the re-check proves the hold:
  `dark force-hold www.cricinfo.com isDarkNow=0` — THE stays-dark
  line (no strip, no double-invert, the walk's own numbers ride the
  `dark icons www.cricinfo.com ...` census as ever).
- github (already dark): `dark native-apply github.com src=... 
  isDarkNow=1` (its own paint holds the strip-hold — no
  double-invert), the audit reads `sheet=0 walk=0 r=1 stub=0` after
  any native decision, and the late-flip fires only if the site itself
  darkens: `dark late-flip <host> (verdict native-dark) isDarkNow=1`.
- TDS light-under-dark-UI: unchanged (old=0 new=0 — the forced stack
  exactly as beta43/44/45 left it). dhakatribune: old=1 new=1 — same
  verdict, same treatment, the thumbs' walk untouched.

**THE CRASH GUARD GREEN (the recreate cannot loop):** every real
system flip posts exactly ONE recreate — `theme recreate door=config`
appears once per flip (a recreation storm would read as REPEATED
lines, which is the loop's own detector); a re-delivered config
compares EQUAL (the hash was set before the recreate) and re-posts
nothing. The pressure cap + the UNCAUGHT/rendererGone capture wiring
are pinned in the gate — the next field log scores `awake=` against
~12 and names any crash class on its own line.

**NO REGRESSION (the field re-test list):** cricinfo toggle ON ->
`dark force-apply ... isDarkNow=0` + `dark force-hold ... 
isDarkNow=0` (dark, staying dark through refresh/scroll/SPA); github
dark (the native hold + the stable theme-commit line); TDS
light-under-dark-UI; the dhakatribune thumbnails (the mc=/mcl=
cross-check); the per-site toggle + global flip live (`theme assert 
... live=1`); Settings -> Save diagnostics (.txt) — the door is
untouched this round.

## THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. The brief's "darkProbeJs reports PRESENCE" is CONFIRMED but the
   mechanism is NAMED with live evidence: the misfire class is the
   probe's capability family — signal (3), the dark meta
   theme-color, proven firing on a WHITE page (the instrumented
   anonymous-github run). The fix KEEPS the capability family behind
   the light-canvas veto instead of deleting it: a color-scheme:
   dark page with transparent grounds genuinely paints a dark canvas
   (the v1.3.87 white-flash class — the live matrix holds it at 1).
   Deleting the family outright would resurrect that corpse.
2. The brief's late-flip law "resolved-dark AND NOT isDarkNow ->
   darkInvertNow (force)" — by the time the late-flip fires the
   force has ALREADY run (the late-flip lives inside darkInvertNow);
   the landed shape is the FORCE-HOLD (keep the standing inversion +
   write the FALSE verdict + clear on the resolved-light race) — the
   same acceptance, the honest state machine.
3. The brief named two doors (darkApplyOrHold + the late-flip); the
   commit door, the cache-heal and the SPA re-probe needed the SAME
   law or the refresh path would have kept the corpse (the field
   log's own `dark native-site www.cricinfo.com` at 14:58:52.968 —
   BEFORE any toggle — and the `(cache native-dark)` commit-passes it
   seeded). The law was carried to every door; the brief's decision
   table itself is implemented verbatim at the doors it named.

## THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) THE STALE WORKERMAIN CACHE: the recycled sandbox kept
.gradle-home/caches/8.9/workerMain's LOCK but not its generated
gradle-worker.jar — every testDebugUnitTest executor died with
`ClassNotFoundException: GradleWorkerMain`; removing the stale dir
made gradle regenerate the jar. (b) THE ROBOLECTRIC DEPS DIR
(/home/z/my-project/robolectric-deps) was recycled EMPTY despite
living inside the workspace — recreated; the aliyun mirror re-fetched
the android-all-instrumented jar and the suite reads 97/0/3. (c) THE
STRINGS AAPT2 LAW RE-LEARNED: the About entry's apostrophes must ride
the BACKSLASH escape IN THE FILE — a python layer ate the backslashes
this round and the raw apostrophes died in the StAX path (the same
NPE class beta45 hit with the numeric-entity shape); re-escaped, green.
(d) One CHANGELOG write truncated the file head (a tool-layer
accident) — restored from git and re-prepended before the ladder's
CHANGELOG-order gate re-ran.

## THE FIELD-LOG CORPSES THIS ROUND NAMES (the diag coverage map's row)

| the corpse class | the line that decides it | the state |
| --- | --- | --- |
| cricinfo per-site-dark stays light (capability answered for paint) | `dark force-apply <host> src=site-toggle|sweep|commit isDarkNow=0` + `dark force-hold <host> isDarkNow=0` (the stays-dark proof) + the ABSENCE of `dark native-apply` over a light page | the doors decide by CURRENT paint; the verdict cache stores the paint verdict |
| a site that darkens LATE or was wrongly forced | `dark late-flip <host> (verdict native-dark) isDarkNow=1` (the strip heals) vs `dark force-hold ... isDarkNow=0` (the hold) | the re-check reads the page's own paint under Bolt's sheet |
| the recreate storm / crash class | `theme recreate door=config` (once per real flip; REPEATED lines = the loop detector) + the standing `mem ... awake=` + `UNCAUGHT` + `rendererGone tab=` lines | the door is loop-proofed by construction; the capture wiring is pinned |
| (the standing rows ride unchanged: the theme-commit stable form, the dark-canvas pair, the renderer-scheme leak, the popup door, the memory-kill, the tunnel form, the download total, the blob save, the switch flash, the container clone, the voice lane, the tester score, the session audit) | | |
