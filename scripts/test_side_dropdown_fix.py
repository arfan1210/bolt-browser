#!/usr/bin/env python3
"""Side-branch check for the HTML select dropdown fix + side-build identity.

Run locally with: python3 scripts/test_side_dropdown_fix.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = 0


def need(ok, msg):
    global FAIL
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        FAIL += 1


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


tab = read("app/src/main/java/com/bolt/browser/core/Tab.java")
nf = tab[tab.find("public static Context nightCfgContext"):]
nf = nf[:nf.find("public static boolean assertScheme")]
manifest = read("app/src/main/AndroidManifest.xml")
workflow = read(".github/workflows/side-release.yml")
ba = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
si = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
dl = read("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
sq = read("app/src/main/java/com/bolt/browser/util/ShareQr.kt")

print("A. THE DROPDOWN FIX (Activity-linked WebView context)")
need("new android.view.ContextThemeWrapper(base" in nf,
     "nightCfgContext wraps the caller in a ContextThemeWrapper")
need("applyOverrideConfiguration(cfg)" in nf,
     "the night uiMode override still lands in the configuration")
need("base.createConfigurationContext(" not in nf,
     "the plain ContextImpl (no Activity token) is gone")
need("Theme_Bolt_WebScheme_Dark : com.bolt.browser.R.style.Theme_Bolt_WebScheme_Light" in nf,
     "the scheme-flag theme overlay pair is kept")

print("B. THE SIDE-BUILD IDENTITY (installs next to the main app)")
need('android:authorities="${applicationId}.fileprovider"' in manifest,
     "FileProvider authority follows the applicationId")
need('android:taskAffinity="${applicationId}.incognito"' in manifest,
     "incognito taskAffinity follows the applicationId")
need('"com.bolt.browser.fileprovider"' not in ba and
     '"com.bolt.browser.fileprovider"' not in si and
     '"com.bolt.browser.fileprovider"' not in dl and
     '"com.bolt.browser.fileprovider"' not in sq,
     "no FileProvider call site hardcodes the main package name")
need("com.bolt.browser.side" in workflow,
     "the workflow builds with a distinct applicationId")
need("keytool -genkeypair" in workflow and "openssl rand" in workflow,
     "the workflow generates a fresh random signing key")
need("gh release create" in workflow and "contents: write" in workflow,
     "the workflow publishes a GitHub release")

if FAIL:
    print("%d FAILURE(S)" % FAIL)
    sys.exit(1)
print("ALL GREEN")
