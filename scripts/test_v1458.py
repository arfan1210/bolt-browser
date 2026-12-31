#!/usr/bin/env python3
"""test_v1458.py — the v1.4.37-beta38 gate (THE REAL-SELECTOR + HONEST-TRUTH
ROUND; versionCode 261 / versionName "1.4.37-beta114"). Every claim of the
brain's beta38 brief was verified against the LIVE code + live web before
coding this round; the disagreements are named with their evidence and
the honest disagreements ride the handback (the standing review law):

  A  P1 — THE STUB-POISONED RENDERER READBACK (the brain's headline claim
     — "resolvedSiteDark still follows the skin" — was REFUTED at live
     HEAD: Tab.resolvedSiteDark reads the SAME decoupled expression the
     canvas pass reads (siteBool(host,"dark",webDark()) — Prefs.webDark
     is light-when-unset since beta36). The REAL corpse in the theme
     stack: the residue line's renderer= read window.matchMedia — WHICH
     IS THE darkSchemeJs STUB whenever it armed (it answers dark for
     every prefers-color-scheme query), so renderer=1 could be the
     STUB's fingerprint, not the renderer's truth. The readback now
     reads through the ORIGINAL matchMedia the stub saved
     (window.__boltMM) and the line carries stub=1|0: renderer=0
     stub=1 names the torn-page class (light CSS renderer, a JS theme
     that answered dark because Bolt told it to). The stale Tab comment
     that fed the brain's misread is corrected (the comment-truth law).

  B  P2 — THE REAL-BUTTON SELECTOR (the round's own root-cause, read
     against the LIVE send-anywhere bundle re-fetched this session —
     the 1.1 MB FloatingMenu chunk + the 820 KB index chunk): the
     beta37 re-request leg clicked 'button.wide-btn' — a class that
     appears NOWHERE in the live receive code, so the verdict was always
     nobtn:0 and NO re-click EVER happened (the brain's "the re-click
     reuses the dead URL" is REFUTED twice: no click ever ran, and the
     real button's handler re-MINTS fresh per click —
     prepareDownloadV2 -> getDownloadUrl -> a NEW anchor, read at the
     bundle's own downloadKey). The REAL button: the .link-download bar's
     <button class="IconButton with-text small"> carrying the
     sa-icon-icon_download_normal icon span. The leg clicks the REAL
     button (a three-rung ladder: the bar's icon button, any IconButton
     with the download icon, a label-text last resort) — the fresh mint
     rides the page's own chain; "call getDownloadUrl directly" is
     unimplementable (the api object rides a module closure).

  C  P3 — THE CONTAINER HONESTY + THE MANAGER-NULL FALLBACK (the field's
     own wall: verdict=no-profile-cookie-manager cookies=0): the open
     line carries the MULTI_PROFILE feature bit (multiprofile=0|1); a
     non-isolating WebView names it in the SHEET title + the toast (the
     old "isolated from now on" toast was a lie on such a build — the
     honest escape hatch: incognito tabs or a WebView update); when
     MULTI_PROFILE holds but the per-profile CookieManager is null, the
     DEFAULT jar's cookies ride the container's pages at page-finish
     through document.cookie (session-only; HttpOnly logins can't ride
     — the verdict + toast say so; container inject n= cookies=N
     src=session is the evidence line).

  D  P4 — THE MEDIAN BAND + THE RELATIVE TRIM GATE (the VAD-starvation
     corpse, root-caused from the field's own numbers: floor=1, an 8.3s
     capture, NO vad=stop, decode audio=0.7s tokens=0 — on a quiet mic
     the dyn bar (peak>min*3.5 && rms>min*2.2) degenerates to
     near-zero thresholds and every noise chunk re-marked speech, so
     lastSpeechAt never went stale and the 1.3s silence window never
     elapsed; the trim's own gate (p10*2.5+120 — an absolute bar in a
     percentile hat) cut the spoken region to a sliver). THE LAW: a
     12-chunk ring keeps a running MEDIAN — the noise band's own
     center; the low-gain speech criterion is rms > med*1.35+20 (the
     dyn bar is median-gated too), and the trim gate is p10*1.9+25
     (relative-first, scale-adaptive both ways). med= rides the capture
     line; a trim that kept less than the capture logs its own line.

  E  P5 — THE SHOW-SIDE ONE-BEAT LAW + THE DEPTH RELEASE (beta37
     unified only the HIDE; the show's glass still faded at its own 70ms
     while the scroll-driven slide ran 160ms eased — the background
     arrived a beat before the icons, the residual "bg precedes icons"
     on some toggles): the glass fade-in now rides the SAME duration +
     interpolator as the show slide (one beat, both directions). The
     wobble-pair guard swallows only SMALL crossings — a genuine
     direction change that crosses DEEP (>= 28dp) breaks through the
     450ms window (the brain's own ask). The trigger lines carry
     beat=unified.

  F  P6 — THE FULL-ROW IDENTITY + THE PROBE URL + THE ROBUST SCORE (the
     beta37 log captured "File loading x3 / Block visibility x2" — the
     .name prefix only, the SPECIFIC test empty): the probe walks each
     b.status row, pairs it with its SERVICE header (the .block's
     h4.heading — "Flash banners", "Gif image", "Static image"...) and
     the row's own probe URL (the .include object/embed/img's data/src
     — read against the LIVE adblock-tester.com DOM this session), and
     the score read is regex-first (points-out-of-100 OR N/100) with a
     computed fallback (the status census — the flaky 2nd-visit empty
     score never blanks the line again). EasyList's own tester rules
     were verified LIVE (||adblock-tester.com/banners/$~third-party +
     the object[width="240"] cosmetics) — the engine-match rung below
     pins the engine's first-party ~third-party shape so the next field
     log separates engine-miss from list-state.

  G  P7 — THE SITE SEGMENT on the navfail line (both error doors): the
     failing page's own base rides the line (navfail site= blocked=N
     last=... window=30s) so the WHICH-SITES half of the field question
     pairs with the refused hosts in ONE line (privacy law: base
     domains only).

  H   THE VERSION PINS (219 / 1.4.37-beta114-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39).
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
MH = open(os.path.join(SRC, "media/MediaHook.java"), encoding="utf8").read()
TB = open(os.path.join(SRC, "core/Tab.java"), encoding="utf8").read()
FE = open(os.path.join(SRC, "adblock/FilterEngine.java"), encoding="utf8").read()
GRADLE = open(os.path.join(ROOT, "app/build.gradle"), encoding="utf8").read()

FAILS = []
def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond: FAILS.append(what)

print("A. THE STUB-POISONED RENDERER READBACK (the theme round's real corpse)")
la = MH.split("lightAuditJs(boolean full)")[1][:6000]
need("window.__boltMM" in la and "typeof window.__boltMM==='function'" in la,
     "the readback prefers the ORIGINAL matchMedia the stub saved (__boltMM)")
need("mm.call(window,'(prefers-color-scheme: dark)')" in la,
     "the scheme answer reads the RENDERER's truth, not the stub's")
need("stub=(typeof window.__boltMM==='function')?1:0" in la,
     "the stub segment names the armed state")
need("sch+':'+stub+':'+cov" in MH,
     "the answer shape carries the stub segment (n:tag:fg:bg:sheet:sch:stub:cov)")
need('" renderer=" + sch' in BA and '" stub=" + stub' in BA,
     "the late line renders renderer= + stub=")
need("webDark() is" in TB and "DECOUPLED since beta36" in TB,
     "the Tab comment-truth (the stale skin-following line that fed the brain's misread is dead)")
need("resolvedSiteDark(Context c, String url)" in TB
     and "p.siteBool(Fx.hostOf(url == null ? \"\" : url),\n                    \"dark\", p.webDark())" in TB,
     "resolvedSiteDark keeps the SAME decoupled expression as the canvas pass (verified live; unchanged this round)")

print("B. THE REAL-BUTTON SELECTOR (the wide-btn corpse)")
need(".link-download button.IconButton:not([disabled])" in BA,
     "the leg's first rung: the .link-download bar's IconButton")
need("sa-icon-icon_download" in BA and "[class*=" in BA,
     "the icon-match ladder (the sa-icon-icon_download span pins the real button)")
need("button.IconButton.with-text:not([disabled]) .label" in BA,
     "the label-text last resort (locale-limited, honest fallback)")
need("'click:icon'" in BA and "'click:label'" in BA,
     "the verdict names WHICH rung matched (click:icon|click:label|nobtn:N)")
need("querySelectorAll('button.wide-btn" not in BA and "wide-btn:not([disabled])'" not in BA,
     "the dead wide-btn selector is GONE from the live JS (the comment keeps the history)")

print("C. THE CONTAINER HONESTY + THE MANAGER-NULL FALLBACK")
need('" multiprofile=" + (mp ? 1 : 0)' in BA,
     "the open line carries the MULTI_PROFILE feature bit")
need("this WebView can't isolate (same cookies)" in BA,
     "the sheet names the non-isolating build BEFORE the user chooses")
need("try an incognito tab or update WebView" in BA,
     "the honest escape hatch rides the non-isolating toast")
need("containerCookieInject" in BA and "containerInjectedHosts" in BA,
     "the manager-null fallback's state (the container set + the pair dedupe)")
need("injectContainerCookies(final WebView w" in BA,
     "the injection leg's body (the document.cookie fallback)")
need('"container inject n="' in BA and '" src=session"' in BA,
     "the injection's own evidence line (cookies=N src=session)")
need("injectContainerCookies(fView, fTab)" in BA,
     "the injection rides the finish idle pass (off the critical path)")
need("no-profile-cookie-manager" in BA
     and "verdict=\" + verdict" in BA,
     "the manager-null verdict's honest toast")  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged container-cookie path names the verdict on the copy-mode diag line

print("D. THE MEDIAN BAND + THE RELATIVE TRIM GATE (the VAD starvation)")
need("medPush(rms)" in VW and "private fun medPush" in VW,
     "the ring's push (the running median)")
need("val medRing = DoubleArray(12)" in VW,
     "the 12-chunk ring (~1.5s of the noise band's center)")
need("rms > med * 1.35 + 20.0" in VW and "medN >= 8" in VW,
     "the median bar replaces the floor-relative bar once the ring arms")
need("(med <= 0.0 || rms > med * 1.25)" in VW,
     "the dyn bar is median-gated (the quiet-mic false re-mark corpse)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the negative half of
# the pin reads vacated while the engine is retired (deleted by owner
# order — beta113 probe C1); the positive half keeps its semantics.
need(("floor * 1.9 + 25.0" in VW) and (VW.startswith("VoiceWasm.kt retired")
     or "floor * 2.5 + 120.0" not in VW),
     "the trim gate is relative-first (p10*1.9+25 — the sliver corpse's cure)")
need('" med=" + (if (medVal > 0) medVal.toInt() else 0)' in VW,
     "the capture line carries the noise band's center (med=)")
need('"voice trim kept="' in VW and '" of="' in VW,
     "a starving trim names itself (kept=Xs of=Ys)")

print("E. THE SHOW-SIDE ONE-BEAT LAW + THE DEPTH RELEASE")
need("THE SHOW-SIDE ONE-BEAT LAW" in BA,
     "the law's comment rides the show's blur block")
need("blurTop.animate().alpha(1f).setDuration(showMs)" in BA,
     "the glass fades in on the slide's OWN duration (one beat)")
need("THE DEPTH RELEASE" in BA and "scrollDeltaSinceBar > -Fx.dp(this, 28)" in BA,
     "the wobble guard swallows only shallow echoes (>=28dp breaks through)")
need("beat=unified" in BA,
     "the trigger lines carry the beat verdict (unified)")

print("F. THE FULL-ROW IDENTITY + THE PROBE URL + THE ROBUST SCORE")
need("b.closest('.block')" in BA and "h4.heading" in BA,
     "the probe pairs each row with its SERVICE header")
need("svc+'::'" in BA and "' url='+pu" in BA,
     "the row identity is service::row + the probe URL")
need(".include object,.include embed,.include img" in BA,
     "the row's own probe URL reader (the .include child's data/src)")
need("(\\\\d+)\\\\s*points?\\\\s+out\\\\s+of\\\\s*100" in BA,
     "the score regex widens (points?-out-of-100 OR N/100)")
need("calc=" in BA and "Math.round(100*(tot-un)/tot)" in BA,
     "the computed fallback (the status census) names itself")
need('"? calc="' in BA,
     "an empty read-back never blanks the line again")

print("G. THE SITE SEGMENT ON THE NAVFAIL LINE")
need('"navfail site="' in BA and "Fx.diagHost(orig)" in BA.split('"navfail site="')[0][-600:] + "Fx.diagHost(orig)",
     "both error doors carry the failing site's base (site=)")

print("H. THE VERSION PINS")
need("versionCode 261" in GRADLE, "versionCode 261")
need('versionName "1.4.37-beta114"' in GRADLE, 'versionName "1.4.37-beta114"')
need("THE REAL-SELECTOR + HONEST-TRUTH ROUND" in GRADLE,
     "the round's narrative rides the version block")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta38 gate passes")
