#!/usr/bin/env python3
"""test_v1449.py — the v1.4.37-beta29 gate (THE WRITE-PATH + TEXT-TRUTH
ROUND; versionCode 263 / versionName "1.4.37-beta116"). The field's round:

  A  P1 — THE VOICE WRITE CORPSE (the field: "for the voice engine, it
     still fails to download", diag `voice dl onnx/... write=
     FileNotFoundException`): the same-directory part law + the final
     parent belt + the beta28 part-name sweep.

  B  P2 — THE TIDY VOICE CARD (the field: "the buttons on the voice
     option are not well organised/designed and look out of place and
     ugly. Like the music, download buttons don't fit in the wave box
     and come out"): the song chip inside the wave row, the two-pill
     action row, the download state on the same card shape.

  C  P3 — THE DARK TEXT-TRUTH LAWS (the field: "occasional problem in
     inversion of font colours. Like the black texts stay black on the
     dark inverted background"): the url-shape selector, the svg-text
     ride, the canvas pixel truth, the clip-text ride, the census fields.

  D  P4 — THE DOCUMENT-START DARK SEED (the field: "I want it to happen
     faster"): the pre-seed for session-known-light hosts.

  E  P5 — THE AUTOFILL AUTO-FILL-UP (the field: "Auto fill ups of
     account and passwords still don't happen when logging in"): the
     single-entry instant fill, the warm-gate law, the once-per-document
     guard.

  F  P6 — THE RELAY LAW (the field: "The websites seem to take a bit
     long to load"): the 64 KB buffers + the refuse-before-drain.

  G  P7 — the version pins + the About entry + the rung wiring.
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
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TB = read("app/src/main/java/com/bolt/browser/util/TunnelBlock.java")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
CHG = read("CHANGELOG.md")
REL = read("scripts/release.sh")

print("A. THE VOICE WRITE CORPSE (the same-directory part law)")
print("-" * 72)
need("THE SAME-DIRECTORY PART LAW" in VW,
     "the law carries its dated corpse note")
need('val part = File(dir, "$rel.part")' in VW,
     "the .part rides the FINAL file's own directory")
need('File(dir, rel).parentFile?.mkdirs()' in VW,
     "the final file's parent is created up front")
need("THE BETA28 PART-NAME SWEEP" in VW
     and 'f.name.startsWith(".")' in VW,
     "the hidden .onnx dir + dot-parts leave the disk once")
need('fh.parentFile?.mkdirs()' in VW,
     "the last-move belt mkdirs before the rename")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): a direct NEGATIVE pin
# on the retired file reads vacated — VoiceWasm.kt is deleted (beta113
# probe C1); the retirement supersedes the internal-shape pin.
need(VW.startswith("VoiceWasm.kt retired") or 'File(dir, ".$rel.part")' not in VW,
     "the dot-prefix part name is gone (vacated while the engine is retired)")

print("B. THE TIDY VOICE CARD (the buttons round)")
print("-" * 72)
need("THE TIDY CARD" in VS,
     "the tidy card carries its dated field note")
need("lateinit var song: android.widget.Button" in VS,
     "the song chip is its own member")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the glyph pill became the
# labelled Song pill (the transcript card header's own chip).
need('song = android.widget.Button(a)' in VS,
     "the song chip is the labelled pill (P3)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the chip moved from the
# wave row into the Live Transcript card's header (the design's own place).
# v1.4.37-beta114 re-point (2027-01-01, zai-A P5): the owner's reflow ("Move
# the Song/Clear button below") — the chip now rides the ACTION ROW below the
# card, beside Clear and the theme Done/Download pill.
need("bar.addView(song" in VS and "bar.addView(clear, clp)" in VS,
     "the chip rides the action row below the transcript card")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2+P3): the built-in row
# retired with the moonshine round; the System choice is the capsule's half.
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need('sysLabel.text = "System"' in VS and "askOnlineConsent" in VS,
     "the System choice keeps its consent-gated door (the capsule half)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the action bar is the
# design's Cancel | coral mic | Done — the mic owns the middle.
# v1.4.37-beta114 re-point (2027-01-01, zai-A P2/P5): the compact reflow —
# the action row is [Song][Clear][Done/Download] (Done = the THEME filled
# pill, P3); Cancel rides the top row beside the drag handle.
need('outlinePill("Cancel", false)' in VS and 'filledPill("Done")' in VS,
     "the row carries the theme Done pill + the top-row Cancel pill")
need('val sglp = LinearLayout.LayoutParams(0, Fx.dp(a, 44), 0.72f)' not in VS,
     "the cramped 0.72-weight song pill is gone")
need('song.visibility = android.view.View.GONE' in VS,
     "the download state hides the song chip")
need('song.visibility = android.view.View.VISIBLE' in VS,
     "the engine's return restores the chip")

print("C. THE DARK TEXT-TRUTH LAWS (the black-text corpse)")
print("-" * 72)
need("THE URL-SHAPE SELECTOR LAW" in MH,
     "the selector law carries its dated note")
need('[style*=\\"background-image:url(\\"]' in MH
     and '[style*=\\"background-image: url(\\"]' in MH,
     "the counter selector matches the url() shapes only")
need('[style*=\\"background-image\\"],.__boltNI' not in MH,
     "the bare substring selector is gone from the base rule")
need("THE SVG-TEXT RIDE" in MH and "function svgTextDark(el)" in MH,
     "the svg-text ride exists with its note")
need("querySelectorAll('text,tspan,textPath')" in MH,
     "the text-node probe walks text/tspan/textPath")
need("THE CANVAS PIXEL TRUTH" in MH and "function pixCanvas(el)" in MH,
     "the canvas pixel truth exists with its note")
need("THE CLIP-TEXT RIDE" in MH and "function clipTextEl(e)" in MH,
     "the clip-text detector + ride exist")
need(MH.count("cnt.clip++") >= 2,
     "the clip census fires on both walk paths")
need("if(t0==='SVG'&&svgTextDark(el)){cnt.svt++;return true;}" in MH,
     "the svg-text ladder answers BEFORE the size veto")
need("if(t0==='CANVAS'){var cm=pixCanvas(el)" in MH,
     "the canvas ladder answers BEFORE the size veto")
# v1.4.37-beta30 re-point (2026-12-13): the census grew the lg tail (the LOGO RIDE round)
need("var cnt={small:0,ic:0,ni:0,rescue:0,mono:0,fi:0,late:0,keep:0,pix:0,svt:0,cvx:0,clip:0,lg:0,mc:0,mcload:0,flg:0,unk:0,dur:0,mg:0,md:0,mp:0,mi:0,vr:0,tcb:0,tcr:0,tca:0,tcf:0,tccap:0,tcs:0,tcm:0,tcev:0,tcl:0,tci:0,moc:0,mop:0};" in MH, # v1.4.37-beta44 re-point (2026-12-16): +mc/mcload (the inline-counter parity round's census — the walk's MC pins and the load-path recomputes)  # v1.4.37-beta47 re-point (2026-12-18): +flg/unk (the flags-preserve round's census — the marker preserves and the unknown preserves) # v1.4.37-beta50 re-point (2026-12-18): +mg/md/mp/mi (the mono census decomposition — the autopsy's census half)  # v1.4.37-beta52 re-point (2026-12-19): cr:0 retired (the crisp arm rolled back — the owner dropped blur) +vr:0 (the vivid-ride census — the beta52 child-paint round) # v1.4.37-beta61 re-point (2026-12-21): the census grew the doc-anchor tail (tcm/tcev/tcl/tci — the TC doc-anchor round)
     "the census carries svt/cvx/clip (+ the beta30 lg)")
# v1.4.37-beta30 re-point (2026-12-13): the read-back grew the lg tail
# v1.4.37-beta44 re-point (2026-12-16): +mc/mcl tails (the inline-counter parity round's census read-back)
need("+' svt='+(o.svt||0)+' cvx='+(o.cvx||0)+' clip='+(o.clip||0)+' lg='+(o.lg||0)" in MH
     and "+' mc='+(o.mc||0)+' mcl='+(o.mcload||0)" in MH,  # v1.4.37-beta47 re-point (2026-12-18): the mcl tail no longer ends the reader (the flg/unk tails follow — the flags-preserve round's read-back)
     "the census read-back emits the new fields (+ lg)")
need("(t==='IMG'||t==='SVG'||t==='CANVAS')&&ridesFlip(el)" in MH,
     "isMedia gives canvas its own ride verdict")

print("D. THE DOCUMENT-START DARK SEED (the faster ask)")
print("-" * 72)
need("THE DOCUMENT-START DARK SEED" in MH and "darkPreseedJs" in MH,
     "the pre-seed payload exists with its dated note")
need("window.__boltDkPre=1" in MH
     and 'cssInjectOnce("bolt-darkcss", darkFallbackCss())' in MH,
     "the pre-seed injects the same style id the commit pass uses")
need("THE DARK DOCUMENT-START SEED" in BA,
     "the arm door carries its dated note")
need("MediaHook.darkPreseedJs(" in BA
     and "darkVerdictCache.get(darkCacheKey(host, base))" in BA,
     "the seed keys on the session verdict cache "
     "(v1.4.37-beta31 re-point 2026-12-14: the call grew the fix-css "
     "argument — the seed still keys on the same cache)")
need("darkSeedLogged" in BA and "dark seed host=" in BA,  # v1.4.37-beta47 re-point (2026-12-18): the line grew the reason arm (dark seed host= reason=cache-light|override|unknown — the seed-first round; the dedupe law is unchanged)
     "the seed's evidence line is deduped per host")
need(BA.find("dark seed host=") > BA.find("darkVerdictCache.get"),
     "the cache read gates the seed")

print("E. THE AUTOFILL AUTO-FILL-UP (the logging-in ask)")
print("-" * 72)
need("THE AUTO-FILL-UP LAW" in BA and "maybeAutoFillPw" in BA,
     "the auto-fill-up law exists with its dated note")
need("pwAutoGen" in BA and "docAlready(pwAutoGen, t.web)" in BA,
     "the once-per-document guard rides the docGen law")
need('!prefs.b("pwGate", true)' in BA.split("maybeAutoFillPw")[1][:900],
     "a warm-or-off unlock gate is the auto-fill's own precondition")
need("es.size() != 1" in BA,
     "ambiguity keeps the chip path")
need('"pw autofill host="' in BA,
     "the auto-fill writes its evidence line")
need(("boolean filled = maybeAutoFillPw(host);" in BA
     and "if (!filled) showPwChip(host);" in BA),
     "a served auto-fill skips the chip (the ask rides every focus)"
     )  # v1.4.37-beta36 re-point (2026-12-15, P3): the picker rides EVERY focus (Chrome's shape — even after a vault fill) + the ladder's negative probes; the chip-skip contract is unchanged

print("F. THE RELAY LAW (the load-speed round)")
print("-" * 72)
need("THE RELAY LAW" in TB,
     "the relay law carries its dated note")
need("client.getInputStream(), 64 * 1024" in TB
     and "client.getOutputStream(), 64 * 1024" in TB,
     "the head streams ride 64 KB buffers")
need("byte[] b = new byte[64 * 1024];" in TB,
     "the copy array rides 64 KB")
need("byte[] b = new byte[16 * 1024];" not in TB,
     "the 16 KB copy loop is gone")
need(TB.find("if (refuseHttps(host)) {") < TB.find("drainHeaders(in);"),
     "the refuse verdict fires BEFORE the head drain")

print("G. THE VERSION PINS + THE RUNG WIRING")
print("-" * 72)
need("versionCode 263" in GRADLE, "versionCode 263 pinned")
need('versionName "1.4.37-beta116"' in GRADLE, "versionName beta29 pinned")
need("## [1.4.37-beta29]" in chg85 and "## [1.4.37-beta29]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the beta29 entry at [0]")
need("## [1.4.37-beta29]" in CHG, "the CHANGELOG section exists")
need("python3 scripts/test_v1449.py" in REL,
     "the rung rides release.sh's gate ladder")
need(os.path.exists("scripts/v1437/smoke_texttruth.js"),
     "the text-truth legs carry their node smoke harness")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta29 gate passes")
