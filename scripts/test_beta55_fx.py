#!/usr/bin/env python3
"""Static balance + shape checker for the beta55 FX round.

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

    # 2. every close* helper referenced by drawCloseFarewell is declared
    body = re.search(r"private fun drawCloseFarewell.*?\n        \}\n", code, re.S)
    if not body:
        errs.append("drawCloseFarewell not found / not closed at 8 spaces")
    else:
        called = set(re.findall(r"\b(close(?:Bolt|Pika|Wizard|NeonRevert))\(", body.group(0)))
        need = {"closeBolt", "closePika", "closeWizard", "closeNeonRevert"}
        missing = need - called
        if missing:
            errs.append("drawCloseFarewell never dispatches to " + ", ".join(sorted(missing)))
        for name in called:
            if not re.search(r"private fun " + name + r"\(", code):
                errs.append(name + " is called but not declared")

    # 3. beta56 RE-SCOPES the beta55 cost law. One gesture still owns bolt /
    #    pika / wizard; NEON was reverted to beta54 on the owner's explicit
    #    order ("complete mess up now, revert it to the older one for now"), so
    #    its close MUST carry the full-screen layer and the scene reverse again
    #    — a quiet "tidy up" of the revert is a regression, not an improvement.
    def fnbody(nm):
        m = re.search(r"private fun " + nm + r"\(.*?\n        \}\n", code, re.S)
        return m.group(0) if m else None
    for nm in ("closeBolt", "closePika", "closeWizard"):
        b = fnbody(nm)
        if b is None:
            errs.append(nm + " is missing")
            continue
        if "saveLayerAlpha" in b:
            errs.append(nm + " regained a full-screen saveLayerAlpha")
        if re.search(r"progress = 1f - p", b):
            errs.append(nm + " regained the reversed themed scene")
    nb = fnbody("closeNeonRevert")
    if nb is None:
        errs.append("closeNeonRevert (the reverted beta54 neon close) is missing")
    else:
        for pat, why in (("progress = 1f - p", "neon's reverted scene reverse"),
                         ("saveLayerAlpha", "neon's reverted full-screen layer"),
                         ("skew(shear", "neon's reverted 0.30 shear"),
                         ("easeOutCubic(p)", "neon's reverted ease"),
                         ("1f - 0.42f * e", "neon's reverted 0.42 collapse")):
            if pat not in nb:
                errs.append(why + " is NOT restored — neon must equal beta54")

    # 4. the episode gate must exist and be wired. Structural shapes are read
    #    off the stripped `code`; log strings and comments off `src`, because
    #    strip_code() blanks exactly those.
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

    # 6b. THE MATRIX ORDER LAW. M = S*T (postScale then postTranslate) scales the
    #     translation a second time and throws the glyph off-screen — the defect
    #     that hid icon 0's thunder logo. The two close helpers must use plain
    #     canvas transforms; drawCenterBoltAt must not carry the old shape.
    for fname in ("drawCenterBoltAt", "closeMarkStroke"):
        m = re.search(r"private fun " + fname + r"\(.*?\n        \}\n", code, re.S)
        if not m:
            errs.append(fname + " not found")
            continue
        bodytxt = m.group(0)
        if "postScale" in bodytxt and "postTranslate" in bodytxt:
            errs.append(fname + " uses the M=S*T order (translation gets scaled twice)")
        if "c.translate(cx, cy)" not in bodytxt:
            errs.append(fname + " must place the glyph with translate(cx, cy) first")

    # 6c. beta56 PACING LAW: only BOLT keeps beta55's snap trim. A sad farewell
    #     needs its tail, and neon is back on beta54's runtime with its close.
    close_dur = re.search(r"Mode\.SHUTDOWN -> if \(iconId == 0\) \{(.*?)\} else \{(.*?)\}", code, re.S)
    if not close_dur:
        errs.append("the SHUTDOWN pacing split (bolt-only trim) is missing")
    else:
        if "0.60f" not in close_dur.group(1) or "1200L" not in close_dur.group(1):
            errs.append("bolt's close lost its 0.60 / 1200ms snap pace")
        if "0.70f" not in close_dur.group(2):
            errs.append("beta56: pika/wizard/neon must be back on beta54's 0.70 pacing")
        if "coerceIn" in close_dur.group(2):
            errs.append("beta56: the 1200ms cap must not still clamp pika/wizard/neon")

    # 6d. beta56 SADNESS: pika and wizard must leave on the reluctant easing and
    #     travel DOWNWARD, and must not still be using the accelerating easeIn.
    def _fn(nm):
        m = re.search(r"private fun " + nm + r"\(.*?\n        \}\n", code, re.S)
        return m.group(0) if m else ""
    for nm in ("closePika", "closeWizard"):
        b = _fn(nm)
        if "easeReluctant" not in b:
            errs.append(nm + " does not use easeReluctant (it is not a sad ease)")
        if re.search(r"\be = easeIn\(p\)", b):
            errs.append(nm + " still drives an accelerating easeIn exit")
    # the sink: both must travel DOWNWARD across the beat — grief falls
    if not re.search(r"val y = h \* \(0\.46f \+ 0\.\d+f \* d\)", _fn("closePika")):
        errs.append("pika no longer SINKS (the droop is the sad gesture)")
    if not re.search(r"val cy = h \* \(0\.44f \+ 0\.\d+f \* d\)", _fn("closeWizard")):
        errs.append("wizard no longer bows DOWNWARD (the bow is the sad gesture)")
    if "val lean = 24f * d" not in code:
        errs.append("wizard still spins instead of bowing (the 160-degree spin is back)")
    if re.search(r"val rot = e \* 160f", code):
        errs.append("wizard's 160-degree spin survived beta56")

    # 6e. beta56 LINGER: the sad themes must hold their art far later than bolt
    fa = re.search(r"private fun farewellAlpha\(p: Float\): Float = when \(iconId\) \{(.*?)\n        \}", code, re.S)
    if not fa:
        errs.append("farewellAlpha is missing (per-theme fade schedule)")
    else:
        t = fa.group(1)
        if "0.94f" not in t or "0.92f" not in t:
            errs.append("pika/wizard do not LINGER to 0.92+ — a sad fade must hold")
        if "p * 0.85f" not in t:
            errs.append("neon's fade is not beta54's artAlpha formula")
        if "0.72f" not in t:
            errs.append("bolt lost its beta55 quick-release schedule")

    if errs:
        print("beta55+56 FX gate: FAIL")
        for e in errs:
            print("  - " + e)
        return 1
    print("beta55+56 FX gate: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
