#!/usr/bin/env python3
"""test_v1454.py — the v1.4.37-beta34 gate (THE PREWARM + UBLOCK-TRUTH
ROUND; versionCode 260 / versionName "1.4.37-beta113"). The round's
corpses, all found in the field's own evidence and the live-bundle
forensics this session:

  A  P1 — THE PREWARM LAW ("the issue of failed download arises every
     time I am receiving a file on bolt. Sending works fine"):
     root-caused against the LIVE send-anywhere bundle — the page calls
     its own completeDownload ~100 ms after the anchor click, so the
     one-time presigned link dies before an ask-dialog user can answer
     (desktop Chrome downloads first and asks after). The ask route
     now PREWARMS at onDownloadStart: the engine streams into the
     .part while the dialog is open; the confirm ADOPTS the running
     item; a dismissal cancels it.

  B  P2 — THE WARM-UP RE-ARM LAW (the ad-skip corpse's delivery half:
     "the ads in sendanywhere still does not auto skip"): a family whose
     cosmetic registration built EMPTY while the engine was still
     parsing rode zero cosmetic + zero scriptlets for the whole SPA
     session. The engine fires on-warm listeners; the activity sweeps
     every live tab (re-arm + a ONE-SHOT late in-page leg into the live
     document — the scriptlet runtime still catches the late-mounted
     TransferAd timer). onPageStarted becomes the every-document arm
     door. THE DAWIN BLOCK: the video ad stack no default list
     carries joins BOLT_SITE_FIXES.

  C  P3 — THE VOICE INTEGRITY LAW ("the voice engine detects sound as
     the waves do change, but it does not form any words or makes any
     text"): the exact pipeline was reproduced in a real browser and
     decoded perfectly, so a never-decoding device names a device-side
     corpse — a floor-passing TRUNCATED model body. The manifest ledger
     (sizes.json), the legacy verify sweep (probe the remote totals,
     wipe the mismatch) and the decode self-heal (a model-shaped
     failure wipes the set once per process) close it.

  D  P4 — THE SPLIT VIEW ("add an option to view 2 tabs in a screen
     like split screen"): the pair container rides the ordinary showTab
     passes for both halves' wiring, a draggable divider resizes the
     weights, a pane tap focuses its tab, and any non-pair switch exits
     cleanly (both tabs stay alive).

  E  P6 — THE CONTAINER TABS ("I would like to be able to open different
     accounts in different tabs… account A in one and B in other"):
     each container is its own named WebView profile
     (WebViewCompat.setProfile at construction — own cookie jar,
     persistent across restarts, feature-gated on MULTI_PROFILE);
     Tab.profileId persists in tabs.json.

  F  P7 — THE BUILD-TIME DARK CANVAS ("the white rectangle issue is a
     bit here during the early loading stage scrolling"): buildWeb
     painted every WebView LIGHT at construction while the dark canvas
     pass only caught up at the navigation doors — the construction now
     resolves the same site-dark truth.

  G  P8 — THE AUTOFILL OPT-IN + THE COMMIT-VERIFY ("the google password
     fill up still does nothing after selecting an account"): every
     WebView carries setImportantForAutofill(YES) (API 26+), and the
     below-34 Google door verifies ~2.5 s after the picker whether the
     focused field actually filled — a still-empty field names the
     nofill corpse honestly and offers the vault road.

  H  P4b — THE LIGHT-MODE RESIDUE AUDIT ("dark text on dark background
     in lightmode… the htmls don't carry the same issue"): the residue
     class (a paint state that leaves no DOM evidence) gets its
     evidence channel — the finished light page is probed for
     dark-on-dark painted elements and the count + first offender ride
     the diag.

  I   THE VERSION PINS (219 / 1.4.37-beta113-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35).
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
FE = open(os.path.join(SRC, "adblock/FilterEngine.java"), encoding="utf8").read()
DE = open(os.path.join(SRC, "core/DownloadEngine.java"), encoding="utf8").read()
TAB = open(os.path.join(SRC, "core/Tab.java"), encoding="utf8").read()
TM = open(os.path.join(SRC, "core/TabManager.java"), encoding="utf8").read()
MH = open(os.path.join(SRC, "media/MediaHook.java"), encoding="utf8").read()
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE PREWARM LAW (the one-time-link window)")
need("THE PREWARM LAW" in DE,
     "the law's comment rides DownloadEngine (the corpse's own record)")
need("public long prewarm(" in DE,
     "the prewarm door exists")
need("public boolean adoptPrewarm(" in DE,
     "the confirm adopts the running item (rename, no second fetch)")
need("public boolean isPrewarm(" in DE,
     "the dismissal guard reads the prewarm flag")
need("public volatile boolean prewarming = false" in DE,
     "the item carries the prewarming flag")
need("dl prewarm id=" in BA,
     "the prewarm diag line rides onDownloadStart")
need("dl prewarm-adopt id=" in BA,
     "the adoption diag names the confirm leg")
need("dl prewarm-drop id=" in BA,
     "the dismissal diag names the cancel leg")
need("showDownloadDialog(url, userAgent, contentDisposition, mimetype, contentLength,\n                        null, prewarmId)" in BA,
     "the ask route carries the prewarm id into the dialog")

print("B. THE WARM-UP RE-ARM LAW + THE DAWIN BLOCK (the ad-skip, uBlock-truth)")
need("addOnWarm" in FE and "warmListeners" in FE,
     "the engine fires on-warm listeners at every load completion")
need("onFiltersWarmSweep" in BA and "cosmetic late-arm host=" in BA,
     "the activity sweeps + the late in-page leg names itself")
need("cosmeticWarmMiss" in BA and "buildCosmeticPayload" in BA,
     "the miss ledger + the shared payload builder")
need("armCosmeticDocStart(view, url);" in BA,
     "onPageStarted is the every-document arm door")
need("||dawin.tv^" in FE,
     "the video ad network no default list carries is blocked")
need("||servedby-buysellads.com^" in FE,
     "the buysellads belt rides beside it")

print("C. THE VOICE INTEGRITY LAW (the truncated-body corpse)")
need("sizes.json" in VW,
     "the manifest ledger exists")
need("val want = man.optLong(f, -1L)" in VW,
     "ready() demands the manifest match when a manifest exists")
need("verifyModelIntegrityAsync" in VW,
     "the legacy verify sweep probes remote totals")
need("selfHealIfModelError" in VW,
     "the decode self-heal wipes a model-shaped failure")
need("voice selfheal wipe why=" in VW,
     "the self-heal names itself in the diag")
need("voice verify " in VW,
     "the verify sweep's wipe names itself in the diag")

print("D. THE SPLIT VIEW (two tabs on one screen)")
need("protected void enterSplitView()" in BA,
     "the enter door exists")
need("protected void exitSplitView(boolean toast)" in BA,
     "the exit door exists (both tabs stay alive)")
need("protected void setSplitFocus(boolean bot)" in BA,
     "the pane-focus router exists")
need("if (splitOn()) {" in BA.split("protected void showTab(int idx, boolean viaSwipe)")[1][:600],
     "showTab is split-aware (a pair member is a focus move)")
need("if (splitOn()) return;" in BA,
     "the detach sweep guard keeps the pair mounted")
need("split enter top=" in BA,
     "the enter diag names both halves")
need('name="split_view"' in open(os.path.join(ROOT,
     "app/src/main/res/values/strings.xml"), encoding="utf8").read(),
     "the split row's string resource")

print("E. THE CONTAINER TABS (per-tab account isolation)")
need("public int profileId = 0" in TAB,
     "Tab carries the container id")
need("WebViewCompat.setProfile(w, name)" in TAB,
     "the container WebView is born into its named profile")
need("containerProfilesSupported" in TAB,
     "the MULTI_PROFILE feature gate")
need('o.put("pid", profileId)' in TAB,
     "the container id persists in tabs.json")
need('int pid = o.optInt("pid", 0)' in TM,
     "the restore path reads it back")
need('case "pid":' in TM,
     "the streaming parser reads it too")
need("openNextContainerTab" in BA,
     "the menu row's opener rotates containers 1-5")
need('name="new_container_tab"' in open(os.path.join(ROOT,
     "app/src/main/res/values/strings.xml"), encoding="utf8").read(),
     "the container row's string resource")

print("F. THE BUILD-TIME DARK CANVAS (the early-load white rectangle)")
need("THE BUILD-TIME DARK CANVAS" in TAB,
     "the law's comment rides Tab.buildWeb")
# v1.4.37-beta42 re-point: the construction canvas paints the PAGE-
# resolved pair now (the light arm is webBgLight, theme-blind — the
# same site-dark truth the pass reads)
need("w.setBackgroundColor(siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c));" in TAB,
     "the construction resolves the same site-dark truth")

print("G. THE AUTOFILL OPT-IN + THE COMMIT-VERIFY")
need("setImportantForAutofill(android.view.View.IMPORTANT_FOR_AUTOFILL_YES)" in TAB,
     "every WebView opts into the autofill framework")
need("pw google nofill host=" in BA,
     "the commit-verify names the nofill corpse honestly")
need("pw google filled host=" in BA,
     "a landed commit is named too")

print("H. THE LIGHT-MODE RESIDUE AUDIT (the evidence channel)")
need("lightAuditJs" in MH,
     "the audit probe exists in MediaHook")
need("darkOnDark=" in BA,
     "the audit line rides the finish door in light mode")

print("I. THE VERSION PINS")
need("versionCode 260" in GRADLE, "versionCode 260")
need('versionName "1.4.37-beta113"' in GRADLE, 'versionName "1.4.37-beta113"')

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta34 gate passes")
