#!/usr/bin/env python3
"""test_v1461.py — the v1.4.37-beta41 gate (THE RENDERER-SCHEME LEAK'S
COMPLETION ROUND; versionCode 262 / versionName "1.4.37-beta115").
ONE BUG ONLY (the brain's brief): the TDS dark-on-dark renderer-scheme
leak. The brief's two headline changes were VERIFIED against the live
tree FIRST (the standing review law) and were already landed by the
beta40 round (Tab.applyWebDark's WebViewFeature.ALGORITHMIC_DARKENING
gate + the nightCfgContext base swaps in newSchemeWeb/createContainerWeb/
WebPool.take) — the disagreement is named WITH EVIDENCE in HANDBACK.md
and the pins below keep that law frozen (a regression would be silent).
What this round actually ships — the leak's remaining legs:

  A  THE COMMIT READ (the brief's item 3, the half that was a corpse):
     the beta40 "theme commit" line carried renderer= as an ECHO of the
     armed scheme (the same expression as dark=) — it could NEVER
     disagree with the construction line, so the leak's own detector
     was blind. The REAL renderer answer now rides BrowserActivity's
     page-finish door: the __boltMM probe (the original matchMedia the
     stub saves — the exact expression the lightresidue line reads),
     one line naming host + armed dark + renderer + stub. The build-time
     decision record keeps its own line renamed "theme arm" (what the
     build armed).

  B  THE ALGDARK FIELD (the brief's scheme-line ask): every webview=
     construction line (construct/spare/refill/container/popup) carries
     algdark_supported= — the installed WebView build's own answer to
     the darkening-opt-out question, read off the ONE resolver the gate
     arms (Tab.algDarkeningSupported — one question, one truth).

  C  THE POPUP CHILD (the leak's LAST construction site, found by the
     live-code audit): buildPopupChild was a RAW new WebView(this) on
     the NIGHT-SKINNED activity — a dark Bolt UI forced the popup
     renderer night and light-resolved popup sites painted
     dark-on-dark. The child now rides the identical law: born over
     nightCfgContext(opener's resolved scheme), base swapped to the
     same, the ALGORITHMIC_DARKENING opt-out armed, and
     PopupChildClient's first-nav door re-resolves the TARGET's scheme
     before first paint (a cross-scheme popup swaps + names itself
     webview= door=popup-resolve).

  D  THE SAVE-DIAG DOOR (the brief's own ask): Settings gains "Save
     diagnostics (.txt)" — the log writes to files/shared (the QR
     share's FileProvider path) and leaves through the share sheet as
     text/plain (upload the file instead of clipboard-copying).

  E  THE CONTEXT-LAW PROBE (the in-sandbox RED->GREEN instrument):
     Robolectric SchemeContextTest pins the CONTEXT state the renderer
     reads — a night caller + light-resolved scheme leaves the wrapper
     base at NIGHT_NO (the beta39 raw-swap shape left NIGHT_YES = the
     leak; these probes fail on that shape, pass on this one).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8", errors="replace") as fh:
        return fh.read()


TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
GRADLE = rd("app/build.gradle")
SCHEME_TEST = rd("app/src/test/java/com/bolt/browser/core/SchemeContextTest.java")

print("A. THE COMMIT READ (the renderer's real answer at commit)")
need('"theme commit host=" + thost' in BA
     and "thost" in BA.split("THE COMMIT READ")[1][:2600],
     "the commit line lives at the page-finish door (BrowserActivity), "
     "carries the host")
need("window.__boltMM:window.matchMedia" in BA.split("THE COMMIT READ")[1][:2600],
     "the commit read rides the __boltMM probe (the ORIGINAL matchMedia "
     "the stub saved — the same expression the lightresidue line reads, "
     "NOT an echo of the armed scheme)")
need("resolvedSiteDark(BrowserActivity.this, url)" in BA.split("THE COMMIT READ")[1][:2600],
     "the commit line's dark= is the page's RESOLVED site-dark (the "
     "armed decision), named beside the renderer's own answer")
need('"theme arm host="' in TJ and '" dark=" + (schemeDark ? 1 : 0)' in TJ,
     "the build-time decision record renamed theme arm (was the blind "
     "echo line; the commit name now belongs to the REAL read)")

print("B. THE ALGDARK FIELD (the scheme lines)")
need("public static boolean algDarkeningSupported()" in TJ,
     "the ONE feature resolver: Tab.algDarkeningSupported (the gate's "
     "own question, never-throwing)")
need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:5400],
     "applyWebDark arms its opt-out through the ONE resolver (one " # v1.4.37-beta70 re-point (2026-12-24): the E2 device-leg comment block rides applyWebDark's head before the resolver gate — the window widens; the gate law itself is unchanged
     "question, one truth)")
need('" algdark_supported=" + (algDarkeningSupported() ? 1 : 0)' in TJ,
     "the construct + container webview= lines carry algdark_supported=")
need('" algdark_supported="' in WP
     and "Tab.algDarkeningSupported() ? 1 : 0" in WP,
     "the pool's spare/refill webview= lines carry algdark_supported=")
need('"webview= door=construct scheme="' in TJ
     and '"webview= door=container name="' in TJ
     and '"webview= door=spare scheme="' in WP,
     "the construction-line family survives the round (construct / "
     "container / spare)")

print("C. THE POPUP CHILD (the leak's last construction site)")
need("MutableContextWrapper wctx =" in BA.split("buildPopupChild(WebView opener) {")[1][:1400]
     and "Tab.nightCfgContext(this, popSchemeDark)" in BA,
     "the child is BORN over nightCfgContext(opener's resolved scheme) — "
     "not the raw night activity")
need("wctx.setBaseContext(" in BA.split("buildPopupChild(WebView opener) {")[1][:1400],
     "the child's base swap rides the same law (a 158/159 re-read lands "
     "on the resolved scheme)")
need("setAlgorithmicDarkeningAllowed(w.getSettings(), false)" in BA,
     "the child arms the ALGORITHMIC_DARKENING opt-out (the main path's "
     "own gate — the popup door never had it)")
need('"webview= door=popup scheme="' in BA,
     "the child's construction line joins the webview= family")
need('"webview= door=popup-resolve scheme="' in BA,
     "the first-nav re-resolve door names itself (a cross-scheme popup "
     "swaps BEFORE first paint)")

print("D. THE SAVE-DIAG DOOR")
need('"Save diagnostics (.txt)"' in SI and "ACTION_SEND" in SI,
     "Settings: the one-tap Save-diagnostics row rides the share sheet")
need('FileProvider.getUriForFile(' in SI and '"shared"' in SI,
     "the .txt lands under files/shared through the FileProvider (the "
     "QR share's own path)")
need('"bolt-diag-" + stamp + ".txt"' in SI,
     "the file is timestamped (never overwrites a previous export)")

print("E. THE CONTEXT-LAW PROBE (Robolectric)")
need("class SchemeContextTest" in SCHEME_TEST
     and "nightCaller_lightScheme_bornDay" in SCHEME_TEST,
     "the RED->GREEN instrument exists: a night caller + light-resolved "
     "scheme leaves the wrapper base at NIGHT_NO")
need("poolTake_nightCaller_lightWant_swapsToDay" in SCHEME_TEST,
     "the pool leg exists: a night caller taking a light-wanted spare "
     "lands on NIGHT_NO (the raw-swap shape left NIGHT_YES)")

print("F. THE STANDING LAW (the brief's already-landed half, frozen)")
need("algDarkeningSupported()" in TJ.split("public void applyWebDark")[1][:5400]
     or "WebViewFeature.ALGORITHMIC_DARKENING" in TJ.split("public void applyWebDark")[1][:5400], # v1.4.37-beta70 re-point (2026-12-24): the E2 device-leg comment block rides applyWebDark's head before the resolver gate — the window widens; the gate law itself is unchanged
     "applyWebDark keeps the WEBVIEW feature gate (all device APIs — the "
     "SDK>=33 platform gate never fired on API-29)")
need(TJ.count("setBaseContext(nightCfgContext(") >= 2,
     "newSchemeWeb + createContainerWeb keep the nightCfgContext base "
     "swap (the raw-night swap re-flips the renderer on 158/159)")
need("nightCfgContext(" in WP.split("public static synchronized WebView take")[1][:3000],
     "WebPool.take keeps the nightCfgContext(real, wantNight) swap")

print("G. THE VERSION PINS")
need("versionCode 262" in GRADLE, "versionCode 262")
need('versionName "1.4.37-beta115"' in GRADLE, 'versionName "1.4.37-beta115"')

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta41 gate passes")
