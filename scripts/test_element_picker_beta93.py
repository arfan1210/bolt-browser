#!/usr/bin/env python3
"""Focused regression gate for the beta96 reload-stable element picker."""
from pathlib import Path
import sys

src = Path("app/src/main/java/com/bolt/browser/media/MediaHook.java").read_text(encoding="utf-8")
browser = Path("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java").read_text(encoding="utf-8")
filters = Path("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java").read_text(encoding="utf-8")
cosmetic = Path("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java").read_text(encoding="utf-8")

start = src.find("// ---- v1.4.37-beta93 — THE CLICK-TO-SELECT ELEMENT PICKER")
end = src.find("// ---- text extraction for TTS ----", start)
picker = src[start:end] if start >= 0 and end > start else ""

checks = [
    ("picker block is present", bool(picker)),
    ("picker is driven by a document capture click", "addEventListener('click',__zc,true)" in picker),
    ("picker removes its click listener when stopped", "removeEventListener('click',__zc,true)" in picker),
    ("picker Java strings emit real JS line breaks, not literal backslash-n", r"}\\n" not in picker and r"}\n" in picker),
    ("picker selector class splitting uses the JavaScript whitespace regex", r"split(/\\\\s+/)" not in picker and r"split(/\\s+/)" in picker),
    ("selected element gets an immediate persistent outline", "__zhi(el,true);__zbar(el);" in picker and "getBoundingClientRect()" in picker),
    ("toolbar descendants are excluded from selection", "while(el){if(el.id&&el.id.indexOf('__boltZ')===0)" in picker and "el=el.parentElement" in picker),
    ("Block commits and then stops the picker", "__zstop();Bolt.zapPick(s,String(n));" in picker),
    ("selector includes stable ad-slot attributes", "data-ad-slot" in picker and "data-testid" in picker),
    ("selector builds a unique ancestor path", "function __zseg(el)" in picker and "nth-of-type(" in picker and "querySelectorAll(candidate).length===1" in picker),
    ("generated numeric IDs use stable prefix/suffix selectors", "function __zid(s,tag)" in picker and "[id^=" in picker and "[id$=" in picker),
    ("zap CSS persists in the current document", "bolt-user-zaps" in browser and "display:none!important;visibility:hidden!important;" in browser),
    ("old generated numeric IDs are normalized for reloads", "stableZapSelector(z)" in filters and "d{5,}" in filters),
    ("zap is synchronously persisted", "prefs.addZap(base, sel);" in browser and "prefs.flush();" in browser),
    ("doc-start compares payload content, not only length", "prev.hash == payload.hashCode()" in cosmetic),
    ("Cancel stops the picker", "mk('Cancel',function(){__zstop();}" in picker),
    ("old drag/touch selection handlers are gone", not any(x in picker for x in ("touchstart", "touchmove", "touchend", "__zm(e)", "__ze(e)"))),
    ("entry guidance describes tap-to-select", 'Tap an element to outline it, then choose Block' in browser),
    ("beta92 automatic skip rules remain", "rapidgator.net,rg.to##+js(set-constant, secs, 0)" in filters and "katfile.com,katfile.cloud,katfile.online,katfile.ws##+js(unhold-download)" in filters),
]
failed = 0
for label, ok in checks:
    print(("PASS " if ok else "FAIL ") + label)
    failed += not ok
sys.exit(1 if failed else 0)
