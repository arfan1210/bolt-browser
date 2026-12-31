#!/usr/bin/env python3
"""Focused regression gate for the beta97 round:
- first-frame cosmetic CSS through the MediaHook document-start core + bridge
- first-document engine ready wait (network ads no longer beat a cold engine)
- user zaps/site rules apply while the list engine is cold
- Sec-Fetch-Dest request typing for extensionless requests
- element picker stability, scroll-follow outline and toolbar wrapping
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
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
GR = rd("app/build.gradle")
ST = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")  # v1.4.37-beta85: the beta-entry pins moved onto the full history file

checks = [
    ("core doc-start asks the bridge for the page sheet",
     "pageCss(location.href)" in MH and "window.__boltCssEarly" in MH
     and "window.__boltCosmeticArmed" in MH),
    ("first-frame CSS uses the shared bolt-adcss style with a DOM-ready retry",
     "s.id='bolt-adcss'" in MH and "new MutationObserver" in MH),
    ("pageCss bridge returns the cached sheet and gates to the loading page",
     "public String pageCss(String url)" in BA
     and "adblockCssFor(host, base)" in BA
     and "mainFrameReqUrl" in BA),
    # v1.4.37-beta87 DATED RE-POINT (2026-12-27, the owner's perf order):
    # the first-document cold-engine wait widened 1200 -> 1800 ms — the
    # beta87 core-wave law (wave 1 now carries easylist at every
    # protection tier; the ~71K-rule display-ad core parses in the
    # ~1.0-1.3 s class on the field device and the bound must cover it,
    # ending the moment the core publishes). The LAW this pin guards —
    # the first main-frame request publishes its URL and paces a cold
    # engine — is unchanged; only the bound moved with the core's weight.
    ("main-frame requests publish the URL and wait for a cold engine",
     "mainFrameReqUrl = url;" in BA
     and ".awaitReady(1800L)" in BA
     and "filters ready-wait host=" in BA),
    ("engine awaitReady wakes on publish",
     "public boolean awaitReady(long maxMs)" in FE
     and "READY_MON.notifyAll()" in FE),
    ("user rules and zaps render while the list engine is cold",
     FE.count("final boolean listsReady = ready;") == 3
     and 'if (!ready) return "";' not in FE
     and "if (zaps != null) for (String z : zaps)" in FE),
    ("request typing reads Sec-Fetch-Dest",
     '"sec-fetch-dest"' in BA and '"empty".equals(d)' in BA
     and '"iframe".equals(d)' in BA and '"script".equals(d)' in BA),
    ("picker outline follows scroll and resize",
     "function __zsync()" in MH
     and "addEventListener('scroll',__zsync,true)" in MH
     and "addEventListener('resize',__zsync)" in MH
     and "window.__zapHiEl=el" in MH),
    ("picker prefers classes over generic role/name selectors",
     "'data-ad-format']" in MH
     and "if(cs.length)return tag+'.'+cs.join('.');" in MH
     and "var wa=['role','name']" in MH and "__zq" in MH),
    ("picker toolbar wraps on narrow screens",
     "flex-wrap:wrap" in MH and "white-space:nowrap" in MH),
    ("Wider clears an active preview before stepping up",
     "__zprevOff();window.__zapEl=window.__zapEl.parentElement;upd();" in MH),
    ("duplicate element zaps are not appended again",
     "for (int i = 0; i < a.length(); i++)" in PR
     and "if (selector.equals(a.optString(i))) return;" in PR),
    ("live zap CSS uses stable generated-ID normalization",
     "public static String stableZapSelector" in FE
     and "FilterEngine\n                                .stableZapSelector(z);" in BA),
    ("cold cosmetic miss still records with user zaps present",
     "THE COLD-ENGINE MISS RIDES EVEN WHEN A USER" in BA
     and "cosmeticWarmMiss.put(view, url);" in BA),
    ("late warm payload strips the doc-start armed guard",
     'payload.replace(\n                            "if(window.__boltCosmeticArmed)return;", "");' in BA),
    ("old picker gate expectations stay (tap-to-select + stable IDs)",
     "Tap an element to outline it, then choose Block" in BA),
    ("version pins 232 / 1.4.37-beta114 (the WIP numbering law; dated re-point beta85)",
     "versionCode 261" in GR and 'versionName "1.4.37-beta114"' in GR),
    ("the beta97 entry retired behind the STABLE-ONLY law (the "
     "side chain never rode the main CHANGELOG)",
     "1.4.37-beta97|" not in ST and "## [1.4.37-beta114]" in CHG),
]

failed = 0
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
    failed += not ok

for cmd in (["python3", "scripts/test_element_picker_beta93.py"],
            ["python3", "scripts/check_js.py"]):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    ok = r.returncode == 0
    print(("PASS " if ok else "FAIL ") + " ".join(cmd))
    if not ok:
        print((r.stdout + r.stderr)[-1200:])
        failed += 1

sys.exit(1 if failed else 0)
