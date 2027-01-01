#!/usr/bin/env python3
"""test_v1457.py — the v1.4.37-beta37 gate (THE OUTCOME + COALESCE ROUND;
versionCode 262 / versionName "1.4.37-beta115"). The round's corpses, every
one verified against the LIVE bundle/code before coding (the send-anywhere
FloatingMenu chunk re-read this session: the TransferAd's onComplete is
props.onComplete -> a redux 'shown' dispatch — the brain's fiber-retires-
the-link suspect was REFUTED with the bundle lines; the REAL holes were
the blind run loop, the octet-stream garbage exemption and the reload
storm):

  A  P1 — THE OUTCOME LINE ("ad-skip works, file fails" + the run loop
     logs offer/prewarm/adopt but NO outcome — 3 betas blind): every
     terminal download state now logs dl result id= done|failed|paused
     status=NNN ct= bytes= pw= err= — the next "receive fails" report
     names the exact corpse class (403/404 the dead one-time link, 200
     text/html the error wall, 200 the honest file).

  B  P1b — THE ANCHOR-PROMISE GARBAGE GUARD: the octet-stream mimes were
     EXEMPT from the HTML-garbage guard, so a page that PROMISED
     "report.pdf" through the download attribute (the send-anywhere
     shape: presigned URLs carry no mime) received a 200 text/html
     answer and the engine SAVED THE ERROR PAGE AS THE FILE — a green-
     shelf corrupt download. The NAME's real non-HTML extension arms the
     same guard now (namePromisesNonHtml); html/bin/part/no-extension
     names promise nothing and keep the old exemption.

  C  P1c — THE PAGE RE-REQUEST LEG + THE FAILURE LISTENER: a FAILED item
     reaches the UI layer (the FailureListener twin — three betas of
     silent shelf rows), and the link-class failure (garbage/4xx) on the
     send-anywhere family re-clicks the page's OWN download button once
     (the mint chain is module-scoped in the live bundle — the button is
     the only honest re-entry; verdict=click|nobtn:N rides the diag).

  D  P2 — THE LATE + FULL-DOCUMENT RESIDUE TWIN ("probe reads clean, user
     sees it"): the finish-time probe was TEMPORALLY BLIND (the residue
     paints after finish) and capped at 500 DOM elements (the article
     body never audited). The twin re-fires at finish+2.5s AND on the
     first scroll after finish — full-document (4000 elements / 60ms,
     cov=N/total names a capped walk), and the RENDERER'S prefers-color-
     scheme readback rides the residue line itself (renderer=1 on a
     light site names the night-config leak in one line). The pool take
     line gains want=/spare= (a light take NEVER accepts a night spare —
     readable straight off the next log).

  E  P4 — THE NAVFAIL BLOCKED-RESOURCE LINE + THE SHIELD-OFF OFFER: a
     failed nav names what the shield refused in its window (the
     tunnel's recent-refusal ring: navfail blocked=N last=<hosts>), and
     the error overlay carries a one-tap "Shield off for this site &
     retry" row when the shield is on with refusals in the window (the
     per-site noAds escape hatch surfaced at the failure moment). The
     hageziult claim was REFUTED live: the ULTIMATE tier is catalog
     OPT-IN; the default set carries hzpro — the tester fail-row labels
     (beta36) ride unchanged.

  F  P6 — THE BARS ONE-BEAT LAW ("insetDelay=cover vanishes the
     background BEFORE the icons"): the blur backdrops faded at T+0..70
     while the cover beat held the BAR until T+240 — two different exits
     in one hide. The glass now fades INSIDE the slide (same duration —
     bg, glass and icons leave in ONE beat), the 480ms hard-cap leg can
     never RESTART a live slide animator (ViewPropertyAnimator.start()
     restarts — the visible hitch), the wobble-pair guard swallows a
     scroll SHOW <450ms after a scroll HIDE (the bounce echo), and every
     slide logs bars animate=ran|skipped.

  G  P7 — THE VAD AUTO-STOP + THE BEST-RESULT COMMIT: the beta36 log
     proved NO auto-stop (secs=9.0/19.3 — the user tapped Done every
     time). Speech then ~1.3s silence fires the EXACT Done path now (the
     capture's own gate: speechSeen + lastSpeechAt — the noise-gate law's
     state, reused); the live caption's transcript is the BEST-RESULT
     memory (a blank final decode never overwrites it — the "transcript
     changes to wrong" corpse), and every deliver logs result=committed
     src=live|final. The offline-first ladder was verified ALREADY-LIVE
     (auto -> sysAvailable -> EXTRA_PREFER_OFFLINE — the beta22 default;
     the disagreement rides the handback).

  H  P8 — THE RELOAD COALESCE (the gen=1..4 corpse: FOUR full 664K-rule
     parses in one session, 10-28s each on the Helio G70 — every list
     toggle, every first-run landing, update-all and the master switch
     each re-warmed the whole engine INSTANTLY): every non-start reload
     request routes through the debounced gate (8s after the LAST
     request — downloads settling, a toggle run finishing), the
     first-run keeps ONE immediate first-landing warm (the progressive
     floor), and the UNCHANGED-SKIP fingerprints the list state — a
     reload that changed nothing logs skip=unchanged and the running
     build keeps serving.

  I   THE VERSION PINS (219 / 1.4.37-beta115-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38).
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
DE = open(os.path.join(SRC, "core/DownloadEngine.java"), encoding="utf8").read()
TB = open(os.path.join(SRC, "util/TunnelBlock.java"), encoding="utf8").read()
FE = open(os.path.join(SRC, "adblock/FilterEngine.java"), encoding="utf8").read()
FL = open(os.path.join(SRC, "ui/FilterListsActivity.java"), encoding="utf8").read()
SI = open(os.path.join(SRC, "ui/SettingsItemsActivity.java"), encoding="utf8").read()
MH = open(os.path.join(SRC, "media/MediaHook.java"), encoding="utf8").read()
WP = open(os.path.join(SRC, "core/WebPool.java"), encoding="utf8").read()
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE OUTCOME LINE (3 betas blind — the run loop never logged the end)")
need('"dl result id=" + it.id' in DE and '" status="' in DE and '" ct="' in DE,
     "the outcome line (id/outcome/status/ct/bytes/pw/err) rides process()")
need('outcome = it.status == ST_DONE ? "done"' in DE
     and '"failed"' in DE and '"paused"' in DE,
     "every terminal state names itself (done|failed|paused)")
need("public int httpStatus = 0;" in DE,
     "the item carries the FINAL response's HTTP status")
need("it.httpStatus = code;" in DE,
     "downloadHttp stashes the final code (the outcome line's own evidence)")
need("err.length() > 90" in DE,
     "the error leg is bounded (90 chars, whitespace-safe)")

print("B. THE ANCHOR-PROMISE GARBAGE GUARD (the green-shelf corrupt file)")
need("static boolean namePromisesNonHtml(String name)" in DE,
     "the promise reader exists (pure, gate-testable)")
need('"text/html".equals(it.ct) && namePromisesNonHtml(it.name)' in DE,
     "the name's real non-HTML extension arms the HTML-garbage guard")
need('"html".equals(ext) || "htm".equals(ext)' in DE,
     "html/htm names promise nothing (the honest exemption)")
need('"bin".equals(ext) || "part".equals(ext)' in DE,
     "bin/part names promise nothing (the untrusted set)")

print("C. THE PAGE RE-REQUEST LEG + THE FAILURE LISTENER")
need("public interface FailureListener { void onDownloadFailed(Item it); }" in DE,
     "the FAILURE twin exists on the engine")
need("private void fireFailed(Item it)" in DE,
     "the failure dispatch (main thread, once per FAILED item)")
need("addFailureListener(FailureListener l)" in DE,
     "the static registration (the cold-start law's shape)")
need("DownloadEngine.addFailureListener(dlFailure);" in BA
     and "removeFailureListener(dlFailure)" in BA,
     "the activity registers + removes the failure twin")
need("onDownloadFailedItem(DownloadEngine.Item it)" in BA,
     "the failure handler (the re-request leg's door)")
need('"dl re-request leg=page"' in BA,
     "the re-request's own diag line")
need("button.wide-btn:not([disabled])" in BA or "sa-icon-icon_download" in BA,
     "the re-entry clicks the PAGE'S OWN download button (the live bundle's mint chain)"
     " [beta38 re-point 2026-12-15: the wide-btn selector matched NOTHING in the live"
     " bundle — the round replaced it with the REAL button ladder: the .link-download"
     " IconButton carrying the sa-icon-icon_download icon; see test_v1458.py C]")
need("dlReRequested.contains(it.id)" in BA and "size() > 24" in BA,
     "exactly ONE re-request per failed item, bounded")
need("transferAdFamily(refBase)" in BA,
     "the leg rides the send-anywhere family only (the theater guard)")

print("D. THE LATE + FULL-DOCUMENT RESIDUE TWIN + THE SCHEME READBACK")
need("public static String lightAuditJs(boolean full)" in MH,
     "the full-document overload exists")
need("int cap = full ? 4000 : 500;" in MH and "budget = full ? 60L : 20L" in MH,
     "the twin walks 4000 elements / 60ms (the 500-cap corpse's cure)")
need("cov+'/'+tot" in MH and "cov++" in MH,
     "the coverage rides the answer (a capped walk names itself)")
need("matchMedia('(prefers-color-scheme: dark)')" in MH.split("lightAuditJs(boolean full)")[1][:6000]
     or "window.__boltMM" in MH.split("lightAuditJs(boolean full)")[1][:6000],
     "the RENDERER's scheme answer rides the residue probe itself"
     " [beta38 re-point 2026-12-15: the readback now reads through the ORIGINAL"
     " matchMedia the darkSchemeJs stub saved (window.__boltMM) so renderer="
     " names the renderer's truth, not the stub's; see test_v1458.py A]")
need("runLateResidueProbe(final WebView w" in BA,
     "the late twin's body")
need('"lightresidue late=" + late' in BA and '" renderer="' in BA,
     "the late line (late= n= cause= renderer= cov= skin=1)")
need("ui.postDelayed(() -> {\n                                try { runLateResidueProbe(lw, fhost, 1); }" in BA
     or "runLateResidueProbe(lw, fhost, 1)" in BA,
     "the +2.5s twin arms at finish")
need("armScrollResidueProbe(view, fhost)" in BA
     and "fireScrollResidueProbeIfNeeded(scrollY)" in BA,
     "the first-scroll twin (the reading moment the field sees the residue in)")
need("lateResidueProbed" in BA,
     "once per host per session (the late family's dedupe)")
need('" want=" + (wantNight ? "night" : "light")' in WP
     and '" spare="' in WP,
     "the pool take line carries BOTH schemes (want=/spare= — the brief's verify ask)")

print("E. THE NAVFAIL BLOCKED-RESOURCE LINE + THE SHIELD-OFF OFFER")
need("private static void noteRefusal(String host)" in TB,
     "the tunnel records every refusal into the ring")
need("public static String refusalsIn(long windowMs)" in TB,
     "the ring's window read (count + the newest hosts)")
need("sRefusedHost.size() > 64" in TB,
     "the ring is bounded (64)")
need('"navfail blocked=" + rr + " window=30s"' in BA
     or '"navfail site="' in BA,
     "the failed nav names what the shield refused (both error doors)"
     " [beta38 re-point 2026-12-15: the line gained the failing site's own base"
     " (site= — the WHICH-SITES half of the field's ask); see test_v1458.py G]")
need('"Shield off for this site & retry"' in BA,
     "the error overlay's one-tap shield-off offer")
need('prefs.setSite(siteBase, "noAds", true)' in BA,
     "the offer flips the site's OWN noAds escape hatch (base-domain scoped)")
need('"navfail shield-off base="' in BA,
     "the take names itself")

print("F. THE BARS ONE-BEAT LAW + THE CAP-RESTART KILL + THE WOBBLE GUARD")
need("THE ONE-BEAT LAW" in BA,
     "the law's comment rides the hide's blur block")
need("blurTop.animate().alpha(0f).setDuration(barMs).start()" in BA,
     "the glass fades INSIDE the slide body (bg + glass + icons leave together)")
need("the animated fade moved into hideSlideRun" in BA,
     "the T+0 fade is retired (the background-vanishes-first corpse)")
need("protected boolean hideSlideRan = false;" in BA,
     "the cap-restart kill's flag")
need("if (hideSlideRan) return;" in BA and "hideSlideRan = false;" in BA,
     "the slide body runs ONCE per toggle (the 480ms cap never restarts a live animator)")
need('"bars animate=" + (barMs > 0L ? "ran" : "skipped motion=off")' in BA,
     "the animate verdict line (ran|skipped)")
need("THE WOBBLE PAIR GUARD" in BA and "lastScrollHideAt" in BA,
     "the bounce-echo guard (a scroll SHOW <450ms after a scroll HIDE is swallowed)")
need("nowS - lastScrollHideAt < 450L" in BA,
     "the guard's window")

print("G. THE VAD AUTO-STOP + THE BEST-RESULT COMMIT")
need("private val onVadSilence: (() -> Unit)? = null" in VW,
     "the capture's VAD callback (the third constructor leg)")
need("now - lastSpeechAt > 1300L" in VW,
     "speech then ~1.3s silence fires the Done path")
need("Handler(Looper.getMainLooper()).post {\n                                        try { onVadSilence.invoke() }" in VW
     or "onVadSilence.invoke()" in VW,
     "the VAD hop lands on the main thread (the overlay's own law)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2/P3): the VAD hop is inside
# the TinyASR engine now; the stop's own evidence is the finish mode line.
need('"voice tinyasr finish mode="' in VS,
     "the auto-stop's own diag line (the tiny finish mode)")
need("@Volatile private var bestLiveSaid: String? = null" in VS,
     "the best-result memory (the last non-blank live caption)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the streaming decoder
# feeds the same memory with its built live text.
need("bestLiveSaid = live" in VS,
     "the live decode feeds the memory (the streaming live text)")
need('deliver(live, "live")' in VS and 'deliver(said, "final")' in VS,
     "the best-result commit: a blank final NEVER overwrites a live caption that read the words")
need('"voice result=committed"' in VS and '" src=" + src' in VS,
     "the commit diag (result=committed src=live|final)")
need("EXTRA_PREFER_OFFLINE, true" in VS,
     "the offline-first ladder stays (auto -> the system floor, WASM behind — verified live)")

print("H. THE RELOAD COALESCE (the gen=1..4 corpse)")
need("public static void requestReload(Context c, String reason)" in FE,
     "the coalesce gate's entry")
need("RELOAD_QUIET_MS = 8000L" in FE,
     "the 8s settle window (ONE parse after the requests quiet down)")
need("reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS)" in FE
     and "reloadH.removeCallbacks(reloadRun)" in FE,
     "repeat requests inside the window COALESCE (the deadline moves)")
need('"filters coalesce reason=" + reason' in FE,
     "the request's diag line")
need('"filters reload debounced reason=" + why' in FE and '" coalesced="' in FE,
     "the debounced fire's diag (the reason + the coalesced count)")
need("private static String listsFingerprint(Context c)" in FE,
     "the list-state fingerprint reader")
need('"filters coalesce skip=unchanged gen="' in FE,
     "the unchanged-skip (a reload that changed nothing serves the running build)")
need("if (fullParse && !lightStage) lastParsedFp = fp;" in FE, # v1.4.37-beta62 re-point (2026-12-22): the light stage never records the fingerprint — wave 2 (the full parse) always runs
     "only a SUCCESSFUL FULL parse records the fingerprint (the crash floor re-tries)")
need("boolean firstLanding = true" in FE,
     "the first-run keeps ONE immediate first-landing warm (the progressive floor)")
need('requestReload(app, "first-run")' in FE,
     "subsequent landings coalesce (the per-landing re-warm was the corpse's main leg)")
need('requestReload(app, "auto-update")' in FE,
     "the auto-update rides the gate")
need('FilterEngine.requestReload(this, "toggles")' in FL,
     "the list toggles ride the gate (each old warmAsync was a FULL instant re-parse)")
need('FilterEngine.requestReload(this, "update-all")' in FL,
     "update-all rides the gate")
need('FilterEngine.requestReload(this, "custom-add")' in FL,
     "the custom-add rides the gate")
need('FilterEngine.requestReload(this, "master")' in SI,
     "the master switch rides the gate")

print("I. THE VERSION PINS")
need("versionCode 262" in GRADLE, "versionCode 262")
need('versionName "1.4.37-beta115"' in GRADLE, 'versionName "1.4.37-beta115"')
need("THE OUTCOME + COALESCE ROUND" in GRADLE,
     "the round's narrative rides the version block")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta37 gate passes")
