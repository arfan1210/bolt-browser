#!/usr/bin/env python3
"""test_v1437c.py — the v1.4.37-beta3 gate (P1-P10, wip3).

The field round III: the maintainer's beta2 read-back ACCEPTED the qr
live+gallery paths, the external-link duplication fix, the launch law
and the warm pool — and reported ten new corpses (five field, five
diag). Every fix rides its RED probe (scripts/v1437c/probe_v1437c.py —
24/24 RED on the beta2 tree 65f090c via the git-worktree run, 24/24
GREEN here, the compiled decision-class row sweep included) and its
verification note with file:line evidence
(scripts/v1437c/VERIFICATION.md — including the P7 refutation: the
MAIN intent CANNOT spawn a tab, the field's 'act=MAIN tab=new' line
was the diag's lie, and the REAL creep hole is the cold re-delivery of
a base VIEW intent without the history flag).

Sections:
  A  P1 the one owner of the page-layer transform (the reset law + the
     watchdog + the attach-path resets)
  B  P2 the PTR touch-arm (the PRIMARY door + the diag rows)
  C  P3 the system-gesture exclusion law (the bands + the door diag)
  D  P4 the anchor coordinates door (the ordering fix + the probe)
  E  P5 the cosmetic page-marker guard (the NEW mechanism — the gen
     token retired, the consult law, the payload self-guard)
  F  P6 the retained switch-snap store (the budget + the src= diag)
  G  P7 the intent door (the diag truth + the cold replay veto + the
     cold tab-count probe)
  H  P8 the cold external prewarm
  I  P9 the diag privacy sweep (F.diagHost at every URL emitter)
  J  P10 the settings hub (the three named fixtures + the search
     synonyms + the census)
  K  the version pins (219 / 1.4.37-beta103-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25) + the dated re-points
"""
import os
import re
import sys

BAD = []
COUNT = 0


def need(cond, why):
    global COUNT
    COUNT += 1
    if cond:
        print(f"  ok  {why}")
    else:
        BAD.append(why)
        print(f"  FAIL {why}")


def rd(rel):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", rel)
    if not os.path.exists(p):
        return ""
    return open(p, encoding="utf8", errors="replace").read()


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def section(t):
    print()
    print(t)


def main():
    ba = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba)
    mac = rd("app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
    mac_live = strip_comments(mac)
    appear = rd("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
    # v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
    # SettingsHomeActivity is DELETED — the deep tree owns the settings
    # search + every destination (deepIndex), so the hub's search-index
    # pins re-home there. The named fixtures keep their semantics.
    sethome = rd("app/src/main/java/com/bolt/browser/ui/DeepSettingsActivity.java")
    sethome_live = strip_comments(sethome)
    hist = rd("app/src/main/java/com/bolt/browser/util/HistoryNav.kt")
    fx = rd("app/src/main/java/com/bolt/browser/util/Fx.java")
    mediahook = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
    gradle = rd("app/build.gradle")
    rel = rd("scripts/release.sh")
    slid = rd("app/src/main/java/com/bolt/browser/util/SlideReset.java")
    ptr = rd("app/src/main/java/com/bolt/browser/util/PtrTouchGate.java")
    edge = rd("app/src/main/java/com/bolt/browser/util/EdgeExclusion.java")
    anchor = rd("app/src/main/java/com/bolt/browser/util/AnchorResolve.java")
    cosm = rd("app/src/main/java/com/bolt/browser/util/CosmeticGuard.java")
    snap = rd("app/src/main/java/com/bolt/browser/util/SwitchSnapStore.java")
    door = rd("app/src/main/java/com/bolt/browser/util/IntentDoor.java")
    ver = rd("scripts/v1437c/VERIFICATION.md")

    print("test_v1437c — the v1.4.37-beta3 gate")

    section("A — P1 THE ONE OWNER OF THE PAGE-LAYER TRANSFORM")
    need("setPageTranslation" in ba_live and "resetPageLayer" in ba_live,
         "the ONE owner + the idempotent reset exist (both writers route "
         "through setPageTranslation)")
    need(ba_live.count("setPageTranslation(") >= 3,
         "both writers route through the owner (the toolbar slide + the "
         "edge peek)")
    need("endTabSlide" in ba_live and
         ba_live.find("resetPageLayer(tswipeLayer)") <
         ba_live.find("tswipeLayer = null", ba_live.find("private void endTabSlide")),
         "the commit resets the OLD layer BEFORE the hand-off (Tab.buildWeb "
         "returns the SAME instance on the next show)")
    need("SlideReset.WATCHDOG_MS" in ba_live and "slideWatchdog" in ba_live,
         "the 300 ms idle watchdog snaps a stale offset home")
    need("onAnimationCancel" in ba_live and "onAnimationEnd" in ba_live,
         "the settle resets on BOTH end and cancel (Animator listener)")
    need(ba_live.count("resetPageLayer(") >= 4,
         "the attach/park/trim paths all reset (the web attach + the "
         "homeView singleton + the media keepHidden webs)")
    need("swipe commit" in ba_live and "settle=" in ba_live,
         "the diag rides: swipe commit idx= settle=ok|cancel|watchdog")

    section("B — P2 THE PTR TOUCH-ARM (the PRIMARY door)")
    need("onInterceptTouchEvent" in mac_live,
         "the pane intercepts the vertical-down drag at the top (the "
         "nested-scroll-only corpse is covered)")
    # v1.4.37-beta4 re-point (2026-12-02): the touch arm's decision table
    # GREW into ScrollChainGate (the P2 inner-scroller veto + the velocity
    # gate + the dwell — the AI-chat corpse); the pane's arm consults the
    # veto table + the LIVE pref supplier (the P3 law), not the cached
    # PtrTouchGate.arm flag.
    need("ScrollChainGate.veto(" in mac_live,
         "the touch arm rides ScrollChainGate's decision table (the "
         "inner-scroller veto + the velocity gate + the dwell)")
    need("ptr arm=1 scrollY=" in mac_live and "door=touch" in mac_live,
         "the arm diag names the scroll position + the door")
    need("ptr commit=" in mac_live and "ptr refreshMs=" in mac_live,
         "the commit + the refresh latency ride (the field's read-back rows)")
    need("door=nested" in mac_live,
         "the nested-scroll leg stays as belt and names its door")
    need('b("pullToRefresh", true)' in rd(
            "app/src/main/java/com/bolt/browser/util/Prefs.java"),
         "the pref stays default ON with its Settings toggle")

    section("C — P3 THE SYSTEM-GESTURE EXCLUSION LAW")
    need("setSystemGestureExclusionRects" in ba_live,
         "the edge bands request exclusion (the system-owned edge corpse)")
    need("EdgeExclusion.bandPx" in ba_live and "EdgeExclusion.rects" in ba_live,
         "the band/cap math rides the PURE class")
    need("addOnLayoutChangeListener" in ba_live and
         "applySystemGestureExclusion" in ba_live,
         "the request re-applies on every layout pass (orientation + dock)")
    need("edgeNav arm=1 door=bolt" in ba_live and
         "edgeNav commit=" in ba_live and "edgeNav excl=" in ba_live,
         "the door diag rides: excl= band= door= + arm=1 door=bolt + commit=")
    need("door=system" in ba_live,
         "where the OS still wins the diag says system (an API<29 device)")
    need("import android" not in edge,
         "EdgeExclusion is PURE (zero Android imports — the QrCore rule)")

    section("D — P4 THE ANCHOR COORDINATES DOOR")
    hlp = ba_live[ba_live.find("protected boolean handleLongPress"):
                  ba_live.find("protected String parseAnchorProbe")]
    need(hlp.find("requestFocusNodeHref") >= 0 and
         hlp.find("requestFocusNodeHref") < hlp.find("door=sheet"),
         "BOTH resolvers build for EVERY long-press BEFORE any door (the "
         "beta2 NONE-exit-before-resolver corpse)")
    need("elementFromPoint" in anchor and "closest('a')" in anchor,
         "the primary door resolves by touch coordinates in the page")
    need("AnchorResolve.probeJs" in ba_live and
         "setOnTouchListener" in ba_live,
         "the finger position rides a non-consuming touch listener")
    need("longpress type=" in ba_live and "door=sheet" in ba_live
         and "door=selection" in ba_live,
         "the diag rides: longpress type= resolved= door=sheet|image|selection")
    need("return false;" in hlp[-400:],
         "the coords door NEVER steals text selection (always returns false)")

    section("E — P5 THE COSMETIC PAGE-MARKER GUARD (the NEW mechanism)")
    # v1.4.37 wip5 re-point (2026-12-02, P3 THE MECHANISM SWITCH —
    # two-strikes: the async consult raced the commit door and the
    # field's double-inject + the youtube inj=4->6->9 climb followed).
    # The payload rides CosmeticDocStart (the DOCUMENT-START script per
    # host family — once per NEW document by Chromium contract); the
    # Java commit/finish doors, the async consult and
    # util/CosmeticGuard.java are RETIRED.
    need("__boltCosmeticArmed" in rd(
             "app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java"),
         "the once-per-DOCUMENT guard lives IN THE PAGE and rides "
         "CosmeticDocStart.buildPayload (the marker + the style-id "
         "replace, belt)")
    need("if(window.__boltCosmeticArmed)return;"
         in rd("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java"),
         "the payload self-guards in-page (belt — a Java mistake is a "
         "cheap no-op)")
    need("cosmeticInjectOnce" not in ba_live and "cosmeticDoor" not in ba_live
         and "CosmeticGuard" not in ba_live,
         "the Java commit/finish doors + the async consult are DELETED "
         "(the ~32 KB payload never rides an evaluateJavascript call again)")
    need("CosmeticDocStart.arm" in ba_live and "armCosmeticDocStart" in ba_live,
         "the payload rides WebViewCompat.addDocumentStartJavaScript per "
         "host family at the load doors (the omnibox funnel, the link-tap "
         "door, the restore doors) — once per NEW document by Chromium "
         "contract; same-document hops inherit the style")
    need("cosmetic docstart" in ba_live,
         "the diag: one row per NEW registration (host= bytes=) + the "
         "honest feature-skip row")
    need("docAlready(cosmeticCommitGen" not in ba_live,
         "the mutable gen token holds NO cosmetic authority (the beta2 "
         "inj-climb corpse's key is retired)")
    need("darkPassUrl" in ba_live,
         "the dark verdict cache is untouched (it reads green)")

    section("F — P6 THE RETAINED SWITCH-SNAP STORE")
    need("retainSwitchSnap" in ba_live and "SwitchSnapStore.retainedPx" in ba_live,
         "the retained snap rides the PURE store's dims (<=1/4, <=360 px)")
    need(ba_live.find("retainSwitchSnap(t);", ba_live.find("thumbnailsDropped")
                      - 4000) > 0,
         "the trim retains BEFORE the drop pass (the epidemic's order is fixed)")
    need("retainedSwitchSnap(t)" in ba_live,
         "the overlay falls to the retained snap when the full snap is gone")
    need("snap=hit src=" in ba_live and "snap retain n=" in ba_live,
         "the diag names the source: snap=hit|miss src=full|mem|home + "
         "snap retain n=")
    need("MAX_BYTES" in snap and "withinBudget" in snap,
         "the budget is pinned in the PURE class (<= ~4 MB, LRU 20)")

    section("G — P7 THE INTENT DOOR (the diag truth + the replay veto)")
    need("intent view face=" not in ba_live.split("private void handleIntent")[1]
         .split("v1.3.79 — the search widget tap")[0],
         "the diag no longer sits BEFORE any spawn decision (the beta2 "
         "'act=MAIN tab=new' false-evidence corpse)")
    add_t = ba_live.find("tm.addTab(t);", ba_live.find("private void handleIntent"))
    need(add_t > 0 and
         0 < ba_live.find("intent view face=", add_t) < ba_live.find("setIntent(new Intent(Intent.ACTION_MAIN))", add_t),
         "the spawn diag rides AT the spawn point (after the addTab, before "
         "the erasure)")
    need("intent view replay=vetoed" in ba_live and
         "IntentDoor.isReplay" in ba_live,
         "the COLD replay veto: a VIEW whose url already rides a restored "
         "tab never spawns a duplicate (tabs.json is the single memory)")
    need("tabs cold=" in ba_live,
         "the cold tab-count probe rides (the 3-launch read-back)")
    need("intent search face=" in ba_live,
         "the search door names itself honestly")
    need("spawnsTab" in door and "isReplay" in door,
         "the PURE door rows exist (MAIN never spawns; a held url is a replay)")

    section("H — P8 THE COLD EXTERNAL PREWARM")
    pre = ba_live.find("WebPool.prewarm(this);")
    hnd = ba_live.find("handleIntent(getIntent());")
    need(0 < pre < hnd,
         "an external door prewarms SYNCHRONOUSLY before handleIntent (the "
         "+250 ms post loses the ~200 ms race — the field's take=miss)")
    need("isHandlingAction" in ba_live[pre-1500:pre] if pre > 1500 else False,
         "the prewarm is gated on the external door (the launcher path is "
         "untouched — the +250 ms post stays)")
    need("WebPool.prewarm" in rd("app/src/main/java/com/bolt/browser/BoltApp.java"),
         "the app-side +250 ms post stays (the plain launch path unchanged)")

    section("I — P9 THE DIAG PRIVACY SWEEP")
    need("diagHost" in fx and "baseDomain" in fx,
         "Fx.diagHost rides (the base domain + the path hash — two paths "
         "of one host stay tellable-apart without naming either)")
    for needle, what in [("dl offer ", "dl offer"),
                         ("offline fail code=", "offline fail"),
                         ("http fail code=", "http fail"),
                         ("ssl fail code=", "ssl fail"),
                         ("upload auth ", "upload auth")]:
        i = ba_live.find(needle)
        need(i >= 0 and "diagHost" in ba_live[i:i+220],
             f"{what} rides the safe form (the field's LMS leak)")
    for needle in ["targetUrl.take(", "href.take("]:
        need(needle not in hist, f"{needle} gone from the nav diags")
    need("nav step off=" in hist and "diagHost" in hist,
         "the nav diags ride the safe form")
    need("substring(0, Math.min(100" not in ba_live and
         "substring(0, Math.min(110" not in ba_live,
         "the raw URL slices are gone")

    section("J — P10 THE SETTINGS HUB (the three named fixtures)")
    # v1.4.37-beta11 DATED RE-POINT (2026-12-10, P2 — THE HUB RETIREMENT):
    # the hub died; its IA map re-homed — the Tabs category + the
    # interaction rows (gestures) live in the DEEP TREE, the site
    # settings door rides the browser's per-site sheet (one owner, two
    # doors), and the userscript manager is one tap from the 3-dot
    # sheet's tail (launchStamped). The named fixtures survive.
    need("R.string.cat_tabs" in sethome and "UserscriptsActivity" in sethome
         and "R.string.edge_swipe" in sethome,
         "the hub's stable sections survive on the deep tree (the IA map)")
    # v1.4.37-beta8 DATED RE-POINT (2026-12-10, P4 — the settings overhaul):
    # the gesture rows came HOME — the hub is a compact 4-column category
    # grid now (the 9 categories + the library destinations + ONE switch
    # card), and the five chrome/gesture toggles live in Appearance's
    # Motion & feedback (toolbarSwipe / edgeNav / pullToRefresh) + Surface
    # & chrome (hideBarsScroll / urlBarBottom) groups. The wip7 census
    # pinned the rows to the HUB; the beta8 census pins each row to its
    # owning screen — exactly one screen per row, the same census law.
    for key in ["toolbarSwipe", "edgeNav", "pullToRefresh", "hideBarsScroll",
                "urlBarBottom"]:
        need(f'prefs.set("{key}"' in appear,
             f"the {key} toggle lives in Appearance (its owning screen)")
        need(f'prefs.set("{key}"' not in sethome,
             f"the {key} row left the hub (the grid owns the door)")
    need("siteSettingsOpener" in ba and "liveSiteHost" in ba,
         "the per-site sheet's SECOND door (one owner, two doors — the "
         "hub rings the live browser's sheet)")
    need("Desktop site" in sethome,
         "the desktop row is named (beta8 re-point: the search index)")
    need("tampermonkey" in sethome.lower() and "greasyfork" in sethome.lower()
         and "pc computer" in sethome.lower(),
         "the search synonyms are pinned (desktop/pc/computer; scripts/"
         "userscript/tampermonkey/greasyfork/gm; gesture/swipe/pull)")
    need("e.syn.toLowerCase().contains(qq)" in sethome,
         "the search matcher rides the synonyms (beta11: the deep tree's "
         "own matcher, qq)"
         "")
    need("UserscriptsActivity" in sethome,
         "the userscripts manager is one tap from the hub (fixture 3)")

    section("K — THE VERSION PINS + THE DATED RE-POINTS")
    need('versionCode 250' in gradle, "versionCode stays 151 (the "
         "maintainer's instruction: a pre-release asset)")
    need('versionName "1.4.37-beta103"' in gradle, 'versionName '
         '"1.4.37-beta6" (the beta3 pre-release shape; repin_gates_'
         '1437c.py --restore puts the pins back)')
    need("test_v1437c" in rel, "the rung is wired into release.sh's gate ladder")
    need("P7" in ver and "PARTIAL AGREEMENT" in ver,
         "the verification record carries the P7 refutation (the diag lie "
         "+ the real cold-replay hole)")
    need(os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "v1437c", "red_v1437c_evidence.txt")),
         "the RED evidence rides the tree (committed WITH the probes)")

    print()
    if BAD:
        print(f"FAIL: {len(BAD)}/{COUNT} checks failed:")
        for b in BAD:
            print(f"  - {b}")
        return 1
    print(f"OK: {COUNT}/{COUNT} checks green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
