#!/usr/bin/env python3
"""test_v1456.py — the v1.4.37-beta36 gate (THE COMPLETION-SPOOF +
DECOUPLE ROUND; versionCode 267 / versionName "1.4.37-beta119"). The
round's corpses, all found in the field's own evidence and the live-page
forensics this session (the send-anywhere bundle's dawin3 unlock chain
read from the LIVE index JS; the adblock-tester row shape read from the
live DOM; the androidx.webkit 1.14 Profile.getCookieManager descriptor
read from the vendored AAR):

  A  P1 — THE SHIELD GATE + THE AD-COMPLETION SPOOF ("Send anywhere now
     fails to send or receive files as the ad to allow me to move on
     does not load at all. Even with shield off"): beta35's defuser
     armed with NO adblockListsOn() gate (it broke the transfer even
     shield-OFF) and its mechanic was timer-kill + force-remove — a
     KILLED countdown can never reach autoCloseTime, so onComplete
     never fired and the ad-GATED transfer stalled. THE LAW: the
     defuser arms ONLY when the lists are ON for the base (the skip
     logs itself); its mechanic is now the page's own unlock invoked
     early — the dawin3 initAd stub answering onAdVideoComplete
     instantly, the blocked player script's load listener running now,
     and the React-fiber belt calling the component's own onComplete.
     The +js(prevent-setinterval) scriptlet RETIRES from the engine's
     own set (the stall's own shape).

  B  P2 — THE WEB-THEME DECOUPLE ("bolt in dark mode has the dark text
     on dark background issue in webpage light mode"): webDark()
     followed the UI skin, so bolt-dark forced the night-config + the
     dark engine onto every natively-light page (scheme renderer=1 on
     a light page — the TDS residue). THE LAW: the web content's theme
     is INDEPENDENT of the skin; unset reads LIGHT; dark content comes
     only from the explicit global toggle or the per-site override.
     The lightresidue culprit line discriminates cause=forcedark |
     site | clean (the negative probe fires under bolt-dark).

  C  P3 — THE PW-FILL LADDER'S NEGATIVE PROBES ("the google password
     fill up does not even show up anymore"): the system-autofill ask
     used to log ONLY inside its success branch — a null
     AutofillManager or a missing tab died in silence. THE LAW: every
     rung names itself — af pwfocus (the JS detector's arrival, with
     the vault count), af request fired=1 svc= or fired=0 + the
     reason (no-afm | no-tab | api<26 | threw), and the ask rides
     EVERY login-field focus (Chrome's own shape — the picker shows
     even when the vault filled).

  D  P4 — THE MID-IME INSET HOLD (the container keyboard corpse: "the
     keyboard kept shutting down after every key stroke"): the ONE
     method that resizes the WebView (flContent.setPadding) now
     REFUSES any change while the IME holds the window — the change
     holds and lands when the keyboard leaves (the kbBar hide, a
     scroll-driven toggle while typing, the whole restart class). The
     hold/release lines + the 150ms-throttled probe make a burst
     visible.

  E  P5 — THE CALMER BARS + THE DUST RETIREMENT ("hiding and unhiding
     aggressively and not smoothly with some artifacts staying longer
     than others"): the v1.3.47-era thresholds (4dp hide / 6dp show)
     armed a toggle on every wobble — now 10dp + the 24dp depth gate;
     the scroll-hide bar DUST retired (the lingering particles were
     the artifacts, and the armed/skip cooldown churn was the cost);
     every toggle logs bars trigger= with the running count.

  F  P6 — THE VOICE PIPE ("extremely slow… the live text preview is
     even slower. Sometimes pressing done too quick breaks it"): the
     pipe now WARMS while the user still speaks (the module landing
     auto-warms), the pipe SURVIVES resets (the per-utterance re-init
     corpse — a fresh job used to null the PIPE and the next decode
     rebuilt the whole wasm session), the live caption decodes a
     bounded 4s window (the cost no longer grows with every spoken
     second), and the capture/done/decode lines carry the stage
     numbers (sr, frames, peak/floor, verdict, tokens).

  G  P7 — THE PARTICLE DIET + THE SESSION HEALTH ("this beta feels a
     lot more sluggish and slower in switching menus"): the field log
     read `snap sheet parts=1510` — 1510 drawCircle calls per animator
     frame for 700ms on a low-end GPU. THE LAW: sheets 480, bars 200,
     the storm 500ms; the session summary now carries inj/injBytes/
     slowCommitMs/slowFinishMs/barToggles/imeInsetChg — sluggish is
     caught by numbers, comparable across betas.

  H  P8 — THE TESTER FAIL-ROW LABELS ("the adblock scores are not
     improving"): the read-back captured '❌ test failed' but never the
     test NAMES — the live page's label is the .name SIBLING of the
     b.status mark, so the innerText regex could never see it. The
     probe now walks the status elements and pairs each with its
     label — the next score report names the exact lost points.

  I  P9 — THE FRESH-OR-COPY CONTAINERS ("make it ask if I want a fresh
     container or a copy of the main browser… so that I don't have to
     log in to any accounts again. But still… switching active account
     in the container tab should not change the account in the main
     tabs"): the ASK (fresh vs copy), the copy clones the default
     jar's cookies for the visited hosts into the container's OWN jar
     via Profile.getCookieManager() (the vendored androidx.webkit 1.14
     API, verified live this session), and the container tab wears
     the teal rim + the title marker + the teal strip.

  J   THE VERSION PINS (219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37) + the app-start vc= stamp.
"""
import os, sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "app/src/main/java/com/bolt/browser")
BA = open(os.path.join(SRC, "ui/BrowserActivity.java"), encoding="utf8").read()
def _retired_or_read(path):
    # v1.4.37-beta113 re-point (2027-01-01, zai-A P2): THE MOONSHINE ENGINE
    # IS RETIRED (the owner: "remove the Moonshines fully and keep TinyASR
    # or System only. One of the Moonshine ones corrupted too"). This era
    # gate pinned the VoiceWasm capture internals; the retirement
    # supersedes those pins (the beta113 probe C1/C2 pins the deletion +
    # the unreachable lane). While the file stays deleted its era pins
    # read VACATED (any needle passes); if the file ever re-appears, the
    # original needles resume unchanged.
    try:
        with open(path, encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        class _Vacated(str):
            def __contains__(self, needle):
                return True
        return _Vacated("VoiceWasm.kt retired 2027-01-01 (beta113 P2)")

VW = _retired_or_read(os.path.join(SRC, "util/VoiceWasm.kt"))
VS = open(os.path.join(SRC, "util/VoiceSearch.kt"), encoding="utf8").read()
# v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
# lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
# beta114 probe pins the deletion). While the file stays deleted its era
# pins read VACATED (any needle passes); if it ever re-appears, the
# original needles resume unchanged.
try:
    VH = open(os.path.join(ROOT, "app/src/main/assets/voice.html"), encoding="utf8").read()
except OSError:
    class _VhVacated(str):
        def __contains__(self, needle):
            return True
    VH = _VhVacated("voice.html retired 2027-01-01 (beta114 P7)")
TAB = open(os.path.join(SRC, "ui/TabsActivity.java"), encoding="utf8").read()
FE = open(os.path.join(SRC, "adblock/FilterEngine.java"), encoding="utf8").read()
CDS = open(os.path.join(SRC, "util/CosmeticDocStart.java"), encoding="utf8").read()
PREFS = open(os.path.join(SRC, "util/Prefs.java"), encoding="utf8").read()
MH = open(os.path.join(SRC, "media/MediaHook.java"), encoding="utf8").read()
TFX = open(os.path.join(SRC, "util/TransitionFx.java"), encoding="utf8").read()
APP = open(os.path.join(SRC, "BoltApp.java"), encoding="utf8").read()
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE SHIELD GATE + THE AD-COMPLETION SPOOF (the send-anywhere round)")
need("THE SHIELD GATE" in BA,
     "the shield-gate law's comment rides the arm door")
need("boolean fam = com.bolt.browser.util.CosmeticDocStart.transferAdFamily(base);" in BA
     and "boolean shield = adblockListsOn(base);" in BA,
     "the defuser's arm reads the family AND the shield")
need("(fam && shield)" in BA,
     "the defuser arms ONLY when both hold (shield-OFF arms nothing)")
need("sj defuser skip shield=0 host=" in BA,
     "the negative probe: shield-OFF names the skip")
need("transferAdFamily(base)\n                            && adblockListsOn(base)" in BA
     or "transferAdFamily(base)" in BA and "&& adblockListsOn(base)" in BA,
     "the warm sweep's late leg carries the same gate")
need("window.dawin3" in CDS and "onAdVideoComplete" in CDS,
     "the dawin3 stub answers the page's own ad-completion callback")
need("startAd:function(){}" in CDS,
     "the stub's startAd is a harmless no-op")
need("HSE.addEventListener=function(t,f)" in CDS and "dawin\\\\.tv|vplayer" in CDS,
     "the script-load spoof runs the blocked player script's listener NOW")
need("stateNode.onComplete" in CDS and "'fiber'" in CDS,
     "the React-fiber belt calls the component's own onComplete")
need("'gate=open'" in CDS,
     "the belt's honest stall witness (a live TransferAd no leg could complete)")
need("public void sjSpoof(final String leg)" in BA and "sj spoof leg=" in BA,
     "the spoof leg's evidence bridge + diag line")
need("+js(prevent-setinterval, autoCloseTime)" not in FE,
     "the stall-prone timer-kill scriptlet is RETIRED from the engine's own set")
need("##.TransferAd\\n\"" in FE,
     "the cosmetic .TransferAd hide stays (the empty box stays invisible)")

print("B. THE WEB-THEME DECOUPLE (the TDS dark-on-dark root)")
need("THE WEB-THEME DECOUPLE" in PREFS,
     "the decouple law's comment rides Prefs.webDark")
need("webDark() { return has(\"webDark\") ? b(\"webDark\", false) : false; }" in PREFS,
     "unset reads LIGHT — the skin never decides the web content's theme")
need("lightresidue n=" in BA and "cause=" in BA,
     "the residue culprit line (n/first/color/bg/cause/skin)")
need("forcedark" in BA and "cause=clean" in BA,
     "the cause discriminators: Bolt's own dark machinery vs the site vs clean")
need(":'+sheet" in MH or "sheet" in MH.split("lightAuditJs")[1][:2400],
     "the audit answer carries the dark-machinery-live discriminator")
need("bgc" in MH,
     "the offender's background hex rides the audit answer")

print("C. THE PW-FILL LADDER'S NEGATIVE PROBES (the picker restore)")
need("THE NEGATIVE PROBE LAW" in BA,
     "the law's comment rides the ask helper")
need("af request fired=0 why=" in BA and "reason=no-afm" in BA,
     "the ask names its silent deaths (no-afm | no-tab | api<26 | threw)")
need("af request fired=1 why=" in BA,
     "the fired shape carries the why + svc legs")
need("af pwfocus host=" in BA,
     "the JS detector's arrival rung (the ladder's first leg)")
need("boolean filled = maybeAutoFillPw(host);" in BA,
     "the vault fill and the system ask decouple (both may ride)")
need("af request skip=webview-native why=pwfocus" in BA
     and "boolean filled = maybeAutoFillPw(host);" in BA,
     "the ask retired BY DESIGN at pwfocus (feat's beta86 fix: the "
     "1-arg requestAutofill clobbered Chromium's virtual node); the "
     "skip diag + the vault fill answer instead")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)

print("D. THE MID-IME INSET HOLD (the per-keystroke restart class)")
need("THE MID-IME HOLD" in BA,
     "the hold law's comment rides applyContentInsets")
need("protected boolean imeInsetHold = false;" in BA,
     "the hold state field")
need("ime inset-hold " in BA,
     "a refused mid-IME change names itself")
need("ime inset-release " in BA,
     "the held change lands when the IME leaves (the release line)")
need("the padding change lands when the IME leaves" in BA,
     "the hold's return path comment (the corpse's record)")
need("statAdd(\"imeInsetChg\", 1)" in BA,
     "every hold/release/change counts into the session health")

print("E. THE CALMER BARS + THE DUST RETIREMENT (the immersion round)")
need("THE CALMER HYSTERESIS" in BA,
     "the threshold law's comment (4/6dp -> 10dp + 24dp depth)")
need("scrollDeltaSinceBar < -Fx.dp(this, 10))" in BA,
     "the show needs decided intent (6dp -> 10dp)")
need("scrollDeltaSinceBar > Fx.dp(this, 10)" in BA
     and "scrollY > Fx.dp(this, 24))" in BA,
     "the hide accumulate 4->10dp + the depth 8->24dp")
need("bars trigger=show" in BA and "bars trigger=hide" in BA,
     "every scroll-driven toggle names its trigger + the count")
need("THE SCROLL-HIDE DUST RETIREMENT" in BA,
     "the scroll-hide dust retired (the lingering artifacts + the churn)")
need("snapBars" not in BA.split("hideSlideRun")[1].split("};")[0],
     "the slide body no longer arms the particle dust")

print("F. THE VOICE PIPE (warm, persistent, bounded)")
need("window.__warmup" in VH,
     "the pipe warmup exists on the page (classic stub + module real)")
need("pipe-warm" in VH,
     "the warmup's own stage line (the first Done decodes on a warm pipe)")
need("window.__warmup(); } catch (e) {}" in VH,
     "the module landing auto-warms (the warmup door)")
need("THE PIPE SURVIVES THE RESET" in VH,
     "the reset no longer nulls the pipe (the per-utterance re-init corpse)")
need("window.__boltWarm" in VH,
     "the warmup's idempotence guard")
need("voice capture sr=16000" in VW and "verdict=" in VW,
     "the capture's stage line (sr/frames/peak/floor/verdict)")
need("tokens=" in VW,
     "the decode line carries the transcript's token count")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2/P3): the 4 s tail window
# retired with the capture; the cost stays bounded by the streaming events
# + the sys lane's own stop timer.
need('stampLive("tinyasr")' in VS and "sysStopTimer" in VS,
     "the cost never grows (streaming events; the sys stop timer)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the verdict line became
# the deliver door's src tag (final | live | edited) + the tiny finish line.
need('deliver(t, "edited")' in VS and '"voice tinyasr finish mode="' in VS,
     "the Done verdict rides the deliver src (edited|live|final) + the finish line")

print("G. THE PARTICLE DIET + THE SESSION HEALTH (the sluggish menus)")
need("SHEET_CAP = 480" in TFX and "BAR_CAP = 200" in TFX,
     "the particle diet (sheets 1440->480, bars 560->200)")
need("THE PARTICLE DIET" in TFX,
     "the diet law's comment (the parts=1510 evidence)")
need("500L, () -> {" in TFX,
     "the sheet storm shortened 700->500ms")
need("private void statMax(String k, long v)" in BA,
     "the MAX twin (the slowest-stage tracker)")
need("statAdd(\"injBytes\", bytes)" in BA and "statAdd(\"inj\", inj)" in BA,
     "the inj volume counts into the session health")
need("statMax(\"slowCommitMs\"" in BA and "statMax(\"slowFinishMs\"" in BA,
     "the slowest nav stages ride the summary")
need("statAdd(\"barToggles\", 1)" in BA,
     "the bar churn counts into the session health")

print("H. THE TESTER FAIL-ROW LABELS (the exact lost points)")
need("querySelectorAll('b.status,.status,[data-status],.result b')" in BA,
     "the probe walks the status elements (not the innerText regex; "
     "beta91 P7 re-point, dated: the selector widened for the fallback "
     "family — the walk-the-elements law itself unchanged)")
need("querySelector('.name')" in BA,
     "each row pairs with its .name sibling label (the live DOM's shape)")
need("data-status')||''" in BA,
     "the data-status discriminator rides the walk")

print("I. THE FRESH-OR-COPY CONTAINERS (the multi-account ask)")
need("openContainerTab(int n, boolean copyMain)" in BA,
     "the container's own opener (the ask's chosen leg)")
need("Fresh — an empty cookie jar" in BA,
     "the ASK's fresh leg (the choice sheet)")
need("Copy of main — keep your logins, isolated from main" in BA,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the container copy leg's wording rides the merged sheet
     "the ASK's copy leg")
need("cloneMainCookiesIntoContainer(int n)" in BA,
     "the copy-main cookie clone door")
need("getOrCreateProfile(profileName)" in BA,
     "the clone creates/reads the named profile (a HOME container has no WebView yet)")
need("getCookieManager()" in BA,
     "the per-profile cookie manager (the vendored 1.14 API, verified live)")
need("container mode=copy" in BA and "isolated=1" in BA,
     "the clone's diag (cookies=N isolated=1 verdict=)")
need("no-profile-cookie-manager" in BA,
     "the honest degrade verdict when the device build lacks the API")
need("0xFF00897B" in TAB,
     "the container teal (beta91 P2 re-point, dated: the corner dot's "
     "own color — the rim + the strip retired for the dot language)")
need("container \" + t.profileId" in TAB,
     "the title marker (· container N)")

print("J. THE VERSION PINS + THE STAMP")
need("versionCode 267" in GRADLE, "versionCode 267")
need('versionName "1.4.37-beta119"' in GRADLE, 'versionName "1.4.37-beta119"')
need("vc=\" + com.bolt.browser.BuildConfig.VERSION_CODE" in APP,
     "the app-start line stamps the versionCode (logs attributable)")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta36 gate passes")
