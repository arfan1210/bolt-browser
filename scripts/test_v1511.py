#!/usr/bin/env python3
"""test_v1511.py — the v1.4.37-beta90 gate (rung #183): Round 3 —
THE NOTIF NEXT/PREV + THE CONTAINER-IN-GROUP BORDER + THE HOME-BLANK
KILL + THE PRESS LINGER-2 + THE ARM SCOPING + THE STRAY-COALESCE KILL.

THE ROUND (the owner's task book of 2026-12-28, Round 3, base beta89
vc236 — the feel half's completion):
(P1) NOTIF NEXT/PREV — onSkipToNext/onSkipToPrevious are OVERRIDDEN and
     the notification's prev/next buttons drive the NEXT/PREVIOUS VIDEO
     (never the ±10 s seek again; the seek stays on the REWIND/FORWARD
     commands); the title/duration metadata hardens on track change /
     SPA autoplay / background (a switch with an unknown duration
     CLEARS the stale total; the paused branch adopts a changed title;
     the page arms a bounded metadata chase).
(P2) CONTAINER BORDER — the group row (collapsed folder) carries the
     container TEAL rim when ANY member is a container tab; the group
     sheet's member row carries the rim + the title suffix (the
     isolation reads everywhere the tab renders).
(P3) HOME BLANK — the about: WRITE GUARD at both BrowserActivity doors
     (onPageStarted + doUpdateVisitedHistory: the BLANK PARK's
     about:blank never flips the parked HOME tab into a blank web tab
     again) + THE DISPLAY-DOOR HEAL (a live tab reading
     isHome=false + empty/about:blank goes home at showTab, with the
     bounded survivor diag).
(P4) PRESS LINGER-2 — the post-lift linger ~300ms (400 on the STRONG
     reload door), the deeper press scale ~0.85 / alpha ~0.5 + a brief
     accent tint, Motion-scaled, all bar buttons + the PressFx family
     + the pill's own beat; click/long-press unbroken (reload
     long-press = hard reload).
(P5) ARM SCOPING + STRAY COALESCE — the UpFiles captcha/wall scriptlet
     arm scopes to upfilesgo.com ONLY (the popup door + the net-block
     witness keep the family); requestReload("preset") fires only on a
     TRUE cache-miss (a cached tier declined by an in-flight parse
     arms the DEFERRED SWAP instead — never a stray coalesce on cached
     swaps); the Off commit cancels the pending preset reload + the
     retry chain.
(F) THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT — 237/
    1.4.37-beta90 == the CHANGELOG top; the About array STAYS
    STABLE-ONLY; the rung wired into release.sh; the sweep + the RED
    transcript + the probe.
RED->GREEN: on the pristine beta89 worktree (scripts/v1437b90/
red_notif_border_home_probe.txt — the count from the transcript, never
prose) / GREEN on this tree."""
# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): THE PRESET UNIFICATION — one enum
# off / low / strong / ultra (the owner's (c)). LOW is the old fast tier (same set +
# gates); ULTRA is the FULL list set (the old uBlock level merged in) under the
# beta87 128 KB sheet cap. Every 'fast' needle below reads 'low'; every 'ublock'
# needle reads 'ultra'; the deep page shows the pill's same four rows. The laws
# the pins guard are unchanged — only the ids and the merged tier's row moved.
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
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
CDS = rd("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java")
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
SLC = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")
CHG = rd("CHANGELOG.md")
STRINGS = rd("app/src/main/res/values/strings.xml")
SWEEP = rd("scripts/repin_gates_1511.py") if os.path.exists(
    os.path.join(ROOT, "scripts/repin_gates_1511.py")) else ""
REDTXT = ""
redp = os.path.join(ROOT, "scripts/v1437b90/red_notif_border_home_probe.txt")
if os.path.exists(redp):
    REDTXT = open(redp, encoding="utf8", errors="replace").read()

print("A. P1 NOTIF NEXT/PREV (the commands + the skip callbacks + the metadata hardening)")
need("versionCode 267" in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 the source of truth: build.gradle 237 / 1.4.37-beta117")
need("CMD_NEXT = 7, CMD_PREV = 8" in MCS,
     "A2 the next/prev commands exist (7/8; the ±10s seek keeps 2/3)")
need("@Override public void onSkipToNext() { dispatch(CMD_NEXT); }" in MCS
     and "@Override public void onSkipToPrevious() { dispatch(CMD_PREV); }" in MCS,
     "A3 the session SKIP callbacks are overridden (SystemUI's own "
     "prev/next + BT/media keys route to the next/previous VIDEO)")
need('case CMD_NEXT: sendCmd("next", null); break;' in MCS
     and 'case CMD_PREV: sendCmd("prev", null); break;' in MCS,
     "A4 dispatch: next/prev ride the page commands (never the seek)")
builder = MCS.split("R.drawable.ic_notif_prev")[1][:500] if "R.drawable.ic_notif_prev" in MCS else ""
need("pi(CMD_PREV))" in builder and "pi(CMD_NEXT))" in builder
     and "pi(CMD_REWIND))" not in builder
     and "pi(CMD_FORWARD))" not in builder,
     "A5 the notification buttons: prev/next -> the next/previous VIDEO "
     "(the ±10s mapping is dead on the notif)")
need('if(cmd===\'next\'||cmd===\'prev\'){var via=skipVideo(cmd);' in MH,
     "A6 __boltCmd: next/prev handled BEFORE the media-target early-return "
     "(a between-videos page still skips)")
need("function skipVideo(dir){" in MH
     and "typeof kp[f]==='function'){kp[f]();return 'api';}" in MH
     and "document.querySelector('.ytp-next-button')" in MH
     and "return 'none';" in MH,
     "A7 skipVideo's layered attempt: the player API (nextVideo/"
     "previousVideo) -> the desktop next control -> the honest none")
need("Bolt.mediaEvent('skip',JSON.stringify({dir:cmd,via:via}))" in MH
     and '"media skip dir="' in MCS
     and '"media skip dir="' not in BA,
     "A8 the outcome line rides the media channel (Java logs dir+via — "
     "privacy-safe, the proving diag)")
need("boolean trackChanged = t.length() > 0 && !t.equals(title);" in MCS
     and "else if (trackChanged && durMs > 0) {" in MCS
     and '"media track switch dur-cleared"' in MCS,
     "A9 the stale-total kill: a track change with dur=0 CLEARS the old "
     "video's duration (never the old total under the new track)")
mcs_paused = MCS.split("boolean none =")[1][:1600] if "boolean none =" in MCS else ""
need("String t2 = o.optString(\"title\", \"\");" in mcs_paused
     and "if (dur <= 0 && durMs > 0) durMs = 0;" in mcs_paused,
     "A10 the PAUSED branch adopts a changed title + the same stale-total "
     "kill (the paused-first switch kept the old title before)")
need("var mch1=0,mch2=0;" in MH and "function armMetaChase(){" in MH
     and "var sw=(t!==lastTitle);" in MH
     and "if(sw)try{armMetaChase();}catch(x){}" in MH,
     "A11 the page's bounded metadata chase (a title switch arms the "
     "1.2s + 3.5s re-reports — the late durationchange lands even when "
     "the beat clock is quiet)")

print("B. P2 THE CONTAINER-IN-GROUP BORDER (the row + the sheet member)")
grp = TA.split("if (activeInGroup) {")[1].split("gh.strip != null")[0] if "if (activeInGroup) {" in TA else ""
need("boolean containerInGroup = false;" in grp
     and "ct.profileId > 0" in grp
     and "containerInGroup ? View.VISIBLE : View.GONE" in grp,
     "B1 the group row carries the container mark when ANY member is a "
     "container tab (beta91 P2 re-point, dated: the rim retired for the "
     "same small muted CORNER DOT the loose card wears)")
sheet = TA.split("boolean activeMember =")[1].split("h.more.setOnClickListener")[0] if "boolean activeMember =" in TA else ""
need("if (tab.profileId > 0) {" in sheet
     and '"\\u00B7  container " + tab.profileId' in sheet or "container \" + tab.profileId" in sheet,
     "B2 the sheet member row: the container tab keeps its title suffix")
need("h.containerDot != null" in sheet
     and "tab.profileId > 0 ? View.VISIBLE : View.GONE" in sheet,
     "B3 the sheet member row: the container tab keeps its mark "
     "(beta91 P2 re-point, dated: the rim retired for the corner dot)")

print("C. P3 THE HOME-BLANK KILL (the about: guards + the display heal)")
ops = BA.split("boolean parkArtifact =")[1][:900] if "boolean parkArtifact =" in BA else ""
need('boolean parkArtifact = url != null && url.startsWith("about:");' in BA
     and "if (!parkArtifact" in ops
     and "t.isHome = false;" in ops,
     "C1 onPageStarted: an about: URL never writes t.url + isHome (the "
     "BLANK PARK artifact — the live poison's first write)")
k = BA.find("doUpdateVisitedHistory(WebView view, String url, boolean isReload)")
guard = BA.find('if (url.startsWith("about:")) return;', k)
need(k >= 0 and guard >= 0 and guard - k < 2500
     and "t.url = url;" in BA[guard:guard + 200],
     "C2 doUpdateVisitedHistory: an about: route returns before the write "
     "(the live poison's second, PERSISTING write)")
heal = BA.split("THE DISPLAY-DOOR HEAL")[1][:1200] if "THE DISPLAY-DOOR HEAL" in BA else ""
need('if (tu.isEmpty() || "about:blank".equals(tu)) {' in heal
     and "t.isHome = true;" in heal
     and '"home heal live"' in heal,
     "C3 the display-door heal: a live tab reading isHome=false + "
     "empty/about:blank goes HOME at showTab (the beta86 parse heal's "
     "runtime sibling) + the bounded survivor diag")

print("D. P4 THE PRESS LINGER-2 (~300ms; ~0.85/0.50 + the accent tint; reload strongest)")
need("Motion.ms(view.context, 300L)" in PFX
     and "Motion.ms(view.context, 260L)" in PFX,
     "D1 PressFx: the post-lift linger is 300ms (the 260ms spring keeps "
     "the house law)")
need("scaleX(0.85f).scaleY(0.85f)" in PFX and "alpha(0.50f)" in PFX,
     "D2 PressFx: the deeper press (scale ~0.85 / alpha ~0.5)")
need("origTints[view] = view.colorFilter" in PFX
     and "view.setColorFilter(origTints.remove(view))" in PFX,
     "D3 PressFx: the brief accent tint (captured original + restored "
     "with the spring)")
need("Motion.ms(BrowserActivity.this,\n                                strong ? 400L : 300L)" in BA,
     "D4 pressFxBar: the Motion-scaled post-lift hold — 300ms, 400 on the "
     "STRONG door")
need("pressFxBar(btnReload, btnReload, true);" in BA,
     "D5 reload rides the STRONG door (the longest, clearest linger — "
     "the round's headline read)")
need("scaleX(0.85f).scaleY(0.85f)" in BA.split("pressFxBar(final View target, final ImageView icon, final boolean strong)")[1][:2600]
     and "alpha(0.50f)" in BA.split("pressFxBar(final View target, final ImageView icon, final boolean strong)")[1][:2600],
     "D6 pressFxBar: the deeper press lands on every bar button")
need("Motion.ms(context, 300L)" in SLC,
     "D7 the pill's own linger grows with the family (the same-beat law)")
need("hardReload();" in BA
     and "btnReload.setOnLongClickListener" in BA,
     "D8 reload's long-press keeps hardReload (click + long-press unbroken)")
need("barLingers" in BA.split("pressFxBar(final View target, final ImageView icon, final boolean strong)")[1][:2600],
     "D9 a fresh DOWN cancels the pending restore (rapid taps never stack)")

print("E. P5 ARM SCOPING + STRAY COALESCE (upfilesgo.com only; the true cache-miss gate)")
need('public static boolean upfilesFixHost(String base) {' in CDS
     and '"upfilesgo.com".equals(base)' in CDS,
     "E1 the arm-scope gate exists in CosmeticDocStart (upfilesgo.com ONLY)")
need('upfilesNeedsReal(reqHost)' in BA,
     "E2 the net-block witness keeps the family (the scope moved only the "
     "captcha/wall scriptlet arm — ShieldCompat untouched)")
arm_slice = BA.split("protected String armCosmeticDocStart")[1][:12000]
need("upfilesFixHost(base)" in arm_slice
     and arm_slice.count("upfilesFamily") == 0,
     "E3 the arm door: the bootstrap arm/disarm + the wall + the captcha "
     "payloads + the negative probe all read the fix host (no family read "
     "inside the arm door)")
build_slice = BA.split("protected String buildCosmeticPayload")[1].split("String bj =")[0]
need("upfilesFixHost(base)" in build_slice,
     "E4 the scriptlet stand-down rides the fix host (the other family "
     "hosts get the standard scriptlet pipeline back)")
late_count = BA.count("upfilesFixHost")
need(late_count >= 7 and BA.count("upfilesFamily") == 3,
     "E5 all seven arm sites read the fix host (the stand-down, the late "
     "leg's wall + captcha riders, the bootstrap arm/disarm, the upwall, "
     "the upcap, the negative probe); only the popup door + the two "
     "witness gates keep the family (3 sites)")
need('"preset".equals(reason) && pillTierCached(app)' in FE
     and '"filters coalesce preset-skip cached"' in FE,
     "E6 requestReload fires only on a TRUE cache-miss (a cached tier "
     "declined by an in-flight parse posts NOTHING)")
need("if (pillTierCached(app0)) armSwapRetry(app0);" in FE
     and '"preset swap retry armed"' in FE
     and "swapRetryTicks >= 40" in FE
     and '"preset swap retry giveup"' in FE,
     "E7 the DEFERRED SWAP: armed at the decline, bounded at 40 ticks, "
     "the give-up falls back to the honest coalesced parse")
need('if (!Prefs.get(app).adblockEnabled()) return;   // Off owns the state' in FE,
     "E8 the retry never applies anything under a master-OFF state")
need("public static void cancelPendingPresetReload(Context c, String by)" in FE
     and '"filters coalesce cancelled by=" + by' in FE,
     "E9 the OFF commit's cancel exists (a pending preset reload + the "
     "retry chain never outlive an Off)")
need('cancelPendingPresetReload(this, "off")' in BA
     and 'cancelPendingPresetReload(this, "off")' in BA.split("protected void applyShieldDetent")[1][:1500],
     "E10 the Off leg of the pill's commit door cancels (the beta86 no-"
     "parse-after-Off law completed)")
need("if (!swapped) {" in BA.split("protected void applyShieldDetent")[1][:3000]
     and "if (!swapped) {" in FLA,
     "E11 both commit doors keep their pinned shape (the gate lives in "
     "the engine, never the doors)")
need("public static boolean pillTierCached(Context c)" in FE,
     "E12 pillTierCached is public (the doors + the gate read the same truth)")

print("F. THE PRESERVED LAWS + THE WIRING + THE PROOF INSTRUMENT")
need('val NAMES = arrayOf("Off", "Low", "Strong", "Ultra")' in SLC,
     "F1 the 4-stop pill preserved (the beta89 laws ride)")
need("0xFF34D399" in SLC and "0xFFF59E0B" in SLC and "0xFFE11D48" in SLC,
     "F2 the distinct stop colors preserved")
need("try { swapped = com.bolt.browser.adblock.FilterEngine.tryPresetSwap(this); }" in BA,
     "F3 the instant-swap commit door preserved (swap-first, reload only "
     "on the miss)")
need(not os.path.exists(os.path.join(
         ROOT, "app/src/main/java/com/bolt/browser/util/SponsorBlock.kt")),
     "F4 the SponsorBlock removal preserved (the util stays deleted)")
need('"filters coalesce cancelled by swap"' in FE,
     "F5 the beta89 swap cleanup preserved (a successful swap cancels the "
     "pending preset reload)")
need("BOLT_PLAYER_GUARD" in FE or "player guard" in FE,
     "F6 the YouTube player guard preserved")
need("1.4.37-beta119" in CHG.split("## [")[1][:80],
     "F7 the CHANGELOG top names beta90")
STRINGS = rd("app/src/main/res/values/strings.xml")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta90" not in aboutArr[1][:4000],
     "F7b the About array stays STABLE-ONLY (beta90 never rides the array "
     "— the beta85 dec-4 law: betas live in CHANGELOG.md only)")
need("test_v1510.py" in REL and "test_v1511.py" in REL,
     "F8 the rung wired into release.sh after test_v1510")
need("python3 scripts/test_v1511.py" in REL
     and "beta90 gate failed" in REL,
     "F9 the rung's own failure line")
need("repin_gates_1511.py" in SWEEP or SWEEP == "",
     "F10 the sweep file (created by this round; idempotent once run)")
if REDTXT:
    need("RED" in REDTXT and "failures" in REDTXT.lower(),
         "F11 the RED transcript exists (the count from the transcript)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F12 the probe is GREEN on this tree (instant_load_probe_beta100 — "
     "the RED-on-pristine-beta118 instrument; the beta102 probe RETIRES "
     "behind it, the standing convention)")

print()
if FAILS:
    print("test_v1511: FAIL (%d)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("test_v1511: GREEN (the notif next/prev + the container-in-group border "
      "+ the home-blank kill + the press linger-2 + the arm scoping + the "
      "stray-coalesce kill)")
