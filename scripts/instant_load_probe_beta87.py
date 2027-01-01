#!/usr/bin/env python3
"""instant_load_probe_beta87.py — v1.4.37-beta87 THE ADBLOCK ENGINE
PERF + LIVE-APPLY ROUND's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta86 tree (the tag
v1.4.37-beta86's code tree: version pins read 233/1.4.37-beta86, the
catalog rows ride balanced/strong via the beta64 opt-in law, the light
stage drops easylist at the protection tiers (LIGHT_WAVE_MAX only),
the 5 s `filters fullwait` block + awaitFullReady + the bridge's
full-pace wait ride the first document, the fingerprint has NO pgen,
no bumpPresetGen at either commit channel, no post-parse supersede
skip, the sweep never clears the cosmetic caches, the merge loop
keeps every fragment pinned) / GREEN on this tree.

The round (the owner's task book of 2026-12-27, base beta86 vc233 —
the beta86 roadmap's feel half MOVES to beta88; the owner redirected
beta87 to the adblock engine perf + live-apply):
(1) CATALOG NOT EVERY TIER (strong = bounded built-ins; the 306K
    catalog pair leaves strong/fast/balanced; ultra keeps the full
    uBlock catalog, parsed async, bounded memory).
(2) THE FULLWAIT REMOVAL (readiness async: the first document paces
    the CORE — the core wave carries easylist at every protection
    tier — first-frame CSS immediate, the network gate ready before
    the first subresource, wave 2 fires but never blocks).
(3) LIVE-APPLY (the preset gen bump — `coalesce skip=unchanged`
    never skips a commit; the level applies to the live tab without a
    restart; the cosmetic/pageCss caches clear at every publish so
    weakening actually shows live).
(4) RAPID SWITCHING (background parse + debounce + atomic swap + the
    supersede skip; no crash/ANR)."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
GRADLE = rd("app/build.gradle")

print("== 1. CATALOG NOT EVERY TIER ==")
need("versionCode 234" in GRADLE and '"1.4.37-beta87"' in GRADLE,
     "0 the beta87 stamp (234 / 1.4.37-beta87)")
need('if ("ultra".equals(sPreset) || "ublock".equals(sPreset)\n'
     '                    || "custom".equals(sPreset)) {' in FE,
     "1a the catalog-scope gate (the catalog rows parse ONLY under "
     "ultra/ublock/custom)")
# the gate must sit INSIDE the fast-truth block, BEFORE the catalog
# loop, and the custom-list walk must stay OUTSIDE it
ft = FE.find("if (!lightStage && presetHeavyWave(sPreset)) {")
gate = FE.find('|| "custom".equals(sPreset)) {')
cat = FE.find("for (String[] cat : DOWNLOAD_CATALOG) {", gate - 400)
need(0 <= ft < gate < cat,
     "1b the scope gate rides inside the fast-truth block, ahead of "
     "the catalog loop (the beta64 outer law untouched)")
cd = FE.find("// custom downloaded lists", gate)
need(gate < cat < cd,
     "1c the custom downloaded lists keep the beta63 law (outside the "
     "catalog scope — a user-added list is never 'the catalog')")
need("THE CATALOG SCOPE (the owner's perf law" in FE,
     "1d the law is dated in the source")
need("rides in Ultra (+ uBlock) tiers only" in FLA,
     "1e the catalog row names the REAL ride (the picker's honest "
     "word; balanced/strong/fast parse none)")
need('rides in Balanced+ tiers' in FLA.split("private Row customList(")[0]
     or FLA.count("rides in Balanced+ tiers") >= 1,
     "1f the custom-list row keeps its own true ride word (the "
     "beta64-era pin rides the custom row now)")

print("== 2. THE CORE WAVE + THE FULLWAIT REMOVAL ==")
need('&& !"easylist".equals(key)\n'
     '                        && !"agmobile".equals(key)) {' in FE,
     "2a THE CORE WAVE: easylist + agmobile join the light stage at "
     "every protection tier (wave 1 == the FAST_SET; the display-ad "
     "core is live before the first subresource)")
need('if ("fast".equals(sPreset)) {\n'
     '                    if ("easylist".equals(key)) return;' in FE,
     "2b the fast tier keeps its byte-identical beta67 law (fast4 "
     "light + easylist at first paint)")
need('!"ublock".equals(sPreset)' in FE
     and 'text.length() > LIGHT_WAVE_MAX' in FE
     and '"ublock".equals(Prefs.get(app).filterPreset())' in FE,
     "2c the beta62 split + the ublock full-load law survive "
     "byte-identical (the era pins)")
need('" stage=core"' in FE and '" stage=light"' in FE,
     "2d the ready line names the core wave at the protection tiers "
     "(fast keeps the pinned stage=light word)")
need("public boolean awaitFullReady" not in FE
     and ".awaitFullReady(" not in BA,
     "2e THE FULLWAIT REMOVAL: the method + both call sites left the "
     "tree (the owner's order)")
need('"filters fullwait host="' not in BA
     and '"filters asyncfull host="' in BA
     and "asyncFullLogged" in BA,
     "2f the honest NON-BLOCKING read replaces the block (once per "
     "process: pending=1 names the wave-2 state)")
# v1.4.37-beta117 re-point (zai-1 P1.2): the ready wait is bounded to 300 ms at
# BOTH callers (was 1800 first-doc / 400 pageCss — the beta97 core-wave
# bound). The owner's beta116 log read a 6-minute first load; the brief's
# P1.2 gate orders the ready wait <= ~300 ms. The law these pins guard —
# the first main-frame request paces a cold engine and the wait still ends
# the MOMENT the core publishes — is unchanged; only the bound moved.
need(".awaitReady(300L)" in BA and ".awaitReady(1800L)" not in BA and ".awaitReady(1200L)" not in BA,
     "2g the first-doc CORE wait at the 300 ms bound (beta117; was 1800) (covers the "
     "core wave's field-class parse)")
# v1.4.37-beta117 re-point (zai-1 P1.2): the ready wait is bounded to 300 ms at
# BOTH callers (was 1800 first-doc / 400 pageCss — the beta97 core-wave
# bound). The owner's beta116 log read a 6-minute first load; the brief's
# P1.2 gate orders the ready wait <= ~300 ms. The law these pins guard —
# the first main-frame request paces a cold engine and the wait still ends
# the MOMENT the core publishes — is unchanged; only the bound moved.
need(".awaitReady(300L)" in BA and ".awaitReady(400L)" not in BA and ".awaitFullReady(400L)" not in BA,
     "2h the pageCss bridge paces the CORE (first-frame CSS "
     "immediate)")
need("kickHeavyForFirstDoc();" in BA and "fullReady()" in BA,
     "2i the first-doc kick STAYS (wave 2 fires at the first request, "
     "non-blocking; fullReady feeds the asyncfull line)")
need("THE KICK OUTLIVES ITS WAIT" in FE,
     "2j the kick's own dated law (the wait died; the fire stays)")

print("== 3. LIVE-APPLY: THE PRESET GEN BUMP + THE CACHE CLEAR ==")
need("private static volatile long presetGen = 0L;" in FE
     and "public static void bumpPresetGen()" in FE,
     "3a the preset generation + the bump door")
need("sb.append(\"pgen=\").append(presetGen).append(';');" in FE,
     "3b the generation rides the fingerprint (a commit NEVER reads "
     "unchanged)")
need("FilterEngine.bumpPresetGen();" in BA
     and "applyShieldDetent" in BA,
     "3c the pill's commit channel bumps (the tier-to-tier apply "
     "always fires)")
need("FilterEngine.bumpPresetGen();" in FLA,
     "3d the FilterLists picker's commit channel bumps (both doors)")
offLeg = BA.split("protected void applyShieldDetent")[1][:900]
need("bumpPresetGen" not in offLeg.split("prefs.setAdblock(true);")[0],
     "3e the Off commit never bumps (the beta86 law: no parse "
     "follows an Off)")
need("synchronized (cssCache) { cssCache.clear(); }" in BA
     and "synchronized (cosmeticPartCache) { cosmeticPartCache.clear(); }" in BA,
     "3f THE CACHE CLEAR: the sweep clears the dead-generation "
     "sheets at every publish (weakening actually shows live; the "
     "32-slot LRU stops paying the old tier's memory)")
need("presetReloadPending" in BA and '"preset apply reload-once"' in BA,
     "3g the beta86 post-parse reload leg rides every publish (the "
     "preservation pin)")

print("== 4. RAPID SWITCHING: THE SUPERSEDE SKIP + THE MEMORY BOUNDS ==")
need("floored = true;" in FE
     and "if (fullParse && !lightStage && !floored) {" in FE
     and "filters parse superseded gen=" in FE,
     "4a THE SUPERSEDE SKIP: a parse whose state moved mid-run is "
     "abandoned (no publish of a stale tier; the floor exempt)")
need("lastParsedFp = fp;" in FE
     and "acKeywords.clear();" in FE,
     "4b the abandoned parse records NO fp and drains NO automaton "
     "(the queued load serves the new state)")
need("frags[jx] = null;" in FE,
     "4c the fragment release (the merge peak bounds — 'ultra "
     "bounded, mem sane')")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE
     and "reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS)" in FE,
     "4d the debounce laws survive (the 600 ms preset window + the "
     "8 s settle; the beta86 pins)")

print("== 5. THE PRESERVATION PINS (the round must not break the law) ==")


def arr(name, src):
    m = re.search(r"String\[\] " + name + r" = \{(.*?)\};", src, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


fast, bal, strong = arr("FAST_SET", FE), arr("BALANCED_SET", FE), arr("STRONG_SET", FE)
need(set(fast) <= set(bal) <= set(strong) and strong,
     "5a Fast ⊂ Balanced ⊂ Strong (the beta86 monotone law, "
     "asserted on the literal arrays)")
need("ULTRA_SET = STRONG_SET" in FE,
     "5b ultra's built-ins == strong's (the beta86 law)")
need("BOLT_PLAYER_GUARD" in FE
     and 'if ("ublock".equals(sPreset) || "ultra".equals(sPreset)) {' in FE,
     "5c the ultra player guard + the covers ride wave 2 with the "
     "catalog (ultra keeps uBlock FULL)")
need("THE FAST-TRUTH GATE (the 305K-rule catalog" in FE,
     "5d the beta64 gate comment keeps its pinned name (the fast law "
     "unchanged)")
need("presetReloadPending = false;" in BA,
     "5e the Off commit clears the reload flag (the beta86 law)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("instant_load_probe_beta87: GREEN")
