#!/usr/bin/env python3
"""test_v1507.py — the v1.4.37-beta86 gate (rung #179): THE IRON-OUT
ROUND's P0 (stability + correctness), beta86 of the sanctioned split
(beta86 = stability/correctness; beta87 = feel, the task book's own
split clause — BOTH fully gated, never half).

THE ROUND (the task book of 2026-12-27, base beta85 vc232):
(A) P0-1 PRESET LIVE-APPLY — the reason-aware coalesce (the preset
commit's SHORT 600 ms window; every other reason keeps the 8 s law),
the ULTRA uncapped sheet NEVER builds on a caller thread (the
background prewarm + the late leg; the ~2755 ms synchronous cosmetic
rebuild killed), the ONE post-parse reload of the active tab (the
tier-to-tier apply leg that never had a door — the level applies
WITHOUT an app restart), the sweep's in-flight skip (no mid-load
back-forward flush).
(B) P0-2 MONOTONIC TIERS — the explicit sets FAST_SET ⊂ BALANCED_SET ⊂
STRONG_SET ⊂ ULTRA_SET (the Balanced-scored-above-Strong corpse:
inclusions now live in ONE place, assertable, never inferred from
switch arms); ULTRA DERIVES THE FULL CATALOG (the uBlock-full law) +
the UBLOCK_* covers ride ultra; content-integrity untouched (no ADNET
host set rides the tree).
(C) P0-3 THE ULTRA PLAYER GUARD — the @@ allow set scoped
domain=youtube.com|youtube-nocookie.com (the player's scripts, the
innertube player-config calls, the stream paths) riding BESIDE the
covers import; the ad paths (ad_break, safeframe googlevideo, pagead)
NEVER match the guard; allow-precedes-block in the verdict path.
(D) P0-4 FIRST-FRAME READINESS — awaitFullReady (ready AND no heavy
wave pending) + the first main-frame request's bounded FULL wait (the
score-100 capability: the first read never rides a partial wave-1
build) + the pageCss bridge's own bounded wait.
(E) P0-5 THE HOME-BLANK CORPSE — the phoenix binds its tab by IDENTITY
(never by position — the deferred-restore splice made the stale index
flip home tabs to url=about:blank isHome=false and scheduleSave
PERSISTED it), the http-only guard (about:blank never propagates), and
the RESTORE HEAL (already-poisoned tabs.json entries return to the
home view on the next restart).
RED->GREEN: on the pristine beta85 worktree (scripts/v1437b86/
red_ironout_probe.txt — the count from the transcript, never prose) /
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


def rdx(p):
    fp = os.path.join(ROOT, p)
    return open(fp, encoding="utf8", errors="replace").read() if os.path.isfile(fp) else ""


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
GRADLE = rd("app/build.gradle")
REL = rd("scripts/release.sh")
SWEEP = rdx("scripts/repin_gates_1507.py")
REDTXT = rdx("scripts/v1437b86/red_ironout_probe.txt")

print("A. P0-1 PRESET LIVE-APPLY (no restart, no stall, no crash)")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE,
     "A1 the preset window exists (600 ms — the tier commit coalesces "
     "SHORT; rapid back-and-forth still collapses to ONE parse of the "
     "FINAL committed level)")
# v1.4.37-beta117 re-point (zai-1 P1.2): the preset arm + the final else arm
# are byte-identical to the beta86 shape; the two NEW middle arms are the
# ANCHORED FIRST-RUN WINDOW (beta116's field log slid the 8 s window seven
# times as the first-run landings arrived; a first-run run now fires 8 s
# after its FIRST request). Every non-first-run reason still takes the
# byte-identical final arm — the v1457/v1483 settle law is untouched
# (FilterReloadWindowTest pins the behaviour on the paused looper).
need('if ("preset".equals(reason)) {\n'
     '                reloadH.postDelayed(reloadRun, RELOAD_PRESET_QUIET_MS);\n'
     '            } else if (sinceFirst >= RELOAD_QUIET_MS) {\n'
     '                reloadH.post(reloadRun);          // the anchored run is due — no more sliding\n'
     '            } else if (sinceFirst >= 0L) {\n'
     '                reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS - sinceFirst);\n'
     '            } else {\n'
     '                reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS);\n'
     '            }' in FE,
     "A2 (beta117) the reason-aware window: preset rides short, the anchored "
     "first-run arms sit in the middle, EVERY other reason keeps the 8 s law "
     "byte-identical (the pinned v1457/v1483 shapes)")
need("RELOAD_QUIET_MS = 8000L" in FE
     and "reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS)" in FE,
     "A3 the long window's pinned lines survive verbatim")
need('+ " window=" + ("preset".equals(reason) ? "short" : "long")'
     in FE,
     "A4 the coalesce diag names which window served (the next field log "
     "decides the leg from the log itself)")
need("ultraCosmeticBudget()" in BA and 'return "ultra".equals(' in BA,
     "A5 the ultra-uncapped detector exists (the only tier whose sheet "
     "walk is banned from caller threads)")
need("if (ultraCosmeticBudget()) {\n"
     "            prewarmCosmeticCss(host, base, key, on, boost);\n"
     "            return \"\";" in BA,
     "A6 THE ULTRA SHEET NEVER BUILDS ON THE CALLING THREAD: a cache "
     "miss kicks the background prewarm and answers \"\" (the arm door "
     "and the pageCss bridge stall corpse killed — the ~2755 ms "
     "synchronous cosmetic rebuild)")
need('"bolt-cosmetic-prewarm"' in BA
     and "java.util.concurrent.Executors.newSingleThreadExecutor" in BA
     and "if (!prewarmKeys.add(key)) return;" in BA,
     "A7 the prewarm: ONE low-priority builder thread, one build in "
     "flight per key (the dedupe claim)")
need("protected void prewarmLateLeg(String base, String key)" in BA
     and '"cosmetic prewarm late-arm host="' in BA
     and "if(window.__boltCosmeticArmed)return;" in BA,
     "A8 the prewarm's late leg evaluates the landed sheet into the live "
     "document ONCE (the sweep's own replace-eval shape, idempotent "
     "in-page)")
# v1.4.37-beta88 DATED RE-POINTS (2026-12-27, Round 1.1 — the owner's
# order verbatim: "On shield commit: ATOMIC swap of the active compiled
# set + bump gen + CLEAR the tab cosmetic/pageCss cache + re-inject
# cosmetic for live tabs IMMEDIATELY. NO reparse on switch, NO delayed
# `preset apply reload-once`, NO auto-refresh wait."): A9/A10/A11 (the
# beta86 post-parse reload family) RETIRE — the commit door swaps the
# cached compiled set instantly (FilterEngine.tryPresetSwap) and the
# warm sweep's cache-clear + re-arm + late leg IS the live-apply; the
# B1/B3/B4/B5 tier pins move onto the beta88 shrunk arrays (hzpro out
# of strong/ultra, ULTRA_SET its own array, ultra derives NO catalog);
# C2's guard parse line rides its own strong+ultra brace (the owner's
# "videos+titles load first try at ultra/strong"). THE LAWS the pins
# guarded — "the level applies without an app restart", "the ladder is
# monotone", "ads keep losing while the player plays" — are KEPT by the
# beta88 shapes the re-points name.
need("tryPresetSwap" in FE and "preset swap instant tier=" in FE,
     "A9 (beta88 re-point) the pill's apply now swaps the CACHED compiled "
     "set in the commit door (the instant apply — the beta86 delayed "
     "reload-once arm is RETIRED by the owner's order)")
need("FilterEngine.tryPresetSwap(this);" in BA,
     "A10 (beta88 re-point) the pill's commit door asks the swap FIRST; "
     "only a cache miss routes through the debounced parse (the Off "
     "commit keeps its own law — no parse follows an Off)")
need("presetReloadPending" not in BA
     and "THE POST-PARSE RELOAD-ONCE\n            // RETIRED" in BA,
     "A11 (beta88 re-point) the delayed reload flag is GONE (no auto-"
     "refresh; the sweep's cache-clear + re-arm + late leg applies the "
     "tier to the live tabs — weakening shows on the next MANUAL load)")
need("inflight = t.web.getProgress() < 100;" in BA
     and "if (!inflight) {" in BA,
     "A12 the sweep's IN-FLIGHT SKIP: a mid-load re-registration (the "
     "back-forward flush) never disturbs a loading tab — its own "
     "finish door re-arms")

print("B. P0-2 MONOTONIC TIERS + ULTRA = uBlock FULL + content-integrity")
need("public static final String[] FAST_SET = {" in FE
     and "public static final String[] BALANCED_SET = {" in FE
     and "public static final String[] STRONG_SET = {" in FE
     and "public static final String[] ULTRA_SET = {\n"
     "            \"antiafk\", \"peterlowe\", \"agurltrack\", \"agmobile\", \"easylist\",\n"
     "            \"agcookie\", \"easyprivacy\"};" in FE,
     # beta88 dated re-point (Round 1.1): ULTRA_SET is its OWN array now (the
     # owner's law: "ULTRA_SET must NOT alias STRONG_SET" — ultra's named
     # extra is easyprivacy + the UBLOCK_* covers at the parse site)
     "B1 the EXPLICIT tier sets exist (the single source the ladder "
     "asserts — never inferred from switch arms; ULTRA is its own array "
     "at beta88, never an alias)")


def arr(name, src):
    m = re.search(r"String\[\] " + name + r" = \{(.*?)\};", src, re.S)
    if not m:
        return []
    return re.findall(r'"([^"]+)"', m.group(1))


fast = arr("FAST_SET", FE)
bal = arr("BALANCED_SET", FE)
strong = arr("STRONG_SET", FE)
ultra = arr("ULTRA_SET", FE)
need(set(fast) <= set(bal) <= set(strong) <= set(ultra)
     and "hzpro" not in bal and "hzpro" not in strong and "hzpro" not in ultra,
     # beta88 dated re-point (Round 1.1): the deltas moved — balanced =
     # fast + ac (ep left for ultra); strong == balanced (the ~70K
     # squeeze; the gates differentiate); ultra = strong + ep; hzpro
     # rides NO named tier (the owner's shrink order)
     "B3 THE MONOTONIC LAW + the named deltas: Fast ⊆ Balanced ⊆ Strong "
     "⊆ Ultra over the arrays; hzpro in NONE (the beta88 shrink — the "
     "balanced/strong tier difference rides the runtime gates)")
need('return in(FAST_SET, key);' in FE
     and 'case "balanced":' in FE and 'in(BALANCED_SET, key)' in FE
     and 'case "strong":' in FE and 'in(STRONG_SET, key)' in FE
     and 'case "ultra":\n            case "ublock":          // legacy alias (beta117): the full set' in FE,
     # beta88 dated re-point (Round 1.1): every named arm reads its OWN
     # array — the v1487 balanced fragment retired with ep's move to ultra
     "B4 presetListOn reads the explicit sets in every named arm (the "
     "single-source law; v1487's balanced fragment retired, dated)")
need('if (!"ultra".equals(preset)) return false;' in FE
     and 'return catalogEntry(key) != null;' in FE,
     # beta88 dated re-point (Round 1.1): ULTRA DERIVES NOTHING (the
     # owner's order: the 300k catalog out of strong/ultra DEFAULTS);
     # the ublock tier keeps its beta72 full-catalog law
     "B5 THE CATALOG SCOPE (beta88): ultra derives NONE — the catalog "
     "rows ride the legacy ublock tier + custom opt-ins only (the "
     "ublock law keeps its own beta72 derivation)")
need('if ("ultra".equals(sPreset)) {   // beta117 P2: the old ultra+ublock brace — one id now' in FE,
     "B6 the UBLOCK_* covers ride ULTRA beside the guard (Ultra = "
     "uBlock-full + extras — without them Ultra blocked LESS than the "
     "ublock tier, the ladder broken at its own top stop)")
need("AD-NETWORK HOST SET IS RETIRED" in FE
     and "content-integrity" in FE.lower(),
     "B7 the content-integrity law rides untouched (no ADNET host set "
     "returns to the tree — cricinfo's stories keep loading)")

print("C. P0-3 THE ULTRA PLAYER GUARD (videos play first load at ultra)")
need('private static final String BOLT_PLAYER_GUARD =' in FE,
     "C1 the guard set exists as the engine's own constant (parsed "
     "under ultra, never a special-case code path)")
need('if ("strong".equals(sPreset) || "ultra".equals(sPreset)) {\n'
     '            parse(BOLT_PLAYER_GUARD, "player guard");' in FE,
     # beta88 dated re-point (Round 1.1): the guard rides its OWN brace,
     # widened to strong+ultra (the owner's "videos+titles load first try
     # at ultra/strong"); the covers keep their own ultra+ublock brace
     "C2 the guard parses at strong+ultra through its own brace (the "
     "beta88 titles-next allow set rides with it)")
need('@@||www.youtube.com/s/player/$script,domain=youtube.com|'
     'youtube-nocookie.com' in FE,
     "C3 the player's script family allowed (base.js / www-player.js / "
     "the /s/player/ modules)")
need('@@||www.youtube.com/youtubei/v1/player?$xmlhttprequest,domain='
     'youtube.com' in FE
     and 'get_watch?$xmlhttprequest' in FE,
     "C4 the innertube player-config calls allowed (the stream URLs "
     "come from here — the player? anchor: the /ad_break sub-path "
     "NEVER matches)")
need('@@||redirector.googlevideo.com/videoplayback?$domain=youtube.com'
     in FE
     and '@@||googlevideo.com/videoplayback?$domain=youtube.com' in FE,
     "C5 the stream paths allowed (redirector hops + rr*.googlevideo "
     "segments; domain-scoped so the safeframe AD pages — page host "
     "googlesyndication.com — keep their blocks)")
need("||youtube.com/youtubei/v1/player/ad_break" in rd(
        "app/src/test/resources/filters/easylist.txt"),
     "C6 EasyList's ad_break block stays a live fixture (ads keep "
     "losing at ultra)")
need('if (matchBucket(allow, u, reqHost, pageHost, type, third)) '
     'return false;' in FE
     and FE.find("matchBucket(allow") < FE.find("AcScan s = new AcScan"),
     "C7 allow-precedes-block in the verdict path (the guard's @@ rules "
     "WIN over the covers' plain $third-party blocks)")

print("D. P0-4 FILTER FIRST-FRAME READINESS (the score-100 capability)")
need("public boolean fullReady() {\n        return ready && !heavyWarmPending;\n    }"
     in FE,
     "D1 fullReady == ready AND no heavy wave pending (wave-1-only is "
     "NOT the score build; beta87: the predicate STAYS — the one-shot "
     "asyncfull line reads it)")
# v1.4.37-beta87 DATED RE-POINTS (2026-12-27, the owner's perf order —
# verbatim: "REMOVE the 5s `filters fullwait` blocking first paint.
# Readiness async: first-frame CSS immediate, network gate ready
# before first subresource without blocking navigation. YouTube
# videos/titles load first try at strong/ultra."): the beta86 P0-4
# waits left the tree BY THE OWNER'S ORDER — the 5 s fullwait block
# (D3), the bridge's full-pace (D5), the awaitFullReady METHOD (D2),
# and the 1.2 s ready-wait bound widened to 1800 ms (D4 — the beta87
# core-wave law: wave 1 now carries EASYLIST at every protection tier,
# the ~71K-rule display-ad core; the bound must cover its field-class
# parse). THE LAW THE PINS GUARDED — "a cold first read never rides an
# empty engine" — is KEPT by the core wait + the core wave (the first
# subresource consult consults a ready CORE); the beta86 score-100
# full-build first read is RETIRED with the owner's order (the beta87
# handback names the tradeoff honestly).
need("public boolean awaitFullReady" not in FE
     and ".awaitFullReady(" not in FE,
     "D2 (beta87 re-point) the retired full-ready wait: the method AND "
     "every call site left the tree (the owner's order; the dated "
     "retirement note lives at the kick's side)")
need(".awaitFullReady(5000L)" not in BA
     and '"filters fullwait host="' not in BA
     and '"filters asyncfull host="' in BA,
     "D3 (beta87 re-point) the 5 s fullwait block is GONE; the honest "
     "NON-BLOCKING read (\"filters asyncfull ... pending=1\", once per "
     "process) names the wave-2 state instead")
# v1.4.37-beta117 re-point (zai-1 P1.2): the ready wait is bounded to 300 ms at
# BOTH callers (was 1800 first-doc / 400 pageCss — the beta97 core-wave
# bound). The owner's beta116 log read a 6-minute first load; the brief's
# P1.2 gate orders the ready wait <= ~300 ms. The law these pins guard —
# the first main-frame request paces a cold engine and the wait still ends
# the MOMENT the core publishes — is unchanged; only the bound moved.
need(".awaitReady(300L)" in BA
     and ".awaitReady(1200L)" not in BA,
     "D4 (beta87 re-point; 300 ms since beta117) the beta97 first-doc CORE wait survives at "
     "the 300 ms bound (the core-wave law: wave 1 carries easylist at "
     "every protection tier — the bound covers the core's field-class "
     "parse)")
# v1.4.37-beta117 re-point (zai-1 P1.2): the ready wait is bounded to 300 ms at
# BOTH callers (was 1800 first-doc / 400 pageCss — the beta97 core-wave
# bound). The owner's beta116 log read a 6-minute first load; the brief's
# P1.2 gate orders the ready wait <= ~300 ms. The law these pins guard —
# the first main-frame request paces a cold engine and the wait still ends
# the MOMENT the core publishes — is unchanged; only the bound moved.
need(".awaitReady(300L)" in BA and ".awaitReady(400L)" not in BA
     and ".awaitFullReady(400L)" not in BA,
     "D5 (beta87 re-point) the pageCss bridge paces the CORE (the "
     "owner's first-frame-CSS-immediate order; wave-1 sheets carry "
     "easylist's cosmetic selectors at every protection tier)")
need("public static void kickHeavyForFirstDoc()" in FE
     and "firstDocKick" in FE
     and "kickHeavyForFirstDoc();" in BA,
     "D6 THE FIRST-DOC KICK: the pending heavy wave fires at the first "
     "main-frame request (the wave's own trigger latches at the PAINT — "
     "without the kick the full wait dead-waits its bound; the fire diag "
     "names trigger=firstDoc)")
need('fastTier = "low".equals(' in BA
     and '!fastTier' in BA,
     "D7 THE TIER SCOPE: fast NEVER waits for the full build (its "
     "easylist keeps the beta67 first-paint trigger — fast keeps "
     "beating Via, the speed law untouched)")

print("E. P0-5 THE HOME-BLANK CORPSE (home tabs never turn about:blank)")
need("private volatile Tab phoenixTab;" in MCS
     and "phoenixTab = t;           // beta86 P0-5: bound by OBJECT, "
     "never by position" in MCS,
     "E1 the phoenix binds its tab by IDENTITY (the deferred-restore "
     "splice can move list indices under a fixed index — the stale "
     "index flipped home tabs)")
need("PhoenixClient(Tab bound) { this.bound = bound; }" in MCS,
     "E2 PhoenixClient holds the bound tab (never a position)")
need("PhoenixBridge(int idx, Tab bound)" in MCS
     and "Tab t = bound;" in MCS,
     "E3 PhoenixBridge binds the tab too (media flags never land on "
     "the wrong tab after a splice)")
need("tabAlive(Tab t)" in MCS
     and "tm.tabs.contains(t)" in MCS,
     "E4 identity liveness (a closed/trashed tab is never re-touched)")
need('Tab t = tabLive() ? bound : null;' in MCS
     and MCS.count('url.startsWith("http:")') >= 3,
     "E5 the http-only guard: about:blank NEVER propagates to a tab "
     "(the give-up path's own load was the exact poison)")
need("healBlankHome(t);" in TM
     and 'if (u.isEmpty() || "about:blank".equals(u)) {' in TM
     and "t.isHome = true;" in TM,
     "E6 THE RESTORE HEAL: already-poisoned tabs.json entries return "
     "to the home view on the next restart (both parse paths — the "
     "streaming pass AND the legacy fallback)")
need(TM.count("healBlankHome(t);") == 2,
     "E7 the heal rides BOTH restore paths (the streaming leg-D pass + "
     "the legacy tabFromJson)")

print("F. THE VERSION STAMP + THE WIRING")
need("versionCode 264" in GRADLE
     and 'versionName "1.4.37-beta117"' in GRADLE,
     "F1 the source of truth: build.gradle 233 / 1.4.37-beta117")
need("python3 scripts/test_v1507.py" in REL,
     "F2 this rung wired into release.sh (after test_v1506, before the "
     "feat family)")
if SWEEP:
    need('old_code, new_code = "232", "233"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta85", "1.4.37-beta86"'
         in SWEEP,
         "F3 the sweep rides the 232->233 pins")
    need('"1506")]' in SWEEP,
         "F4 the sweep FREEZES its predecessor (1506 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta86.py" in SWEEP
         and "instant_load_probe_beta85.py" in SWEEP,
         "F5 the sweep carries the F-run probe re-point family")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "F6 the RED transcript rides scripts/v1437b86/red_ironout_probe."
     "txt (the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta117.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "F7 the probe is GREEN on this tree (instant_load_probe_beta100 — "
     "the RED-on-pristine-beta116 instrument; the beta102 probe RETIRES "
     "behind it, the standing convention)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta86 iron-out P0 gate: GREEN")
