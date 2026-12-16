# HANDBACK.md — v1.4.37-beta41 (the brain's review channel)

ONE BUG ONLY (the brief's law): the TDS dark-on-dark renderer-scheme
leak. This file carries the round's fixed sections; the code diff rides
wip/v1437 (commits 1dc84c2 + 2923af8) and the tag.

## (1) VERSION / IDs

- versionName: **1.4.37-beta41** — versionCode: **188**
- Release commit / tag `v1.4.37-beta41`: **2923af8** (the code commit is
  1dc84c2 below it; the handback commit rides above on wip/v1437)
- LIVE on BOTH: SOURCE id **484536331**, RELEASES id **484536489**,
  prerelease=true on both (PATCHed; the pipeline now carries the leg —
  see (5)), APK **2,628,528 B** md5 **aca3af88ed03472f7e6badbec87a693b**,
  byte-matched on the download-backs AND the anonymous live downloads on
  BOTH; cert bcd57eb4…8ae4 (the pinned key, keytool-verified BEFORE
  signing); /latest keeps **v1.4.36** on BOTH (verified after the PATCH).
- Gates: the FULL 132-rung ladder green + Robolectric **84/84** (was
  80/80 + the 4 new probes).

## (2) THE HEADLINE DISAGREEMENT (evidence, the standing review law)

The brief's FIX items 1 and 2 were **verified against the live tree
BEFORE any edit and were ALREADY LANDED — by the beta40 round** (the
brief was written without repo access, against the beta39-era memory):

- Item 1 (applyWebDark's WebViewFeature gate): present at HEAD d607597
  before this round's first edit — Tab.java applyWebDark already read
  `if (WebViewFeature.isFeatureSupported(WebViewFeature.ALGORITHMIC_
  DARKENING)) setAlgorithmicDarkeningAllowed(false); else if (SDK_INT>=29)
  setForceDark(FORCE_DARK_OFF)`. NOT re-shipped; frozen by the new gate.
- Item 2 (nightCfgContext base swaps at newSchemeWeb /
  createContainerWeb / WebPool.take): all three present at HEAD — each
  swapping to `nightCfgContext(caller, resolvedSiteDark)`. NOT
  re-shipped; frozen by the new gate + the new Robolectric probes.

What was ACTUALLY still missing (this round's diff, one bug, four legs):

- **LEG A — the detector was blind**: beta40's "theme commit" line
  carried `renderer=` as an ECHO of the armed schemeDark — the same
  expression as `dark=` — so it could NEVER disagree with the
  construction line; the leak's own acceptance instrument could not
  detect the leak. THE FIX: the REAL renderer answer now rides the
  page-finish door, read through `window.__boltMM` (the ORIGINAL
  matchMedia the darkSchemeJs stub saves — the exact expression the
  lightresidue probe reads), with the stub state on the same line; the
  build-time decision record is renamed `theme arm` (what the build
  armed).
- **LEG B — algdark_supported=** on every `webview=` scheme line
  (construct / spare / refill / container / popup): the installed
  WebView build's own answer to "can the darkening opt-out arm here" —
  read off the ONE resolver the gate itself now uses
  (`Tab.algDarkeningSupported`), so the log's answer IS the gate's
  answer. On the field's API-29 + WebView 158/159 this must read 1.
- **LEG C — the leak's last construction site (not in the brief; found
  by the live audit)**: `buildPopupChild` built the popup child as a
  RAW `new WebView(this)` on the NIGHT-skinned activity — a dark Bolt
  UI forced the popup renderer night and a light-resolved popup site
  painted dark-on-dark (the same corpse class; the beta40 law never
  covered the popup door). THE FIX: the child is born over
  `nightCfgContext(opener's resolved scheme)`, the base swap rides the
  same law, the ALGORITHMIC_DARKENING opt-out arms on it, and
  PopupChildClient's first-nav door re-resolves the TARGET's scheme
  before first paint (a cross-scheme popup swaps + logs
  `webview= door=popup-resolve`).
- **LEG D — the proof instrument (the brief's acceptance ask)**: the
  sandbox has NO emulator (no /dev/kvm — `ls: cannot access
  '/dev/kvm': No such file or directory`) and no device rides it, so
  the on-device matchMedia probe cannot run here. The in-sandbox
  instrument is Robolectric SchemeContextTest — it pins the CONTEXT
  state the renderer reads (uiMode through the MutableContextWrapper
  base): the beta39 shape (raw `setBaseContext(real)`) FAILS it, this
  shape passes. The DEVICE instrument is the new diag lines (see (4)).
- Plus the brief's own QoL ask: **Save diagnostics (.txt)** in Settings
  (writes to files/shared through the FileProvider, leaves via the
  share sheet as text/plain — upload the file instead of pasting).

## (3) THE RED -> GREEN BEHAVIORAL PROBE (verbatim output)

Instrument: `app/src/test/java/com/bolt/browser/core/SchemeContextTest.java`
(4 tests; runs under the app's Robolectric suite, `testDebugUnitTest`).

RED — the SAME probe on the beta39 tree (tag v1.4.37-beta39 = afbb140,
worktree; the only tree edits: the probe file itself + the one-line
`WebPool.spare` visibility patch it needs — behavior unchanged):

```
> Task :app:testDebugUnitTest
SchemeContextTest > nightCaller_lightScheme_bornDay FAILED
SchemeContextTest > poolTake_nightCaller_lightWant_swapsToDay FAILED
> Task :app:testDebugUnitTest FAILED
BUILD FAILED in 1m 48s
<testsuite name="com.bolt.browser.core.SchemeContextTest" tests="4"
  skipped="0" failures="2" errors="0" ...>
<failure message="java.lang.AssertionError: expected:&lt;16&gt; but was:&lt;32&gt;">
```
(16 = UI_MODE_NIGHT_NO, 32 = UI_MODE_NIGHT_YES: the beta39 raw swap
left the wrapper base NIGHT_YES on a NIGHT caller + LIGHT-resolved
scheme — the exact context state the renderer reads. The two
no-regression/probe tests pass on both trees, as they must.)

GREEN — this tree (beta41, HEAD 2923af8):

```
> Task :app:testDebugUnitTest
BUILD SUCCESSFUL
<testsuite name="com.bolt.browser.core.SchemeContextTest" tests="4"
  skipped="0" failures="0" errors="0" time="4.597">
FULL SUITE: tests=84 skipped=0 failures=0 errors=0
```

## (4) THE ACCEPTANCE CRITERIA + THE EXACT DIAG LINES

The brief's behavioral acceptance (RED on the pre-fix build: night app +
resolved-light site => renderer matchMedia dark = true; GREEN: = false)
maps to the field log as follows — install beta41, dark Bolt skin, open
https://thedailystar.net (light-resolved), export the DevLog (Settings ->
Save diagnostics (.txt) — the round's own door):

| the criterion | the exact diag line that decides it | pass looks like |
| --- | --- | --- |
| construction armed light | `webview= door=construct scheme=day renderer=0 algdark_supported=1` | scheme=day renderer=0 |
| the page committed light | `theme arm host=thedailystar.net dark=0 renderer=0` | dark=0 renderer=0 |
| THE renderer answered light (the brief's GREEN) | `theme commit host=thedailystar.net dark=0 renderer=0 stub=0` | **renderer=0** |
| the residue class dead | `lightresidue late=N n=0 first=... cause=clean ... renderer=0 ... stub=0` (sch=0 on the read-back segment) | renderer=0 sch=0 |
| the opt-out really armed | `algdark_supported=1` on every webview= line above | 1 on API-29 + WebView 158/159 |
| NO REGRESSION (per-site-dark / native-dark site still dark) | the same lines on a dark-resolved site | scheme=night renderer=1; `nightCaller_nightScheme_bornNight` pins the context half |
| the popup door (new) | `webview= door=popup scheme=day renderer=0 algdark_supported=1` (+ `door=popup-resolve` only on a cross-scheme hop) | the popup child mirrors the site's scheme |

A construction line that DISAGREES with the commit line names the leak;
`renderer=1` + `dark=0` on a light site is the dark-on-dark corpse
itself. The device leg is the maintainer's run — the sandbox's no-KVM
evidence is in (2) LEG D.

## (5) THE ROUND'S OWN CORPSE (found + fixed live)

The release pipeline published prerelease=**false** on BOTH repos and
/latest flipped onto the beta (checked minutes after publish: both
repos' /latest answered v1.4.37-beta41). Patched to prerelease=true by
hand immediately; /latest fell back to v1.4.36 on both. The prerelease
PATCH leg now rides `publish_release` itself (case "$VER" in *-beta*)
so no future round can repeat it — dated in release.sh.

## (6) VERBATIM FINAL CODE (every changed method)

### Tab.applyWebDark (the brief's item 1 — verified already-landed; this
round's delta: the gate question moved into the ONE resolver so the
log's algdark_supported= IS the gate's answer)

```java
    public void applyWebDark(Context c, WebView w) {
        // v1.3.39 PER-SITE DARK (menu-3 #5): the site's override wins over
        // the global dark-web toggle (siteBool "dark"; unset = global).
        // v1.3.91 — THE CSS ENGINE OWNS WEB DARK, ALWAYS. The native
        // paths are retired: setForceDark is a no-op for apps targeting
        // 33+ (the platform ignores it), and setAlgorithmicDarkeningAllowed
        // — the 33+ path the v1.3.81 era leaned on — is EXACTLY the
        // "inverts images and defining designs" + "double-inverts sites
        // with good dark modes" the v1.3.90 field report describes:
        // Chromium's auto-darkener rewrites colors itself, has NO
        // already-dark detection, and cannot be gated per-page-state. The
        // CSS inversion (MediaHook.darkFallbackCss) gated by the SMART
        // PROBE (darkProbeJs: bg luminance, color-scheme, meta
        // theme-color, theme ATTRIBUTES, text-color test, element
        // sampling) runs on EVERY API level and every theme — one
        // engine, one law: probe first, invert only a LIGHT page, never
        // touch images (the media exclusions + the bg-image scan + the
        // MutationObserver keep photos positive).
        // Both setters are now always OFF so no WebView ever carries a
        // second darkener under ours.
        // v1.4.37-beta40 (P1) — THE WEBVIEW FEATURE GATE (the renderer-
        // scheme leak's half (a)): the old ladder gated the androidx
        // opt-out on Build.VERSION>=33 — a PLATFORM gate — so on the
        // field's API-29 device it NEVER fired, and the else-branch's
        // setForceDark(FORCE_DARK_OFF) is a no-op for this targetSdk-34
        // app: NEITHER opt-out applied and the algorithmic darkener rode
        // under the CSS engine. The honest gate is the WEBVIEW's own
        // feature flag (androidx WebViewFeature.ALGORITHMIC_DARKENING —
        // supported by the INSTALLED WebView, ALL device APIs; an API-29
        // device with WebView 158/159 carries it); the plain setForceDark
        // else-branch stays for WebViews old enough to only know it.
        // v1.4.37-beta41 (P1) — one resolver, one truth: the gate question
        // itself moved into algDarkeningSupported() (the same probe every
        // webview= diag line names as algdark_supported= — the answer the
        // log carries is the answer the gate armed).
        try {
            if (algDarkeningSupported()) {
                androidx.webkit.WebSettingsCompat
                        .setAlgorithmicDarkeningAllowed(w.getSettings(), false);
            } else if (android.os.Build.VERSION.SDK_INT >= 29) {
                w.getSettings().setForceDark(WebSettings.FORCE_DARK_OFF);
            }
        } catch (Throwable ignored) {}
        // v1.4.17 — THE DARK CANVAS (the white-flash report's native leg).
        // The report's proposed cure — setForceDark(FORCE_DARK_ON) plus
        // setAlgorithmicDarkeningAllowed(true) — is the exact pair this
        // method has retired since v1.3.81/v1.3.91, for documented
        // reasons: setForceDark is IGNORED outright for apps targeting
        // API 33+ (Bolt targets 34 — the call is a no-op on every device
        // this build can install on), and the algorithmic darkener has
        // no already-dark detection — it double-darkens sites that ship
        // their own dark mode and inverts images and defining designs
        // (the v1.3.90/v1.3.91 field reports). The white flash it was
        // asked to cure is real, though, and the honest leg is the CANVAS:
        // Fx.webBg follows the APP theme, so a per-site dark override on a
        // light theme (or any dark-web navigation before first paint)
        // opened on a light canvas. While the dark-web engine is on for
        // THIS tab's domain, the unpainted WebView surface is the skin's
        // dark base (Fx.webBgDark); otherwise the theme-aware webBg stands
        // (the v1.3.33 ghosting fix, unchanged). The blank canvas is the
        // ONLY thing this colors — once the page paints, its own colors
        // own the surface.
        try {
            boolean siteDark;
            try {
                // v1.4.36 — the exact-host key (exact-first resolution)
                Prefs p = Prefs.get(c);
                siteDark = p.siteBool(Fx.hostOf(url == null ? "" : url),
                        "dark", p.webDark());
            } catch (Throwable t) {
                siteDark = Prefs.get(c).webDark();
            }
```

### Tab.algDarkeningSupported (NEW — the ONE feature resolver)

```java
    public static boolean algDarkeningSupported() {
        try {
            return androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.ALGORITHMIC_DARKENING);
        } catch (Throwable t) {
            return false;
        }
    }
```

### Tab.newSchemeWeb (the brief's item 2 — verified already-landed; this
round's delta: the construction line gains algdark_supported=)

```java
    public static WebView newSchemeWeb(Context c, boolean night) {
        MutableContextWrapper wctx =
                new MutableContextWrapper(nightCfgContext(c, night));
        WebView w = new com.bolt.browser.ui.BoltWeb(wctx);
        try { wctx.setBaseContext(nightCfgContext(c, night)); } catch (Throwable ignored) {}
        try {
            com.bolt.browser.util.Diag.log(c, "webview= door=construct scheme="
                    + (night ? "night" : "day")
                    + " renderer=" + (night ? 1 : 0)
                    + " algdark_supported=" + (algDarkeningSupported() ? 1 : 0));
        } catch (Throwable ignored) {}
        return w;
```

### Tab.createContainerWeb (same law; delta: algdark_supported=)

```java
    public static WebView createContainerWeb(Context c, int n, boolean night) {
        try {
            String name = "bolt-container-" + n;
            try {
                int files = cloneDefaultCookieDb(c, name);
                if (files > 0) {
                    com.bolt.browser.util.Diag.log(c, "container clone=db files=" + files);
                }
            } catch (Throwable ignored) {}
            MutableContextWrapper wctx =
                    new MutableContextWrapper(nightCfgContext(c, night));
            WebView w = new WebView(wctx);
            androidx.webkit.WebViewCompat.setProfile(w, name);
            try { wctx.setBaseContext(nightCfgContext(c, night)); } catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.Diag.log(c, "webview= door=container name="
                        + name + " scheme=" + (night ? "night" : "day")
                        + " renderer=" + (night ? 1 : 0)
                        + " algdark_supported=" + (algDarkeningSupported() ? 1 : 0));
            } catch (Throwable ignored) {}
            return w;
        } catch (Throwable t) {
            try {
                com.bolt.browser.util.Diag.log(c, "web container create failed cls="
                        + t.getClass().getSimpleName());
            } catch (Throwable ignored) {}
            return null;
        }
```

### WebPool.take (same law; delta: the spare/refill construction lines
gain algdark_supported= — the take body itself unchanged this round)

```java
    public static synchronized WebView take(Context real, boolean wantNight) {
        boolean hit = spare != null && spareNight == wantNight;
        WebView w = hit ? spare : null;
        if (hit) spare = null;
        if (w != null && real != null) {
            try {
                android.content.Context cur = w.getContext();
                if (cur instanceof MutableContextWrapper) {
                    // v1.4.37-beta40 (P1) — THE RAW-SWAP REFUTED ON 158/159:
                    // the base must swap to a context carrying the WANTED
                    // scheme's night bit, NOT the raw caller — a night-
                    // skinned caller swapped in raw re-flipped the renderer
                    // config on WebView 158/159 and the light-resolved
                    // sites' own prefers-color-scheme:dark CSS painted
                    // dark-on-dark (lightresidue sch=1 stub=0, the field's
                    // renderer-scheme leak). The take's scheme-match gate
                    // (beta35) was being ERASED by the swap below it.
                    ((MutableContextWrapper) cur).setBaseContext(
                            com.bolt.browser.core.Tab.nightCfgContext(
                                    real, wantNight));
                }
            } catch (Throwable ignored) {}
        }
        if (real != null && appCtx == null) {
            try { appCtx = real.getApplicationContext(); } catch (Throwable ignored) {}
        }
        // v1.4.37-beta2 (P2) — THE REFILL: every take re-arms the idle
        // refill (the stutter damper never goes empty for long again)
        try { refillSoon(); } catch (Throwable ignored) {}
        // v1.4.37-beta37 (P2) — the take line carries BOTH schemes now
        // (want= the tab's RESOLVED site-dark, spare= the born scheme):
        // the brief's own verify ask — "a light site NEVER takes a
        // NIGHT_YES pool spare" — is readable straight off the next field
        // log (want=light + spare=night answers scheme-miss, never hit;
        // take=hit with want=light means the spare itself was born light).
        try {
            com.bolt.browser.util.Diag.log(appCtx != null ? appCtx : real,
                    "web pool take=" + (hit ? "hit" : (spare != null ? "scheme-miss" : "miss"))
                            + " want=" + (wantNight ? "night" : "light")
                            + " spare=" + (spare != null
                                    ? (spareNight ? "night" : "light") : "-")
                            + " prewarmMs=" + lastPrewarmMs
                            + " refillMs=" + lastRefillMs);
        } catch (Throwable ignored) {}
        return w;
    }
```

### BrowserActivity.buildPopupChild (NEW LAW — the leak's last
construction site; the whole head is this round's diff)

```java
    private WebView buildPopupChild(WebView opener) {
        boolean popSchemeDark = false;
        try {
            popSchemeDark = com.bolt.browser.core.Tab.resolvedSiteDark(this,
                    opener != null ? opener.getUrl() : null);
        } catch (Throwable ignored) {}
        android.content.MutableContextWrapper wctx =
                new android.content.MutableContextWrapper(
                        com.bolt.browser.core.Tab.nightCfgContext(this, popSchemeDark));
        WebView w = new WebView(wctx);
        try { wctx.setBaseContext(
                com.bolt.browser.core.Tab.nightCfgContext(this, popSchemeDark)); }
        catch (Throwable ignored) {}
        try {
            if (com.bolt.browser.core.Tab.algDarkeningSupported()) {
                androidx.webkit.WebSettingsCompat
                        .setAlgorithmicDarkeningAllowed(w.getSettings(), false);
            } else if (android.os.Build.VERSION.SDK_INT >= 29) {
                w.getSettings().setForceDark(WebSettings.FORCE_DARK_OFF);
            }
        } catch (Throwable ignored) {}
        try {
            Diag.log(this, "webview= door=popup scheme="
                    + (popSchemeDark ? "night" : "day")
                    + " renderer=" + (popSchemeDark ? 1 : 0)
                    + " algdark_supported="
                    + (com.bolt.browser.core.Tab.algDarkeningSupported() ? 1 : 0));
        } catch (Throwable ignored) {}
        try {
            WebSettings s = w.getSettings();
            s.setJavaScriptEnabled(true);
            s.setDomStorageEnabled(true);
            s.setSupportZoom(true);
            s.setBuiltInZoomControls(true);
            s.setDisplayZoomControls(false);
            s.setLoadWithOverviewMode(true);
            s.setUseWideViewPort(true);
            s.setSupportMultipleWindows(true);
            s.setJavaScriptCanOpenWindowsAutomatically(false);
            s.setMediaPlaybackRequiresUserGesture(true);
            s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
            // carry the opener's identity: the UA string + the matching
            // client-hints metadata (the identity-agreement law)
            try {
                String ua = opener != null ? opener.getSettings().getUserAgentString() : null;
                if (ua != null && ua.length() > 0) {
                    s.setUserAgentString(ua);
                    try {
                        com.bolt.browser.util.UaIdentity.applyFor(this, s, ua);
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
        try {
            android.webkit.CookieManager cm = android.webkit.CookieManager.getInstance();
            cm.setAcceptCookie(true);
            cm.setAcceptThirdPartyCookies(w, true);
        } catch (Throwable ignored) {}
        // v1.4.37-beta39 (P8) — THE DOWNLOAD POPUP (the field's "download
        // popups blocked with ad popups" corpse, the child's own half): a
        // popup whose target is a FILE fires the child's onDownloadStart —
        // and the child had NO download listener, so the download died
        // silently behind the classified/retired child (the "download
        // popup" class NEVER reached the engine). THE LAW: the child routes
        // its downloads into the browser's OWN download listener (the
        // prewarm-consumed mark + the dl offer line + the ask router —
        // the same door every download rides), the child retires (its job
        // was the one hand-off), and the classification diag names
        // kind=download — the download popup is ALLOWED by design,
        // distinguished from an ad popup the moment the truth arrives.
        try {
            w.setDownloadListener((url, ua, cd, mime, len) -> {
                try {
                    Diag.log(BrowserActivity.this, "popup kind=download");
                } catch (Throwable ignored) {}
                try {
                    downloadListener.onDownloadStart(url, ua, cd, mime, len);
                } catch (Throwable ignored) {}
                try { closePopupChild(); } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
        w.setWebViewClient(new PopupChildClient());
        w.setWebChromeClient(new PopupChildChrome());
        return w;
    }
```

### The diag emitters (this round's new lines, verbatim)

theme arm (Tab.buildWeb, the renamed decision record):

```java
        // v1.4.37-beta41 (P1) — THE ARM LINE (was beta40's "theme
        // commit" echo: its renderer= was the same expression as dark=,
        // so it could never disagree with the construction line — the
        // leak's own detector was blind). The build-time decision keeps
        // its record as "theme arm" (what THIS build armed, the born bit);
        // the REAL renderer read at commit rides BrowserActivity's
        // page-finish door as "theme commit host= dark= renderer= stub=" —
        // the __boltMM probe, the same expression the lightresidue line
        // reads — so a construction line (webview= door=construct scheme=
        // renderer=) that DISAGREES with the commit line finally names the
        // leak (a pooled spare or a base-swap flip between the decision
        // and the landing).
        try {
            com.bolt.browser.util.Diag.log(c, "theme arm host="
                    + com.bolt.browser.util.Fx.hostOf(url == null ? "" : url)
                    + " dark=" + (schemeDark ? 1 : 0)
                    + " renderer=" + (schemeDark ? 1 : 0));
        } catch (Throwable ignored) {}
        // v1.4.37-beta34 (P6) — THE CONTAINER BRANCH: a container tab's
```

theme commit — the REAL renderer read at page-commit
(BrowserActivity.onPageFinished):

```java
            // v1.4.37-beta41 (P1) — THE COMMIT READ (the brief's "renderer=
            // at commit, read via window.__boltMM"): the beta40 build-time
            // "theme commit" line carried renderer= as an ECHO of the armed
            // scheme — it could never disagree with the construction line,
            // so the leak's own detector was blind. The REAL renderer answer
            // rides the page-finish boundary now: the same __boltMM
            // expression the lightresidue probe reads (the stub saves the
            // original matchMedia under __boltMM; the probe reads through
            // it), one line naming the whole stack — host, the armed dark,
            // the renderer's true scheme, the stub state. A construction
            // line (webview= door=construct scheme= renderer=) that
            // DISAGREES with this one names the leak in the next field log;
            // renderer=1 + dark=0 is the dark-on-dark corpse itself.
            try {
                if (url != null && (url.startsWith("https://")
                        || url.startsWith("http://"))) {
                    final String thost = Fx.hostOf(url);
                    final boolean tsd = com.bolt.browser.core.Tab
                            .resolvedSiteDark(BrowserActivity.this, url);
                    view.evaluateJavascript(
                            "(function(){try{"
                                    + "var stub=(typeof window.__boltMM==='function')?1:0;"
                                    + "var mm=stub?window.__boltMM:window.matchMedia;"
                                    + "if(typeof mm!=='function')return '?:?';"
                                    + "var r='0';try{r=mm.call(window,"
                                    + "'(prefers-color-scheme: dark)').matches?'1':'0'}catch(e){}"
                                    + "return r+':'+stub;}catch(e){return '?:?'}})()",
                            v -> {
                                try {
                                    String sv = v == null ? "?:?"
                                            : v.replace("\"", "");
                                    int sc = sv.indexOf(':');
                                    String rr = sc > 0 ? sv.substring(0, sc) : "?";
                                    String st = sc >= 0 && sc + 1 < sv.length()
                                            ? sv.substring(sc + 1) : "?";
                                    com.bolt.browser.util.Diag.log(
                                            getApplicationContext(),
                                            "theme commit host=" + thost
                                                    + " dark=" + (tsd ? 1 : 0)
                                                    + " renderer=" + rr
                                                    + ("?".equals(st) ? "" : " stub=" + st));
                                } catch (Throwable ignored) {}
                            });
                }
            } catch (Throwable ignored) {}
            // WIP 6 P2: the Volt sparkline retires with the same moment
```

the popup first-nav target re-resolve (PopupChildClient):

```java
            if (url.startsWith("about:")) return false;
            // v1.4.37-beta41 (P1) — THE TARGET RE-RESOLVE (the popup's own
            // applyWebDark door): the child was born on the OPENER's scheme
            // (the popup target is unknown at construction); a cross-scheme
            // popup (light opener -> dark site, or the reverse) swaps the
            // wrapper base to the TARGET's resolved scheme BEFORE the load
            // paints — the main path's construction law, applied at the
            // only door that ever sees the target. Quiet by design: the swap
            // and its webview= line fire only on a real scheme hop (the
            // 158/159 re-read lands on the TARGET's scheme, never raw).
            try {
                boolean pcd = com.bolt.browser.core.Tab.resolvedSiteDark(
                        BrowserActivity.this, url);
                android.content.Context pcc = v.getContext();
                if (pcc instanceof android.content.MutableContextWrapper) {
                    android.content.Context pcb =
                            ((android.content.MutableContextWrapper) pcc).getBaseContext();
                    boolean curNight = (pcb.getResources().getConfiguration().uiMode
                            & android.content.res.Configuration.UI_MODE_NIGHT_MASK)
                            == android.content.res.Configuration.UI_MODE_NIGHT_YES;
                    if (curNight != pcd) {
                        ((android.content.MutableContextWrapper) pcc).setBaseContext(
                                com.bolt.browser.core.Tab.nightCfgContext(
                                        BrowserActivity.this, pcd));
                        try {
                            Diag.log(BrowserActivity.this,
                                    "webview= door=popup-resolve scheme="
                                            + (pcd ? "night" : "day")
                                            + " renderer=" + (pcd ? 1 : 0));
                        } catch (Throwable ignored) {}
                    }
                }
            } catch (Throwable ignored) {}
```

Save diagnostics (.txt) (SettingsItemsActivity):

```java
        // v1.4.37-beta41 (the beta41 brief) — SAVE DIAG AS .TXT (the
        // maintainer's one-tap file export): the whole log writes to a
        // timestamped .txt under files/shared (the FileProvider path the
        // QR share already owns) and leaves through the share sheet as
        // text/plain — upload the file as-is instead of
        // clipboard-copying it into chat.
        rows.add(action(R.drawable.ic_info, "Save diagnostics (.txt)",
                "Writes the log to a file and opens the share sheet — upload it as-is",
                () -> {
                    try {
                        String log = com.bolt.browser.util.Diag.tail(this, 20000);
                        java.io.File dir = new java.io.File(getFilesDir(), "shared");
                        //noinspection ResultOfMethodCallIgnored
                        dir.mkdirs();
                        String stamp = new java.text.SimpleDateFormat(
                                "yyyyMMdd-HHmmss", java.util.Locale.US)
                                .format(new java.util.Date());
                        java.io.File f = new java.io.File(dir,
                                "bolt-diag-" + stamp + ".txt");
                        try (java.io.FileOutputStream out =
                                     new java.io.FileOutputStream(f)) {
                            out.write((log.isEmpty()
                                    ? "(no diagnostics recorded)" : log)
                                    .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        }
                        android.net.Uri uri =
                                androidx.core.content.FileProvider.getUriForFile(
                                        this, "com.bolt.browser.fileprovider", f);
                        android.content.Intent it = new android.content.Intent(
                                android.content.Intent.ACTION_SEND);
                        it.setType("text/plain");
                        it.putExtra(android.content.Intent.EXTRA_STREAM, uri);
                        it.putExtra(android.content.Intent.EXTRA_TITLE, f.getName());
                        it.addFlags(android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        startActivity(android.content.Intent.createChooser(
                                it, "Share diagnostics"));
                        Fx.toast(this, f.getName() + " ready to share");
                    } catch (Throwable t) {
                        try { Fx.toast(this, "Save failed"); } catch (Throwable ignored) {}
                    }
                }));
        rows.add(action(R.drawable.ic_fire, "Repair web engine",
```

The round's gates: scripts/test_v1461.py (the beta41 gate — the frozen
law + the four legs), the test_v1460 theme-line re-points, the standing
repin_gates_1461.py sweep (126 files -> 188/1.4.37-beta41).
