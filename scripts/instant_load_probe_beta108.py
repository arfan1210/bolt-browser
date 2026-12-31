#!/usr/bin/env python3
"""instant_load_probe_beta108.py"""
import os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE=sys.argv[1] if len(sys.argv)>1 else ROOT
FAILS=[]
def need(c,w):
    if not c: FAILS.append(w); print("  FAIL: "+w)
    else: print("  ok:   "+w)
def rd(p):
    try:
        with open(os.path.join(TREE,p),encoding="utf8",errors="replace") as f: return f.read()
    except OSError: return ""
GRADLE=rd("app/build.gradle"); ST=rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
VW=rd("app/src/main/java/com/bolt/browser/util/VoiceWasm.kt")
SI=rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
DW=rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
DR=rd("app/src/main/java/com/bolt/browser/util/DeepReclaim.java")
CG=rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
print("A version")
need("versionCode 255" in GRADLE and 'versionName "1.4.37-beta108"' in GRADLE, "A1 version")
print("B voice settings truth")
need('"Voice models"' in SI and "showVoiceModels" in SI, "B1 row")
need('settings voice row shown models=' in SI, "B2 shown diag")
need('voice models delete name=' in SI, "B3 delete diag")
need('voice tier evict name=' in DR, "B4 tier evict")
need('voice evict shutdown freedBytes=' in DW, "B5 shutdown evict")
print("C prefs")
need("no_backup" in ST and "take(5)" in ST, "C1 prefsTop")
print("D favicons")
need('favicons evict freedBytes=' in DW, "D1 favicons")
print("E budget")
need('Settings > Voice models to free it' in CG, "E1 budget toast")
if FAILS:
    print("RED %d"%len(FAILS)); sys.exit(1)
print("GREEN")
