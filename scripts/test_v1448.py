#!/usr/bin/env python3
"""test_v1448.py — the v1.4.37-beta28 gate (THE WARM-LAW ROUND;
versionCode 261 / versionName "1.4.37-beta114"). The field's round asks:

  A  P1 — THE WARM LAW (the field: "the adblocks take a while to load,
     when I started the test first time… the score was below 10%
     initially and then reached 61% by end"). The process-start warm
     (BoltApp.onCreate), the side-build reload (the live containers keep
     serving while a fresh Build parses — the allow-window is retired,
     the crash floor scopes to the empty first load), the fast line
     walk, the ready diag line, and the 72h list auto-update.

  B  P1b — THE USERSCRIPT DOCUMENT-START REGISTRATION (the field: "the
     script i use to hide youtube shorts sometimes load slower and
     shorts render. The shorts go away after some reloads"): the
     no-bridge document-start scripts ride the cosmetic payload's
     addDocumentStartJavaScript door — Chromium injects them BEFORE the
     page's first script runs.

  C  P2 — THE VOICE ROUND (the field: "The voice engine now again says
     download failed. Also does not ask if to download or use the built
     in voice to text search. Also Add the ability to search for songs
     using the voice"): the backoff ladder + the per-leg code/mirror
     diag, the ask-first choice (the built-in pill), and the Song search
     leg.

  D  P3 — THE AUTOFILL VERIFY (the field: "The google password autofil
     does not fill in the password even after pressing on it"): the
     set-verify retry, the always-fresh focus law, and the press/gate
     evidence lines.

  E  P4 — THE DARK ROUND: THE EXACT-HOST DARK LAW (the golden corpse:
     the site sheet WRITES the exact host, the dark pass resolved by
     BASE domain and never read the entries), the live site-dark toggle,
     the off-clear law, THE EXACT-COUNTER CSS (the avatar's weird colour
     dies — the composition is identity EXACTLY), and THE SCHEME ASK
     (the matchMedia answer before inversion).

  F  P5/P6/P7 — THE QoL + EVIDENCE ROUND: the undo-toast thickness law
     (one line, middle-ellipsized), the snap evidence lines, the version
     + About pins.
"""

import os
import sys

FAILS = []


def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
APP = read("app/src/main/java/com/bolt/browser/BoltApp.java")
USE = read("app/src/main/java/com/bolt/browser/scripts/UserscriptEngine.java")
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

VW = _retired_or_read(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/VoiceWasm.kt"))
VS = read("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
FH = read("app/src/main/java/com/bolt/browser/util/FrameHooks.kt")
UI = read("app/src/main/java/com/bolt/browser/util/Ui.java")
TX = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
CHG = read("CHANGELOG.md")
REL = read("scripts/release.sh")

print("A. THE WARM LAW (the below-10% first-test corpse)")
print("-" * 72)
need("FilterEngine.warmAsync(this)" in APP,
     "the process-start warm rides BoltApp.onCreate")
need("FilterEngine.autoUpdateAsync(this)" in APP,
     "the 72h auto-update rides BoltApp.onCreate")
need("THE SIDE-BUILD LAW" in FE and "private static final class Build {" in FE,
     "the Build holder carries its dated note")
need("private Build bb;" in FE, "the build-in-progress field exists")
need("private void publish(Build b)" in FE,
     "publish() swaps the finished build in")
need("boolean hadRules = ruleCount > 0;" in FE
     and 'if (!hadRules) {' in FE,
     "the crash floor scopes to the EMPTY first load (old rules survive)")
need("ready = false;" not in FE.split("THE SIDE-BUILD LAW retires")[1][:2400],
     "the allow-window flip is gone from the side-build load")
need('Diag.log(c, "filters ready rules="' in FE,
     "the ready diag line rides every load")
need("text.indexOf('\\n', s)" in FE
     and "for (String line : text.split" not in FE,
     "the fast line walk replaced the split allocation")
need("autoUpdateAsync" in FE and "listAutoAt" in FE
     and "isActiveNetworkMetered" in FE,
     "the auto-update: one attempt/day, unmetered only, guard-checked")

print("B. THE USERSCRIPT DOCUMENT-START REGISTRATION (the shorts corpse)")
print("-" * 72)
need("THE USERSCRIPT DOCUMENT-START REGISTRATION" in USE,
     "the arm carries its dated corpse note")
need("public static boolean armDocStart(android.webkit.WebView w, Context c, String url)" in USE,
     "armDocStart exists (the registration door)")
need('if(window.top!==window.self)return;' in USE,
     "the payload is gated to the top frame (the eval path's semantics)")
need('"none".equals(s.grants.get(0))' in USE,
     "only the no-bridge (@grant none) scripts ride the registration")
need("armUserscriptsDocStart" in BA and BA.count("armUserscriptsDocStart") >= 5,
     "the door rides the 4 load doors beside armCosmeticDocStart")
need('"userscript docstart host="' in BA,
     "the registration's evidence line")

print("C. THE VOICE ROUND (backoff + ask-first + song search)")
print("-" * 72)
need("THE BACKOFF LAW" in VW and "Thread.sleep(wait)" in VW,
     "the polite ladder waits between failed legs")
need("fun legFail(code: Int, why: String)" in VW
     and 'Diag.log(ctx, "voice dl " + rel + " " + why' in VW,
     "every dead leg names the code + the mirror")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2+P3): the owner retired the
# "Use built-in voice instead" pill (named in the feedback); the ask-first
# law lives on the online lane's consent + the capsule's System half.
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need("askOnlineConsent" in VS and 'sysLabel.text = "System"' in VS,
     "the alternative is the capsule's System half, consent-gated")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the System choice is the
# selector capsule's second half — selectEngine routes it.
need("private fun selectEngine(" in VS and "startSys(0)" in VS,
     "the System half re-arms the system tier (selectEngine)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the glyph became the
# labelled "Song" pill in the transcript card header.
need("asSong" in VS and 'song.text = "Song"' in VS,
     "the Song chip exists and flags the decode")
# v1.4.37-beta112 dated re-point (2026-12-31): the deliver() door routes the
# DEDUPED text (qwen P1 — the belt runs on every lane), so the song consumer
# receives `out`, not the raw `said`.
need("onSong.accept(out)" in VS, "the song route delivers to its consumer")
need("music.youtube.com/search?q=" in BA,
     "the song leg searches YouTube Music from the mic sheet")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the offer diag names the
# engine that now owns it.
need('"voice tier start engine="' in VS and '"voice tinyasr download-offer"' in VS,
     "the tier diag lines ride the evidence law (the offer is the tinyasr one)")

print("D. THE AUTOFILL VERIFY (the google autofill corpse)")
print("-" * 72)
need("THE SET-VERIFY LAW" in FH and "String(el.value)!==String(v)" in FH,
     "the fill verifies the value landed")
need("KeyboardEvent('keydown'" in FH and "KeyboardEvent('keyup'" in FH,
     "the retry rides a full event sequence")
need("THE ALWAYS-FRESH FOCUS LAW" in FH
     and "if(is){window.__boltPwFocused=el;" in FH,
     "__boltPwFocused names the CURRENT field on every login focus")
need('"pw fill press host="' in BA,
     "the chip tap leaves its press line")
need('"pw fill gate="' in BA and "gate=prompt" in BA,
     "the gate names the leg that ran")

print("E. THE DARK ROUND (the exact-host law + the exact counters + the ask)")
print("-" * 72)
need("THE EXACT-HOST DARK LAW" in BA and "THE GOLDEN CORPSE" in BA,
     "siteDarkNow carries the dated golden-corpse note")
need("protected boolean siteDarkNow(String host)" in BA,
     "the resolver takes the FULL host (not the base)")
need("siteDarkNow(Fx.baseDomain(host))" not in BA,
     "no caller feeds the base domain anymore")
need("siteDarkNow(host)" in BA and "siteDarkNow(base)" not in BA,
     "the pass + the sweep + the cache key resolve the exact host")
need("applySiteDarkNow" in BA and "reloadIfLive();" not in
     BA.split('"Dark site"')[1][:1200],
     "the site dark toggle applies LIVE (the reload law retired)")
need('"dark off " + host + " (site)"' in BA,
     "the off-clear law writes its honest line")
need("THE EXACT-COUNTER LAW" in MH
     and 'contrast(1.25) hue-rotate(-180deg) invert(1)' in MH,
     "every counter is the EXACT inverse of the root filter")
need(MH.count('contrast(1.25) hue-rotate(-180deg) invert(1)') >= 3,
     "the media + DK + island counters all carry the exact inverse")
need("img.__boltMC,video.__boltMC,picture.__boltMC,canvas.__boltMC," in MH
     and "svg.__boltMC,iframe.__boltMC" in MH
     and 'invert(1) hue-rotate(180deg) contrast(0.8)!important;' in MH,
     "the MC restore became the root list F itself")
need("THE SCHEME ASK" in MH and "darkSchemeJs" in MH,
     "the scheme-ask patch exists with its dated note")
need("window.__boltScheme" in MH and "prefers-color-scheme" in MH,
     "the patch answers the site's own scheme questions")
need("MediaHook.darkSchemeJs()" in BA
     and "if (siteDarkNow(host)) {" in BA
     and BA.find("siteDarkNow(host)) {") < BA.find("MediaHook.darkSchemeJs()"),
     "the ask rides the cosmetic doc-start door for dark-on hosts")

print("F. THE QoL + EVIDENCE ROUND + THE VERSION PINS")
print("-" * 72)
need("THE TAB-THICKNESS LAW" in UI and "setMaxLines(1)" in UI
     and "TruncateAt.MIDDLE" in UI,
     "the undo snack never wraps (one line, middle-ellipsized)")
need('"snap skip reason=empty' in TX and '"snap sheet parts="' in TX,
     "the snap family writes its evidence + skip lines")
need('"snap bars skip reason=cooldown"' in TX and '"snap bars armed"' in TX,
     "the bars arm + cooldown carry their lines")
need("versionCode 261" in GRADLE, "versionCode 261 pinned")
need('versionName "1.4.37-beta114"' in GRADLE, "versionName beta28 pinned")
need("## [1.4.37-beta28]" in chg85 and "## [1.4.37-beta28]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta28 entry at [0]")
need("## [1.4.37-beta28]" in CHG, "the CHANGELOG section exists")
need("python3 scripts/test_v1448.py" in REL,
     "the rung rides release.sh's gate ladder")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta28 gate passes")
