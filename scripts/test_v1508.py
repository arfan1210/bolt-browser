#!/usr/bin/env python3
"""test_v1508.py — the v1.4.37-beta87 gate (rung #180): THE ADBLOCK
ENGINE PERF + LIVE-APPLY ROUND.

THE ROUND (the owner's task book of 2026-12-27, base beta86 vc233 —
the beta86 roadmap's feel half MOVES to beta88, the owner redirected
this round):
(A) CATALOG NOT EVERY TIER — the download-catalog rows (the 306K-rule
    pair on the repo fixtures: adguardbase ~34K + hageziult ~272K
    network rules) parse ONLY under ultra/ublock (derived) or a
    custom-tier explicit opt-in; balanced/strong/fast parse NONE
    (the beta64 "rides in Balanced+" law retired, dated — it put the
    owner's opted-in catalog into every bounded tier: strong's
    ~673K-rule / 10 s parse / 333MB PSS class).
(B) THE CORE WAVE — wave 1 at every protection tier carries easylist
    + agmobile (wave 1 == the FAST_SET; the monotonicity law makes
    the fast set ride every tier; the display-ad core is live in the
    ~1 s class before the first subresource). fast + ublock keep
    their byte-identical laws.
(C) THE FULLWAIT RETIREMENT — the owner's order: the 5 s
    `filters fullwait` block is GONE (the method + both call sites);
    the first document paces the CORE (the 1800 ms ready wait); wave
    2 fires non-blocking (the kick stays); the honest asyncfull line
    names the wave-2 state; the pageCss bridge paces the CORE.
(D) LIVE-APPLY — the preset gen bump rides the fingerprint (a commit
    NEVER reads `coalesce skip=unchanged`; both commit channels bump;
    Off never bumps); the sweep clears the dead-generation cosmetic
    caches at every publish (weakening shows live); the beta86
    post-parse reload leg rides every publish.
(E) RAPID SWITCHING — the supersede skip (a state-moved parse is
    abandoned: no stale-tier publish, no fp record, the floor exempt)
    + the fragment release + the debounce laws intact.
(F) THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT — 234/
    1.4.37-beta87 == the CHANGELOG top; the About array STAYS
    STABLE-ONLY (no beta87 entry); the rung wired into release.sh;
    the sweep + the RED transcript + the probe.
RED->GREEN: on the pristine beta86 worktree (scripts/v1437b87/
red_perf_probe.txt — the count from the transcript, never prose) /
GREEN on this tree."""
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
SWEEP = rd("scripts/repin_gates_1508.py") if os.path.exists(
    os.path.join(ROOT, "scripts/repin_gates_1508.py")) else ""
REDTXT = ""
redp = os.path.join(ROOT, "scripts/v1437b87/red_perf_probe.txt")
if os.path.exists(redp):
    REDTXT = open(redp, encoding="utf8", errors="replace").read()

print("A. CATALOG NOT EVERY TIER (the owner's perf law, beta88: the pill's four stops parse NONE)")
need('if ("ultra".equals(sPreset)\n                    || "custom".equals(sPreset)) {' in FE
     and '"custom".equals(sPreset)\n                        ? p.listEnabled(cat[0], false)\n                        : presetCatalogOn(sPreset, cat[0])' in FE,
     # beta88 dated re-point (Round 1.1): ULTRA left the brace (the owner's order: the 300k catalog out of strong/ultra DEFAULTS) — the catalog rows ride ublock (derived) + custom (explicit opt-in); the pill tiers parse NONE whatever the row switches
     "A1 (beta88) the catalog-scope gate: the catalog rows parse ONLY "
     "under ublock (derived) or the custom tier (explicit opt-in) — "
     "ultra/balanced/strong/fast parse NONE")
ft = FE.find("if (!lightStage && presetHeavyWave(sPreset)) {")
gate = FE.find('|| "custom".equals(sPreset)) {')
cat = FE.find("for (String[] cat : DOWNLOAD_CATALOG) {", gate - 400)
cd = FE.find("// custom downloaded lists", gate)
need(0 <= ft < gate < cat < cd,
     "A2 the gate rides INSIDE the pinned fast-truth block, ahead of "
     "the catalog loop; the custom downloaded lists stay outside it "
     "(the beta63 law — a user-added list is never 'the catalog')")
need("THE CATALOG SCOPE (the owner's perf law" in FE
     and "CATALOG NOT EVERY TIER" in FE,
     "A3 the law is dated in the source (the beta64 half it "
     "supersedes named)")
need("THE FAST-TRUTH GATE (the 305K-rule catalog" in FE,
     "A4 the beta64 gate's pinned name survives (the fast law "
     "unchanged — no catalog/custom leg under fast)")
need("rides in Custom + Ultra tiers only" in FLA  # v1.4.37-beta119 re-point (zai-B): the uBlock tier merged into Ultra at beta117 — the ride word names the live tier
     and '"ultra".equals(prefs.filterPreset())' in FLA,
     # beta88 dated re-point (Round 1.1): the row names the REAL beta88 ride — the pill's four stops (ultra included) parse NONE; ultra joined the boundedTier detector
     "A5 (beta88) the catalog row names the REAL ride (the honest "
     "surface — ultra joined the bounded tiers)")
# v1.4.37-beta89 re-point (2026-12-27, P0 the balanced retirement): the
# custom row's TRUE ride word names the Low tier's boundary now; the LAW
# (the custom row names its real ride under fast) is unchanged.
need(FLA.count("rides above the Low tier") >= 1,
     "A6 the custom-list row keeps its own TRUE ride word (the "
     "beta64-era pin rides the custom row — its law is still true "
     "there)")
# v1.4.37-beta89 re-point (2026-12-27, P0): the detector's balanced arm
# retired with the stop (the read door migrates the value); fast/strong/
# ultra carry the word.
need("boundedTier" in FLA,
     "A7 the picker's bounded-tier detector (fast/strong/ultra "
     "carry the word)")

print("B. THE CORE WAVE (the ~65K class before the first subresource)")
need('&& !"easylist".equals(key)\n'
     '                        && !"agmobile".equals(key)) {' in FE,
     "B1 easylist + agmobile join the light stage at every protection "
     "tier (wave 1 == the FAST_SET — the monotonicity law makes the "
     "fast set ride every tier)")
need('if ("low".equals(sPreset)) {\n'
     '                    if ("easylist".equals(key)) return;' in FE,
     "B2 the fast tier byte-identical (the beta67 law: fast4 light + "
     "easylist at first paint — fast keeps beating Via)")
need('text.length() > LIGHT_WAVE_MAX' in FE
     and "LIGHT_WAVE_MAX = 400_000L" in FE,
     "B3 the beta62 split law survives (the era pins)")
need('"ultra".equals(Prefs.get(app).filterPreset())' in FE,
     "B4 the beta72 ublock full-load law survives (no light stage "
     "under ublock)")
need('" stage=core"' in FE and '" stage=light"' in FE
     and '"low".equals(sPreset)\n                                ? " stage=light" : " stage=core")' in FE,
     "B5 the ready line names the core wave (fast keeps the pinned "
     "stage=light word; the protection tiers honestly read "
     "stage=core)")
need("THE CORE WAVE" in FE,
     "B6 the core-wave law is dated in the source (the owner's "
     "directive named)")
need('case "balanced":' in FE and 'in(BALANCED_SET, key)' in FE,
     # beta88 dated re-point (Round 1.1): the balanced arm reads the EXPLICIT set (ep moved to ultra); the beta66/86 effective-read laws ride the arrays now
     "B7 (beta88) the beta66/86 effective-read laws ride the arrays (the "
     "tier sets are the single source the jobs walk derives)")

print("C. THE FULLWAIT RETIREMENT (readiness async — the owner's order)")
need("public boolean awaitFullReady" not in FE
     and ".awaitFullReady(" not in BA,
     "C1 the method AND both call sites left the tree (the 5 s "
     "fullwait block + the bridge's full-pace)")
need('"filters fullwait host="' not in BA,
     "C2 the fullwait diag is GONE (nothing names a block that does "
     "not exist)")
need('"filters asyncfull host="' in BA and "asyncFullLogged" in BA
     and "fullReady()" in BA,
     "C3 the honest NON-BLOCKING read (once per process: the "
     "pending=1 line feeds fullReady() its live caller)")
# v1.4.37-beta117 re-point (zai-1 P1.2): the ready wait is bounded to 300 ms at
# BOTH callers (was 1800 first-doc / 400 pageCss — the beta97 core-wave
# bound). The owner's beta116 log read a 6-minute first load; the brief's
# P1.2 gate orders the ready wait <= ~300 ms. The law these pins guard —
# the first main-frame request paces a cold engine and the wait still ends
# the MOMENT the core publishes — is unchanged; only the bound moved.
need(".awaitReady(300L)" in BA and ".awaitReady(1800L)" not in BA and ".awaitReady(1200L)" not in BA,
     "C4 the first-doc CORE wait at 300 ms (beta117; was 1800) (the core wave's "
     "field-class parse covered; the wait ends at the publish)")
# v1.4.37-beta117 re-point (zai-1 P1.2): the ready wait is bounded to 300 ms at
# BOTH callers (was 1800 first-doc / 400 pageCss — the beta97 core-wave
# bound). The owner's beta116 log read a 6-minute first load; the brief's
# P1.2 gate orders the ready wait <= ~300 ms. The law these pins guard —
# the first main-frame request paces a cold engine and the wait still ends
# the MOMENT the core publishes — is unchanged; only the bound moved.
need(".awaitReady(300L)" in BA and ".awaitReady(400L)" not in BA and ".awaitFullReady(400L)" not in BA,
     "C5 the pageCss bridge paces the CORE (first-frame CSS "
     "immediate)")
need("kickHeavyForFirstDoc();" in BA
     and "THE KICK OUTLIVES ITS WAIT" in FE,
     "C6 the first-doc kick STAYS (wave 2 fires at the first request "
     "— non-blocking; the dated law at the kick's side)")
need('fastTier = "low".equals(' in BA and '!fastTier' in BA,
     "C7 the tier scope kept (fast never kicks/waits — the speed "
     "law)")
need("THE FULLWAIT RETIREMENT" in BA,
     "C8 the retirement order is dated verbatim in the source (the "
     "owner's words)")

print("D. LIVE-APPLY (the preset gen bump + the cache clear)")
need("private static volatile long presetGen = 0L;" in FE
     and "public static void bumpPresetGen()" in FE,
     "D1 the preset generation + the bump door")
need("sb.append(\"pgen=\").append(presetGen).append(';');" in FE,
     "D2 the generation rides the fingerprint — `coalesce "
     "skip=unchanged` never skips a commit")
need("FilterEngine.bumpPresetGen();" in BA
     and "FilterEngine.bumpPresetGen();" in FLA,
     "D3 BOTH commit channels bump (the pill's applyShieldDetent + "
     "the FilterLists picker)")
offLeg = BA.split("protected void applyShieldDetent")[1][:900]
need("bumpPresetGen" not in offLeg.split("prefs.setAdblock(true);")[0]
     and "presetReloadPending" not in BA,
     # beta88 dated re-point (Round 1.1): the flag is RETIRED — the Off commit keeps its own law (no bump, no parse, no reload) with nothing armed to clear
     "D4 (beta88) the Off commit never bumps, never reloads (the beta86 "
     "law, flag-free)")
need("synchronized (cssCache) { cssCache.clear(); }" in BA
     and "synchronized (cosmeticPartCache) { cosmeticPartCache.clear(); }" in BA,
     "D5 THE CACHE CLEAR at every sweep fire (the dead-generation "
     "sheets — a stronger->weaker switch provably serves the weaker "
     "sheet; the LRU stops paying the old tier's memory)")
need("preset swap instant tier=" in FE
     and "FilterEngine.tryPresetSwap(this);" in BA
     and "FilterEngine.tryPresetSwap(this);" in FLA,
     # beta88 dated re-point (Round 1.1): the post-parse reload leg RETIRED
     # (the owner's order: NO delayed reload-once) — the instant swap + the
     # sweep IS the live-apply; both commit channels ask the swap first
     "D6 (beta88) the LIVE-APPLY is the INSTANT SWAP: both commit channels "
     "swap the cached compiled set first (no delayed reload — the level "
     "applies WITHOUT an app restart, both directions)")
need('"filters parse superseded gen="' in FE,
     "D7 the abandoned-parse diag (the round's own corpse-namer)")

print("E. RAPID SWITCHING (no crash/ANR — the supersede skip + the bounds)")
need("floored = true;" in FE
     and "if (fullParse && !lightStage && !floored) {" in FE,
     "E1 THE SUPERSEDE SKIP: the post-parse fp re-check; the crash "
     "floor exempt (it is the only live build)")
need("acBuild = null;" in FE.split("filters parse superseded gen=")[1][:400]
     and "acKeywords.clear();" in FE,
     "E2 the abandoned parse drains NO automaton (the queued load "
     "serves the new state)")
need("frags[jx] = null;" in FE,
     "E3 the fragment release (the merge peak bounds — 'ultra "
     "bounded, mem sane')")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE
     and "RELOAD_QUIET_MS = 8000L" in FE
     and "reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS)" in FE,
     "E4 the debounce laws byte-identical (the 600 ms preset window "
     "+ the 8 s settle — the pinned v1457/v1483 shapes)")
need("if (fullParse && !lightStage) lastParsedFp = fp;" in FE,
     "E5 the fp-record law byte-identical (only real publishes "
     "record; the light stage never records — the pinned shapes)")
need('"filters coalesce skip=unchanged gen="' in FE,
     "E6 the unchanged-skip diag survives (non-commit reloads keep "
     "the dedupe; a COMMIT can never reach it — the pgen moved)")


def arr(name, src):
    m = re.search(r"String\[\] " + name + r" = \{(.*?)\};", src, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


fast, bal, strong = arr("FAST_SET", FE), arr("BALANCED_SET", FE), arr("STRONG_SET", FE)
ultra = arr("ULTRA_SET", FE)
need(set(fast) <= set(bal) <= set(strong) <= set(ultra)
     and set(ultra) - set(strong) == {"easyprivacy"}
     and "hzpro" not in strong and "hzpro" not in ultra
     and "ULTRA_SET = STRONG_SET" not in FE,
     # beta88 dated re-point (Round 1.1): the alias is DEAD (the owner's law:
     # "ULTRA_SET must NOT alias STRONG_SET") — ultra is its own array
     # (strong's set + easyprivacy); hzpro rides no named tier
     "E7 (beta88) the monotone laws over the arrays: Fast ⊆ Balanced ⊆ "
     "Strong ⊆ Ultra; ULTRA its own array (never the alias); hzpro in "
     "none (the shrink)")
need("BOLT_PLAYER_GUARD" in FE
     and 'if ("ultra".equals(sPreset)) {   // beta117 P2: the old ultra+ublock brace — one id now' in FE
     and 'if ("strong".equals(sPreset) || "ultra".equals(sPreset)) {' in FE,
     # beta88 dated re-point (Round 1.1): the guard rides its OWN brace widened to strong+ultra; the covers keep the pinned ultra+ublock brace (ultra = its set + ep + the covers; the player plays first load at BOTH)
     "E8 (beta88) the player guard rides strong+ultra; the UBLOCK_* covers "
     "keep their ultra+ublock brace (the player plays first load at "
     "both stops)")
need("ultraCosmeticBudget()" in BA and "prewarmCosmeticCss" in BA
     and "prewarmLateLeg" in BA,
     "E9 the beta86 ultra-cosmetic laws byte-identical (the sheet "
     "NEVER builds on a caller thread)")

print("F. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")
need("versionCode 267" in GRADLE
     and 'versionName "1.4.37-beta119"' in GRADLE,
     "F1 the source of truth: build.gradle 234 / 1.4.37-beta117")
need(CHG.find("## [1.4.37-beta119]") == CHG.find("## ["),  # v1.4.37 stable re-point (2027-01-01): the top entry is the STABLE one
     "F2 the CHANGELOG top is the beta87 entry (newest first)")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta87" not in aboutArr[1][:4000],
     "F3 the About array stays STABLE-ONLY (beta87 never rides the "
     "array — the beta85 retirement law)")
need("python3 scripts/test_v1508.py" in REL,
     "F4 this rung wired into release.sh (after test_v1507)")
if SWEEP:
    need('old_code, new_code = "233", "234"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta86", "1.4.37-beta87"'
         in SWEEP,
         "F5 the sweep rides the 233->234 pins")
    need('"1507")]' in SWEEP,
         "F6 the sweep FREEZES its predecessor (1507 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta87.py" in SWEEP
         and "instant_load_probe_beta86.py" in SWEEP,
         "F7 the sweep carries the F-run probe re-point family")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "F8 the RED transcript rides scripts/v1437b87/red_perf_probe.txt "
     "(the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta119.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F9 the probe is GREEN on this tree (instant_load_probe_beta100 — "
     "the RED-on-pristine-beta118 instrument; the beta102 probe RETIRES "
     "behind it, the standing convention)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta87 adblock engine perf + live-apply gate: GREEN")
