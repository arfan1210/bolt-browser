#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_handback_beta76.py — the seven-section HANDBACK.md builder: the
anchor-sliced verbatim code regions (the beta75 convention — the
handback carries the code as it SHIPPED, sliced on unique anchors, not
paraphrased)."""
import io
import re
import sys

ROOT = "/home/z/my-project/bolt-browser/"
BA = io.open(ROOT + "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
             encoding="utf8").read()
FE = io.open(ROOT + "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java",
             encoding="utf8").read()
BW = io.open(ROOT + "app/src/main/java/com/bolt/browser/ui/BoltWeb.kt",
             encoding="utf8").read()
TAB = io.open(ROOT + "app/src/main/java/com/bolt/browser/core/Tab.java",
              encoding="utf8").read()


def slice_between(src, start, end, include_start=True, include_end=True):
    i = src.find(start)
    if i < 0:
        return None
    if not include_start:
        i += len(start)
    j = src.find(end, i + len(start))
    if j < 0:
        return None
    if include_end:
        j += len(end)
    return src[i:j]


out = io.open(ROOT + "scripts/handback_beta76_slices.md", "w", encoding="utf8")

# ---------------- T1a — THE LOADSLOW MEASURE
out.write("### T1a — THE LOADSLOW EMIT (the finish's own once-per-doc block)\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "                            // v1.4.37-beta76 (T1a) — THE LOAD-TIME SLOWEST",
    "                            uxLoadSlowNote(rt, view, nowGen);") or "MISSING")
out.write("\n```\n\n")

out.write("### T1a — THE LOADSLOW METHOD (uxLoadSlowNote: the ring's load window + the page's own resource timings)\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "    private void uxLoadSlowNote(Tab t, WebView w, long myGen) {",
    "    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE window:") or "MISSING")
out.write("```\n\n")

# ---------------- T1b — THE GRACE
out.write("### T1b — THE GRACE WINDOW + THE NOTED-HOST LINE\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "    private static final long UX_LOAD_GRACE_MS = 6000L;",
    "    /** v1.4.37-beta72 (T2) — the kb= field's honest source") or "MISSING")
out.write("```\n\n")

out.write("### T1b — THE CONSULT-TIME GRACE FLIP (after the engine verdict)\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "                // v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE (the bounded",
    "                // v1.4.37-beta19 (P4) — THE DEVTOOLS NETWORK FEED (the") or "MISSING")
out.write("\n```\n\n")

out.write("### T1b — THE TAB FIELD + THE NAV RESET\n\n")
out.write("```java\n")
out.write(slice_between(TAB,
    "    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE's own noted-host set",
    "    /** runtime-only: this tab's page last reported media PLAYING.") or "MISSING")
out.write("```java\n")
out.write(slice_between(BA,
    "                        // v1.4.37-beta76 (T1b) — the grace's noted-host",
    "                        // the new document's timeline starts here") or "MISSING")
out.write("\n```\n\n")

# ---------------- T2 — THE AD-NETWORK COVERAGE
out.write("### T2 — THE AD-NETWORK HOST SET + THE CLASSIFIER (FilterEngine)\n\n")
out.write("```java\n")
out.write(slice_between(FE,
    "    // ------------------------------------------------------------------ adnet",
    "    private void seedAdult()") or "MISSING")
out.write("```\n\n")

out.write("### T2 — THE ENGINE LEG (blocked's last resort, after every allow)\n\n")
out.write("```java\n")
out.write(slice_between(FE,
    "        // v1.4.37-beta76 (T2) — THE AD-NETWORK SET's engine leg (the",
    "        return matchBucket(block, u, reqHost, pageHost, type, third);") or "MISSING")
out.write("\n```\n\n")

out.write("### T2 — THE CONSULT GATE (the interceptor's own block, before the DOCUMENT law)\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "                // v1.4.37-beta76 (T2) — THE AD-NETWORK COVERAGE (the perf",
    "                FilterEngine.Type type = inferType(request);") or "MISSING")
out.write("\n```\n\n")

# ---------------- T3 — THE INPUT PROBE
out.write("### T3 — THE BOLTWEB ARRIVAL STAMPS (BoltWeb.kt)\n\n")
out.write("```kotlin\n")
out.write(slice_between(BW,
    "    // ------------------------------------------------------------ v1.4.37-beta76 (T3)",
    "}\n") or "MISSING")
out.write("```\n\n")

out.write("### T3 — THE BASELINE STAMP + THE PINCH-OFFSET MAPPING (touchDropNoteDown)\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "            tdropX = e.getX(); tdropY = e.getY();",
    "            final long myDown = tdropAt;") or "MISSING")
out.write("\n```\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "            // v1.4.37-beta76 (T3) — THE PINCH-OFFSET MAPPING REFINED:",
    "                    + \"var el=document.elementFromPoint(cx,cy);\"") or "MISSING")
out.write("\n```\n\n")

out.write("### T3 — THE ARRIVED BIT + THE COMPANION LINE (touchDropCheck)\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "                    // THE DROPPED TAP",
    "                    ui.postDelayed(() -> touchDropLate(myDown), 2400L);") or "MISSING")
out.write("\n```\n\n")

out.write("### T3 — THE ARR0 FIELD\n\n")
out.write("```java\n")
out.write(slice_between(BA,
    "    // v1.4.37-beta76 (T3) — THE WEBVIEW INPUT PROBE's own baseline:",
    "    private long tdropArr0 = -1L;\n") or "MISSING")
out.write("\n```\n")

out.close()
print("handback slices written (verify + fill the sections around them)")
