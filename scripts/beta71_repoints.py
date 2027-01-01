#!/usr/bin/env python3
"""beta71_repoints.py — the DATED RE-POINTS the beta71 round's code
edits legitimately moved in the standing gates (the standing method: the
drift is named with dated notes at each pinned target; the LAWS are
unchanged — only the pinned target moved by this round's own law).

The class this round:
1. test_v1475 (rung #146, the beta55 TRUE-COLOR ARM gate): its tcpix pin
   demanded the AUTO-CALL `logDarkTcpix(w, host);` inside the +2500 ms
   dark late-re-probe. The beta71 T2 law RETIRES that auto-call from the
   production hot path (a full main-thread software draw of the WebView
   into a ~4.4 MB ARGB bitmap per dark late-re-probe — the bmd jank
   nav class); the METHOD + the pixel-read body + the diag line STAY
   whole as the manual diag the law guards. The pin re-points to the
   retirement law (the auto-call ABSENT, the method PRESENT).

NOTE ON THE BRIEF DISAGREEMENT (the evidence): the brain's beta71 brief
claimed "No gate pins the auto-call (verified across scripts/)" —
REFUTED by the ladder itself: rung #146 (test_v1475) pins it verbatim
at L141. The retirement stands (the round's law); the pin re-point is
the honest reconciliation. This disagreement rides HANDBACK §6."""
import sys


def edit(path, old, new, name=""):
    src = open(path, encoding="utf8").read()
    if old not in src:
        if new in src:
            print(f"skip [{name}] (already re-pointed)")
            return
        print(f"ANCHOR MISSING [{name}] in {path}")
        sys.exit(1)
    open(path, "w", encoding="utf8").write(src.replace(old, new, 1))
    print(f"ok  [{name}] {path}")


# ---- v1475: the tcpix auto-call pin -> the beta71 retirement law
edit("scripts/test_v1475.py",
     '''need("logDarkTcpix(w, host);" in BA and "protected void logDarkTcpix(final WebView w, final String host)" in BA
     and "w.draw(cv);" in BA and "bmp.getPixel(px, py)" in BA
     and "\\"dark tcpix \\" + host" in BA,
     "BrowserActivity draws the WebView and reads the pixels under the clones (the tcpix line)")''',
     '''need("logDarkTcpix(w, host);" not in BA and "protected void logDarkTcpix(final WebView w, final String host)" in BA
     and "w.draw(cv);" in BA and "bmp.getPixel(px, py)" in BA
     and "\\"dark tcpix \\" + host" in BA,
     "BrowserActivity draws the WebView and reads the pixels under the clones (the tcpix line — beta71 re-point (2026-12-24): the AUTO-CALL retired from the production hot path (the main-thread ~4.4 MB software draw per dark late-re-probe, the jank lever); the METHOD + the pixel-read body + the diag line STAY whole as the manual diag the law guards)")''',
     "v1475-tcpix-auto-call-retired")

print("beta71_repoints: done")
