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
        called = set(re.findall(r"\b(close(?:Bolt|Pika|Wizard|Neon))\(", body.group(0)))
        need = {"closeBolt", "closePika", "closeWizard", "closeNeon"}
        missing = need - called
        if missing:
            errs.append("drawCloseFarewell never dispatches to " + ", ".join(sorted(missing)))
        for name in called:
            if not re.search(r"private fun " + name + r"\(", code):
                errs.append(name + " is called but not declared")

    # 3. the beta54 cost centres must be GONE from the close path
    if body and "saveLayerAlpha" in body.group(0):
        errs.append("close path still uses a full-screen saveLayerAlpha")
    if body and re.search(r"progress = 1f - p", body.group(0)):
        errs.append("close path still reverses the whole themed scene")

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

    # 6c. the close pacing law: frost keeps its long staged farewell, the rest
    #     are capped so a farewell cannot run 1.6 s.
    close_dur = re.search(r"Mode\.SHUTDOWN -> if \(iconId == 3\) \{(.*?)\} else \{(.*?)\}", code, re.S)
    if not close_dur:
        errs.append("the SHUTDOWN duration split (frost exempt) is missing")
    else:
        if "0.70f" not in close_dur.group(1):
            errs.append("frost's close lost its 0.70 pacing")
        if "1200L" not in close_dur.group(2):
            errs.append("the non-frost close lost its 1200ms cap")

    if errs:
        print("beta55 FX gate: FAIL")
        for e in errs:
            print("  - " + e)
        return 1
    print("beta55 FX gate: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
