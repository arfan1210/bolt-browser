#!/usr/bin/env python3
"""Focused regression gate for the beta99 round:
- saved element blocks can be listed, removed one by one, or cleared
- Prefs.removeZap drops empty host lists so the base fallback works again
- the DevTools Block element action rides the persistent picker path
- the live pick refresh uses the merged exact-host + base zap list
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8", errors="replace") as fh:
        return fh.read()


MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
GR = rd("app/build.gradle")
ST = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file

p0 = BA.find("protected void applyZapPick(")
p1 = BA.find("protected boolean removeBlockedElement(", p0)
pick = BA[p0:p1] if p0 >= 0 and p1 > p0 else ""
m0 = BA.find("protected void showBlockedElements(")
m1 = BA.find("v1.4.37-beta19 (P3b)", m0)
manager = BA[m0:m1] if m0 >= 0 and m1 > m0 else ""
sh = BA.find("protected void showShieldSettings()")
sh_end = BA.find("protected View shieldPillHeader(", sh)  # v1.4.37-beta85 re-point (2026-12-27): the shield sheet's next member is the beta82 pill header (the beta81 label method retired)
shield = BA[sh:sh_end] if sh >= 0 and sh_end > sh else ""

checks = [
    ("Prefs.removeZap removes one rule and writes back",
     "public boolean removeZap(String domain, String selector)" in PR
     and 'o.remove("zaps");' in PR and "keep.put(s);" in PR),
    ("blocked-elements manager lists rules and removes one",
     "showBlockedElements()" in BA
     and "zapsFor(host, base)" in manager
     and "removeBlockedElement(host, base, z)" in manager
     and "reloadIfLive();" in manager and "showSheetMenu(\"Blocked elements\", rows);" in manager),
    ("blocked-elements manager can clear all rules",
     '"Remove all"' in manager and "All blocked elements removed" in manager),
    ("removal clears both exact-host and base entries and flushes",
     "prefs.removeZap(host, selector)" in BA
     and "prefs.removeZap(base, selector)" in BA
     and "prefs.flush();" in BA
     and "!base.equals(host)" in BA),
    ("Shield sheet has a Blocked elements row with a count",
     '"Blocked elements"' in shield
     and "zapsFor(host, Fx.baseDomain(host)).size()" in shield
     and "showBlockedElements" in shield),
    ("DevTools Block element uses the persistent picker path",
     "applyZapPick(fSel, \"1\");" in BA
     and "prefs.addZap(base, fSel);" not in BA),
    ("live pick refresh uses the merged exact-host + base zaps",
     "java.util.List<String> savedZaps = zapsFor(host, base);" in pick
     and "prefs.siteZaps(base);" not in pick),
    ("picker path avoids curDomain null risk",
     'Fx.hostOf(t.url)' in pick and "String base = Fx.baseDomain(host);" in pick),
    ("version pins 232 / 1.4.37-beta101 (the WIP numbering law; dated re-point beta85)",
     "versionCode 248" in GR and 'versionName "1.4.37-beta101"' in GR),
    ("the beta99 entry retired behind the STABLE-ONLY law (the "
     "side chain never rode the main CHANGELOG)",
     "1.4.37-beta99|" not in ST and "## [1.4.37-beta101]" in CHG),
]

failed = 0
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
    failed += not ok

for cmd in (["python3", "scripts/test_beta98_round.py"],
            ["python3", "scripts/test_beta97_round.py"],
            ["python3", "scripts/test_element_picker_beta93.py"],
            ["python3", "scripts/check_js.py"]):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    ok = r.returncode == 0
    print(("PASS " if ok else "FAIL ") + " ".join(cmd))
    if not ok:
        print((r.stdout + r.stderr)[-1600:])
        failed += 1

sys.exit(1 if failed else 0)
