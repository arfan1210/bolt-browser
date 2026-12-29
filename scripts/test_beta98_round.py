#!/usr/bin/env python3
"""Focused regression gate for the beta98 round:
- saved element zaps are injected into the live document at commit and
  finish (reload backstop for a missed doc-start swap)
- exact-host and base-domain zaps are merged for the sheet and the backstop
- the early pageCss bridge gate records the URL at every page start
- the core first-frame CSS retries while window.Bolt is not bound yet
- the picker drops :nth-of-type when a looser selector is already unique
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
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
GR = rd("app/build.gradle")
ST = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file

# the beta98 zap backstop method body
z0 = BA.find("protected void injectUserZaps(")
z1 = BA.find("protected String siteBoostCss(", z0)
zap = BA[z0:z1] if z0 >= 0 and z1 > z0 else ""
m0 = BA.find("protected java.util.List<String> zapsFor(")
m1 = BA.find("protected String userZapsCss(", m0)
m2 = BA.find("protected void injectUserZaps(", m0)
merge = BA[m0:m2] if m0 >= 0 and m2 > m0 else ""
zcss = BA[m1:m2] if m1 >= 0 and m2 > m1 else ""

checks = [
    ("zap backstop injects saved zaps via bolt-user-zaps at commit and finish",
     "injectUserZaps(view, url, \"commit\")" in BA
     and "injectUserZaps(view, url, \"finish\")" in BA
     and "cssInjectOnce(" in zap and "\"bolt-user-zaps\"" in zap
     and "element zap backstop host=" in zap),
    ("backstop runs once per document per WebView and resets on page start",
     "zapInjectSeen" in BA
     and "zapInjectSeen.put(view, key);" in zap
     and "zapInjectSeen.remove(view);" in BA),
    ("exact-host and base-domain zaps are merged",
     "prefs.siteZaps(host)" in merge and "prefs.siteZaps(base)" in merge
     and "zapsFor(host, base)" in BA),
    ("zap sheet and CSS cache use the merged list",
     "String.valueOf(zapsFor(host, base))" in BA
     and "prefs.siteFilters(base), zapsFor(host, base), on);" in BA),
    ("zap CSS normalizes generated IDs and dedupes",
     "stableZapSelector(z)" in zcss and "added.add(nz)" in zcss),
    ("page URL feeds the early CSS gate at every page start",
     "if (url != null && url.startsWith(\"http\")) mainFrameReqUrl = url;" in BA),
    ("early pageCss logs its answer once per host",
     "cosmetic pageCss host=" in BA and "earlyCssLogged" in BA),
    ("core first-frame CSS retries while Bolt is not bound",
     "var __btry=function()" in MH and "setTimeout(__btry,15)" in MH
     and "B.pageCss(location.href)" in MH),
    ("first-frame CSS retries DOM insertion",
     "setInterval(function()" in MH and "clearInterval(tt)" in MH),
    ("picker prefers loose selector when it is unique",
     "var path=[],loose=[],cur=el;" in MH
     and "loose.unshift(segL)" in MH and "var lc=loose.join('>');" in MH),
    ("version pins 232 / 1.4.37-beta102 (the WIP numbering law; dated re-point beta85)",
     "versionCode 249" in GR and 'versionName "1.4.37-beta102"' in GR),
    ("the beta98 entry retired behind the STABLE-ONLY law (the "
     "side chain never rode the main CHANGELOG)",
     "1.4.37-beta98|" not in ST and "## [1.4.37-beta102]" in CHG),
]

failed = 0
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
    failed += not ok

for cmd in (["python3", "scripts/test_element_picker_beta93.py"],
            ["python3", "scripts/check_js.py"],
            ["python3", "scripts/test_beta97_round.py"]):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    ok = r.returncode == 0
    print(("PASS " if ok else "FAIL ") + " ".join(cmd))
    if not ok:
        print((r.stdout + r.stderr)[-1600:])
        failed += 1

sys.exit(1 if failed else 0)
