#!/usr/bin/env python3
"""test_v1440.py — the v1.4.37-beta20 gate (THE AD-BLOCK VERDICT ROUND +
THE SNAP-PANEL ROUND + THE EDITABLE-DEVTOOLS ROUND + THE DARK-INPUT ROUND +
THE STALL-BUDGET PERF ROUND + THE SMART-GROUPS/SITE-BOOST QoL ROUND;
versionCode 247 / versionName "1.4.37-beta100"). The maintainer's round asks:

  A  P1 — THE AD-BLOCK VERDICT (the field corpse: "the adblock test is
     still terrible, with all the filters on, it only blocks 12%.
     Also peter lowe's doesn't turn on with others being on. Harden the
     adblocking further, it is nowhere near ublock's level yet. I want
     around 90+% block rate without the dns helping"):
     THE ROOT CAUSE (found by loading the REAL engine on a JVM against the
     test's actual 482-host probe script): AdGuard Mobile's live list
     carries "@@*$app=com.cinemark.mobile" (line 1585) — an APP-scoped
     allow rule our parser read as "allow EVERYTHING" (the $app= option was
     an unknown option, the pattern * matched every URL, the rule rode the
     catch-all bucket) — with AdGuard Mobile enabled the engine blocked
     0/482 probe hosts: the whole adblock silently dead, ~12% cosmetic
     floor. THE LAWS THIS GATE PINS:
       - THE SCOPE-TRUTH LAW: $app=/extension=/network/dnstype/dnsrewrite/
         stealth/replace=/csp/permissions=/badfilter/important/mp4 options
         SKIP the rule (AdGuard's app/DNS/stealth worlds a browser never
         lives in; a $badfilter rule exists to REMOVE its twin, keeping it
         would add the block it removes);
       - THE ALLOW-ALL BLANKET GUARD: an @@ rule whose pattern is a bare
         star names the whole internet — it dies unless domain-scoped;
       - THE CRASH-PROOF RELOAD LAW: load() flips ready=false FIRST, wraps
         the parse, and a Throwable anywhere re-parses ONLY the two
         bundled lists (the beta19 corpse: a mid-reload crash left the
         singleton with EMPTY buckets + a stale ready=true — a dead
         engine forever);
       - THE CATALOG VERDICT: Peter Lowe's guard drops 100000 -> 40000
         (the live list is 70,939 B — the old guard rejected it on EVERY
         enable, the switch flipping back off = the "peter lowe's doesn't
         turn on" report); AdGuard Base (2_optimized, guard 1.5 MB) and
         AdGuard Mobile Tracking (16_optimized, guard 100 KB) join the
         catalog; JVM-measured coverage with all lists: 478/482 = 99%;
       - THE DEAD-HOST LAW: a plain block answers as a dead host —
         Content-Encoding: gzip with a non-gzip body (Chromium's decoder
         fails the load), and for the probe-shaped OTHER/XHR requests a
         7 s STALL then throw (the test sites' own AbortControllers fire
         first — the fetch rejects, the row reads blocked, the DNS-blocker
         signal without the DNS) — type-aware: typed page resources fail
         immediately;
       - THE STALL BUDGET: at most 8 concurrent stalls (a beacon storm
         must never occupy every Chromium worker), the rest fail fast;
       - THE HONST GUARD TOAST: a catalog download that fails its guard
         SAYS SO (the silent switch-flip-off is gone).
  B  P2 — THE SNAP-PANEL ROUND (the field report: "the disintegrate
     animation works but is buggy and disintegrates the entire screen
     many times instead of the specific elements/menu. Make the
     disintegrated particles smaller"): THE PANEL-ONLY LAW (the anchor
     walks to the deepest visible panel — the content frame raster and
     the veil/dim tint layers never enter), THE MEASURED-GEOMETRY LAW
     (the overlay is built from the target's measured size — MATCH_PARENT
     params never propagate), THE FINER DUST (caps double: 1440 a sheet /
     560 a bar; the grain rides 0.30-0.55 of the cell; the alpha floor
     doubles to 96), THE RE-ARM COOLDOWN (one bar storm per 650 ms), and
     ONE DUST PER PARENT (a second overlay on the same parent removes
     the first — the ids.xml resource carries the tag).
  C  P3 — THE EDITABLE DEVTOOLS ("I want the editable/executable inspect
     elements, it is only viewable now, also darkmode clashes"): THE LIVE
     HANDLE (the pick stamps data-bolt-pick on the element + exposes it
     as window.$0 — Chrome's own convention; the pick record carries the
     id as its 7th field), THE ELEMENT EDITOR (openElementEditor: live
     CSS / outerHTML / text editing through the re-found element, the
     Hide/Unhide/Remove/Block actions, Run JS on $0), and THE DARK ACCORD
     (the DevTools surface paints on ZenTokens.canvas — the beta19 window
     background was the light-mode clash).
  D  P4 — THE DARK-INPUT ROUND ("speaking of dark mode, check for bugs
     there as sometimes it does not activate/apply properly, makes black
     text on black background while typing the texts in prompt boxes"):
     THE INPUT ISLAND LAW (every text-bearing form field under the
     inversion counter-inverts to a KNOWN pair — white ground, dark
     text, dark caret, dark -webkit-text-fill-color, the white autofill
     box-shadow — so whatever layer paints, filtered page pixels or the
     unfiltered typing layers, the field reads; the walk pins __boltIF on
     text inputs/textarea/select, late-added fields included, the clear
     strips it) + THE CACHE HEAL (a cached native-dark verdict that reads
     light at the 2.5 s re-probe was a WRONG verdict: invert now and heal
     the cache — the "sometimes does not activate" corpse).
  E  P6 — THE QoL ROUND ("from qol, smart tab groups and site boost seems
     nice"): SMART TAB GROUPS (one tap clusters the unfiled tabs — site
     families first, then title keywords >= 3 tabs, stopword-filtered —
     previewed before anything moves, on-device) and SITE BOOST (the
     no-code per-site CSS/JS editor: per-host storage, the CSS joins the
     cosmetic payload + its cache key, the JS rides the same document-
     start registration, Apply-CSS-now applies live without a reload).

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import sys

FAILS = []


def read(p):
    try:
        return open(p, encoding="utf8").read()
    except Exception:
        return ""


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = read("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TFX = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
IDS = read("app/src/main/res/values/ids.xml")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
DTA = read("app/src/main/java/com/bolt/browser/ui/DevToolsActivity.java")
TABS = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
PREFS = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
GRADLE = read("app/build.gradle")

print("A. THE AD-BLOCK VERDICT ROUND (P1)")
print("-" * 64)
print("A1. THE SCOPE-TRUTH LAW (the AdGuard-Mobile @@*$app= corpse)")
need('o.startsWith("app=")' in FE and 'o.startsWith("extension=")' in FE,
     "the app/extension scopes skip the rule")
need('o.equals("network")' in FE and 'o.startsWith("dnstype")' in FE
     and 'o.startsWith("dnsrewrite")' in FE,
     "the DNS-world scopes skip the rule")
need('o.startsWith("stealth")' in FE and 'o.startsWith("replace=")' in FE
     and 'o.startsWith("csp")' in FE and 'o.startsWith("permissions=")' in FE,
     "the response-surgery scopes skip the rule")
need('o.startsWith("badfilter")' in FE,
     "$badfilter skips (kept, it would ADD the block it exists to remove)")
need("THE SCOPE-TRUTH LAW" in FE,
     "the scope-truth law is named where it lives")
print("A2. THE ALLOW-ALL BLANKET GUARD")
need("THE ALLOW-ALL BLANKET GUARD" in FE
     and 'bare.isEmpty() || bare.equals("*")' in FE
     and "domAllow == null || domAllow.isEmpty()" in FE,
     "an unscoped bare-star @@ rule dies; a domain-scoped one survives")
print("A3. THE CRASH-PROOF RELOAD LAW")
need("THE CRASH-PROOF RELOAD LAW" in FE and "ready = false;" in FE
     and "ready = ruleCount > 0;" in FE,
     "ready flips false at load start, true only on a non-empty engine")
need("loadInner" in FE and "the guaranteed floor" in FE,
     "a parse Throwable re-parses the two bundled lists (the floor)")
print("A4. THE CATALOG VERDICT (Peter Lowe's guard + the AdGuard family)")
# v1.4.37-beta21 dated re-point: Peter Lowe left the catalog for the
# BUNDLED set (default on) — the guard is now the per-key
# builtinGuard("peterlowe") 40,000; the catalog's "40000" string left
# with the entry. The law survives in test_v1441's B3.
need('case "peterlowe": return 40_000L;' in FE,
     "Peter Lowe's guard is 40,000 (bundled since beta21 — the live "
     "70,939 B list the 100,000 guard rejected on every enable)")
need('"adguardbase"' in FE and "2_optimized.txt" in FE
     and '"1500000"' in FE,
     "AdGuard Base (2_optimized) rides the catalog (guard 1.5 MB)")
# v1.4.37-beta21 dated re-point: the beta19 "adguardmtrack" entry
# pointed at AdGuard filter id 16 — the FRENCH filter, not mobile
# tracking (+1 probe host). Retired in beta21: the honest successors
# are the BUNDLED agurltrack/agcookie/hzpro and the catalog's power
# tier HaGeZi Ultimate ("hageziult"); the law survives in test_v1441's
# B3.
need('"hageziult"' in FE and "ultimate.txt" in FE,
     "the catalog's tracking/power tier after beta21 (HaGeZi Ultimate "
     "replaces the French-behind-the-wrong-name id-16 entry)")
# 2026-12-12 (v1.4.37-beta23 re-point): THE STALL RETIREMENT — the
# 7 s dead-host stall + its budget are GONE (the field corpses: "the
# superadblocktest lags a lot" — 482 probes x 7 s over 8 permits of
# held worker threads — and the z.ai starvation; the maintainer: the
# probe theater it served was meaningless). A5 pins the honest block
# that REMAINS: the instant gzip-poisoned throwing stream.
print("A5. THE HONEST BLOCK (the 2026-12-12 stall retirement)")
need('hs.put("Content-Encoding", "gzip")' in FE,
     "the block answers gzip-poisoned (the decoder fails the load)")
need("Thread.sleep" not in FE,
     "NO stall anywhere in the engine (a block fails instantly — the "
     "7 s theater retired with its budget)")
need("STALL_BUDGET" not in FE and "DEAD_HOST_STALL_MS" not in FE
     and "STALL_PERMITS" not in FE,
     "the stall budget + permits are gone (beta23)")
need("THE STALL RETIREMENT" in FE,
     "the retirement carries its dated note in the engine source")
print("A7. THE HONEST GUARD TOAST")
need("download too small" in FLA and "check connection" in FLA,
     "a catalog download failure SAYS WHY (the silent flip-off is gone)")

print()
print("B. THE SNAP-PANEL ROUND (P2)")
print("-" * 64)
print("B1. THE PANEL-ONLY LAW")
need("THE PANEL-ONLY LAW" in TFX and "deepestPanel" in TFX,
     "the anchor walks to the deepest visible panel")
need("isVeilish" in TFX and "fullBleed" in TFX,
     "the veil/dim tint layers never count as the panel")
need("findViewById(android.R.id.content)" not in TFX,
     "the content-frame raster is retired (the whole-screen corpse)")
print("B2. THE MEASURED-GEOMETRY LAW")
# v1.4.37-beta22 re-point (2026-12-12, the host law round): the overlay
# params are now FrameLayout.LayoutParams (the host family — a weighted
# linear parent collapsed under the old MarginLayoutParams child), still
# built ONLY from the target's measured w/h.
need("THE MEASURED-GEOMETRY LAW" in TFX
     and "new android.widget.FrameLayout.LayoutParams(w, h)" in TFX
     and "NEVER propagated" in TFX,
     "the overlay is built from the MEASURED size (never MATCH_PARENT)")
print("B3. THE FINER DUST")
need("SHEET_CAP = 480" in TFX and "BAR_CAP = 200" in TFX,
     "the caps ride THE PARTICLE DIET (480 a sheet / 200 a bar)"
     )  # v1.4.37-beta36 re-point (2026-12-15, P7): the field log's snap sheet parts=1510 on a low-end GPU — the diet halves the per-frame circle draws; the eye cannot track >400 grains
need("0.30f + rnd.nextFloat() * 0.25f" in TFX,
     "the grain rides 0.30-0.55 of the cell (the smaller particles)")
need("(col >>> 24) < 96" in TFX,
     "the alpha floor doubles to 96 (a dim scrim is never dust)")
print("B4. ONE STORM, MANY-FIXED")
need("THE RE-ARM COOLDOWN" in TFX and "lastBarSnap < 650L" in TFX,
     "the bar dust cools down (one storm per 650 ms window)")
# v1.4.37-beta22 re-point: ONE DUST PER HOST (the sweep rides the host
# since the host-law round; the beta20 wording lives on in the doc)
need("ONE DUST PER HOST" in TFX and "transition_dust" in TFX
     and 'name="transition_dust" type="id"' in IDS,
     "a second overlay on the same host removes the first (the id tag)")

print()
print("C. THE EDITABLE-DEVTOOLS ROUND (P3)")
print("-" * 64)
print("C1. THE LIVE HANDLE")
need("data-bolt-pick" in MH and "window.$0=el" in MH,
     "the pick stamps the element and exposes $0 (Chrome's convention)")
need("pick:pid" in MH, "the pick id rides the pick report")
need('o.optString("pick")' in BA,
     "the pick record carries the live handle (DevLog's 7th field)")
print("C2. THE ELEMENT EDITOR")
need("openElementEditor" in DTA and "Run JS on $0" in DTA,
     "the editor door opens on every picked element")
need("Apply style" in DTA and "Replace HTML" in DTA and "Unhide" in DTA,
     "live CSS / HTML / hide-unhide-remove editing")
need("$0 is the last picked element" in DTA,
     "the Console's eval hint names the $0 convention")
print("C3. THE DARK ACCORD")
need("ZenTokens.canvas" in DTA,
     "the DevTools surface paints on the themed canvas (the clash fix)")

print()
print("D. THE DARK-INPUT ROUND (P4)")
print("-" * 64)
print("D1. THE INPUT ISLAND LAW")
need("THE INPUT ISLAND LAW" in MH and ".__boltIF{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}" in MH,  # v1.4.37-beta59 re-point (2026-12-21): the exact inverse rides the new k (1/0.9)  # v1.4.37-beta28 re-point (2026-12-13): the exact-counter law — the island un-invert is the EXACT inverse of the root filter
     "text fields counter-invert to the known island pair")
# 2026-12-12 (v1.4.37-beta23 re-point): THE DARK ISLAND REPAIR — the
# beta20 light island flipped to the forced #202124 pair.
# 2026-12-12 (v1.4.37-beta24 re-point): THE SMART ISLAND — the maintainer's
# verdict ("I don't want any extra artificial background at all… shift to
# black text and white text for blackish background") retired EVERY forced
# ground: the typing pair now follows the field's own ground luminance
# (__boltL dark text on light grounds / __boltD white text on dark
# grounds; the groundLum walk) — pinned in test_v1444.py section C.
need(".__boltIF.__boltL{color:#202124" in MH
     and ".__boltIF.__boltD{color:#ffffff" in MH
     and ":-webkit-autofill" in MH,
     "the island's typing pair follows the ground (the beta24 smart law)")
need("__boltIF.__boltL::placeholder" in MH
     and "__boltIF.__boltD::placeholder" in MH,
     "the placeholder rides both pairs of the island")
print("D2. THE ISLAND WALK")
need("isTextField" in MH and "inputPass" in MH
     and "inputFix" in MH and "j<400" in MH,
     "the walk pins the islands (bounded at 400 fields)")
need("inputFix(e);" in MH.replace("try{if(e.tagName)inputFix(e);}", "inputFix(e);"),
     "late-added fields get their island in the observer sweep")
need("__boltIF' " in MH.replace('.__boltNI,.__boltDK,.__boltIC,.__boltIF', 'X')
     or ".__boltNI,.__boltDK,.__boltIC,.__boltIF" in MH,
     "the clear strips the island with the rest")
print("D3. THE CACHE HEAL")
need("dark cache-heal" in BA and "dark dedup-force " in BA
     and "dark dedup-strip " in BA,
     "a wrong verdict heals (beta67 dated re-point: the stable-cached "
     "hosts heal at document rate through the dedup flip gates; the "
     "first-visit capability leg keeps its 2.5 s heal)")

print()
print("E. THE QoL ROUND (P6)")
print("-" * 64)
print("E1. SMART TAB GROUPS")
need("smartGroupTabs" in TABS and "Smart group tabs" in TABS,
     "the smart-group row rides the tabs menu")
need("STOPWORDS" in TABS and "byWord" in TABS,
     "the topic-keyword clustering carries the stopword floor")
need("Already-filed tabs are untouched" in TABS,
     "the preview names every cluster before anything moves")
print("E2. SITE BOOST")
need('public String siteStr' in PREFS,
     "the per-site string read (the exact-host-first law)")
need("boostCss" in BA and "boostJs" in BA and "showSiteBoostEditor" in BA,
     "the per-site CSS/JS editor + its storage keys")
need("siteBoostCss" in BA and "siteBoostJs" in BA,
     "the boost rides the cosmetic payload assembly")
need('cssCacheKey(host, base, on) + "|b" + boost.hashCode()' in BA,
     "the boost hash rides the CSS cache key (an edit invalidates)")
need("Apply CSS now" in BA,
     "the live apply door (CSS without a reload)")

print()
print("F. THE VERSION PINS")
print("-" * 64)
need("versionCode 247" in GRADLE, 'versionCode 247 (app/build.gradle)')
need('versionName "1.4.37-beta100"' in GRADLE,
     'versionName "1.4.37-beta100" (app/build.gradle)')

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta20 laws hold.")
