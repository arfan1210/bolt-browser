#!/usr/bin/env python3
"""beta84_edits.py — THE STRINGS ARRAY DIET (P0 of the beta84 hygiene
round; REVISED after the ladder's own differential caught the contiguous
trim breaking ~50 era rungs' content pins — the loop law's catch, the
honest record rides MAINTAINER):

The about_changelog array is a PINNED HISTORY STRUCTURE: 73 of its 107
entries are content-pinned by their era rungs (the pipe/find forms) and
the 71 literal index pins live at [80..90]. The contiguous mid-region trim
(freed ~85 KB) broke ~50 rungs — REFUTED by the gates.

THE SAFE DIET that rides instead: the 18 UNPINNED entries ABOVE the pin
zone (indices [19,20,21] + [41..50] + [62,65,73,74,78] = beta64/63/62 +
beta42..beta33 + beta2/1.4.35/1.4.27/1.4.26/1.4.21 — zero pipe-content
pins on any of them, zero entries[N] reads) leave the array: 28,549 B of
raw string-pool text out of the arsc. The pin zone [80..90] shifts -18
uniformly (all removals sit below it) to [63..73] content-identical; the
deep tail stays whole (17 rounds of slide runway). The About screen
itself shows the newest NINE (AboutActivity's nine-line law — the drifted
all-entries loop was the corpse).

Idempotent: a second run finds the beta84 entry at [0] and skips."""
import re
import sys

P = "app/src/main/res/values/strings.xml"
s = open(P, encoding="utf8").read()

m = re.search(r'(<string-array name="about_changelog">)(.*?)(</string-array>)',
              s, re.S)
if not m:
    print("beta84_edits: no about_changelog array"); sys.exit(1)
head, body, close = m.group(1), m.group(2), m.group(3)

if "1.4.37-beta84|" in body:
    n = len(re.findall(r"<item>", body))
    print("beta84_edits: already applied — %d items; nothing to do" % n)
    sys.exit(0)

pat = re.compile(r'(<item>.*?</item>)', re.S)
parts = pat.split(body)
pre0 = parts[0]
items = parts[1::2]
mids = parts[2::2]
post = parts[-1] if len(parts) % 2 == 0 else ""
print("old items: %d" % len(items))
assert len(items) == 107, "unexpected array shape (expected 107)"

REMOVAL = [19, 20, 21] + list(range(41, 51)) + [62, 65, 73, 74, 78]
NEW = ("<!-- v1.4.37-beta84 — THE SCATTERED ARRAY DIET (28,549 B of raw "
       "string-pool text out of the arsc): the contiguous mid-region trim "
       "was REFUTED by the gates (73/107 entries are content-pinned by "
       "their era rungs + the 71 index pins at [80..90] — the array is a "
       "pinned history structure). The 18 UNPINNED entries above the pin "
       "zone ([19,20,21] + [41..50] + [62,65,73,74,78]) leave instead; "
       "the era pin zone [80..90] shifts -18 to [63..73] content-identical "
       "(repin_gates_1505's trim re-point); the deep tail stays whole "
       "(17 rounds of slide runway). The About screen shows the newest "
       "nine (the nine-line law). The full history: CHANGELOG.md + the "
       "releases page + MAINTAINER-ARCHIVE.md. -->\n"
       "<!-- v1.4.37-beta83 slid to [1]; the real 1.4.37 keeps its slide "
       "-->\n"
       "<!-- v1.4.37-beta84 lands at [0]; the real 1.4.37 keeps its slide "
       "-->\n"
       "<item>1.4.37-beta84|The media notification is fixed: the "
       "play/pause/previous/next buttons show their icons again (they had "
       "gone blank), the status-bar icon is the white Bolt mark, and when a "
       "video has no artwork the full-colour Bolt logo now shows beside "
       "the title. Download and userscript notifications got the same icon "
       "repair. The About page shows the nine most recent updates instead "
       "of a hundred-row wall, and ~28 KB of unpinned changelog text left "
       "the app. The build log now reports the size headroom every build. "
       "Please check the media notification: icons and the Bolt logo "
       "visible, seekbar and taps still working.</item>\n")

keep = [k for k in range(len(items)) if k not in REMOVAL]
segs = []
for k in keep:
    before = pre0 if k == 0 else mids[k - 1]
    segs.append(before + items[k])
new_body = NEW + "".join(segs) + post
out = s[:m.start()] + head + new_body + close + s[m.end():]
open(P, "w", encoding="utf8").write(out)

n_items = len(re.findall(r"<item>", new_body))
freed = sum(len(items[k]) for k in REMOVAL)
print("beta84_edits: removed %d unpinned entries (the scattered safe "
      "set); kept %d; freed ~%d B of string-pool text"
      % (len(REMOVAL), n_items, freed))
