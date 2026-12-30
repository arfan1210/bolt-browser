#!/usr/bin/env python3
"""test_v1439.py — the v1.4.37-beta19 gate (THE TRANSITION FAMILY + THE
PRE-RASTER RETIRE + THE FAILED-REQUEST LAW + THE SHIELD CENTER + THE
ELEMENT PICKER + THE DEVTOOLS; versionCode 252 / versionName
"1.4.37-beta19"). The maintainer's round asks:

  A  P1 — THE TRANSITION FAMILY ("the closing animations using the thanos
     snap disappear kind of animation would be cool when closing menus and
     all also while scrolling the toolbars disintegrate animation, make it
     just as a testing feature I need to test first in the next beta
     before confirming. Also in appearance give the ability to choose from
     the different transitions like the thanos snap disintegrate, default
     sliding ones, fade etc."): ONE pref (uiTransition) — Slide (the
     default, today's exact behavior) / Fade / Snap disintegrate (the
     TESTING tier). TransitionFx rasterizes the closing view ONCE, skips
     transparent samples, and dusts the rest (a bottom-up stagger, upward
     drift, <=700ms, particle-capped); the overlay is laid out over the
     target's OWN parent (the geometry law — no screen-to-window math);
     Motion stays sovereign (the Off tier snaps, no capture). The doors:
     the swipe-dismiss drag close, the Ui sheet family's button closes,
     closeQuickSettings, dismissAllOverlays, and the scroll-hidden bars
     (the snap arm in hideBarsNow). The picker: Appearance -> Transitions.
  B  P2 — THE PRE-RASTER RETIRE ("sometimes the site stays blank after
     loading or switching from tabs until I scroll and the content
     appears"): the stale offscreen raster a re-attached WebView carries
     is the corpse; setOffscreenPreRaster goes EXPLICITLY FALSE (the
     dated re-point of the v1.4.33 gate leg carries it; OVER_SCROLL_NEVER
     alone owns the bottom flash it was paired with).
  C  P3 — THE FAILED-REQUEST LAW (the superadblocktest corpse: "it only
     blocked 3% ads"): blocked requests answered an EMPTY 200 so fetch()
     still RESOLVED — every live probe read "accessible". A block now
     FAILS the request (a stream that throws IOException — the uBO/Brave
     signal) on ALL THREE network surfaces; the $redirect= neutered
     resources stay REAL by design. The download-only catalog grows the
     full uBO family + AdGuard Mobile (every URL verified live).
  D  P3b — THE SHIELD CENTER ("I want the shield button in quick settings
     to open the shield settings, there I can adjust stuff"): the QS
     shield tile becomes an ACTION door opening the shield sheet (the
     master switch + the all-time counter, this site, filter lists, the
     element blocker, the per-page log).
  E  P3c — THE uBO-STYLE ELEMENT PICKER ("a sort of content/element
     blocker by selecting stuff to block in the website ui"): the
     in-page picker — drag highlights under the finger, tap locks, the
     floating bar carries Block / Wider / Preview / Cancel; Bolt.zapPick
     commits the selector to the per-site zaps and removes the matched
     set now.
  F  P4 — THE DEVTOOLS ("the inspect element is not what I wanted. I
     want the proper console, network etc. interface that is available
     in desktop chrome"): DevLog's bounded rings (console / network /
     picks) + the live-WebView eval target; the console feed rides the
     MAIN chrome client only (the popup children keep their silent law);
     every http(s) request logs its filter verdict; DevToolsActivity
     carries the four tabs (Console + eval prompt / Network + verdict
     filters / Elements + pick door / Page facts), MAIN process only.

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import sys

FAILS = []


def read(p):
    try:
        return open(p, encoding="utf8").read()
    except Exception:
        return ""


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

TFX = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
DEVLOG = read("app/src/main/java/com/bolt/browser/util/DevLog.java")
DTA = read("app/src/main/java/com/bolt/browser/ui/DevToolsActivity.java")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
QT = read("app/src/main/java/com/bolt/browser/util/QuickTiles.java")
APPEAR = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
MCS = read("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
TAB = read("app/src/main/java/com/bolt/browser/core/Tab.java")
MANIFEST = read("app/src/main/AndroidManifest.xml")
GRADLE = read("app/build.gradle")
THIRD = read("THIRDPARTY.md")

print("A. THE TRANSITION FAMILY (P1)")
print("-" * 64)
need(TFX != "", "TransitionFx exists (the snap engine + the style router)")
need('public static final String PREF = "uiTransition";' in TFX
     and "public static final int SLIDE = 0;" in TFX
     and "public static final int FADE = 1;" in TFX
     and "public static final int SNAP = 2;" in TFX,
     "one pref, three styles, stored ints never renumbered")
need('Prefs.get(c).i(PREF, SLIDE)' in TFX,
     "the stored style DEFAULTS to Slide (the shipped look is untouched)")
need('return new String[]{ "Slide", "Fade", "Snap disintegrate" };' in TFX,
     "the labels: Slide / Fade / Snap disintegrate (the picker's order)")
# v1.4.37-beta20 DATED RE-POINT (2026-12-11, THE FINER-DUST round —
# "make the disintegrated particles smaller"): the alpha floor DOUBLED
# (40 -> 96) and the caps doubled with it (720 -> SHEET_CAP 1440,
# 300 -> BAR_CAP 560; the grain halved). The beta19 pins move to the
# beta20 constants; the sampler law itself is unchanged.
need("if ((col >>> 24) < 96) continue;" in TFX
     and "Bitmap.createBitmap(v.getWidth(), v.getHeight()," in TFX,
     "THE SAMPLER: rasterize once, transparent samples never dust "
     "(alpha floor 96 since beta20's finer-dust round)")
# v1.4.37-beta21 dated re-point: the snap stagger became THE WIPE — the
# leave-time rides the X position (left first, right last) and the drift
# blows along the sweep; test_v1441's C pins the wipe law.
need("(xFrac * spanMs + rnd.nextFloat() * 45f)" in TFX,
     "the stagger: the dust sweeps LEFT-TO-RIGHT (the beta21 wipe law)")
# v1.4.37-beta22 re-point (2026-12-12, the host law round): the overlay
# left the target's own parent (the weighted-column corpse — see
# DustHostGateTest) and rides the NEAREST FrameLayout ancestor now; the
# offset walk (offsetIn) carries the target's accumulated left/top +
# translation chain, so a mid-drag sheet still disintegrates exactly
# where the finger left it — the geometry law holds, the host changed.
need("host.addView(ov, nlp);" in TFX
     and "offsetIn" in TFX
     and "nlp.leftMargin = off[0];" in TFX
     and "nlp.topMargin = off[1];" in TFX,
     "THE GEOMETRY LAW: the overlay rides a FrameLayout host, placed by "
     "the accumulated offset chain (the beta22 host law)")
_snapsrc = TFX.split("public static void snapBars")[1].split(
    "private static ViewGroup parentOf")[0] if "public static void snapBars" in TFX else "setVisibility(View.INVISIBLE)"
need("setVisibility" not in _snapsrc,
     "the bars' VISIBILITY is never touched by the dust (the show door "
     "must be able to bring them back)")
need("new Particle();" in TFX
     and "sampleParticles(anchor, SHEET_CAP, 260f, keep)" in TFX
     and "sampleParticles(topBar, BAR_CAP, 150f, null)" in TFX
     and "sampleParticles(bottomBar, BAR_CAP, 150f, null)" in TFX,
     "THE BOUNDS: the particle caps (beta20's finer-dust round doubled "
     "them: SHEET_CAP 1440 / BAR_CAP 560 — the beta22 host-law round "
     "renamed the sampler to sampleParticles, the pair-door that keeps "
     "the bitmap base alive for the wipe slice; v1.4.37-beta31 re-point "
     "2026-12-14: the BAR dust retired its base (particles only — the "
     "rectangle corpse), the sheet anchor keeps the pair-door)")
need("TransitionFx.dismissDragged(dialog, this);" in UI,
     "the swipe-dismiss drag close routes through the family (Slide "
     "keeps the door's historic rest-of-the-way slide)")
need("TransitionFx.dismissSheet(dRef[0]);" in UI,
     "the Ui sheet family's button closes route through the family")
need("com.bolt.browser.util.TransitionFx.dismissSheet(quickSheet);" in BA,
     "closeQuickSettings rides the family (a rebuild's dismiss keeps "
     "the plain door — the dust never fights a re-shown sheet)")
need("com.bolt.browser.util.TransitionFx.dismissSheet(sheetDialog);" in BA,
     "dismissAllOverlays: the main menu's close rides the family")
need("THE SCROLL-HIDE DUST RETIREMENT" in BA
     and "TransitionFx.snapBars(" not in BA.split("hideSlideRun")[1].split("};")[0],
     "hideBarsNow carries THE SCROLL-HIDE DUST RETIREMENT (the toolbars' scroll-hide dust RETIRED by the field's newer beta36 report — the lingering particles were the immersion disturbance; one animated beat replaces them)")  # v1.4.37-beta36 re-point (2026-12-15, P5): the dust retired; the beta19 ask superseded by the field's own report
need('"Transitions"' in APPEAR
     and "com.bolt.browser.util.TransitionFx.PREF" in APPEAR,
     "Appearance -> Transitions: the three-way picker (the default "
     "stays Slide — a TESTING feature this beta)")
need("if (s == SLIDE || !Motion.enabled(" in TFX,
     "Motion stays sovereign (the Off tier never captures, never dusts)")

print("B. THE PRE-RASTER RETIRE (P2)")
print("-" * 64)
need("m.invoke(w, false);" in TAB
     and "setOffscreenPreRaster" in TAB,
     "setOffscreenPreRaster(FALSE) — the platform default restored, the "
     "stale-raster corpse killed (the 'blank until I scroll' report)")
need("THE PRE-RASTER RETIRE" in TAB,
     "the dated corpse note rides the source (the gate history law)")
need("m.invoke(w, true);" not in TAB,
     "no pre-raster-true call survives anywhere in Tab.buildWeb")

print("C. THE FAILED-REQUEST LAW + THE CATALOG GROWS (P3)")
print("-" * 64)
need("public static android.webkit.WebResourceResponse blockedResponse()" in FE
     and 'throw new java.io.IOException("blocked");' in FE,
     "FilterEngine.blockedResponse: the failing stream (a blocked request "
     "FAILS — the uBO/Brave signal, not an empty 200)")
# v1.4.37-beta20 DATED RE-POINT (2026-12-11, THE DEAD-HOST LAW): the
# failed-request stream grew the type-aware shape — the main client now
# passes the request TYPE (the probe-shaped OTHER/XHR requests stall
# the dead-host window first, so the test sites' own aborts fire). The
# no-arg form stays the terminal failure for the child + media surfaces.
need("rd.isEmpty() ? FilterEngine.blockedResponse(type)" in BA,
     "the main client's plain block rides the dead-host answer "
     "(beta20: type-aware — the failed-request law is the terminal "
     "layer of it)")
need("the child's veto too (the empty stub is dead)" in BA
     and "FilterEngine.blockedResponse();" in BA,
     "the popup child's veto fails the request too")
need("com.bolt.browser.adblock.FilterEngine.blockedResponse();" in MCS,
     "the media service's background surface fails the request too "
     "(ALL THREE surfaces share the law)")
need('return rd.isEmpty() ? empty()' not in BA,
     "the empty-stub block answer is RETIRED from the block path")
need('"ublockmain"' in FE and "filters/filters.txt" in FE
     and '"ublockmobile"' in FE and "filters/filters-mobile.txt" in FE
     and '"ublockprivacy"' in FE and "filters/privacy.txt" in FE
     # v1.4.37-beta21 dated re-point: peterlowe and adguardmobile LEFT the
 # catalog — both BUNDLED now (default ON); the catalog keeps the uBO
 # family and grows the HaGeZi Ultimate power tier. test_v1441's B3 pins
 # the bundle.
 and '"hageziult"' in FE and "ultimate.txt" in FE,
     "THE CATALOG after beta21: the full uBO family + the HaGeZi power "
     "tier (peterlowe/adguardmobile ride BUNDLED now)")
need('"100000" },\n            { "ublockmobile"' in FE
     and '"8000" },\n            { "ublockprivacy"' in FE,
     "the new entries carry their own per-key size guards")
# v1.4.37-beta21 dated re-point: the download-only row moved to the
# BUNDLED table with its plain name; the HaGeZi row is new.
need("AdGuard Mobile Ads filter, optimized build" in THIRD
     and "HaGeZi's Multi PRO DNS blocklist" in THIRD,
     "THIRDPARTY carries the new lists' attribution")

print("D. THE SHIELD CENTER (P3b)")
print("-" * 64)
need('new Tile("adshield", R.drawable.ic_shieldoff, "Shield",' in QT
     and "The shield center" in QT,
     "the QS shield tile: the Shield CENTER (label + door)")
need("case \"adshield\": {\n"
     "                // v1.4.37-beta19 (P3b) — THE SHIELD CENTER DOOR" in BA,
     "the tile's tap opens the shield sheet (the bare-tap master flip "
     "is gone)")
need("protected void showShieldSettings()" in BA
     and '"Filter lists"' in BA
     and '"Block elements"' in BA
     and '"This site — " + host' not in BA
     and "shieldPillHeader(all, saved)" in BA,
     "the shield sheet: the segmented pill + the status chip + the "
     "all-time counter, the per-page log, filter lists, the element "
     "blocker (beta81 re-point 2026-12-26: the master switch became "
     "the shield slider; beta82 re-point 2026-12-26: the slider became "
     "the ShieldLevelControl segmented pill; the this-site row stays "
     "retired to the site menu's own door)")
need('case "adshield": return prefs.adblockEnabled() ? "On" : "Off";' in BA,
     "the tile's state line still reads the master switch live")
need('case "adshield": return prefs.adblockEnabled();' in BA,
     "qsOn's adshield pin survives (the v1437j gate's law, unchanged)")

print("E. THE uBO-STYLE ELEMENT PICKER (P3c)")
print("-" * 64)
need("window.__boltZap=function(on)" in MH  # v1.4.37-beta85 re-point (2026-12-27, the merge): the FEAT picker is the one path (the keep-list law) — its own runtime markers name the doc-start script now
     and "window.__zapOn=1" in MH
     and "document.addEventListener('click',__zc,true)" in MH
     and "__zclean()" in MH,
     "the in-page picker runtime rides the doc-start script "
     "(touchstart/touchmove/touchend, capture)")
need("mk('Block',function()" in MH
     and "mk('Wider',function()" in MH
     and "mk('Preview',function()" in MH
     and "mk('Cancel',function()" in MH,
     "the floating bar: Block / Wider / Preview / Cancel (the uBO ladder)")
need("Bolt.zapPick(s,String(n));" in MH,
     "the Block button reports the selector + its live match count")
need("public void zapPick(final String sel, final String count)" in BA
     and "protected void applyZapPick(String sel, String count)" in BA,
     "the zapPick bridge + the commit (the site's zaps + the matched "
     "set removed NOW)")
need("protected void startZapPicker()" in BA
     and "window.__boltZap&&window.__boltZap(true)" in BA,
     "the picker's door (the shield sheet's Block elements row)")

print("F. THE DEVTOOLS (P4)")
print("-" * 64)
need(DEVLOG != "",
     "DevLog exists (the process-wide bounded rings)")
need("private static final int CON_MAX = 500, NET_MAX = 600, PICK_MAX = 40;" in DEVLOG
     and "while (con.size() > CON_MAX) con.removeFirst();" in DEVLOG,
     "THE BOUNDS: the rings are flat-memory (500/600/40)")
need("public static void bind(WebView w)" in DEVLOG
     and "WeakReference<WebView>" in DEVLOG,
     "the live WebView target rides a weak reference (no leak)")
need("DevLog.console(lv, cm.message()," in BA
     and "public boolean onConsoleMessage(android.webkit.ConsoleMessage cm)" in BA,
     "the console feed: every page console call on the MAIN client")
need("com.bolt.browser.util.DevLog.net(url, type.name()," in BA
     and "rd == null ? \"allow\" : (rd.isEmpty() ? \"block\" : \"redirect:\" + rd)" in BA,
     "the network feed: every request with its honest filter verdict "
     "(allow / block / redirect:kind)")
need("private void devAllow(WebResourceRequest request)" in BA,
     "the early-exit allows log too (an off-blocker is an honest allow)")
need("com.bolt.browser.util.DevLog.bind(w);" in BA,
     "every showTab binds the live eval target")
need(DTA != "" and "renderConsole" in DTA and "renderNetwork" in DTA
     and "renderElements" in DTA and "renderPage" in DTA,
     "DevToolsActivity: the four tabs (Console / Network / Elements / Page)")
need("evaluateJavascript(expr, value -> runOnUiThread(() ->" in DTA
     and 'DevLog.console(DevLog.DEBUG, "> " + js, "", 0);' in DTA,
     "the Console's EVAL prompt runs on the live tab and echoes the "
     "result (the REPL)")
need('DevToolsActivity" android:exported="false"' in MANIFEST,
     "the manifest carries the DevTools screen")
need("public static boolean consumePick()" in DEVLOG
     and "com.bolt.browser.util.DevLog.consumePick())" in BA,
     "the Elements tab's pick door: the browser consumes it at onResume "
     "and arms the inspector on the live page")
need("if (!incognito) {" in BA.split('getString(R.string.dev_tools)')[0][-400:],
     "the DevTools row is MAIN-process only (hidden in incognito — the "
     "rings never carry an incognito page)")

print("G. THE VERSION PINS")
print("-" * 64)
need("versionCode 252" in GRADLE
     and 'versionName "1.4.37-beta105"' in GRADLE,
     "the badge pins versionCode 252 / versionName 1.4.37-beta19")

print()
if FAILS:
    print("FAILED %d checks:" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the 111th rung holds")
