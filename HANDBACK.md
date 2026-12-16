# HANDBACK.md — v1.4.37-beta43 (the brain's review channel)

ONE BUG ONLY (the brief's law): dark-mode state doesn't stick / doesn't
apply live — github/cricinfo went dark properly and reverted to light
after seconds; a per-site dark toggle (and the global flip) needed a
manual page refresh. TDS was already correct (the beta41/42 legs — not
regressed, pinned frozen by test_v1463 section G).

## (1) VERSION / IDs

- versionName: **1.4.37-beta43** — versionCode: **190**
- Release tag `v1.4.37-beta43` at commit **e76fa5a** (the round-infra
  commit; the code commit is 5b92d98 below it; this handback commit
  rides above on wip/v1437)
- LIVE on BOTH: SOURCE id **485051038**, RELEASES id **485051363**,
  prerelease=true on BOTH (the pipeline's own PATCH leg — clean ride),
  APK **2,633,332 B** md5 **57df6199450989e782fd76677cd165d4**,
  download-back verified on BOTH + anonymous live download verified on
  BOTH; cert bcd57eb4…8ae4 (the pinned key, keytool-verified BEFORE
  signing); /latest keeps **v1.4.36** on BOTH (verified after publish).
- Gates: the FULL 104-rung ladder green (the beta43 gate test_v1463 is
  rung #104) + Robolectric **93 tests / 0 failures / 3 honest
  Assume-skips** (was 90/0/3 + the 3 new SchemeThemeTest legs, zero
  skips on them).

## (2) THE VERBATIM FINAL CODE (every changed method)

THE SCHEME-FLAG OVERLAYS (res/values/styles.xml — the renderer's own
truth; parent the manifest base so the WebView's own dialogs are
UNCHANGED, the flag is the ONLY delta):

```xml
<style name="Theme.Bolt.WebScheme.Dark" parent="Theme.Bolt">
    <item name="android:isLightTheme">false</item>
</style>
<style name="Theme.Bolt.WebScheme.Light" parent="Theme.Bolt">
    <item name="android:isLightTheme">true</item>
</style>
```

THE THEME LEG (Tab.java — nightCfgContext arms the flag the renderer
actually reads; the uiMode half stays as the honest read-back the
assert door trusts):

```java
    public static Context nightCfgContext(Context base, boolean night) {
        try {
            Configuration cfg = new Configuration(
                    base.getResources().getConfiguration());
            cfg.uiMode = (cfg.uiMode & ~Configuration.UI_MODE_NIGHT_MASK)
                    | (night ? Configuration.UI_MODE_NIGHT_YES
                             : Configuration.UI_MODE_NIGHT_NO);
            Context c = base.createConfigurationContext(cfg);
            try {
                c.setTheme(night
                        ? com.bolt.browser.R.style.Theme_Bolt_WebScheme_Dark
                        : com.bolt.browser.R.style.Theme_Bolt_WebScheme_Light);
            } catch (Throwable ignored) {}
            return c;
        } catch (Throwable t) {
            return base;
        }
    }
```

THE LIVE RE-ASSERT CORE (Tab.java — the brief's item 1: the scheme
TRACKS resolvedSiteDark; the drift is read off the wrapper base's own
uiMode — the same read the beta41 popup-resolve door trusts — and the
base re-swaps, which on WebView 158/159 re-flips the renderer's config;
the diag fires ONLY on a real correction):

```java
    public static boolean assertScheme(Context real, WebView w,
            boolean siteDark, String host, String src) {
        try {
            if (w == null) return false;
            android.content.Context cur = w.getContext();
            if (!(cur instanceof MutableContextWrapper)) return false;
            android.content.Context base =
                    ((MutableContextWrapper) cur).getBaseContext();
            boolean curNight = (base.getResources().getConfiguration().uiMode
                    & Configuration.UI_MODE_NIGHT_MASK)
                    == Configuration.UI_MODE_NIGHT_YES;
            if (curNight == siteDark) return false;
            ((MutableContextWrapper) cur).setBaseContext(
                    nightCfgContext(real, siteDark));
            try {
                com.bolt.browser.util.Diag.log(real, "theme assert host="
                        + host + " dark=" + (siteDark ? 1 : 0)
                        + (src == null || src.isEmpty() ? "" : " src=" + src)
                        + " live=1");
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }
```

THE DOOR (BrowserActivity.java — resolve + assert + the verdict-cache
drop; called at the FOUR doors where drift surfaces):

```java
    protected void assertWebScheme(WebView w, String url, String src) {
        try {
            if (w == null || url == null || !url.startsWith("http")) return;
            String host = Fx.hostOf(url);
            boolean sd = com.bolt.browser.core.Tab
                    .resolvedSiteDark(this, url);
            if (com.bolt.browser.core.Tab.assertScheme(this, w, sd,
                    host == null ? "" : host, src)) {
                dropDarkVerdicts(host);
            }
        } catch (Throwable ignored) {}
    }
```

plus the four call sites (verbatim lines, each with its dated comment
block in place): `assertWebScheme(t.web, t.url, "site-toggle")` in
applySiteDarkNow's family loop (BEFORE darkInvertNow/clear — the
renderer's own flip first); `assertWebScheme(t.web, t.url, "sweep")` in
sweepWebPrefsAll's live-tab loop; `assertWebScheme(view, url,
"docstart")` at armCosmeticDocStart's top (PRE-PAINT); and
`assertWebScheme(view, url, "commit")` at runWebDarkPass's top (the
belt-and-braces — a LIGHT host's doc-start payload builds empty, so
that door never fired for the light direction). `dropDarkVerdicts(host)`
is applySiteDarkNow's own family removal, extracted and shared —
verdicts measured under the OTHER scheme die with the scheme.

THE STRIP-CLEAR SPLIT (the brief's item 2b — the native-site/off clear
decision, verbatim):

```java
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
                                "dark native-site " + host);
                    } else {
                        // v1.4.18 — LIGHT AT COMMIT = INVERT NOW (the
                        // ask-first hold died here; see the method doc)
                        darkInvertNow(view, host);
                    }
```

(the same strip rides the spa-native branch, the cache native-dark
branch, and darkInvertNow's 2.5 s late-flip pull — four call sites
total; the FULL darkClearJs — matchMedia restored — now runs only on
the light-resolved legs: the runWebDarkPass off-clear, applySiteDarkNow's
OFF half, sweepWebPrefsAll's OFF half, and the two post-clear verify
sweeps). `MediaHook.darkStripJs()` is darkClearJs's whole body MINUS
the scheme restore — the sheets (bolt-darkcss/bolt-darkfix/bolt-psfl),
the dead-hand observer kill, every `__bolt*` class, the sticky inline
restores, the run flag — WITHOUT `window.matchMedia=window.__boltMM`
and WITHOUT the `__boltScheme` deletion.

THE HONEST STUB MARKER (MediaHook.darkSchemeJs — the relocation; the
readbacks' stub= field finally means "the compensating stub is
WRAPPED"):

```java
                + "var real=null;try{real=om.call(window,'(prefers-color-scheme: dark)');}catch(e){}"
                + "if(real&&real.matches)return;"
                + "try{window.__boltMM=om;}catch(e){}"
                + "window.matchMedia=function(q){try{"
```

(the `window.__boltMM=om` save moved BELOW the real check — a renderer
that truly reads dark self-disarms with the marker ABSENT: stub=0,
`theme commit ... dark=1 renderer=1 stub=0` is the GREEN line; the
torn-page class renderer=0 stub=1 keeps its old meaning).

## (3) THE RED->GREEN PROBE OUTPUT

**RED — the beta42 tree** (git worktree at tag v1.4.37-beta42, the
gate + probe copied in, shared GRADLE_USER_HOME):

1. The gate (`python3 scripts/test_v1463.py`): **16 legs FAIL** — the
   overlays (2), the theme leg (3), the four assert doors (7), the
   strip-clear split (3 — darkStripJs absent, the four branches still
   on the full clear), the honest stub marker (1), and the version
   pins (2) — exit 1.
2. The probe (Robolectric SchemeThemeTest, the assertScheme legs
   trimmed for compilability): **2 flag legs FAIL** —
   `schemeContext_themeFlagTracksTheScheme` and
   `bornWebView_carriesTheSchemeThemeFlag` both die on
   `assertFalse(lightFlag(Tab.nightCfgContext(app, true)))` — the
   derived context resolves the APP theme on that tree (isLightTheme
   true: the corpse's own state, the exact value the renderer read).
3. The full probe on that tree cannot even compile —
   `error: cannot find symbol ... assertScheme(...)` — the
   method-level RED.

**GREEN — this tree (the release run itself)**: the FULL 104-rung
gate ladder `ALL GREEN` (release.sh output, above, through
`test_v1463.py` — the smoke + suite legs inside the run) + the
Robolectric suite **93 tests / 0 failures / 3 skipped** (the skips are
beta42's CanvasPairTest readback legs' honest Assume — this sandbox's
Robolectric never materializes WebView backgrounds; the three NEW
SchemeThemeTest legs — the scheme-context flag readback, the born
WebView's flag, the live assert + idempotence — all run, all green,
zero skips).

## (4) THE ACCEPTANCE + THE PROVING DIAG LINES

**GREEN (the brief's acceptance, on device):**

- github/cricinfo under per-site dark (or the global engine): the
  site's OWN dark activates and STAYS — no revert after seconds. The
  proving lines (the user's next DevLog export):
  - `theme commit host=github.com dark=1 renderer=1 stub=0` — the
    stable line (was `dark=1 renderer=0 stub=1` → `stub=0` → revert);
    the same for cricinfo. The pair must NOT flip 1->0 over the
    session (the brief's "no 1->0 flip, no revert").
  - `dark native-site github.com` (or `dark commit-pass ... (cache
    native-dark)`) now rides the STRIP — the stub is not restored, and
    with renderer=1 the page never needed it.
- The per-site dark toggle / the global flip applies LIVE — no manual
  refresh. The proving line at the toggle moment:
  `theme assert host=github.com dark=1 src=site-toggle live=1` (the
  toggle ALWAYS fires it — the resolved state changed, the born scheme
  disagreed, the base re-swapped); the global flip fires
  `src=sweep` per live tab.
- A day-born WebView loading a dark host after a toggle (the old
  "refresh needed" corpse's own load): `theme assert host=...
  dark=1 src=docstart live=1` (pre-paint) — or `src=commit` for the
  light direction (a light host's doc-start payload builds empty).

**NO-REGRESSION legs (the brief's own):**

- TDS light-under-dark-UI stays exactly as beta41/42 fixed it: the
  whole frozen stack — `theme commit host=www.thedailystar.net dark=0
  renderer=0 stub=0`, `lightresidue n=0 ... cause=site skin=1`,
  `flash canvas=light page=light door=switch snap=1` (pinned by
  test_v1463 section G + the beta41/42 gates).
- A dark-resolved site keeps its DARK canvas (the beta42 pair law —
  untouched; pinned by the canvas count == 2 leg).
- The dark UI chrome unchanged (the overlays parent the manifest base;
  the flag is the ONLY delta — the WebView's own dialogs render
  exactly as before).
- The algorithmic darkener stays OPTED OUT (the v1.3.91 law survives —
  `if (algDarkeningSupported()) setAlgorithmicDarkeningAllowed(false)`
  untouched; this round only tells the page the truth via the theme
  flag, and by the platform's own contract content that defines its
  own dark styles is never algorithmically darkened).

**THE FIELD RE-TEST LIST (one pass over the next log decides FIXED vs
STILL OPEN):** github + cricinfo under dark (the `theme commit
dark=1 renderer=1 stub=0` stable lines + no revert), ONE per-site dark
toggle watched live (the `theme assert ... src=site-toggle live=1`
line + the site darkening without refresh), the global dark-web flip
(`src=sweep` lines + every live tab applying), TDS under dark UI (the
frozen light stack unchanged), Settings -> Save diagnostics (.txt)
(unchanged, still rides).

**THE DISAGREEMENT, on the record (the brief's "uiMode" framing vs
the mechanism that actually works):** the renderer's
prefers-color-scheme NEVER followed the uiMode night bit — not at
construction, not ever (the smoking gun in the beta42 log: a
NIGHT-BORN construct committing `renderer=0` 0.6 s later). It follows
the THEME's `android:isLightTheme` attribute (the Android docs' own
law; Bolt's own v1.3.81 skin matrix already knew it). The fix rides
the theme flag; the uiMode stays as the honest read-back +
belt-and-braces. The next round's brain must not chase uiMode ghosts.
