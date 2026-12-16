# HANDBACK.md — v1.4.37-beta42 (the brain's review channel)

ONE BUG ONLY (the brief's law): the dark CANVAS / snap-letterbox on
light pages under a dark UI. The beta41 renderer fix is PROVEN LANDED
by the field log itself (TDS: `theme commit host=www.thedailystar.net
dark=0 renderer=0 stub=0`, `lightresidue n=0 ... cause=site skin=1`)
— this round kills the LAST visible half: the backing surface still
followed the SKIN.

## (1) VERSION / IDs

- versionName: **1.4.37-beta42** — versionCode: **189**
- Release tag `v1.4.37-beta42` at commit **bb36e22** (the code commit
  is 2430dbd below it; this handback commit rides above on wip/v1437)
- LIVE on BOTH: SOURCE id **484627067**, RELEASES id **484627299**,
  prerelease=true on BOTH (the pipeline's own PATCH leg — the beta41
  fix, first full ride this round, no hand-patch needed), APK
  **2,629,752 B** md5 **e1ed2493cf39d10b0ae5473bf9b63b36**,
  download-back verified on BOTH + anonymous live download verified on
  BOTH; cert bcd57eb4…8ae4 (the pinned key, keytool-verified BEFORE
  signing); /latest keeps **v1.4.36** on BOTH (verified after publish).
- Gates: the FULL 103-rung ladder green (the beta42 gate test_v1462 is
  rung #103) + Robolectric **90 tests / 0 failures / 3 honest
  Assume-skips** (was 84/84 + the 6 new CanvasPairTest legs).

## (2) THE VERBATIM FINAL CODE (every changed method)

THE PAIR (Fx.java — webBgLight is the brief's item 1; the text pair is
the skeleton's readability leg, the round's first judgment call):

```java
    /**
     * v1.4.37-beta42 — THE LIGHT ARM of the pair. [webBg] follows the APP
     * theme (the skin's own light/dark), so under a DARK Bolt UI it hands
     * a LIGHT-resolved site the skin's DARK canvas — the beta42 field
     * corpse: the page painted light on a dark canvas ("flash canvas=dark
     * page=light"), the black rectangle mid-scroll (the renderer's
     * uncommitted regions showing the canvas) and the dark letterbox under
     * the switch snapshot. THE LAW this method carries: the WebView canvas
     * is the PAGE'S stand-in, not the UI's — the light-resolved arm is the
     * skin's LIGHT value regardless of what the skin itself is showing
     * (mirrors [webBgDark]'s shape exactly: skin-only, theme-blind).
     */
    public static int webBgLight(Context c) {
        switch (com.bolt.browser.util.Prefs.get(c).skin()) {
            case 1: return 0xFFF4F1FD;   // Aura
            case 2: return 0xFFFFFFFF;   // Mono
            case 3: return 0xFFF0E9DB;   // Origins
            case 4: return 0xFFF1EFFE;   // Pulse
            case 5: return 0xFFF6F5F2;   // Zen paper (wip7)
        }
        return 0xFFFAFAFD;              // Classic
    }
```

plus `webTxtLight` / `webTxtDark` (same switch shape: the per-skin
text arms — Aura 0xFF221A3E/0xFFF2EFFF, Mono 0xFF0A0A0A/0xFFFFFFFF,
Origins 0xFF3D3223/0xFFF2E8D6, Pulse 0xFF221B47/0xFFF0EDFF, Zen
0xFF1A1A1C/0xFFF2F1EE, Classic 0xFF1B1B20/0xFFEDEDF2).

Tab.buildWeb's born-canvas (the brief's item 2) AND Tab.applyWebDark's
re-assert (the brief's own principle, "applied everywhere the canvas
is painted" — the re-assert pass carried the SAME expression and would
have re-darkened the canvas at every navigation door; the round's
second judgment call, recorded in the CHANGELOG table):

```java
        try {
            boolean siteDark;
            try {
                Prefs p = Prefs.get(c);
                siteDark = p.siteBool(Fx.hostOf(url == null ? "" : url),
                        "dark", p.webDark());
            } catch (Throwable t) {
                siteDark = Prefs.get(c).webDark();
            }
            w.setBackgroundColor(siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c));
        } catch (Throwable ignored) {}
```

(identical in both Tab.buildWeb and Tab.applyWebDark — the one
expression the gate pins by count == 2).

THE FLASH REPAINT (BrowserActivity — repaintCanvasNow's expect + the
canvas's own arm read):

```java
    protected boolean repaintCanvasNow(Tab t) {
        try {
            if (t == null || t.isHome || t.web == null) return false;
            boolean sd = Tab.resolvedSiteDark(this, t.url == null ? "" : t.url);
            int expect = sd ? Fx.webBgDark(this) : Fx.webBgLight(this);
            android.graphics.drawable.Drawable d = t.web.getBackground();
            if (d instanceof android.graphics.drawable.ColorDrawable
                    && ((android.graphics.drawable.ColorDrawable) d).getColor()
                            != expect) {
                t.applyWebDark(this, t.web);
                return true;
            }
            return false;
        } catch (Throwable ignored) {
            return false;
        }
    }

    private boolean canvasIsDark(View w) {
        try {
            android.graphics.drawable.Drawable d = w == null ? null : w.getBackground();
            if (d instanceof android.graphics.drawable.ColorDrawable) {
                return ((android.graphics.drawable.ColorDrawable) d).getColor()
                        == Fx.webBgDark(this);
            }
        } catch (Throwable ignored) {}
        return false;
    }
```

THE SKELETON (addSwitchSkeleton — the bg pair, the title pair, the
honest diag):

```java
            boolean sd = false;
            {
                try { sd = Tab.resolvedSiteDark(this,
                        t == null ? "" : (t.url == null ? "" : t.url)); }
                catch (Throwable ignored) {}
                boolean skinDark = false;
                try { skinDark = prefs.isDark(); } catch (Throwable ignored) {}
                try {
                    if (sd != skinDark) {
                        boolean wasDark = canvasIsDark(t == null ? null : t.web);
                        boolean rep = repaintCanvasNow(t);
                        com.bolt.browser.util.Diag.log(this, "flash canvas="
                                + (wasDark ? "dark" : "light")
                                + " page=" + (sd ? "dark" : "light")
                                + " door=switch skel=1"
                                + (rep ? " repaint=1" : ""));
                    }
                } catch (Throwable ignored) {}
                sk.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));
            }
            ...
            try {
                tv.setTextColor(sd ? Fx.webTxtDark(this) : Fx.webTxtLight(this));
            } catch (Throwable ignored) {
                tv.setTextColor(Fx.txt(this));
            }
```

THE SNAP-OVERLAY LETTERBOX (addSnapOverlay):

```java
            {
                boolean sd = false;
                try { sd = Tab.resolvedSiteDark(this,
                        snapTab == null ? "" : (snapTab.url == null ? "" : snapTab.url)); }
                catch (Throwable ignored) {}
                boolean skinDark = false;
                try { skinDark = prefs.isDark(); } catch (Throwable ignored) {}
                try {
                    if (sd != skinDark) {
                        boolean wasDark = canvasIsDark(
                                snapTab == null ? null : snapTab.web);
                        boolean rep = repaintCanvasNow(snapTab);
                        com.bolt.browser.util.Diag.log(this, "flash canvas="
                                + (wasDark ? "dark" : "light")
                                + " page=" + (sd ? "dark" : "light")
                                + " door=switch snap=1"
                                + (rep ? " repaint=1" : ""));
                    }
                } catch (Throwable ignored) {}
                ov.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));
            }
```

THE ONE-DOOR FIX (fixEarlyScrollCanvas) needed no code change: its
existing `canvas=` print names the PRE-repaint mismatch (canvas= the
arm it left), which is exactly the honest form; the mismatch itself
now keys on the new expect (via repaintCanvasNow above).

## (3) THE RED->GREEN PROBE OUTPUT

**RED — the beta41 tree** (git worktree at tag v1.4.37-beta41, the
gate + probe copied in, shared GRADLE_USER_HOME):

1. The gate (`python3 scripts/test_v1462.py`): **15 legs FAIL** —
   `Fx.webBgLight exists...`, `the text pair exists...`, `Tab's canvas
   lines paint the PAGE-RESOLVED pair...`, `BOTH canvas paint sites
   ride the pair`, `the theme-aware webBg light arm is RETIRED...`,
   `repaintCanvasNow expects the page-resolved pair`, `canvasIsDark
   exists`, `canvasIsDark compares against the dark arm`, `the
   missing-snap skeleton paints the pair`, `the snap overlay's
   letterbox bars paint the pair`, `the skeleton title rides the
   pair's own text arm`, `the flash lines read the canvas's ACTUAL
   arm`, `both door=switch flash lines print canvas= from the canvas
   itself`, `versionCode 189`, `versionName "1.4.37-beta42"` —
   exit 1.
2. The probe (Robolectric CanvasPairTest): **cannot compile** —
   `error: cannot find symbol` ×4: `method webBgLight(Context)` ×2,
   `method webTxtDark(Context)`, `method webTxtLight(Context)` — the
   method-level RED (the arms do not exist on the beta41 tree).

**GREEN — this tree (the release run itself)**: the full 103-rung gate
ladder `ALL GREEN` (release.sh output, above) + the Robolectric suite
`90 tests / 0 failures / 3 skipped` (the skips are the readback legs'
honest Assume — below).

**THE HONEST ENVIRONMENTAL NOTE (the instrument's limit, verified this
round — the beta41 narrative's "readback" correction):** this
sandbox's Robolectric NEVER materializes WebView backgrounds — a plain
`new WebView(app)` + `setBackgroundColor(0xFFABCDEF)` returns
`getBackground()==null`, on BOTH trees and at BOTH @Config sdk=34 and
sdk=29 (a ShadowView quirk of the local android-all; no test in the
suite ever read a View background before, so it never surfaced — a
plain `View` DOES materialize, the quirk is WebView-specific). The
probe's readback legs (`darkSkin_lightHost_bornLightCanvas`,
`darkSkin_siteDarkOverride_bornDarkCanvas`,
`lightSkin_siteDarkOverride_bornDarkCanvas`) therefore ride
`Assume.assumeTrue(backgroundsMaterialize(...))` — they SKIP here and
run where backgrounds materialize; the DEVICE's flash lines are the
readback's ground truth. (Consequence for the record: the beta41
HANDBACK's "RED expected:<16> but was:<32>" probe rode the CONTEXT
read — unaffected; only background READBACK is dead in this sandbox.)

**The always-on legs that DO run green here**: `pairTable_perSkin`
(the six skins' light/dark arms + webBg==webBgDark under a dark skin —
the corpse's own value shape), `textPair_perSkin`,
`resolver_darkSkin_lightHost_resolvesLight` (the paint's site-dark
input under the exact TDS posture: dark skin, no override => light;
the per-site override => dark).

## (4) THE ACCEPTANCE + THE PROVING DIAG LINES

**GREEN (the brief's acceptance, on device, dark Bolt UI +
thedailystar.net):**

- the visible: the article LIGHT and readable, NO dark canvas behind
  it, NO black rectangle while scrolling/switching, NO dark letterbox
  bars framing the switch snapshot, NO dark skeleton on a missing snap.
- the proving lines (the user's next DevLog export):
  - `flash canvas=light page=light door=switch snap=1` (or the line
    not firing at all) — canvas=light page=light is the GREEN form;
    a `canvas=dark page=light ... repaint=1` would name a stale dark
    canvas that was JUST repainted (the regression detector).
  - beta41's own stack still agreeing light: `theme arm host=...
    dark=0 renderer=0`, `theme commit host=... dark=0 renderer=0
    stub=0`, `lightresidue n=0 ... cause=site skin=1`,
    `webview= door=construct scheme=day renderer=0
    algdark_supported=1` (all four ride unchanged — pinned by
    test_v1462 section F).

**NO-REGRESSION legs (the brief's own):**

- a per-site-dark / native-dark site (e.g. github.com under its
  native dark): still DARK — `scheme=night renderer=1` +
  `theme commit ... renderer=1`; its canvas stays the dark arm
  (pinned by CanvasPairTest's siteDark legs + the light-skin reverse
  leg: a dark-resolved site under a LIGHT skin keeps the dark canvas —
  the v1.4.17 white-flash law, never bleached).
- the dark UI chrome (bars, menus, dialogs, the error/crash pages)
  UNCHANGED — they are chrome, not page stand-ins, and were
  deliberately left on the skin's own colors (the round's scope line:
  the canvas pair touched ONLY surfaces that stand in for a PAGE).

**THE FIELD RE-TEST LIST (one pass over the next log decides FIXED vs
STILL OPEN):** TDS under dark UI (the lines above), one per-site-dark
site (the no-regression leg), one native-dark site (ditto), a cold
restore into a light page (the skeleton leg — the title must be
readable on the light stand-in), a mid-load scroll (the early-scroll
leg — `door=early-scroll repaint=1` may appear ONCE as the stale
beta41-era canvases flush out of the pool; it must not recur on the
second pass), Settings → Save diagnostics (.txt) (unchanged, still
rides).
