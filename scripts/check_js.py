#!/usr/bin/env python3
"""Extract the JS built by MediaHook.core() from the Java source and validate
its syntax with node --check. Also dumps the JS to a file for inspection."""
import re
import subprocess
import sys


def decode_java_string(raw):
    """Decode one Java string-literal body exactly as the JVM does."""
    out = []
    i = 0
    escapes = {
        "b": "\\b", "t": "\\t", "n": "\\n", "f": "\\f",
        "r": "\\r", '"': '"', "'": "'", "\\\\": "\\\\",
        "s": " ",
    }
    while i < len(raw):
        ch = raw[i]
        i += 1
        if ch != "\\\\":
            out.append(ch)
            continue
        if i >= len(raw):
            raise ValueError("trailing backslash in Java string literal")
        esc = raw[i]
        i += 1
        if esc == "u":
            while i < len(raw) and raw[i] == "u":
                i += 1
            digits = raw[i:i + 4]
            if len(digits) != 4:
                raise ValueError("short Unicode escape in Java string literal")
            out.append(chr(int(digits, 16)))
            i += 4
        elif esc in "01234567":
            digits = esc
            if i < len(raw) and raw[i] in "01234567":
                digits += raw[i]
                i += 1
                if esc in "0123" and i < len(raw) and raw[i] in "01234567":
                    digits += raw[i]
                    i += 1
            out.append(chr(int(digits, 8)))
        elif esc in escapes:
            out.append(escapes[esc])
        else:
            raise ValueError("unsupported Java escape: \\" + esc)
    return "".join(out)

SRC = "app/src/main/java/com/bolt/browser/media/MediaHook.java"

def main():
    java = open(SRC, encoding="utf-8").read()
    # locate the core() method body
    m = re.search(r'public static String core\(Prefs p\) \{(.*?)\n    \}', java, re.S)
    if not m:
        print("FAIL: core() method not found")
        return 1
    body = m.group(1)
    # substitute non-literal concatenations (e.g. + settings +) with a dummy
    # object literal so the extracted JS stays syntactically valid
    body = re.sub(r'\+\s*[a-zA-Z_][\w.]*\s*\+\s*"', '+ "{}" + "', body)
    # collect every string literal chunk: the leading `return "..."` plus
    # every subsequent `+ "..."` (the leading literal has no + before it)
    chunks = re.findall(r'(?:return|\+)\s*"((?:[^"\\]|\\.)*)"', body)
    if not chunks:
        print("FAIL: no string chunks found")
        return 1
    js = "".join(chunks)
    # Decode each Java literal using JVM escape rules. Do NOT turn a
    # Java \\\\n (literal backslash+n in the emitted JS) into a newline:
    # that was masking malformed picker source in the previous checker.
    try:
        js = "".join(decode_java_string(chunk) for chunk in chunks)
    except ValueError as exc:
        print("FAIL: Java string decoding: " + str(exc))
        return 1
    out = "/tmp/media_hook_core.js"
    with open(out, "w", encoding="utf-8") as f:
        f.write(js)
    r = subprocess.run(["node", "--check", out], capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL: JS syntax error")
        print(r.stderr)
        return 1
    print(f"OK: core() JS extracted ({len(js)} bytes) -> {out}, node --check passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
