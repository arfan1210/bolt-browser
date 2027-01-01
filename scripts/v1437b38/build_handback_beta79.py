#!/usr/bin/env python3
"""build_handback_beta79.py — the beta79 HANDBACK builder (the beta50 law:
every verbatim section EXTRACTED from the live files by anchor slicing;
hand-typed code sections retired). Writes HANDBACK.md at the repo root."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def slice_between(path, start, end, include_end=True):
    src = open(os.path.join(ROOT, path), encoding="utf8").read()
    i = src.find(start)
    assert i >= 0, "start anchor missing in %s: %r" % (path, start[:60])
    j = src.find(end, i)
    assert j >= 0, "end anchor missing in %s: %r" % (path, end[:60])
    return src[i:j + (len(end) if include_end else 0)].rstrip()


def slice_from(path, start, lines=12):
    src = open(os.path.join(ROOT, path), encoding="utf8").read().split("\n")
    for i, ln in enumerate(src):
        if start in ln:
            return "\n".join(src[i:i + lines]).rstrip()
    raise AssertionError("anchor missing in %s: %r" % (path, start[:60]))


# ---- T1: the completed-bar guard, both doors ----
BA_T1_PROGRESS = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "                // v1.4.37-beta79 (T1) — THE COMPLETED-BAR GUARD (the",
    "&& !(bt != null && bt.uxBarAt != 0L)) {")
BA_T1_START = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "            // v1.4.37-beta79 (T1) — THE COMPLETED-BAR GUARD rides the",
    "&& !(t != null && t.uxBarAt != 0L)) {")

# ---- T2: the diet gates (the representative set) ----
BA_T2_CHECK = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the ~800 ms",
    "            }")
BA_T2_DOWN = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "                // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET, the DOWN",
    "                    touchDropNoteDown(e);")
BA_T2_TAIL = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:",
    "                            if (tArmed) {")
BA_T2_SLOW = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "                            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET:",
    "uxLoadSlowNote(rt, view, nowGen);")
BA_T2_SCROLL = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "            // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET: the scroll latch +",
    "            }")

# ---- T3: the engine pre-check + the interceptor fast path + the counters ----
FE_FAST = slice_between(
    "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java",
    "    /** v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH's engine-side",
    "    }")
BA_T3_FAST = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "                // v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH (the",
    "                }")
BA_T3_COUNTERS = slice_from(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "    // v1.4.37-beta79 (T3) — THE CONSULT DIET COUNTERS", 22)
BA_T3_LINE = slice_between(
    "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
    "                                    // v1.4.37-beta79 (T3) — THE CONSULT",
    "consultFast.get());")

# ---- the gate + the toggle + the About entry ----
PR_GATE = slice_from(
    "app/src/main/java/com/bolt/browser/util/Prefs.java",
    "/** v1.4.37-beta79 (T2) — THE FIELD-DIAGNOSTIC INSTRUMENT GATE", 22)
AP_ROW = slice_from(
    "app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java",
    "// v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET's own switch", 9)
ABOUT = slice_from("app/src/main/res/values/strings.xml",
                   "<item>1.4.37-beta79|", 1)

RED = open(os.path.join(ROOT, "scripts/v1437b38/red_instant_load_probe.txt"),
           encoding="utf8").read()
red_count = RED.count("FAIL:")
assert "exit=1" in RED

HB = open(os.path.join(ROOT, "scripts/v1437b38/handback_template.txt"),
          encoding="utf8").read()

HB = (HB
      .replace("@@BA_T1_PROGRESS@@", BA_T1_PROGRESS)
      .replace("@@BA_T1_START@@", BA_T1_START)
      .replace("@@BA_T2_CHECK@@", BA_T2_CHECK)
      .replace("@@BA_T2_DOWN@@", BA_T2_DOWN)
      .replace("@@BA_T2_TAIL@@", BA_T2_TAIL)
      .replace("@@BA_T2_SLOW@@", BA_T2_SLOW)
      .replace("@@BA_T2_SCROLL@@", BA_T2_SCROLL)
      .replace("@@FE_FAST@@", FE_FAST)
      .replace("@@BA_T3_FAST@@", BA_T3_FAST)
      .replace("@@BA_T3_COUNTERS@@", BA_T3_COUNTERS)
      .replace("@@BA_T3_LINE@@", BA_T3_LINE)
      .replace("@@PR_GATE@@", PR_GATE)
      .replace("@@AP_ROW@@", AP_ROW)
      .replace("@@ABOUT@@", ABOUT)
      .replace("@@RED_COUNT@@", str(red_count)))

open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(HB)
print("HANDBACK.md written: %d bytes (RED failures=%d)"
      % (len(HB), red_count))
