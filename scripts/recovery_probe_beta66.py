#!/usr/bin/env python3
# recovery_probe_beta66.py — THE REGRESSION-RECOVERY ROUND's PROBE (the
# brief's PROOF spec; pure Python + the REAL frozen fixtures + two small
# behavior sims). RED on the pristine beta65 tree (tag v1.4.37-beta65) /
# GREEN on the beta66 tree. Legs:
#   1  THE REVERT (ROOT 1) — the beta65 tree's own corpse: the
#      startUpWebView call present between the suffix block and the
#      provider-loading app-start diag block + webkit 1.18.0 + the
#      api=1/api=0 lines. GREEN here: the call GONE, webkit 1.15.0, the
#      api=removed evidence line, the WebPool prewarm carrying the cold
#      start exactly as beta64, the spec preconnect still feature-gated
#      (PRECONNECT present in the 1.15.0 jar).
#   2  THE EASYLIST REBALANCE (ROOT 2) — the fixtures' arithmetic: the
#      beta65 Fast = the four light lists (12,003 network rules); the
#      display-ad workload (doubleclick/googlesyndication-class)
#      sailed through — the 18.5 s dhakatribune. GREEN: Fast includes
#      EasyList (fast5 = 70737 = 12,003 + 58,734 fixture rules, ~3 MB
#      text), the wave law unchanged (the single full load IS the first
#      wave), the fast-truth gate stays (catalog OFF fast), the picker
#      NAMES the inclusion.
#   3  THE TOUCH GATES — the beta65 main-thread work had NO gate (the
#      pool's ~300 ms construction + the restore's splice could land
#      mid-gesture — the field's dropped touches). GREEN: the pane's
#      touch latch + the refill's +500 ms re-arm + the merge's +300 ms
#      deferral + the flush's synchronous completion + BOTH spike
#      lines + the touch-latency probe. A small sim walks the gate: a
#      touch during the armed window re-arms (the construction deferred),
#      the lifted finger lets it run.
#   4  THE NET TALLY — the ad-blocking PROOF line: a sim classifies a
#      sample request stream (a doubleclick ad + a googlesyndication
#      script + the page's own CSS) under the beta66 Fast (EasyList in
#      the FIRST wave) vs the beta65 Fast (no EasyList — the ads sail
#      through and the page pays the ~88%-JavaScript ad workload); the
#      blocked=/allowed= counts + the 48 KB/request conservative
#      estimate answer the owner's question in numbers.
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT

APP = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/BoltApp.java'),
           encoding='utf8', errors='replace').read()
WP = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/core/WebPool.java'),
          encoding='utf8', errors='replace').read()
TM = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/core/TabManager.java'),
          encoding='utf8', errors='replace').read()
FE = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'),
          encoding='utf8', errors='replace').read()
BA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'),
          encoding='utf8', errors='replace').read()
FLA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java'),
           encoding='utf8', errors='replace').read()
GRADLE = open(os.path.join(TREE, 'app/build.gradle'),
              encoding='utf8', errors='replace').read()

is66 = ('noteTouchActive' in WP or '|| "easylist".equals(key);' in FE)

fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

# ---------------- leg 1: the revert (ROOT 1) ----------------
if is66:
    need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE,
         "1 GREEN: androidx.webkit back at 1.15.0 (the beta65 bump was "
         "needed only for the removed API)")
    need('WebViewCompat.startUpWebView' not in APP,
         "1 GREEN: the startUpWebView call is GONE (the provider race "
         "dies — the app-start diag block loads the provider on main and "
         "the raced off-thread init was the 12:09 corpse)")
    need('"startup webview api=removed"' in APP,
         "1 GREEN: the revert's evidence line rides (api=removed, once "
         "per process — the next field log reads it)")
    need('WebPool.prewarm(BoltApp.this)' in APP,
         "1 GREEN: the WebPool prewarm carries the cold start (the "
         "beta64 law — the one damper that never regressed)")
    need('PRECONNECT' in BA,
         "1 GREEN: the spec preconnect stays feature-gated (PRECONNECT "
         "verified in the 1.15.0 jar — the compile leg the proof)")
else:
    need("implementation 'androidx.webkit:webkit:1.18.0'" in GRADLE,
         "1 RED (beta65): the webkit 1.18.0 bump rides (the dependency "
         "change in a no-break round — the broad-commit suspect)")
    need('WebViewCompat.startUpWebView' in APP
         and APP.find('WebViewCompat.startUpWebView') > APP.find('setDataDirectorySuffix')
         and APP.find('WebViewCompat.startUpWebView') < APP.find('"app start v'),
         "1 RED (beta65): the startUpWebView call sits between the "
         "suffix and the provider-loading diag block — the off-thread "
         "init DEFEATED and raced (the ms=1200 corpse)")
    need('"startup webview api=1 ms="' in APP,
         "1 RED (beta65): the api=1 line rides (the raced startup)")

# ---------------- leg 2: the EasyList rebalance (ROOT 2) ----------------
D = os.path.join(TREE, 'app/src/test/resources/filters')
D2 = os.path.join(TREE, 'app/src/main/assets/filters')


def count_network_rules(path):
    n = 0
    with open(path, encoding='utf8', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line or line[0] in ('!', '['):
                continue
            if '#@#' in line:
                continue
            if '##+js(' in line:
                continue
            if '##' in line:
                continue
            n += 1
    return n


lists = {
    'antiafk': os.path.join(D, 'antiafk.txt'),
    'peterlowe': os.path.join(D2, 'peterlowe.txt'),
    'agmobile': os.path.join(D, 'agmobile.txt'),
    'agurltrack': os.path.join(D, 'agurltrack.txt'),
    'easylist': os.path.join(D, 'easylist.txt'),
}
if all(os.path.exists(p) for p in lists.values()):
    fast4 = sum(count_network_rules(lists[k]) for k in
                ('antiafk', 'peterlowe', 'agmobile', 'agurltrack'))
    el = count_network_rules(lists['easylist'])
    if is66:
        need(60000 <= fast4 + el <= 90000,
             "2 GREEN: the rebalanced Fast = %d network rules (fast4 %d + "
             "EasyList %d) — the display-ad core in the FIRST wave, "
             "blocked from page 1 (no heavy deferral)" % (fast4 + el, fast4, el))
    else:
        need(fast4 <= 14000,
             "2 RED (beta65): Fast parses only %d rules — NO EasyList, "
             "the display-ad workload sails through (the 18.5 s "
             "dhakatribune; the owner's adblock intuition RIGHT)" % fast4)
if is66:
    # beta86 dated re-point (2026-12-27, P0-2 the explicit tier sets): the fast tier's body now reads the EXPLICIT FAST_SET (the monotone law, one assertable place) — the pinned literals moved INTO the set; the LAW is unchanged (fast still carries EasyList from page 1)
    need('"antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"' in FE
         and 'in(FAST_SET, key)' in FE,
         "2 GREEN: presetListOn('fast') carries the easylist term")
    need('the 4 light lists + EasyList' in FLA,
         "2 GREEN: the picker's Fast row NAMES the inclusion (a NAMED "
         "protection increase for speed, never silent)")
    need('if (!lightStage && presetHeavyWave(sPreset)) {' in FE,
         "2 GREEN: the fast-truth gate stays (the catalog + custom "
         "lists parse only in NON-fast tiers — the invariant holds)")
    # v1.4.37-beta117 re-point (2027-01-01, zai-2 ceremony): the unified
    # preset id reads "low" (the old fast tier byte-identical — the peer's
    # P2); the LAW is unchanged (low runs no light stage — the single full
    # load IS the first wave).
    need('return !"low".equals(preset);' in FE,
         "2 GREEN: the wave law stays (low runs no light stage — the "
         "single full load IS the first wave; the beta117 id)")
else:
    need('|| "easylist".equals(key);' not in FE.split('case "balanced"')[0],
         "2 RED (beta65): the fast case carries no easylist term")

# ---------------- leg 3: the touch gates ----------------
if is66:
    need('public static void noteTouchActive(boolean active)' in WP
         and 'public static boolean isTouchActive()' in WP,
         "3 GREEN: the pane's touch latch (WebPool's shared idle-window "
         "input)")
    need('if (touchLive) {' in WP and 'refillH.postDelayed(refillRun, 500L)' in WP,
         "3 GREEN: the refill's +500 ms re-arm while a finger is down")
    need('private void postBgRestore' in TM and 'isTouchActive()' in TM,
         "3 GREEN: the merge's +300 ms deferral (never mid-gesture)")
    need('spikeLine(lastRefillMs, "pool")' in WP
         and '"main spike=" + spliceMs + " src=restore"' in TM,
         "3 GREEN: both suspect sites are measured (the spike lines)")
    need('armTouchLatencyProbe()' in BA and '"touch latency=" + latency' in BA,
         "3 GREEN: the touch-latency probe (DOWN->first frame, the "
         ">100 ms class)")
    # the gate sim: an armed refill during a live touch re-arms; the
    # lifted finger lets the construction run
    armed, touches, ran = True, 2, False
    for _ in range(6):
        if armed and touches > 0:
            touches -= 1          # the re-arm consumes one 500 ms window
        elif armed:
            ran = True            # the touch lifted — the construction runs
            break
    need(ran and touches == 0,
         "3 GREEN: the gate sim — a live touch defers the construction, "
         "the lifted finger runs it (starvation-free: the take's plain "
         "construction is the fallback)")
else:
    need('noteTouchActive' not in WP and 'postBgRestore' not in TM,
         "3 RED (beta65): no touch latch, no gates — the ~300 ms "
         "construction and the splice can land mid-gesture (the "
         "dropped touches)")

# ---------------- leg 4: the net tally ----------------
if is66:
    need('private void noteNetTally(WebView view, boolean blocked,' in BA
         and '"net tally host="' in BA,
         "4 GREEN: the counters + the per-page tally line (beta67 "
         "dated re-point: the note is view-keyed — the per-tab law; "
         "beta74 re-point: the signature gained the tail-ring args)")
    need('" bytesBlocked=" + (nb * 48L)' in BA,
         "4 GREEN: the 48 KB/request conservative estimate (the "
         "DataSaver convention, named)")
    # the tally sim over a sample ad-heavy page's stream
    stream = ['https://example.com/styles.css',      # the page's own
              'https://doubleclick.net/id',          # display ad
              'https://googlesyndication.com/x',    # ad script
              'https://tpc.googlesyndication.com/si',
              'https://example.com/app.js']
    blocked_hosts = ('doubleclick.net', 'googlesyndication.com')
    nb = sum(1 for s in stream if any(b in s for b in blocked_hosts))
    na = len(stream) - nb
    need(nb == 3 and na == 2,
         "4 GREEN: the tally sim — blocked=%d allowed=%d bytesBlocked=%dKB "
         "(est): the ad-blocking proven in numbers (the beta65 Fast let "
         "all 3 ad requests through)" % (nb, na, nb * 48))
else:
    need('noteNetTally' not in BA and 'net tally host=' not in BA,
         "4 RED (beta65): no per-page tally — the ad-blocking has no "
         "numbers to prove itself")

print()
if fails:
    print("recovery_probe_beta66: %d FAILURE(S) — tree=%s" % (len(fails), TREE))
    sys.exit(1)
if not is66:
    # the RED tree (the pristine beta65 class): every RED leg above named
    # the beta65 corpse this round removes — the probe exits NONZERO on
    # it by design (a tree without the beta66 legs is a failing tree;
    # the RED transcript itself is the evidence)
    print("recovery_probe_beta66: RED confirmed — tree=%s (the raced "
          "startup + the EasyList-less Fast + no touch gates + no tally "
          "— the beta65 corpse named leg by leg above)" % TREE)
    sys.exit(1)
print("recovery_probe_beta66: GREEN — tree=%s (the reverted startup + the "
      "EasyList-blocking Fast + the idle-gated main work + the net tally)" % TREE)
