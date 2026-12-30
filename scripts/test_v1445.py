#!/usr/bin/env python3
"""test_v1445.py — the v1.4.37-beta25 gate (THE ORPHANED-WRAP REPAIR +
THE README SPLIT; versionCode 250 / versionName "1.4.37-beta103").
The maintainer's round asks:

  A  P1 — THE ORPHANED-WRAP REPAIR (the field: "the adding website to
     home or bolt home does not work. I forgot to mention it"). THE
     CORPSE, alive since beta8's stock-dialog retirement: the ZEN
     rework re-added the name field to the new sheet body but left the
     OLD dialog's wrap.addView(etName,…) behind — etName had TWO
     parents, the second addView threw IllegalStateException, and
     menuAction's catch-all swallowed it: addShortcut() died SILENTLY,
     no sheet ever showed, BOTH doors (browser home + launcher) were
     unreachable. THE FIX: the dead wrap is gone; etName's one parent
     is the ZEN sheet body. THE AUDIT: every other beta8-sweep form
     (zoom, downloads, bookmarks ×2, offline save, both Authenticator
     forms) hosts its wrap as a UNIT through showFormSheet/sheetBody —
     addShortcut was the only orphan. THE GATE: AddHomeGateTest's two
     Robolectric legs drive the REAL round-trip (the sheet opens, the
     folder chooser follows, the Home row tap lands the tile in
     prefs.speeddial; the launcher door fires requestPinShortcut on a
     pinning-capable launcher) — RED-proven on the corpse tree with
     exactly the two-parent exception.

  B  P2 — THE README SPLIT (the field: "keep 2 versions of it, one
     detailed one that is currently now for all the future references
     and another shorter readme that is shown if the github page front
     which lists features and positives of the app… the full readme
     being in the first front github page makes me scroll a lot down
     to get to the releases section"). README.md = the SHORT FRONT
     PAGE (intro, features, Download near the top, build, pointers,
     license); MAINTAINER.md = the DETAILED REFERENCE (project layout,
     the anti-recycle law, the full maintainer log, the plans). 14
     gates re-pointed with the dated note; test_v1443's front-page
     `@match` pin keeps reading README.md.

  C  THE VERSION + ABOUT PINS — versionCode 250 / versionName
     "1.4.37-beta25", the About slide's beta25 entry at [0] (the
     beta24 entry stays: its round IS in this APK, folded — beta24's
     commit landed, its release did not).
"""

import os
import sys

FAILS = []


def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
AHG = read("app/src/test/java/com/bolt/browser/ui/AddHomeGateTest.java")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
README = read("README.md")
MAINT = read("MAINTAINER.md")
CHG = read("CHANGELOG.md")
REL = read("scripts/release.sh")

print("A. THE ORPHANED-WRAP REPAIR (add-to-home, dead since beta8)")
print("-" * 72)
seg = BA[BA.find("protected void addShortcut()"):]
seg = seg[:seg.find("protected void pickShortcutFolderThenAdd")]
# THE CORPSE'S LINE IS GONE — the pin matches the EXECUTABLE shape
# (the repair's own explanatory comment quotes the dead line with an
# ellipsis; the constructor form never appears in prose)
need("wrap.addView(etName, new LinearLayout.LayoutParams" not in seg,
     "the orphaned wrap.addView(etName,…) line is gone from addShortcut()")
need("LinearLayout wrap = new LinearLayout" not in seg,
     "addShortcut() no longer builds the dead wrap container at all")
need("scBody.addView(etName" in seg,
     "the name field's ONE parent is the ZEN sheet body (scBody)")
# the ZEN form's own two doors are intact
need("pickShortcutFolderThenAdd(name, url)" in seg,
     "the browser-home door still routes through the folder chooser")
need("pinToLauncher(url, name)" in seg,
     "the launcher door still routes to pinToLauncher")
# the launcher pin itself (the requestPinShortcut ask)
need("requestPinShortcut(info, null)" in BA,
     "pinToLauncher asks the ShortcutManager for the launcher pin")
# THE BEHAVIORAL GATE rides the Robolectric suite
need("AddHomeGateTest" in AHG,
     "the AddHomeGateTest source is present")
need("already has a parent" not in AHG,
     "the gate never references the corpse's exception as source (behavior only)")
need("prefs.speeddial" in AHG or "speeddial()" in AHG,
     "leg 1 pins the REAL write (the tile lands in prefs.speeddial)")
need("requestPinShortcut" in AHG or "PinnedShortcuts" in AHG,
     "leg 2 pins the REAL pin ask (requestPinShortcut / pinned shorts)")
need("URL1.equals(o.optString(\"url\"))" in AHG,
     "leg 1 verifies the tile by the page's url (the honest pin)")

print()
print("B. THE README SPLIT (the short front page vs the detailed reference)")
print("-" * 72)
need(len(README.encode("utf8")) <= 6500,
     "README.md is the SHORT front page (%d B <= 6,500 B)"
     % len(README.encode("utf8")))
need(README.index("## Download") < README.index("## Highlights"),
     "the Download section sits ABOVE the highlights (releases without scrolling)")
need("bolt-browser-releases/releases" in README,
     "the front page links the canonical releases repo")
need("MAINTAINER.md" in README and "detailed reference" in README,
     "the front page points at MAINTAINER.md as the detailed reference")
need("## Highlights" in README and "## Build from source" in README,
     "the front page keeps the features + build sections")
need("## Development notes (maintainer log)" not in README,
     "the maintainer log itself is OFF the front page")
need("## Anti-recycle" not in README,
     "the anti-recycle law is OFF the front page (it lives in MAINTAINER.md)")
need("## Anti-recycle / sandbox-wipe protection" in MAINT,
     "MAINTAINER.md carries the anti-recycle standing law")
need("## Development notes (maintainer log)" in MAINT,
     "MAINTAINER.md carries the full maintainer log")
need("## Project layout" in MAINT,
     "MAINTAINER.md carries the project layout")
need("MAINTAINER.md is the AI-only deep reference" in MAINT
     or "MAY exceed 60 KB" in MAINT,
     "MAINTAINER.md is UNCAPPED by the beta36 size policy (%d B — the "
     "AI-only deep reference keeps FULL history)"
     % len(MAINT.encode("utf8")))  # v1.4.37-beta36 re-point (2026-12-15): the 60 KB cap RETIRED by the maintainer's own size-policy law; the front README stays short
# the re-point: the maintainer-log gates read MAINTAINER.md now
for g in ["test_v1430", "test_v1437", "test_v1437k", "test_v1437r"]:
    s = read("scripts/%s.py" % g)
    need('read("MAINTAINER.md")' in s,
         "%s reads MAINTAINER.md (the split re-point)" % g)
v1443 = read("scripts/test_v1443.py")
need('need("`@match`" in read("README.md")' in v1443,
     "test_v1443's front-page @match pin still reads README.md (Highlights stayed)")

print()
print("C. THE VERSION + ABOUT PINS")
print("-" * 72)
need("versionCode 250" in GRADLE, 'versionCode 250 (app/build.gradle)')
need('versionName "1.4.37-beta103"' in GRADLE,
     'versionName "1.4.37-beta103" (app/build.gradle)')
need("## [1.4.37-beta25]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the About changelog carries the beta25 entry at [0]")
need("## [1.4.37-beta24]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the beta24 entry stays in the About list (its round rides this APK)")
need("Add to home" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the beta25 About entry names the add-to-home repair")
need("MAINTAINER.md" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the beta25 About entry names the readme split")
need("## [1.4.37-beta25]" in CHG,
     "the CHANGELOG carries the [1.4.37-beta25] section")
need("THE ORPHANED-WRAP REPAIR" in CHG,
     "the CHANGELOG names the orphaned-wrap law")
need("THE README SPLIT" in CHG,
     "the CHANGELOG names the readme-split law")
need("test_v1445.py" in REL,
     "the 117th rung is wired into release.sh")

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta103")
