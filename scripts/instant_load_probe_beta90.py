#!/usr/bin/env python3
"""instant_load_probe_beta90.py — v1.4.37-beta90 Round 3 (THE NOTIF
NEXT/PREV + THE CONTAINER-IN-GROUP BORDER + THE HOME-BLANK KILL + THE
PRESS LINGER-2 + THE ARM SCOPING + THE STRAY-COALESCE KILL)'s
RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta89 tree (the head c61e0a47's
code tree: version pins read 236/1.4.37-beta89, the notif prev/next
buttons still map to the ±10 s seek and the session skip callbacks are
still unoverridden, a track change with dur=0 keeps the PREVIOUS
video's total on the shade, the group row + the sheet member row carry
no container indicator, the BLANK PARK's about:blank page-start still
writes url+isHome onto the parked HOME tab through both BrowserActivity
doors, the post-lift press linger still holds 170ms at scale
0.90/0.60 with no accent tint, the UpFiles captcha/wall arm still
rides the five-host family, and a cached tier declined by an in-flight
parse still posts a 600 ms coalesce that re-parses it) / GREEN on this
tree.

The round (the owner's task book of 2026-12-28, Round 3):
(P1) NOTIF NEXT/PREV — override onSkipToNext/onSkipToPrevious; the
     notif buttons drive the NEXT/PREVIOUS video; the metadata
     hardens on track change/SPA autoplay/background.
(P2) CONTAINER BORDER — the group row renders the container indicator.
(P3) HOME BLANK — home tabs restore shortcuts/wallpaper (the live
     poison dead; a display-door heal saves any survivor).
(P4) PRESS LINGER-2 — ~300ms post-lift (400 on reload), scale ~0.85 /
     alpha ~0.5 + the accent tint, all bar buttons, Motion-scaled.
(P5) ARM SCOPING + STRAY COALESCE — the UpFiles arm on upfilesgo.com
     ONLY; requestReload only on a true cache-miss."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
CDS = rd("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java")
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
GRADLE = rd("app/build.gradle")

print("A. the version + the wiring")
need("versionCode 237" in GRADLE
     and 'versionName "1.4.37-beta90"' in GRADLE,
     "A1 build.gradle 237 / 1.4.37-beta90")

print("B. P1 THE NOTIF NEXT/PREV + THE METADATA HARDENING")
need("CMD_NEXT = 7, CMD_PREV = 8" in MCS,
     "B1 the next/prev commands (the notif's ±10 s mapping dies)")
need("@Override public void onSkipToNext() { dispatch(CMD_NEXT); }" in MCS
     and "@Override public void onSkipToPrevious() { dispatch(CMD_PREV); }" in MCS,
     "B2 the session skip callbacks overridden (SystemUI + BT keys)")
builder = MCS.split("R.drawable.ic_notif_prev")[1][:500] if "R.drawable.ic_notif_prev" in MCS else ""
need("pi(CMD_PREV))" in builder and "pi(CMD_NEXT))" in builder
     and "pi(CMD_REWIND))" not in builder
     and "pi(CMD_FORWARD))" not in builder,
     "B3 the notif prev/next buttons -> the next/previous VIDEO")
need('case CMD_NEXT: sendCmd("next", null); break;' in MCS
     and 'case CMD_PREV: sendCmd("prev", null); break;' in MCS,
     "B4 the dispatch legs")
need("if(cmd==='next'||cmd==='prev'){var via=skipVideo(cmd);" in MH,
     "B5 __boltCmd: next/prev never need a live media element")
need("function skipVideo(dir){" in MH
     and "typeof kp[f]==='function'){kp[f]();return 'api';}" in MH
     and "document.querySelector('.ytp-next-button')" in MH,
     "B6 the layered skip (player API -> desktop next control -> none)")
need("Bolt.mediaEvent('skip',JSON.stringify({dir:cmd,via:via}))" in MH
     and '"media skip dir="' in MCS,
     "B7 the outcome line (dir + via — the proving diag, privacy-safe)")
need("boolean trackChanged = t.length() > 0 && !t.equals(title);" in MCS
     and "else if (trackChanged && durMs > 0) {" in MCS
     and '"media track switch dur-cleared"' in MCS,
     "B8 the stale-total kill on a track change")
mcs_paused = MCS.split("boolean none =")[1][:1600] if "boolean none =" in MCS else ""
need("String t2 = o.optString(\"title\", \"\");" in mcs_paused
     and "if (dur <= 0 && durMs > 0) durMs = 0;" in mcs_paused,
     "B9 the paused branch adopts the changed title + the same kill")
need("var mch1=0,mch2=0;" in MH
     and "function armMetaChase(){" in MH
     and "var sw=(t!==lastTitle);" in MH
     and "if(sw)try{armMetaChase();}catch(x){}" in MH,
     "B10 the page's bounded metadata chase (1.2 s + 3.5 s)")

print("C. P2 THE CONTAINER-IN-GROUP BORDER")
grp = TA.split("if (activeInGroup) {")[1].split("gh.strip != null")[0] if "if (activeInGroup) {" in TA else ""
need("boolean containerInGroup = false;" in grp
     and "ct.profileId > 0" in grp
     and "gr.setStroke(rimPx, 0xFF00897B);" in grp,
     "C1 the group row carries the container teal rim (any member)")
sheet = TA.split("boolean activeMember =")[1].split("h.more.setOnClickListener")[0] if "boolean activeMember =" in TA else ""
need("if (tab.profileId > 0) {" in sheet
     and "container \" + tab.profileId" in sheet
     and "g.setStroke(rimPx, 0xFF00897B);" in sheet,
     "C2 the sheet member row: rim + the title suffix")

print("D. P3 THE HOME-BLANK KILL")
ops = BA.split("boolean parkArtifact =")[1][:900] if "boolean parkArtifact =" in BA else ""
need('boolean parkArtifact = url != null && url.startsWith("about:");' in BA
     and "if (!parkArtifact" in ops and "t.isHome = false;" in ops,
     "D1 onPageStarted: the about: park artifact never writes the tab")
need('if (url.startsWith("about:")) return;' in BA,
     "D2 doUpdateVisitedHistory: the about: route returns before the write")
heal = BA.split("THE DISPLAY-DOOR HEAL")[1][:1200] if "THE DISPLAY-DOOR HEAL" in BA else ""
need('if (tu.isEmpty() || "about:blank".equals(tu)) {' in heal
     and "t.isHome = true;" in heal and '"home heal live"' in heal,
     "D3 the display-door heal + the survivor diag")

print("E. P4 THE PRESS LINGER-2")
need("Motion.ms(view.context, 300L)" in PFX
     and "Motion.ms(view.context, 260L)" in PFX,
     "E1 PressFx: the 300 ms hold + the 260 ms house spring")
need("scaleX(0.85f).scaleY(0.85f)" in PFX and "alpha(0.50f)" in PFX,
     "E2 PressFx: the deeper press 0.85/0.50")
need("origTints[view] = view.colorFilter" in PFX
     and "view.setColorFilter(origTints.remove(view))" in PFX,
     "E3 PressFx: the accent tint's capture + restore")
need("Motion.ms(BrowserActivity.this,\n                                strong ? 400L : 300L)" in BA,
     "E4 pressFxBar: 300 ms / 400 ms (the strong door)")
need("pressFxBar(btnReload, btnReload, true);" in BA,
     "E5 reload rides the strong door")
barbody = BA.split("pressFxBar(final View target, final ImageView icon, final boolean strong)")[1][:2600] if "pressFxBar(final View target, final ImageView icon, final boolean strong)" in BA else ""
need("scaleX(0.85f).scaleY(0.85f)" in barbody and "alpha(0.50f)" in barbody
     and "barLingers" in barbody,
     "E6 the bar's deeper press + the pending-restore cancel")
need("Motion.ms(context, 300L)" in SLC,
     "E7 the pill's linger grows with the family (the same-beat law)")
need("hardReload();" in BA,
     "E8 reload's long-press keeps hardReload")

print("F. P5 THE ARM SCOPING + THE STRAY-COALESCE KILL")
need('public static boolean upfilesFixHost(String base) {' in CDS
     and '"upfilesgo.com".equals(base)' in CDS,
     "F1 the arm-scope gate (upfilesgo.com ONLY)")
need(BA.count("upfilesFixHost") >= 7 and BA.count("upfilesFamily") == 3,
     "F2 the seven arm sites read the fix host; the popup door + the two "
     "witness gates keep the family")
arm_slice = BA.split("protected String armCosmeticDocStart")[1][:12000]
need("upfilesFixHost(base)" in arm_slice
     and arm_slice.count("upfilesFamily") == 0,
     "F3 the arm door carries no family read")
need('"preset".equals(reason) && pillTierCached(app)' in FE
     and '"filters coalesce preset-skip cached"' in FE,
     "F4 requestReload's true cache-miss gate")
need("if (pillTierCached(app0)) armSwapRetry(app0);" in FE
     and '"preset swap retry armed"' in FE
     and "swapRetryTicks >= 40" in FE
     and '"preset swap retry giveup"' in FE,
     "F5 the deferred swap (arm at the decline, bound, the honest give-up)")
need('if (!Prefs.get(app).adblockEnabled()) return;   // Off owns the state' in FE,
     "F6 the retry never applies under a master-OFF")
need("public static void cancelPendingPresetReload(Context c, String by)" in FE
     and '"filters coalesce cancelled by=" + by' in FE,
     "F7 the Off commit's cancel")
need('cancelPendingPresetReload(this, "off")' in BA,
     "F8 the Off leg cancels (no parse follows an Off — completed)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("instant_load_probe_beta90: GREEN (the notif next/prev + the container-in-group border + the home-blank kill + the press linger-2 + the arm scoping + the stray-coalesce kill)")
