#!/usr/bin/env python3
"""test_v1464.py — the v1.4.37-beta44 gate (THE DARK-ENGINE POLISH ROUND;
versionCode 252 / versionName "1.4.37-beta105").
ONE COHERENT BUG: dark-engine correctness, two regressions of the
beta43 win (which itself must NOT regress — cricinfo renderer=1 stays
the stable form):
FIX A — cricinfo dark reverts on refresh/scroll: the verdict cache held
"light" for a resolved-dark NATIVE site and the late-flip that pulled
Bolt's inversion never WROTE the healed verdict back — every later
document re-seeded and re-inverted (the refresh flash), and only a
clean SPA re-probe window healed it. THE LAW: the late-flip writes
native-dark into the verdict cache (live-state guarded) + names the
heal in its diag line. The renderer=1 hold and the strip-not-clear
discipline already landed in beta43 (verified against the live tree +
the field log's own stable theme-commit lines — no change this round).
FIX B — dhakatribune homepage thumbnails inverted (article imgs fine):
the sheet pins a counter on inline-style background-image elements
through its ATTRIBUTE selectors — CSS-level, unconditional — but the
walk's counter vision only ever saw the NI/DK classes: an inline tile
nested inside a class-countered card carried a counter no parity code
could see, so the chain computed even while the sheet stacked it odd,
the MC pin never fired, and the lazy img froze its wrong parity (the
load path re-ran the rides only). THE LAW: the walk sees the inline
flavor everywhere it decides parity (inCounter / ancInv / the parityEl
recursion toggle / the reEval load-path recompute), each element
counts ONCE, and the sheet's under-counter MC rule gains the inline
variants so the restore out-specifies the odd-count exemptions.
The RED->GREEN instrument: scripts/parity_probe_beta44.py (run by
section C — 22 legs; the standing beta26 probe stays green too)."""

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
STYLES = rd("app/src/main/res/values/styles.xml")
SMT = rd("app/src/test/java/com/bolt/browser/core/SchemeThemeTest.java")
GRADLE = rd("app/build.gradle")
STRINGS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file


def seg(text, anchor, n):
    i = text.find(anchor)
    return text[i:i + n] if i >= 0 else ""


print("A. FIX A — THE LATE-FLIP VERDICT HEAL (cricinfo stays dark)")
vj = BA.find("(verdict native-dark)")
# v1.4.37-beta48 re-point (2026-12-18): the window widens 2600->3300 — the
# beta48 disk layer rides every verdict write (+darkVerdictDiskPut) and the
# strip sits that much further from the marker now.
flip = BA[max(0, vj - 3300):vj + 6200] if vj >= 0 else ""
need("darkStripJs()" in flip and flip.find("darkStripJs()") < 3300 and vj > 0,
    "the late flip keeps pulling Bolt's own paint (the strip stays the "
    "beta43 law)")
need("darkVerdictCache.put(" in flip
     and "darkCacheKey(host," in flip
     and flip.find("darkVerdictCache.put(") < 3700,
    "the late flip WRITES the healed native-dark verdict (the cache "
    "write inside the flip's own block)")
need("boolean liveDark = siteDarkNow(host);" in flip
     and "if (liveDark) {" in flip,
    "the heal is live-state guarded (an OFF toggle inside the 2.5 s "
    "window never writes the OFF key)")
need(vj > 0,
    "the diag names the healed verdict — dark late-flip host (verdict "
    "native-dark)")

print("B. FIX B — THE INLINE-COUNTER VISION (the thumbnail parity)")
need("function inlineBg(el){try{var s=null;" in MH
     and "s.indexOf('background-image:url(')>=0" in MH
     and "s.indexOf('background-image: url(')>=0" in MH,
    "inlineBg mirrors the sheet's two exact attribute substrings")
need("if(inlineBg(p))return true;" in MH,
    "inCounter sees the inline flavor (the NI pin guard + the MC pin "
    "condition)")
need("else if(inlineBg(p))tb=1;" in MH and "var tb=0;" in MH,
    "ancInv toggles the inline flavor — each element counts ONCE (class "
    "OR inline, never both)")
need("if(inlineBg(el)&&!(el.classList&&el.classList.contains(NI))" in MH
     and "&&!(el.classList&&el.classList.contains(DK)))" in MH,
    "the parityEl recursion toggles an UNCLASSED inline element's "
    "children (a classed element counts once through its class)")
need("cnt.mc++" in MH and "cnt.mcload++" in MH,
    "the MC census rides the walk pin + the load-path recompute")
need("var pv=ancInv(el);" in MH
     and "if(pv===1&&inCounter(el)&&!el.classList.contains(MC))" in MH
     and "else if(pv!==1&&el.classList.contains(MC))" in MH,
    "reEval recomputes the ancestor parity on img load (pin the missing "
    "MC, lift a stale one)")
css = seg(MH, "public static String darkFallbackCss()", 14000)
need('[style*=\\"background-image:url(\\"] .__boltMC,' in css
     and '[style*=\\"background-image: url(\\"] .__boltMC' in css,
    "the sheet's under-counter MC rule gains the inline variants (the "
    "restore out-specifies the odd-count exemptions)")
cntjs = seg(MH, "public static String darkCountJs()", 1500)  # v1.4.37-beta47 re-point (2026-12-18): the reader grew the flg/unk tails — the window widens, the mc=/mcl= law it pins is unchanged
need("+' mc='+(o.mc||0)+' mcl='+(o.mcload||0)" in cntjs,
    "the dark-icons read-back carries mc=/mcl= (the walk's parity pins "
    "and the load-path recomputes)")

print("C. THE PROBES (the RED->GREEN instrument, run for real)")
r = subprocess.run([sys.executable, "scripts/parity_probe_beta44.py"],
                   cwd=ROOT, capture_output=True, text=True)
print("    " + r.stdout.strip().replace("\n", "\n    "))
need(r.returncode == 0, "parity_probe_beta44 runs green on this tree "
     "(RED on the beta43 tree: S2/S3/S4 odd)")
r2 = subprocess.run([sys.executable, "scripts/dark_parity_probe.py"],
                    cwd=ROOT, capture_output=True, text=True)
need(r2.returncode == 0, "the standing beta26 counter-truth probe stays "
     "green (no regression)")

print("D. THE FROZEN LAWS (beta41/42/43 — no regression)")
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
     "the SEVEN dark-side branches keep the strip (native-site, "
     "spa-native, cache-native, late-flip + the beta45 native-apply hold)")  # v1.4.37-beta45 re-point (2026-12-17): the count grew 4->5 (the FIX 2 native-dark-aware apply door — darkApplyOrHold — added the fifth strip; the LAW is unchanged, every dark-resolved branch pulls Bolt's own paint only)
need(BA.count("MediaHook.darkClearJs()") >= 5,
     "the full clear stays on the light-resolved legs")
ds = seg(MH, "public static String darkSchemeJs()", 2600)
need("if(real&&real.matches)return;" in ds
     and ds.find("if(real&&real.matches)return;") < ds.find("window.__boltMM=om;"),
     "the honest stub marker keeps its law (the renderer=1 hold's own "
     "half — the docstart stub self-disarms)")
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

print("E. THE VERSION PINS")
need("versionCode 252" in GRADLE, "versionCode 252")
need('versionName "1.4.37-beta105"' in GRADLE, 'versionName "1.4.37-beta105"')
need("## [1.4.37-beta44]" in chg85
     and chg85.find("## [1.4.37-beta44]") < chg85.find("## [1.4.37-beta43]"),  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta44 entry at [0]")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta44 gate passes")
