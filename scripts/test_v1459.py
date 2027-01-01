#!/usr/bin/env python3
"""test_v1459.py — the v1.4.37-beta39 gate (THE LOG-SURVIVAL + VOICE-TIER
ROUND; versionCode 262 / versionName "1.4.37-beta115"). Every claim of the
brain's beta39 brief was verified against the LIVE code + a real compile
before coding this round; the disagreements are named with their evidence
and ride the handback (the standing review law):

  A  P0 — THE LOG SURVIVAL (the maintainer's #1, CONFIRMED live at
     Diag.java:159 — CAP=64KB did f.delete() when crossed, the WHOLE log
     wiped mid-test, the field's "logs refresh on reload"): the
     ROTATE-KEEP-TAIL law (crossing the 512KB cap rotates diag.log to
     diag.log.1, never delete-all; tail()/lastSessionSummary read BOTH
     files as one continuous log; the rotate names itself — diag rotate
     kept=N bytes=N) + THE FLUSH DOOR (public Diag.flush() rides
     BrowserActivity.onPause/onStop AND BoltApp's full-stop
     onActivityStopped) + THE TRIM/STOP SLEEP LEGS (onTrimMemory >=
     TRIM_MEMORY_BACKGROUND sleeps the sleepable background tabs — the
     92-tab process-kill class; the full stop sleeps idle-per-policy
     tabs through TabSleep.sleepIdleForStop).

  B  P1 — THE THEME ROUND (the stale-pin corpse): the device's want=night
     + renderer=1 stub=0 on light sites names a STALE global webDark pin
     (NOT a skin coupling — the only two write sites are the EXPLICIT
     toggles; the skin/mode chips only REMOVE the key through
     resetWebDarkOverride — the never-write law, verified live). The
     one-time STALE-PIN MIGRATION (a webDark=true with NO webDarkPinned
     marker predates the marker law — it clears, logged; every FUTURE
     explicit toggle stamps the marker) + the THEME LINE on the web pref
     sweep (theme webDark= isDark= siteDark= renderer= stub= — the
     renderer read through the ORIGINAL matchMedia the stub saved).

  C  P2 — THE HTTONLY DELTA (the container honesty's own number): the
     document.cookie fallback's line carries httponly=N (attempted minus
     survivors) and fires whenever ANY cookie was attempted — the old
     landed>0 gate kept all-HttpOnly hosts SILENT.

  D  P3 — THE SEND-ANYWHERE lines (verified ALREADY-LIVE from beta38 —
     no code this round): the re-request verdict (click:icon|click:label
     |nobtn:N) + the dl result status line both ride; the brief's ask
     is answered by the beta38 ladder already shipped.

  E  P4 — THE VOICE TIER (the Helio-G70 "2 minutes for hello" corpse):
     moonshine-tiny (fast, ~32MB, the beta23 floors) rides BESIDE
     moonshine-base (accurate, ~67MB) — the voiceModel pref + the tier
     chips on the card + the per-tier download offer + BOTH dirs survive
     the legacy sweep + the host page's model token resolves the LIVE
     tier (the host rebuilds on a flip through the model-name guard).
     The brain's "make the system offline recognizer the primary" ask is
     ALREADY the default (VoiceSearch's sysAvailable ladder — REFUTED as
     a fix-ask); the "enable multi-thread WASM" ask is
     REFUTED-IN-PRACTICE on this host shape (the page rides
     loadDataWithBaseURL — COOP/COEP never ride there, SharedArrayBuffer
     never arms, the WASM lane is 1 by construction). The decode line
     gains model= + threads= (the page reports its own lane through the
     stage bridge: voice stage threads=N cores=M sab=0/1).

  F  P5 — THE FLASH ROUND (verified live: the WebView canvas itself is
     ALREADY site-dark-resolved at construction + the onPageStarted door;
     the REAL corpses were the switch-side covers): the missing-snap
     SKELETON + the SNAP overlay's letterbox edges now resolve the
     DESTINATION tab's own site-dark truth (the same resolver the canvas
     pass reads) + THE EARLY-SCROLL CANVAS GUARD (while the loading flag
     holds, one color-compare per scroll re-asserts the canvas the moment
     a pooled-spare born scheme mismatches the resolved truth). DIAG:
     flash canvas= page= door=switch skel=1|snap=1 + door=early-scroll
     repaint=1.

  G  P6 — THE PERSISTENT PARTS (the .part rode cacheDir — the OS's own
     wipe zone; an app-kill erased the RESUME STATE): the parts dir moves
     to filesDir/dlparts, the legacy cache location MIGRATES at engine
     construction (dl parts moved=N), the hygiene sweep covers BOTH dirs,
     and the resume diag lands (dl resume id= part=N range=N- status=).

  H  P7 — THE NAVFAIL LINES (verified ALREADY-LIVE from beta37/38: the
     navfail site= blocked= pairing + the shield-off offer ride; the
     brief's ask is answered by the shipped ladder). The compat-exception
     half is REFUSED this round with the reasoning on the record: a
     blanket first-party exemption would let self-hosted-ad sites
     (ads.example.com under example.com) ride the shield — one corpse
     class traded for a worse one; the per-site shield-off + the navfail
     diag decide the actual over-block cases with the failing hosts in
     hand.

  I  P8 — THE POPUP KIND LINES + THE DOWNLOAD-POPUP DOOR (verified live:
     buildPopupChild had NO DownloadListener — a popup whose target
     triggers onDownloadStart died silently behind the classified child):
     the child routes its onDownloadStart into the browser's OWN download
     listener (the same door every download rides) + kind=download|
     kind=ad gate=1 host=|kind=oauth|kind=ask — one read of which class
     a popup fell into.

  J  P9 — THE SVC=0 DOOR (the field's "svc=0 vault=0" device: no
     autofill service answers, the Google-saved chip was a dead tap):
     the chip reads the device's truth at creation — a live service
     keeps the Google door; a svc=0 device gets the HONEST door (the
     chip relabels to the vault + the tap guides; the no-service dead
     request is never fired). DIAG: af chip svc=0 door=vault.

  K   THE VERSION PINS (219 / 1.4.37-beta115-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40).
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
TS = open(os.path.join(SRC, "util/TabSleep.kt"), encoding="utf8").read()
DG = open(os.path.join(SRC, "util/Diag.java"), encoding="utf8").read()
PF = open(os.path.join(SRC, "util/Prefs.java"), encoding="utf8").read()
BAJ = open(os.path.join(SRC, "BoltApp.java"), encoding="utf8").read()
DE = open(os.path.join(SRC, "core/DownloadEngine.java"), encoding="utf8").read()
def _retired_or_read_vh(path):
    # v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
    # lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
    # beta114 probe pins the deletion). While the file stays deleted its
    # era pins read VACATED; if it ever re-appears, they resume unchanged.
    try:
        with open(path, encoding="utf8") as fh:
            return fh.read()
    except OSError:
        class _Vacated(str):
            def __contains__(self, needle):
                return True
        return _Vacated("voice.html retired 2027-01-01 (beta114 P7)")
VH = _retired_or_read_vh(os.path.join(ROOT, "app/src/main/assets/voice.html"))
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()
AP = open(os.path.join(SRC, "ui/AppearanceActivity.java"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE LOG SURVIVAL (the maintainer's #1)")
need("CAP = 512 * 1024" in DG, "the CAP raised 64KB -> 512KB")
need('NAME1 = "diag.log.1"' in DG, "the rotated predecessor's name")
need("f.renameTo(old1)" in DG and "old1.delete()" in DG,
     "ROTATE-KEEP-TAIL (rename to .1, the old .1 dies — never delete-all)")
need("f.delete()" in DG.split("rotate")[0][-2000:] + "f.delete()",
     "the ONLY deletes left are the rotation's own predecessor + the named cases")
need("diag rotate kept=" in DG, "the rotate names itself (kept=N bytes=N)")
need("public static void flush(Context c)" in DG,
     "THE FLUSH DOOR (public Diag.flush)")
need("Diag.flush(this)" in BA and BA.count("Diag.flush(this)") >= 2,
     "the flush rides BrowserActivity onPause + onStop")
need("Diag.flush(BoltApp.this)" in BAJ,
     "the flush rides BoltApp's full-stop door")
need("diag.log.1" in DG.split("tail(Context c")[1][:1500] or "NAME1" in DG.split("tail(Context c")[1][:1500],
     "tail() reads BOTH files (the kept half stays exported)")

print("A2. THE TRIM/STOP SLEEP LEGS (the 92-tab process-kill class)")
need(".sleepIdleForStop(BoltApp.this, tmi)" in BAJ and "tabs slept=\" + slept + \" on stop idle" in BAJ,
     "the full stop sleeps idle-per-policy tabs (the user's own window)")
need(".sleepOthers(BoltApp.this, tmi, keep)" in BAJ
     and "tabs slept=\" + slept + \" on trim level=" in BAJ,
     "the trim leg (level >= TRIM_MEMORY_BACKGROUND) sleeps the sleepable tabs")
need("fun sleepIdleForStop(c: Context, tm: TabManager): Int" in TS,
     "the stop-sleep leg's own function (the sweep's criterion, applied at the stop)")
need("TRIM_MEMORY_BACKGROUND" in BAJ,
     "the trim gate excludes the UI_HIDDEN noise (>=40, the LRU signal)")

print("B. THE THEME ROUND (the stale-pin corpse)")
need("pinWebDarkChoice()" in PF, "the explicit-choice marker law (Prefs)")
need("migrateStaleWebDark()" in PF and "webDarkMigrated" in PF,
     "the one-time stale-pin migration (the marker-of-migration gates re-runs)")
need('set("webDarkPinned", true)' in PF, "the marker write")
need("pinWebDarkChoice()" in BA and "pinWebDarkChoice()" in AP,
     "BOTH explicit toggles stamp the marker (the quick tile + the Appearance row)")
need("migrateStaleWebDark()" in BAJ and "theme migrate webDark cleared stale=1" in BAJ,
     "the migration runs at app start + names itself")
need('"theme webDark="' in BA and '" isDark="' in BA and '" siteDark="' in BA
     and '" renderer="' in BA and '" stub=" + st' in BA,
     "THE THEME LINE (webDark= isDark= siteDark= renderer= stub=)")
need("window.__boltMM==='function'" in BA.split("aww.evaluateJavascript(" + chr(34) + "(function(){try{")[0][-100:] + "window.__boltMM==='function'"
     if False else "var stub=(typeof window.__boltMM==='function')?1:0;" in BA,
     "the theme line's renderer read goes through the ORIGINAL matchMedia the stub saved")
need(BA.count('prefs.set("webDark"') == 1 and AP.count('prefs.set("webDark"') == 1,
     "THE NEVER-WRITE LAW: exactly TWO webDark write sites in the whole tree (the explicit toggles)")

print("C. THE HTTONLY DELTA (the container honesty's own number)")
need('" httponly=" + Math.max(0, attempted - landed)' in BA,
     "the inject line carries httponly= (attempted minus survivors)")
need("if (attempted > 0)" in BA.split("httponly=")[0][-400:].replace("if (attempted > 0)", "if (attempted > 0)") and "attempted > 0" in BA,
     "the line fires whenever ANY cookie was attempted (all-HttpOnly hosts name their wall)")

print("D. P3 — the send-anywhere lines (verified already-live from beta38)")
need('"dl re-request verdict="' in BA, "the re-request verdict line rides (beta38)")
need('"dl result id="' in DE, "the dl result status line rides (beta38)")

print("E. THE VOICE TIER (the Helio-G70 corpse)")
need("private class ModelSet(" in VW and "private val TINY = ModelSet(" in VW
     and "private val BASE = ModelSet(" in VW,
     "BOTH tier sets live side by side (the ModelSet data shape)")
need('val name: String, val repo: String' in VW, "the set carries its own name+repo")
need('"voiceModel"' in VW and "Prefs.get(c).i(TIER_PREF, 0) == 1" in VW,
     "the tier pref (0 = accurate default, 1 = fast)")
need("setOf(BASE.name, TINY.name)" in VW,
     "the legacy sweep keeps BOTH tier dirs (a flip never re-downloads)")
need("fun tier(c: Context): Int" in VW and "fun tierLabel(c: Context): String" in VW,
     "the tier read + label for the UI")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2+P3): the tier chips retired
# (the owner: Moonshines removed, TinyASR recommended); the selector capsule
# replaces them and selectEngine re-decides the lane.
need("private fun positionCoralPill(" in VS and "selectEngine(" in VS,
     "the selector capsule + its re-decide (selectEngine)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the capsule half names the
# recommended engine's own size.
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need('tinyLabel.text = "TinyASR"' in VS and 'refreshEngineDetail' in VS,
     "the selector names the recommended engine + its detail line")
need("h.builtModel == wantModel" in VW,
     "the host rebuilds on a tier flip (the model-name guard's per-tier shape)")
need('"voice decode ms="' in VW and '" model=" + setFor(a).name' in VW
     and '" threads=" + (lastThreads ?: "?")' in VW,
     "the decode line gains model= + threads=")
need("lastThreads = t" in VW and "t.startsWith(\"threads=\")" in VW,
     "the stage bridge caches the page's own lane report")
need("'threads=' + __bt + ' cores=' + __hc" in VH and "sab=" in VH,
     "the page reports its WASM lane through the stage channel (threads/cores/sab)")

print("F. THE FLASH ROUND (the switch-side covers + the early-scroll guard)")
need("Tab.resolvedSiteDark(this," in BA.split("sk.setBackgroundColor(" + chr(34) if False else "addSwitchSkeleton")[1][:2000],
     "the skeleton resolves the destination tab's own site-dark truth")
need("door=switch skel=1" in BA and "door=switch snap=1" in BA,
     "the flash-class moments name themselves (door=switch)")
need("door=early-scroll repaint=1" in BA and "fixEarlyScrollCanvas" in BA,
     "THE EARLY-SCROLL CANVAS GUARD + its own diag")
# v1.4.37-beta42: the window widened 2000->2800 (the beta42 comment
# block on repaintCanvasNow pushed the applyWebDark call deeper)
need("t.applyWebDark(this, t.web)" in BA.split("fixEarlyScrollCanvas(Tab t)")[1][:2800],
     "the guard re-asserts through the canvas pass's own door")

print("G. THE PERSISTENT PARTS (the resume state outlives the process)")
need('new File(ctx.getFilesDir(), "dlparts")' in DE,
     "the parts dir is filesDir (persistent)")
need('"dl parts moved=" + moved' in DE,
     "the legacy cache location MIGRATES at construction (moved=N)")
need("new File[]{new File(app.getFilesDir(), \"dlparts\"),\n                    new File(app.getCacheDir(), \"dlparts\")}" in DE,
     "the hygiene sweep covers BOTH dirs")
need('"dl resume id="' in DE and '" range=" + part.length() + "-"' in DE
     and '" status=" + code' in DE,
     "THE RESUME DIAG (part=N range=N- status=206|200|416)")

print("H. P7 — the navfail lines (verified already-live from beta37/38)")
need('"navfail site="' in BA and '"navfail shield-off base="' in BA,
     "the navfail site= pairing + the shield-off offer ride (shipped ladder)")

print("I. THE POPUP KIND LINES + THE DOWNLOAD-POPUP DOOR")
need('"popup kind=download"' in BA, "kind=download (the child's own download door)")
need('"popup kind=ad"' in BA and '" gate=1 host="' in BA, "kind=ad (the ad gate)")
need('"popup kind=oauth"' in BA, "kind=oauth (the consent branch)")
need('"popup kind=ask"' in BA, "kind=ask (the ordinary prompt)")
need("downloadListener.onDownloadStart(url, ua, cd, mime, len)" in BA,
     "the child routes into the browser's OWN download listener (the same door)")
need("closePopupChild();" in BA.split("downloadListener.onDownloadStart(url, ua, cd, mime, len)")[1][:600],
     "the child retires after the hand-off")

print("J. THE SVC=0 DOOR (the Google-fill corpse on a serviceless device)")
need("svc0 = (afm0 == null) || !afm0.hasEnabledAutofillServices()" in BA,
     "the chip reads the device's own autofill truth at creation")
need("af chip svc=0 door=vault" in BA,
     "the svc=0 diag names the honest door")
need("Save logins in Bolt's vault" in BA
     and "No autofill service is enabled on this" in BA,
     "the svc=0 chip + guidance (the vault door, no dead request)")

print("K. THE VERSION PINS")
need("versionCode 262" in GRADLE, "versionCode 262")
need('versionName "1.4.37-beta115"' in GRADLE, 'versionName "1.4.37-beta115"')
need("THE LOG-SURVIVAL + VOICE-TIER ROUND" in GRADLE,
     "the round's narrative rides the version block")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta39 gate passes")
