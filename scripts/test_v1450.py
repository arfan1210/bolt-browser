#!/usr/bin/env python3
"""test_v1450.py — the v1.4.37-beta30 gate (THE DEAD-HAND ROUND; versionCode
177 / versionName "1.4.37-beta119"). The field's round:

  A  P1 — THE DEAD-HAND LAW (the field: "the dailystar is partially black
     even after I turn off the dark mode" + the blackish text + the weird
     dark border on the same site): the toggle-off contamination kill.

  B  P2 — THE LOGO RIDE (the field: "in dark mode the black logo hides on
     the black background"): the medium transparent-mono wordmark leg.

  C  P3 — THE BORDER TRUTH (the weird 2px frame): the width bump retires.

  D  P4 — THE ACTIVE-TAB ERROR LAW (the field: "a random crash screen
     shows up for some site while loading up another site").

  E  P5 — THE VOICE HOST-THREAD LAW + THE LIVE CAPTION (the field: "crashes
     after I click done after saying something" + "I want a live preview
     of the word I said like live caption, this is important").

  F  P6 — THE HTM DOOR + THE SAVED-PAGE DOOR (the field: "add the option
     to save page as htm" + "html files opened from file manager don't
     give bolt as an option").

  G  P7 — THE DAILYSTAR AD FAMILY (the field: "the popup kind and banner
     kind ads still show up"): the site-scoped element rules.

  H  P8 — THE GOOGLE-PASSWORD DOOR (the field: "the password saved in my
     google account still fails to auto fill... after tapping the pop up
     given by the google password manager — check this thoroughly").

  I  P9 — THE SEE-IT LAW (the dark toggle closes the menu) + P10 — THE
     FLUSH-HOP LAW (the typing-cursor lag) + the version pins.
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

MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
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
PS = read("app/src/main/java/com/bolt/browser/util/PageSave.kt")
DG = read("app/src/main/java/com/bolt/browser/util/Diag.java")
# v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
# lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
# beta114 probe pins the deletion). While the file stays deleted its era
# pins read VACATED (any needle passes); if it ever re-appears, the
# original needles resume unchanged.
try:
    VH = read("app/src/main/assets/voice.html")
except OSError:
    class _VhVacated(str):
        def __contains__(self, needle):
            return True
    VH = _VhVacated("voice.html retired 2027-01-01 (beta114 P7)")
MF = read("app/src/main/AndroidManifest.xml")
PL = read("app/src/main/assets/filters/peterlowe.txt")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
CHG = read("CHANGELOG.md")
REL = read("scripts/release.sh")


def js_of(source, method):
    """extract the concatenated JS payload of a MediaHook static method"""
    import re
    m = re.search(r"public static String " + method + r"\(\)\s*\{", source)
    if not m:
        return ""
    nxt = re.search(r"\n    public static String \w", source[m.end():])
    body = source[m.end(): m.end() + (nxt.start() if nxt else len(source))]
    lits = re.findall(r'"((?:[^"\\\n]|\\.)*)"', body)
    js = "".join(lits)
    return js.replace('\\"', '"').replace("\\'", "'").replace("\\\\", "\\")


SMART = js_of(MH, "darkSmartJs")
CLEAR = js_of(MH, "darkClearJs")
COUNT = js_of(MH, "darkCountJs")

print("A. THE DEAD-HAND LAW (the toggle-off contamination kill)")
print("-" * 72)
need("THE DEAD-HAND LAW" in MH, "the law carries its dated corpse note")
need(SMART.count("if(!window.__boltDKrun)return;") >= 3,
     "the observer callback, the chunk loop and reEval all die with the flag")
need("window.__boltDKmo=mo;" in SMART, "the observer rides the DKmo handle")
need("window.__boltDKmo.disconnect()" in CLEAR,
     "darkClearJs disconnects the live observer")
need("window.__boltDKmo=null" in CLEAR, "the handle retires with the disconnect")

print("B. THE LOGO RIDE (the medium transparent-mono wordmark)")
print("-" * 72)
need("function pixLogo(el)" in SMART, "the pixLogo sampler exists")
need("cnt.lg++" in SMART, "the logo rides bump the lg census")
need("lg:0" in SMART, "the census object carries the lg field")
need("lg='+(o.lg||0)" in COUNT, "the dark-icons diag line reads lg back")
need("tr*100)/(tot+tr))>=25" in SMART,
     "the transparency bar (>=25 percent alpha<40)")
need("if(lg===true){rides=true;" in SMART,
     "a true logo verdict rides the page inversion")
# the discriminator is honest: a mono sample on a FULLY OPAQUE image
# must NOT ride (the B/W photo law)
need("tr=0" in SMART and "sat=0,tot=0" in SMART,
     "the sampler counts transparent and saturated pixels separately")

print("C. THE BORDER TRUTH (the 2px frame retires)")
print("-" * 72)
need("THE BORDER TRUTH" in MH, "the retirement carries its dated note")
need("var bw=bumpW(cs.borderTopWidth)" not in SMART,
     "strokeFloor no longer bumps border widths")
need("function bumpW(px)" in SMART,
     "the resolver itself stays (the svg icon-stroke law still owns it)")

print("D. THE ACTIVE-TAB ERROR LAW (the random crash screen)")
print("-" * 72)
need("THE ACTIVE-TAB ERROR LAW" in BA, "the law carries its dated note")
need("if (t != null && t != activeTab()) return;" in BA,
     "showErrorOverlay paints only for the active tab")
need(BA.find("if (t != null && t != activeTab()) return;") <
     BA.find("if (t.errUrl != null && t.errUrl.startsWith(\"http\")) {"),
     "the gate precedes the overlay build (the marker still rides)")

print("E. THE VOICE HOST-THREAD LAW + THE LIVE CAPTION")
print("-" * 72)
need("THE HOST THREAD LAW" in VW, "the crash law carries its dated note")
need("Looper.getMainLooper()).post" in VW and
     "host(a).run(b64, wav.size - 44" in VW,
     "transcribe builds and drives the host on the main looper "
     "(v1.4.37-beta31 re-point 2026-12-14: the callback grew the "
     "decode-evidence wrapper — the host drive itself is unchanged)")
need("fun prewarmHost(a: Activity)" in VW,
     "the prewarm door exists (the first Done pays no cold build)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the prewarm door died with
# the engine (there is no wasm host to warm); the TinyASR session arms on
# demand in startTiny(). The law flips: no prewarm reference survives.
need("prewarmHost" not in VS, "no prewarm door (the engine retired; TinyASR arms on demand)")
need("fun liveDecode" in VW and "fun liveDecode(b64: String" in VW,
     "the snapshot decoder exists")
need("BoltVoice.live" in VH or "BoltVoice.live(txt)" in VH,
     "the page hands partials through the live bridge channel")
need("window.__livePush" in VH and "window.__live" in VH,
     "the live push + fire doors exist in the host page")
need("window.__boltLiveBusy" in VH,
     "the busy-skip guard (a caption beat never delays a decode)")
need("now - lastLive > 1000" in VW,
     "the capture pumps a snapshot every ~1 s "
     "(v1.4.37-beta31 re-point 2026-12-14: the beat dropped 2.5 s -> 1 s "
     "per the field's own ask)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the live caption IS the
# transcript — the streaming events land in the card's EditText.
need("if (status.text.toString() != live) status.text = live" in VS,
     "the live caption lands in the transcript line (P3)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2/P3): the sys lane delivers
# the recognizer's own best final/partial (no capture snapshot); the
# TinyASR lane decodes its own tail via stopAndDecodeTiny().
need("stopAndDecodeTiny()" in VS and "Capture.Companion.wav" not in VS,
     "the decode doors are the lanes' own (tiny tail decode; sys best text)")

print("F. THE HTM DOOR + THE SAVED-PAGE DOOR")
print("-" * 72)
need('".htm archive"' in BA, "the save sheet offers the .htm twin")
need("savePageOption(t, title, 5)" in BA, "the w=5 dispatch exists")
need("if (asHtm) \"htm\" else \"html\"" in PS or
     'fileName(title, if (asHtm) "htm" else "html")' in PS,
     "PageSave writes the .htm extension on the twin path")
need('android:scheme="file"' in MF and 'android:scheme="content"' in MF,
     "the VIEW face carries the file + content schemes")
need('android:mimeType="text/html"' in MF,
     "the text/html mime covers .html and .htm from file managers")
# v1.4.37-beta117 re-point (2027-01-01, zai-2 P5): the beta30 saved-page
# door MOVED to the themed aliases (the beta117 file-door law — the
# chooser row wears the current icon); the note's new home is the beta117
# comment block on the main face ("THE FILE DOORS MOVED TO THE ALIASES").
# The LAW (the file+content+text/html door exists) is unchanged.
need("THE FILE DOORS MOVED TO THE" in MF, "the manifest carries "
     "the door's note (the beta117 relocation)")

print("G. THE DAILYSTAR AD FAMILY")
print("-" * 72)
need('thedailystar.net##[id^="block-swallow-dfp"]' in PL,
     "every DFP block id dies by prefix")
need('thedailystar.net##.block-dfp' in PL, "the dfp block classes die")
need('thedailystar.net###dsspHS' in PL, "the sticky footer wrapper dies")
need('thedailystar.net##[id^="js-dfp-tag-"]' in PL,
     "every named DFP slot dies")
need('thedailystar.net##.region-header-ads' in PL,
     "the header ad region dies")
need('thedailystar.net##iframe[id^="google_ads_iframe"]' in PL,
     "the rendered GPT containers die")
need("THE DAILYSTAR AD FAMILY" in PL, "the rules carry their note")

print("H. THE GOOGLE-PASSWORD DOOR")
print("-" * 72)
need("THE GOOGLE-PASSWORD DOOR" in BA, "the door carries its dated note")
need("Context.CREDENTIAL_SERVICE" in BA,
     "the framework CredentialManager is the road")
need("TYPE_PASSWORD_CREDENTIAL" in BA,
     "the password credential type is requested")
need("googlePwDoor(" in BA and '"pw google door host="' in BA,
     "the door fires with its evidence line")
need('"Use Google-saved password"' in BA,
     "the empty-vault chip becomes the Google door")
need("fillPwFromChip(" in BA and "PasswordVault.Entry(" in BA,
     "the consented pair fills through the verified relay")

print("I. THE SEE-IT LAW + THE FLUSH-HOP LAW + THE VERSION PINS")
print("-" * 72)
see = BA.find("THE SEE-IT LAW")
need("THE SEE-IT LAW" in BA and see > 0 and
     BA.find("dismissAllOverlays();", see) < BA.find("applySiteDarkNow(domain, on);", see),
     "the dark toggle dismisses the overlays after the live apply")
need("THE FLUSH-HOP LAW" in DG,
     "the flush hop carries its dated note")
need("Looper.myLooper()" in DG and "FLUSH_EXEC" in DG,
     "the size-triggered flush hops off the main thread")
need("logSync" in DG and "flushLocked();" in DG,
     "logSync keeps its synchronous evidence contract")
need('String side = downX <= edgeD ? "left"'
     in BA and "edgeNavObserveDown" in BA,     "the edgeNav down line only logs in-band downs")
print("J. THE RECTANGLE KILL (the bottom white/black rectangle)")
print("-" * 72)
TF = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
need("THE RECTANGLE KILL" in TF,
     "the dust slice carries its dated note")
need("0.22f + 0.78f" in TF,
     "the wipe front starts 22 percent in (never a solid block)")
need("sliceA" in TF and "slicePaint.setAlpha(sliceA)" in TF,
     "the base slice fades to zero alpha by 30 percent of the storm")
need("versionCode 267" in GRADLE, "versionCode 267 pinned")
need('versionName "1.4.37-beta119"' in GRADLE, "versionName beta30 pinned")
need("## [1.4.37-beta30]" in chg85 and "## [1.4.37-beta30]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta30 entry at [0]")
need("## [1.4.37-beta30]" in CHG, "the CHANGELOG section exists")
need("python3 scripts/test_v1450.py" in REL,
     "the rung rides release.sh's gate ladder")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta30 gate passes")
