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

    # 3. THE COST LAW, re-scoped for beta57. One gesture, no reversed scene and
    #    no full-screen layer still owns bolt / pika / wizard. NEON is the
    #    exception the owner chose this time: its close must end on "the prism
    #    fades", and StudioFx.prism has no alpha parameter, so fading it costs
    #    exactly ONE full-screen layer. It must be one, and it must be a fade —
    #    NOT the beta54/beta56 scene reverse. (The reverse was never the owner's
    #    complaint about neon; the DUPLICATE, NON-UNIFORM bolt inside it was.)
    for nm in ("closeBolt", "closePikaIris", "closeWizardErase"):
        b = fnbody(nm)
        if b is None:
            errs.append(nm + " is missing")
            continue
        if "saveLayerAlpha" in b:
            errs.append(nm + " has a full-screen saveLayerAlpha")
        if "progress = 1f - p" in b:
            errs.append(nm + " runs the themed scene backwards")
    nb = fnbody("closeNeonLight")
    if nb is None:
        errs.append("closeNeonLight is missing")
    else:
        if nb.count("saveLayerAlpha") != 1:
            errs.append("neon's prism fade needs exactly one saveLayerAlpha "
                        "(got %d)" % nb.count("saveLayerAlpha"))
        if "progress = 1f - p" in nb:
            errs.append("neon is back on the reversed scene, which the owner "
                        "replaced with logo -> erase -> light -> prism fade")
        # the scene's OWN hero bolt is ~33% bigger and off-centre; any window
        # that shows the rainbow fan also shows it, so the pin must stay under
        # heroKeys' 0.18 opacity threshold.
        pin = re.search(r"progress = (0\.\d+)f \+ (0\.\d+)f \* p", nb)
        if not pin:
            errs.append("neon does not PIN its scene progress — an unpinned "
                        "close shows the scene's own second, oversized bolt")
        elif float(pin.group(1)) + float(pin.group(2)) > 0.176:
            errs.append("neon's scene pin reaches %.3f: StudioFx heroKeys turns "
                        "the scene's own bolt on at 0.18" %
                        (float(pin.group(1)) + float(pin.group(2))))

    # 3b. THE THREE DICTATED BEATS. Each is a shape the owner asked for in
    #     words; if it silently regresses, the release note is a lie.
    pi = fnbody("closePikaIris") or ""
    for pat, why in (
        (r"irisPath\.addCircle", "the closing circle (the iris) is gone"),
        (r"Path\.FillType\.EVEN_ODD", "the iris is not a ring — the curtain "
                                        "would flood the frame"),
        (r"mix\(boltAppBg, iconThemeBg", "the iris curtain lost beta54's "
                                         "theme->brand handoff"),
        (r"drawPikaFace\(c, cx, cy, size, 0f, faceA\)",
         "PIKA IS MOVING AGAIN: the owner asked for a wink 'instead of moving' "
         "— deg must stay 0 and the face must stay at the fixed cx/cy/size"),
        (r"drawPikaWink\(c, cx, cy, size, faceA", "the wink is not wired"),
    ):
        if not re.search(pat, pi):
            errs.append("pika: " + why)
    if pi and re.search(r"h \* \(0\.\d+f \+", pi):
        errs.append("pika: the face drifts in y again (beta56's sink is back)")
    wk = fnbody("drawPikaWink") or ""
    # The lid must cover drawPikaFace's eye(71f, 52f) — a r=5.6 disc spanning
    # x 65.4..76.6, y 46.4..57.6 — and it must ARRIVE PROGRESSIVELY. A patch
    # that is full-size from wink=0.02 is a blinking eye, not a wink.
    for pat, why in (
        (r"c\.drawCircle\(71f, 52f, 6\.4f, fill\)",
         "the lid no longer covers eye(71,52) with margin"),
        (r"val mid = 46\.4f \+ 12\.4f \* wink",
         "the lid does not travel the disc's own height (46.4 -> 58.8)"),
        (r"c\.clipRect\(63\.6f, 44\.6f, 78\.4f, mid \+ 0\.6f\)",
         "the lid patch is not clipped to how far the lid has come down — "
         "the eye would POP shut instead of winking"),
        (r"winkPath\.quadTo\(71f, 2f \* mid - 52f, 76\.6f, 52f\)",
         "the lash line no longer follows the lid (midpoint must equal mid)"),
    ):
        if not re.search(pat, wk):
            errs.append("wink: " + why)

    wz = fnbody("closeWizardErase") or ""
    for pat, why in (
        (r"markMeasure\.getSegment\(len \* erase, len, erasePath, true\)",
         "the logo is no longer ERASED — getSegment must keep the tail and drop "
         "the head, i.e. the stroke retreats the way it was drawn"),
        (r"val pieces = 7", "the wand is not broken into pieces"),
        # the spark must ride the ERASE HEAD: the same len*erase distance that
        # getSegment starts the hole at. The beta56 version guessed x from the
        # box, which drifted off the real stroke as soon as the glyph turned.
        (r"markMeasure\.getPosTan\(len \* erase, markPos, null\)",
         "the spark no longer tracks the erase head (guessed position is back)"),
        (r"val startAt = \(1f - t1\) \*",
         "the wand no longer breaks from the TIP first"),
        (r"fall = short \* 0\.\d+f \* local \* local",
         "the pieces do not fall — a disintegration without gravity reads as a "
         "fade"),
    ):
        if not re.search(pat, wz):
            errs.append("wizard: " + why)
    if "postScale" in wz:
        errs.append("wizard: reintroduced a postScale matrix in the close")

    for pat, why in (
        (r"val edge = cx \+ hw \* \(1f - 2f \* erase\)",
         "the wipe is not travelling RIGHT-TO-LEFT"),
        (r"c\.clipRect\(0f, 0f, edge",
         "the survivor is not clipped to the LEFT of the seam — the wipe would "
         "erase from the wrong end"),
        (r"seg\(p, 0\.52f, 0\.86f\)", "the light does not go away"),
        (r"seg\(p, 0\.62f, 1\.00f\)", "the prism does not fade last"),
    ):
        if not re.search(pat, nb or ""):
            errs.append("neon: " + why)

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
    for fname in ("drawCenterBoltAt", "closeMark", "drawPikaWink"):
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
        print("beta55+57 FX gate: FAIL")
        for e in errs:
            print("  - " + e)
        return 1
    print("beta55+57 FX gate: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
