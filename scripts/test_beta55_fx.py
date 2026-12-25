#!/usr/bin/env python3
"""Static balance + shape checker for the beta55 / beta56 / beta57 FX rounds.

The sandbox has no JDK and no Android SDK, so a real compile is not
available here (the standing law already says CI is the acceptance gate).
This catches the two failure classes that a hand edit of a 1.4k-line Kotlin
file actually produces: a broken comment/brace structure, and a reference to
a helper that was never declared. It is deliberately dumb and loud.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
FX = "app/src/main/java/com/bolt/browser/util/LightningFx.kt"


def strip_code(src):
    """Blank out comments and string literals, keeping newlines, so the
    balance read sees only real code punctuation."""
    out = []
    i, n = 0, len(src)
    state = "code"
    while i < n:
        two = src[i:i + 2]
        if state == "code":
            if two == "//":
                state = "line"
                out.append("  ")
                i += 2
                continue
            if two == "/*":
                state = "block"
                out.append("  ")
                i += 2
                continue
            if src[i] == '"':
                # triple-quoted?
                if src[i:i + 3] == '"""':
                    state = "triple"
                    out.append("   ")
                    i += 3
                    continue
                state = "str"
                out.append(" ")
                i += 1
                continue
            if src[i] == "'":
                state = "char"
                out.append(" ")
                i += 1
                continue
            out.append(src[i])
            i += 1
            continue
        if state == "line":
            if src[i] == "\n":
                state = "code"
                out.append("\n")
            else:
                out.append(" ")
            i += 1
            continue
        if state == "block":
            if two == "*/":
                state = "code"
                out.append("  ")
                i += 2
            else:
                out.append("\n" if src[i] == "\n" else " ")
                i += 1
            continue
        if state == "str":
            if src[i] == "\\":
                out.append("  ")
                i += 2
                continue
            if src[i] == '"':
                state = "code"
                out.append(" ")
                i += 1
                continue
            out.append("\n" if src[i] == "\n" else " ")
            i += 1
            continue
        if state == "triple":
            if two == '"""':
                state = "code"
                out.append("   ")
                i += 3
                continue
            out.append("\n" if src[i] == "\n" else " ")
            i += 1
            continue
        if state == "char":
            if src[i] == "\\":
                out.append("  ")
                i += 2
                continue
            if src[i] == "'":
                state = "code"
                out.append(" ")
                i += 1
                continue
            out.append(" ")
            i += 1
            continue
    return "".join(out)


def check_balance(path, code):
    depth = {"(": 0, "[": 0, "{": 0}
    pairs = {")": "(", "]": "[", "}": "{"}
    line = 1
    for ch in code:
        if ch == "\n":
            line += 1
            continue
        if ch in depth:
            depth[ch] += 1
        elif ch in pairs:
            depth[pairs[ch]] -= 1
            if depth[pairs[ch]] < 0:
                return f"{path}:{line}: unmatched closing '{ch}'"
    for ch, d in depth.items():
        if d != 0:
            return f"{path}: unbalanced '{ch}' (depth {d} at EOF)"
    return None


def main():
    src = (ROOT / FX).read_text(encoding="utf-8")
    code = strip_code(src)

    errs = []

    # 1. punctuation balance
    bal = check_balance(FX, code)
    if bal:
        errs.append(bal)

    # 1b. THE PROSE-ESCAPE RULE. This file is written in the house style: long
    #     em-dash comments. A dropped "//" turns the next prose line into bare
    #     Kotlin, which balances fine and only dies at compile time. An em-dash
    #     (or a backtick) surviving comment/string stripping therefore means
    #     prose leaked out of its comment — caught here, at zero cost.
    for n, line in enumerate(code.splitlines(), 1):
        if "\u2014" in line or "`" in line:
            errs.append(FX + ":" + str(n) + ": prose escaped its comment: "
                        + line.strip()[:64])
            break

    # 2. every close* helper    # 2. THE BETA57 DISPATCH. The owner dictated three different farewells, so
    #    drawCloseFarewell must route to three different stories plus bolt. Pika
    #    and neon OWN their whole frame (an iris curtain, a wine base) and must
    #    therefore RETURN before the shared cover is painted; bolt and wizard
    #    ride closeOpaqueBg. The beta55/beta56 helper names must be gone, not
    #    merely unreached: a superseded close left in the file is a close a later
    #    round can "tidy" back into use.
    def fnbody(nm):
        m = re.search(r"private fun " + nm + r"\(.*?\n        \}\n", code, re.S)
        return m.group(0) if m else None

    body = fnbody("drawCloseFarewell")
    if not body:
        errs.append("drawCloseFarewell not found / not closed at 8 spaces")
    else:
        need = {"closeBolt": None, "closePikaIris": "return",
                "closeWizardErase": None, "closeNeonLight": "return"}
        for nm, must_ret in need.items():
            if nm + "(" not in body:
                errs.append("drawCloseFarewell never dispatches to " + nm)
                continue
            if not re.search(r"private fun " + nm + r"\(", code):
                errs.append(nm + " is called but not declared")
            if must_ret == "return":
                call = body.index(nm + "(")
                if "return" not in body[call:call + 220]:
                    errs.append(nm + " owns its frame, so it must be an early "
                                "return (the shared cover must not run under it)")
        for gone in ("closePika", "closeWizard", "closeNeonRevert", "closeMarkStroke"):
            if re.search(r"\b" + gone + r"\(", code):
                errs.append(gone + " (a superseded close) is still reachable — "
                            "beta57 replaced it")

    # 3. THE COST LAW, beta58. No close theme may reverse its own scene, pay a
    #    full-screen layer, or allocate a Path/Matrix/PathMeasure per frame.
    #    Beta57's neon fade needed one saveLayerAlpha; beta58 draws the prism
    #    optics itself and needs NONE, so the layer is now forbidden outright.
    # word-boundary REGEXES, not substrings — plain substrings hit legitimate
    # names and made the gate lie: "wizardLogoMatrix(" ends in "Matrix(" and
    # "FloatArray(" ends in "Array(", so both looked like per-frame allocations.
    ALLOC = (r"\bPath\(\)", r"\bMatrix\(", r"\bPathMeasure\(",
             r"\barrayOf\(", r"\bArray\(", r"\bRectF\(")
    for nm in ("closeBolt", "closePikaIris", "closeWizardErase", "closeNeonLight",
               "closeNeonLightExtra", "drawPikaAntics", "closeMarkDissolve",
               "wizardLogoStroke", "ensureNeonOptics", "addShard"):
        b = fnbody(nm)
        if b is None:
            if nm != "closeNeonLightExtra":
                errs.append(nm + " is missing")
            continue
        if "saveLayerAlpha" in b:
            errs.append(nm + " pays a saveLayerAlpha (beta58's close needs none)")
        if "progress = 1f - p" in b:
            errs.append(nm + " runs the themed scene backwards")
        for a in ALLOC:
            if re.search(a, b):
                errs.append(nm + " allocates " + a.replace("\\", "")
                            + " per frame — a GC pause in the middle of a "
                            "farewell (beta58 hoisted these)")
        if re.search(r"=\s*floatArrayOf\(", b):
            errs.append(nm + " builds a floatArrayOf per frame; the loop "
                        "constants must be file-level vals")

    # 3b. THE NEON REVERSAL (beta58). "Make it behave the reverse way the light
    #     had formed it… the bolt disappears from the right side (not a simple
    #     wiping motion, like how light just fades or goes away) to the prism,
    #     and light from the prism returns to the source, and the prism
    #     disintegrates." Each clause is a check, because a subtle regression
    #     here turns it back into the wipe the owner just rejected.
    nb = fnbody("closeNeonLight") or ""
    for pat, why in (
        (r"ensureNeonOptics\(w, h\)",
         "the close no longer builds its own optics — it is back to replaying "
         "the scene, which is what produced the second oversized bolt"),
        (r"val remains = 1f - seg\(p, 0\.08f, 0\.46f\)",
         "the bolt no longer leaves over a right-to-left time window"),
        (r"closeMarkDissolve\(c, cx, cy, mh, frameA, remains",
         "the mark is not dissolving through a light gradient"),
        (r"val front = x0 \+ \(x1 - x0\) \* remains",
         "nothing tracks the luminous front, so the released light cannot flow"),
        (r"val retract = seg\(p, 0\.38f, 0\.68f\)", "the rays do not retract"),
        (r"val back = seg\(p, 0\.58f, 0\.80f\)", "the beam does not return"),
        (r"c\.drawLine\(srcX, srcY, bx, by, stroke\)",
         "the returning beam is not drawn from the prism back to the source"),
        (r"val shatter = seg\(p, 0\.74f, 1\.00f\)", "the prism does not break"),
        (r"for \(k in 0 until 9\)", "the prism is not split into its 9 shards"),
        (r"c\.drawPath\(neonShards\[k\], fill\)",
         "the shards are not drawn as glass"),
    ):
        if not re.search(pat, nb):
            errs.append("neon: " + why)
    for gone, why in ((r"drawTheme\(", "neon's close is replaying the themed "
                          "scene — the pinned drawTheme call is what let a "
                          "second bolt onto screen at all"),
                      (r"c\.clipRect\(0f, 0f, edge", "a hard clip edge is back "
                                                     "— that is the simple wiping motion the owner rejected"),
                      (r"val edge = cx \+ hw", "the beta57 wipe geometry is still present"),
                      (r"skew\(", "neon's close skewed its own scene again")):
        if re.search(gone, nb):
            errs.append("neon: " + why)
    # the dissolve must be a FADE: stops strictly ascending, tail fully
    # transparent, and the lit part at full strength. If the stops can invert,
    # LinearGradient throws at draw time.
    md = fnbody("closeMarkDissolve") or ""
    for pat, why in (
        (r"intArrayOf\(from, to, 0xFFE0F2FE\.toInt\(\), 0x00E0F2FE\)",
         "the dissolve gradient no longer ends in transparent light"),
        (r"floatArrayOf\(0f, s1, sMid, s2\)", "the dissolve stops are not ordered"),
        (r"sMid = \(s1 \+ \(lf - s1\) \* 0\.62f\)\.coerceIn\(s1 \+ 0\.0004f, 0\.9998f\)",
         "the mid stop lost the guard that keeps it above s1"),
        (r"s2 = lf\.coerceIn\(sMid \+ 0\.0004f, 1f\)",
         "the end stop lost the guard that keeps it above the mid"),
        (r"Shader\.TileMode\.CLAMP", "the gradient must CLAMP so everything "
                                       "right of the front is transparent"),
    ):
        if not re.search(pat, md):
            errs.append("dissolve: " + why)
    # the nine shards must EXACTLY tile the glass, which a barycentric 3x3 split
    # does (6 up-triangles + 3 inverted). If someone drops the inverted row the
    # prism loses a third of its area and the shatter reads as a hole.
    eo = fnbody("ensureNeonOptics") or ""
    if "for (i in 0..2) for (j in 0..(2 - i))" not in eo:
        errs.append("neon: the shard split is no longer the 3x3 barycentric cover")
    if "if (i + j <= 1)" not in eo:
        errs.append("neon: the inverted triangles are missing — the 9 shards "
                    "would not cover the prism")
    if "private val neonShards = Array(9) { Path() }" not in code:
        errs.append("neon: neonShards is not nine pre-built paths")

    # 3b2. The dispatch is the one place a reversal can still hide: the old
    #      `progress = 1f - p` spelling is gone from these closes, so the gate
    #      also looks at what each close is HANDED.
    fw = fnbody("drawCloseFarewell") or ""
    for m in re.finditer(r"close(?:Bolt|WizardErase|PikaIris|NeonLight)\(([^)]*)\)", fw):
        if "1f - p" in m.group(1) or "1f-p" in m.group(1):
            errs.append("the dispatch hands a reversed progress to "
                        "close" + m.group(0).split("(")[0][5:] +
                        " — playing a close backwards is exactly the beta55 "
                        "shortcut the owner rejected")

    # 3b3. THE OPTICS VERBS. "the bolt disappears from the right side to the
    #      prism, and light from the prism returns to the source, and the prism
    #      disintegrates" — each clause needs its own pin, because the beats all
    #      draw plausible light and only the GEOMETRY says which way it travels.
    for pat, why in (
        (r"val back = seg\(p, 0\.58f, 0\.80f\)", "the beam has no return window"),
        (r"val bx = srcX \+ \(exX - srcX\) \* k",
         "the beam's far end is no longer walking back toward the SOURCE — it "
         "would sit still at the prism while the bolt faded beside it"),
        (r"val by = srcY \+ \(exY - srcY\) \* k", "ditto, vertically"),
        (r"if \(back < 1f\)",
         "the returning beam never finishes travelling"),
        (r"val srcLit = frameA \* \(1f - seg\(p, 0\.80f, 0\.88f\)\)",
         "the source light never goes away"),
        (r"if \(srcLit > 0\.02f\)", "the source is never painted out"),
        (r"val ring = 1f - seg\(p, 0\.84f, 0\.92f\)",
         "no dying ring when the light lands home (the cue that it arrived)"),
    ):
        if not re.search(pat, nb):
            errs.append("neon optics: " + why)

    # 3b4. ONE MARK PER CLOSE. The owner's standing rule: no second, bigger bolt
    #      may ever appear on screen. beta55-57 broke that by replaying the
    #      scene behind a close that painted its own mark, and a later round can
    #      reintroduce it in one line, so the count is pinned per close body and
    #      no mark call may resize the mark locally.
    MARKS = ("drawCenterBoltAt(", "closeMarkDissolve(", "closeMark(", "drawPikaFace(")
    for fname in ("closeBolt", "closePikaIris", "closeWizardErase",
                  "closeNeonLight"):
        b = fnbody(fname) or ""
        hits = [k for k in MARKS if k in b]
        n = sum(b.count(k) for k in MARKS)
        if n > 1:
            errs.append(fname + " paints the mark %d times (%s) — that is the "
                        "second/bigger bolt the owner banned" % (n, ", ".join(hits)))
        for m in re.finditer(r"(drawCenterBoltAt|closeMarkDissolve)\([^;]*?\)", b):
            if "mh *" in m.group(0) or "heightPx *" in m.group(0):
                errs.append(fname + " resizes the mark at the call site (" +
                            m.group(0)[:60] + "); the uniform size comes from "
                            "markH(), so a local multiplier is a divergence")

    # 3c. PIKA ANTICS (beta58). "The pikachu wink looks very unsettling and
    #     weird. Change it to some cute antics." The diagnosis is that a wink is
    #     ASYMMETRIC — one eye gone on a huge front-facing face reads as an
    #     injury — so the gate forbids a single-eye animation and requires both
    #     eyes, plus the antics that make it cute instead.
    pi2 = fnbody("drawPikaAntics") or ""
    if re.search(r"private fun drawPikaWink\(", code):
        errs.append("drawPikaWink is back — the single wink is what the owner "
                    "called unsettling")
    for pat, why in (
        (r"val squash = kotlin\.math\.max\(first, seg\(p, 0\.44f, 0\.54f\)\)",
         "the DOUBLE blink is gone (close, open, close-and-hold)"),
        (r"c\.clipRect\(ex - 7\.6f, 44\.6f, ex \+ 7\.6f, lid\)",
         "the lid no longer descends progressively — the eyes would pop shut"),
        (r"c\.drawCircle\(ex, 52f, 6\.6f, fill\)",
         "the lid patch no longer covers eye(ex,52) r5.6 with margin"),
        (r"winkPath\.quadTo\(ex, 54\.6f - 18\.0f \* squash, ex \+ 6\.0f, 54\.6f\)",
         "the closed eyes are no longer ^ arcs"),
        (r"c\.drawOval\(ox, 59\.5f, ox \+ 21f \* g, 74\.5f, fill\)",
         "the blush pop is gone"),
        (r"c\.drawPath\(heartPath, fill\)", "the floating heart is gone"),
        (r"for \(q in 0\.\.1\)", "the star sparkles are gone"),
    ):
        if not re.search(pat, pi2):
            errs.append("antics: " + why)
    if pi2.count("for (ex in EYE_X)") != 2:
        errs.append("antics: expected two passes over EYE_X (lid + arc), found %d "
                    "— one eye only is the wink that was called unsettling"
                    % pi2.count("for (ex in EYE_X)"))
    # the overlay's eye/cheek coordinates must still MATCH drawPikaFace's own
    # geometry — this is the one place a silent divergence between two functions
    # in the same file would be invisible until someone looked at a device.
    face = fnbody("drawPikaFace") or ""
    eyes = re.findall(r"eye\((\d+)f, (\d+)f\)", face)
    eye_x = re.search(r"private val EYE_X = floatArrayOf\((\d+)f, (\d+)f\)", code)
    if not eyes or not eye_x:
        errs.append("antics: cannot cross-check EYE_X against drawPikaFace's eyes")
    elif [int(x) for x in eye_x.groups()] != [int(a[0]) for a in eyes]:
        errs.append("antics: EYE_X %s no longer matches drawPikaFace's eyes %s"
                    % (eye_x.groups(), [a[0] for a in eyes]))
    elif [int(a[1]) for a in eyes] != [52, 52]:
        errs.append("antics: drawPikaFace moved its eyes off y=52 but the lid "
                    "patch still assumes 52")
    # stillness survives the redesign: the face itself may not translate, scale
    # or rotate anywhere in the pika close
    if not re.search(r"drawPikaFace\(c, cx, cy, size, 0f, faceA\)", fnbody("closePikaIris") or ""):
        errs.append("pika: the face moved again (the owner's 'instead of moving')")

    # 3d. ONE SHINE, TWO SITES (beta58). "The wizard app closing animation does
    #     not have the same shine to the wiping thunder logo." Answered by
    #     deleting the second recipe: open and close both call wizardLogoStroke.
    ws = fnbody("wizardLogoStroke")
    if ws is None:
        errs.append("wizardLogoStroke is missing — the shine is a copy again")
    else:
        for pat, why in (
            (r"LinearGradient\(14f, 7f, 50f, 57f", "the logo body has no gradient"),
            (r"stroke\.strokeWidth = 4\.6f", "the gold halo pass is gone"),
            (r"stroke\.strokeWidth = 2\.6f", "the gradient body pass is gone"),
            (r"stroke\.strokeWidth = 1\.1f", "the cream core is gone"),
            (r"c\.drawPath\(glint, stroke\)", "the glint pass is gone"),
        ):
            if not re.search(pat, ws):
                errs.append("shine: " + why)
    if code.count("wizardLogoStroke(c,") != 2:
        errs.append("wizardLogoStroke is not called by BOTH the open and the "
                    "close (%d)" % code.count("wizardLogoStroke(c,"))
    if "wizardLogoStroke(c, erasePath, glintPath, drawFade)" not in (fnbody("drawWizard") or ""):
        errs.append("the wizard OPEN does not use the shared shine recipe")
    if "wizardLogoStroke(c, erasePath, glintPath, a)" not in (fnbody("closeWizardErase") or ""):
        errs.append("the wizard CLOSE does not use the shared shine recipe")
    # and the erase must still be an ERASE
    wz = fnbody("closeWizardErase") or ""
    for pat, why in (
        (r"markMeasure\.getSegment\(len \* erase, len, erasePath, true\)",
         "the logo is no longer unwritten (getSegment must keep the tail)"),
        (r"markMeasure\.getPosTan\(len \* erase, markPos, null\)",
         "the erase-head spark is a guessed position again"),
        (r"val pieces = 7", "the wand is not broken into pieces"),
        (r"val startAt = \(1f - t1\) \*", "the wand no longer breaks from the tip"),
        (r"val fall = short \* 0\.20f \* local \* local",
         "the pieces do not fall — a disintegration without gravity is a fade"),
    ):
        if not re.search(pat, wz):
            errs.append("wizard: " + why)

    # 3e. THE MATRIX ORDER BAN, now total. Three sites in this file had the same
    #     defect: the in-app glyph, closeMarkStroke (fixed beta55) and
    #     drawWizard's inline matrix (fixed beta58 — that one had kept the
    #     wizard's open logo off-screen since the theme was introduced). Every
    #     site now goes through a plain translate/scale helper, so the raw
    #     postScale-then-postTranslate shape may not come back ANYWHERE.
    # The ban above only catches the Matrix-API spelling. The same law written
    # with plain canvas transforms can still be put in the wrong order, so the
    # ORDER is asserted explicitly: move to the anchor, scale, then pull the
    # glyph's own centre back.
    for fname in ("wizardLogoMatrix", "drawCenterBoltAt"):
        b = fnbody(fname) or ""
        i1 = b.find("c.translate(cx, cy)")
        i2 = b.find("c.scale(")
        i3 = b.find("c.translate(-32f, -32f)")
        if min(i1, i2, i3) < 0:
            errs.append(fname + " no longer places the glyph with the plain "
                        "translate -> scale -> translate(-32,-32) triple")
        elif not (i1 < i2 < i3):
            errs.append(fname + " put its transforms in the order "
                        "translate=%d scale=%d pullback=%d; scaling the glyph "
                        "before moving it to (cx, cy) multiplies the "
                        "translation by the scale and throws the mark "
                        "off-screen (that is how drawWizard lost its logo)"
                        % (i1, i2, i3))
    for bad in ("postScale", "postTranslate", "postRotate", "concat(matrix)"):
        if bad in code:
            errs.append("%s is back in the file — use wizardLogoMatrix or plain "
                        "translate/scale calls (postScale then postTranslate "
                        "scales the translation a second time)" % bad)
    if "private val matrix = Matrix()" in code:
        errs.append("the unused shared Matrix field is back (it is what made the "
                    "wrong order easy to write)")

    # 4. the episode gate must exist and be wired.
    for pat, why, text in (
        (r"private fun rearmStartupGate\(\): String\?", "the episode gate is missing", code),
        (r"@JvmStatic\n    fun onAppLeave\(\)", "onAppLeave() is missing", code),
        (r"@JvmStatic\n    fun onAppExit\(\)", "onAppExit() is missing", code),
        (r"import android\.os\.SystemClock", "SystemClock is not imported", src),
        (r"rearmStartupGate\(\)", "play() never consults the gate", code),
        (r"fx gate held", "a held gate is silent again", src),
        (r"fx gate open door=", "the re-arm door is not logged", src),
        (r"private val closeBody", "closeBody paint is not declared", code),
    ):
        if not re.search(pat, text):
            errs.append(why)

    # 5. callers wired outside this file
    ba = (ROOT / "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java").read_text(encoding="utf-8")
    if "LightningFx.onAppExit()" not in ba:
        errs.append("BrowserActivity's exit door does not re-arm the gate")
    sa = (ROOT / "app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java").read_text(encoding="utf-8")
    if "LightningFx.onAppExit()" not in sa:
        errs.append("SettingsHomeActivity's exit door does not re-arm the gate")
    app = (ROOT / "app/src/main/java/com/bolt/browser/BoltApp.java").read_text(encoding="utf-8")
    if "LightningFx.onAppLeave()" not in app:
        errs.append("BoltApp never marks the app-foreground leave")

    # 6. the frost close must stay untouched (its own choreography)
    if not re.search(r"if \(iconId == 3\) \{\n\s*// frost MODE_CLOSE", src):
        errs.append("frost's MODE_CLOSE early path was disturbed")

    # 6b. THE MATRIX ORDER LAW (unchanged). M = S*T scales the translation a
    #     second time and throws the glyph off-screen. Every helper that places
    #     the thunder mark must use plain translate/rotate/scale.
    for fname in ("drawCenterBoltAt", "closeMark", "wizardLogoMatrix"):
        m = re.search(r"private fun " + fname + r"\(.*?\n        \}\n", code, re.S)
        if not m:
            errs.append(fname + " not found")
            continue
        bodytxt = m.group(0)
        if "postScale" in bodytxt and "postTranslate" in bodytxt:
            errs.append(fname + " uses the M=S*T order (translation gets scaled twice)")
        if fname == "drawCenterBoltAt" and "c.translate(cx, cy)" not in bodytxt:
            errs.append(fname + " must place the glyph with translate(cx, cy) first")

    # 6c. beta56 PACING LAW: only BOLT keeps beta55's snap trim. A sad farewell
    #     needs its tail. Unchanged by beta57 — the three new stories each need
    #     at least as much room as the ones they replace.
    close_dur = re.search(r"Mode\.SHUTDOWN -> if \(iconId == 0\) \{(.*?)\} else \{(.*?)\}", code, re.S)
    if not close_dur:
        errs.append("the SHUTDOWN pacing split (bolt-only trim) is missing")
    else:
        if "0.60f" not in close_dur.group(1) or "1200L" not in close_dur.group(1):
            errs.append("bolt's close lost its 0.60 / 1200ms snap pace")
        if "0.70f" not in close_dur.group(2):
            errs.append("pika/wizard/neon must stay on beta54's 0.70 pacing")
        if "coerceIn" in close_dur.group(2):
            errs.append("the 1200ms cap must not clamp pika/wizard/neon")

    # 6d. THE UNIFORM MARK. "The sizes of the lightning is not uniform
    #     currently, fix that too." Four different fractions used to size the
    #     same launcher glyph (0.42 open-bolt / 0.44 beta55-neon / 0.46 bolt
    #     close / 0.48 wizard). One number must own it, and no logo draw may
    #     reintroduce a literal.
    mu = re.search(r"private val markUnitFrac = (0\.\d+)f", code)
    if not mu:
        errs.append("markUnitFrac is gone — the logo size is a literal again")
    elif float(mu.group(1)) <= 0.3 or float(mu.group(1)) >= 0.6:
        errs.append("markUnitFrac = %s is not a plausible logo fraction" % mu.group(1))
    for pat in (r"val (unit|logoH|mh) = short \* 0\.\d+f",
                r"val (unit|logoH|mh) = short \* 0\.\d+f \*"):
        hit = re.search(pat, code)
        if hit:
            errs.append("a logo is sized from a raw fraction again: " + hit.group(0)
                        + " — route it through markH()/faceH()")
    if code.count("short * 0.44f") != 1:
        errs.append("the 0.44 face fraction must live ONLY in faceH() (found %d)"
                    % code.count("short * 0.44f"))
    if len(re.findall(r"markH\(short\)", code)) < 4:
        errs.append("markH() is used fewer than 4 times — the size is not "
                    "actually uniform yet")
    # the open bolt logo and the close bolt logo are the SAME mark at the SAME
    # size; that pairing was the visible half of the complaint.
    if "markH(short) * zoom" not in code:
        errs.append("the OPEN bolt logo does not derive from markH — open and "
                    "close sizes disagree again")

    # 6e. THE STILLNESS LAW (beta57). Beta56's sad drift is retired for pika and
    #     wizard by the owner's own instruction, so the beta56 anchors must not
    #     creep back, and easeReluctant must not come back as a function.
    if re.search(r"private fun easeReluctant\(", code):
        errs.append("easeReluctant is back — beta57 retired beta56's easing")
    for bad, why in ((r"val lean = 24f \* d", "beta56's wizard bow is back"),
                     (r"val rot = e \* 160f", "beta55's wizard spin is back"),
                     (r"val y = h \* \(0\.46f \+ 0\.\d+f \* d\)",
                      "beta56's pika sink is back (the face must not move)")):
        if re.search(bad, code):
            errs.append(why)

    # 6f. THE LINGER SCHEDULE. Wizard must be SOLID when its wand starts
    #     breaking at 0.42, or the disintegration happens to a ghost.
    fa = re.search(r"private fun farewellAlpha\(p: Float\): Float = when \(iconId\) \{(.*?)\n        \}", code, re.S)
    if not fa:
        errs.append("farewellAlpha is missing (per-theme fade schedule)")
    else:
        t = fa.group(1)
        if "0.72f" not in t:
            errs.append("bolt lost its beta55 quick-release schedule")
        wiz = re.search(r"2 -> (.*?)\n", t)
        if not wiz or not re.search(r"seg\(p, 0\.4[4-9]f, 0\.9[4-9]f\)", wiz.group(1)):
            errs.append("wizard does not hold solid past its 0.42 break — "
                        "farewellAlpha must not fade it before it disintegrates")
        if "4 ->" in t:
            errs.append("farewellAlpha still fades neon, which now owns its own "
                        "frame (double fade)")

    if errs:
        print("beta55+58 FX gate: FAIL")
        for e in errs:
            print("  - " + e)
        return 1
    print("beta55+58 FX gate: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
