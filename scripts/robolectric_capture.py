#!/usr/bin/env python3
"""robolectric_capture.py — THE ROBOLECTRIC PER-TEST CAPTURE (the
diagnostics-first law's smoke leg): when testDebugUnitTest fails, this
prints the FIRST per-test causes straight from the result XMLs (bounded,
truncated — the corpse is NAMED, never guessed), then the caller still
dies (the pipeline law: nothing publishes on a red suite).

v1.4.37-beta91 (run-1 corpse, 2026-12-28 — run 52260520021): the
workflow's inline `python3 -c '...'` capture sat TWO columns deeper than
the YAML block-scalar's base indent, so the -c body arrived INDENTED and
python died with an IndentationError BEFORE printing a single cause —
the beta88-era capture was LATENTLY broken the whole time (it only runs
on the failure path, and beta89/90 were green). THE FIX: the capture is
a TRACKED, column-0 script — the workflow's two byte-identical copies
AND release.sh all call THIS one file (the byte-identical law's own
completion: one source, zero heredoc-indent corpse classes, zero
apostrophe minefields)."""
import glob
import re
import sys

LIMIT = 3
shown = 0
for x in sorted(glob.glob("app/build/test-results/testDebugUnitTest/*.xml")):
    try:
        txt = open(x, encoding="utf8", errors="replace").read()
    except Exception:
        continue
    mm = re.search(r"<(?:failure|error)\b[^>]*>(.*?)</(?:failure|error)>", txt, re.S)
    if mm and shown < LIMIT:
        msg = re.sub(r"\s+", " ", mm.group(1))
        msg = msg.replace("<![CDATA[", "").replace("]]>", "")
        print("ROBOLECTRIC FAILURE CAPTURE [%s]: %s" % (x.split("/")[-1], msg[:700]))
        shown += 1
if shown == 0:
    print("ROBOLECTRIC FAILURE CAPTURE: no per-test XML causes found "
          "(the suite died before the result XMLs landed)")
sys.exit(0)
