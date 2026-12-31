#!/usr/bin/env python3
"""test_v1465.py — the v1.4.37-beta45 gate (THE THEME-STATE ROUND;
versionCode 257 / versionName "1.4.37-beta110").
ONE COHERENT BUG: theme-state correctness, three precise fixes (none may
regress beta43/44 — renderer tracks the site; dhakatribune thumbs stay
correct).
FIX 1 — follow-system always light (CONFIRMED on the live tree before the
edit): Prefs.isDark() theme==2 compares the stored bit with ==1 while
BrowserActivity.onCreate fed setUiMode the RAW masked value (0x20 night /
0x10 day) — never 1 — so Follow system resolved light for every system
state. THE LAW: setUiMode NORMALIZES at the boundary (0x20/0x10/1/0 all
land as 0/1), the bit re-reads at onResume (before the re-theme hash) and
the manifest-handled uiMode door (onConfigurationChanged) rides the SAME
recreate channel — a live system flip applies without restart. The
RED->GREEN instrument: PrefsFollowSystemTest (Robolectric; the raw-mask
leg fails on the beta44 tree, passes here).
FIX 2 — cricinfo dark reverts (the 12-17 field log's toggle storms): the
site-toggle ON leg (and the web-pref sweep's dark-ON half) called
darkInvertNow UNCONDITIONALLY — the scheme assert they run FIRST had
already let the native-dark site paint its own dark, and the sheet+walk
stacked Bolt's inversion on top = the double-inverted LIGHT page for the
whole 2.5 s window ("dark mode not staying": dark -> light -> dark on
every toggle). THE LAW: darkApplyOrHold probes first — a page already
painting itself dark rides the strip-hold (sheet=0, no walk, verdict
WRITTEN native-dark, named in the diag); an honestly-light page inverts.
The audit read-back moves INSIDE the probe callback (AFTER the strip) so
the audit line becomes the POST-decision proof — sheet=0 walk=0 — and the
audit grows the renderer segment (r=/stub=, the stub-aware matchMedia
readback). The strip-not-clear discipline (beta43) is UNCHANGED — the
zai-class disagreement with the brief's darkClearJs ask, on the record.
FIX 3 — the light-mode "Normal" chip invisible: TabsActivity's Volt chip
branch hardcoded the DARK half (0x24FFFFFF pill + Volt.TEXT_PRIMARY/
SECONDARY = the dark text tokens) so light mode painted white-on-white.
THE LAW: the live tokens — the pill wash flips polarity with the mode,
the labels ride ZenTokens.textPrimary/textSecondary."""

import os
import subprocess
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
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
PF = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
STYLES = rd("app/src/main/res/values/styles.xml")
SMT = rd("app/src/test/java/com/bolt/browser/core/SchemeThemeTest.java")
PFST = rd("app/src/test/java/com/bolt/browser/util/PrefsFollowSystemTest.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. FIX 1 — THE FOLLOW-SYSTEM LAW (the night bit)")
need("cResNight = (ui == 1" in PF
     and "|| ui == android.content.res.Configuration.UI_MODE_NIGHT_YES)" in PF
     and "? 1 : 0;" in PF,
    "setUiMode NORMALIZES at the boundary (the raw 0x20 mask, the raw "
    "0x10 day mask and an already-normalized 1/0 all land as 0/1)")
need("return nm == 1;" in PF,
    "the isDark() follow-system read stays byte-identical (nm == 1)")
res = seg(BA, "protected void onResume()", 9000)
need(res.count("prefs.setUiMode(getResources().getConfiguration().uiMode") >= 1,
    "the night bit re-reads at onResume, before the re-theme hash")
need(res.find("prefs.setUiMode(getResources().getConfiguration().uiMode")
        < res.find("int nowHash = Fx.accent(this)"),
    "the refresh rides BEFORE the themeHash comparison (the recreate "
    "channel applies a flip that landed while backgrounded)")
cfg = seg(BA, "public void onConfigurationChanged", 3400)  # v1.4.37-beta46 re-point (2026-12-17): the crash-guard round's loop-law comments pushed the pinned legs past the old edge — the LAW is unchanged (posted recreate, never mid-dispatch)
need("onConfigurationChanged" in BA
     and "newConfig.uiMode" in cfg
     and "prefs.setUiMode(mask);" in cfg,
    "the manifest-handled uiMode door now exists and refreshes the bit "
    "(the live system flip while foregrounded)")
need("recreate();" in cfg and "ui.post(" in cfg,
    "the live flip rides the recreate channel (posted, never mid-dispatch)")
need("class PrefsFollowSystemTest" in PFST
     and "rawNightMask_readsDark" in PFST
     and "Configuration.UI_MODE_NIGHT_YES" in PFST
     and "rawDayMask_readsLight" in PFST,
    "the RED->GREEN instrument ships (PrefsFollowSystemTest — the raw "
    "mask legs)")

print("B. FIX 2 — THE NATIVE-DARK-AWARE APPLY (the toggle/sweep doors)")
need("protected void darkApplyOrHold(final WebView w, final String host, final String src)" in BA,
    "the shared native-dark-aware apply door exists")
hold = seg(BA, "protected void darkApplyOrHold", 2600)
need(("boolean nativeDark = \"1\".equals(" in hold  # v1.4.37-beta46 re-point (2026-12-17): the door decides by darkIsNowJs now (the presence-vs-paint law); the variable reads nowDark
     or "boolean nowDark = \"1\".equals(" in hold)
     and "MediaHook.darkStripJs()" in hold
     and "darkVerdictCache.put(" in hold,
    "the hold probes first — a page already painting itself dark rides "
    "the strip-hold AND writes the native-dark verdict")
need('"dark native-apply " + host' in hold
     and '" src=" + (src == null ? "" : src)' in hold,
    "the diag names the door (dark native-apply <host> src=...)")
need("else if (siteDarkNow(host)) {" in hold
     and hold.find("darkInvertNow(w, host);") > hold.find("else if (siteDarkNow(host)) {"),
    "an honestly-light page still inverts (the live-state guard at fire "
    "time)")
tog = seg(BA, "dark site-toggle host=", 4000)  # v1.4.37-beta70 re-point (2026-12-24): the door's e2 branch rides before the probe-decide leg — the segment widens; the law itself is unchanged
need('darkApplyOrHold(t.web, th, "site-toggle")' in tog,
    "the site-toggle ON leg rides the probe-decide (the 12-17 log's "
    "toggle-storm door)")
sweep = seg(BA, "protected void sweepWebPrefsAll()", 5200)
need('darkApplyOrHold(t.web, host, "sweep")' in sweep,
    "the web-pref sweep's dark-ON half rides the same law")
flip = seg(BA, "w.evaluateJavascript(MediaHook.darkIsNowJs(), res2 -> {", 22000)  # v1.4.37-beta60 re-point (2026-12-21): the force-pin late-leg guard (beta60) pushed the audit/count lines past the old 10000 seg end — the standing seg-window class; the ordering LAW unchanged  # v1.4.37-beta46 re-point: the force-hold else-branch grew the window past 7400 — the ordering LAW is unchanged  # v1.4.37-beta46 re-point (2026-12-17): the late-flip re-check calls darkIsNowJs now (the presence-vs-paint law) — the ordering law it pins is unchanged
need(flip.find("MediaHook.darkStripJs()") < flip.find("darkAuditJs()")
     and flip.find("darkAuditJs()") < flip.find("darkCountJs()"),
    "the audit read-back rides INSIDE the probe callback AFTER the strip "
    "(the post-decision proof; the census stays pre-strip)")
aud = seg(MH, "public static String darkAuditJs()", 1800)
need("var stub=(typeof window.__boltMM==='function')?1:0;" in aud
     and "var mm=stub?window.__boltMM:window.matchMedia;" in aud
     and "+' r='+r+' stub='+stub;" in aud,
    "the audit grows the renderer segment (r=/stub= — the stub-aware "
    "matchMedia readback, the theme-commit line's own law)")
need("sheet='+(document.getElementById('bolt-darkcss')?1:0)" in aud
     and "walk='+(window.__boltDKrun?1:0)" in aud,
    "the audit keeps sheet=/walk= (the post-strip proof fields)")

print("C. FIX 3 — THE LIVE CHIP TOKENS (the Normal chip inverts)")
chip = seg(TA, "private void styleSegment", 2600)
need("com.bolt.browser.util.Prefs.get(this).isDark()" in chip
     and "? 0x24FFFFFF : 0x24000000" in chip,
    "the active pill wash flips polarity with the mode (14% white on the "
    "dark glass / 14% black on the light paper)")
need("ZenTokens.textPrimary(this)" in chip,
    "the active label rides the live per-skin text token")
need("ZenTokens.textSecondary(this)" in chip,
    "the inactive label rides the live secondary token")
need("Volt.TEXT_PRIMARY" not in chip and "Volt.TEXT_SECONDARY" not in chip,
    "the hardcoded dark text tokens are gone from the chip branch")

print("D. THE FROZEN LAWS (beta41/42/43/44 — no regression)")
need('<style name="Theme.Bolt.WebScheme.Dark" parent="Theme.Bolt">' in STYLES
     and '<item name="android:isLightTheme">false</item>' in seg(
         STYLES, '<style name="Theme.Bolt.WebScheme.Dark"', 400),
    "the scheme-flag overlays survive the round")
need("public static boolean assertScheme(Context real, WebView w," in TJ
     and "protected void assertWebScheme(WebView w, String url, String src)" in BA,
     "the live scheme-assert door survives")
for door in ("site-toggle", "sweep", "docstart", "commit"):
    need('assertWebScheme(t.web, t.url, "%s")' % door in BA
         or 'assertWebScheme(view, url, "%s")' % door in BA,
         "the four assert doors keep the %s leg" % door)
# v1.4.37-beta59 re-point (2026-12-21): the count grew 5->7 (the cached-light branch's settle-strip + the theme-watch probe — the light-settle+watch halves; the LAW unchanged: every dark-resolved branch pulls Bolt's own paint only)
need(BA.count("MediaHook.darkStripJs()") == 9,  # v1.4.37-beta67 re-point (2026-12-23): the count grew 8->9 (the dedup's direct strip + its dedup-strip confirm; the retired settle legs took theirs — the LAW rides)
     "the SEVEN dark-side branches keep the strip (native-site, spa-native, "
     "cache-native, late-flip + the beta45 native-apply hold)")
need(BA.count("MediaHook.darkClearJs()") >= 5,
     "the full clear stays on the light-resolved legs")
vj = BA.find("(verdict native-dark)")
# v1.4.37-beta48 re-point (2026-12-18): the window widens 2600->3300 — the
# beta48 disk layer rides every verdict write (+darkVerdictDiskPut).
fliph = BA[max(0, vj - 3300):vj + 6200] if vj >= 0 else ""
need("darkStripJs()" in fliph and "darkVerdictCache.put(" in fliph,
    "the beta44 late-flip verdict heal survives (strip + the cache write)")
need("boolean liveDark = siteDarkNow(host);" in fliph,
    "the beta44 live-state guard on the heal survives")
need("function inlineBg(el){try{var s=null;" in MH
     and "if(inlineBg(p))return true;" in MH,
    "the beta44 inline-counter vision survives (the dhakatribune thumbs)")
cntjs = seg(MH, "public static String darkCountJs()", 1500)  # v1.4.37-beta47 re-point (2026-12-18): the reader grew the flg/unk tails — the window widens, the mc=/mcl= law it pins is unchanged
need("+' mc='+(o.mc||0)+' mcl='+(o.mcload||0)" in cntjs,
    "the mc=/mcl= census read-back survives")
ds = seg(MH, "public static String darkSchemeJs()", 2600)
need("if(real&&real.matches)return;" in ds
     and ds.find("if(real&&real.matches)return;") < ds.find("window.__boltMM=om;"),
    "the honest stub marker keeps its law (the docstart stub self-disarms)")
need(TJ.count("siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c)") == 2,
    "the beta42 canvas pair keeps both paint sites")
need(TJ.count("setBaseContext(nightCfgContext(") >= 2,
    "the nightCfgContext base swaps keep the beta41 legs")
need('"Save diagnostics (.txt)"' in BA
     or '"Save diagnostics (.txt)"' in rd(
         "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the one-tap Save-diagnostics door survives the round")
need("class SchemeThemeTest" in SMT
     and "assertScheme_liveFlipsTheThemeFlag_idempotent" in SMT,
     "the beta43 Robolectric probe survives the round")
need("window.__boltMM" not in seg(MH, "public static String darkStripJs()", 4200),
    "the strip keeps the beta43 strip-not-clear law (the matchMedia "
    "restore NEVER rides the dark-side hold)")

print("E. THE VERSION PINS")
need("versionCode 257" in GRADLE, "versionCode 257")
need('versionName "1.4.37-beta110"' in GRADLE, 'versionName "1.4.37-beta110"')
need("## [1.4.37-beta45]" in chg85
     and chg85.find("## [1.4.37-beta45]") < chg85.find("## [1.4.37-beta44]"),  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta45 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta45 gate passes")
