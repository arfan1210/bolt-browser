#!/usr/bin/env python3
"""beta70_repoints.py — the DATED RE-POINTS the beta70 round's code edits
legitimately moved in the standing gates (the standing method: the drift
is named with dated notes at each pinned target; the LAWS are unchanged).

The classes this round:
1. THE SEG-WINDOW GROWTH: the E2 device-leg comment block (~1.7 KB)
   rides Tab.applyWebDark's head before the `if (algDarkeningSupported())`
   resolver gate — the [:3600]/[:2400] windows in v1461/v1462/v1463 no
   longer reach it (the beta58 P2b precedent). The site-toggle door's e2
   branch (~0.8 KB) rides applySiteDarkNow before the darkApplyOrHold
   leg — v1465's 3200-byte segment no longer reaches it. The ux-bar
   arms (~0.4 KB) ride the onPageStarted/commit heads — v1398's
   UA-heal windows no longer reach (the fourth round running for that
   file's head growth).
2. THE E2 BEHAVIORAL PIN (v1488): the beta67 record "the E2 swap did
   NOT ship (frozen)" is SUPERSEDED by the beta70 DEVICE-LEG LAW: the
   swap ships GATED behind the debug toggle + the native-dark verdict
   gate — the lab-negative record stands honored (never BLIND)."""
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


W_E2 = (" # v1.4.37-beta70 re-point (2026-12-24): the E2 device-leg "
        "comment block rides applyWebDark's head before the resolver "
        "gate — the window widens; the gate law itself is unchanged")

# ---- v1461: the ONE-resolver window
edit("scripts/test_v1461.py",
     '''need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:3600],
     "applyWebDark arms its opt-out through the ONE resolver (one "''',
     '''need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:5400],
     "applyWebDark arms its opt-out through the ONE resolver (one "'''.rstrip() + W_E2 + "\n" + '''     "question, one truth)")''',
     "v1461-resolver-window")

# ---- v1461: the WEBVIEW feature-gate window
edit("scripts/test_v1461.py",
     '''need("algDarkeningSupported()" in TJ.split("public void applyWebDark")[1][:2400]
     or "WebViewFeature.ALGORITHMIC_DARKENING" in TJ.split("public void applyWebDark")[1][:2400],''',
     '''need("algDarkeningSupported()" in TJ.split("public void applyWebDark")[1][:5400]
     or "WebViewFeature.ALGORITHMIC_DARKENING" in TJ.split("public void applyWebDark")[1][:5400],'''.rstrip() + W_E2,
     "v1461-featuregate-window")

# ---- v1462: the WEBVIEW feature gate (the algdark resolver)
edit("scripts/test_v1462.py",
     '''need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:3600],
     "applyWebDark keeps the WEBVIEW feature gate (the algdark resolver)")''',
     '''need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:5400],
     "applyWebDark keeps the WEBVIEW feature gate (the algdark resolver)")'''.rstrip() + W_E2,
     "v1462-featuregate-window")

# ---- v1463: the algdark resolver gate
edit("scripts/test_v1463.py",
     '''need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:3600],
     "applyWebDark keeps the algdark resolver gate (the auto-darkener "
     "stays opted out — this round only tells the page the truth)")''',
     '''need("if (algDarkeningSupported())" in TJ.split("public void applyWebDark")[1][:5400],
     "applyWebDark keeps the algdark resolver gate (the auto-darkener "
     "stays opted out — this round only tells the page the truth)")'''.rstrip() + W_E2,
     "v1463-resolver-window")

# ---- v1465: the site-toggle segment (the e2 branch rides before the leg)
edit("scripts/test_v1465.py",
     '''tog = seg(BA, "dark site-toggle host=", 3200)''',
     '''tog = seg(BA, "dark site-toggle host=", 4000)  # v1.4.37-beta70 re-point (2026-12-24): the door's e2 branch rides before the probe-decide leg — the segment widens; the law itself is unchanged''',
     "v1465-toggle-seg")

# ---- v1398: the three UA-heal windows (the head-growth class, 4th round)
edit("scripts/test_v1398.py",
     '''re.search(r"onPageStarted\\(WebView view, String url, Bitmap favicon\\) \\{[\\s\\S]{0,10600}?applyUaFor\\(BrowserActivity\\.this, view, url, \\"start\\"\\)"''',
     '''re.search(r"onPageStarted\\(WebView view, String url, Bitmap favicon\\) \\{[\\s\\S]{0,11400}?applyUaFor\\(BrowserActivity\\.this, view, url, \\"start\\"\\)"''',
     "v1398-start-window")
edit("scripts/test_v1398.py",
     '''re.search(r"onPageCommitVisible\\(WebView view, String url\\) \\{[\\s\\S]{0,3600}?applyUaFor\\(BrowserActivity\\.this, view, url, \\"commit\\"\\)"''',
     '''re.search(r"onPageCommitVisible\\(WebView view, String url\\) \\{[\\s\\S]{0,4400}?applyUaFor\\(BrowserActivity\\.this, view, url, \\"commit\\"\\)"''',
     "v1398-commit-window")
edit("scripts/test_v1398.py",
     '''re.search(r"onPageCommitVisible\\(WebView view, String url\\) \\{[\\s\\S]{0,2600}?if \\(ct != null && ct\\.applyUaFor\\(BrowserActivity\\.this, view, url, \\"commit\\"\\)\\) \\{\\s*\\n\\s*view\\.reload\\(\\);"''',
     '''re.search(r"onPageCommitVisible\\(WebView view, String url\\) \\{[\\s\\S]{0,3400}?if \\(ct != null && ct\\.applyUaFor\\(BrowserActivity\\.this, view, url, \\"commit\\"\\)\\) \\{\\s*\\n\\s*view\\.reload\\(\\);"''',
     "v1398-commit-reload-window")

# ---- v1488: the E2 behavioral pin — the beta70 DEVICE-LEG LAW supersedes
edit("scripts/test_v1488.py",
     '''need('setAlgorithmicDarkeningAllowed(w.getSettings(), false)' in TAB
     and 'setAlgorithmicDarkeningAllowed(w.getSettings(), true)' not in TAB,
     "the E2 swap did NOT ship (the beta40 opt-OUT stays the only "
     "algorithmic-darkening call — the lab's negative honored, the E1 "
     "filter engine owns the pages)")''',
     '''need('e2Allowed = pe.darkEngineE2()' in TAB
     and '!nativeDarkVerdict(c, url)' in TAB,
     "the E2 swap ships GATED (beta70 re-point: the device-leg law — the "
     "debug toggle + the native-dark verdict gate; the lab's negative is "
     "honored BY the gate — the swap never ships BLIND, OFF keeps the "
     "E1 opt-out byte-identical, the filter engine owns every default "
     "page)")''',
     "v1488-e2-pin")

print("beta70_repoints done")

# ---- efficiency_probe_beta67: the probe's own E2 pin (the v1488 twin —
#      the same re-point applied in-place above; recorded here so the
#      script is the round's complete re-point record, idempotent)
edit("scripts/efficiency_probe_beta67.py",
     '''    need('setAlgorithmicDarkeningAllowed(w.getSettings(), false)' in TAB
         and 'setAlgorithmicDarkeningAllowed(w.getSettings(), true)' not in TAB,
         "1 GREEN: NO algorithmic-darkening ON arm shipped (the beta40 "
         "opt-OUT stays the only setter call — the E1 filter engine owns "
         "the pages)")''',
     '''    # v1.4.37-beta70 re-point: the beta70 DEVICE-LEG LAW supersedes the
    # swap-not-shipped record — the swap ships GATED behind the debug
    # toggle + the native-dark verdict gate (never BLIND; OFF keeps the
    # E1 opt-out byte-identical; the lab's negative is honored BY the
    # gate — the desktop chromium produced no darkening, so only the
    # owner's device can decide).
    need('e2Allowed = pe.darkEngineE2()' in TAB
         and '!nativeDarkVerdict(c, url)' in TAB,
         "1 GREEN: the algorithmic-darkening arm ships GATED (beta70 "
         "re-point: the debug toggle + the verdict gate; OFF keeps the "
         "E1 opt-out byte-identical — the filter engine owns every "
         "default page)")''',
     "efficiency-probe-e2-pin")

# ---- test_v1461's duplicated tail line (the first cut's own wound —
#      the re-point script inserted the continuation line twice; the
#      duplicate rides out here so the record is complete)
edit("scripts/test_v1461.py",
     '''     "question, one truth)")
     "question, one truth)")''',
     '''     "question, one truth)")''',
     "v1461-dup-tail")
