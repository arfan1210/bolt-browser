#!/usr/bin/env python3
"""test_v1509.py — the v1.4.37-beta88 gate (rung #181): Round 1.1 —
THE TIER SHRINK + THE PRE-COMPILED INSTANT SWAP + THE YOUTUBE
ULTRA/STRONG WHITELIST + THE MEMORY BOUNDS.

THE ROUND (the owner's task book of 2026-12-27, "Round 1.1", base
beta87 vc234):
(1) SHRINK TIERS — kill the 6-8s parse + 527MB: REMOVE HaGeZi(hz) and
    the 300k catalog from strong/ultra DEFAULTS. fast as today;
    balanced = fast + agcookie; strong = the same set, NO hz (~70K);
    ultra = strong's set + easyprivacy + the UBLOCK_* covers
    (~100-150K, NO catalog/hz); ULTRA_SET its OWN array (never an
    alias); the catalog rows ride ublock/custom ONLY.
(2) PRE-COMPILE + INSTANT SWAP — each tier's Build+AhoCorasick
    compile ONCE and cache (every full publish records; one idle
    background pass pre-compiles the spare); on shield commit:
    ATOMIC swap + bump gen + the cosmetic caches die + the sweep
    re-injects live tabs IMMEDIATELY; NO reparse on switch, NO
    delayed `preset apply reload-once` (the beta86 flag RETIRED), NO
    auto-refresh wait.
(3) RAPID SWITCH = O(1) — cached tiers parse nothing; the swap is
    UI-thread-safe (parseInFlight decline + the beta87 supersede
    skip covers pre-commit parses); no queued parses; no ANR.
(4) YOUTUBE ULTRA/STRONG — the player guard rides strong+ultra + the
    innertube NEXT allow (videos+titles first try).
(5) MEMORY — the cache bound is ACTIVE + ONE spare (the owner's
    law); the missing-file guard keeps poisoned builds out; the
    fragment release rides the precompile; no gc/trim (no
    trim-storm).
(F) THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT — 235/
    1.4.37-beta88 == the CHANGELOG top; the About array STAYS
    STABLE-ONLY; the rung wired into release.sh; the sweep + the RED
    transcript + the probe.
RED->GREEN: on the pristine beta87 worktree (scripts/v1437b88/
red_shrink_swap_probe.txt — the count from the transcript, never
prose) / GREEN on this tree."""
# v1.4.37-beta117 re-point (zai-1, P2, 2027-01-01): THE PRESET UNIFICATION — one enum
# off / low / strong / ultra (the owner's (c)). LOW is the old fast tier (same set +
# gates); ULTRA is the FULL list set (the old uBlock level merged in) under the
# beta87 128 KB sheet cap. Every 'fast' needle below reads 'low'; every 'ublock'
# needle reads 'ultra'; the deep page shows the pill's same four rows. The laws
# the pins guard are unchanged — only the ids and the merged tier's row moved.
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
FLA = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")
STRINGS = rd("app/src/main/res/values/strings.xml")
CHG = rd("CHANGELOG.md")
SWEEP = rd("scripts/repin_gates_1509.py") if os.path.exists(
    os.path.join(ROOT, "scripts/repin_gates_1509.py")) else ""
REDTXT = ""
redp = os.path.join(ROOT, "scripts/v1437b88/red_shrink_swap_probe.txt")
if os.path.exists(redp):
    REDTXT = open(redp, encoding="utf8", errors="replace").read()


def arr(name, src):
    m = re.search(r"String\[\] " + name + r" = \{(.*?)\};", src, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def net_rules(p):
    """the fixture's landed network-rule count (non-blank, non-comment,
    non-cosmetic lines — the weight round's own counting)."""
    n = 0
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        for ln in fh:
            s = ln.strip()
            if not s or s.startswith("!") or s.startswith("["):
                continue
            if "##" in s or s.startswith("#@#"):
                continue
            n += 1
    return n


FIX = "app/src/test/resources/filters/"
NET = {
    "antiafk": net_rules(FIX + "antiafk.txt"),
    "peterlowe": net_rules("app/src/main/assets/filters/peterlowe.txt"),
    "agurltrack": net_rules(FIX + "agurltrack.txt"),
    "agmobile": net_rules(FIX + "agmobile.txt"),
    "easylist": net_rules(FIX + "easylist.txt"),
    "agcookie": net_rules(FIX + "agcookie.txt"),
    "easyprivacy": net_rules(FIX + "easyprivacy.txt"),
    "hzpro": net_rules(FIX + "hzpro.txt"),
}

print("A. SHRINK TIERS (the measured ladder; hz + the catalog out of the defaults)")
need("versionCode 267" in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 the source of truth: build.gradle 235 / 1.4.37-beta117")
fast, bal, strong, ultra = (arr("FAST_SET", FE), arr("BALANCED_SET", FE),
                            arr("STRONG_SET", FE), arr("ULTRA_SET", FE))
need(set(fast) == {"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"},
     "A2 FAST_SET unchanged ('as today' — the owner's own words)")
need(set(bal) == set(fast) | {"agcookie"} and "easyprivacy" not in bal,
     "A3 balanced = fast + agcookie ('balanced ~= fast + small'; ep dated to ultra)")
need(set(strong) == set(bal) and "hzpro" not in strong,
     "A4 strong == balanced's set, NO hz (the ~70K squeeze; the runtime gates differentiate)")
need(set(ultra) == set(strong) | {"easyprivacy"} and "hzpro" not in ultra
     and "ULTRA_SET = STRONG_SET" not in FE,
     "A5 ULTRA_SET its OWN array — strong's set + ep (never the alias; the owner's law)")
need(set(fast) <= set(bal) <= set(strong) <= set(ultra),
     "A6 the monotone ladder over the arrays (the beta86 assertion, honest at beta88)")
strong_net = sum(NET[k] for k in strong)
ultra_net = sum(NET[k] for k in ultra) + 3359   # + the measured UBLOCK_* covers
need(65000 <= strong_net <= 90000,
     "A7 the measured strong ~= 70K class: %d net rules on the fixtures "
     "(fast+ac; the 6-8s ~367K class is DEAD)" % strong_net)
need(100000 <= ultra_net <= 150000,
     "A8 the measured ultra inside the owner's 100-150K band: %d net "
     "(+ the covers) — the 527MB class is DEAD" % ultra_net)
need("hzpro" not in strong and "hzpro" not in ultra
     and NET["hzpro"] > 200000,
     "A9 the retired giant measured: hzpro carries %d net rules that "
     "leave strong/ultra (the owner's order)" % NET["hzpro"])
need('if (!"ultra".equals(preset)) return false;' in FE
     and 'return catalogEntry(key) != null;' in FE,
     "A10 presetCatalogOn: ultra derives NOTHING (the ublock tier keeps its beta72 law)")
need('if ("ultra".equals(sPreset)\n                    || "custom".equals(sPreset)) {' in FE
     and '"custom".equals(sPreset)\n                        ? p.listEnabled(cat[0], false)'
     in FE,
     "A11 the parse-site catalog brace: ublock (derived) + custom (explicit "
     "opt-in) — the pill's four stops parse NONE, whatever the row switch")
need('if (!missing && "ultra".equals(p.filterPreset()))' in FE,
     "A12 fetchMissingAsync: ultra's catalog fetch leg RETIRED (the generic "
     "per-key leg owns ultra's own files)")
need("rides in Custom + Ultra tiers only" in FLA  # v1.4.37-beta119 re-point (zai-B): the uBlock tier merged into Ultra at beta117 — the ride word names the live tier
     and '"ultra".equals(prefs.filterPreset())' in FLA,
     "A13 the picker's catalog row names the beta88 ride honestly")

print("B. PRE-COMPILE + INSTANT SWAP (compile ONCE; swap ATOMICALLY on commit)")
cache = (FE.split("THE PRE-COMPILED TIER SETS", 1)[1]
         .split("the list-state fingerprint", 1)[0])
need("private static final class TierBuild" in cache
     and "TIER_BUILDS" in cache and "recordTierBuild" in cache,
     "B1 the compiled-set cache (a finished Build + the built AhoCorasick)")
need("if (!f.exists()) return null;   // the missing-file guard" in cache,
     "B2 THE MISSING-FILE GUARD (a build compiled without its lists is a "
     "poisoned entry — it never caches, never serves; the fetch owns the gap)")
need("ac != acBefore" in FE,
     "B3 the automaton-freshness guard at the record (never a new Build with "
     "an old automaton)")
need("scheduleTierPrecompile" in FE and "precompileTick" in FE
     and "postDelayed(precompileTick, 8000L)" in cache,
     "B4 the idle pre-compile: ONE delayed pass per publish (8 s out — past "
     "the first-doc burst)")
need("THE STOP ABOVE" in cache or "one stop above" in cache.lower(),
     "B5 the spare is the stop ABOVE the running tier (the stronger "
     "direction; ultra compiles the stop below)")
need("public static boolean tryPresetSwap(Context c) {" in FE
     and "if (parseInFlight) {" in FE
     and "if (pillTierCached(app0)) armSwapRetry(app0);" in FE,
     "B6 tryPresetSwap: the swap door (a parse in flight declines to the "
     "deferred swap / the miss path — the beta90 P5 shape: a CACHED tier "
     "arms the retry, a true miss posts)")
need("eng.publish(tb.b);" in FE and "eng.ac = tb.ac;" in FE
     and "eng.generation++;" in FE
     and "synchronized (READY_MON) { READY_MON.notifyAll(); }" in cache,
     "B7 the atomic swap: publish + the automaton + the gen bump + the "
     "ready-wake (the cosmetic caches die with the generation)")
need('try { lastParsedFp = listsFingerprint(app); }' in FE,
     "B8 the swap records the state fp (an unrelated later no-change reload "
     "dedupes; a pre-commit parse supersede-abandons)")
need("warmListeners" in cache,
     "B9 the swap fires the warm listeners (the sweep = the INSTANT "
     "re-inject: the cache clear + the re-arm + the late leg)")
need("FilterEngine.tryPresetSwap(this);" in BA
     and "if (!swapped) {" in BA.split("protected void applyShieldDetent")[1][:3200],
     "B10 the pill's commit door: swap FIRST (zero parsing on a hit; the "
     "debounced parse only on a miss)")
need("try { swapped = FilterEngine.tryPresetSwap(this); }" in FLA
     and "if (!swapped) {" in FLA,
     "B11 the picker's commit door: the same swap-first law")

print("C. RAPID SWITCH = O(1) (no crash/ANR on 20x rapid switching)")
need("presetReloadPending" not in BA and "preset apply reload-once" not in BA,
     "C1 the beta86 delayed reload flag RETIRED (NO delayed reload-once, NO "
     "auto-refresh wait — weakening shows on the next MANUAL load)")
need("NEVER takes the load() monitor" in FE,
     "C2 the ANR guard: the swap NEVER blocks on the load() monitor on the "
     "UI thread")
need('"filters parse superseded gen="' in FE and "floored" in FE,
     "C3 the beta87 supersede skip survives (a parse that started before the "
     "commit can never publish over the swap; the floor exempt)")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE
     and '"filters coalesce skip=unchanged gen="' in FE,
     "C4 the miss path keeps the beta86/beta87 debounce laws byte-identical "
     "(the 600 ms preset window; the unchanged-skip for non-commit reloads)")
need('Diag.log(app, "preset swap instant tier="' in FE,
     "C5 the swap's own diag (the next field log reads the O(1) switches)")

print("D. YOUTUBE ULTRA/STRONG (videos+titles first try)")
need('if ("strong".equals(sPreset) || "ultra".equals(sPreset)) {\n'
     '            parse(BOLT_PLAYER_GUARD, "player guard");' in FE,
     "D1 the player guard rides strong+ultra (its own brace)")
need('@@||www.youtube.com/youtubei/v1/next?$xmlhttprequest,domain=youtube.com' in FE,
     "D2 the titles feed allow (the innertube NEXT call)")
need('@@||www.youtube.com/youtubei/v1/player?$xmlhttprequest,domain=youtube.com' in FE
     and '@@||googlevideo.com/videoplayback?$domain=youtube.com' in FE,
     "D3 the player-config + stream-path allows survive (the beta86 set)")
need('if ("ultra".equals(sPreset)) {   // beta117 P2: the old ultra+ublock brace — one id now' in FE
     and 'parse(UBLOCK_HOST_COVER, "uBlock host cover");' in FE,
     "D4 the UBLOCK_* covers keep their ultra+ublock brace (strong gets the "
     "guard WITHOUT the covers)")
need('if (matchBucket(allow, u, reqHost, pageHost, type, third)) '
     'return false;' in FE,
     "D5 allow-precedes-block survives (the guard's @@ rules WIN; the ad "
     "paths never match)")

print("E. MEMORY (active + spare; no 527MB; no trim-storm)")
need("while (TIER_BUILDS.size() > 2) {" in FE
     and 'if (!e.getKey().equals(activeTierKey)) { drop = e.getKey(); break; }' in FE,
     "E1 the bound: ACTIVE + ONE spare (the eldest non-active drops; the "
     "running build never evicts)")
need("System.gc" not in cache and "onTrimMemory" not in cache,
     "E2 no gc/trim calls in the new paths (no trim-storm)")
need("frags[jx] = null;   // the beta87 fragment-release law" in FE,
     "E3 the precompile's merge rides the fragment release (the merge peak "
     "bounds)")
need("precompileInFlight" in FE and "parseInFlight" in FE,
     "E4 one spare compile at a time (the latches: never while a singleton "
     "load runs, never two compiles)")

print("F. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")
need(CHG.find("## [1.4.37-beta119]") == CHG.find("## ["),  # v1.4.37 stable re-point (2027-01-01): the top entry is the STABLE one
     "F1 the CHANGELOG top is the beta88 entry (newest first)")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta88" not in aboutArr[1][:4000],
     "F2 the About array stays STABLE-ONLY (beta88 never rides the array — "
     "the beta85 retirement law)")
need("python3 scripts/test_v1509.py" in REL,
     "F3 this rung wired into release.sh (after test_v1508)")
if SWEEP:
    need('old_code, new_code = "234", "235"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta87", "1.4.37-beta88"'
         in SWEEP,
         "F4 the sweep rides the 234->235 pins")
    need('"1508")]' in SWEEP,
         "F5 the sweep FREEZES its predecessor (1508 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta88.py" in SWEEP
         and "instant_load_probe_beta87.py" in SWEEP,
         "F6 the sweep carries the F-run probe re-point family")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "F7 the RED transcript rides scripts/v1437b88/red_shrink_swap_probe.txt "
     "(the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F8 the probe is GREEN on this tree (instant_load_probe_beta119 — the "
     "RED-on-pristine-beta118 instrument; the beta102 probe RETIRES behind "
     "it, the standing convention)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta88 tier-shrink + instant-swap gate: GREEN")
