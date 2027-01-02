#!/usr/bin/env python3
"""instant_load_probe_beta88.py — v1.4.37-beta88 Round 1.1 (THE TIER
SHRINK + THE PRE-COMPILED INSTANT SWAP)'s RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta87 tree (the tag
v1.4.37-beta87's code tree: version pins read 234/1.4.37-beta87,
balanced still carries easyprivacy/agcookie, strong still carries
hzpro (~367K net — the 6-8s parse class), ULTRA_SET aliases
STRONG_SET, ultra derives the full 300k catalog, the guard rides
ultra-only without the titles-next allow, no compiled-set cache, no
instant swap, no idle precompile, the beta86 presetReloadPending +
`preset apply reload-once` delayed reload alive, fetchMissingAsync
fetches ultra's catalog legs, the catalog row reads "rides in Ultra
(+ uBlock) tiers only") / GREEN on this tree.

The round (the owner's task book of 2026-12-27, Round 1.1):
(1) SHRINK TIERS — REMOVE HaGeZi(hz) and the 300k catalog from
    strong/ultra DEFAULTS; strong ~70K (fast+am+au+ac, NO hz); ultra
    = strong + UBLOCK_* covers (~100-150K, NO catalog/hz);
    ULTRA_SET must NOT alias STRONG_SET; parse <1.5s; pss <350MB.
(2) PRE-COMPILE + INSTANT SWAP — compile each tier's bucket+
    AhoCorasick ONCE (background at startup/idle), cache compiled
    sets; on shield commit: ATOMIC swap + bump gen + CLEAR the tab
    cosmetic/pageCss cache + re-inject cosmetic for live tabs
    IMMEDIATELY; NO reparse on switch, NO delayed reload-once, NO
    auto-refresh wait.
(3) RAPID SWITCH = O(1) — cached tiers parse nothing; no queued
    6-8s parses; no crash/ANR on 20x rapid switching.
(4) YOUTUBE ULTRA/STRONG — whitelist the player's necessary
    scripts/requests so videos+titles load first try.
(5) MEMORY — bound compiled-set cache (active + spare); release
    frags; no 527MB; no trim-storm."""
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


def arr(name, src):
    m = re.search(r"String\[\] " + name + r" = \{(.*?)\};", src, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


print("== 0. the beta88 stamp ==")
need("versionCode 235" in GRADLE and '"1.4.37-beta88"' in GRADLE,
     "0 the beta88 stamp (235 / 1.4.37-beta88)")

print("== 1. SHRINK TIERS (the measured ~70K class; hz + the catalog out of the defaults) ==")
fast = arr("FAST_SET", FE)
bal = arr("BALANCED_SET", FE)
strong = arr("STRONG_SET", FE)
ultra = arr("ULTRA_SET", FE)
need(set(fast) == {"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"},
     "1a FAST_SET unchanged (as today — the owner's own words)")
need(set(bal) == set(fast) | {"agcookie"} and "easyprivacy" not in bal,
     "1b balanced = fast + agcookie (the 'fast + small' — ep moved to ultra, dated)")
need(set(strong) == set(bal) and "hzpro" not in strong,
     "1c strong == balanced's set, NO hz (the ~70K squeeze; the gates differentiate)")
need(set(ultra) == set(strong) | {"easyprivacy"} and "hzpro" not in ultra
     and "ULTRA_SET = STRONG_SET" not in FE,
     "1d ULTRA_SET its OWN array (never the alias) — strong's set + ep")
need(set(fast) <= set(bal) <= set(strong) <= set(ultra),
     "1e the monotone ladder over the arrays (Fast ⊆ Balanced ⊆ Strong ⊆ Ultra)")
need('case "balanced":\n                return in(BALANCED_SET, key);' in FE
     and 'case "strong":\n                return in(STRONG_SET, key);' in FE
     and 'case "ultra":\n                return in(ULTRA_SET, key);' in FE,
     "1f every named arm reads its own array (the single-source law)")
need('if (!"ublock".equals(preset)) return false;' in FE,
     "1g presetCatalogOn: ULTRA derives NOTHING (the 300k catalog out of the ultra default)")
need('if ("ublock".equals(sPreset)\n                    || "custom".equals(sPreset)) {' in FE
     and '"custom".equals(sPreset)\n                        ? p.listEnabled(cat[0], false)' in FE,
     "1h the parse-site catalog brace: ublock (derived) + custom (explicit) only")
need('if (!missing && "ublock".equals(p.filterPreset()))' in FE,
     "1i fetchMissingAsync: ultra's catalog legs LEFT (the generic per-key leg owns ultra's files)")
need("rides in Custom + Ultra tiers only" in FLA  # v1.4.37-beta119 re-point (zai-B): the uBlock tier merged into Ultra at beta117 — the ride word names the live tier
     and '"ultra".equals(prefs.filterPreset())' in FLA,
     "1j the picker's catalog row names the beta88 ride (ultra joined the bounded detector)")

print("== 2. PRE-COMPILE + INSTANT SWAP ==")
# the cache region: "" on a pristine prior-round tree (every pin below then
# FAILS honestly instead of crashing — the RED transcript counts failures)
cache = (FE.split("THE PRE-COMPILED TIER SETS", 1)[1]
         .split("the list-state fingerprint", 1)[0]
         if "THE PRE-COMPILED TIER SETS" in FE else "")
need("private static final class TierBuild" in cache
     and "TIER_BUILDS" in cache and "recordTierBuild" in cache,
     "2a the compiled-set cache: TierBuild (Build + AhoCorasick) + the map + the record door")
need("if (!f.exists()) return null;   // the missing-file guard" in cache,
     "2b the missing-file guard (a build compiled without its lists never caches/serves)")
need("public static boolean tryPresetSwap(Context c) {" in FE
     and "if (parseInFlight) return false;" in FE
     and "NEVER takes the load() monitor" in FE,
     "2c tryPresetSwap: the instant swap, UI-thread-safe (a parse in flight declines to the miss path)")
need("eng.publish(tb.b);" in FE and "eng.ac = tb.ac;" in FE
     and "eng.generation++;" in FE,
     "2d the atomic swap shape (publish + the automaton as ONE volatile ref + the gen bump)")
need('try { lastParsedFp = listsFingerprint(app); }' in FE
     and 'Diag.log(app, "preset swap instant tier="' in FE,
     "2e the swap records the state fp + its own diag line (privacy-safe)")
need("FilterEngine.tryPresetSwap(this);" in BA
     and "if (!swapped) {" in BA.split("protected void applyShieldDetent")[1][:2600],
     "2f the pill's commit door: swap FIRST, the debounced parse only on a miss")
need("try { swapped = FilterEngine.tryPresetSwap(this); }" in FLA
     and "if (!swapped) {" in FLA,
     "2g the picker's commit door: the same swap-first law")
need("scheduleTierPrecompile" in FE and "precompileTick" in FE
     and "THREAD_PRIORITY_BACKGROUND" in cache
     and "precompileInFlight" in FE,
     "2h the idle precompile: ONE spare build per pass, background priority, latched")
need("acBefore" in FE and "ac != acBefore" in FE,
     "2i the record guard: never cache a new Build with an old automaton")

print("== 3. RAPID SWITCH = O(1) (no crash/ANR) ==")
need("presetReloadPending" not in BA and "preset apply reload-once" not in BA,
     "3a the delayed `preset apply reload-once` flag is RETIRED (no auto-refresh wait)")
need("NO reparse on switch" in FE and "switching among cached tiers is O(1) by" in BA,
     "3b the no-reparse/no-ANR laws dated in both sources")
need('"filters parse superseded gen="' in FE and "floored" in FE,
     "3c the beta87 supersede skip survives (the floor exempt) — a stale parse can never publish over the swap")

print("== 4. YOUTUBE ULTRA/STRONG ==")
need('if ("strong".equals(sPreset) || "ultra".equals(sPreset)) {\n'
     '            parse(BOLT_PLAYER_GUARD, "player guard");' in FE,
     "4a the player guard rides strong+ultra (its own brace)")
need('@@||www.youtube.com/youtubei/v1/next?$xmlhttprequest,domain=youtube.com' in FE,
     "4b the titles feed allow (the innertube NEXT call — videos+titles first try)")
need('if ("ublock".equals(sPreset) || "ultra".equals(sPreset)) {' in FE
     and 'parse(UBLOCK_HOST_COVER, "uBlock host cover");' in FE,
     "4c the UBLOCK_* covers keep their ultra+ublock brace")

print("== 5. MEMORY (active + spare; no trim-storm) ==")
need("while (TIER_BUILDS.size() > 2) {" in FE
     and "drop = e.getKey()" in FE
     and "equals(activeTierKey)) { drop = e.getKey(); break; }" in FE.replace("\n", " ") or
     'if (!e.getKey().equals(activeTierKey)) { drop = e.getKey(); break; }' in FE,
     "5a the bound: active + ONE spare (the eldest non-active drops; the active never evicted)")
need("System.gc" not in cache and "onTrimMemory" not in cache and "trim-storm" in cache,
     "5b no gc/trim calls in the new paths (the trim-storm law named)")
need("frags[jx] = null;   // the beta87 fragment-release law" in FE,
     "5c the precompile's merge rides the fragment release too")
need('"bolt-filters-prewarm"' in FE,
     "5d the precompile threads are named + daemon")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("instant_load_probe_beta88: GREEN (the shrink + the instant swap + the YT guard + the bounds)")
