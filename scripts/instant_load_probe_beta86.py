#!/usr/bin/env python3
"""instant_load_probe_beta86.py — v1.4.37-beta86 THE IRON-OUT ROUND's
P0 (stability + correctness) RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta85 tree (the tag
v1.4.37-beta85's code tree: version pins read 232/1.4.37-beta85, no
RELOAD_PRESET_QUIET_MS short window, no ultraCosmeticBudget/prewarm/
prewarmLateLeg, no presetReloadPending post-parse reload, no explicit
FAST_SET/BALANCED_SET/STRONG_SET, ultra derives NO catalog and NO
UBLOCK_* covers, no BOLT_PLAYER_GUARD, no fullReady/awaitFullReady, no
phoenixTab identity binding, no healBlankHome) / GREEN on this tree.

The round (the task book of 2026-12-27, the sanctioned split's first
half): (A) P0-1 the preset live-apply (the short window + the ultra
sheet off every caller thread + the one post-parse reload + the
in-flight skip); (B) P0-2 the monotonic explicit tiers + ULTRA =
uBlock-full (catalog + covers); (C) P0-3 the ultra player guard; (D)
P0-4 the first-frame full-ready wait; (E) P0-5 the home-blank phoenix
identity fix + the restore heal."""
import os
import re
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
MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
GRADLE = rd("app/build.gradle")

print("== A. P0-1 THE PRESET LIVE-APPLY ==")
need("versionCode 233" in GRADLE and '"1.4.37-beta86"' in GRADLE,
     "A0 the beta86 stamp (233 / 1.4.37-beta86)")
need("RELOAD_PRESET_QUIET_MS = 600L" in FE,
     "A1 the 600 ms preset window (the 8 s wait was the "
     'needs-a-restart feel)')
need('if ("preset".equals(reason)) {' in FE,
     "A2 the reason-aware coalesce branch")
need("ultraCosmeticBudget()" in BA, "A3 the ultra-uncapped detector")
need("prewarmCosmeticCss(host, base, key, on, boost);" in BA,
     "A4 the ultra miss kicks the background prewarm (the ~2755 ms "
     "sync rebuild dead)")
need('"bolt-cosmetic-prewarm"' in BA,
     "A5 the prewarm builder thread")
need("prewarmLateLeg" in BA and '"cosmetic prewarm late-arm host="' in BA,
     "A6 the late leg applies the landed sheet once")
need("presetReloadPending" in BA and '"preset apply reload-once"' in BA,
     "A7 the ONE post-parse reload (the tier-to-tier apply)")
need("inflight = t.web.getProgress() < 100;" in BA,
     "A8 the sweep's in-flight skip (no mid-load flush)")

print("== B. P0-2 MONOTONIC TIERS + ULTRA = uBlock FULL ==")
need("public static final String[] FAST_SET = {" in FE
     and "public static final String[] STRONG_SET = {" in FE,
     "B1 the explicit tier sets")


def arr(name, src):
    m = re.search(r"String\[\] " + name + r" = \{(.*?)\};", src, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


fast, bal, strong = arr("FAST_SET", FE), arr("BALANCED_SET", FE), arr("STRONG_SET", FE)
need(set(fast) <= set(bal) <= set(strong) and strong,
     "B2 Fast ⊂ Balanced ⊂ Strong (the monotone law, asserted on the "
     "literal arrays)")
need('if ("ultra".equals(preset)) return true;' in FE,
     "B3 ULTRA derives the full catalog")
need('if ("ublock".equals(sPreset) || "ultra".equals(sPreset)) {' in FE,
     "B4 the UBLOCK_* covers ride ultra")

print("== C. P0-3 THE ULTRA PLAYER GUARD ==")
need("BOLT_PLAYER_GUARD" in FE,
     "C1 the guard constant exists")
need('@@||www.youtube.com/youtubei/v1/player?$xmlhttprequest,domain=youtube.com'
     in FE,
     "C2 the innertube player-config allow (the stream source)")
need('@@||googlevideo.com/videoplayback?$domain=youtube.com' in FE,
     "C3 the stream-path allow (domain-scoped — ad pages keep "
     "blocking)")
need('parse(BOLT_PLAYER_GUARD, "ultra player guard");' in FE,
     "C4 the guard parses under ultra")

print("== D. P0-4 FIRST-FRAME READINESS ==")
need("public boolean fullReady()" in FE and "awaitFullReady" in FE,
     "D1 fullReady + awaitFullReady (the wave-2 publish pacing)")
need(".awaitFullReady(5000L)" in BA and '"filters fullwait host="' in BA,
     "D2 the first main-frame request's bounded full wait + its diag")
need(".awaitFullReady(400L)" in BA,
     "D3 the pageCss bridge's bounded wait")
need("kickHeavyForFirstDoc" in FE and "firstDocKick" in FE,
     "D4 the first-doc kick (the wave fires before the paint, never "
     "dead-waits)")
need('fastTier = "fast".equals(' in BA,
     "D5 the fast tier never waits (the beta67 speed law)")

print("== E. P0-5 THE HOME-BLANK CORPSE ==")
need("private volatile Tab phoenixTab;" in MCS
     and "PhoenixClient(Tab bound)" in MCS,
     "E1 the phoenix binds by IDENTITY (never by position)")
need('Tab t = tabLive() ? bound : null;' in MCS,
     "E2 the client writes only through the live bound tab")
need('url.startsWith("http:")' in MCS,
     "E3 the http-only guard (about:blank never propagates)")
need("healBlankHome" in TM and "t.isHome = true;" in TM,
     "E4 the restore heal returns poisoned saves to the home view")
need(TM.count("healBlankHome(t);") == 2,
     "E5 the heal rides both restore paths")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta86 iron-out P0 probe: GREEN")
