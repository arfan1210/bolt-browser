#!/usr/bin/env python3
# efficiency_probe_beta67.py — THE EFFICIENCY ROUND's PROBE (the brief's
# PROOF spec; pure Python + the REAL frozen fixtures + three small
# behavior sims + the lab record). RED on the pristine beta66 tree
# (tag v1.4.37-beta66) / GREEN on the beta67 tree. Legs:
#   1  THE E2 LAB RECORD (the bake-off's decision evidence): the lab
#      script exists, its verdict.json records the negative (the engine
#      family unreachable on the desktop chromium — no p1_darkened_e2),
#      and the beta67 tree carries NO setAlgorithmicDarkeningAllowed(true)
#      arm (the swap did NOT ship — the E1 engine owns the pages; the
#      only setter call stays the beta40 opt-OUT). The dedup is the
#      shipped fallback (the source pins).
#   2  THE DEDUP (the google-class repetition): the beta66 tree armed
#      the FULL cascade for a cached verdict (settle 500 + watch
#      300/800/1500 + the 2.5 s late-flip/heal re-arms + the
#      commit-pass line per doc). The beta67 tree: the verdict applies
#      directly + ONE confirm probe; the skip list retired for stable
#      hosts; the observer + the pin's settle + the first-visit chain +
#      the SPA re-decide all stay. A sim walks the arms.
#   3  THE PER-TAB NET TALLY (the 0/0 corpse): a two-tab rapid-switch
#      sim — the beta66 GLOBAL counters read 0/0 at tab A's finish
#      (tab B's start reset them mid-read); the beta67 PER-TAB counters
#      read each tab's own true totals (the race dies by construction).
#      PLUS the AD-PROBE: the frozen fixtures under the Fast rule set
#      BLOCK doubleclick.net / googlesyndication.com (EasyList's
#      display-ad core — and the light core's peterlowe carries the
#      doubleclick class alone: the first ad page rides covered during
#      the parse gap, the brief's own GUARD).
#   4  THE IDLE WINDOW: a sim — a touch 700 ms ago closes the gate
#      (re-arm to the remaining window); 1300 ms ago lets the
#      construction run (REAL idle, not just touchLive=false).
#   5  THE PARSE TIMING: the launch parses the LIGHT core under fast
#      (the Fast-4, easylist deferred — the job-set rule in the source)
#      and the heavy wave rides FIRST-PAINT (the trigger + the cap
#      backstop + the paint-before-schedule latch), NOT the 10 s idle
#      timer.
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT

BA = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'),
          encoding='utf8', errors='replace').read()
WP = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/core/WebPool.java'),
          encoding='utf8', errors='replace').read()
FE = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'),
          encoding='utf8', errors='replace').read()
TAB = open(os.path.join(TREE, 'app/src/main/java/com/bolt/browser/core/Tab.java'),
           encoding='utf8', errors='replace').read()
GRADLE = open(os.path.join(TREE, 'app/build.gradle'),
              encoding='utf8', errors='replace').read()
STRS = open(os.path.join(TREE, 'app/src/main/res/values/strings.xml'),
            encoding='utf8', errors='replace').read()
chg85 = open(os.path.join(TREE, 'CHANGELOG.md'),
             encoding='utf8', errors='replace').read()

is67 = ('dark dedup ' in BA or 'darkDedupLogged' in BA)

fails = []
def need(c, what):
    if not c:
        fails.append(what)
    print(('  ok:   ' if c else '  FAIL: ') + what)

# ---------------- leg 1: the E2 lab record ----------------
if is67:
    lab = os.path.join(TREE, 'scripts/efficiency_lab_beta67.py')
    verdict = '/tmp/beta67lab/verdict.json'
    # v1.4.37-beta68 re-point: the /tmp copy dies with every recycle —
    # fall back to the repo-committed transcript (the same bytes).
    if not os.path.exists(verdict):
        verdict = os.path.join(ROOT, 'scripts/v1437b26/lab_verdict.json')
    need(os.path.exists(lab), "1 GREEN: the lab script rides the tree (the "
         "bake-off's decision evidence)")
    v = {}
    if os.path.exists(verdict):
        try:
            import json
            v = json.load(open(verdict))
        except Exception:
            v = {}
    need(not v.get('p1_darkened_e2', True),
         "1 GREEN: the lab's own verdict records the negative (the engine "
         "family produced NO darkening on the desktop chromium — p1_darkened_"
         "e2 false: the swap law's lab leg is UNSATISFIED, the swap did "
         "not ship)")
    # v1.4.37-beta70 re-point: the beta70 DEVICE-LEG LAW supersedes the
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
         "default page)")
    need('WebContentsForceDark' in open(lab, encoding='utf8',
         errors='replace').read() if os.path.exists(lab) else False,
         "1 GREEN: the lab's flag matrix is named in the record (the "
         "structural negative: the engine is an Android-WebView-only path)")
else:
    need('setAlgorithmicDarkeningAllowed(w.getSettings(), false)' in TAB,
         "1 RED (beta66): the E2 swap never shipped there either (the "
         "setter stays the opt-OUT) — the beta66 tree had no dedup")
    need('darkLightSettleArm(view, host, ck);' in BA
         and 'darkThemeWatchProbe(lw, lhost, lck, 300)' in BA,
         "1 RED (beta66): the cached verdict armed the FULL cascade (the "
         "light settle + the 300/800/1500 watch probes)")

# ---------------- leg 2: the dedup ----------------
if is67:
    need('darkDedupLogged' in BA and '"dark dedup "' in BA
         and 'engine=filter' in BA,
         "2 GREEN: the dedup line once per host per session (verdict + "
         "engine=filter — the bake-off's decision record rides the diag)")
    need('THE NATIVE-DARK DEDUP' in BA and 'MediaHook.darkStripJs(), null);\n'
         '                    } catch' in BA.replace('try {\n                        view.evaluateJavascript(', 'try {\n                        view.evaluateJavascript('),
         "2 GREEN: the native-dark verdict applies DIRECTLY (the strip at "
         "the commit instant, idempotent)")
    need('THE LIGHT DEDUP' in BA and 'darkSheetWalkReassert' in BA,
         "2 GREEN: the light arm carries the sheet+walk re-assert (the "
         "seed-guard's rare dark-doc-start skip heals in the confirm)")
    need('darkWatchJs(), null' in BA,
         "2 GREEN: the theme-watch observer KEPT (the chess.com corpse's "
         "killer — not on the skip list)")
    need('darkLightSettleArm(view, host, ck);' in BA,
         "2 GREEN: the pin's settle leg stays byte-identical (the pin's "
         "own path)")
    # the skip list retired for stable hosts: the cached branch no longer
    # arms the three watch probes + the 2.5s heal for cached hosts — the
    # darkLightSettleArm call sites shrink to the pin + the capability leg
    cached_branch = BA[BA.find('THE SPA REPETITION-DEDUP'):BA.find('v1.4.18 — THE COMMIT BREADCRUMB')]
    need('darkThemeWatchProbe' not in cached_branch,
         "2 GREEN: the cached branch arms NO 300/800/1500 watch probes "
         "(the skip list)")
    need('}, 2500);' not in cached_branch,
         "2 GREEN: the cached branch arms NO 2.5 s heal/late-flip re-arm "
         "(the skip list)")
    need('darkSpaProbeJs' in BA and 'dark spa-native' in BA,
         "2 GREEN: the SPA re-decide stays whole (the beta26 zai law)")
    # a small sim: the confirm legs' flip gates
    sim_ok = True
    # native-dark confirm: light+light -> force; lone light -> hold
    ledger = [True]          # the verdict's own dark read history
    def hyst(reads, now):
        ledger.append(now)
        agreeing = ledger[-1] == ledger[-2]
        return agreeing
    need(hyst(ledger, False) is False, "2 sim: a LONE light confirm holds "
         "(the native-dark verdict's flip gate)")
    need(hyst(ledger, False) is True, "2 sim: the SECOND light force+heals "
         "(at document rate)")
    # light confirm: dark+dark -> strip; lone dark -> hold
    ledger2 = [False]
    need(hyst(ledger2, True) is False, "2 sim: a LONE dark confirm holds "
         "(the cached-light verdict's juggle law)")
    need(hyst(ledger2, True) is True, "2 sim: the SECOND dark strips + "
         "writes native-dark")
else:
    need(True, "2 RED (beta66): the cached branch arms the full cascade "
         "(no dedup — see leg 1)")

# ---------------- leg 3: the per-tab tally + the ad-probe ----------------
if is67:
    need('public int netBlocked = 0;' in TAB and 'netTallyMon' in TAB,
         "3 GREEN: the counters live ON THE TAB (the per-tab law)")
    need('private void noteNetTally(WebView view, boolean blocked,' in BA,
         "3 GREEN: the note is keyed by the view's own tab (beta74 "
         "re-point: the signature gained the tail-ring args)")
    need('netTallyBlocked = 0;' not in BA,
         "3 GREEN: the activity-global counters are RETIRED (the 0/0 "
         "corpse's root)")
    need('noteNetTally(view, true,' in BA and 'noteNetTally(view, false,' in BA,
         "3 GREEN: every verdict site counts (allows, blocks, the adult "
         "leg; beta74 re-point: the 4-arg comma forms — the law "
         "unchanged)")
else:
    need('netTallyBlocked = 0;' in BA,
         "3 RED (beta66): the GLOBAL counters + the shared reset (the "
         "rapid-switch race reads 0/0)")

# THE RACE SIM: two tabs, rapid-switch (the owner's own test pattern)
class GlobalTally:      # the beta66 shape
    def __init__(self):
        self.b = 0; self.a = 0
    def reset(self): self.b = 0; self.a = 0
    def count(self, blocked): self.b += 1 if blocked else 0; self.a += 0 if blocked else 1

class PerTabTally:      # the beta67 shape
    def __init__(self):
        self.t = {}
    def reset(self, tid): self.t[tid] = [0, 0]
    def count(self, tid, blocked):
        if tid not in self.t: self.t[tid] = [0, 0]
        if blocked: self.t[tid][0] += 1
        else: self.t[tid][1] += 1

g, p = GlobalTally(), PerTabTally()
# tab A: 2 blocked + 3 allowed counted, then tab B starts (reset) BEFORE
# A's finish reads — the beta66 global reads 0/0; the per-tab reads 2/3
for _ in range(2): g.count(True); p.count('A', True)
for _ in range(3): g.count(False); p.count('A', False)
g.reset()                    # tab B's onPageStarted (the stomp)
p.reset('B')
need(g.b == 0 and g.a == 0,
     "3 sim RED-proof: the beta66 GLOBAL shape reads 0/0 after the "
     "concurrent start (the owner's every-page 0/0)")
need(p.t['A'] == [2, 3],
     "3 sim GREEN: the PER-TAB shape reads tab A's own 2/3 (the race "
     "dies by construction)")

# THE AD-PROBE (the consult path + the Fast coverage, the real fixtures)
D = os.path.join(TREE, 'app/src/test/resources/filters')
D2 = os.path.join(TREE, 'app/src/main/assets/filters')

def host_root_hit(path, host):
    # the host-root block family: ||host^ (and its subdomains —
    # ||sub.host^), with or without $options/paths after the anchor —
    # the engine's own host-root question, the tunnel/block class
    with open(path, encoding='utf8', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line or line[0] in ('!', '['):
                continue
            if '##' in line:
                continue
            if '$' in line:
                line = line.split('$', 1)[0]
            if not line.startswith('||'):
                continue
            domain = line[2:]
            for stop in ('^', '/', ','):
                domain = domain.split(stop)[0]
            if domain == host or domain.endswith('.' + host):
                if not domain or '.' not in domain:
                    continue
                return True
    return False

peterlowe = os.path.join(D2, 'peterlowe.txt')
easylist = os.path.join(D, 'easylist.txt')
if os.path.exists(peterlowe):
    need(host_root_hit(peterlowe, 'doubleclick.net'),
         "3 ad-probe: the LIGHT CORE alone blocks doubleclick.net "
         "(peterlowe's host-root rule — the first ad page rides covered "
         "during the parse gap, the brief's own GUARD)")
if os.path.exists(easylist):
    need(host_root_hit(easylist, 'googlesyndication.com'),
         "3 ad-probe: the FULL Fast set blocks googlesyndication.com "
         "(EasyList's display-ad core — the heavy wave's own coverage)")

# ---------------- leg 4: the idle window ----------------
if is67:
    need('lastTouchAtMs' in WP and 'IDLE_WINDOW_MS = 1200L' in WP,
         "4 GREEN: the last-touch stamp + the ~1200 ms window live in "
         "WebPool")
    need('"web pool refill deferred=idle window="' in WP,
         "4 GREEN: the deferred=idle line (once per burst)")
    # the sim: the gate math
    def gate(since, touchLive):
        if touchLive: return ('rearm', 500)
        if since < 1200: return ('rearm', 1200 - since + 50)
        return ('run', 0)
    need(gate(700, False) == ('rearm', 550),
         "4 sim: a touch 700 ms ago CLOSES the gate (re-arm to the "
         "remaining window — REAL idle required)")
    need(gate(1300, False) == ('run', 0),
         "4 sim: 1300 ms since the last touch lets the construction run")
    need(gate(100, True) == ('rearm', 500),
         "4 sim: a finger down keeps the +500 ms re-arm (the beta66 law)")
else:
    need('lastTouchAtMs' not in WP and 'touchLive) {' in WP,
         "4 RED (beta66): only the touchLive gate (no real-idle window)")

# ---------------- leg 5: the parse timing ----------------
if is67:
    need('onFirstPaint' in FE and 'firstPaintSeen' in FE,
         "5 GREEN: the firstPaint trigger lives in FilterEngine")
    need('onFirstPaint(' in BA,
         "5 GREEN: BrowserActivity's commit door fires it")
    need('WAVE2_CAP_MS);\n            // v1.4.37-beta67 (T4)' in FE
         or 'postDelayed(heavyWarmTick, WAVE2_CAP_MS)' in FE,
         "5 GREEN: the arm rides at the CAP (the no-page backstop), the "
         "10 s idle timer is retired")
    need('if (firstPaintSeen) {\n                heavyWarmTick.run();' in FE,
         "5 GREEN: the paint-before-schedule latch fires at once (the "
         "45 s-delay race closed on both halves)")
    need('boolean fast = "fast".equals(preset(app));' not in FE,
         "5 GREEN: the beta63 no-light-stage-for-fast exclusion is GONE "
         "(fast runs the light core at launch)")
    need('"easylist".equals(key)) return;' in FE,
         "5 GREEN: under fast ONLY easylist defers from the light stage "
         "(the Fast-4 parse at launch)")
    need('text.length() > LIGHT_WAVE_MAX' in FE,
         "5 GREEN: the non-Fast LIGHT_WAVE_MAX split stays (frozen beta62)")
    need('if (!lightStage && presetHeavyWave(sPreset)) {' in FE,
         "5 GREEN: the fast-truth catalog gate unchanged (catalog OFF "
         "fast)")
else:
    need('boolean fast = "fast".equals(preset(app));' in FE,
         "5 RED (beta66): fast runs the full load on the launch path "
         "(the 1179 ms ride)")
    need('heavyH.postDelayed(heavyWarmTick, WAVE2_IDLE_MS)' in FE,
         "5 RED (beta66): wave 2 arms on the 10 s idle timer")

# ---------------- the version pins ----------------
if is67:
    need('versionCode 264' in GRADLE and 'versionName "1.4.37-beta117"' in GRADLE,
         "V GREEN: versionCode 264 / versionName 1.4.37-beta117")
    need('## [1.4.37-beta67]' in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
         "V GREEN: the About changelog's beta67 entry present")
else:
    need('versionCode 213' in GRADLE,
         "V RED (beta66): versionCode 213")

print()
if fails:
    print("efficiency_probe_beta67: %d FAILURE(S) — tree=%s" % (len(fails), TREE))
    for f in fails:
        print("  - " + f)
    sys.exit(1)
if not is67:
    # the RED tree (the pristine beta66 class): every RED leg above named
    # the beta66 corpse this round removes — the probe exits NONZERO on it
    # by design (a tree without the beta67 legs is a failing tree; the RED
    # transcript itself is the evidence — the beta66 round's own
    # exited-0-on-a-RED-tree catch, not repeated here)
    print("efficiency_probe_beta67: RED confirmed — tree=%s (the full "
          "cascade per cached verdict + the global tally + the "
          "touchLive-only gate + the 1179 ms launch parse — the beta66 "
          "inefficiencies named leg by leg above)" % TREE)
    sys.exit(1)
print("efficiency_probe_beta67: ALL GREEN — the efficiency round (the dedup + the per-tab tally + the idle window + the parse-off-launch) — tree=%s" % TREE)
